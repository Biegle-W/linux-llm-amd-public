#!/usr/bin/env python3
"""One guarded MiniMax H3 text-to-video clip on the non-display RX 7900 XTX."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
GUARDS = ROOT / 'hardware/daily-update'
sys.path[:0] = [str(GUARDS), str(ROOT / 'hardware'), str(ROOT / 'dsh')]
import daily_update
import resource_policy
import shared_storage
from gpu_telemetry import snapshot

RUNTIME = ROOT / 'runtimes/tela-rocm-8441841'
MODELS = shared_storage.SHARED / 'Graphics-Models'
CHECKPOINT = 'diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors'
ENCODER = 'text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors'
LORA = 'loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors'
VIDEO = 'vae/minimax_h3_video_vae_fp16.safetensors'
AUDIO = 'vae/minimax_h3_audio_vae_fp32.safetensors'
SHA256 = '916f0e46386ca44f9a5b14f8991e731ffb7cf6d16833590515a129251752ed18'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prompt')
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    if not args.prompt.strip() or args.prompt.startswith(('@', '-')):
        parser.error('Provide plain prompt text')
    os.chdir(ROOT)
    reason = daily_update.busy()
    if reason or daily_update.load_state().get('provisional'):
        raise SystemExit(reason or 'Provisional engine change in progress')
    if subprocess.run(['pgrep', '-x', 'ninja|cmake|clang|clang-.*|cc1plus|ld.lld']).returncode != 1:
        raise SystemExit('Check for active compilers')
    if max(snapshot()['cpu_package_c'].values()) >= 65:
        raise SystemExit('Wait for CPU cooldown')
    if shared_storage.mounted_uuid() != shared_storage.UUID:
        raise SystemExit('Expected graphics volume is not mounted')
    for relative in (CHECKPOINT, ENCODER, LORA, VIDEO, AUDIO):
        if not (MODELS / relative).is_file():
            raise SystemExit('Missing ' + relative)
    binary = RUNTIME / 'bin/tela'
    with binary.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA256:
            raise SystemExit('Unexpected Tela executable')
    work = Path(tempfile.mkdtemp(prefix='tela-', dir=ROOT / 'hardware/generated'))
    print('Private output directory', work, flush=True)
    output = work / 'clip.mp4'
    prompt = work / 'prompt.txt'
    prompt.write_text(args.prompt)
    command = [
        '/bin/bash', '-ec',
        'source hardware/rocm-env.sh; unset ROCR_VISIBLE_DEVICES; '
        'export HIP_VISIBLE_DEVICES=1 TELA_TP=1; '
        'export LD_LIBRARY_PATH="$PWD/llm-tools/cuda-build/lib:$LD_LIBRARY_PATH"; '
        'exec "$@"', 'tela-h3', str(binary), 'render',
        '--checkpoint', str(MODELS / CHECKPOINT), '--text-encoder', str(MODELS / ENCODER),
        '--video-vae', str(MODELS / VIDEO), '--quant', 'dit=int8', '--quant', 'text=int8',
        '--quant', 'vae-video-dec=fp16', '--vram-budget', '14gb',
        '--lora', str(MODELS / LORA) + ':1.0:fold', '--sampler', 'euler', '--cfg', '1',
        '--shift', '6/3', '--knots', '1.0,0.976744,0.947368,0.909091,0.857143,0.782609,0.666667,0.461538,0.0',
        '--size', '608x352', '--frames', '39', '--audio', 'generate', '--seed', str(args.seed),
        '--prompt', '@' + str(prompt), '-o', str(output),
    ]
    (work / 'phases.jsonl').write_text(json.dumps({'phase': 'inference'}) + '\n')
    spec = dict(command=command, purpose='Tela H3 video', prevention=True,
                timeout=1200, minimum_available_GiB=48, graphics_policy=True,
                runner_memory_max=str(resource_policy.scope_limits()['memory.max']),
                phase_events=str(work / 'phases.jsonl'),
                env={'COMFYUI_MODELS': str(MODELS), 'TELA_MODELS': str(work / 'models'),
                     'PYTHONDONTWRITEBYTECODE': '1', 'GIT_OPTIONAL_LOCKS': '0'})
    (work / 'h3.stage.private.json').write_text(json.dumps(spec))
    subprocess.run([sys.executable, '-B', GUARDS / 'guarded_stage.py', work, 'h3'], check=True)
    info = subprocess.check_output([
        'ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,nb_read_frames', '-of', 'json', output])
    video = json.loads(info)['streams'][0]
    if (video['width'], video['height'], int(video['nb_read_frames'])) != (608, 352, 39):
        raise SystemExit('Unexpected clip dimensions or frame count')
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', output, '-map', '0:v:0',
                    '-map', '0:a:0', '-f', 'null', '-'], check=True)
    print(output)


if __name__ == '__main__':
    main()

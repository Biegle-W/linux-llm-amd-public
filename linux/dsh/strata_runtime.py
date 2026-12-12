"""Admit the bounded dual-HIP Strata profile before any backend handover."""
import json
import os
import shutil
import subprocess
from pathlib import Path
from amd_device import amd_devices
from moe_memory import host_memory
from streaming_memory import check_32gb, scope_limits
import resource_policy

ROOT = Path(__file__).resolve().parent.parent
GIB = 1024**3


def kv_backing_gib(cfg):
    """Budget full host backing when the KV context exceeds the resident window.

    Twelve target QSA layers plus the INT8 draft layer; matches the installed
    engine's streaming layout. The pinned host copy covers the full context.
    """
    args = cfg['args']
    def value(flag, default):
        return args[args.index(flag) + 1] if flag in args else default
    context = int(value('--max-context', 32768))
    resident = int(value('--kv-resident', context))
    if not 0 < resident < context:
        return 0.0
    cell = {'int8': 1056, 'q4_0': 576, 'k8v4': 816}.get(value('--kv', 'int8'))
    if cell is None:
        raise RuntimeError('Unsupported KV format in the bounded Strata profile.')
    return context * (12 * cell + 1056) / GIB


def expert_budget_gib(cfg):
    """The fixed expert RAM budget of the profile, or None in the all-off-card mode (no budget)."""
    args = cfg['args']
    if cfg.get('expert_ram_mode') == 'all-off-card' and cfg.get('host_ram_profile') == '64gb-qwen-v1':
        if '--resident-cpu-experts' not in args or '--resident-budget-gib' in args:
            raise RuntimeError('The all-off-card mode takes --resident-cpu-experts and no fixed expert budget.')
        return None
    if '--resident-cpu-experts' not in args or '--resident-budget-gib' not in args:
        raise RuntimeError('Strata requires bounded CPU expert backing plus GPU expert caching.')
    return float(args[args.index('--resident-budget-gib') + 1])


def memory_blockers(total, available, minimum=29, *, check_available=True):
    """Physical RAM for the profile, then the one host-wide free-RAM floor (no per-model figure)."""
    problems = []
    if total < minimum * GIB:
        problems.append(f'Strata needs {minimum:g} GiB OS-visible RAM for this profile; found {total/GIB:.1f}.')
    reason = resource_policy.free_ram_blocker(available) if check_available else None
    if reason:
        problems.append(reason)
    return problems


def check_config(cfg, total, available, *, check_available=True):
    if (cfg.get('backend') != 'hip' or cfg.get('gpu') != [0, 1]
            or cfg.get('split_skip_if_fits') or cfg.get('parallel') != 1):
        raise RuntimeError('Strata requires the dual-AMD HIP profile with one session and no single-card fallback.')
    if 'worker_swap_max_bytes' not in cfg or cfg['worker_swap_max_bytes'] is not None:
        raise RuntimeError('Strata uses phase-aware swap without a fixed resident-byte cap.')
    args = cfg['args']
    reserve = int(args[args.index('--vram-reserve-mib') + 1]) if '--vram-reserve-mib' in args else 0
    later = int(args[args.index('--vram-reserve-later-mib') + 1]) if '--vram-reserve-later-mib' in args else reserve
    if min(reserve, later) < 128:
        raise RuntimeError('Strata per-card reserve is below the active resource policy.')
    budget = expert_budget_gib(cfg)
    if budget is not None and not 0 < budget <= 24:
        raise RuntimeError('Unexpected Strata expert RAM budget.')
    check_32gb(cfg, total, available, 'qwen', check_available=check_available)
    kv_backing_gib(cfg)   # still refuses an unsupported KV format
    problems = memory_blockers(total, available, cfg['minimum_host_ram_gib'], check_available=check_available)
    if problems:
        raise RuntimeError(' '.join(problems))


def required_weight_assets(cfg):
    """The native mmap loader can read experts from GGUF without a copied blob."""
    args = cfg['args']
    paths = {name: Path(args[args.index(name) + 1])
             for name in ('--pack', '--native', '--ple-gguf', '--mtp')}
    required = [paths['--native'], paths['--ple-gguf'], paths['--pack']/'dense.bin',
                paths['--mtp']/'dense.bin', paths['--mtp']/'experts.bin',
                paths['--mtp']/'draft_vocab.bin', Path(cfg['tokenizer'])/'tokenizer.json']
    if '--mmap-experts' in args:
        required += [paths['--pack']/'index.txt', paths['--pack']/'native_experts.txt']
    else:
        required.append(paths['--pack']/'experts.bin')
    return required


def inkling_weight_assets(cfg):
    """Inkling 2 Mini on strata-inkling: the .strata checkpoint, its Vision shard when asked for, and the converted tokenizer."""
    args = cfg['args']
    required = [Path(args[args.index('--native') + 1])]
    if '--vision' in args:
        required.append(Path(args[args.index('--vision') + 1]))
    return required + [Path(cfg['tokenizer'])/name for name in ('vocab.json', 'merges.txt', 'chat_template.jinja')]


def check_inkling_config(cfg, total, available, *, check_available=True):
    """One session on the second card, or (0.2.20) expert parallel over both cards with the
    second card first so the trunk, cache and drafter stay off the display card. The host-wide
    free-RAM floor applies like every other model."""
    args = cfg['args']
    if (cfg.get('arch') != 'inkling2_loop' or cfg.get('backend') != 'hip' or cfg.get('gpu') != 1
            or cfg.get('parallel') != 1 or '--parallel' in args):
        raise RuntimeError('Strata Inkling requires its HIP profile led by the second card with one session.')
    placement = ('--gpu', '--gpus', '--ep-split')
    if (any(a.startswith(f + '=') for a in args for f in placement + ('--parallel',))
            or any(args.count(f) > 1 for f in placement)
            or any(args[-1] == f for f in placement)):
        raise RuntimeError('Strata Inkling card flags must appear once each, as separate tokens with a value.')
    if '--gpus' in args:
        try:
            split = float(args[args.index('--ep-split') + 1])
        except ValueError:
            split = None
        if '--gpu' in args or args[args.index('--gpus') + 1] != '1,0' or split is None or not 0.5 <= split < 1:
            raise RuntimeError('Two-card Strata Inkling must list the second card first (--gpus 1,0) and keep most experts there (--ep-split 0.5 to 1).')
    elif '--ep-split' in args or '--gpu' not in args or args[args.index('--gpu') + 1] != '1':
        raise RuntimeError('Strata Inkling requires its single-card HIP profile on the second card with one session.')
    env = cfg.get('env', {})
    if env.get('ROCR_VISIBLE_DEVICES') != '0,1' or env.get('HIP_VISIBLE_DEVICES') != '0,1':
        raise RuntimeError('Strata Inkling must keep the identity card order so --gpu 1 is the second card, not the display card.')
    if 'worker_swap_max_bytes' not in cfg or cfg['worker_swap_max_bytes'] is not None:
        raise RuntimeError('Strata uses phase-aware swap without a fixed resident-byte cap.')
    scope_limits(cfg)
    problems = memory_blockers(total, available, cfg['minimum_host_ram_gib'], check_available=check_available)
    if problems:
        raise RuntimeError(' '.join(problems))


def hy4_weight_assets(cfg):
    """Hy4-Flash on strata-hy4: the SQ checkpoint, its Engram and Vision shards, and the tokenizer files."""
    args = cfg['args']
    required = [Path(args[args.index(flag) + 1]) for flag in ('--native', '--engram', '--vision') if flag in args]
    return required + [Path(cfg['tokenizer'])/name for name in
                       ('vocab.json', 'merges.txt', 'chat_template.jinja', 'token_type.json', 'tokenizer.json')]


HY4_VRAM_EXPERTS_MAX_GB = 32.0   # left to its own plan the engine filled one card (November 24)
HY4_RAM_EXPERTS_MAX_GB = 24.5


def check_hy4_config(cfg, total, available, *, check_available=True):
    """Both cards in identity order, expert parallel (no layer split), one session, experts in VRAM
    capped so neither card fills. The host-wide free-RAM floor applies like every other model."""
    args = cfg['args']
    if (cfg.get('arch') != 'hy4flash' or cfg.get('backend') != 'hip' or cfg.get('gpu') != [0, 1]
            or cfg.get('parallel') != 1 or 'layer_split' in cfg
            or any(a.split('=')[0] in ('--parallel', '--gpu', '--gpus', '--layer-split', '--ep-split') for a in args)):
        raise RuntimeError('Strata Hy4 requires its two-card expert-parallel HIP profile with one session.')
    caps = ('--native', '--engram', '--max-context', '--vram-experts-gb', '--ram-experts-gb')
    if (any(a.startswith(f + '=') for a in args for f in caps) or any(args.count(f) != 1 for f in caps)
            or any(args[-1] == f for f in caps)):
        raise RuntimeError('Strata Hy4 flags must appear once each, as separate tokens with a value.')
    try:
        vram = float(args[args.index('--vram-experts-gb') + 1])
        ram = float(args[args.index('--ram-experts-gb') + 1])
    except ValueError:
        vram = ram = None
    if vram is None or not 0 < vram <= HY4_VRAM_EXPERTS_MAX_GB or not 0 < ram <= HY4_RAM_EXPERTS_MAX_GB:
        raise RuntimeError('Strata Hy4 must cap experts at 32 GB in VRAM and 24.5 GB in RAM.')
    env = cfg.get('env', {})
    if (env.get('ROCR_VISIBLE_DEVICES') != '0,1' or env.get('HIP_VISIBLE_DEVICES') != '0,1'
            or env.get('HY4_DEC_PCIE_SHARE') != '0'):
        raise RuntimeError('Strata Hy4 must keep the identity card order and HY4_DEC_PCIE_SHARE=0.')
    if 'worker_swap_max_bytes' not in cfg or cfg['worker_swap_max_bytes'] is not None:
        raise RuntimeError('Strata uses phase-aware swap without a fixed resident-byte cap.')
    scope_limits(cfg)
    problems = memory_blockers(total, available, cfg['minimum_host_ram_gib'], check_available=check_available)
    if problems:
        raise RuntimeError(' '.join(problems))


def qwen4_weight_assets(cfg):
    """Qwen4-35B-A3B on the Strata PR #7774 build: the trunk view, the n-gram shard, the pack, the expert profile and the tokenizer."""
    args = cfg['args']
    pack = Path(args[args.index('--pack') + 1])
    return ([Path(args[args.index(flag) + 1]) for flag in ('--native', '--ple-gguf', '--expert-profile')]
            + [pack/'dense.bin', pack/'index.txt', pack/'native_experts.txt']
            + [Path(cfg['tokenizer'])/name for name in ('tokenizer.json', 'chat_template.jinja', 'vocab.json', 'merges.txt')]
            + ([Path(args[args.index('--mtp') + 1])/name for name in ('dense.bin', 'dense.txt', 'experts.bin', 'experts.txt')]
               if '--mtp' in args else [])
            + ([Path(cfg['draft_model']), Path(cfg['cwd'])/'data/draft_vocab.bin'] if cfg.get('drafting') == 'dflash2' else []))


def check_qwen4_config(cfg, total, available, *, check_available=True):
    """One sealed HIP session on card 0 or the qualified two-card Qwen4 layout."""
    args = cfg['args']
    tp = cfg.get('gpu') == [0, 1]
    if (cfg.get('arch') or cfg.get('backend') != 'hip' or cfg.get('parallel') != 1
            or any(a.split('=')[0] in ('--parallel', '--gpu', '--gpus', '--layer-split', '--ep-split') for a in args)):
        raise RuntimeError('Strata Qwen4 requires one HIP session with managed GPU placement.')
    tp_flags = [a for a in args if a.split('=')[0] in ('--tensor-parallel', '--kv-grow')]
    if tp:
        required = {'--tensor-parallel': '2', '--max-context': '131072', '--kv': 'int8',
                    '--prefill': '4096', '--ple-io': 'ram', '--vram-reserve-mib': '2048'}
        if (cfg.get('layer_split') != '20' or cfg.get('split_skip_if_fits') is not False
                or cfg.get('drafting') != 'dflash2' or cfg.get('env', {}).get('GPU_MAX_HW_QUEUES') != '8'
                or cfg.get('user_args') != ['--spec', '6', '--draft-conf', '0.5']
                or tp_flags != ['--tensor-parallel', '--kv-grow']
                or any(args.count(k) != 1 or args[args.index(k)+1:args.index(k)+2] != [v]
                       or any(a.startswith(k + '=') for a in args) for k, v in required.items())):
            raise RuntimeError('Strata Qwen4 TP2 requires the qualified split, KV, reserve and DFlash2 settings.')
    elif cfg.get('gpu') != [0] or 'layer_split' in cfg or tp_flags:
        raise RuntimeError('Strata Qwen4 requires card 0 or the qualified TP2 profile.')
    flags = ('--pack', '--native', '--ple-gguf', '--expert-profile', '--max-context', '--vram-reserve-mib')
    if cfg.get('drafting') == 'dflash2':
        if (cfg.get('draft_tap') != 'block-input' or not cfg.get('draft_model') or (not tp and cfg.get('user_args'))
                or any(a.split('=')[0].startswith(('--mtp', '--spec', '--draft')) for a in args)):
            raise RuntimeError('Strata Qwen4 with DFlash2 names its pack and the block-input tap in the run config and carries no draft flags.')
    else:
        if any(k in cfg for k in ('draft_model', 'draft_tap', 'user_args')):
            raise RuntimeError('Strata Qwen4 draft keys need drafting set to dflash2.')
        flags += ('--spec',)
    flags += tuple(f for f in ('--mtp', '--spec-min-p') if any(a.split('=')[0] == f for a in args))
    if (any(a.startswith(f + '=') for a in args for f in flags) or any(args.count(f) != 1 for f in flags)
            or args[-1] in flags):
        raise RuntimeError('Strata Qwen4 flags must appear once each, as separate tokens with a value.')
    if int(args[args.index('--vram-reserve-mib') + 1]) < 128:
        raise RuntimeError('Strata per-card reserve is below the active resource policy.')
    env = cfg.get('env', {})
    if env.get('ROCR_VISIBLE_DEVICES') != '0,1' or env.get('HIP_VISIBLE_DEVICES') != '0,1':
        raise RuntimeError('Strata Qwen4 must keep the qualified identity card order.')
    if 'worker_swap_max_bytes' not in cfg or cfg['worker_swap_max_bytes'] is not None:
        raise RuntimeError('Strata uses phase-aware swap without a fixed resident-byte cap.')
    scope_limits(cfg)
    problems = memory_blockers(total, available, cfg['minimum_host_ram_gib'], check_available=check_available)
    if problems:
        raise RuntimeError(' '.join(problems))


def require_weight_assets(cfg):
    required = required_weight_assets(cfg)
    if not all(p.is_file() and p.stat().st_size for p in required):
        raise RuntimeError('Retained Strata Q3 assets are missing. Check the model drive.')


def require_strata(before_handover=False,model=None):
    from inference_kernel import require_inference_kernel
    require_inference_kernel()
    profiles = json.loads((ROOT / 'dsh/strata-profiles.json').read_text())
    enabled = {k:p for k,p in profiles.items() if p.get('enabled', True)}
    if not enabled:
        raise RuntimeError('All Strata profiles are paused or disabled. Wait for owner-authorized resume; no backend has been stopped.')
    qwen = {k:p for k,p in enabled.items() if p.get('family') not in ('deepseek41', 'inkling2', 'hy4', 'qwen4')}
    # Preserve the existing GSQ default when another independently sealed quant is added.
    if model is not None:
        selected = model
    elif 'qwen3.8-flash-next-iq3_xxs' in qwen:
        selected = 'qwen3.8-flash-next-iq3_xxs'
    elif qwen:
        selected = next(iter(qwen))
    else:
        selected = next(iter(enabled))
    if selected not in enabled:
        raise RuntimeError('Unknown or disabled Strata profile. No backend has been stopped.')
    profile=enabled[selected]
    if profile.get('family')=='deepseek41':
        from strata_ds41_runtime import require_profile
        cfg=json.loads((ROOT/'dsh'/profile['config']).read_text())
        if cfg['model_name']!=selected or profile['context']!=32768:
            raise RuntimeError('Strata DeepSeek catalog and sealed model/context must match.')
        return require_profile(cfg,before_handover=before_handover)
    if profile.get('family') in ('inkling2', 'hy4', 'qwen4'):
        family = profile['family']
        hy4, qwen4 = family == 'hy4', family == 'qwen4'
        label = {'hy4': 'Strata Hy4', 'qwen4': 'Strata Qwen4'}.get(family, 'Strata Inkling')
        cfg = json.loads((ROOT / 'dsh' / profile['config']).read_text())
        args = cfg['args']
        if cfg.get('model_name') != selected or int(args[args.index('--max-context') + 1]) != profile['context']:
            raise RuntimeError(label + ' catalog and sealed model/context must match.')
        if cfg.get('arch') != {'hy4': 'hy4flash', 'qwen4': None}.get(family, 'inkling2_loop'):
            raise RuntimeError(label + ' catalog family and sealed architecture must match.')
        from strata_qwen_qualification import require_package
        require_package(cfg)
        {'hy4': check_hy4_config, 'qwen4': check_qwen4_config}.get(family, check_inkling_config)(
            cfg, *host_memory(), check_available=not before_handover)
        amd_devices()
        if not shutil.which('systemd-run'):
            raise RuntimeError('Strata requires systemd-run for its worker-only no-swap scope.')
        try:
            subprocess.run(['systemctl', '--user', 'is-active', 'default.target'],
                           check=True, capture_output=True, timeout=10)
        except (OSError, subprocess.SubprocessError) as error:
            raise RuntimeError('The user service manager is unavailable; cannot enforce Strata-only no-swap.') from error
        if not os.access('/dev/kfd', os.R_OK | os.W_OK) or not os.access(cfg['exe'], os.X_OK):
            raise RuntimeError(label + ' requires KFD access and its sealed engine. No backend has been stopped.')
        if not all(p.is_file() and p.stat().st_size for p in {'hy4': hy4_weight_assets, 'qwen4': qwen4_weight_assets}.get(family, inkling_weight_assets)(cfg)):
            raise RuntimeError(label + ' files are missing. Check the model drive.')
        return cfg
    # A sealed package (qualified_qwen_package) is checked against its seal whatever its name;
    # since November 23 the main Flash-Next name is one. STRATA_PROFILE_CONFIG permits an isolated
    # candidate check of an unsealed profile before promotion, like LLAMA_CPP_DIR/VLLM_ENV_PATH;
    # its own RAM gate and guards still apply.
    sealed = bool(profile.get('qualified_qwen_package'))
    override = None if sealed else os.environ.get('STRATA_PROFILE_CONFIG')
    cfg = json.loads((ROOT / 'dsh' / (override or profile['config'])).read_text())
    additional = sealed or selected != 'qwen3.8-flash-next-iq3_xxs'
    if additional:
        if cfg.get('model_name') != selected:
            raise RuntimeError('Strata Qwen catalog and qualified model must match.')
        from strata_qwen_qualification import require_package
        require_package(cfg)
    # Old managed weights may occupy the available RAM; check it strictly only
    # after handover, while always rejecting insufficient physical capacity first.
    check_config(cfg, *host_memory(), check_available=not before_handover)
    amd_devices()
    if not shutil.which('systemd-run'):
        raise RuntimeError('Strata requires systemd-run for its worker-only no-swap scope.')
    try:
        subprocess.run(['systemctl', '--user', 'is-active', 'default.target'],
                       check=True, capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as error:
        raise RuntimeError('The user service manager is unavailable; cannot enforce Strata-only no-swap.') from error
    if not os.access('/dev/kfd', os.R_OK | os.W_OK):
        raise RuntimeError('Strata requires KFD access. No backend has been stopped.')
    engine = Path(cfg['exe'])
    if (not os.access(engine, os.X_OK)
            or not additional and engine != ROOT / 'strata/build-hip/strata'):
        raise RuntimeError('The retained Strata HIP executable is unavailable.')
    args = cfg['args']
    require_weight_assets(cfg)
    return cfg

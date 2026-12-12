"""Only the two locally validated dual-card Radiance layouts are admitted."""
import hashlib
import json
import resource
from pathlib import Path

from amd_device import amd_devices
from inference_kernel import require_inference_kernel
from moe_memory import host_memory
from shared_storage import NEW_STREAM_MODELS, ensure_model_paths
from streaming_memory import require_free_ram

ROOT = Path(__file__).resolve().parents[1]
PIN = ROOT / 'runtimes/radiance-2.9.0-pack'
BINARY = PIN / 'bin/radiance'
SHA256 = '0aaf9b0770b1a7f958d61251542b4a279ef0892d46c7708a1b56e0bd08f10244'
PORT = 30041
LAYOUTS = {
    'qwen4-35b-radiance-iq4r': ('qwen4-35b-a3b-iq4r-v4-df2.rad', 'on'),
    'qwen4-35b-radiance-iq8r': ('qwen4-35b-a3b-iq8r-df2.rad', 'off'),
}


def profiles():
    return {k: v for k, v in json.loads((ROOT / 'dsh/radiance-profiles.json').read_text()).items()
            if v.get('enabled')}


def configuration(model, row):
    if (model not in LAYOUTS or (row['weights'], row['p2p']) != LAYOUTS[model]
            or row['context'] != 131072 or row['family'] != 'qwen4'):
        raise RuntimeError('Unqualified Radiance layout')
    path = NEW_STREAM_MODELS / 'Radiance-Qwen4' / row['weights']
    return {'server': {'host': '127.0.0.1', 'port': PORT},
            'memory': {'gpu-headroom-mib': 1024, 'host-headroom-mib': 6144},
            'scheduler': {'load-timeout': '900s'},
            'models': {model: {'model': str(path), 'cards': [0, 1], 'tp': 2, 'p2p': row['p2p'],
                               'ngram-placement': 'disk', 'max-num-seqs': 1, 'max-model-len': row['context'],
                               'kv-cache-dtype': 'bf16', 'num-speculative-tokens': 'auto',
                               'checkpoint-slots': 4, 'prefix-cache-mib': 256}}}


def require_radiance(model, before_handover=False):
    import yaml
    require_inference_kernel()
    amd_devices()
    row = profiles()[model]
    cfg = configuration(model, row)
    path = Path(cfg['models'][model]['model'])
    ensure_model_paths([path])
    stat = path.stat()
    if path.resolve() != path or (stat.st_size, stat.st_mtime_ns) != (row['size'], row['mtime_ns']):
        raise RuntimeError('Radiance container changed, reverify before loading')
    if resource.getrlimit(resource.RLIMIT_MEMLOCK)[0] not in (resource.RLIM_INFINITY, 12 * 1024**3):
        raise RuntimeError('Use the hub with the qualified 12 GiB memlock limit')
    if BINARY.resolve() != BINARY or not (PIN / 'radiance_home/kernels.rkb').is_file():
        raise RuntimeError('Missing pinned Radiance runtime')
    with BINARY.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA256:
            raise RuntimeError('Radiance requires the verified CPU shard packing build')
    if not before_handover:
        from rocm_runtime import require_rocm_headroom
        require_rocm_headroom()
        require_free_ram(host_memory()[1])
    return cfg


def worker_args(model, cfg):
    import yaml
    path = ROOT / 'dsh/logs' / (model + '.yaml')
    path.write_text(yaml.safe_dump(cfg, sort_keys=False, default_flow_style=None))
    return [str(ROOT / 'dsh/run-radiance-backend'), str(PIN), str(path)]

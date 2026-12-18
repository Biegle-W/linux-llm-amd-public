"""Only the two locally validated dual-card Radiance layouts are admitted."""
import hashlib
import os
import tempfile
import json
import resource
from pathlib import Path

from amd_device import amd_devices
from inference_kernel import require_inference_kernel
from moe_memory import host_memory
from shared_storage import NEW_STREAM_MODELS, ensure_model_paths
from streaming_memory import require_free_ram

ROOT = Path(__file__).resolve().parents[1]
PIN = ROOT / 'runtimes/radiance-2.10.1-host-fence'
BINARY = PIN / 'bin/radiance'
SHA256 = '5e571408eebc5f6281228624d2b7d8e6efb902d0a7df40a169306fb467bc222f'
R3D_SHA256 = 'bced00f8c6a27e0b4158d1752730b33931f6baffcb6704531065f994bd50ce23'
RKB_SHA256 = '1ef17fb9cf0a5401f8426b110fcc665c9a70ef6c568b7cf01e8141a17c6a92dd'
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
                               'ngram-placement': 'ram', 'max-num-seqs': 1, 'max-model-len': row['context'],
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
    limit = resource.getrlimit(resource.RLIMIT_MEMLOCK)[0]
    if limit != resource.RLIM_INFINITY and limit < 12 * 1024**3:
        raise RuntimeError('Use the hub with the qualified 12 GiB memlock limit')
    if BINARY.resolve() != BINARY or not (PIN / 'radiance_home/kernels.rkb').is_file():
        raise RuntimeError('Missing pinned Radiance runtime')
    bundle = PIN / 'radiance_home/kernels.rkb'
    if bundle.resolve() != bundle:
        raise RuntimeError('Unexpected kernel bundle path')
    with bundle.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != RKB_SHA256:
            raise RuntimeError('Radiance kernel bundle changed')
    with BINARY.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA256:
            raise RuntimeError('Radiance requires the verified CPU shard packing build')
    # The two-rank gather kernel is in the plugin, outside the executable.
    plugin = PIN / 'radiance_home/kernels/libr3d.so'
    if plugin.resolve() != plugin or not plugin.is_file():
        raise RuntimeError('Missing pinned Radiance RDNA3 plugin')
    with plugin.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != R3D_SHA256:
            raise RuntimeError('Radiance requires the verified two-rank gather kernel')
    if not before_handover:
        from rocm_runtime import require_rocm_headroom
        require_rocm_headroom()
        require_free_ram(host_memory()[1])
    return cfg


def worker_args(model, cfg):
    import yaml
    path = ROOT / 'dsh/logs' / (model + '.yaml')
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', delete=False) as tmp:
        try:
            yaml.safe_dump(cfg, tmp, sort_keys=False, default_flow_style=None)
            tmp.flush()
            os.fsync(tmp.fileno())
            os.replace(tmp.name, path)
        except BaseException:
            Path(tmp.name).unlink(missing_ok=True)
            raise
    return [str(ROOT / 'dsh/run-radiance-backend'), str(PIN), str(path)]

"""Run ComfyUI within the shared owned resource and SSD-health guard.

Idle stop (November 9): like the hub's 600 s rule for LLM engines, ComfyUI is
stopped after COMFY_IDLE_TIMEOUT_S seconds (default 600; 0 disables) with an
empty queue and no connected client (an open browser tab counts as use).
Anything unknown (server not answering yet, unreadable state) counts as busy.
Start it again with graphics/start-comfyui or the ComfyUI desktop icon.
"""
import json
import os
from pathlib import Path
import signal
import sys
import time
import urllib.error
import urllib.request

LOCAL_HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'dsh'))
from inference_swap import WorkerSwapGuard

IDLE_POLL_S = 5


def port_of(args):
    return int(args[args.index('--port') + 1]) if '--port' in args else 8188


def clients(port):
    """Established TCP connections to the ComfyUI port (browser websockets)."""
    count = 0
    for table in ('/proc/net/tcp', '/proc/net/tcp6'):
        for line in Path(table).read_text().splitlines()[1:]:
            fields = line.split()
            if fields[3] == '01' and int(fields[1].rsplit(':', 1)[1], 16) == port:
                count += 1
    return count


def busy(port):
    """True unless ComfyUI positively reports an empty queue and nobody is connected."""
    try:
        if clients(port):
            return True
        with LOCAL_HTTP.open('http://127.0.0.1:%d/queue' % port, timeout=5) as response:
            queue = json.load(response)
        return bool(queue['queue_running'] or queue['queue_pending'])
    except Exception:
        return True


GPU_LOCK = ROOT / 'hardware/generated/GPU-LOCK'
COMFY_OWNER = 'comfyui'


def unload_idle_hub_backend():
    """Ask the local LLM hub to unload an idle LLM backend before ComfyUI claims the GPUs."""
    req = urllib.request.Request(
        'http://127.0.0.1:30100/router/unload',
        data=b'{}',
        headers={'Content-Type': 'application/json'},
    )
    try:
        with LOCAL_HTTP.open(req, timeout=15) as resp:
            resp.read()
    except urllib.error.HTTPError as err:
        if err.code == 409:
            raise SystemExit('An LLM backend is actively answering a request; ComfyUI was not started.') from None
        if err.code == 503:
            raise SystemExit('GPUs are reserved or busy; ComfyUI was not started.') from None
        raise
    except urllib.error.URLError as err:
        if not isinstance(err.reason, ConnectionRefusedError):
            raise


def claim_gpu_lock():
    GPU_LOCK.parent.mkdir(parents=True, exist_ok=True)
    claim = {'owner': COMFY_OWNER, 'pid': os.getpid(), 'purpose': 'ComfyUI graphics server',
             'expected_end': 'idle unload or manual stop'}
    try:
        fd = os.open(GPU_LOCK, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError:
        raise SystemExit('GPUs are reserved by an existing task/fault hold; ComfyUI was not started.') from None
    try:
        payload = (json.dumps(claim) + '\n').encode()
        if os.write(fd, payload) != len(payload):
            raise OSError('Incomplete GPU reservation')
        os.fsync(fd)
    except OSError:
        if GPU_LOCK.exists() and os.path.samestat(os.fstat(fd), GPU_LOCK.stat()):
            GPU_LOCK.unlink()
        raise
    finally:
        os.close(fd)


def release_gpu_lock():
    try:
        data = json.loads(GPU_LOCK.read_text())
        if data.get('owner') == COMFY_OWNER and data.get('pid') == os.getpid():
            GPU_LOCK.unlink(missing_ok=True)
    except (OSError, ValueError):
        pass


def main():
    if GPU_LOCK.exists():
        raise SystemExit('GPUs are reserved by an existing task/fault hold; ComfyUI was not started.')
    if len(sys.argv) < 2:
        raise SystemExit('An explicit ComfyUI command is required.')
    unload_idle_hub_backend()
    claim_gpu_lock()
    timeout = float(os.environ.get('COMFY_IDLE_TIMEOUT_S', '600'))
    port = port_of(sys.argv[1:])
    guard = WorkerSwapGuard()
    proc = None
    def stop(*unused):
        raise KeyboardInterrupt
    for sig in [signal.SIGTERM, signal.SIGINT, signal.SIGHUP]:
        signal.signal(sig, stop)
    try:
        proc = guard.spawn(sys.argv[1:], start_new_session=True)
        guard.ready(proc, phase='idle')
        last_busy = last_poll = time.monotonic()
        while proc.poll() is None:
            guard.check()
            now = time.monotonic()
            if timeout > 0 and now - last_poll >= IDLE_POLL_S:
                last_poll = now
                if busy(port):
                    last_busy = now
                elif now - last_busy >= timeout:
                    print('[guard] ComfyUI idle for %d s (empty queue, no clients); stopping it. '
                          'Start it again with graphics/start-comfyui.' % timeout, flush=True)
                    return 0
            time.sleep(.2)
        return proc.returncode
    except KeyboardInterrupt:
        return 130
    finally:
        try:
            if proc is not None:
                guard.stop(proc)
        finally:
            release_gpu_lock()


if __name__ == '__main__':
    raise SystemExit(main())

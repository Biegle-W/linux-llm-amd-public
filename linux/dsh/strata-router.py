#!/usr/bin/env python3
"""Load one selected Strata or Radiance quant immediately and serve it until the terminal closes."""
import argparse
import http.client
import json
import os
import sys
import signal
import subprocess
import threading
import time
import urllib.request
from gpu_reservation import check_reservation
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from inference_idle import inference_request
from inference_swap import WorkerSwapGuard
from streaming_memory import scope_properties, scope_limits
from strata_prefix import add_document_prefix
from moe_memory import host_memory, worker_memory
from strata_memory import MemoryGuard, startup_vram_blocker, vram_snapshot

LOCAL_HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
ROOT = Path(__file__).resolve().parent
RADIANCE = __name__ == '__main__' and '--radiance' in sys.argv
if RADIANCE:
    sys.argv.remove('--radiance')
    from radiance_runtime import require_radiance as admit, worker_args, PORT as WORKER_PORT
else:
    from hardware_guard import require_strata as admit
    WORKER_PORT = 30021
ENGINE = 'Radiance' if RADIANCE else 'Strata'
PORT = 30040 if RADIANCE else 30020
PROFILES = {model:profile for model,profile in
            json.loads((ROOT / (ENGINE.lower() + '-profiles.json')).read_text()).items()
            if profile.get('enabled', True)}
DEFAULT = next(iter(PROFILES))
requests = threading.Lock()
lifecycle = threading.Lock()
stopping = threading.Event()
worker = active = logfile = None
memory_fault = None
swap_guard = WorkerSwapGuard()
startup_free_vram = None


def watch_memory():
    """Unload only the owned worker before desktop headroom is exhausted."""
    global memory_fault
    guard = MemoryGuard()
    while not stopping.wait(.5):
        proc = worker
        if proc is None or proc.poll() is not None:
            guard = MemoryGuard()
            continue
        try:
            _, available = host_memory()
            swap, spill = worker_memory(proc.pid)
        except Exception as error:
            with lifecycle:
                if worker is proc:
                    memory_fault = 'Worker memory telemetry unavailable: '+type(error).__name__
                    print(memory_fault+'; unloading only the owned worker.', flush=True)
                    stop_worker(timeout=3)
            guard = MemoryGuard()
            continue
        try:
            readings = vram_snapshot()
        except (OSError, ValueError, RuntimeError):
            readings = None
        reason = guard.check(available, swap, spill, readings)
        if RADIANCE:
            from gpu_telemetry import snapshot
            from temperature_policy import temperature_failure
            try:
                reason = reason or temperature_failure(snapshot())
            except Exception:
                reason = 'Radiance temperature telemetry unavailable'
        if getattr(proc, 'deepseek41', False) and spill:
            reason=f'Strata DeepSeek requires zero dedicated-VRAM spill; observed {swap}/{spill} bytes'
        if reason:
            with lifecycle:
                if worker is proc:
                    memory_fault = reason
                    print(ENGINE + ' memory guard: ' + reason +
                          '; unloading only the owned worker. Explicit reload or restart required.', flush=True)
                    stop_worker(timeout=3)
            guard = MemoryGuard()


def stop_worker(timeout=40):
    global worker, active, logfile, startup_free_vram
    swap_guard.stop(worker)
    proc, worker = worker, None
    active = None
    startup_free_vram = None
    if proc is not None and proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=timeout)
        except ProcessLookupError:
            pass
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
    if logfile is not None:
        logfile.close()
        logfile = None


def deepseek_startup_floor(cfg):
    """Whole-card free VRAM required at readiness: the requested --reserve-mib less 1 GiB, between 1 and 6 GiB.
    Owner choice, November 8 2026: per-card reserves may step down to 2 GiB; 8 GiB profiles keep the 6 GiB floor."""
    args=cfg['args'];reserve=int(args[args.index('--reserve-mib')+1])*1024**2
    return min(6*1024**3,max(1024**3,reserve-1024**3))


@inference_request
def ensure_worker(model):
    global worker, active, logfile, startup_free_vram
    swap_guard.check()
    with lifecycle:
        if stopping.is_set():
            raise RuntimeError(ENGINE + ' is shutting down')
        if memory_fault:
            raise RuntimeError(memory_fault + '; use /models/load explicitly or restart after freeing GPU memory')
        if RADIANCE and active and (worker is None or worker.poll() is not None):
            raise RuntimeError('Radiance worker exited, explicit restart required')
        if active == model and worker is not None and worker.poll() is None:
            return
        check_reservation()
        admit(before_handover=True, model=model)
        stop_worker()
        cfg = admit(model=model)
        profile = PROFILES[model]
        logfile = (ROOT / 'logs' / (ENGINE.lower() + '-' + model + '.log')).open('a')
        print('Loading', model, 'from its configured model volume.', flush=True)
        if RADIANCE:
            command = worker_args(model, cfg)
        else:
            override=os.environ.get('STRATA_PROFILE_CONFIG') if profile.get('family') not in ('deepseek41','inkling2','hy4','qwen4') and not profile.get('qualified_qwen_package') else None
            config = ROOT / (override or profile['config'])
            script='run-strata-deepseek-backend' if profile.get('family')=='deepseek41' else 'run-strata-qwen-backend'
            cfg=json.loads(config.read_text())
            from qualified_native_runtime import record_for
            if record_for(cfg,'strata') is not None:script='run-qualified-native-backend'
            command = [str(ROOT / script), '--config', str(config), '--port', str(WORKER_PORT)]
        check_reservation()
        worker = swap_guard.spawn(['systemd-run', '--user', '--scope', '--quiet',
                                   *scope_properties(cfg), *command],
                                  stdout=logfile, stderr=subprocess.STDOUT, start_new_session=True,
                                  expected_memory_limits=scope_limits(cfg))
        setattr(worker, 'deepseek41', profile.get('family') == 'deepseek41')
        startup_free_vram = None
        proc = worker
    try:
        deadline = time.monotonic() + (900 if RADIANCE else 600)
        while time.monotonic() < deadline:
            if stopping.is_set():
                raise RuntimeError(ENGINE + ' is shutting down')
            if proc.poll() is not None:
                raise RuntimeError(ENGINE + ' failed to load; see dsh/logs/' + ENGINE.lower() + '-' + model + '.log')
            try:
                with LOCAL_HTTP.open(f'http://127.0.0.1:{WORKER_PORT}/health', timeout=2) as response:
                    health = json.load(response)
            except (OSError, ValueError):
                stopping.wait(1)
                continue
            if RADIANCE:
                if health.get('status') != 'ok' or health.get('models') != {model: 'resident'}:
                    stopping.wait(1)
                    continue
            elif not health.get('loaded'):
                stopping.wait(1)
                continue
            elif health.get('model') != model or health.get('max_context', 0) < profile['context']:
                raise RuntimeError('Strata worker has an unexpected model or context capacity')
            readings = vram_snapshot()
            reason = startup_vram_blocker(readings)
            if profile.get('family')=='deepseek41' and min(r['free'] for r in readings)<(floor:=deepseek_startup_floor(cfg)):
                reason=f'Strata DeepSeek needs at least {floor/1024**3:g} GiB actual free VRAM on each card at readiness'
            if reason:
                raise RuntimeError(reason)
            with lifecycle:
                if stopping.is_set():
                    raise RuntimeError(ENGINE + ' is shutting down')
                swap_guard.ready(proc, phase='idle')
                active = model
                startup_free_vram = [r['free'] for r in readings]
            return
        raise RuntimeError(ENGINE + (' startup exceeded 15 minutes' if RADIANCE else ' startup exceeded 10 minutes'))
    except Exception:
        with lifecycle:
            stop_worker()
        raise


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True

    def do_GET(self):
        if self.path == '/health':
            fault = memory_fault or swap_guard.fault
            if RADIANCE and active and (worker is None or worker.poll() is not None):
                fault = fault or 'Radiance worker exited'
            return self.send_json(200, {'status': 'degraded' if fault else 'ok',
                                        'busy': requests.locked(), 'fault': fault,
                                        'active_model': active, 'memory_fault': memory_fault,
                                        'startup_whole_card_free_bytes': startup_free_vram})
        if self.path == '/v1/models':
            return self.send_json(200, {'object': 'list', 'data': [
                {'id': key, 'object': 'model', 'owned_by': 'local-' + ENGINE.lower(),
                 'context_length': cfg['context'],
                 'status': {'value': 'loaded' if active == key else 'unloaded'}}
                for key, cfg in PROFILES.items()]})
        self.send_json(404, {'error': 'Unknown endpoint'})

    @inference_request
    def do_POST(self):
        global memory_fault
        if self.path not in ('/v1/chat/completions', '/v1/responses', '/models/load', '/models/unload'):
            return self.send_json(404, {'error': 'Unknown endpoint'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 32 * 1024**2:
                return self.send_json(413, {'error': 'Request body exceeds the 32 MiB limit'})
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError('Expected an object')
            model = data.get('model', DEFAULT)
            if model not in PROFILES:
                return self.send_json(400, {'error': {
                    'message': f'This {ENGINE} launcher serves {DEFAULT}; select another enabled model through the model hub.',
                    'type': 'invalid_request_error'}})
        except (ValueError, TypeError):
            return self.send_json(400, {'error': 'Invalid JSON request'})
        started = False
        connection = None
        try:
            with requests:
                if self.path == '/models/unload':
                    with lifecycle:
                        if active == model:
                            stop_worker()
                    return self.send_json(200, {'success': True})
                if self.path == '/models/load':
                    with lifecycle:
                        check_reservation()
                        memory_fault = None
                ensure_worker(model)
                if self.path == '/models/load':
                    return self.send_json(200, {'success': True})
                if PROFILES[model].get('family') not in ('deepseek41','inkling2','hy4','qwen4'):
                    data = add_document_prefix(data)
                with swap_guard.inference(worker):
                    connection = http.client.HTTPConnection('127.0.0.1', WORKER_PORT, timeout=86400)
                    connection.request('POST', self.path, json.dumps(data), {'Content-Type': 'application/json'})
                    response = connection.getresponse()
                    self.send_response(response.status)
                    self.send_header('Content-Type', response.getheader('Content-Type', 'application/json'))
                    self.send_header('Connection', 'close')
                    self.end_headers()
                    started = True
                    while chunk := response.read1(65536):
                        self.wfile.write(chunk)
                        self.wfile.flush()
                    self.close_connection = True
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True
        except Exception as error:
            if not started:
                self.send_json(503, {'error': {'message': str(error), 'type': 'backend_error'}})
            self.close_connection = True
        finally:
            if connection is not None:
                connection.close()


def interrupted(*_):
    raise KeyboardInterrupt


if __name__ == '__main__':
    try:
        # Parse the selection before admission, so DeepSeek uses its own guard.
        selection=argparse.ArgumentParser(add_help=False)
        selection.add_argument('--model',choices=list(PROFILES),default=DEFAULT)
        selected,_=selection.parse_known_args()
        admit(model=selected.model)
    except RuntimeError as error:
        raise SystemExit(str(error))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', choices=list(PROFILES), default=DEFAULT)
    args = parser.parse_args()
    DEFAULT = args.model
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupted)
    ThreadingHTTPServer.daemon_threads = True
    server = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    threading.Thread(target=watch_memory, daemon=True).start()
    try:
        ensure_worker(DEFAULT)
        print(ENGINE, 'ready on', PORT, DEFAULT, '(close this terminal before switching backends).', flush=True)
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stopping.set()
        server.server_close()
        with lifecycle:
            stop_worker()

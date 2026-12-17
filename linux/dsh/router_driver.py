"""AMD driver for the shared model hub (router/shared/shared_hub.py).

Everything here is specific to this server: the backend routers and their ports, the
guarded launcher (dsh/start-backend-terminal), launcher ownership and handover
(backend_switch), the GPU reservation file, and the inference-aware idle watcher
(inference_idle). The launchers keep every memory, VRAM, swap, thermal and storage guard;
the driver never bypasses them. The single free-RAM floor for every load (owner choice,
November 18, 2026) is unchanged: no per-model RAM budget is added here.
"""
from contextlib import contextmanager, nullcontext
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.parse
import urllib.request

DSH = Path(__file__).resolve().parent
ROOT = DSH.parent
sys.path.insert(0, str(DSH))
sys.path.insert(0, str(ROOT / 'router/shared'))
import model_catalog  # noqa: E402
from model_catalog import BACKENDS  # noqa: E402
from shared_hub import HubError  # noqa: E402
from shared_transport import clean_text  # noqa: E402
from terminal_logs import open_log_window  # noqa: E402

GPU_LOCK = ROOT / 'hardware/generated/GPU-LOCK'
LAUNCHER = DSH / 'start-backend-terminal'
OWNER = DSH / 'data/backend-owner.json'
START_LOCK = DSH / 'data/backend-start.lock'
LATCHES = DSH / 'data/guard-stops'
LOAD_TIMEOUT = 1800
POLL = 2
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
CHAT_AND_RESPONSES = frozenset(('/v1/chat/completions', '/v1/responses'))
ALL_ENDPOINTS = CHAT_AND_RESPONSES | {'/v1/completions'}


def backend_health(kind, timeout=2):
    """Health JSON a backend router reports right now; None when it does not answer."""
    if kind not in BACKENDS:
        return None
    try:
        with opener.open(f'http://127.0.0.1:{BACKENDS[kind][1]}/health', timeout=timeout) as response:
            data = json.load(response)
            return data if isinstance(data, dict) else None
    except (OSError, ValueError, AttributeError):
        return None


def is_degraded(health):
    return isinstance(health, dict) and (
        health.get('status') == 'degraded' or bool(health.get('memory_fault')) or bool(health.get('fault'))
    )


def backend_models(kind, timeout=3):
    """Model ids a backend router lists right now; empty when it does not answer."""
    try:
        with opener.open(f'http://127.0.0.1:{BACKENDS[kind][1]}/v1/models', timeout=timeout) as response:
            return {m.get('id') for m in json.load(response).get('data', []) if isinstance(m, dict)}
    except (OSError, ValueError, AttributeError):
        return set()


def serving(kind, model):
    """True when the backend's router answers, is healthy, and lists the model."""
    if model not in backend_models(kind):
        return False
    health = backend_health(kind)
    return not is_degraded(health)


def gpu_lock_owner():
    try:
        return json.loads(GPU_LOCK.read_text()).get('owner') or 'unknown'
    except FileNotFoundError:
        return None
    except (OSError, ValueError, AttributeError):
        return 'unknown'


def launcher_error(kind):
    try:
        lines = (DSH / 'logs' / f'{kind}-launcher.log').read_text(errors='replace').splitlines()
    except OSError:
        return ''
    failed = [line for line in lines[-40:] if 'failed' in line.lower() or 'requires' in line.lower()]
    return (failed or lines[-1:] or [''])[-1].strip()


class Driver:
    server = 'amd'

    def __init__(self, serving=serving, launch=None, sleep=time.sleep):
        self.serving, self.sleep = serving, sleep
        self.launch = launch or self._launch
        self.process = None
        self.detected = None  # backend kind found serving at startup, before any request
        self.log_windows = {}
        self.hub = None

    # Catalog ---------------------------------------------------------------------------

    def catalog(self):
        rows = model_catalog.catalog(ROOT)
        return {route: {'name': row['name'], 'context': row['context_length'], 'backend': row['backend'],
                        'engine': BACKENDS[row['backend']][2], 'owned_by': row['owned_by'],
                        'endpoints': CHAT_AND_RESPONSES if row['backend'] in ('strata', 'maya', 'radiance') else ALL_ENDPOINTS}
                for route, row in rows.items()}

    def aliases(self):
        return {}

    def kind(self, route):
        entry = self.catalog().get(route) if route else None
        return entry['backend'] if entry else None

    def loaded(self, route):
        if self.serving is not serving:
            return True  # Unit tests inject a stub serving() predicate.
        kind = self.kind(route)
        health = backend_health(kind, timeout=2)
        if isinstance(health, dict) and 'active_model' in health:
            return not is_degraded(health) and health.get('active_model') == route
        return True

    def available(self):
        """Routes their backend router lists now (catalog flag only; never starts anything)."""
        routes = set()
        for kind in BACKENDS:
            routes |= backend_models(kind, timeout=2)
        return routes

    def current(self):
        """Adopt a backend that is already serving when the hub starts."""
        for kind in BACKENDS:
            try:
                with opener.open(f'http://127.0.0.1:{BACKENDS[kind][1]}/health', timeout=2) as response:
                    state = json.load(response)
            except (OSError, ValueError):
                continue
            self.detected = kind
            model = state.get('active_model') if isinstance(state, dict) else None
            return model if model in self.catalog() else None
        return None

    # Lifecycle -------------------------------------------------------------------------

    def _launch(self, kind, model):
        args = [str(LAUNCHER), kind]
        if kind in ('strata', 'maya', 'radiance'):
            args += ['--no-browser', '--model', model]
        print(f'Starting {BACKENDS[kind][2]} for {model}.', flush=True)
        if os.environ.get('LOCAL_LLM_GUI_LOGS') == '1':
            self.log_windows[kind] = open_log_window(
                DSH / 'logs' / f'{kind}-launcher.log',
                f'AMD server — {BACKENDS[kind][2]}', self.log_windows.get(kind))
        return subprocess.Popen(args, cwd=DSH / 'workspace', stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                start_new_session=True)

    def ensure(self, route, progress):
        """Start or switch through the guarded launcher; its handover stops the previous backend."""
        kind = self.kind(route)
        if kind is None:
            raise HubError(404, 'Unknown or retired model. Use GET /v1/models.', 'model_not_found')
        if self.serving(kind, route):
            self.detected = kind
            if self.serving is serving and kind in ('strata', 'maya', 'radiance'):
                health = backend_health(kind, timeout=2)
                if isinstance(health, dict) and health.get('active_model') != route:
                    if gpu_lock_owner():
                        raise HubError(503, 'GPUs are reserved; no backend was started.', 'gpu_reserved')
                    req = urllib.request.Request(
                        f'http://127.0.0.1:{BACKENDS[kind][1]}/models/load',
                        data=json.dumps({'model': route}).encode(),
                        headers={'Content-Type': 'application/json'},
                    )
                    try:
                        with opener.open(req, timeout=LOAD_TIMEOUT) as resp:
                            resp.read()
                    except Exception as error:
                        raise HubError(503, clean_text(str(error)), 'backend_start_failed') from error
            return
        if gpu_lock_owner():
            raise HubError(503, 'GPUs are reserved; no backend was started.', 'gpu_reserved')
        try:
            self.process = self.launch(kind, route)
        except OSError as error:
            raise HubError(503, clean_text(str(error)), 'backend_start_failed') from error
        deadline = time.monotonic() + LOAD_TIMEOUT
        while time.monotonic() < deadline:
            if self.serving(kind, route):
                self.detected = kind
                return
            if self.process is not None and self.process.poll() is not None:
                detail = clean_text(launcher_error(kind))
                raise HubError(503, f'{BACKENDS[kind][2]} could not start: {detail or "see its launcher log"}',
                               'backend_start_failed')
            progress()
            self.sleep(POLL)
        raise HubError(504, f'{BACKENDS[kind][2]} did not become ready in {LOAD_TIMEOUT // 60} minutes.',
                       'backend_start_timeout')

    def stop(self, idle=False):
        """Stop the managed backend. The idle watcher already holds the GPU and launch locks."""
        from backend_switch import stop_other_backends, read_owner
        if idle:
            stop_other_backends(ROOT, OWNER, idle=True)
            self.process = self.detected = None
            return True
        if gpu_lock_owner():
            raise HubError(503, 'GPUs are reserved; managed unloading is blocked.', 'gpu_reserved')
        START_LOCK.parent.mkdir(parents=True, exist_ok=True)
        with START_LOCK.open('a') as lock:
            os.fchmod(lock.fileno(), 0o600)
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise HubError(409, 'A backend is starting; retry after it settles.', 'backend_busy') from None
            kind = (read_owner(OWNER) or {}).get('backend') or self.kind(getattr(self.hub, 'active', None)) or self.detected
            if kind in BACKENDS:
                from inference_idle import engine_busy
                try:
                    busy = engine_busy(kind)
                except Exception as error:
                    raise HubError(409, 'Backend state is unavailable; active work was preserved.',
                                   'backend_state_unknown') from error
                if busy:
                    raise HubError(409, 'The backend is answering a direct request; unloading was deferred.',
                                   'backend_busy')
            try:
                stop_other_backends(ROOT, OWNER)
            except RuntimeError as error:
                raise HubError(503, clean_text(str(error)), 'resources_busy') from error
        self.process = self.detected = None
        return True

    def upstream(self, route, data):
        return BACKENDS[self.kind(route)][1], dict(data, model=route), {}, 86400

    # Guards and status -----------------------------------------------------------------

    def latched(self, route):
        if (LATCHES / (route + '.json')).exists():
            return True
        if self.serving is serving:
            kind = self.kind(route)
            active_kind = self.kind(getattr(self.hub, 'active', None)) or self.detected
            if kind and kind == active_kind and is_degraded(backend_health(kind, timeout=1)):
                return True
        return False

    def clear_latch(self, route):
        if gpu_lock_owner():
            raise HubError(503, 'GPUs are reserved; an explicit reload is blocked.', 'gpu_reserved')
        (LATCHES / (route + '.json')).unlink(missing_ok=True)
        if self.serving is serving:
            kind = self.kind(route)
            if kind and is_degraded(backend_health(kind, timeout=1)):
                self.stop()

    def reserved(self):
        return gpu_lock_owner()

    def activity(self, path):
        """Count inference POSTs for the ten-minute idle watcher (shared with direct backend use)."""
        import inference_idle
        if path.rstrip('/') in inference_idle.INFERENCE_POSTS:
            return inference_idle.activity.request()
        return nullcontext()

    def admitted(self, route):
        pass

    def released(self, route):
        pass

    def health(self):
        extra = {'capacity_by_backend': {kind: 1 for kind in BACKENDS}}
        if self.hub is not None and self.hub.active is None and self.detected:
            extra['active_backend'] = self.detected
        return extra

    def start_idle(self, hub):
        from inference_idle import IdleUnloader
        self.hub = hub
        return IdleUnloader(hub.unload_idle, lambda: self.kind(hub.active) or self.detected,
                            timeout=hub.idle_timeout).start()

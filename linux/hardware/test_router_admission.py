"""AMD side of the shared router: driver lifecycle, guards and the real catalog through both hops.

Generic admission, transport and HTTP contracts live in router/shared/tests (run them with
python3 hardware/test_shared_router.py). These tests use CPU fixtures only.
"""
import http.client
import ipaddress
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'dsh'))
import router_driver as rd  # noqa: E402
import shared_config  # noqa: E402
import shared_gateway  # noqa: E402
import shared_hub  # noqa: E402
import shared_transport as tr  # noqa: E402  (test_responses_api.py)
from inference_idle import Activity  # noqa: E402

CONFIG = shared_config.load(ROOT)


def until(predicate, timeout=3):
    import time
    end = time.monotonic() + timeout
    while not predicate():
        if time.monotonic() > end:
            raise AssertionError('Timed out waiting for fixture state')
        time.sleep(.005)


class Response:
    """A chunked upstream body for relay_sse tests."""
    def __init__(self, chunks):
        self.chunks = iter(chunks)

    def read1(self, _):
        return next(self.chunks, b'')


class DriverTests(unittest.TestCase):
    def setUp(self):
        self.d = rd.Driver(serving=lambda *_: True, sleep=lambda _: None)
        self.h = shared_hub.make_hub(self.d, CONFIG)

    def test_settings_keep_amd_capacity_queue_and_ports(self):
        self.assertEqual((CONFIG['api_port'], CONFIG['hub_port']), (10000, 30100))
        self.assertFalse(CONFIG['hub_requires_key'])  # local benchmark scripts call the hub directly
        self.assertEqual(self.h.max_queued, len(rd.model_catalog.catalog(ROOT)))
        self.assertEqual((self.h.max_queued_bytes, self.h.capacity, self.h.idle_timeout), (32 * 1024 * 1024, 1, 600))
        self.assertEqual(set(self.d.health()['capacity_by_backend'].values()), {1})

    def test_launcher_oserror_is_useful_sanitized_and_releases_claim(self):
        self.d.serving = lambda *_: False
        self.d.launch = Mock(side_effect=OSError('Could not execute /home/private/launcher'))
        with patch.object(rd, 'gpu_lock_owner', return_value=None):
            with self.assertRaises(shared_hub.HubError) as e:
                self.h.acquire('qwen3.8-27b-vllm')
        self.assertEqual(e.exception.code, 'backend_start_failed')
        self.assertIn('Could not execute', str(e.exception))
        self.assertNotIn('/home', str(e.exception))
        self.assertFalse(self.h.switching)

    def test_start_timeout_releases_claim(self):
        self.d.serving = lambda *_: False
        self.d.launch = lambda *_: Mock(poll=lambda: None)
        with patch.object(rd, 'gpu_lock_owner', return_value=None), patch.object(rd, 'LOAD_TIMEOUT', 0):
            with self.assertRaises(shared_hub.HubError) as e:
                self.h.acquire('qwen3.8-27b-vllm')
        self.assertEqual(e.exception.code, 'backend_start_timeout')
        self.assertFalse(self.h.switching)

    def test_gpu_reservation_is_generic_and_launch_is_not_called(self):
        self.d.serving = lambda *_: False
        self.d.launch = Mock()
        with patch.object(rd, 'gpu_lock_owner', return_value='/home/private/secret'):
            with self.assertRaises(shared_hub.HubError) as e:
                self.h.acquire('qwen3.8-27b-vllm')
        self.d.launch.assert_not_called()
        self.assertNotIn('private', str(e.exception))

    def test_cancelled_start_preserves_launched_process_and_releases_claim(self):
        process = Mock(poll=lambda: None)
        self.d.serving = lambda *_: False
        self.d.launch = Mock(return_value=process)

        def progress():
            if self.d.process is process:
                raise ConnectionResetError()
        with patch.object(rd, 'gpu_lock_owner', return_value=None):
            with self.assertRaises(ConnectionResetError):
                self.h.acquire('qwen3.8-27b-vllm', progress=progress)
        self.assertIs(self.d.process, process)
        process.terminate.assert_not_called()
        self.assertFalse(self.h.switching)
        self.assertIsNone(self.h.loading)

    def test_native_engines_refuse_legacy_completions(self):
        catalog = self.d.catalog()
        for route, entry in catalog.items():
            native = entry['backend'] in ('strata', 'maya', 'radiance')
            self.assertEqual('/v1/completions' in entry['endpoints'], not native, route)

    def test_explicit_unload_respects_reservation_busy_engine_and_launch_lock(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(rd, 'START_LOCK', Path(tmp) / 'start.lock'), \
                patch.object(rd, 'OWNER', Path(tmp) / 'owner.json'):
            (Path(tmp) / 'owner.json').write_text(json.dumps({'pid': 1, 'start': '1', 'backend': 'vllm'}))
            with patch.object(rd, 'gpu_lock_owner', return_value='someone'), \
                    patch('backend_switch.stop_other_backends') as stop:
                with self.assertRaises(shared_hub.HubError) as e:
                    self.h.unload()
                self.assertEqual(e.exception.code, 'gpu_reserved')
                stop.assert_not_called()
            with patch.object(rd, 'gpu_lock_owner', return_value=None), \
                    patch('inference_idle.engine_busy', return_value=True), \
                    patch('backend_switch.stop_other_backends') as stop:
                with self.assertRaises(shared_hub.HubError) as e:
                    self.h.unload()
                self.assertEqual((e.exception.status, e.exception.code), (409, 'backend_busy'))
                stop.assert_not_called()
            with patch.object(rd, 'gpu_lock_owner', return_value=None), \
                    patch('inference_idle.engine_busy', side_effect=OSError('no answer')), \
                    patch('backend_switch.stop_other_backends') as stop:
                with self.assertRaises(shared_hub.HubError) as e:
                    self.h.unload()
                self.assertEqual(e.exception.code, 'backend_state_unknown')
                stop.assert_not_called()
            with patch.object(rd, 'gpu_lock_owner', return_value=None), \
                    patch('inference_idle.engine_busy', return_value=False), \
                    patch('backend_switch.stop_other_backends') as stop:
                self.h.active = 'qwen3.8-27b-vllm'
                self.assertTrue(self.h.unload())
                stop.assert_called_once_with(rd.ROOT, Path(tmp) / 'owner.json')
                self.assertIsNone(self.h.active)

    def test_idle_unload_uses_existing_owned_backend_cleanup(self):
        with patch('backend_switch.stop_other_backends') as stop:
            self.h.active = 'qwen3.8-27b-vllm'
            self.assertTrue(self.h.unload_idle())
            stop.assert_called_once_with(rd.ROOT, rd.OWNER, idle=True)
        self.assertIsNone(self.h.active)

    def test_latch_clearing_is_blocked_by_a_gpu_reservation(self):
        with patch.object(rd, 'gpu_lock_owner', return_value='someone'):
            with self.assertRaises(shared_hub.HubError) as e:
                self.d.clear_latch('qwen3.8-27b-vllm')
        self.assertEqual(e.exception.code, 'gpu_reserved')


class HttpTests(unittest.TestCase):
    """The real AMD catalog and shared names through gateway -> hub -> a fixture backend."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.activity = Activity(Path(self.tmp.name))
        self.driver = rd.Driver(serving=lambda *_: True)
        self.hub = shared_hub.make_hub(self.driver, CONFIG)
        self.config = dict(CONFIG, log_requests=False)
        self.patches = [patch('inference_idle.activity', self.activity),
                        patch.object(rd, 'gpu_lock_owner', return_value='/home/private/reservation'),
                        patch.object(rd, 'backend_models', return_value=set())]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)
        self.hub_server = self.server(shared_hub.Handler)
        self.hub_server.hub, self.hub_server.config, self.hub_server.key = self.hub, self.config, ''
        self.config['hub_port'] = self.hub_server.server_port
        self.gateway = self.server(shared_gateway.Handler)
        self.gateway.key, self.gateway.config = 'fixture-external-secret', self.config
        self.gateway.allowed = [ipaddress.ip_network('127.0.0.0/8')]
        owner = self

        class Backend(BaseHTTPRequestHandler):
            def log_message(*_):
                pass

            def do_POST(inner):
                owner.headers = dict(inner.headers)
                owner.body = inner.rfile.read(int(inner.headers['Content-Length']))
                inner.send_response(owner.backend_status)
                inner.send_header('Content-Type', owner.backend_type)
                inner.send_header('Content-Length', str(len(owner.payload)))
                inner.send_header('Retry-After', '7')
                inner.end_headers()
                inner.wfile.write(owner.payload)
        self.backend = self.server(Backend)
        self.payload = b'{"model":"qwen3.8-27b-vllm","choices":[]}'
        self.backend_status, self.backend_type = 200, 'application/json'
        backends = {kind: (f, self.backend.server_port, label) for kind, (f, _, label) in rd.BACKENDS.items()}
        p = patch.dict(rd.BACKENDS, backends)
        p.start()
        self.addCleanup(p.stop)

    def server(self, handler):
        s = ThreadingHTTPServer(('127.0.0.1', 0), handler)
        s.daemon_threads = True
        threading.Thread(target=s.serve_forever, daemon=True).start()
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        return s

    def request(self, method='POST', path='/v1/chat/completions', data=None, hub=False, auth=True):
        s = self.hub_server if hub else self.gateway
        c = http.client.HTTPConnection('127.0.0.1', s.server_port, timeout=5)
        headers = {'Content-Type': 'application/json'}
        if auth:
            headers['Authorization'] = 'Bearer fixture-external-secret'
        c.request(method, path, json.dumps(data or {'model': 'qwen3.8-27b-vllm', 'messages': []})
                  if method == 'POST' else None, headers)
        r = c.getresponse()
        result = (r.status, dict(r.getheaders()), r.read())
        c.close()
        return result

    def test_health_and_catalog_never_probe_load_or_count_activity(self):
        with patch.object(self.driver, 'serving', side_effect=AssertionError('Health must not probe workers')):
            a, b = self.request('GET', '/health'), self.request('GET', '/health', hub=True)
            self.assertEqual(self.request('GET', '/v1/models')[0], 200)
        self.assertEqual(json.loads(a[2]), json.loads(b[2]))
        self.assertTrue(json.loads(a[2])['gpu_reserved'])
        self.assertNotIn(b'/home', a[2])
        self.assertFalse((Path(self.tmp.name) / 'timestamp').exists())

    def test_shared_api_names_listed_resolved_and_renamed_back(self):
        # Owner, November 26: the same model names through the API on both servers; old route ids keep working.
        shared = json.loads((ROOT / 'benchmarks/shared/models.json').read_text())
        listed = {m['id']: m['route'] for m in json.loads(self.request('GET', '/v1/models')[2])['data']}
        routes = set(rd.model_catalog.catalog(ROOT))  # a public mirror's registries may lag; check what it has
        for name, servers in shared['api_names'].items():
            if servers['amd'] in routes:
                self.assertEqual(listed[name], servers['amd'])
        self.assertEqual(len(listed), len(routes))
        self.assertEqual(json.loads(self.request('GET', '/v1/models/qwen3.8-27b-sglang')[2])['route'],
                         'qwen3.8-27b-sglang-dflash2')
        self.assertEqual(json.loads(self.request('GET', '/v1/models/qwen3.8-27b-sglang-dflash2')[2])['id'],
                         'qwen3.8-27b-sglang')
        route = 'qwen3.8-27b-sglang-dflash2'
        self.payload = json.dumps({'model': route, 'choices': []}).encode()
        for model in ('qwen3.8-27b-sglang', route):
            with self.subTest(model=model):
                status, _, data = self.request(data={'model': model, 'messages': []})
                self.assertEqual(status, 200)
                self.assertEqual(json.loads(self.body)['model'], route)
                self.assertEqual(json.loads(data)['model'], model)
        self.assertEqual(self.request(data={'model': 'kolibri-unknown', 'messages': []})[0], 404)

    def test_external_credentials_not_forwarded_and_activity_counted(self):
        status, _, _ = self.request()
        self.assertEqual(status, 200)
        self.assertNotIn('Authorization', self.headers)
        self.assertTrue((Path(self.tmp.name) / 'timestamp').exists())

    def test_retired_model_is_rejected(self):
        retired = 'qwen3.8-flash-next-unsloth-iq1_m'
        self.assertNotIn(retired, rd.model_catalog.catalog(ROOT))
        self.assertEqual(self.request(data={'model': retired, 'messages': []})[0], 404)


class EntryPointTests(unittest.TestCase):
    def test_gateway_entry_keeps_local_checks_working(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('gateway_entry', ROOT / 'network/gateway.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.CONFIG['server'], 'amd')
        self.assertEqual(set(module.catalog()), set(rd.model_catalog.catalog(ROOT)))


if __name__ == '__main__':
    unittest.main()

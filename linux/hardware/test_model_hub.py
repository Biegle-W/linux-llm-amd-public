"""Model hub: on-demand backend start/switch without a GPU, browser or real backend."""
import http.client
import importlib.util
import json
from pathlib import Path
import sys
import threading
import tempfile
import time
from http.server import ThreadingHTTPServer
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'dsh'))
import router_driver as mh
import shared_hub


def routing_catalog_fixture():
    """Exercise all routes without requiring production profiles to be enabled."""
    from model_catalog import catalog
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp); (root/'dsh').mkdir()
        sources={'models.json':[{'id':'empero','name':'Empero','context':32}],
                 'vllm-profiles.json':{'nemotron-3.5-bolt-vllm':{'name':'Bolt','context':32},'qwen3.8-27b-vllm':{'name':'Sage','context':32}},
                 'strata-profiles.json':{'qwen3.8-flash-next-iq3_xxs':{'name':'Qwen Next','context':32}},
                 'sglang-profiles.json':{'qwen-dflash':{'name':'Qwen','context':32}}}
        for name,data in sources.items(): (root/'dsh'/name).write_text(json.dumps(data))
        return catalog(root)


class FakeBackends:
    """Backends that start serving only after the hub launches them."""
    def __init__(self, running=()):
        self.running = set(running)
        self.launches = []

    def serving(self, kind, model):
        return kind in self.running

    def launch(self, kind, model):
        self.launches.append((kind, model))
        self.running = {kind}
        return Mock(poll=Mock(return_value=None))


# A non-vLLM route this checkout has (the public mirror's registries lag the private ones). It was a
# llama.cpp route until Kolibri 1.1, the last one, was retired on December 5; a Strata route stands in.
OTHER_KIND = 'strata'
OTHER = next(route for route, row in mh.model_catalog.catalog(ROOT).items() if row['backend'] == OTHER_KIND)


def make_hub(**driver):
    return shared_hub.Hub(mh.Driver(**driver), max_queued=10)


class HubTests(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(mh, 'gpu_lock_owner', return_value=None)
        patcher.start(); self.addCleanup(patcher.stop)

    def test_catalog_maps_every_active_model_to_its_backend(self):
        models = routing_catalog_fixture()
        self.assertEqual(models['nemotron-3.5-bolt-vllm']['backend'], 'vllm')
        self.assertEqual(models['qwen3.8-27b-vllm']['backend'], 'vllm')
        self.assertEqual(models['qwen3.8-flash-next-iq3_xxs']['backend'], 'strata')
        self.assertNotIn('nemotron-3.5-bolt', models)
        self.assertNotIn('qwen3.8-27b-q4', models)

    def test_serving_backend_is_used_without_launching(self):
        fake = FakeBackends(running={OTHER_KIND})
        hub = make_hub(serving=fake.serving, launch=fake.launch, sleep=lambda _: None)
        hub.acquire(OTHER); hub.release()
        self.assertEqual(fake.launches, [])
        self.assertEqual(hub.active, OTHER)

    def test_switch_waits_for_inflight_reply_then_launches(self):
        fake = FakeBackends(running={OTHER_KIND})
        hub = make_hub(serving=fake.serving, launch=fake.launch, sleep=lambda _: None)
        hub.acquire(OTHER)
        done = threading.Event()
        def other():
            hub.acquire('qwen3.8-27b-vllm'); done.set()
        thread = threading.Thread(target=other); thread.start()
        time.sleep(0.3)
        self.assertFalse(done.is_set(), 'switched while a reply was in flight')
        self.assertEqual(fake.launches, [])
        hub.release()
        thread.join(5)
        self.assertTrue(done.is_set())
        self.assertEqual(fake.launches, [('vllm', 'qwen3.8-27b-vllm')])
        self.assertEqual((hub.active, hub.inflight), ('qwen3.8-27b-vllm', 1))

    def test_gpu_lock_blocks_starting_but_not_a_serving_backend(self):
        fake = FakeBackends(running={'vllm'})
        hub = make_hub(serving=fake.serving, launch=fake.launch, sleep=lambda _: None)
        with patch.object(mh, 'gpu_lock_owner', return_value='Codex-Test'):
            hub.acquire('qwen3.8-27b-vllm'); hub.release()
            with self.assertRaises(mh.HubError) as raised:
                hub.acquire(OTHER)
        self.assertEqual(raised.exception.code, 'gpu_reserved')
        self.assertEqual(fake.launches, [])
        self.assertFalse(hub.switching)

    def test_launcher_failure_is_reported_and_hub_recovers(self):
        failed = Mock(poll=Mock(return_value=1))
        hub = make_hub(serving=lambda kind, model: False, launch=lambda kind, model: failed, sleep=lambda _: None)
        with patch.object(mh, 'launcher_error', return_value='SGLang startup failed: requires 22.75 GiB'):
            with self.assertRaises(mh.HubError) as raised:
                hub.acquire('qwen3.8-27b-sglang-dflash2')
        self.assertEqual(raised.exception.code, 'backend_start_failed')
        self.assertIn('22.75 GiB', str(raised.exception))
        self.assertEqual((hub.switching, hub.inflight), (False, 0))

    def test_native_launchers_keep_requested_model_and_guarded_child(self):
        for kind,model in [('maya','deepseek-v4.1-flash-1017-maya'),
                           ('radiance','qwen4-35b-radiance-iq8r'),
                           ('strata','deepseek-v4.1-flash-1017-strata-xs')]:
            with self.subTest(kind=kind),patch.object(mh.subprocess,'Popen') as popen, \
                    patch.object(mh, 'open_log_window') as window, \
                    patch.dict(mh.os.environ, {'LOCAL_LLM_GUI_LOGS': '1'}):
                mh.Driver()._launch(kind,model)
                args=popen.call_args.args[0]
                self.assertEqual(args[1:],[kind,'--no-browser','--model',model])
                self.assertTrue(popen.call_args.kwargs['start_new_session'])
                self.assertIs(popen.call_args.kwargs['stdout'], mh.subprocess.DEVNULL)
                window.assert_called_once_with(mh.DSH / 'logs' / f'{kind}-launcher.log',
                                               f'AMD server — {mh.BACKENDS[kind][2]}', None)

    def test_desktop_session_still_launches_headlessly_without_explicit_opt_in(self):
        for setting in ('', '0', 'true'):
            with self.subTest(setting=setting), patch.dict(mh.os.environ,
                    {'DISPLAY': ':0', 'LOCAL_LLM_GUI_LOGS': setting}), \
                    patch.object(mh, 'open_log_window') as window, \
                    patch.object(mh.subprocess, 'Popen') as popen:
                driver = mh.Driver()
                self.assertIs(driver._launch('llama', 'example'), popen.return_value)
                window.assert_not_called()
                self.assertEqual(popen.call_args.args[0], [str(mh.LAUNCHER), 'llama'])

    def test_launch_returns_guarded_backend_and_reuses_viewer_handle(self):
        viewer, child = Mock(), Mock()
        with patch.object(mh, 'open_log_window', return_value=viewer) as window, \
                patch.object(mh.subprocess, 'Popen', return_value=child) as popen, \
                patch.dict(mh.os.environ, {'LOCAL_LLM_GUI_LOGS': '1'}):
            driver = mh.Driver()
            self.assertIs(driver._launch('llama', 'example'), child)
            self.assertIs(driver._launch('llama', 'example'), child)
            self.assertIs(window.call_args.args[2], viewer)
            self.assertEqual(popen.call_args.args[0], [str(mh.LAUNCHER), 'llama'])


class HttpTests(unittest.TestCase):
    def setUp(self):
        import shared_config
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), shared_hub.Handler)
        self.server.hub = make_hub(serving=lambda *_: False, launch=Mock(), sleep=lambda _: None)
        self.server.config, self.server.key = dict(shared_config.load(ROOT), log_requests=False), ''
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close); self.addCleanup(self.server.shutdown)

    def post(self, body):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=10)
        connection.request('POST', '/v1/chat/completions', json.dumps(body), {'Content-Type': 'application/json'})
        response = connection.getresponse()
        return response.status, response.read()

    def test_unknown_model_is_rejected(self):
        status, body = self.post({'model': 'not-a-model', 'messages': []})
        self.assertEqual(status, 404)
        self.assertEqual(json.loads(body)['error']['code'], 'model_not_found')

    def test_streaming_start_failure_becomes_an_sse_error_event(self):
        with patch.object(mh, 'gpu_lock_owner', return_value='/home/private/X'):
            status, body = self.post({'model': 'qwen3.8-27b-vllm', 'stream': True, 'messages': []})
        self.assertEqual(status, 200)
        event = json.loads(body.split(b'\n\n')[0].removeprefix(b'data: '))
        self.assertEqual(event['error']['code'], 'gpu_reserved')
        self.assertNotIn(b'/home', body)
        self.assertIn(b'data: [DONE]', body)
        self.server.hub.driver.launch.assert_not_called()

    def test_models_list_every_backend_with_auto_start(self):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=10)
        with patch.object(mh.model_catalog, 'catalog', return_value=routing_catalog_fixture()), \
                patch.object(mh, 'backend_models', return_value=set()):
            connection.request('GET', '/v1/models')
            data = json.loads(connection.getresponse().read())['data']
        self.assertEqual({m['backend'] for m in data} >= {'llama', 'vllm', 'sglang', 'strata'}, True)
        self.assertTrue(all(m['auto_start'] for m in data))


if __name__ == '__main__':
    unittest.main()

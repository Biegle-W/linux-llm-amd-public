"""Offline checks for reservations, updater gates and pinned paths."""
import ast
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / p) for p in ('hardware/daily-update', 'hardware', 'dsh', 'graphics')]
import gpu_reservation
import guarded_comfy
import manual_update
import pin_runtime
import prevention_guard
import radiance_runtime
import router_driver


class Safety(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.lock = self.root / 'GPU-LOCK'

    def test_intra_backend_reservation(self):
        driver = router_driver.Driver()
        for kind in ('strata', 'maya', 'radiance'):
            with self.subTest(kind=kind), patch.object(driver, 'kind', return_value=kind), \
                    patch.object(router_driver, 'backend_models', return_value=['next']), \
                    patch.object(router_driver, 'backend_health', return_value={'active_model': 'old', 'status': 'ok'}), \
                    patch.object(router_driver, 'GPU_LOCK', self.lock), patch.object(router_driver.opener, 'open') as http:
                self.lock.write_text('{"owner":"another"}')
                with self.assertRaises(router_driver.HubError) as raised:
                    driver.ensure('next', None)
                self.assertEqual((raised.exception.status, raised.exception.code), (503, 'gpu_reserved'))
                http.assert_not_called()
                self.lock.unlink()
                driver.ensure('next', None)
                http.assert_called_once()

    def test_owned_task_only(self):
        with patch.dict(os.environ, LOCAL_LLM_TASK_OWNER='mine'):
            for data in ('{}', 'bad', '{"owner":"other"}'):
                self.lock.write_text(data)
                with self.assertRaises(RuntimeError):
                    gpu_reservation.check_reservation(self.lock)
            self.lock.write_text('{"owner":"mine"}')
            gpu_reservation.check_reservation(self.lock)

    def test_hold_survives_missing_boot_id(self):
        self.lock.write_text('{"owner":"mine"}')
        with patch.object(prevention_guard, 'boot_id', return_value='unknown'):
            prevention_guard.latch_fault(self.lock, 'mine', 'test', 'thermal')
        self.assertEqual(json.loads(self.lock.read_text())['owner'], 'watchdog-fault-test')
        with patch.object(Path, 'read_text', side_effect=OSError):
            self.assertEqual(prevention_guard.boot_id(), 'unknown')

    def test_failed_latch_is_visible(self):
        self.lock.write_text('{"owner":"mine"}')
        with patch.object(prevention_guard, 'durable', side_effect=OSError('full')), \
                contextlib.redirect_stderr(io.StringIO()) as log, self.assertRaises(OSError):
            prevention_guard.latch_fault(self.lock, 'mine', 'test', 'thermal')
        self.assertIn('GPU-LOCK', log.getvalue())

    def test_optimized_guards(self):
        for name in ('guarded_stage', 'manual_update'):
            tree = ast.parse((ROOT / 'hardware/daily-update' / (name + '.py')).read_text())
            self.assertFalse(any(isinstance(n, ast.Assert) for n in ast.walk(tree)))

    def test_stage_tag(self):
        for tag in ('', '..', 'a..b', 'a/b', '$(id)', 'bad;cmd'):
            with self.assertRaises(ValueError):
                manual_update.stage_of('strata', tag)
        self.assertEqual(manual_update.stage_of('strata', 'test-1.2').name, 'test-1.2')

    def test_comfy_errors(self):
        from urllib.error import HTTPError
        with patch.object(guarded_comfy.LOCAL_HTTP, 'open', side_effect=HTTPError('local', 500, '', {}, None)):
            with self.assertRaises(HTTPError):
                guarded_comfy.unload_idle_hub_backend()
        with patch.object(guarded_comfy, 'GPU_LOCK', self.lock), patch.object(os, 'write', side_effect=OSError):
            with self.assertRaises(OSError):
                guarded_comfy.claim_gpu_lock()
            self.assertFalse(self.lock.exists())

    def test_desktop_order(self):
        script = (ROOT / 'graphics/start-comfy-desktop').read_text()
        self.assertLess(script.index('exec "$app"'), script.index('if [[ -e "$repo/hardware/generated/GPU-LOCK'))
        self.assertLess(script.index('os.O_EXCL'), script.index('trap cleanup_desktop_lock EXIT'))
        self.assertLess(script.index('trap cleanup_desktop_lock EXIT'), script.index('torch.cuda.device_count'))
        subprocess.run(['bash', '-n'], input=script, text=True, check=True)

    def test_scratch_detection(self):
        (self.root / 'dsh').mkdir()
        p = self.root / 'dsh/routes.json'
        p.write_text(json.dumps({'exe': '/other/tree/hardware/generated/radiance-new/bin/radiance',
                                 'evidence': 'hardware/generated/trial/report',
                                 'args': ['hardware/generated/strata-next/bin']}))
        with patch.object(pin_runtime, 'DSH', p.parent):
            self.assertEqual(len(pin_runtime.references()), 2)
        self.assertEqual(pin_runtime.unit_of(pin_runtime.GEN / 'radiance-new/bin/radiance'), 'radiance-new')

    def test_atomic_yaml(self):
        with patch.object(radiance_runtime, 'ROOT', self.root):
            radiance_runtime.worker_args('demo', {'valid': True})
            path = self.root / 'dsh/logs/demo.yaml'
            old = path.read_bytes()
            with patch('yaml.safe_dump', side_effect=OSError), self.assertRaises(OSError):
                radiance_runtime.worker_args('demo', {})
            self.assertEqual(path.read_bytes(), old)
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_radiance_limits_and_bundle(self):
        from contextlib import ExitStack
        import hashlib
        import resource
        mod = radiance_runtime
        model = next(iter(mod.LAYOUTS))
        weights = self.root / 'weights'
        weights.write_bytes(b'weights')
        kernels = self.root / 'radiance_home/kernels'
        kernels.mkdir(parents=True)
        binary = self.root / 'radiance'
        bundle = kernels.parent / 'kernels.rkb'
        for item in (binary, bundle, kernels / 'libr3d.so'):
            item.write_bytes(b'fixture')
        digest = hashlib.sha256(b'fixture').hexdigest()
        row = {'size': weights.stat().st_size, 'mtime_ns': weights.stat().st_mtime_ns}
        cfg = {'models': {model: {'model': str(weights)}}}
        with ExitStack() as stack:
            stack.enter_context(patch.multiple(mod, PIN=self.root, BINARY=binary, SHA256=digest,
                                               R3D_SHA256=digest, RKB_SHA256=digest))
            for key, value in [('profiles', {model: row}), ('configuration', cfg),
                               ('require_inference_kernel', None), ('amd_devices', None),
                               ('ensure_model_paths', None)]:
                stack.enter_context(patch.object(mod, key, return_value=value))
            getlimit = stack.enter_context(patch.object(resource, 'getrlimit'))
            for limit in (12 * 1024**3, 16 * 1024**3, resource.RLIM_INFINITY):
                getlimit.return_value = (limit, limit)
                self.assertEqual(mod.require_radiance(model, True), cfg)
            getlimit.return_value = (1024, 1024)
            with self.assertRaisesRegex(RuntimeError, 'memlock'):
                mod.require_radiance(model, True)
            getlimit.return_value = (12 * 1024**3,) * 2
            bundle.write_bytes(b'changed')
            with self.assertRaisesRegex(RuntimeError, 'bundle'):
                mod.require_radiance(model, True)

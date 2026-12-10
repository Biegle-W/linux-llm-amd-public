#!/usr/bin/env python3
"""Unit tests for Phase 2 guard, hub driver, storage symlink, and ComfyUI lock hardening."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'dsh'), str(ROOT / 'hardware'), str(ROOT / 'hardware/daily-update'), str(ROOT / 'graphics')]
import fault_hold_policy as fhp  # noqa: E402
import guarded_comfy  # noqa: E402
import router_driver as rd  # noqa: E402
import shared_storage as storage  # noqa: E402
from strata_memory import MemoryGuard  # noqa: E402


class Phase2HardeningTests(unittest.TestCase):
    def test_memory_guard_resets_missing_counter_on_healthy_sample(self):
        g = MemoryGuard()
        cards = [{'free': 1024**3}, {'free': 1024**3}]
        self.assertIsNone(g.check(2 * 1024**3, 0, 0, None))
        self.assertIsNone(g.check(2 * 1024**3, 0, 0, None))
        self.assertEqual(g.missing, 2)
        self.assertIsNone(g.check(2 * 1024**3, 0, 0, cards))
        self.assertEqual(g.missing, 0)
        self.assertIsNone(g.check(2 * 1024**3, 0, 0, None))
        self.assertEqual(g.missing, 1)

    def test_fault_hold_policy_distinguishes_clean_deadline_watchdog(self):
        base = {'status': 'failed', 'owned_cgroups_empty': True, 'runner_exited': True, 'remaining_KFD_clients': []}
        # Clean phase deadline with no cleanup_errors releases the lock.
        r_deadline = dict(base, watchdog_fault={'status': 'latched', 'reason': 'model loading deadline', 'cleanup_errors': []})
        self.assertEqual(fhp.fault_evidence(r_deadline), [])
        self.assertFalse(fhp.needs_fault_hold(r_deadline))
        # Cleanup error or supervisor crash holds.
        r_err = dict(base, watchdog_fault={'status': 'latched', 'reason': 'model loading deadline', 'cleanup_errors': ['scope:err']})
        self.assertTrue(fhp.needs_fault_hold(r_err))
        r_dead = dict(base, watchdog_fault={'status': 'latched', 'reason': 'supervisor process ended or changed identity', 'cleanup_errors': []})
        self.assertTrue(fhp.needs_fault_hold(r_dead))

    def test_router_driver_detects_degraded_backend_health(self):
        with patch.object(rd, 'backend_models', return_value={'glm-5.3-flash-maya'}), \
             patch.object(rd, 'backend_health', return_value={'status': 'degraded', 'memory_fault': 'VRAM low'}):
            self.assertFalse(rd.serving('maya', 'glm-5.3-flash-maya'))
            d = rd.Driver()
            d.detected = 'maya'
            self.assertTrue(d.latched('glm-5.3-flash-maya'))
        with patch.object(rd, 'backend_models', return_value={'glm-5.3-flash-maya'}), \
             patch.object(rd, 'backend_health', return_value={'status': 'ok', 'active_model': 'glm-5.3-flash-maya'}):
            self.assertTrue(rd.serving('maya', 'glm-5.3-flash-maya'))
            d = rd.Driver()
            self.assertTrue(d.loaded('glm-5.3-flash-maya'))
            self.assertFalse(d.loaded('deepseek-v4.1-flash-1017-maya-unsloth-q1'))

    def test_shared_storage_follows_symlinks_under_internal_stream_models(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            internal = root / 'models/streaming'
            nvme = root / 'nvme'
            nvme_models = nvme / 'LLM-Models'
            internal.mkdir(parents=True)
            nvme_models.mkdir(parents=True)
            real_weight = nvme_models / 'GLM/shard.gguf'
            real_weight.parent.mkdir(parents=True)
            real_weight.write_bytes(b'x')
            link = internal / 'shard.gguf'
            os.symlink(real_weight, link)
            with patch.object(storage, 'INTERNAL_STREAM_MODELS', internal), \
                 patch.object(storage, 'NEW_STREAM_SHARED', nvme), \
                 patch.object(storage, 'NEW_STREAM_MODELS', nvme_models), \
                 patch.object(storage, 'ensure_model_drive') as ensure:
                storage.ensure_model_paths([link])
            ensure.assert_called_once_with(nvme, nvme_models, storage.NEW_STREAM_UUID, 'new streaming NVMe')

    def test_comfy_gpu_lock_claim_and_release(self):
        with tempfile.TemporaryDirectory() as td:
            lock = Path(td) / 'GPU-LOCK'
            with patch.object(guarded_comfy, 'GPU_LOCK', lock):
                guarded_comfy.claim_gpu_lock()
                data = json.loads(lock.read_text())
                self.assertEqual(data['owner'], 'comfyui')
                self.assertEqual(data['pid'], os.getpid())
                with self.assertRaises(SystemExit):
                    guarded_comfy.claim_gpu_lock()
                guarded_comfy.release_gpu_lock()
                self.assertFalse(lock.exists())


if __name__ == '__main__':
    unittest.main()

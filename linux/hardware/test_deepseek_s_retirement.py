"""Catalog and download invariants for retaining XS without a full S installation."""
import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'dsh'))
from model_catalog import catalog

class Retirement(unittest.TestCase):
    def test_maya_1214_context_matches_sealed_launch_and_catalog(self):
        from qualified_native_runtime import config_fingerprint
        from model_catalog import public_catalog
        route = public_catalog(ROOT)['deepseek-v4.1-flash-maya']
        self.assertEqual(route['context_length'], 131072)
        self.assertEqual(route['route'], 'deepseek-v4.1-flash-1214-maya-atomic-iq1_m')
        dsh = ROOT / 'dsh'
        registry = json.loads((dsh / 'qualified-native-profiles.json').read_text())
        cfg = json.loads((dsh / (route['route'] + '-profile.json')).read_text())
        self.assertEqual(cfg['args'][cfg['args'].index('--max-context') + 1], '131072')
        self.assertEqual(config_fingerprint(cfg), registry['profiles'][route['route']]['config_sha256'])
        self.assertEqual(catalog(ROOT)['glm-5.3-flash-maya']['context_length'], 32768)

    def test_both_xs_aliases_remain_and_retired_s_cannot_be_selected(self):
        models = catalog(ROOT)
        self.assertEqual(len(models), 12)  # Includes the AMD-only Radiance, Nano and Glimmer routes.
        for model in ['kolibri-1.1-iq4_xs', 'ripple-65b-vllm']:  # retired by owner Dec 5, weights kept
            self.assertNotIn(model, models)
        for model in ['empero-qwen3.8-35b-a3b', 'nemotron-3.5-bolt-vllm', 'inkling-2-mini-q8', 'inkling-2-mini-sq-20-strata']:  # retired by owner Nov 23, weights kept
            self.assertNotIn(model, models)
        for model in ['flint-40b-a2.5b', 'ornith-1.5-122b', 'sage-a1.5']:  # removed by owner Nov 11
            self.assertNotIn(model, models)
        # Old XS backing was deleted Nov 2 (044d689): both XS aliases stay registered but disabled,
        # as do both 1017 Unsloth routes after the 1214 migration.
        registry = {**json.loads((ROOT / 'dsh/maya-profiles.json').read_text()),
                    **json.loads((ROOT / 'dsh/strata-profiles.json').read_text())}
        for model in ['deepseek-v4.1-flash-1017-maya', 'deepseek-v4.1-flash-1017-strata-xs']:
            self.assertIn(model, registry)
            self.assertIs(registry[model].get('enabled'), False)
            self.assertTrue(registry[model].get('disabled_reason'))
            self.assertNotIn(model, models)
        self.assertIn('deepseek-v4.1-flash-1214-maya-atomic-iq1_m', models)
        from model_catalog import resolve
        self.assertEqual(resolve('deepseek-v4.1-flash-maya', ROOT), 'deepseek-v4.1-flash-1214-maya-atomic-iq1_m')
        self.assertIsNone(resolve('deepseek-v4.1-flash-strata', ROOT))
        self.assertNotIn('deepseek-v4.1-flash-1017-maya-unsloth-q1', models)
        self.assertNotIn('deepseek-v4.1-flash-1017-strata-unsloth-q1', models)
        for model in ['deepseek-v4.1-flash-1017-maya-s', 'deepseek-v4.1-flash-1017-strata-s']:
            self.assertNotIn(model, models)
            self.assertNotIn(model, registry)

    def test_active_manifest_keeps_shared_engram_and_excludes_retired_assets(self):
        files = [row['file'] for row in json.loads((ROOT / 'maya/models.json').read_text())['files']]
        s = [name for name in files if '/Maya-S/' in name]
        self.assertEqual(len(s), 2)
        self.assertTrue(any('00005-of-00006.gguf' in name for name in s))
        self.assertTrue(any('00006-of-00006.gguf' in name for name in s))
        self.assertFalse(any(name.endswith('/dspark.bin') or name.endswith('/dspark.json') for name in files))
        self.assertTrue(any(name.endswith('/dspark-xs2.bin') for name in files))
        old = json.loads((ROOT / 'maya/deepseek-s-rollback-models.json').read_text())
        self.assertEqual(old['status'], 'retired'); self.assertEqual(old['files'], [])
        self.assertTrue(old['historical_files'])

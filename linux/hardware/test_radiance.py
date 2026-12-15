"""Offline checks for the AMD-only production layouts."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'dsh'))
import inference_idle
import model_catalog
import radiance_runtime as rad


class RadianceTests(unittest.TestCase):
    def test_pinned_profiles(self):
        self.assertEqual(set(rad.profiles()), set(rad.LAYOUTS))
        for name, profile in rad.profiles().items():
            self.assertEqual(model_catalog.resolve(name), name)
            config = rad.configuration(name, profile)
            self.assertEqual(config['server'], {'host': '127.0.0.1', 'port': 30041})
            row = config['models'][name]
            self.assertEqual((row['tp'], row['cards']), (2, [0, 1]))
            self.assertEqual(row['max-model-len'], 131072)
            self.assertEqual(row['kv-cache-dtype'], 'bf16')
            self.assertEqual(row['ngram-placement'], 'ram')
            self.assertEqual(row['p2p'], 'off' if name.endswith('iq8r') else 'on')
            self.assertNotIn('hardware/generated', row['model'])
            with self.assertRaises(RuntimeError):
                rad.configuration(name, dict(profile, p2p='auto'))
            with self.assertRaises(RuntimeError):
                rad.configuration(name, dict(profile, weights='other.rad'))

    def test_busy_and_unknown_state_prevent_unload(self):
        with patch.object(inference_idle, 'read_json', return_value={'busy': True}):
            self.assertTrue(inference_idle.engine_busy('radiance'))
        with patch.object(inference_idle, 'read_json', return_value={}):
            with self.assertRaises(ValueError):
                inference_idle.engine_busy('radiance')

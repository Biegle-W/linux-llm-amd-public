import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'dsh'))
from qualified_native_runtime import MIN_RESERVE_MIB, config_fingerprint


class NanoProfile(unittest.TestCase):
    def test_profile_keeps_its_seal_and_tested_placement(self):
        model = 'mistral-5-nano-maya'
        cfg = json.loads((ROOT / 'dsh' / (model + '-profile.json')).read_text())
        record = json.loads((ROOT / 'dsh/qualified-native-profiles.json').read_text())['profiles'][model]
        entry = json.loads((ROOT / 'dsh/maya-profiles.json').read_text())[model]
        args = cfg['args']
        value = lambda flag: args[args.index(flag) + 1]
        self.assertEqual(cfg['model_name'], model)
        self.assertEqual(record['binary_relative'], 'build-hip/maya-nemochonk')
        self.assertEqual((record['family'], cfg['gpu'], cfg['parallel']), ('maya', [0, 1], 1))
        self.assertEqual((value('--gpus'), int(value('--max-context'))), ('0,1', entry['context']))
        self.assertGreaterEqual(float(value('--reserve-gb')) * 1024, MIN_RESERVE_MIB)
        self.assertEqual(Path(value('--model')).parent, Path(record['pack']))
        self.assertNotIn('--tp', args)
        self.assertEqual(cfg['local_validation']['config_sha256'], record['config_sha256'])
        if record['status'] == 'passed':  # the public reference copy is unsealed by design
            self.assertEqual(config_fingerprint(cfg), record['config_sha256'])


if __name__ == '__main__':
    unittest.main()

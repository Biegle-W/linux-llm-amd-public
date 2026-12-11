import hashlib, importlib.util, json, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'dsh'))
from qualified_native_runtime import config_fingerprint  # noqa: E402


def load_module():
    spec = importlib.util.spec_from_file_location('pin_runtime_test', ROOT / 'hardware/pin_runtime.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PinRuntime(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        build = self.root / 'hardware/generated/strata-0299-2026-12-31'
        (build / 'build-hip').mkdir(parents=True)
        (build / 'Strata/terminal/data').mkdir(parents=True)
        self.binary = build / 'build-hip/strata'
        self.binary.write_bytes(b'engine')
        self.profile_data = build / 'Strata/terminal/data/expert-profile.bin'
        self.profile_data.write_bytes(b'profile')
        (self.root / 'dsh').mkdir()
        self.cfg = {'model_name': 'm', 'exe': str(self.binary), 'cwd': str(build / 'Strata/terminal'),
                    'args': ['--expert-profile', str(self.profile_data)], 'local_validation': {}}
        self.cfg['local_validation']['config_sha256'] = config_fingerprint(self.cfg)
        self.write('strata-m-profile.json', self.cfg)
        st = self.profile_data.stat()
        self.registry = {'schema_version': 1, 'profiles': {'m': {
            'status': 'passed', 'family': 'strata-qwen', 'binary': str(self.binary),
            'binary_sha256': hashlib.sha256(b'engine').hexdigest(), 'control': str(build / 'Strata/terminal'),
            'config_sha256': config_fingerprint(self.cfg),
            'backing_identity': {str(self.profile_data): {
                'bytes': st.st_size, 'mtime_ns': st.st_mtime_ns, 'inode': st.st_ino, 'device': st.st_dev,
                'sha256': hashlib.sha256(b'profile').hexdigest()}}}}}
        self.write('qualified-strata-qwen-profiles.json', self.registry)
        self.mod = load_module()

    def write(self, name, data):
        (self.root / 'dsh' / name).write_text(json.dumps(data, indent=2) + '\n')

    def read(self, name):
        return json.loads((self.root / 'dsh' / name).read_text())

    def test_pin_copies_repoints_and_carries_seals(self):
        self.assertEqual(self.mod.pin(False, check_busy=False, root=self.root), 0)
        pinned = self.root / 'runtimes/strata-0299-2026-12-31'
        cfg, record = self.read('strata-m-profile.json'), self.read('qualified-strata-qwen-profiles.json')['profiles']['m']
        self.assertEqual(cfg['exe'], str(pinned / 'build-hip/strata'))
        self.assertEqual(record['binary'], cfg['exe'])
        self.assertEqual(record['control'], cfg['cwd'])
        self.assertEqual(record['config_sha256'], config_fingerprint(cfg))
        self.assertEqual(cfg['local_validation']['config_sha256'], config_fingerprint(cfg))
        key = str(pinned / 'Strata/terminal/data/expert-profile.bin')
        self.assertEqual(record['backing_identity'][key]['inode'], Path(key).stat().st_ino)
        self.assertTrue(self.binary.exists(), 'the scratch copy is never deleted')
        self.assertEqual(self.mod.check(), 0)
        self.assertEqual(self.mod.pin(False, check_busy=False, root=self.root), 0)  # idempotent

    def test_seal_mismatch_changes_nothing(self):
        self.registry['profiles']['m']['binary_sha256'] = '0' * 64
        self.write('qualified-strata-qwen-profiles.json', self.registry)
        before = {p.name: p.read_text() for p in (self.root / 'dsh').iterdir()}
        with self.assertRaises(SystemExit):
            self.mod.pin(False, check_busy=False, root=self.root)
        self.assertEqual(before, {p.name: p.read_text() for p in (self.root / 'dsh').iterdir()})

    def test_unsealed_config_stays_unsealed(self):
        self.registry['profiles']['m']['config_sha256'] = 'stale'
        self.write('qualified-strata-qwen-profiles.json', self.registry)
        self.mod.pin(False, check_busy=False, root=self.root)
        self.assertEqual(self.read('qualified-strata-qwen-profiles.json')['profiles']['m']['config_sha256'], 'stale')


if __name__ == '__main__':
    unittest.main()

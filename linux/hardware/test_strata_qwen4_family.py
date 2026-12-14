"""Admission and asset checks for pinned one-card and TP2 Qwen4 profiles."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'dsh'))
import strata_runtime

GIB = 1024**3


def config():
    return {'backend': 'hip', 'gpu': [0], 'parallel': 1, 'worker_swap_max_bytes': None,
            'minimum_host_ram_gib': 48, 'tokenizer': '/t',
            'env': {'ROCR_VISIBLE_DEVICES': '0,1', 'HIP_VISIBLE_DEVICES': '0,1'},
            'args': ['--pack', '/m/p', '--native', '/m/n.gguf', '--ple-gguf', '/m/s2.gguf', '--expert-profile', '/m/e.bin',
                     '--max-context', '131072', '--vram-reserve-mib', '512', '--spec', '2']}


class Qwen4Family(unittest.TestCase):
    def test_assets(self):
        names = [str(p) for p in strata_runtime.qwen4_weight_assets(config())]
        self.assertEqual(names, ['/m/n.gguf', '/m/s2.gguf', '/m/e.bin', '/m/p/dense.bin', '/m/p/index.txt',
                                 '/m/p/native_experts.txt', '/t/tokenizer.json', '/t/chat_template.jinja',
                                 '/t/vocab.json', '/t/merges.txt'])

    def test_one_card_profile_is_admitted(self):
        strata_runtime.check_qwen4_config(config(), 63 * GIB, 40 * GIB)

    def test_other_settings_are_refused(self):
        for change in ({'gpu': [1]}, {'gpu': [0, 1]}, {'parallel': 2}, {'backend': 'cuda'}, {'arch': 'hy4flash'},
                       {'worker_swap_max_bytes': 1}, {'env': {}}):
            with self.subTest(change=change), self.assertRaises(RuntimeError):
                strata_runtime.check_qwen4_config(dict(config(), **change), 63 * GIB, 40 * GIB)
        for extra in (['--mtp', '/m/mtp', '--mtp', '/m/mtp2'], ['--spec', '4'], ['--gpu', '1'], ['--mtp=/m/mtp']):
            with self.subTest(extra=extra), self.assertRaises(RuntimeError):
                cfg = config(); cfg['args'] = cfg['args'] + extra
                strata_runtime.check_qwen4_config(cfg, 63 * GIB, 40 * GIB)

    def test_mtp_drafter_is_admitted_and_sealed(self):
        cfg = config(); cfg['args'] = cfg['args'] + ['--spec-min-p', '0.5', '--mtp', '/m/mtp']
        strata_runtime.check_qwen4_config(cfg, 63 * GIB, 40 * GIB)
        self.assertIn('/m/mtp/experts.bin', [str(p) for p in strata_runtime.qwen4_weight_assets(cfg)])

    def test_dflash2_drafter_is_admitted_and_sealed(self):
        cfg = config(); cfg['args'] = cfg['args'][:-2]
        cfg.update(drafting='dflash2', draft_model='/m/d.pack', draft_tap='block-input', cwd='/c')
        strata_runtime.check_qwen4_config(cfg, 63 * GIB, 40 * GIB)
        names = [str(p) for p in strata_runtime.qwen4_weight_assets(cfg)]
        self.assertEqual(names[-2:], ['/m/d.pack', '/c/data/draft_vocab.bin'])
        for change in ({'draft_tap': 'output'}, {'draft_model': ''}, {'user_args': ['--spec', '8']},
                       {'args': cfg['args'] + ['--spec', '6']}, {'args': cfg['args'] + ['--mtp', '/m/mtp']},
                       {'args': cfg['args'] + ['--draft-conf', '0.2']}):
            with self.subTest(change=change), self.assertRaises(RuntimeError):
                strata_runtime.check_qwen4_config(dict(cfg, **change), 63 * GIB, 40 * GIB)
        with self.assertRaises(RuntimeError):
            strata_runtime.check_qwen4_config(dict(config(), draft_model='/m/d.pack'), 63 * GIB, 40 * GIB)

    def test_ram_floor(self):
        with self.assertRaises(RuntimeError):
            strata_runtime.check_qwen4_config(config(), 40 * GIB, 30 * GIB)

    def test_tp2_layout_is_exact(self):
        profile = json.loads((ROOT / 'dsh/strata-profiles.json').read_text())['qwen4-35b-strata']
        cfg = json.loads((ROOT / 'dsh' / profile['config']).read_text())
        self.assertEqual(cfg['gpu'], [0, 1])
        strata_runtime.check_qwen4_config(cfg, 63 * GIB, 48 * GIB)
        for change in ({'gpu': [0]}, {'gpu': [1, 0]}, {'layer_split': '19'},
                       {'split_skip_if_fits': True}, {'user_args': []}, {'drafting': 'mtp'},
                       {'env': dict(cfg['env'], GPU_MAX_HW_QUEUES='4')},
                       {'args': cfg['args'][:-1]}, {'args': cfg['args'] + ['--tensor-parallel=1']},
                       {'args': cfg['args'] + ['--tensor-parallel', '2']},
                       {'args': cfg['args'][:-2] + ['1', '--kv-grow']},
                       {'args': [v if v != '2048' else '512' for v in cfg['args']]}):
            with self.subTest(change=change), self.assertRaises(RuntimeError):
                strata_runtime.check_qwen4_config(dict(cfg, **change), 63 * GIB, 48 * GIB)

    def test_catalog_entry_is_updateable_and_sealed(self):
        profile = json.loads((ROOT / 'dsh/strata-profiles.json').read_text())['qwen4-35b-strata']
        self.assertEqual(profile['family'], 'qwen4')
        self.assertTrue(profile['qualified_qwen_package'])
        self.assertNotIn('manual_runtime_pin', profile)
        cfg = json.loads((ROOT / 'dsh' / profile['config']).read_text())
        self.assertEqual(cfg['model_name'], 'qwen4-35b-strata')
        self.assertEqual((cfg['drafting'], cfg['draft_tap']), ('dflash2', 'block-input'))
        self.assertNotIn('--mtp', cfg['args'])
        record = json.loads((ROOT / 'dsh/qualified-strata-qwen-profiles.json').read_text())['profiles']['qwen4-35b-strata']
        self.assertNotIn('manual_runtime_pin', record)
        runtime = json.loads((ROOT / 'dsh/qwen4-35b-strata-runtime.json').read_text())
        self.assertEqual(runtime['engine_commit'], cfg['engine_upstream']['commit'])
        self.assertEqual(runtime['engine_files_sha256']['engine/strata'], record['binary_sha256'])
        self.assertEqual((record['family'], record['binary'], record['control']), ('strata-qwen', cfg['exe'], cfg['cwd']))


if __name__ == '__main__':
    unittest.main()

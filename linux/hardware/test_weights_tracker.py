#!/usr/bin/env python3
"""Unit tests for hardware/weights_tracker.py."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'hardware'))
import weights_tracker as wt  # noqa: E402


class WeightsTrackerTests(unittest.TestCase):
    def test_strings_splits_pipe_delimiter(self):
        line = 'foo|pack /opt/models/Maya/pack|ctx 32768|bar'
        got = list(wt.strings(line))
        self.assertEqual(got, ['/opt/models/Maya/pack'])

    def test_expand_compat_bf16_ignores_missing_provenance(self):
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / 'pack-trunk40'
            pack.mkdir()
            present = Path(td) / 'real-shard-00001-of-00002.gguf'
            present.write_bytes(b'x')
            (pack / 'compat-bf16.json').write_text(json.dumps({
                'source': '/nonexistent/nvidia/models/qwen4/trunk40.gguf',
                'local': str(present),
            }))
            (pack / 'vram-late.txt').write_text(f'a|pack {pack}|ctx 32768\n')
            got = wt.expand(pack)
            self.assertNotIn('/nonexistent/nvidia/models/qwen4/trunk40.gguf', got)
            self.assertIn(str(present), got)
            self.assertIn(str(pack), got)
            self.assertFalse(any('|ctx' in p for p in got))

    def test_multihop_symlink_expansion_and_strata_sibling(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            nvme = root / 'nvme' / 'LLM-Models'
            ds_real = nvme / 'DeepSeek' / 'UD-IQ1_S'
            ds_real.mkdir(parents=True)
            shard = ds_real / 'model-00002-of-00005.gguf'
            shard.write_bytes(b'x')

            ink_dir = nvme / 'Inkling'
            ink_dir.mkdir(parents=True)
            strata_file = ink_dir / 'Inkling.strata'
            strata_file.write_bytes(b'x')
            dflash = ink_dir / 'dflash2.safetensors'
            dflash.write_bytes(b'x')

            pack = root / 'models' / 'streaming' / 'Maya' / 'DS' / 'pack'
            pack.mkdir(parents=True)
            ud_dir = root / 'models' / 'streaming' / 'DS' / 'UD-IQ1_S'
            ud_dir.mkdir(parents=True)
            os.symlink(shard, ud_dir / shard.name)
            (pack / 'ds4.txt').write_text(f'model_dir {ud_dir}\n')

            dsh = root / 'dsh'
            dsh.mkdir()
            (dsh / 'maya-profiles.json').write_text(json.dumps({
                'ds-route': {'enabled': True, 'config': 'ds-cfg.json'}
            }))
            (dsh / 'ds-cfg.json').write_text(json.dumps({'args': ['--pack', str(pack)]}))
            (dsh / 'strata-profiles.json').write_text(json.dumps({
                'ink-route': {'enabled': True, 'config': 'ink-cfg.json'}
            }))
            (dsh / 'ink-cfg.json').write_text(json.dumps({'args': ['--native', str(strata_file)]}))

            with patch.object(wt, 'ROOT', root), \
                 patch.object(wt, 'MODEL_ROOTS', [root / 'models', nvme]), \
                 patch.dict('sys.modules', {'model_catalog': type('M', (), {
                     'BACKENDS': {'maya': ('maya-profiles.json',), 'strata': ('strata-profiles.json',)}
                 })()}):
                refs, _ = wt.references()
                files = [
                    {'path': str(shard), 'mount': str(root), 'bytes': 10**9, 'allocated': 10**9, 'mtime': '2026-12-09'},
                    {'path': str(strata_file), 'mount': str(root), 'bytes': 10**9, 'allocated': 10**9, 'mtime': '2026-12-09'},
                    {'path': str(dflash), 'mount': str(root), 'bytes': 10**9, 'allocated': 10**9, 'mtime': '2026-12-09'},
                ]
                with patch.object(wt, 'runtime_texts', return_value={}):
                    classified, missing = wt.classify(files, refs)

            by_path = {f['path']: f for f in classified}
            self.assertEqual(by_path[str(shard)]['status'], 'in use')
            self.assertEqual(by_path[str(strata_file)]['status'], 'in use')
            self.assertEqual(by_path[str(dflash)]['status'], 'in use')
            self.assertEqual(missing, [])
            self.assertIn('.strata', wt.WEIGHT_EXT)


if __name__ == '__main__':
    unittest.main()

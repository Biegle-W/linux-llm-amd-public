"""Offline check of the Qwen4 TP2 draft-head workaround. Never starts an engine."""
import argparse
import copy
import importlib
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

KEY = 'STRATA_DF2_HEAD_SPLIT'
ROOT = Path(__file__).resolve().parents[2]


def candidate(profile):
    if (profile.get('model_name') != 'qwen4-35b-strata'
            or profile.get('gpu') != [0, 1] or profile.get('drafting') != 'dflash2'
            or profile['engine_upstream'].get('commit') != '1789baa73c1d6b7ed44a33dec9100a8548fd95cb'):
        raise ValueError('Expected the reviewed Qwen4 TP2 DFlash2 profile')
    result = copy.deepcopy(profile)
    result['env'][KEY] = '0'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control', type=Path, help='Trusted pinned Strata control directory')
    args = parser.parse_args()
    profile = json.loads((ROOT / 'dsh/strata-qwen4-35b-a3b-tp2-profile.json').read_text())
    proposed = candidate(profile)
    sys.path[:0] = [str(args.control.resolve()), str(ROOT / 'dsh')]
    server = importlib.import_module('serve.server')
    from qualified_native_runtime import config_fingerprint
    from strata_runtime import check_qwen4_config
    check_qwen4_config(proposed, 64 * 1024**3, 54 * 1024**3, check_available=False)
    baseline = copy.deepcopy(profile)
    baseline['env'].pop(KEY, None)
    if config_fingerprint(baseline) == config_fingerprint(proposed):
        raise RuntimeError('Qualification does not cover the split setting')
    for value in (None, '1', '0'):
        with patch.dict(os.environ):
            os.environ.pop(KEY, None)
            if value is not None:
                os.environ[KEY] = value
            for offline in (False, True):
                before = server.child_env(baseline, offline=offline)
                after = server.child_env(proposed, offline=offline)
                if after != {**before, KEY: '0'} or after.get('HIP_VISIBLE_DEVICES') != '0,1':
                    raise RuntimeError('Unexpected engine environment')
    print('Qwen4 TP2 profile and six child environment checks passed')


if __name__ == '__main__':
    main()

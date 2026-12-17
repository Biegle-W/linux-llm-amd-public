#!/usr/bin/env python3
"""Version-controlled manual engine update CLI (replaces ad-hoc ~/tune scripts).

Supports Maya (via daily_update.Maya) and packaged upstream Strata (v0.2.x:
strata, strata-inkling, strata-hy4 for Flash-Next, Inkling 2 Mini 2-GPU, and Hy4-Flash;
qwen4-35b-strata is checked separately and uses the RDNA3 build process).

Subcommands:
  check                        Check upstream versions vs production (read-only)
  prepare <engine> --tag TAG   Isolated CPU build in a fresh stage folder (no GPU use)
  gpu <engine> --tag TAG       Guarded GPU parity + provisional install + strict DSH tool check
  finalize <engine> --tag TAG  Promote passed candidate and clear provisional recovery marker
  rollback <engine> --tag TAG  Restore production from the stage's backup/rollback copy
"""
from pathlib import Path
import argparse
import re
from shlex import quote
import datetime
import json
import os
import shutil
import subprocess
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'hardware/daily-update'), str(ROOT / 'hardware'), str(ROOT / 'dsh')]
import daily_update as builders  # noqa: E402
import nightly  # noqa: E402
from short_cases import write, run_case  # noqa: E402

STRATA_REPO = 'https://github.com/Niko1221/Strata.git'
STRATA_ROUTES = (
    ('qwen3.8-flash-next-iq3_xxs', 'strata-iq3-upstream-profile.json'),
    ('inkling-2-mini-sq-20-strata-2gpu', 'strata-inkling-sq20-2gpu-profile.json'),
    ('hy4-flash-sq-64-strata', 'strata-hy4-flash-sq64-2gpu-profile.json'),
)


def rocwmma_include_dir():
    for cand in (ROOT / 'llm-tools/rocwmma/library/include',
                 Path.home() / 'tune/rdna3/dl/rocwmma/library/include'):
        if cand.is_dir():
            return cand
    raise RuntimeError('rocWMMA headers missing (expected llm-tools/rocwmma/library/include)')


def stage_of(engine, tag):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', tag) or '..' in tag:
        raise ValueError('Expected a single safe stage tag')
    if engine == 'strata':
        return ROOT / 'hardware/generated' / tag
    return builders.WORK / tag / engine


def set_provisional(engine, stage, tag):
    state = builders.load_state()
    state['provisional'] = {'engine': engine, 'stage': str(stage), 'tag': tag,
                            'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    builders.save_state(state)


def clear_provisional(engine=None):
    state = builders.load_state()
    prov = state.get('provisional')
    if prov and (engine is None or prov.get('engine') == engine):
        state.pop('provisional', None)
        builders.save_state(state)


def check_upstream():
    for key in ('maya', 'llama'):
        e = nightly.engines()[key]
        cur = e.current()
        lat = e.latest()
        status = 'CURRENT' if cur == lat else 'UPDATE'
        print(f'{key:10s} {status:8s} current={cur[:12]} latest={lat[:12]}')
    cfg = json.loads((ROOT / 'dsh/strata-iq3-upstream-profile.json').read_text())
    cur_tag = cfg.get('engine_upstream', {}).get('tag', 'unknown')
    out = subprocess.check_output(['git', 'ls-remote', '--tags', '--sort=-v:refname', STRATA_REPO],
                                  text=True, timeout=30)
    tags = [line.split('refs/tags/', 1)[1] for line in out.splitlines()
            if 'refs/tags/v0.' in line and not line.endswith('^{}')]
    lat_tag = tags[0] if tags else 'unknown'
    status = 'CURRENT' if cur_tag == lat_tag else 'UPDATE'
    print(f'{"strata":10s} {status:8s} current={cur_tag:12s} latest={lat_tag:12s}')
    qwen = json.loads((ROOT / 'dsh/qwen4-35b-strata-runtime.json').read_text())
    current = qwen['engine_commit']
    head = subprocess.check_output(
        ['git', 'ls-remote', '--exit-code', 'https://github.com/nicejunjie/Strata-rdna3.git', 'refs/heads/main'],
        text=True, timeout=30).split()[0]
    status = 'CURRENT' if current == head else 'UPDATE'
    print(f'{"qwen4":10s} {status:8s} current={current[:12]} latest={head[:12]} (Strata-rdna3)')


def prepare_maya(tag):
    e = nightly.engines()['maya']
    st = stage_of('maya', tag)
    st.mkdir(parents=True, exist_ok=False)
    plan = {'engine': 'maya', 'current': e.current(), 'latest': e.latest(),
            'models': e.models(), 'stage': str(st), 'manual': True}
    if plan['current'] == plan['latest']:
        raise RuntimeError('Maya is already current at ' + plan['current'][:12])
    write(st / 'plan.private.json', plan)
    print('building maya', plan['current'][:12], '->', plan['latest'][:12], flush=True)
    e.prepare(st, plan['latest'], st / 'build.private.log')
    print('build ok:', st, flush=True)


def prepare_strata(tag, git_ref):
    st = stage_of('strata', tag)
    st.mkdir(parents=True, exist_ok=False)
    src = st / 'Strata'
    subprocess.run(['git', 'clone', '--depth', '1', '--branch', git_ref, STRATA_REPO, str(src)], check=True)
    commit = subprocess.check_output(['git', '-C', str(src), 'rev-parse', 'HEAD'], text=True).strip()
    build = st / 'build-hip'
    toolchain = ROOT / 'llm-tools/cuda-build'
    hip_flags = (f'--gcc-install-dir={toolchain}/lib/gcc/x86_64-conda-linux-gnu/14.4.0 '
                 f'--sysroot={toolchain}/x86_64-conda-linux-gnu/sysroot')
    rocwmma = rocwmma_include_dir()
    script = f"""set -euo pipefail
source {quote(str(ROOT))}"/hardware/rocm-env.sh"
export CC={quote(str(toolchain))}"/bin/x86_64-conda-linux-gnu-cc"
export CXX={quote(str(toolchain))}"/bin/x86_64-conda-linux-gnu-c++"
export LD_LIBRARY_PATH={quote(str(toolchain))}"/lib:$LD_LIBRARY_PATH"
cmake -S {quote(str(src))}"/engine" -B {quote(str(build))} -G Ninja -DCMAKE_BUILD_TYPE=Release \\
  -DSTRATA_ENABLE_CUDA=OFF -DSTRATA_ENABLE_HIP=ON -DSTRATA_BUILD_TESTS=OFF \\
  -DSTRATA_Q6K_EXPERTS=ON -DSTRATA_BUILD_INKLING2=ON -DSTRATA_BUILD_HY4=ON \\
  -DCMAKE_HIP_ARCHITECTURES=gfx1100 -DGGML_CCACHE=OFF \\
  -DSTRATA_ROCWMMA_INCLUDE_DIR={quote(str(rocwmma))} \\
  -DCMAKE_HIP_COMPILER="$ROCM_PATH/llvm/bin/clang++" \\
  -DCMAKE_HIP_COMPILER_ROCM_ROOT="$ROCM_PATH" \\
  -DCMAKE_HIP_FLAGS={quote(str(hip_flags))} -DCMAKE_PREFIX_PATH="$ROCM_PATH" \\
  -DCMAKE_EXE_LINKER_FLAGS="-Wl,-rpath-link,/usr/lib/x86_64-linux-gnu"
nice -n 10 cmake --build {quote(str(build))} --target strata -j 6
nice -n 10 cmake --build {quote(str(build))} --target strata-hy4 -j 6
"""
    with (st / 'build.private.log').open('w') as log:
        subprocess.run(['bash', '-c', script], stdout=log, stderr=subprocess.STDOUT, check=True)
        # strata-inkling requires -no-pie on gfx1100; build and relink if needed.
        ink_rc = subprocess.run(
            ['bash', '-c', f'source {quote(str(ROOT))}"/hardware/rocm-env.sh"; '
                           f'export LD_LIBRARY_PATH={quote(str(toolchain))}"/lib:$LD_LIBRARY_PATH"; '
                           f'nice -n 10 cmake --build {quote(str(build))} --target strata-inkling -j 6'],
            stdout=log, stderr=subprocess.STDOUT,
        ).returncode
        if ink_rc != 0 and not (build / 'src/inkling2/strata-inkling').is_file():
            # A Ninja dry run prints a progress label, not the linker command.
            commands = subprocess.check_output(
                [str(toolchain / 'bin/ninja'), '-C', str(build), '-t', 'commands', 'src/inkling2/strata-inkling'],
                text=True,
            )
            relink = commands.splitlines()[-1]
            if ' -o src/inkling2/strata-inkling ' not in relink or '-O3 -DNDEBUG' not in relink:
                raise RuntimeError('Could not locate strata-inkling link command')
            cmd = relink.replace('-O3 -DNDEBUG', '-O3 -DNDEBUG -no-pie', 1)
            subprocess.run(['bash', '-c', f'source {quote(str(ROOT))}"/hardware/rocm-env.sh"; '
                                          f'export LD_LIBRARY_PATH={quote(str(toolchain))}"/lib:$LD_LIBRARY_PATH"; '
                                          f'cd {quote(str(build))} && exec bash -e -c "$1"', 'relink', cmd],
                           stdout=log, stderr=subprocess.STDOUT, check=True)
    for exe in (build / 'strata', build / 'src/inkling2/strata-inkling', build / 'strata-hy4'):
        if not exe.is_file():
            raise RuntimeError('Missing built Strata binary: ' + str(exe))
    write(st / 'plan.private.json', {'engine': 'strata', 'tag': git_ref, 'commit': commit,
                                     'stage': str(st), 'models': [m for m, _ in STRATA_ROUTES]})
    print('strata build ok:', git_ref, commit[:12], st, flush=True)


def gpu_maya(tag):
    st = stage_of('maya', tag)
    from resource_policy import scope_limits
    limits = scope_limits()
    spec = {'purpose': 'Manual engine update maya', 'prevention': True, 'timeout': 43200,
            'runner_memory_max': str(limits['memory.max']), 'minimum_available_GiB': 1,
            'command': [sys.executable, '-B', str(Path(__file__).resolve()), 'inner', 'maya', '--tag', tag],
            'env': {'LOCAL_LLM_SWAP_POLICY': 'loading-swap-v5', 'BUILD_JOBS': '2',
                    'PYTHONPATH': os.pathsep.join([str(ROOT / 'hardware/daily-update'), str(ROOT / 'hardware'), str(ROOT / 'dsh')])},
            'watchdog_limits': {'heartbeat_seconds': 30, 'load_seconds': 7200, 'first_token_seconds': None,
                                'prefill_seconds': 1800, 'request_seconds': 1800, 'idle_seconds': 20, 'cleanup_seconds': 15}}
    write(st / 'update.stage.private.json', spec)
    nightly.phase(st, 'update')
    rc = subprocess.run([sys.executable, '-B', str(ROOT / 'hardware/daily-update/guarded_stage.py'), str(st), 'update']).returncode
    guard = json.loads((st / 'update.guard.private.json').read_text())
    print('guard rc', rc, 'status', guard['status'], 'cgroups_empty', guard.get('owned_cgroups_empty'),
          'kfd', guard.get('remaining_KFD_clients'))
    if rc != 0 or guard['status'] != 'passed':
        # Ensure failed guarded runs never leave a candidate installed.
        e = nightly.engines()['maya']
        if (st / 'rollback').exists():
            e.rollback(st, st / 'guard-fail-rollback.private.log')
        clear_provisional('maya')
        return 1
    return 0


def inner_maya(tag):
    e = nightly.engines()['maya']
    st = stage_of('maya', tag)
    plan = json.loads((st / 'plan.private.json').read_text())
    (st / 'result').mkdir(exist_ok=True)
    result = {'engine': e.name, 'from': plan['current'], 'to': plan['latest'],
              'models': plan['models'], 'status': 'starting', 'result': 'starting'}
    installed = False
    try:
        if e.current() != plan['current'] or e.models() != plan['models']:
            raise RuntimeError('production changed since prepare')
        nightly.phase(st, 'update')
        e.check(st, st / 'parity.private.log')
        nightly.phase(st, 'update')
        set_provisional('maya', st, tag)
        installed = True
        e.install(st, plan['latest'], st / 'install.private.log')
        cases = {}
        for m in plan['models']:
            nightly.phase(st, 'update')
            cases[m] = run_case(getattr(e, 'routing_kind', e.kind), m, st / ('case-' + m), st, 'update')
        nightly.verify_cases(plan['models'], cases)
        result.update(status='passed-awaiting-review', result='passed-awaiting-review', cases=cases)
    except BaseException as error:
        result.update(status='failed', result='failed', detail=type(error).__name__ + ': ' + str(error),
                      traceback=traceback.format_exc())
        if installed:
            e.rollback(st, st / 'rollback.private.log')
            clear_provisional('maya')
            result['rolled_back'] = True
            result['current_after_rollback'] = e.current()
            os.environ.pop('LOCAL_LLM_UPDATE_CANDIDATE', None)
    write(st / 'result/result.private.json', result)
    if 'LOCAL_LLM_UPDATE_CANDIDATE' in os.environ:
        write(st / 'candidate-token.private.json', {'token': os.environ['LOCAL_LLM_UPDATE_CANDIDATE']})
    nightly.phase(st, 'update', 'cleanup')
    return 0 if result['status'] == 'passed-awaiting-review' else 1


def finalize_maya(tag):
    e = nightly.engines()['maya']
    st = stage_of('maya', tag)
    plan = json.loads((st / 'plan.private.json').read_text())
    res = json.loads((st / 'result/result.private.json').read_text())
    if 'passed-awaiting-review' not in (res.get('status'), res.get('result')):
        raise RuntimeError(f'Unverified stage: {res}')
    tok = st / 'candidate-token.private.json'
    if tok.exists():
        os.environ['LOCAL_LLM_UPDATE_CANDIDATE'] = json.loads(tok.read_text())['token']
    e.finalize(st, plan['latest'], 'Manual update: strict short-tool checks passed, reviewed by hand')
    if e.current() != plan['latest']:
        raise RuntimeError('Installed Maya revision differs from the validated plan')
    state = builders.load_state()
    state.pop('provisional', None)
    state['engines']['maya'] = {'production': plan['latest'], 'promoted': datetime.date.today().isoformat(),
                                'policy': 'manual-short-tools', 'models': plan['models'],
                                'evidence': str(st.relative_to(ROOT))}
    builders.save_state(state)
    res.update(status='promoted', result='promoted')
    write(st / 'result/result.private.json', res)
    print('promoted maya', plan['latest'][:12])


def rollback_engine(engine, tag):
    if engine == 'maya':
        e = nightly.engines()['maya']
        st = stage_of('maya', tag)
        e.rollback(st, st / 'manual-rollback.private.log')
        clear_provisional('maya')
        print('maya current:', e.current())
    elif engine == 'strata':
        st = stage_of('strata', tag)
        backup = st / 'promote-before'
        if not backup.is_dir():
            raise RuntimeError('No Strata rollback backup found in ' + str(backup))
        for f in backup.iterdir():
            if f.is_file():
                shutil.copy2(f, ROOT / 'dsh' / f.name)
        clear_provisional('strata')
        print('restored Strata configs from', backup)
    else:
        raise RuntimeError('Unsupported engine: ' + engine)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('check')
    for name in ('prepare', 'gpu', 'inner', 'finalize', 'rollback'):
        p = sub.add_parser(name)
        p.add_argument('engine', choices=('maya', 'strata'))
        p.add_argument('--tag', required=True, help='Fresh stage folder tag (e.g. 2026-12-10T-maya or strata-0230-2026-12-10)')
        if name == 'prepare':
            p.add_argument('--ref', help='Git tag/branch for strata (e.g. v0.2.30)')
    args = ap.parse_args()
    os.chdir(ROOT)
    if args.cmd == 'check':
        check_upstream()
        return 0
    if args.engine == 'maya':
        return {'prepare': prepare_maya, 'gpu': gpu_maya, 'inner': inner_maya,
                'finalize': finalize_maya, 'rollback': lambda t: rollback_engine('maya', t)}[args.cmd](args.tag) or 0
    if args.cmd == 'prepare':
        if not args.ref:
            ap.error('prepare strata requires --ref (e.g. --ref v0.2.30)')
        prepare_strata(args.tag, args.ref)
        return 0
    if args.cmd == 'rollback':
        rollback_engine('strata', args.tag)
        return 0
    raise SystemExit('For strata gpu/finalize, promote seals in a fresh backup and run one strict route check per stage.')


if __name__ == '__main__':
    raise SystemExit(main())

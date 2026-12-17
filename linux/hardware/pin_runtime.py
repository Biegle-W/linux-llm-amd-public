#!/usr/bin/env python3
"""Keep live engines out of the scratch area: copy them to runtimes/ and repoint the routes.

Owner, December 11 2026 ("do both", after the December 9 audit): every live AMD route ran its engine,
control code and tokenizer straight from dated build folders under hardware/generated/, the scratch area
that also holds test runs and is the obvious thing to clear when the disk fills. NVIDIA's Flash-Next broke
exactly that way after its December 5 clean-up. A pinned runtime lives under runtimes/ (never scratch).

  python3 hardware/pin_runtime.py check     # exit 1 if any route setting still points into hardware/generated/
  python3 hardware/pin_runtime.py pin       # copy each referenced build into runtimes/ and repoint (dry run: --dry-run)

`pin` keeps the path below hardware/generated/ (hardware/generated/strata-0229-2026-12-08 becomes
runtimes/strata-0229-2026-12-08), copies with cp -a, checks every sealed binary, control file and backing file
byte for byte, then rewrites the paths in dsh/*.json. Seals that matched before are moved with it: config
fingerprints (registries and local_validation) and the backing identities of moved files (new inode, same
sha256). A seal that did not match before is left as it was. Nothing is deleted; the scratch copies stay until
someone removes them. Refuses while hardware/generated/GPU-LOCK exists or a route worker is running.
"""
from pathlib import Path
import argparse, hashlib, json, os, re, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'dsh'))
from qualified_native_runtime import config_fingerprint  # noqa: E402

GEN = ROOT / 'hardware/generated'
PIN = ROOT / 'runtimes'
DSH = ROOT / 'dsh'
REGISTRIES = ('qualified-native-profiles.json', 'qualified-strata-qwen-profiles.json')
GEN_RE = re.compile(r'''(?:[^\s"':=]*?/)?hardware/generated/[^"\s:]+''')
# The unit that is copied for a referenced path: a whole Strata build folder, or one engine source tree
# inside a daily-update stage (its logs, rollback copies and case folders stay in scratch).
UNIT_RES = (re.compile(r'^(radiance-[^/]+)'),
            re.compile(r'^(strata-[^/]+)'),
            re.compile(r'^(daily-update/[^/]+/[^/]+/(?:source|src|llama\.cpp))'),
            re.compile(r'^(daily-update/[^/]+/llama/llama\.cpp)'))


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text())


def dump(path, data):
    tmp = path.with_name(path.name + '.pin-tmp')
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    os.replace(tmp, path)


def profile_files():
    return sorted(p for p in DSH.glob('*.json') if p.name not in ('package.json', 'package-lock.json'))


def without_evidence(obj):
    obj.pop('evidence', None)
    return obj


def references():
    refs = {}
    for path in profile_files():
        # Historical evidence lives in scratch and is never executed or pinned.
        content = json.dumps(json.loads(path.read_text(), object_hook=without_evidence))
        for hit in GEN_RE.findall(content):
            refs.setdefault(hit, set()).add(path.name)
    return refs


def unit_of(path):
    if not Path(path).is_relative_to(GEN) or '..' in Path(path).parts:
        raise SystemExit(f'Review nonlocal or relative scratch reference before pinning: {path}')
    rel = Path(path).relative_to(GEN).as_posix()
    for pattern in UNIT_RES:
        m = pattern.match(rel)
        if m:
            return m.group(1)
    raise SystemExit(f'No pin rule for {path}; add one to UNIT_RES before pinning it.')


def busy():
    if (GEN / 'GPU-LOCK').exists():
        return 'hardware/generated/GPU-LOCK is held'
    out = subprocess.run(['pgrep', '-af', r'launch-backend\.py|strata-router\.py|maya-router\.py|radiance-[^/\s]+/bin/radiance|strata-dsv41|build-hip/(maya|strata)'],
                         capture_output=True, text=True).stdout
    workers = [line for line in out.splitlines() if 'pin_runtime' not in line]
    return 'route worker running: ' + workers[0][:120] if workers else None


def copy_unit(unit, dry):
    src, dst = GEN / unit, PIN / unit
    if dst.exists():
        print('already pinned:', dst.relative_to(ROOT))
        return
    print('copy', src.relative_to(ROOT), '->', dst.relative_to(ROOT))
    if dry:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + '.pin-partial')
    if tmp.exists():
        raise SystemExit(f'Leftover partial copy {tmp}; remove it by hand after checking it.')
    subprocess.run(['cp', '-a', '--', str(src), str(tmp)], check=True)
    os.rename(tmp, dst)


def moved(path, units):
    for unit in units:
        base = str(GEN / unit)
        if path == base or path.startswith(base + '/'):
            return str(PIN / unit) + path[len(base):]
    return None


def rewrite(text, units):
    for unit in sorted(units, key=len, reverse=True):
        text = re.sub(re.escape(str(GEN / unit)) + r'(?=[/"\s:]|$)', str(PIN / unit), text)
    return text


def verify_same(old, new):
    if Path(old).is_file() and sha256(old) != sha256(new):
        raise SystemExit(f'Copy differs from the original: {new}')


def use_root(root):
    """Point the module at another checkout (tests pass a temporary root)."""
    global ROOT, GEN, PIN, DSH
    ROOT = Path(root)
    GEN, PIN, DSH = ROOT / 'hardware/generated', ROOT / 'runtimes', ROOT / 'dsh'


def pin(dry, check_busy=True, root=None):
    if root is not None:
        use_root(root)
    reason = busy() if check_busy else None
    if reason:
        raise SystemExit('Not pinning now: ' + reason)
    refs = references()
    if not refs:
        print('nothing to pin: no route setting points into hardware/generated/')
        return 0
    units = sorted({unit_of(p) for p in refs})
    for unit in units:
        copy_unit(unit, dry)
    if dry:
        for p, files in sorted(refs.items()):
            print(' ', p, '->', moved(p, units), sorted(files))
        return 0
    for p in refs:  # every referenced file must exist and match at its new place
        verify_same(p, moved(p, units))
    # Build every new file in memory first and write them only when all seals check out, so a failure
    # never leaves a profile repointed without its registry (the route would then be refused).
    writes, fp_map, staged = {}, {}, {}
    for path in profile_files():
        if path.name in REGISTRIES:
            continue
        before = path.read_text()
        after = rewrite(before, units)
        if after != before:
            fp_map[config_fingerprint(json.loads(before))] = config_fingerprint(json.loads(after))
            staged[path] = json.loads(after)
    for path, data in staged.items():
        lv = data.get('local_validation')
        if isinstance(lv, dict) and lv.get('config_sha256') in fp_map:
            lv['config_sha256'] = fp_map[lv['config_sha256']]
        writes[path] = data
    for name in REGISTRIES:
        path = DSH / name
        if not path.exists():
            continue
        data = json.loads(rewrite(path.read_text(), units))
        for model, record in data.get('profiles', {}).items():
            if record.get('config_sha256') in fp_map:
                record['config_sha256'] = fp_map[record['config_sha256']]
            binary = record.get('binary')
            if binary and record.get('binary_sha256') and binary.startswith(str(PIN) + '/'):
                if sha256(binary) != record['binary_sha256']:
                    raise SystemExit(f'{model}: pinned binary does not match its seal; nothing changed')
            identities = record.get('backing_identity', {})
            for key in list(identities):
                if not key.startswith(str(PIN) + '/'):
                    continue
                ident, st = identities[key], os.stat(key)
                if ident.get('sha256') and sha256(key) != ident['sha256']:
                    raise SystemExit(f'{model}: pinned file {key} does not match its seal; nothing changed')
                if st.st_size != ident.get('bytes'):
                    raise SystemExit(f'{model}: pinned file {key} changed size; nothing changed')
                ident.update(inode=st.st_ino, device=st.st_dev, mtime_ns=st.st_mtime_ns)
        writes[path] = data
    for path, data in writes.items():
        dump(path, data)
        print('repointed', path.relative_to(ROOT))
    left = references()
    if left:
        raise SystemExit('Still pointing into hardware/generated/: ' + ', '.join(sorted(left)))
    print('pinned:', ', '.join(units))
    return 0


def check():
    refs = references()
    for p, files in sorted(refs.items()):
        print('scratch path in route settings:', p, sorted(files))
    if refs:
        print('Run: python3 hardware/pin_runtime.py pin   (when no route is loaded and no GPU-LOCK is held)')
        return 1
    print('ok: no route setting points into hardware/generated/')
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('check')
    p = sub.add_parser('pin')
    p.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    return check() if args.cmd == 'check' else pin(args.dry_run)


if __name__ == '__main__':
    raise SystemExit(main())

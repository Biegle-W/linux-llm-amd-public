#!/usr/bin/env python3
"""Unused-weights tracker (owner request, November 8 2026). Read-only: never deletes, loads or moves anything.

Finds every model weight file on the local drives, matches it against the routes the hub can serve
(dsh/model_catalog.py backends, each row's config, the llama-server presets dsh/models-*.ini) and the
graphics manifests, and writes a private report to hardware/generated/WEIGHTS-TRACKER.{md,json}. Statuses:
  in use       - referenced by an enabled route, a llama preset or the graphics manifests
  disabled     - referenced only by a disabled route
  staged       - listed in graphics/staged-weight-locations.json (not runtime-allowed)
  check        - not referenced by a route, but its folder or name appears in a runtime file
  unused       - referenced nowhere
  app-managed  - inside another application's own folders (browser models etc.); not counted
"Stray" means outside the model folders (for example work folders or caches).
Also flags any drive at or above the 90% storage limit (alert once per crossing with --notify).
Usage: weights_tracker.py [--notify] [--quiet]
"""
import argparse, datetime, json, os, re, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'hardware/generated'
HOME = Path.home()
MEDIA = Path('/run/media') / HOME.name
WEIGHT_EXT = {'.gguf', '.safetensors', '.bin', '.pt', '.pth', '.ckpt', '.onnx', '.strata', '.rad'}
ARCHIVE_SUFFIXES = ('.tar', '.tar.zst', '.tar.gz', '.tgz', '.zip', '.7z', '.tar.xz')
MIN_BYTES = 100 * 1024**2
ARCHIVE_MIN = 1024**3
SKIP_PARTS = {'site-packages', '.git', 'node_modules', '__pycache__'}
MODEL_ROOTS = [ROOT / 'models', MEDIA / 'sharedSATA1/GGUF-Models', MEDIA / 'sharedSATA1/vLLM-Models',
               MEDIA / 'sharedSATA1/Graphics-Models', MEDIA / 'sharedNVME1/LLM-Models']
RUNTIME_TEXT_EXT = {'.json', '.py', '.sh', '.service', '.toml', '.yaml', '.yml', '.conf', '.env', '.ini'}
SHARD = re.compile(r'-\d{5}-of-\d{5}(\.gguf|\.safetensors)$')
GENERIC = re.compile(r'^(model|weights|pytorch_model|diffusion_pytorch_model|adapter_model|consolidated)\b', re.I)
# Keys holding history or install metadata, not paths a route loads (e.g. a stale installer.model_dir).
META_KEY = re.compile(r'install|qualif|evidence|^logs?$|_log$|validat|reason|^notes?$|history|provenance|backup|previous|removed|superseded', re.I)
APP_DIRS = [HOME / '.config', HOME / '.cache', HOME / '.local/share', Path('/usr'), Path('/opt'), Path('/var'), Path('/snap')]
APP_KEEP = [HOME / '.cache/huggingface', HOME / '.local/share/Trash']
IDLE = ('unused', 'check', 'disabled')
MAX_USE = 0.90  # storage rule: keep every drive below 90% used (same limit as dsh/shared_storage.py)


def use_of(d): return d['used'] / max(1, d['used'] + d['free'])  # like df: root-reserved space counts as unavailable


def gb(n): return round(n / 1e9, 1)


def warn(msg): print('warning:', msg, file=sys.stderr)


def load_json(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError) as e:
        warn(f'{p}: {e}'); return None


def drives():
    try:
        rows = json.loads(subprocess.run(['lsblk', '-J', '-b', '-o', 'NAME,SIZE,MODEL,FSTYPE,MOUNTPOINTS,TYPE'],
                                         capture_output=True, text=True).stdout)['blockdevices']
    except (ValueError, KeyError, OSError) as e:
        warn(f'lsblk: {e}'); rows = []
    out = []
    for disk in rows:
        if disk.get('type') != 'disk':
            continue
        for part in disk.get('children') or []:
            for mp in part.get('mountpoints') or []:
                if not mp or mp.startswith('/boot') or mp == '[SWAP]':
                    continue
                try:
                    st = os.statvfs(mp)
                except OSError as e:
                    warn(f'{mp}: {e}'); continue
                total, avail, bfree = st.f_blocks * st.f_frsize, st.f_bavail * st.f_frsize, st.f_bfree * st.f_frsize
                out.append({'mount': mp, 'device': '/dev/' + part['name'], 'model': (disk.get('model') or '').strip(),
                            'fs': part.get('fstype'), 'size': total, 'used': total - bfree, 'free': avail,
                            'reserved': bfree - avail})
    return out


def scan(mounts):
    weights, archives = [], []
    for m in mounts:
        try:
            mdev = os.stat(m).st_dev
        except OSError:
            continue
        for dirpath, dirnames, filenames in os.walk(m, onerror=lambda e: None):
            if m == '/' and dirpath == '/':
                dirnames[:] = [d for d in dirnames if d not in ('proc', 'sys', 'dev', 'run', 'snap', 'tmp')]
            dirnames[:] = [d for d in dirnames if d not in SKIP_PARTS]
            for d in list(dirnames):
                try:
                    if os.lstat(os.path.join(dirpath, d)).st_dev != mdev:
                        dirnames.remove(d)
                except OSError:
                    dirnames.remove(d)
            for f in filenames:
                low = f.lower()
                is_w, is_a = Path(low).suffix in WEIGHT_EXT, low.endswith(ARCHIVE_SUFFIXES)
                if not (is_w or is_a):
                    continue
                p = os.path.join(dirpath, f)
                try:
                    st = os.lstat(p)
                except OSError:
                    continue
                if not os.path.isfile(p) or os.path.islink(p) or st.st_size < (MIN_BYTES if is_w else ARCHIVE_MIN):
                    continue
                (weights if is_w else archives).append(
                    {'path': p, 'mount': m, 'bytes': st.st_size, 'allocated': st.st_blocks * 512,
                     'mtime': datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d')})
    return weights, archives


def strings(obj, key=''):
    if META_KEY.search(key):
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings(v, str(k))
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v, key)
    elif isinstance(obj, str):
        for part in obj.replace('=', ' ').replace(',', ' ').replace('|', ' ').replace(':/', ' /').split():
            part = part.strip('"\'').rstrip('/')
            if part.startswith('/') and part.count('/') >= 3:
                yield part


def containers():
    out = {str(ROOT), str(HOME), str(MEDIA)} | {str(r) for r in MODEL_ROOTS}
    try:
        out |= {str(c) for c in MEDIA.iterdir()}
    except OSError:
        pass
    stream = ROOT / 'models/streaming'
    if stream.is_dir():
        out |= {str(stream)} | {str(c) for c in stream.iterdir() if c.is_dir()}
    return out


def expand(path):
    """Paths a referenced folder points at: symlink targets and absolute paths in its small manifests (pack ds4.txt etc.)."""
    p = Path(path); out = set()
    try:
        if not p.is_dir():
            return out
        for c in list(p.iterdir())[:500]:
            if c.is_symlink():
                out.add(os.path.realpath(c))
            elif c.is_file() and c.suffix in ('.txt', '.json') and c.stat().st_size < 1_000_000:
                if c.suffix == '.json':
                    parsed = load_json(c)
                    found_paths = set(strings(parsed)) if parsed is not None else set()
                else:
                    found_paths = set(strings(c.read_text(errors='ignore')))
                if c.name == 'compat-bf16.json':
                    # compat-bf16.json records conversion provenance; keep only paths that exist locally.
                    found_paths = {fp for fp in found_paths if os.path.exists(fp)}
                out |= found_paths
    except OSError:
        pass
    return out


def resolve_dir(d):
    p = Path(d)
    if p.is_absolute():
        return p
    for cand in [ROOT / d, *(m / d for m in sorted(MEDIA.glob('*')))]:
        if cand.is_dir():
            return cand
    return ROOT / d


def references():
    """Returns (refs, live): refs are weight references; live are every path an enabled route names (engines, sources)."""
    refs, live = [], []
    try:
        sys.path.insert(0, str(ROOT / 'dsh'))
        from model_catalog import BACKENDS
    except Exception as e:  # noqa: BLE001 - a broken catalog must not stop the report
        warn(f'model_catalog: {e}'); BACKENDS = {}
    cont = containers()
    llama_enabled = {}
    for backend, spec in BACKENDS.items():
        filename = spec[0]
        src = load_json(ROOT / 'dsh' / filename) if (ROOT / 'dsh' / filename).exists() else None
        if src is None:
            continue
        rows = src if isinstance(src, list) else [{**v, 'id': k} for k, v in src.items() if isinstance(v, dict)]
        for row in rows:
            if not isinstance(row, dict) or 'id' not in row:
                continue
            enabled = bool(row.get('enabled', backend != 'maya'))
            if backend == 'llama':
                llama_enabled[row['id']] = enabled
            objs = [row]
            cfg = row.get('config')
            if isinstance(cfg, str) and (ROOT / 'dsh' / cfg).exists():
                c = load_json(ROOT / 'dsh' / cfg)
                if c is not None:
                    objs.append(c)
            found = {s for o in objs for s in strings(o)} - cont
            if backend == 'radiance':
                from shared_storage import NEW_STREAM_MODELS
                found.add(str(NEW_STREAM_MODELS / 'Radiance-Qwen4' / row['weights']))
            frontier = set(found)
            visited = set()
            for _ in range(4):
                nxt = set()
                for s in frontier:
                    if s in visited:
                        continue
                    visited.add(s)
                    nxt |= (expand(s) - cont)
                    # Strata 0.2.23+ auto-loads sibling dflash2.safetensors beside a .strata weight file.
                    if Path(s).suffix.lower() == '.strata':
                        sib = Path(s).parent / 'dflash2.safetensors'
                        if sib.exists():
                            nxt.add(str(sib))
                nxt -= found
                if not nxt:
                    break
                found |= nxt
                frontier = nxt
            for s in found:
                refs.append({'path': s, 'route': row['id'], 'backend': backend, 'kind': 'enabled' if enabled else 'disabled',
                             'removed': bool(row.get('weights_removed'))})
                if enabled:
                    live.append((s, row['id']))
    # llama-server presets: the actual model/mmproj/draft paths llama routes load.
    rt = load_json(ROOT / 'dsh/llama-runtime.json') if (ROOT / 'dsh/llama-runtime.json').exists() else None
    active = set((rt or {}).get('models', [])) - set((rt or {}).get('paused_models', {}) or {})
    for ini in sorted((ROOT / 'dsh').glob('models-*.ini')):
        try:
            lines = ini.read_text().splitlines()
        except OSError as e:
            warn(f'{ini}: {e}'); continue
        sec = None
        for line in lines:
            line = line.split(';', 1)[0].split('#', 1)[0].strip()
            if line.startswith('[') and line.endswith(']'):
                sec = line[1:-1].strip(); continue
            if not sec or sec == '*' or '=' not in line:
                continue
            enabled = llama_enabled.get(sec, sec in active)
            for s in set(strings(line.split('=', 1)[1])) - cont:
                refs.append({'path': s, 'route': sec, 'backend': 'llama-preset', 'kind': 'enabled' if enabled else 'disabled',
                             'removed': False})
                if enabled:
                    live.append((s, sec))
    man = ROOT / 'graphics/MANIFEST.json'
    d = load_json(man) if man.exists() else None
    if isinstance(d, dict):
        base = resolve_dir(d.get('directory', '/'))
        def paths(o):
            if isinstance(o, dict):
                if isinstance(o.get('path'), str):
                    yield o['path']
                for v in o.values():
                    yield from paths(v)
            elif isinstance(o, list):
                for v in o:
                    yield from paths(v)
        for rel in paths(d):
            refs.append({'path': str(base / rel), 'route': 'graphics', 'backend': 'graphics', 'kind': 'enabled', 'removed': False})
    for yml in sorted((ROOT / 'graphics').rglob('extra_model_paths.yaml')):
        base = None
        try:
            lines = yml.read_text().splitlines()
        except OSError as e:
            warn(f'{yml}: {e}'); continue
        for line in lines:
            line = line.split('#', 1)[0].rstrip()
            if not line.strip() or ':' not in line:
                continue
            if not line.startswith(' '):
                base = None; continue
            key, val = (x.strip() for x in line.split(':', 1))
            if key == 'base_path':
                base = Path(val); continue
            if base is None or key in ('is_default', 'custom_nodes') or not val or val in ('|', '>'):
                continue
            for sub in val.split():
                refs.append({'path': str((base / sub).resolve()), 'route': 'graphics:' + yml.parent.name + '/comfyui',
                             'backend': 'graphics', 'kind': 'enabled', 'removed': False})
    staged = ROOT / 'graphics/staged-weight-locations.json'
    d = load_json(staged) if staged.exists() else None
    if isinstance(d, dict) and not d.get('removed') and not str(d.get('status', '')).upper().startswith('REMOVED'):
        base = resolve_dir(d.get('directory', '/'))
        kind = 'enabled' if d.get('runtime_allowed') else 'staged'
        for f in d.get('files', []):
            name = (f.get('name') or f.get('path')) if isinstance(f, dict) else f if isinstance(f, str) else None
            if name:
                refs.append({'path': str(base / name), 'route': 'graphics-staged:' + str(d.get('candidate', '')),
                             'backend': 'graphics', 'kind': kind, 'removed': False})
    return refs, live


def matches(fpath, ref):
    r = os.path.realpath(ref); f = os.path.realpath(fpath)
    if r == f or f.startswith(r.rstrip('/') + '/'):
        return True
    if os.path.dirname(r) == os.path.dirname(f) and SHARD.search(os.path.basename(r)) and SHARD.search(os.path.basename(f)):
        return SHARD.sub('', os.path.basename(r)) == SHARD.sub('', os.path.basename(f))
    return False


def runtime_texts():
    try:
        out = subprocess.run(['git', '-C', str(ROOT), '-c', 'core.quotePath=off', 'ls-files', '-z'],
                             capture_output=True, text=True).stdout
    except OSError as e:
        warn(f'git: {e}'); out = ''
    texts = {}
    for f in filter(None, out.split('\0')):
        p = ROOT / f
        if (p.suffix not in RUNTIME_TEXT_EXT or f.startswith(('hardware/', 'network/')) or '/results/' in f or '/logs/' in f
                or p.name.startswith('test_') or 'validation' in p.name):
            continue
        try:
            if p.stat().st_size < 2_000_000:
                texts[f] = p.read_text(errors='ignore')
        except OSError:
            pass
    return texts


def mentioned(text, folder, name):
    """True if the text names this folder, or names the file (or its shard set) without pointing at another folder."""
    if re.search(re.escape(folder) + r'(?:/' + re.escape(name) + r'|["\'\s,]|/?$)', text, re.M):
        return True
    if GENERIC.match(name):
        return False
    stem = SHARD.sub('', name)
    pat = re.escape(stem) + r'-\d{5}-of-\d{5}' + re.escape(SHARD.search(name).group(1)) if stem != name else re.escape(name)
    for m in re.finditer(r'(/[^\s"\',:]*)?/(' + pat + r')' + r'|(?<![\w./-])(' + pat + r')', text):
        prefix = m.group(1)
        if prefix is None or os.path.realpath(prefix) == os.path.realpath(folder) or not os.path.isdir(prefix):
            return True
    return False


def classify(files, refs):
    texts = runtime_texts()
    in_store = lambda p: any(str(p).startswith(str(r) + '/') for r in MODEL_ROOTS)
    for f in files:
        hits = [r for r in refs if matches(f['path'], r['path'])]
        kinds = {r['kind'] for r in hits}
        f['routes'] = sorted({r['route'] for r in hits})
        app = any(f['path'].startswith(str(a) + '/') for a in APP_DIRS) and not any(f['path'].startswith(str(a) + '/') for a in APP_KEEP)
        f['location'] = 'model store' if in_store(f['path']) else 'app-managed' if app else 'stray'
        if app and not kinds:
            f['status'] = 'app-managed'
        elif 'enabled' in kinds:
            f['status'] = 'in use'
        elif 'staged' in kinds:
            f['status'] = 'staged'
        elif 'disabled' in kinds:
            f['status'] = 'disabled'
        else:
            name, folder = os.path.basename(f['path']), os.path.dirname(f['path'])
            seen = sorted(k for k, t in texts.items() if mentioned(t, folder, name))
            f['status'] = 'check' if seen else 'unused'
            f['mentioned_in'] = seen[:5]
    missing = []
    for r in refs:
        p = r['path']
        if r['removed'] or r['kind'] == 'staged':
            continue
        if (Path(p).suffix.lower() in WEIGHT_EXT or any(p.startswith(str(m) + '/') for m in MODEL_ROOTS)) and not os.path.exists(p):
            missing.append(r)
    return files, missing


def units(files):
    by = {}
    for f in files:
        d = os.path.dirname(f['path'])
        u = by.setdefault(d, {'folder': d, 'mount': f['mount'], 'location': f['location'], 'bytes': 0, 'allocated': 0,
                              'files': 0, 'statuses': set(), 'routes': set(), 'mtime': f['mtime']})
        u['bytes'] += f['bytes']; u['allocated'] += f['allocated']; u['files'] += 1
        u['statuses'].add(f['status']); u['routes'].update(f['routes']); u['mtime'] = max(u['mtime'], f['mtime'])
    order = ['unused', 'check', 'disabled', 'staged', 'in use', 'app-managed']
    for u in by.values():
        st = sorted(u['statuses'], key=order.index)
        u['status'] = st[0] if len(st) == 1 else 'mixed: ' + ', '.join(st)
        u['statuses'] = st; u['routes'] = sorted(u['routes'])
    return sorted(by.values(), key=lambda u: (order.index(u['statuses'][0]), -u['allocated']))


def live_parent(folder, live):
    """Nearest ancestor (below the container folders) that also holds files an enabled route uses."""
    cont = containers() | {'/', str(HOME / 'Documents'), str(HOME / 'Desktop')}
    p = Path(folder).parent
    while str(p) not in cont and p != p.parent and str(p).startswith(str(HOME) + '/'):
        users = sorted({r for s, r in live if s.startswith(str(p) + '/')})
        if users:
            return str(p), users
        p = p.parent
    return None, []


def short(p):
    return p.replace(str(ROOT) + '/', '').replace(str(HOME), '~').replace(str(MEDIA) + '/', '')


def report(dr, us, files, archives, missing, live, new_unused, when):
    L = [f'# Weights tracker - {when}', '',
         'Generated by `hardware/weights_tracker.py` (read-only). Private: contains machine paths; do not publish.', '',
         '## Drives', '', 'Use is computed like `df` (used / (used + available)); ext4 keeps a reserved share for root. '
         f'Storage rule: every drive stays below {MAX_USE:.0%} used; OVER marks a drive at or above it.', '',
         '| Mount | Drive | FS | Size | Used | Free | Reserved | Use | Weights on it | Unused/check/disabled weights |',
         '|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for d in dr:
        w = sum(f['allocated'] for f in files if f['mount'] == d['mount'] and f['status'] != 'app-managed')
        idle = sum(f['allocated'] for f in files if f['mount'] == d['mount'] and f['status'] in IDLE)
        use = f"{round(100 * use_of(d))}%" + (' **OVER**' if use_of(d) >= MAX_USE else '')
        L.append(f"| {short(d['mount'])} | {d['model']} | {d['fs']} | {gb(d['size'])} GB | {gb(d['used'])} GB | {gb(d['free'])} GB | "
                 f"{gb(d['reserved'])} GB | {use} | {gb(w)} GB | {gb(idle)} GB |")
    att = [u for u in us if u['statuses'][0] not in ('in use', 'app-managed')]
    L += ['', '## Needs attention', '']
    if new_unused:
        L += ['New since the last run: ' + ', '.join(f'`{short(p)}`' for p in new_unused), '']
    if not att:
        L.append('Nothing: every weight file is used by an enabled route or the graphics manifests.')
    else:
        L += ['Only the listed folder (or the listed files) is idle. Check the parent note before removing anything larger.', '',
              '| Status | Folder | Where | Disk used | Files | Newest | Referenced by / mentioned in | Parent note |',
              '|---|---|---|---:|---:|---|---|---|']
        for u in att:
            mine = [f for f in files if os.path.dirname(f['path']) == u['folder'] and f['status'] != 'in use']
            ment = sorted({m for f in mine for m in f.get('mentioned_in', [])})
            alloc, app = sum(f['allocated'] for f in mine), sum(f['bytes'] for f in mine)
            folder = short(u['folder']) + (' (only ' + ', '.join(os.path.basename(f['path']) for f in mine) + ')' if len(u['statuses']) > 1 else '')
            par, users = live_parent(u['folder'], live)
            note = f"`{short(par)}` holds live files for {', '.join(users[:3])}" if par else '-'
            refs = ', '.join(ment) or ('disabled: ' + ', '.join(sorted({r for f in mine for r in f['routes']})) if any(f['routes'] for f in mine) else '-')
            L.append(f"| {u['status']} | `{folder}` | {u['location']} | {gb(alloc)} GB"
                     f"{' (sparse, ' + str(gb(app)) + ' GB apparent)' if alloc < 0.5 * app else ''} | "
                     f"{len(mine)} | {u['mtime']} | {refs} | {note} |")
    if missing:
        L += ['', '## Routes pointing at missing weights', '', '| Route | Enabled | Path |', '|---|---|---|']
        for r in sorted({(r['route'], r['kind'], r['path']) for r in missing}):
            L.append(f'| {r[0]} | {r[1]} | `{short(r[2])}` |')
    if archives:
        L += ['', '## Archives over 1 GB (contents not inspected)', ''] + \
             [f"- `{short(a['path'])}`: {gb(a['allocated'])} GB, {a['mtime']}" for a in sorted(archives, key=lambda a: -a['allocated'])]
    apps = [u for u in us if u['statuses'][0] == 'app-managed']
    if apps:
        L += ['', '## App-managed (not ours, not counted)', ''] + [f"- `{short(u['folder'])}`: {gb(u['allocated'])} GB" for u in apps]
    L += ['', '## In use', '', '| Folder | Disk used | Routes |', '|---|---:|---|']
    for u in us:
        if u['statuses'][0] == 'in use':
            L.append(f"| `{short(u['folder'])}` | {gb(u['allocated'])} GB | {', '.join(u['routes'])} |")
    return '\n'.join(L) + '\n'


def write_atomic(path, text):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(text); os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--notify', action='store_true'); ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    when = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    dr = drives()
    mounts = [d['mount'] for d in dr]
    weights, archives = scan(mounts)
    refs, live = references()
    files, missing = classify(weights, refs)
    us = units(files)
    OUT.mkdir(parents=True, exist_ok=True)
    jpath = OUT / 'WEIGHTS-TRACKER.json'
    prev = load_json(jpath) if jpath.exists() else None
    idle_now = {f['path']: f['mount'] for f in files if f['status'] in ('unused', 'check')}
    known = dict(idle_now)
    if isinstance(prev, dict) and isinstance(prev.get('idle_known'), dict):
        # Keep what an unmounted drive held, so remounting it does not look new.
        known.update({p: m for p, m in prev['idle_known'].items() if m not in mounts})
        new_files = [p for p in idle_now if p not in prev['idle_known']]
    else:
        new_files = []  # first run or unreadable baseline: nothing counts as new
    new_unused = sorted({os.path.dirname(p) for p in new_files})
    over = sorted(d['mount'] for d in dr if use_of(d) >= MAX_USE)
    prev_over = set(prev.get('over_limit', [])) if isinstance(prev, dict) else set()
    new_over = [m for m in over if m not in prev_over]
    write_atomic(OUT / 'WEIGHTS-TRACKER.md', report(dr, us, files, archives, missing, live, new_unused, when))
    write_atomic(jpath, json.dumps({'generated': when, 'drives': dr, 'units': us, 'files': files, 'archives': archives,
                                    'missing': missing, 'new_unused': new_unused, 'idle_known': known, 'over_limit': over},
                                   indent=1, default=list) + '\n')
    idle_gb = gb(sum(f['allocated'] for f in files if f['status'] in IDLE))
    n_idle = len({os.path.dirname(p) for p in idle_now})
    summary = (f"{n_idle} unused/check folders, {idle_gb} GB idle incl. disabled routes; {len(missing)} missing refs; "
               f"drives at or over {MAX_USE:.0%}: {', '.join(short(m) or m for m in over) or 'none'}")
    if not a.quiet:
        print(summary); print('report:', OUT / 'WEIGHTS-TRACKER.md')
    if a.notify and new_over:
        subprocess.run(['notify-send', '--app-name=Local LLM', '--urgency=critical', f'Drive over {MAX_USE:.0%} used',
                        ', '.join(f"{short(d['mount']) or d['mount']}: {use_of(d):.0%}" for d in dr if d['mount'] in new_over)], check=False)
    if a.notify and new_unused:
        subprocess.run(['notify-send', '--app-name=Local LLM', 'Unused model weights',
                        f'{len(new_unused)} new: ' + ', '.join(short(p) for p in new_unused[:3])], check=False)


if __name__ == '__main__':
    main()

"""Update this vault to a new Roblox x Blender Dev OS release and keep your own changes. Python 3.10+.

Three versions of every file are compared: the release you installed (the base), your vault, and the
new release. A file you never touched gets the official update. A file only you changed stays yours.
When both changed a text file, the two edits are merged line by line; if they overlap, your file is
left alone and the official version is saved for you to resolve. Files you added are never touched.
Every apply makes a backup first, and `rollback` undoes the last one.

Run from the vault root:
    python3 _tools/update.py check       # is there a newer release?
    python3 _tools/update.py plan        # what would change (writes nothing to your notes)
    python3 _tools/update.py apply       # back up, then update
    python3 _tools/update.py conflicts   # list files that need your decision
    python3 _tools/update.py resolve PATH --use mine|official|merged
    python3 _tools/update.py rollback    # undo the last apply
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from difflib import SequenceMatcher
from pathlib import Path, PurePosixPath

REPO = 'elina-rao/roblox-blender-devos'
ASSET = re.compile(r'Roblox-DevOS-Vault-(\d+\.\d+\.\d+)\.zip$')
FIRST_VERSION = '1.0.0'  # the only release made before this updater; it has no _tools/release.json
STATE_DIR = '.devos'
# Never managed: Obsidian's per-device state, third-party plugin/theme code, trash, caches, this tool's state.
IGNORED = re.compile(r'(^|/)(\.git|\.devos|\.trash|__pycache__|\.DS_Store)(/|$)|\.pyc$'
                     r'|^\.obsidian/(workspace[^/]*\.json|plugins/|themes/|cache)')


def version_key(version):
    return tuple(int(part) for part in version.split('.'))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(data):
    """Content identity that ignores Windows (CRLF) line endings in text files."""
    return digest(data if b'\0' in data else data.replace(b'\r\n', b'\n'))


class Release:
    """The files of one release, from a zip or a folder, keyed by vault-relative path."""

    def __init__(self, path):
        self.path = Path(path)
        self.zip = zipfile.ZipFile(self.path) if self.path.is_file() else None
        if self.zip:
            names = [info.filename for info in self.zip.infolist() if not info.is_dir()]
            for name in names:  # reject absolute paths and .. before anything is read
                if name.startswith('/') or '..' in PurePosixPath(name).parts or '\\' in name:
                    raise SystemExit(f'Unsafe path in {self.path.name}: {name}')
            tops = {name.split('/', 1)[0] for name in names}
            self.prefix = tops.pop() + '/' if len(tops) == 1 and all('/' in n for n in names) else ''
            self.members = {n[len(self.prefix):]: n for n in names if not IGNORED.search(n[len(self.prefix):])}
        else:
            self.members = {p.relative_to(self.path).as_posix(): p for p in self.path.rglob('*')
                            if p.is_file() and not IGNORED.search(p.relative_to(self.path).as_posix())}
        if '_tools/vault.py' not in self.members:
            raise SystemExit(f'Not a Dev OS vault release: {self.path}')
        self.hashes = {rel: fingerprint(self.read(rel)) for rel in self.members}

    def read(self, rel):
        member = self.members[rel]
        return self.zip.read(member) if self.zip else Path(member).read_bytes()

    def version(self):
        if '_tools/release.json' in self.members:
            return json.loads(self.read('_tools/release.json'))['version']
        return FIRST_VERSION

    def renamed(self):
        if '_tools/release.json' in self.members:
            return json.loads(self.read('_tools/release.json')).get('renamed', {})
        return {}


def scan_vault(root):
    hashes = {}
    for path in root.rglob('*'):
        rel = path.relative_to(root).as_posix()
        if path.is_file() and not path.is_symlink() and not IGNORED.search(rel):
            hashes[rel] = fingerprint(path.read_bytes())
    return hashes


# ---------- merging ----------

def merge_lines(base, mine, theirs):
    """Three-way line merge (diff3). Returns (lines, conflict_count); conflicts get markers."""
    def matches(other):
        return SequenceMatcher(None, base, other, autojunk=False).get_matching_blocks()
    regions, am, bm, ia, ib = [], matches(mine), matches(theirs), 0, 0
    while ia < len(am) and ib < len(bm):
        abase, amine, alen = am[ia]
        bbase, btheirs, blen = bm[ib]
        start, end = max(abase, bbase), min(abase + alen, bbase + blen)
        if start < end:
            regions.append((start, end, amine + start - abase, btheirs + start - bbase))
        if abase + alen < bbase + blen:
            ia += 1
        else:
            ib += 1
    regions.append((len(base), len(base), len(mine), len(theirs)))
    out, conflicts, z, a, b = [], 0, 0, 0, 0
    for zstart, zend, astart, bstart in regions:
        old, ours, new = base[z:zstart], mine[a:astart], theirs[b:bstart]
        if ours == new or new == old:
            out += ours
        elif ours == old:
            out += new
        else:
            conflicts += 1
            out += ['<<<<<<< your version\n', *ensure_newline(ours), '=======\n',
                    *ensure_newline(new), '>>>>>>> official version\n']
        out += base[zstart:zend]
        z, a, b = zend, astart + zend - zstart, bstart + zend - zstart
    return out, conflicts


def ensure_newline(lines):
    return lines[:-1] + [lines[-1] + '\n'] if lines and not lines[-1].endswith('\n') else lines


MISSING = object()


def merge_json(base, mine, theirs, where, notes):
    """Key-level three-way merge for Obsidian settings. On a clash your value wins and it is reported."""
    if mine == theirs or theirs == base:
        return mine
    if mine == base:
        return theirs
    if all(isinstance(v, dict) for v in (base, mine, theirs) if v is not MISSING):
        base, mine, theirs = (v if v is not MISSING else {} for v in (base, mine, theirs))
        result = {}
        for key in list(mine) + [k for k in theirs if k not in mine]:
            value = merge_json(base.get(key, MISSING), mine.get(key, MISSING), theirs.get(key, MISSING),
                               f'{where}.{key}', notes)
            if value is not MISSING:
                result[key] = value
        return result
    if all(isinstance(v, list) and all(isinstance(x, (str, int, float)) for x in v)
           for v in (base, mine, theirs) if v is not MISSING):
        base, mine, theirs = (v if v is not MISSING else [] for v in (base, mine, theirs))
        removed = [x for x in base if x not in theirs]  # e.g. a plugin the release no longer enables
        return [x for x in mine if x not in removed] + [x for x in theirs if x not in base and x not in mine]
    notes.append(f'{where}: kept your setting; the release changed it too')
    return mine


def three_way(rel, base, mine, theirs):
    """Return (merged_bytes or None, conflicts, notes). None means it cannot be merged (binary)."""
    try:
        texts = [b.decode('utf-8') for b in (base, mine, theirs)]
    except UnicodeDecodeError:
        return None, 1, []
    if rel.startswith('.obsidian/') and rel.endswith('.json'):
        try:
            values = [json.loads(t) for t in texts]
        except ValueError:
            values = None
        if values:
            notes = []
            merged = merge_json(*values, where=rel, notes=notes)
            return (json.dumps(merged, indent=2, ensure_ascii=False) + '\n').encode(), 0, notes
    lines, conflicts = merge_lines(*(t.splitlines(keepends=True) for t in texts))
    return ''.join(lines).encode('utf-8'), conflicts, []


# ---------- planning ----------

def plan_update(root, base, new):
    """Decide what happens to every file. Writes nothing."""
    mine = scan_vault(root)
    B, N = base.hashes, new.hashes
    renamed = {old: target for old, target in new.renamed().items() if old in B and target in N}
    gone, fresh = set(B) - set(N) - set(renamed), set(N) - set(B)
    by_hash = {}
    for rel in fresh:
        by_hash.setdefault(N[rel], []).append(rel)
    for old in sorted(gone):  # exact renames need no release.json entry
        targets = by_hash.get(B[old], [])
        if len(targets) == 1 and targets[0] not in renamed.values():
            renamed[old] = targets[0]
    actions = []

    def act(kind, rel, **extra):
        actions.append({'action': kind, 'path': rel, **extra})

    for old, target in sorted(renamed.items()):
        if old not in mine:
            act('skip-deleted', target, note=f'renamed from {old}, which you deleted')
        elif target in mine and mine[target] != N[target]:
            act('conflict', target, source=old, note=f'renamed from {old}, but you already have {target}')
        elif mine[old] == B[old]:
            act('rename', target, source=old)
        else:
            act('rename-merge', target, source=old)
    personal = [rel for rel in mine if rel not in B and rel not in N and rel.endswith('.md')]
    for item in actions:  # your notes are never edited, so say which of them still use an old name
        old = PurePosixPath(item.get('source', '')).stem
        if item['action'] in ('rename', 'rename-merge') and old:
            link = re.compile(r'\[\[' + re.escape(old) + r'(\]\]|[|#])')
            users = [rel for rel in personal if link.search((root / rel).read_text(errors='replace'))]
            if users:
                item['notes'] = [f'update links to [[{old}]] in: ' + ', '.join(sorted(users))]
    claimed = set(renamed) | set(renamed.values())
    for rel in sorted((set(B) | set(N) | set(mine)) - claimed):
        b, n, m = B.get(rel), N.get(rel), mine.get(rel)
        if b is None and n is None:
            continue  # your own file
        if m == n:
            continue  # already the same as the release
        if b is None:  # new official file
            act('add', rel) if m is None else act('conflict', rel, note='you already made a file with this name')
        elif n is None:  # removed from the release
            if m == b:
                act('delete', rel)
            elif m is not None:
                act('keep-removed', rel, note='removed from the release; your edited copy was kept')
        elif m is None:
            if n != b:
                act('skip-deleted', rel, note='you deleted it; the release updated it')
        elif m == b:
            act('update', rel)
        elif n == b:
            continue  # only you changed it
        else:
            act('merge', rel)
    return actions, mine


def prepare(root, base, new, actions):
    """Compute file contents for each action. Merges that overlap become conflicts."""
    for item in actions:
        rel, kind = item['path'], item['action']
        if kind in ('add', 'update', 'rename'):
            item['data'] = new.read(rel)
        elif kind in ('merge', 'rename-merge'):
            source = item.get('source', rel)
            merged, conflicts, notes = three_way(rel, base.read(source), (root / source).read_bytes(),
                                                 new.read(rel))
            item['notes'] = item.get('notes', []) + notes
            if merged is None or conflicts:
                item['action'] = 'conflict'
                item['note'] = 'binary file changed on both sides' if merged is None else \
                    f'{conflicts} overlapping change(s)'
                if merged is not None:
                    item['merged'] = merged
            else:
                item['data'] = merged
        if item['action'] == 'conflict':
            item['official'] = new.read(rel)
    return actions


LABELS = {
    'add': 'New official files', 'update': 'Official updates (you had not changed them)',
    'merge': 'Merged: your edits and the official update combined',
    'rename': 'Renamed by the release', 'rename-merge': 'Renamed by the release, your edits kept',
    'delete': 'Removed by the release (you had not changed them)',
    'keep-removed': 'Removed by the release, but kept because you edited them',
    'skip-deleted': 'Not restored because you deleted them',
    'conflict': 'Conflicts: your file is untouched, decide later with `resolve`',
}


def report(actions, mine_count, base_version, new_version):
    lines = [f'Update {base_version} -> {new_version}', '']
    for kind, label in LABELS.items():
        group = [a for a in actions if a['action'] == kind]
        if group:
            lines.append(f'{label}: {len(group)}')
            for a in group[:200]:
                extra = f" (from {a['source']})" if 'source' in a else ''
                note = f" - {a['note']}" if a.get('note') else ''
                lines.append(f"  {a['path']}{extra}{note}")
                lines += [f'    {n}' for n in a.get('notes', [])]
            if len(group) > 200:
                lines.append(f'  ... and {len(group) - 200} more')
    if not actions:
        lines.append('Nothing to change: your vault already has everything in this release.')
    changed = sum(a['action'] in ('update', 'merge', 'rename', 'rename-merge', 'delete') for a in actions)
    lines += ['', f'Files in your vault left exactly as they are: {mine_count - changed} '
                  '(your own files, your edits the release did not touch, and unchanged notes)']
    return '\n'.join(lines)


# ---------- state, sources and network ----------

def state_path(root):
    return root / STATE_DIR / 'state.json'


def load_state(root):
    path = state_path(root)
    return json.loads(path.read_text()) if path.exists() else None


def fetch(url, target=None):
    """HTTPS GET. Falls back to curl when this Python has no certificate store (python.org builds on macOS)."""
    headers = {'User-Agent': 'roblox-devos-vault-updater', 'Accept': 'application/vnd.github+json'}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as response:
            if target is None:
                return response.read()
            with open(target, 'wb') as out:
                shutil.copyfileobj(response, out)
            return None
    except urllib.error.URLError as error:
        if not isinstance(error.reason, ssl.SSLCertVerificationError) or not shutil.which('curl'):
            raise
    command = ['curl', '-fsSL', '-A', headers['User-Agent'], url] + (['-o', str(target)] if target else [])
    if target is None:
        return subprocess.run(command, check=True, capture_output=True).stdout
    subprocess.run(command, check=True)
    return None


def fetch_json(url):
    return json.loads(fetch(url))


def release_asset(tag=None):
    url = f'https://api.github.com/repos/{REPO}/releases/' + (f'tags/{tag}' if tag else 'latest')
    data = fetch_json(url)
    for asset in data.get('assets', []):
        match = ASSET.match(asset['name'])
        if match:
            return match[1], asset
    raise SystemExit(f'No vault zip in release {data.get("tag_name")}')


def download(asset, folder):
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / asset['name']
    expected = (asset.get('digest') or '').removeprefix('sha256:')
    if target.exists() and (not expected or digest(target.read_bytes()) == expected):
        return target
    print(f"Downloading {asset['name']} ({asset['size'] // 1_000_000} MB)...", flush=True)
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
        pass
    try:
        fetch(asset['browser_download_url'], tmp.name)
    except BaseException:  # no half-downloaded zip left behind
        os.unlink(tmp.name)
        raise
    data = Path(tmp.name).read_bytes()
    if expected and digest(data) != expected:
        os.unlink(tmp.name)
        raise SystemExit(f"Checksum mismatch for {asset['name']}: download rejected")
    os.replace(tmp.name, target)
    return target


def installed_version(root, state):
    if state:
        return state['version']
    release = root / '_tools' / 'release.json'
    return json.loads(release.read_text())['version'] if release.exists() else FIRST_VERSION


def sources(root, args):
    """Find the base (what you installed) and the new release."""
    state = load_state(root)
    cache = root / STATE_DIR / 'releases'
    if args.new:
        new = Release(args.new)
    else:
        _, asset = release_asset()
        new = Release(download(asset, cache))
    if args.base:
        base = Release(args.base)
    elif state and (root / STATE_DIR / state['base']).exists():
        base = Release(root / STATE_DIR / state['base'])
    else:
        version = installed_version(root, state)
        print(f'First update of this vault: using release {version} as the starting point.')
        _, asset = release_asset(f'v{version}')
        base = Release(download(asset, cache))
    return base, new


def refuse_git(root):
    for folder in (root, root.parent):  # a clone keeps the vault in <repo>/vault
        if (folder / '.git').exists():
            raise SystemExit(f'{folder} is a git clone. Update it with `git pull` instead: git keeps your '
                             'commits and merges the release for you.')


# ---------- commands ----------

def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    os.replace(tmp.name, path)


def apply(root, base, new, actions, mine_count):
    stamp = time.strftime('%Y%m%d-%H%M%S')
    backup = root / STATE_DIR / 'backups' / stamp
    while backup.exists() or Path(str(backup) + '-rolled-back').exists():  # two runs in one second
        backup = backup.with_name(backup.name + '-1')
    touched = set()
    for a in actions:
        if a['action'] in ('add', 'update', 'merge', 'rename', 'rename-merge', 'delete'):
            touched.add(a['path'])
            if 'source' in a:
                touched.add(a['source'])
    created = sorted(rel for rel in touched if not (root / rel).exists())
    conflicts = sorted(a['path'] for a in actions if a['action'] == 'conflict')
    backup.mkdir(parents=True, exist_ok=True)
    for rel in sorted(touched - set(created)):  # back up first: nothing is written until this finishes
        target = backup / 'files' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / rel, target)
    if state_path(root).exists():
        shutil.copy2(state_path(root), backup / 'state.json')
    (backup / 'backup.json').write_text(json.dumps({'created': created, 'restored': sorted(touched - set(created)),
                                                    'conflicts': conflicts, 'from': base.version(),
                                                    'to': new.version()}, indent=2))
    conflicts_dir = root / STATE_DIR / 'conflicts'
    for a in actions:
        rel, kind = a['path'], a['action']
        if kind in ('add', 'update', 'merge', 'rename', 'rename-merge'):
            write_atomic(root / rel, a['data'])
            if 'source' in a:
                (root / a['source']).unlink()
        elif kind == 'delete':
            (root / rel).unlink()
        elif kind == 'conflict':
            write_atomic(conflicts_dir / (rel + '.official'), a['official'])
            if 'merged' in a:
                write_atomic(conflicts_dir / (rel + '.merged'), a['merged'])
    # Keep the new release as the base for the next update; old cached zips are no longer needed.
    releases = root / STATE_DIR / 'releases'
    releases.mkdir(parents=True, exist_ok=True)
    kept = releases / new.path.name
    if new.zip and new.path.resolve() != kept.resolve():
        shutil.copy2(new.path, kept)
    base_rel = kept.relative_to(root / STATE_DIR).as_posix() if new.zip else str(new.path.resolve())
    for old in releases.glob('*.zip'):
        if old.resolve() != kept.resolve():
            old.unlink()
    previous = (load_state(root) or {}).get('conflicts', [])
    state = {'version': new.version(), 'base': base_rel, 'updated': stamp,
             'conflicts': sorted(set(previous) | set(conflicts))}
    write_atomic(state_path(root), (json.dumps(state, indent=2) + '\n').encode())
    text = report(actions, mine_count, base.version(), new.version())
    (root / STATE_DIR / 'last-update.md').write_text(text + '\n')
    return text, backup


def rollback(root):
    backups = sorted((root / STATE_DIR / 'backups').glob('*/backup.json'))
    if not backups:
        raise SystemExit('No backup to roll back to.')
    folder = backups[-1].parent
    info = json.loads(backups[-1].read_text())
    for rel in info['created']:
        (root / rel).unlink(missing_ok=True)
    for rel in info['restored']:
        write_atomic(root / rel, (folder / 'files' / rel).read_bytes())
    if (folder / 'state.json').exists():
        shutil.copy2(folder / 'state.json', state_path(root))
    else:
        state_path(root).unlink(missing_ok=True)
    for rel in info.get('conflicts', []):
        for suffix in ('.official', '.merged'):
            (root / STATE_DIR / 'conflicts' / (rel + suffix)).unlink(missing_ok=True)
    shutil.move(str(folder), str(folder) + '-rolled-back')
    return f"Rolled back the update {info['from']} -> {info['to']} (backup {folder.name})."


def resolve(root, rel, use):
    state = load_state(root) or {}
    if rel not in state.get('conflicts', []):
        raise SystemExit(f'{rel} is not an open conflict. Run `update.py conflicts`.')
    conflict = root / STATE_DIR / 'conflicts' / rel
    if use == 'official':
        write_atomic(root / rel, Path(str(conflict) + '.official').read_bytes())
    elif use == 'merged':
        merged = Path(str(conflict) + '.merged')
        if not merged.exists():
            raise SystemExit('No merged file for this conflict (binary file?). Use mine or official.')
        data = merged.read_bytes()
        if re.search(rb'^(<<<<<<< |=======$|>>>>>>> )', data, re.M):
            raise SystemExit(f'Remove the conflict markers in {merged} first, then run this again.')
        write_atomic(root / rel, data)
    for suffix in ('.official', '.merged'):
        Path(str(conflict) + suffix).unlink(missing_ok=True)
    state['conflicts'].remove(rel)
    write_atomic(state_path(root), (json.dumps(state, indent=2) + '\n').encode())
    return f'Resolved {rel}: kept {"your version" if use == "mine" else use}.'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--vault', type=Path, default=Path(__file__).resolve().parents[1])
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('check', help='Compare your version with the latest release')
    for name in ('plan', 'apply'):
        sub = commands.add_parser(name, help='Show the changes' if name == 'plan' else 'Back up, then update')
        sub.add_argument('--new', type=Path, help='new release zip or folder (default: latest on GitHub)')
        sub.add_argument('--base', type=Path, help='zip or folder of the release you installed')
        if name == 'apply':
            sub.add_argument('--yes', action='store_true', help='do not ask before applying')
    commands.add_parser('conflicts', help='List files that need your decision')
    res = commands.add_parser('resolve', help='Finish one conflict')
    res.add_argument('path')
    res.add_argument('--use', choices=('mine', 'official', 'merged'), required=True)
    commands.add_parser('rollback', help='Undo the last apply')
    args = parser.parse_args(argv)
    try:
        run(args)
    except (OSError, subprocess.CalledProcessError) as error:  # no network, GitHub down, disk full
        raise SystemExit(f'Stopped: {error}. Nothing was changed unless a backup was reported.')


def run(args):
    root = args.vault.resolve()
    if not (root / '_tools' / 'vault.py').exists():
        raise SystemExit(f'Not a Dev OS vault: {root}')
    refuse_git(root)
    if args.command == 'check':
        current = installed_version(root, load_state(root))
        latest, _ = release_asset()
        newer = version_key(latest) > version_key(current)
        print(f'Installed: {current}. Latest: {latest}. ' +
              ('Run `python3 _tools/update.py plan` to see what changes.' if newer else 'You are up to date.'))
    elif args.command in ('plan', 'apply'):
        base, new = sources(root, args)
        if version_key(new.version()) < version_key(base.version()):
            raise SystemExit(f'{new.version()} is older than your {base.version()}; nothing done.')
        actions, mine = plan_update(root, base, new)
        prepare(root, base, new, actions)
        print(report(actions, len(mine), base.version(), new.version()))
        if args.command == 'apply':
            if not args.yes and input('\nApply these changes? A backup is made first. [y/N] ').strip().lower() != 'y':
                print('Nothing changed.')
                return
            _, backup = apply(root, base, new, actions, len(mine))
            print(f'\nDone. Backup: {backup.relative_to(root)}. Undo with `python3 _tools/update.py rollback`.')
            if any(a['action'] == 'conflict' for a in actions):
                print('Some files need your decision: run `python3 _tools/update.py conflicts`.')
    elif args.command == 'conflicts':
        open_ = (load_state(root) or {}).get('conflicts', [])
        print('\n'.join(f'{rel}\n  official: {STATE_DIR}/conflicts/{rel}.official' +
                        (f'\n  merged with markers: {STATE_DIR}/conflicts/{rel}.merged'
                         if (root / STATE_DIR / 'conflicts' / (rel + '.merged')).exists() else '')
                        for rel in open_) or 'No open conflicts.')
    elif args.command == 'resolve':
        print(resolve(root, args.path, args.use))
    elif args.command == 'rollback':
        print(rollback(root))


if __name__ == '__main__':
    main()

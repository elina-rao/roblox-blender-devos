"""Update this vault to a new Roblox x Blender Dev OS release and keep your own changes. Python 3.10+.

Three versions of every file are compared: the release you installed (the base), your vault, and the
new release. A file you never touched gets the official update. A file only you changed stays yours.
When both changed a text file, the two edits are merged line by line; if they overlap, your file is
left alone and the official version is saved for you to resolve. Files you added are never touched.
Every apply makes a backup first, and `rollback` undoes the last one.

Close Obsidian before `apply`. Run from the vault root (on Windows, `py` instead of `python3`):
    python3 _tools/update.py check       # is there a newer release?
    python3 _tools/update.py plan        # what would change (writes nothing to your notes)
    python3 _tools/update.py apply       # back up, then update
    python3 _tools/update.py conflicts   # list files that need your decision
    python3 _tools/update.py resolve PATH --use mine|official|merged
    python3 _tools/update.py rollback    # undo the last apply
    python3 _tools/update.py plugins     # get the Obsidian plugins and theme this vault uses
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import ssl
import stat
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.request
import zipfile
from difflib import SequenceMatcher
from pathlib import Path, PurePosixPath

REPO = 'elina-rao/roblox-blender-devos'
ASSET = re.compile(r'Roblox-DevOS-Vault-(\d+\.\d+\.\d+)\.zip$')
FIRST_VERSION = '1.0.0'  # the only release made before this updater; it has no _tools/release.json
# What .obsidian/community-plugins.json turns on, with the repository each has in Obsidian's own plugin list
# (github.com/obsidianmd/obsidian-releases). The dashboards and templates need the first three.
PLUGINS = {'dataview': 'blacksmithgu/obsidian-dataview', 'templater-obsidian': 'silentvoid13/Templater',
           'obsidian-tasks-plugin': 'obsidian-tasks-group/obsidian-tasks', 'homepage': 'mirnovov/obsidian-homepage',
           'quickadd': 'chhoumann/quickadd', 'omnisearch': 'scambier/obsidian-omnisearch',
           'obsidian-style-settings': 'community-archive/obsidian-style-settings',
           'obsidian-kanban': 'community-archive/obsidian-kanban', '3d-graph-new': 'hananoshikayomaru/obsidian-3d-graph',
           'graph-insight': 'n23eos/advanced_graph_view'}
THEME = ('Minimal', 'kepano/obsidian-minimal')
STATE_DIR = '.devos'
FORMAT = 1  # version of the files in .devos/
# Never managed: Obsidian's per-device state, third-party plugin/theme code, trash, caches, this tool's state.
IGNORED = re.compile(r'(^|/)(\.git|\.devos|\.trash|__pycache__|\.DS_Store|desktop\.ini|Thumbs\.db)(/|$)|\.pyc$'
                     r'|(^|/)\.devos-[^/]*$'  # temporary files of an interrupted write
                     r'|^\.obsidian/(workspace[^/]*\.json|plugins(/|$)|themes(/|$)|cache)')
RESERVED = {'CON', 'PRN', 'AUX', 'NUL', *(f'COM{i}' for i in range(1, 10)), *(f'LPT{i}' for i in range(1, 10))}
MAX_RELEASE_BYTES = 4_000_000_000  # unpacked; the real vault is about 130 MB
MIN_RENAME_BYTES = 64  # smaller identical files are too common to count as a rename
MARGIN = 50_000_000  # free disk space kept spare


def version_key(version):
    return tuple(int(part) for part in version.split('.'))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(data):
    """Content identity that ignores Windows (CRLF) line endings in text files."""
    return digest(data if b'\0' in data else data.replace(b'\r\n', b'\n'))


def nfc(rel):
    return unicodedata.normalize('NFC', rel)


def check_name(rel):
    """Refuse a path that could leave the vault or cannot exist on Windows, macOS or Linux."""
    parts = rel.split('/')
    for part in parts:
        if (part in ('', '.', '..') or re.search(r'[<>:"|?*\\\x00-\x1f]', part) or part[-1] in '. '
                or part.split('.')[0].upper() in RESERVED):
            raise SystemExit(f'Unsafe or invalid file name in release: {rel!r}. Nothing was changed.')


def folded(rel):
    return nfc(rel).casefold()


class Release:
    """The files of one release, from a zip or a folder, keyed by NFC vault-relative path."""

    def __init__(self, path):
        self.path = Path(path)
        self.zip = None
        if self.path.is_file():
            try:
                self.zip = zipfile.ZipFile(self.path)
            except zipfile.BadZipFile:
                raise SystemExit(f'{self.path.name} is not a valid zip (damaged or incomplete download?).')
            infos = [i for i in self.zip.infolist() if not i.is_dir()]
            if sum(i.file_size for i in infos) > MAX_RELEASE_BYTES:
                raise SystemExit(f'{self.path.name} unpacks to more than 4 GB; refused.')
            names = [i.filename for i in infos]
            tops = {name.split('/', 1)[0] for name in names}
            prefix = tops.pop() + '/' if len(tops) == 1 and all('/' in n for n in names) else ''
            raw = {name[len(prefix):]: name for name in names}
        else:
            raw = {}
            for folder, dirs, files in os.walk(self.path):
                for name in files:
                    full = Path(folder) / name
                    if not full.is_symlink():
                        raw[full.relative_to(self.path).as_posix()] = full
        self.members = {}
        for rel, member in raw.items():
            key = nfc(rel)
            if IGNORED.search(key):
                continue
            check_name(key)
            if folded(key) in {folded(k) for k in self.members}:
                raise SystemExit(f'Two files named {key!r} (ignoring letter case) in {self.path.name}; refused.')
            self.members[key] = member
        if '_tools/vault.py' not in self.members:
            raise SystemExit(f'Not a Dev OS vault release: {self.path}')
        try:
            self.hashes = {rel: fingerprint(self.read(rel)) for rel in self.members}
        except zipfile.BadZipFile as error:  # a CRC mismatch: the zip is damaged
            raise SystemExit(f'{self.path.name} is damaged ({error}).')
        meta = json.loads(self.read('_tools/release.json')) if '_tools/release.json' in self.members else {}
        self._version = meta.get('version', FIRST_VERSION)
        self._renamed = {nfc(old): nfc(new) for old, new in meta.get('renamed', {}).items()}

    def read(self, rel):
        member = self.members[rel]
        return self.zip.read(member) if self.zip else Path(member).read_bytes()

    def version(self):
        return self._version

    def renamed(self):
        return self._renamed


def is_link(path):
    """A symlink, or a Windows junction (Path.is_junction only exists from Python 3.12)."""
    try:
        info = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISLNK(info.st_mode) or getattr(info, 'st_reparse_tag', 0) == 0xA0000003  # IO_REPARSE_TAG_MOUNT_POINT


def scan_disk(root):
    """Your vault: {NFC path: fingerprint} and {NFC path: path as written on disk}. Never follows links."""
    hashes, disk = {}, {}
    for folder, dirs, files in os.walk(root, followlinks=False):
        base = Path(folder)
        prefix = '' if base == root else base.relative_to(root).as_posix() + '/'
        dirs[:] = [d for d in dirs if not is_link(base / d) and not IGNORED.search(prefix + d + '/')]
        for name in files:
            path = base / name
            rel = path.relative_to(root).as_posix()
            if IGNORED.search(rel) or is_link(path):
                continue
            hashes[nfc(rel)] = fingerprint(path.read_bytes())
            disk[nfc(rel)] = rel
    return hashes, disk


def scan_vault(root):
    return scan_disk(root)[0]


def through_link(root, rel):
    """True when writing rel would pass through a symlink or junction in your vault."""
    path = root
    for part in rel.split('/'):
        path = path / part
        if is_link(path):
            return True
    return False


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
    if any('\0' in t for t in texts):
        return None, 1, []
    bom = texts[1].startswith('﻿')
    crlf = '\r\n' in texts[1]
    texts = [t.lstrip('﻿').replace('\r\n', '\n') for t in texts]  # compare content, not encoding details
    if rel.startswith('.obsidian/') and rel.endswith('.json'):
        try:
            values = [json.loads(t) for t in texts]
        except ValueError:
            values = None
        if values is not None:
            notes = []
            merged = merge_json(*values, where=rel, notes=notes)
            return (json.dumps(merged, indent=2, ensure_ascii=False) + '\n').encode(), 0, notes
    lines, conflicts = merge_lines(*(t.splitlines(keepends=True) for t in texts))
    text = ''.join(lines)
    text = ('﻿' if bom else '') + (text.replace('\n', '\r\n') if crlf else text)  # keep your file's style
    return text.encode('utf-8'), conflicts, []


# ---------- planning ----------

def plan_update(root, base, new):
    """Decide what happens to every file. Writes nothing."""
    mine, disk = scan_disk(root)
    B, N = base.hashes, new.hashes
    by_fold = {}
    for rel in mine:
        by_fold.setdefault(folded(rel), []).append(rel)
    personal = {rel for rel in mine if rel not in B and rel not in N}
    claimed_personal = set()

    def moved(base_rel):
        """A personal file with the exact base content: you renamed or moved this note."""
        found = [rel for rel in personal - claimed_personal if mine[rel] == B[base_rel]]
        if len(found) == 1 and len(base.read(base_rel)) >= MIN_RENAME_BYTES:
            claimed_personal.add(found[0])
            return found[0]
        return None

    renamed = {old: target for old, target in new.renamed().items() if old in B and target in N}
    gone, fresh = set(B) - set(N) - set(renamed), set(N) - set(B)
    by_hash = {}
    for rel in fresh:
        by_hash.setdefault(N[rel], []).append(rel)
    for old in sorted(gone):  # exact renames need no release.json entry
        targets = by_hash.get(B[old], [])
        if len(targets) == 1 and targets[0] not in renamed.values() and \
                len(base.read(old)) >= MIN_RENAME_BYTES:
            renamed[old] = targets[0]
    actions = []

    def act(kind, rel, **extra):
        actions.append({'action': kind, 'path': rel, **extra})

    def other_case(rel):
        """An existing file whose name differs only in letter case or Unicode form."""
        return next((r for r in by_fold.get(folded(rel), []) if r != rel), None)

    for old, target in sorted(renamed.items()):
        if old not in mine:
            follow = moved(old)
            if follow and N[target] != B[old]:
                act('update', follow, release_path=target, note=f'you moved {old} here; the release updated it')
            elif not follow:
                act('skip-deleted', target, note=f'renamed from {old}, which is not in your vault')
        elif target in mine and mine[target] != N[target]:
            act('conflict', target, source=old, note=f'renamed from {old}, but you already have {target}')
        elif other_case(target) not in (None, old):
            act('conflict', target, source=old, note=f'renamed from {old}; {other_case(target)} is in the way')
        elif mine[old] == B[old]:
            act('rename', target, source=old)
        else:
            act('rename-merge', target, source=old)
    for item in actions:  # your notes are never edited, so say which of them still use an old name
        old = PurePosixPath(item.get('source', '')).stem
        if item['action'] in ('rename', 'rename-merge') and old:
            link = re.compile(r'\[\[' + re.escape(old) + r'(\]\]|[|#])')
            users = [rel for rel in sorted(personal) if rel.endswith('.md')
                     and link.search((root / disk[rel]).read_text(encoding='utf-8', errors='replace'))]
            if users:
                item['notes'] = [f'update links to [[{old}]] in: ' + ', '.join(users)]
    claimed = set(renamed) | set(renamed.values())
    for rel in sorted((set(B) | set(N) | set(mine)) - claimed):
        b, n, m = B.get(rel), N.get(rel), mine.get(rel)
        if b is None and n is None:
            continue  # your own file
        if m == n:
            continue  # already the same as the release
        if b is None:  # new official file
            if m is None and other_case(rel):
                act('conflict', rel, note=f'{other_case(rel)} has the same name in other letter case')
            elif m is None:
                act('add', rel)
            elif rel == '_tools/update.py':
                act('update', rel)  # the copy downloaded by hand to update a 1.0.0 vault
            else:
                act('conflict', rel, note='you already made a file with this name')
        elif n is None:  # removed from the release
            if m == b:
                act('delete', rel)
            elif m is not None:
                act('keep-removed', rel, note='removed from the release; your edited copy was kept')
        elif m is None:
            if n != b:
                follow = moved(rel)
                if follow:
                    act('update', follow, release_path=rel, note=f'you moved {rel} here; the release updated it')
                else:
                    act('skip-deleted', rel, note='not in your vault (deleted, or moved and edited); '
                                                  'the release updated it')
        elif m == b:
            act('update', rel)
        elif n == b:
            continue  # only you changed it
        else:
            act('merge', rel)
    for item in actions:
        writes = [item['path'], item.get('source')] if item['action'] in WRITES else []
        link = next((rel for rel in writes if rel and through_link(root, disk.get(rel, rel))), None)
        if link:
            item.update(action='skip-link', note=f'{link} is inside a symbolic link or junction; left alone')
    for item in actions:
        item['disk'] = disk.get(item['path'], item['path'])
        if 'source' in item:
            item['source_disk'] = disk.get(item['source'], item['source'])
    return actions, mine


WRITES = ('add', 'update', 'merge', 'rename', 'rename-merge', 'delete')


def prepare(root, base, new, actions):
    """Compute file contents for each action. Merges that overlap become conflicts."""
    for item in actions:
        rel, kind = item['path'], item['action']
        release_path = item.get('release_path', rel)  # a note you moved takes its original name's content
        official = new.read(release_path) if release_path in new.members else None
        if kind in ('add', 'rename', 'update'):
            item['data'] = official
        elif kind in ('merge', 'rename-merge'):
            merged, conflicts, notes = three_way(rel, base.read(item.get('source', rel)),
                                                 (root / item.get('source_disk', item['disk'])).read_bytes(),
                                                 official)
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
            item['official'] = official
    return actions


LABELS = {
    'add': 'New official files', 'update': 'Official updates (you had not changed them)',
    'merge': 'Merged: your edits and the official update combined',
    'rename': 'Renamed by the release', 'rename-merge': 'Renamed by the release, your edits kept',
    'delete': 'Removed by the release (you had not changed them)',
    'keep-removed': 'Removed by the release, but kept because you edited them',
    'skip-deleted': 'Not restored because they are not in your vault',
    'skip-link': 'Left alone because they are inside a symbolic link',
    'conflict': 'Conflicts: your file is untouched, decide later with `resolve`',
}


def report(actions, mine_count, base_version, new_version, baseline=None, limit=200):
    lines = [f'Update {base_version} -> {new_version}', '']
    if baseline:
        lines += [baseline, '']
    for kind, label in LABELS.items():
        group = [a for a in actions if a['action'] == kind]
        if group:
            lines.append(f'{label}: {len(group)}')
            for a in group[:limit]:
                extra = f" (from {a['source']})" if 'source' in a else ''
                note = f" - {a['note']}" if a.get('note') else ''
                lines.append(f"  {a['path']}{extra}{note}")
                lines += [f'    {n}' for n in a.get('notes', [])]
            if len(group) > limit:
                lines.append(f'  ... and {len(group) - limit} more (full list in {STATE_DIR}/last-update.md)')
    if not actions:
        lines.append('Nothing to change: your vault already has everything in this release.')
    changed = sum(a['action'] in WRITES and a['action'] != 'add' for a in actions)
    lines += ['', f'Files in your vault left exactly as they are: {mine_count - changed} '
                  '(your own files, your edits the release did not touch, and unchanged notes)']
    return '\n'.join(lines)


def baseline_check(base, mine):
    """How many of the base release's files in your vault are byte-for-byte unchanged."""
    present = [rel for rel in base.hashes if rel in mine]
    same = sum(mine[rel] == base.hashes[rel] for rel in present)
    return same, len(present)


# ---------- state, sources and network ----------

def state_path(root):
    return root / STATE_DIR / 'state.json'


def marker_path(root):
    return root / STATE_DIR / 'apply-in-progress.json'


def read_json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except ValueError:
        raise SystemExit(f'{path} is damaged (not valid JSON). Restore it from a backup or delete it.')


def load_state(root):
    path = state_path(root)
    return read_json(path) if path.exists() else None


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
    command = ['curl', '-fsSL', '--proto', '=https', '--proto-redir', '=https', '-A', headers['User-Agent'], url]
    if target is None:
        return subprocess.run(command, check=True, capture_output=True).stdout
    subprocess.run(command + ['-o', str(target)], check=True)
    return None


def fetch_json(url):
    return json.loads(fetch(url))


def release_asset(tag=None):
    url = f'https://api.github.com/repos/{REPO}/releases/' + (f'tags/{tag}' if tag else 'latest')
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise SystemExit(f'Release {tag or "latest"} was not found on GitHub. If you installed from another '
                             'zip, pass it with --base. Nothing was changed.')
        raise
    for asset in data.get('assets', []):
        match = ASSET.match(asset['name'])
        if match:
            return match[1], asset
    raise SystemExit(f'No vault zip in release {data.get("tag_name")}')


def file_digest(path):
    hasher = hashlib.sha256()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b''):
            hasher.update(chunk)
    return hasher.hexdigest()


def download(asset, folder):
    """Download a release zip into folder, verified against the SHA-256 that GitHub publishes."""
    expected = (asset.get('digest') or '').removeprefix('sha256:')
    if not re.fullmatch(r'[0-9a-f]{64}', expected):
        raise SystemExit(f"GitHub gave no SHA-256 checksum for {asset['name']}, so it cannot be verified. "
                         'Download it from the Releases page yourself and pass it with --new or --base.')
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / asset['name']
    if target.exists() and file_digest(target) == expected:
        return target
    if shutil.disk_usage(folder).free < asset['size'] + MARGIN:
        raise SystemExit(f"Not enough free disk space to download {asset['name']} "
                         f"({asset['size'] // 1_000_000} MB). Nothing was changed.")
    print(f"Downloading {asset['name']} ({asset['size'] // 1_000_000} MB)...", flush=True)
    with tempfile.NamedTemporaryFile(dir=folder, prefix='.download-', delete=False) as tmp:
        pass
    try:
        fetch(asset['browser_download_url'], tmp.name)
        if file_digest(tmp.name) != expected:
            raise SystemExit(f"Checksum mismatch for {asset['name']}: download rejected. Nothing was changed.")
        os.replace(tmp.name, target)
    finally:  # no half-downloaded or rejected zip is left behind
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)
    return target


def get_addon(folder, repo, needed, plugin_id=None):
    """Put one Obsidian plugin or theme in folder, from the latest release its author published on GitHub."""
    data = fetch_json(f'https://api.github.com/repos/{repo}/releases/latest')
    files, checked = {}, True
    for asset in data['assets']:
        if asset['name'] in (*needed, 'styles.css'):
            body, digest = fetch(asset['browser_download_url']), asset.get('digest')
            if len(body) != asset['size'] or (digest and digest != 'sha256:' + hashlib.sha256(body).hexdigest()):
                raise SystemExit(f"{repo}: {asset['name']} does not match what GitHub lists. Not installed.")
            files[asset['name']], checked = body, checked and bool(digest)
    if set(needed) - set(files):
        raise SystemExit(f'{repo}: the latest release has no {", ".join(sorted(set(needed) - set(files)))}. Not installed.')
    manifest = json.loads(files['manifest.json'])
    if plugin_id and manifest.get('id') != plugin_id:
        raise SystemExit(f"{repo}: this is the plugin {manifest.get('id')!r}, not {plugin_id!r}. Not installed.")
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent, prefix='.devos-') as tmp:  # all files or none
        for name, body in files.items():
            (Path(tmp) / 'new' / name).parent.mkdir(exist_ok=True)
            (Path(tmp) / 'new' / name).write_bytes(body)
        (Path(tmp) / 'new').rename(folder)
    return manifest['version'], checked


def get_plugins(root, yes):
    wanted = [(root / '.obsidian/plugins' / name, repo, ('main.js', 'manifest.json'), name) for name, repo in PLUGINS.items()]
    wanted.append((root / '.obsidian/themes' / THEME[0], THEME[1], ('theme.css', 'manifest.json'), None))
    # Obsidian lets a plugin's folder have any name, so look at the ids too.
    have = {read_json(m).get('id') for m in (root / '.obsidian/plugins').glob('*/manifest.json')}
    missing = [w for w in wanted if not w[0].exists() and w[3] not in have - {None}]
    for folder, repo, _, _ in wanted:
        print(f"{'get     ' if (folder, repo) in [m[:2] for m in missing] else 'present '} {folder.name}  https://github.com/{repo}")
    if not missing:
        print('Nothing to download.')
        return
    print('\nThese are programs by other people, not checked by this project. Each comes from its author\'s latest GitHub release.')
    if not yes and input('Download the missing ones into .obsidian? [y/N] ').strip().lower() != 'y':
        print('Nothing changed.')
        return
    failed = []
    for folder, repo, needed, plugin_id in missing:
        try:
            version, checked = get_addon(folder, repo, needed, plugin_id)
            print(f"{folder.name} {version}" + ('' if checked else '  (its author\'s release has no checksum to compare with)'), flush=True)
        except (SystemExit, OSError, subprocess.CalledProcessError, KeyError, ValueError) as error:
            failed.append(folder.name)
            print(f'FAILED {folder.name}: {error}', flush=True)
    print('\nNow open the vault in Obsidian. When it asks, choose "Trust author and enable plugins".')
    if failed:
        raise SystemExit(f"Not installed: {', '.join(failed)}. Run this again, or install them in Obsidian under Settings > Community plugins.")


def installed_version(root, state):
    if state:
        return state['version']
    release = root / '_tools' / 'release.json'
    return read_json(release).get('version', FIRST_VERSION) if release.exists() else FIRST_VERSION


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
        why = 'updater state' if state else '_tools/release.json' if version != FIRST_VERSION else \
            'no version file: vaults without the updater are 1.0.0'
        print(f'Starting point: release {version} ({why}).')
        _, asset = release_asset(f'v{version}')
        base = Release(download(asset, cache))
    return base, new


def refuse_git(root):
    for folder in (root, root.parent):  # a clone keeps the vault in <repo>/vault
        if (folder / '.git').exists():
            raise SystemExit(f'{folder} is a git clone. Update it with `git pull` instead: git keeps your '
                             'commits and merges the release for you.')


# ---------- writing ----------

def default_mode():
    mask = os.umask(0)
    os.umask(mask)
    return 0o666 & ~mask


def write_atomic(path, data):
    """Write through a temporary file in the same folder, so a crash never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = path.stat().st_mode & 0o777 if path.exists() else default_mode()
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.devos-', delete=False) as tmp:
        try:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
        except BaseException:
            tmp.close()
            os.unlink(tmp.name)
            raise
    try:
        os.chmod(tmp.name, mode)
        os.replace(tmp.name, path)
    except BaseException:
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)
        raise


def remove_empty_dirs(root, path):
    """Remove folders the update left empty, up to the vault root."""
    folder = path.parent
    while folder != root and root in folder.parents:
        try:
            folder.rmdir()  # only succeeds when empty
        except OSError:
            return
        folder = folder.parent


def current_fp(path):
    return fingerprint(path.read_bytes()) if path.is_file() and not is_link(path) else None


def preflight(root, actions, new):
    """Check permissions and free space before anything is written."""
    blocked = []
    for a in actions:
        if a['action'] not in WRITES:
            continue
        for rel in (a['disk'], a.get('source_disk')):
            if not rel:
                continue
            path = root / rel
            if path.exists():
                writable = os.access(path, os.W_OK) and os.access(path.parent, os.W_OK)
            else:
                writable = os.access(next(p for p in path.parents if p.exists()), os.W_OK)
            if not writable:
                blocked.append(rel)
    if blocked:
        raise SystemExit('These files or folders are read-only, so nothing was changed:\n  ' + '\n  '.join(blocked))
    need = MARGIN + (new.path.stat().st_size if new.zip else 0)
    for a in actions:
        if a['action'] in WRITES and (root / a['disk']).exists():
            need += (root / a['disk']).stat().st_size  # backup copy
        need += len(a.get('data') or b'') + len(a.get('official') or b'') + len(a.get('merged') or b'')
    free = shutil.disk_usage(root).free
    if free < need:
        raise SystemExit(f'Not enough free disk space: need about {need // 1_000_000} MB, '
                         f'have {free // 1_000_000} MB. Nothing was changed.')


def apply(root, base, new, actions, mine_count, baseline=None):
    if marker_path(root).exists():
        raise SystemExit('The last update stopped part-way. Run `python3 _tools/update.py rollback` first.')
    preflight(root, actions, new)
    stamp = time.strftime('%Y%m%d-%H%M%S')
    backup = root / STATE_DIR / 'backups' / stamp
    while backup.exists():  # two runs in one second
        backup = backup.with_name(backup.name + '-1')
    before, after = {}, {}
    for a in actions:
        if a['action'] not in WRITES:
            continue
        data = a.get('data')
        target = a['disk']
        before[target] = current_fp(root / target)
        after[target] = None if a['action'] == 'delete' else fingerprint(data)
        if 'source_disk' in a:
            before[a['source_disk']] = current_fp(root / a['source_disk'])
            after[a['source_disk']] = after[target] if folded(a['source']) == folded(a['path']) else None
    conflicts = sorted(a['path'] for a in actions if a['action'] == 'conflict')
    backup.mkdir(parents=True)
    for rel, fp in before.items():  # back up first: nothing in the vault is written until this finishes
        if fp is not None:
            target = backup / 'files' / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / rel, target)
    if state_path(root).exists():
        shutil.copy2(state_path(root), backup / 'state.json')
    info = {'format': FORMAT, 'from': base.version(), 'to': new.version(), 'before': before, 'after': after,
            'conflicts': conflicts, 'rolled_back': False}
    write_atomic(backup / 'backup.json', json.dumps(info, indent=2, ensure_ascii=False).encode())
    write_atomic(marker_path(root), json.dumps({'backup': backup.name}).encode())
    try:
        conflicts_dir = root / STATE_DIR / 'conflicts'
        for a in actions:
            kind = a['action']
            if kind in ('rename', 'rename-merge'):  # write in place, then move: also safe for case-only renames
                write_atomic(root / a['source_disk'], a['data'])
                (root / a['disk']).parent.mkdir(parents=True, exist_ok=True)
                os.replace(root / a['source_disk'], root / a['disk'])
                remove_empty_dirs(root, root / a['source_disk'])
            elif kind in ('add', 'update', 'merge'):
                write_atomic(root / a['disk'], a['data'])
            elif kind == 'delete':
                (root / a['disk']).unlink()
                remove_empty_dirs(root, root / a['disk'])
            elif kind == 'conflict':
                write_atomic(conflicts_dir / (a['path'] + '.official'), a['official'])
                if 'merged' in a:
                    write_atomic(conflicts_dir / (a['path'] + '.merged'), a['merged'])
        # Keep the new release as the base for the next update; old cached zips are no longer needed.
        releases = root / STATE_DIR / 'releases'
        releases.mkdir(parents=True, exist_ok=True)
        kept = releases / new.path.name
        if new.zip and new.path.resolve() != kept.resolve():
            with tempfile.NamedTemporaryFile(dir=releases, prefix='.copy-', delete=False) as tmp:
                pass
            shutil.copyfile(new.path, tmp.name)
            os.replace(tmp.name, kept)
        base_rel = kept.relative_to(root / STATE_DIR).as_posix() if new.zip else str(new.path.resolve())
        previous = (load_state(root) or {}).get('conflicts', [])
        state = {'format': FORMAT, 'version': new.version(), 'base': base_rel, 'updated': stamp,
                 'conflicts': sorted(set(previous) | set(conflicts))}
        write_atomic(state_path(root), (json.dumps(state, indent=2, ensure_ascii=False) + '\n').encode())
        for old in releases.glob('*.zip'):
            if old.resolve() != kept.resolve():
                old.unlink()
        text = report(actions, mine_count, base.version(), new.version(), baseline, limit=10 ** 9)
        write_atomic(root / STATE_DIR / 'last-update.md', (text + '\n').encode())
        marker_path(root).unlink()
    except BaseException:
        print('\nThe update stopped part-way. Your vault is partly updated; restore it with '
              '`python3 _tools/update.py rollback`.', file=sys.stderr)
        raise
    return backup


def rollback(root, force=False):
    candidates = []
    for path in sorted((root / STATE_DIR / 'backups').glob('*/backup.json')):
        info = read_json(path)
        if info.get('format') == FORMAT and not info.get('rolled_back'):
            candidates.append((path.parent, info))
    if not candidates:
        raise SystemExit('No update to roll back.')
    folder, info = candidates[-1]
    changed = [rel for rel in info['before']
               if current_fp(root / rel) not in (info['before'][rel], info['after'][rel])]
    if changed and not force:
        raise SystemExit('You changed these files after the update, so rollback stopped before changing '
                         'anything:\n  ' + '\n  '.join(changed) +
                         '\nRun `rollback --force` to roll back anyway; your current copies are saved first in '
                         f'{STATE_DIR}/backups/{folder.name}/kept-at-rollback/.')
    for rel in changed:
        keep = folder / 'kept-at-rollback' / rel
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / rel, keep)
    for rel, fp in info['before'].items():
        path = root / rel
        if fp is None:
            if path.is_file() and not is_link(path) and current_fp(path) != fp:
                path.unlink()
                remove_empty_dirs(root, path)
        elif current_fp(path) != fp:
            write_atomic(path, (folder / 'files' / rel).read_bytes())
    if (folder / 'state.json').exists():
        write_atomic(state_path(root), (folder / 'state.json').read_bytes())
    else:
        state_path(root).unlink(missing_ok=True)
    for rel in info.get('conflicts', []):
        for suffix in ('.official', '.merged'):
            (root / STATE_DIR / 'conflicts' / (rel + suffix)).unlink(missing_ok=True)
    for folder_, _, files in os.walk(root):  # temporary files left by a write that was killed
        for name in files:
            if name.startswith('.devos-'):
                os.unlink(Path(folder_) / name)
    info['rolled_back'] = True
    write_atomic(folder / 'backup.json', json.dumps(info, indent=2, ensure_ascii=False).encode())
    marker_path(root).unlink(missing_ok=True)
    return f"Rolled back the update {info['from']} -> {info['to']} (backup {folder.name})."


def resolve(root, rel, use):
    rel = nfc(rel.replace('\\', '/'))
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
        if re.search(rb'^(<<<<<<< |=======\r?$|>>>>>>> )', data, re.M):
            raise SystemExit(f'Remove the conflict markers in {merged} first, then run this again.')
        write_atomic(root / rel, data)
    for suffix in ('.official', '.merged'):
        Path(str(conflict) + suffix).unlink(missing_ok=True)
    state['conflicts'].remove(rel)
    write_atomic(state_path(root), (json.dumps(state, indent=2, ensure_ascii=False) + '\n').encode())
    return f'Resolved {rel}: kept {"your version" if use == "mine" else use}.'


# ---------- commands ----------

def long_paths(root):
    """On Windows, use the \\\\?\\ prefix so paths over 260 characters still work."""
    if os.name != 'nt' or str(root).startswith('\\\\?\\'):
        return root
    text = str(root)
    return Path('\\\\?\\UNC\\' + text[2:] if text.startswith('\\\\') else '\\\\?\\' + text)


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):  # a Windows console that cannot print a file name must not crash
        sys.stdout.reconfigure(errors='replace')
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
    plug = commands.add_parser('plugins', help='Get the Obsidian plugins and theme this vault uses')
    plug.add_argument('--yes', action='store_true', help='do not ask before downloading')
    roll = commands.add_parser('rollback', help='Undo the last apply')
    roll.add_argument('--force', action='store_true', help='roll back even files you changed since')
    args = parser.parse_args(argv)
    try:
        run(args)
    except (OSError, subprocess.CalledProcessError) as error:  # no network, GitHub down, disk full
        raise SystemExit(f'Stopped: {error}')


def run(args):
    root = args.vault.resolve()
    if not (root / '_tools' / 'vault.py').exists():
        raise SystemExit(f'Not a Dev OS vault: {root}')
    refuse_git(root)
    root = long_paths(root)
    if args.command == 'check':
        current = installed_version(root, load_state(root))
        latest, _ = release_asset()
        newer = version_key(latest) > version_key(current)
        print(f'Installed: {current}. Latest: {latest}. ' +
              ('Run `python3 _tools/update.py plan` to see what changes.' if newer else 'You are up to date.'))
    elif args.command in ('plan', 'apply'):
        if marker_path(root).exists():
            raise SystemExit('The last update stopped part-way. Run `python3 _tools/update.py rollback` first.')
        base, new = sources(root, args)
        if version_key(new.version()) < version_key(base.version()):
            raise SystemExit(f'{new.version()} is older than your {base.version()}; nothing done.')
        actions, mine = plan_update(root, base, new)
        same, present = baseline_check(base, mine)
        baseline = (f'Check of the starting point: {same} of {present} files from release {base.version()} '
                    'are unchanged in your vault.')
        if present and same < present / 2 and not args.base:
            raise SystemExit(baseline + ' That is too few: this vault was probably not installed from '
                             f'{base.version()}. Pass the zip you installed with --base. Nothing was changed.')
        prepare(root, base, new, actions)
        print(report(actions, len(mine), base.version(), new.version(), baseline))
        if args.command == 'apply':
            if not args.yes and input('\nClose Obsidian, then apply these changes? A backup is made first. '
                                      '[y/N] ').strip().lower() != 'y':
                print('Nothing changed.')
                return
            backup = apply(root, base, new, actions, len(mine), baseline)
            print(f'\nDone. Backup: {STATE_DIR}/backups/{backup.name}. '
                  'Undo with `python3 _tools/update.py rollback`.')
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
        print(rollback(root, args.force))
    elif args.command == 'plugins':
        get_plugins(root, args.yes)


if __name__ == '__main__':
    main()

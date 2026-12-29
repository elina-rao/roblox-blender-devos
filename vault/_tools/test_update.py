"""Tests for update.py with small fake releases. Standard library only, no network."""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

import update


def make_release(folder, name, files, version=None):
    """Write a release zip with the same top folder the real release uses."""
    files = {'_tools/vault.py': 'x\n', **files}
    if version:
        files['_tools/release.json'] = json.dumps({'version': version, 'renamed': files.pop('__renamed__', {})})
    path = folder / name
    with zipfile.ZipFile(path, 'w') as z:
        for rel, text in files.items():
            z.writestr('Roblox-DevOS-Vault/' + rel, text if isinstance(text, bytes) else text.encode())
    return path


class MergeLines(unittest.TestCase):
    def merge(self, base, mine, theirs):
        lines, conflicts = update.merge_lines(*(s.splitlines(keepends=True) for s in (base, mine, theirs)))
        return ''.join(lines), conflicts

    def test_separate_edits_combine(self):
        base = 'a\nb\nc\nd\ne\n'
        self.assertEqual(self.merge(base, 'A\nb\nc\nd\ne\n', 'a\nb\nc\nd\nE\n'), ('A\nb\nc\nd\nE\n', 0))

    def test_same_line_conflicts(self):
        text, conflicts = self.merge('a\nb\nc\n', 'a\nMINE\nc\n', 'a\nTHEIRS\nc\n')
        self.assertEqual(conflicts, 1)
        self.assertIn('<<<<<<< your version\nMINE\n=======\nTHEIRS\n>>>>>>> official version\n', text)

    def test_identical_edits_are_not_a_conflict(self):
        self.assertEqual(self.merge('a\nb\n', 'a\nX\n', 'a\nX\n'), ('a\nX\n', 0))

    def test_additions_in_different_places(self):
        self.assertEqual(self.merge('a\nb\nc\n', 'top\na\nb\nc\n', 'a\nb\nc\nend\n'), ('top\na\nb\nc\nend\n', 0))


class MergeJson(unittest.TestCase):
    def test_plugin_list_and_settings(self):
        notes = []
        merged = update.merge_json({'list': ['a', 'b'], 'x': 1, 'y': 1},
                                   {'list': ['a', 'b', 'mine'], 'x': 2, 'y': 1},
                                   {'list': ['a', 'new'], 'x': 3, 'y': 5}, where='f', notes=notes)
        self.assertEqual(merged, {'list': ['a', 'mine', 'new'], 'x': 2, 'y': 5})  # b removed upstream
        self.assertEqual(notes, ['f.x: kept your setting; the release changed it too'])


class Plugins(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.bad = {}
        self.addCleanup(setattr, update, 'fetch', update.fetch)
        update.fetch = self.fetch

    def fetch(self, url, target=None):
        repo = '/'.join(url.split('/')[4:6] if 'api.github.com' in url else url.split('/')[3:5])
        name = next((k for k, v in update.PLUGINS.items() if v == repo), None)
        files = {'manifest.json': json.dumps({'id': name, 'version': '1.2.3'}).encode(),
                 'main.js' if name else 'theme.css': b'code of ' + repo.encode()}
        if 'api.github.com' in url:
            return json.dumps({'assets': [
                {'name': n, 'size': len(b), 'browser_download_url': f'https://github.com/{repo}/{n}',
                 'digest': 'sha256:' + hashlib.sha256(b).hexdigest()} for n, b in files.items()]}).encode()
        return self.bad.get(repo, files[url.rsplit('/', 1)[1]])

    def test_the_list_matches_what_the_vault_turns_on(self):
        on = json.loads((Path(update.__file__).parents[1] / '.obsidian/community-plugins.json').read_text(encoding='utf-8'))
        self.assertEqual(sorted(on), sorted(update.PLUGINS))

    def test_downloads_missing_and_leaves_the_users_own(self):
        mine = self.root / '.obsidian/plugins/my own dataview'
        mine.mkdir(parents=True)
        (mine / 'manifest.json').write_text('{"id": "dataview"}', encoding='utf-8')
        with contextlib.redirect_stdout(io.StringIO()):
            update.get_plugins(self.root, yes=True)
        self.assertFalse((self.root / '.obsidian/plugins/dataview').exists())
        self.assertEqual((self.root / '.obsidian/plugins/quickadd/main.js').read_bytes(), b'code of chhoumann/quickadd')
        self.assertTrue((self.root / '.obsidian/themes/Minimal/theme.css').exists())
        self.assertEqual(len(list((self.root / '.obsidian/plugins').iterdir())), len(update.PLUGINS))  # nothing left behind

    def test_a_changed_file_is_refused_and_the_rest_go_on(self):
        self.bad['chhoumann/quickadd'] = b'code of chhoumann/quickAdd'  # same length, other content
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            update.get_plugins(self.root, yes=True)
        self.assertIn('FAILED quickadd', out.getvalue())
        self.assertFalse((self.root / '.obsidian/plugins/quickadd').exists())
        self.assertTrue((self.root / '.obsidian/plugins/homepage/main.js').exists())


class Update(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        base_files = {
            'untouched.md': 'old\n', 'edited-by-me.md': 'one\ntwo\n', 'both.md': 'a\nb\nc\nd\ne\n',
            'clash.md': 'a\nb\nc\n', 'gone.md': 'bye\n', 'gone-edited.md': 'bye\n', 'deleted-by-me.md': 'v1\n',
            'old name.md': 'same body, long enough to count as a renamed note rather than a coincidence\n', 'pic.png': b'\x89PNG1',
            '.obsidian/community-plugins.json': '["dataview", "old-plugin"]',
            '.obsidian/app.json': '{"theme": "dark", "spellcheck": false}',
        }
        new_files = {
            'untouched.md': 'new\n', 'edited-by-me.md': 'one\ntwo\n', 'both.md': 'a\nb\nc\nd\nE\n',
            'clash.md': 'a\nOFFICIAL\nc\n', 'gone-edited.md': 'bye\n', 'deleted-by-me.md': 'v2\n',
            'new name.md': 'same body, long enough to count as a renamed note rather than a coincidence\n', 'pic.png': b'\x89PNG2', 'added.md': 'fresh\n',
            '.obsidian/community-plugins.json': '["dataview", "tasks"]',
            '.obsidian/app.json': '{"theme": "dark", "spellcheck": true}',
        }
        new_files.pop('gone-edited.md')
        self.base = make_release(self.tmp, 'Roblox-DevOS-Vault-1.0.0.zip', base_files)
        self.new = make_release(self.tmp, 'Roblox-DevOS-Vault-1.1.0.zip', new_files, version='1.1.0')
        self.vault = self.tmp / 'vault'
        with zipfile.ZipFile(self.base) as z:
            z.extractall(self.tmp / 'x')
        shutil.move(self.tmp / 'x' / 'Roblox-DevOS-Vault', self.vault)
        v = self.vault
        (v / 'edited-by-me.md').write_text('one\ntwo\nmy line\n')
        (v / 'both.md').write_text('A\nb\nc\nd\ne\n')
        (v / 'clash.md').write_text('a\nMINE\nc\n')
        (v / 'gone-edited.md').write_text('bye\nkeep me\n')
        (v / 'deleted-by-me.md').unlink()
        (v / 'old name.md').write_text('same body, long enough to count as a renamed note rather than a coincidence\nmy note\n')
        (v / 'pic.png').write_bytes(b'\x89PNGmine')
        (v / 'My Notes').mkdir()
        (v / 'My Notes' / 'idea.md').write_text('mine, see [[old name]]\n')
        (v / '.obsidian' / 'community-plugins.json').write_text('["dataview", "old-plugin", "my-plugin"]')
        (v / '.obsidian' / 'workspace.json').write_text('{"layout": 1}')

    def run_update(self, *extra):
        update.main(['--vault', str(self.vault), 'apply', '--yes', '--new', str(self.new), '--base', str(self.base),
                     *extra])

    def test_apply_keeps_user_work_and_takes_official_changes(self):
        self.run_update()
        v = self.vault
        self.assertEqual((v / 'untouched.md').read_text(), 'new\n')
        self.assertEqual((v / 'edited-by-me.md').read_text(), 'one\ntwo\nmy line\n')
        self.assertEqual((v / 'both.md').read_text(), 'A\nb\nc\nd\nE\n')
        self.assertEqual((v / 'clash.md').read_text(), 'a\nMINE\nc\n')  # conflict: untouched
        self.assertFalse((v / 'gone.md').exists())
        self.assertEqual((v / 'gone-edited.md').read_text(), 'bye\nkeep me\n')
        self.assertFalse((v / 'deleted-by-me.md').exists())
        self.assertFalse((v / 'old name.md').exists())
        self.assertEqual((v / 'new name.md').read_text(), 'same body, long enough to count as a renamed note rather than a coincidence\nmy note\n')  # rename keeps edits
        self.assertEqual((v / 'pic.png').read_bytes(), b'\x89PNGmine')
        self.assertEqual((v / 'added.md').read_text(), 'fresh\n')
        self.assertEqual((v / 'My Notes' / 'idea.md').read_text(), 'mine, see [[old name]]\n')
        self.assertIn('update links to [[old name]] in: My Notes/idea.md', (v / '.devos' / 'last-update.md').read_text())
        self.assertEqual(json.loads((v / '.obsidian' / 'community-plugins.json').read_text()),
                         ['dataview', 'my-plugin', 'tasks'])
        self.assertEqual(json.loads((v / '.obsidian' / 'app.json').read_text()), {'theme': 'dark', 'spellcheck': True})
        self.assertEqual((v / '.obsidian' / 'workspace.json').read_text(), '{"layout": 1}')
        state = json.loads((v / '.devos' / 'state.json').read_text())
        self.assertEqual(state['version'], '1.1.0')
        self.assertEqual(state['conflicts'], ['clash.md', 'pic.png'])
        self.assertIn('MINE', (v / '.devos' / 'conflicts' / 'clash.md.merged').read_text())
        self.assertEqual((v / '.devos' / 'conflicts' / 'pic.png.official').read_bytes(), b'\x89PNG2')

    def test_second_run_changes_nothing(self):
        self.run_update()
        before = update.scan_vault(self.vault)
        actions, _ = update.plan_update(self.vault, update.Release(self.new), update.Release(self.new))
        self.assertEqual(actions, [])
        self.assertEqual(update.scan_vault(self.vault), before)

    def test_rollback_restores_everything(self):
        before = update.scan_vault(self.vault)
        self.run_update()
        update.main(['--vault', str(self.vault), 'rollback'])
        self.assertEqual(update.scan_vault(self.vault), before)
        self.assertFalse((self.vault / '.devos' / 'state.json').exists())

    def test_resolve_conflicts(self):
        self.run_update()
        update.main(['--vault', str(self.vault), 'resolve', 'pic.png', '--use', 'official'])
        self.assertEqual((self.vault / 'pic.png').read_bytes(), b'\x89PNG2')
        merged = self.vault / '.devos' / 'conflicts' / 'clash.md.merged'
        with self.assertRaises(SystemExit):  # markers still there
            update.main(['--vault', str(self.vault), 'resolve', 'clash.md', '--use', 'merged'])
        merged.write_text('a\nMINE and OFFICIAL\nc\n')
        update.main(['--vault', str(self.vault), 'resolve', 'clash.md', '--use', 'merged'])
        self.assertEqual((self.vault / 'clash.md').read_text(), 'a\nMINE and OFFICIAL\nc\n')
        self.assertEqual(json.loads((self.vault / '.devos' / 'state.json').read_text())['conflicts'], [])

    def test_windows_line_endings_are_not_edits(self):
        (self.vault / 'untouched.md').write_bytes(b'old\r\n')
        self.run_update()
        self.assertEqual((self.vault / 'untouched.md').read_text(), 'new\n')

    def test_tampered_download_is_rejected(self):
        original = update.fetch
        update.fetch = lambda url, target=None: Path(target).write_bytes(b'not the release')
        self.addCleanup(setattr, update, 'fetch', original)
        asset = {'name': 'Roblox-DevOS-Vault-9.9.9.zip', 'size': 15, 'browser_download_url': 'https://example.invalid',
                 'digest': 'sha256:' + '0' * 64}
        with self.assertRaises(SystemExit):
            update.download(asset, self.tmp / 'cache')
        self.assertEqual(list((self.tmp / 'cache').iterdir()), [])

    def test_unsafe_zip_is_rejected(self):
        bad = self.tmp / 'bad.zip'
        with zipfile.ZipFile(bad, 'w') as z:
            z.writestr('Roblox-DevOS-Vault/_tools/vault.py', 'x')
            z.writestr('Roblox-DevOS-Vault/../../evil.md', 'x')
        with self.assertRaises(SystemExit):
            update.Release(bad)

    def test_git_clone_is_refused(self):
        (self.vault / '.git').mkdir()
        with self.assertRaises(SystemExit):
            self.run_update()



LONG = 'a note body long enough to be recognised when it is renamed or moved by a user\n'


class Hardening(unittest.TestCase):
    """Security, platform and failure cases. Each builds a tiny base and new release and a vault."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def build(self, base_files, new_files, new_version='1.1.0'):
        self.base = make_release(self.tmp, 'Roblox-DevOS-Vault-1.0.0.zip', base_files)
        self.new = make_release(self.tmp, 'Roblox-DevOS-Vault-1.1.0.zip', new_files, version=new_version)
        self.vault = self.tmp / 'vault'
        with zipfile.ZipFile(self.base) as z:
            z.extractall(self.tmp / 'x')
        shutil.move(str(self.tmp / 'x' / 'Roblox-DevOS-Vault'), str(self.vault))
        return self.vault

    def apply(self, *extra):
        update.main(['--vault', str(self.vault), 'apply', '--yes', '--new', str(self.new), '--base', str(self.base),
                     *extra])

    def rollback(self, *extra):
        update.main(['--vault', str(self.vault), 'rollback', *extra])

    def snapshot(self):
        return {p.relative_to(self.vault).as_posix(): p.read_bytes() for p in self.vault.rglob('*')
                if p.is_file() and '.devos' not in p.parts}

    # --- malicious or damaged archives ---

    def test_unsafe_names_are_refused(self):
        # On Windows, zipfile itself reads 'a\\b.md' as the safe path 'a/b.md'; '..\\' must still be refused.
        names = ['../evil.md', '..\\evil.md', '/abs.md', 'C:evil.md', 'con.md', 'dir/trailing.', 'x\x01.md']
        if os.name != 'nt':
            names.append('a\\b.md')
        for name in names:
            path = self.tmp / 'bad.zip'
            with zipfile.ZipFile(path, 'w') as z:
                z.writestr('Roblox-DevOS-Vault/_tools/vault.py', 'x')
                z.writestr('Roblox-DevOS-Vault/' + name, 'x')
            with self.assertRaises(SystemExit, msg=name):
                update.Release(path)

    def test_names_differing_only_in_case_are_refused(self):
        path = make_release(self.tmp, 'dup.zip', {'Note.md': 'a', 'note.md': 'b'})
        with self.assertRaises(SystemExit):
            update.Release(path)

    def test_damaged_zip_is_refused(self):
        good = make_release(self.tmp, 'good.zip', {'a.md': 'x' * 1000})
        bad = self.tmp / 'bad.zip'
        bad.write_bytes(good.read_bytes()[:200])
        with self.assertRaises(SystemExit):
            update.Release(bad)

    def test_symlink_entry_in_zip_becomes_a_plain_file(self):
        self.build({'a.md': 'x\n'}, {'a.md': 'x\n'})
        with zipfile.ZipFile(self.new, 'a') as z:
            info = zipfile.ZipInfo('Roblox-DevOS-Vault/link.md')
            info.external_attr = (0o120777 << 16)  # marked as a symlink
            z.writestr(info, '/etc/passwd')
        self.apply()
        link = self.vault / 'link.md'
        self.assertFalse(link.is_symlink())
        self.assertEqual(link.read_text(), '/etc/passwd')

    def test_symlinked_folder_in_vault_is_never_written_through(self):
        outside = self.tmp / 'outside'
        outside.mkdir()
        (outside / 'note.md').write_text('old\n')
        self.build({'Linked/note.md': 'old\n'}, {'Linked/note.md': 'new\n', 'Linked/added.md': 'add\n'})
        shutil.rmtree(self.vault / 'Linked')
        try:
            (self.vault / 'Linked').symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest('this system does not allow symlinks')
        self.apply()
        self.assertEqual((outside / 'note.md').read_text(), 'old\n')
        self.assertFalse((outside / 'added.md').exists())
        self.assertIn('symbolic link', (self.vault / '.devos' / 'last-update.md').read_text())

    @unittest.skipUnless(os.name == 'nt', 'Windows junctions')
    def test_junction_in_vault_is_never_written_through(self):
        outside = self.tmp / 'outside'
        outside.mkdir()
        (outside / 'note.md').write_text('old\n')
        self.build({'Linked/note.md': 'old\n'}, {'Linked/note.md': 'new\n'})
        shutil.rmtree(self.vault / 'Linked')
        subprocess.run(['cmd', '/c', 'mklink', '/J', str(self.vault / 'Linked'), str(outside)], check=True,
                       capture_output=True)
        self.assertTrue(update.is_link(self.vault / 'Linked'))
        self.apply()
        self.assertEqual((outside / 'note.md').read_text(), 'old\n')

    # --- checksums and downloads ---

    def test_missing_checksum_is_refused(self):
        with self.assertRaises(SystemExit):
            update.download({'name': 'Roblox-DevOS-Vault-9.9.9.zip', 'size': 1, 'browser_download_url': 'x'},
                            self.tmp / 'cache')

    def test_interrupted_download_leaves_nothing(self):
        def broken(url, target=None):
            Path(target).write_bytes(b'half')
            raise OSError('connection reset')
        original, update.fetch = update.fetch, broken
        self.addCleanup(setattr, update, 'fetch', original)
        asset = {'name': 'Roblox-DevOS-Vault-9.9.9.zip', 'size': 4, 'browser_download_url': 'x',
                 'digest': 'sha256:' + '0' * 64}
        with self.assertRaises(OSError):
            update.download(asset, self.tmp / 'cache')
        self.assertEqual(list((self.tmp / 'cache').iterdir()), [])

    def test_not_enough_space_for_download(self):
        original = shutil.disk_usage
        shutil.disk_usage = lambda path: original(path)._replace(free=1)
        self.addCleanup(setattr, shutil, 'disk_usage', original)
        asset = {'name': 'Roblox-DevOS-Vault-9.9.9.zip', 'size': 10, 'browser_download_url': 'x',
                 'digest': 'sha256:' + '0' * 64}
        with self.assertRaises(SystemExit):
            update.download(asset, self.tmp / 'cache')

    # --- names on Mac and Windows ---

    def test_case_only_rename(self):
        self.build({'Note.md': LONG}, {'note.md': LONG})
        self.apply()
        names = [p.name for p in self.vault.iterdir() if p.suffix == '.md']
        self.assertEqual(names, ['note.md'])
        self.assertEqual((self.vault / 'note.md').read_text(), LONG)

    def test_new_file_never_overwrites_a_file_differing_in_case(self):
        self.build({'a.md': 'x\n'}, {'a.md': 'x\n', 'My Note.md': 'official\n'})
        (self.vault / 'my note.md').write_text('personal\n')
        self.apply()
        self.assertEqual((self.vault / 'my note.md').read_text(), 'personal\n')
        state = json.loads((self.vault / '.devos' / 'state.json').read_text())
        self.assertEqual(state['conflicts'], ['My Note.md'])

    def test_decomposed_unicode_name_is_the_same_note(self):
        nfc_name, nfd_name = 'Pok\u00e9mon.md', 'Poke\u0301mon.md'
        self.build({}, {})
        self.base = make_release(self.tmp, 'b.zip', {nfc_name: 'old\n'})
        self.new = make_release(self.tmp, 'n.zip', {nfc_name: 'new\n'}, version='1.1.0')
        for p in self.vault.glob('*.md'):
            p.unlink()
        (self.vault / nfd_name).write_text('old\n')
        self.apply()
        notes = [p for p in self.vault.iterdir() if p.suffix == '.md']
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0].read_text(), 'new\n')

    def test_crlf_and_bom_are_kept_in_merges(self):
        self.build({'n.md': 'a\nb\nc\nd\ne\n'}, {'n.md': 'a\nb\nc\nd\nE\n'})
        (self.vault / 'n.md').write_bytes('\ufeffA\r\nb\r\nc\r\nd\r\ne\r\n'.encode())
        self.apply()
        self.assertEqual((self.vault / 'n.md').read_bytes(), '\ufeffA\r\nb\r\nc\r\nd\r\nE\r\n'.encode())

    @unittest.skipIf(os.name == 'nt', 'POSIX file modes')
    def test_file_mode_is_kept(self):
        self.build({'n.md': 'old\n'}, {'n.md': 'new\n'})
        (self.vault / 'n.md').chmod(0o640)
        self.apply()
        self.assertEqual((self.vault / 'n.md').stat().st_mode & 0o777, 0o640)

    def test_read_only_file_stops_before_any_change(self):
        self.build({'n.md': 'old\n', 'm.md': 'old\n'}, {'n.md': 'new\n', 'm.md': 'new\n'})
        (self.vault / 'n.md').chmod(0o444)
        self.addCleanup((self.vault / 'n.md').chmod, 0o644)
        if os.access(self.vault / 'n.md', os.W_OK):
            self.skipTest('running as an administrator, read-only files are writable')
        before = self.snapshot()
        with self.assertRaises(SystemExit):
            self.apply()
        self.assertEqual(self.snapshot(), before)

    def test_paths_longer_than_windows_limit(self):
        deep = '/'.join(['a folder name that is quite long'] * 7) + '/note.md'  # about 240 characters
        self.base = make_release(self.tmp, 'b.zip', {deep: 'old\n'})
        self.new = make_release(self.tmp, 'n.zip', {deep: 'new\n'}, version='1.1.0')
        self.vault = self.tmp / 'vault'
        root = update.long_paths(self.vault)
        for rel, text in (('_tools/vault.py', 'x\n'), (deep, 'old\n')):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text)
        self.apply()
        self.assertEqual((root / deep).read_text(), 'new\n')
        self.rollback()
        self.assertEqual((root / deep).read_text(), 'old\n')

    # --- migration ---

    def test_note_moved_in_obsidian_still_gets_updates(self):
        self.build({'Old Place/Guide.md': LONG}, {'Old Place/Guide.md': LONG + 'new line\n'})
        (self.vault / 'Mine').mkdir()
        shutil.move(str(self.vault / 'Old Place' / 'Guide.md'), str(self.vault / 'Mine' / 'Guide.md'))
        self.apply()
        self.assertEqual((self.vault / 'Mine' / 'Guide.md').read_text(), LONG + 'new line\n')
        self.assertFalse((self.vault / 'Old Place' / 'Guide.md').exists())

    def test_small_identical_files_are_not_renames(self):
        self.build({'old.md': 'tiny\n'}, {'new.md': 'tiny\n'})
        (self.vault / 'old.md').write_text('tiny\nmine\n')
        self.apply()
        self.assertEqual((self.vault / 'old.md').read_text(), 'tiny\nmine\n')  # kept, not moved
        self.assertEqual((self.vault / 'new.md').read_text(), 'tiny\n')

    def test_removed_folder_is_cleaned_up(self):
        self.build({'Gone/a.md': 'x\n', 'keep.md': 'k\n'}, {'keep.md': 'k\n'})
        self.apply()
        self.assertFalse((self.vault / 'Gone').exists())

    def test_hand_downloaded_updater_is_replaced(self):
        self.build({'a.md': 'x\n'}, {'a.md': 'x\n', '_tools/update.py': 'new updater\n'})
        (self.vault / '_tools' / 'update.py').write_text('older updater\n')
        self.apply()
        self.assertEqual((self.vault / '_tools' / 'update.py').read_text(), 'new updater\n')

    def test_baseline_check_counts_unchanged_files(self):
        self.build({'a.md': 'x\n', 'b.md': 'y\n'}, {'a.md': 'x\n'})
        (self.vault / 'b.md').write_text('changed\n')
        mine = update.scan_vault(self.vault)
        self.assertEqual(update.baseline_check(update.Release(self.base), mine), (2, 3))  # vault.py, a.md

    def test_wrong_starting_point_is_refused(self):
        self.build({f'n{i}.md': f'{i}\n' for i in range(6)}, {'n0.md': 'new\n'})
        for p in self.vault.glob('n*.md'):
            p.write_text('rewritten\n')
        (self.vault / '_tools' / 'vault.py').write_text('changed\n')
        originals = update.release_asset, update.download
        update.release_asset = lambda tag=None: ('1.0.0', {})
        update.download = lambda asset, folder: self.base
        self.addCleanup(lambda: (setattr(update, 'release_asset', originals[0]),
                                 setattr(update, 'download', originals[1])))
        with self.assertRaises(SystemExit) as stop:
            update.main(['--vault', str(self.vault), 'apply', '--yes', '--new', str(self.new)])
        self.assertIn('too few', str(stop.exception))
        self.assertFalse((self.vault / '.devos').exists())

    # --- failure recovery ---

    def test_interrupted_apply_then_rollback(self):
        self.build({'a.md': 'a\n', 'b.md': 'b\n', 'c.md': 'c\n'}, {'a.md': 'A\n', 'b.md': 'B\n', 'c.md': 'C\n'})
        before = self.snapshot()
        original, calls = update.write_atomic, []

        def crash(path, data):
            calls.append(path)
            if len(calls) == 4:  # backup.json and the marker are written first
                raise OSError('disk full')
            original(path, data)
        update.write_atomic = crash
        self.addCleanup(setattr, update, 'write_atomic', original)
        with self.assertRaises(SystemExit):
            self.apply()
        update.write_atomic = original
        self.assertNotEqual(self.snapshot(), before)  # really stopped part-way
        with self.assertRaises(SystemExit):  # a new update refuses until rollback
            self.apply()
        (self.vault / '.devos-tmp123').write_text('left by a killed write')
        self.rollback()
        self.assertEqual(self.snapshot(), before)

    def test_failed_rollback_can_be_run_again(self):
        self.build({'a.md': 'a\n', 'b.md': 'b\n'}, {'a.md': 'A\n', 'b.md': 'B\n'})
        before = self.snapshot()
        self.apply()
        original, calls = update.write_atomic, []

        def crash(path, data):
            calls.append(path)
            if len(calls) == 2:
                raise OSError('disk full')
            original(path, data)
        update.write_atomic = crash
        with self.assertRaises(SystemExit):
            self.rollback()
        update.write_atomic = original
        self.rollback()
        self.assertEqual(self.snapshot(), before)

    def test_not_enough_disk_space_changes_nothing(self):
        self.build({'a.md': 'a\n'}, {'a.md': 'A\n'})
        before = self.snapshot()
        original = shutil.disk_usage
        shutil.disk_usage = lambda path: original(path)._replace(free=1)
        self.addCleanup(setattr, shutil, 'disk_usage', original)
        with self.assertRaises(SystemExit):
            self.apply()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.vault / '.devos' / 'backups').exists())

    def test_rollback_protects_edits_made_after_the_update(self):
        self.build({'a.md': 'a\n'}, {'a.md': 'A\n', 'new.md': 'n\n'})
        self.apply()
        (self.vault / 'new.md').write_text('my edit after updating\n')
        with self.assertRaises(SystemExit):
            self.rollback()
        self.assertEqual((self.vault / 'a.md').read_text(), 'A\n')  # nothing rolled back
        self.rollback('--force')
        self.assertEqual((self.vault / 'a.md').read_text(), 'a\n')
        saved = list((self.vault / '.devos' / 'backups').glob('*/kept-at-rollback/new.md'))
        self.assertEqual(saved[0].read_text(), 'my edit after updating\n')

    def test_second_rollback_has_nothing_to_undo(self):
        self.build({'a.md': 'a\n'}, {'a.md': 'A\n'})
        self.apply()
        self.rollback()
        with self.assertRaises(SystemExit):
            self.rollback()
        self.assertEqual((self.vault / 'a.md').read_text(), 'a\n')


if __name__ == '__main__':
    unittest.main()

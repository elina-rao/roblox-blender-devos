"""Tests for update.py with small fake releases. Standard library only, no network."""
import json
import shutil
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


class Update(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        base_files = {
            'untouched.md': 'old\n', 'edited-by-me.md': 'one\ntwo\n', 'both.md': 'a\nb\nc\nd\ne\n',
            'clash.md': 'a\nb\nc\n', 'gone.md': 'bye\n', 'gone-edited.md': 'bye\n', 'deleted-by-me.md': 'v1\n',
            'old name.md': 'same body\n', 'pic.png': b'\x89PNG1',
            '.obsidian/community-plugins.json': '["dataview", "old-plugin"]',
            '.obsidian/app.json': '{"theme": "dark", "spellcheck": false}',
        }
        new_files = {
            'untouched.md': 'new\n', 'edited-by-me.md': 'one\ntwo\n', 'both.md': 'a\nb\nc\nd\nE\n',
            'clash.md': 'a\nOFFICIAL\nc\n', 'gone-edited.md': 'bye\n', 'deleted-by-me.md': 'v2\n',
            'new name.md': 'same body\n', 'pic.png': b'\x89PNG2', 'added.md': 'fresh\n',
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
        (v / 'old name.md').write_text('same body\nmy note\n')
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
        self.assertEqual((v / 'new name.md').read_text(), 'same body\nmy note\n')  # rename keeps edits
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


if __name__ == '__main__':
    unittest.main()

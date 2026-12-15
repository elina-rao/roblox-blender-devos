# Updating your vault

Status: tested on 2026-12-15 with fake releases (13 unit tests) and on a copy of a real 1.0.0 vault with a simulated 1.1.0 release. No real release after 1.0.0 exists yet, so no user has run it on a live update.

This guide is for people who installed the vault from a release zip, opened it in Obsidian and changed it. The updater brings in the new official files and keeps your work.

## The short version

Run these from your vault folder (the one with `_tools/` in it):

```shell
python3 _tools/update.py check      # is there a newer release?
python3 _tools/update.py plan       # see every change first; your notes are not touched
python3 _tools/update.py apply      # back up, then update
```

On the copy of a full vault (about 3,000 files), `plan` and `apply` each took about 1 second, plus one download of about 100 MB.

If something looks wrong afterwards, undo the whole update:

```shell
python3 _tools/update.py rollback
```

## First update from 1.0.0

Version 1.0.0 shipped without the updater. Download `update.py` from the newest release on the [Releases page](https://github.com/elina-rao/roblox-blender-devos/releases), put it in your vault's `_tools/` folder, then run the three commands above. The first update also downloads the 1.0.0 zip once, to see what you changed.

## What happens to each kind of file

The updater compares three versions of every file: the release you installed, your vault, and the new release. Windows line endings alone never count as an edit.

| Your file | The release | Result |
|---|---|---|
| Not changed by you | Changed | Replaced with the new official version |
| Changed by you | Not changed | Kept as yours |
| Changed by you | Changed in other lines | Both edits merged into one file |
| Changed by you | Changed in the same lines | **Conflict**: your file is left alone; see below |
| Your own new note, skill, template or folder | — | Never touched |
| Not changed by you | Removed | Removed (a copy is in the backup) |
| Changed by you | Removed | Kept, and listed in the report |
| Deleted by you | Still there | Stays deleted |
| Any | Renamed | Moved to the new name, with your edits. Your own notes are never edited, so the report lists those that still link to the old name |
| A file you made with the same name as a new official file | — | Conflict; yours is kept |

### Obsidian settings, plugins and themes

- **Settings** in `.obsidian/*.json` are merged setting by setting. A setting you changed keeps your value. A setting you didn't change takes the release's value. If the release also changed a setting you changed, yours wins and the report says so. The list of enabled community plugins is merged too: plugins you added stay, plugins the release adds are added.
- **Plugin and theme code** (`.obsidian/plugins/`, `.obsidian/themes/`) is never shipped or touched. When the release enables a new plugin, Obsidian offers to install it the next time you open the vault.
- **Your window layout** (`.obsidian/workspace.json`) and **Obsidian's trash** (`.trash/`) are never touched.

## Conflicts

When both sides changed the same lines, your file stays exactly as it was. The updater saves the official version next to it, in a hidden folder:

```shell
python3 _tools/update.py conflicts
```

For each conflict this shows:

- `.devos/conflicts/<note>.official`: the new official version.
- `.devos/conflicts/<note>.merged`: both versions in one file, with the clashing lines marked `<<<<<<< your version` … `=======` … `>>>>>>> official version`. Images and other binary files have no merged file.

Then choose one:

```shell
python3 _tools/update.py resolve "08 Coding/Combat Systems.md" --use mine       # keep yours
python3 _tools/update.py resolve "08 Coding/Combat Systems.md" --use official   # take the release's
python3 _tools/update.py resolve "08 Coding/Combat Systems.md" --use merged     # after editing the .merged file
```

`--use merged` refuses while conflict markers are still in the file. Open conflicts are kept between updates, so there is no rush.

## The `.devos` folder

The updater keeps its state in `.devos/` inside your vault. Obsidian hides folders that start with a dot, and the vault search tool skips this one.

| Path | What it is |
|---|---|
| `state.json` | Installed version and open conflicts |
| `releases/` | The zip of the release you have now (about 100 MB). The next update compares against it. If you delete it, the next update downloads it again |
| `backups/` | One folder per update, with every file it changed or removed. `rollback` uses the newest one. Delete old backups whenever you like |
| `conflicts/` | Official versions waiting for your decision |
| `last-update.md` | The full report of the last update |

## Safety

- `plan` changes no notes. It only downloads the release into `.devos/releases/`.
- `apply` writes the backup before it changes any file.
- Downloads come only from this project's GitHub releases. They are checked against the SHA-256 checksum that GitHub publishes, and a mismatch is rejected. Zip entries that point outside the vault are refused.
- If your Python cannot verify HTTPS certificates (common with the python.org installer on macOS), the updater uses `curl`, which still verifies them.
- The updater sends nothing about your vault anywhere. Its only network requests are GitHub's public release list and the zip download.

## Not for these installs

- **A git clone of this repo**: use `git pull`. Git keeps your commits and merges the release itself; the updater refuses to run there.
- **The Claude Code plugin copy** (`/plugin install roblox-devos`): Claude Code replaces that copy on every plugin update, so don't edit it. Keep your own vault from a release zip and update it with this guide.

## For maintainers: making a release the updater can use

1. Set the same version in `.claude-plugin/plugin.json` and `vault/_tools/release.json`.
2. In `release.json`, list notes that were **renamed and edited** in this release under `"renamed": {"old/path.md": "new/path.md"}`. Pure renames are detected without it. Empty the list again after the release.
3. Commit, run `scripts/check.sh`, then run `scripts/build_vault_release.sh`. It builds `dist/Roblox-DevOS-Vault-<version>.zip` from committed files only, so the bytes match what the updater compares against, and copies `update.py` for 1.0.0 users.
4. Attach both files to the GitHub release `v<version>`. Releases need the owner's approval (`docs/architecture/GIT_WORKFLOW_AND_RELEASE_POLICY.md`).
5. When a note is renamed, also fix the links to it in the official notes, so `vault.py check` passes.

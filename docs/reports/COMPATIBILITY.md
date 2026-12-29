# What works where

State on 2026-12-29, for the branch after 1.1.0. "Pass" means it was run there. Automatic runs use GitHub's own machines; Mac runs were done on an Apple silicon Mac.

| What | macOS | Windows | Linux |
|---|---|---|---|
| Claude Code: add the marketplace, install, update, session hint, own-notes search (`scripts/test_portability.py`) | Pass, version 2.1.358 | Pass | Pass |
| Codex: the same | Pass, version 0.162.1 | Pass | Pass |
| Installer (`scripts/install.py`) | Pass | Pass | Pass |
| Vault tool and updater, Python 3.10 and 3.13 | Pass | Pass | Pass |
| Vault search answers with the user's own notes, in a real Claude Code chat | Pass, 6 of 6 | Not tested | Not tested |
| Obsidian plugin download (`update.py plugins`) | Pass, all 10 load in Obsidian 1.15.1 | Unit tests only | Unit tests only |
| Game template: install tools, format, lint, build | Pass | Pass | Not tested |
| Luau tests of the kit | Pass | Runs for every pull request | Not tested |
| Blender scripts' self-test | Pass, Blender 5.2.2 | Pass | Not tested |
| A model from a real photo | Pass, one phone box | Not tested | Not tested |
| Roblox Studio tests | Pass, one player | Not tested | Studio does not exist there |

## Not tested anywhere
- The "do you trust this?" windows of both apps. The tests skip them.
- Auto-update of the Claude Code plugin arriving by itself.
- Claude Code on Windows without Git Bash.
- `publish_place.py` against Roblox. It was tested against a local stand-in.
- The FiveM guides on a FiveM server.
- Skills that are installed on the maintainer's machine and named in the skills map. They are not part of this download.

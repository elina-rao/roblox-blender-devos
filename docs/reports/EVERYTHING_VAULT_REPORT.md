# Everything-vault work, 2026-12-28

## Token use, before and after
Method: 16 questions, each one `vault.py search -k 5` plus reading the top note whole, counted in words. Words are a stand-in for tokens. Before = commit `a097c8b`.

| | Before | After the new notes | After leaving index files out of search |
|---|---|---|---|
| Mean words per lookup | 6,872 | 9,492 | 3,244 |
| Right note first | 4/16 | 6/16 | 6/16 |
| Right note in top 3 | 7/16 | 11/16 | 12/16 |

Six of the questions are about topics that had no note before, so compare the ten original questions for a fair view: top 3 went from 7/10 to 8/10, first place stayed 4/10, and words per lookup fell from 8,322 to 3,320. Reading only one section (as the skill says) costs less than these numbers.

The instructions loaded every session (`CLAUDE.md` and the skills) did not change size. `vault/AGENTS.md` grew by about 100 words.

## Weaknesses left
- Most new notes are not run in Studio. Note code marked `check: run` is pure logic only.
- The coverage map is by area, not by page or API. COVERED means a note exists, not that it was tested.
- Imported LihFolk notes are their author's claims, and some are older than the engine.
- Search matches words. Everyday questions still miss: the right note is first only 6 times in 16.
- The update checker does not see edits inside a page, and does not check Blender or FiveM.
- Not tested: FBX import in Studio after the exporter changes, voice radio with two people, SLIM in a published place, dragging a lever by hand.
- After the final code review, `TowLine`, `VoiceRadio` and `Lever` were changed and run again in Studio on 2026-12-29: 25 of 25 checks pass. The radio fix for someone who joins while another player talks still needs two real players.
- No FiveM code was run on a server. The FiveM section is small.
- The rescue systems were not played by several people.
- `install.py` was not tested on Windows.
- The skills map is a snapshot of one machine.

## One vault or several
Keep one repository and one vault. The notes link across Roblox, Blender and FiveM, and one search and one coverage map are easier to keep current. Split FiveM out only if it grows into a large codebase of its own.

## Name
Nothing was renamed. The current name, Roblox × Blender Development OS, leaves out FiveM. If you rename, use **Game Dev OS** (`game-devos`). A rename breaks the install commands people already use, so do it at a release and update the README in the same change.

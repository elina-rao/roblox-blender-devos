# Blender to Roblox skills for Claude Code

Two skills that let Claude Code make Roblox models in Blender, check them for common faults and put them in Roblox Studio.

| Skill | Makes |
|---|---|
| [`blender-model`](blender-model/SKILL.md) | Props, tools, pets, buildings and map pieces |
| [`roblox-character`](roblox-character/SKILL.md) | R15 characters that move with Roblox's own animations |

![A stone guard made by roblox-character/example.py, shown in the middle of a step](images/mossback.png)

## What it does

- A model is one short Python file. Blender builds it without opening a window.
- Before exporting, it checks the size, the triangle count, loose pieces and surfaces that would flicker. If one of these fails, no new `.glb` is written.
- It then reads the exported `.glb` back to check part names, sizes and colours, and deletes it if something is wrong.
- It draws every model in six views, one of them beside a player for scale.
- You can try a model in Studio before you upload it. This puts temporary files in Studio's own content folder; `try_in_studio.py clean` removes them.

## You need

- Windows. The step that tries models in Studio only works there; nothing here has been tested on a Mac.
- Blender 5. Tested with 5.3.1.
- Python 3, Roblox Studio and Claude Code.
- The Roblox Studio MCP server connected to Claude Code, if Claude should do the Studio steps for you. The skills use its tools `execute_luau`, `insert_asset`, `open_cloud_invoke`, `get_studio_state` and `screen_capture`.

## Install

Download this repository, then copy `blender-model` and `roblox-character` into the `.claude/skills` folder in your user folder. Create that folder if it is missing. Keep both folder names: the character skill uses the model skill.

Then ask Claude Code for something like "make a miner's lantern for my Roblox game".

## Try it without Claude

In Git Bash, with the path to your own Blender:

```bash
BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
"$BLENDER" --background --factory-startup --python-exit-code 1 --python ~/.claude/skills/blender-model/make.py -- ~/.claude/skills/blender-model/example.py
```

The last line should be `RESULT all checks passed`. The model goes to an `export` folder and its picture to a `previews` folder, both next to `example.py`. Files of the same name there are overwritten.

`selftest.py` tests the checks themselves. Run it like `example.py`. It is meant to fail, with four `FAULT` lines for the model `Broken` and none for `Wall`.

## Limits

- The look is low-poly toy bricks with painted colours. There are no image textures.
- Characters have been tried as NPCs in Studio playtests, not as a player's own character.

Written with Claude Code. [MIT licence](LICENSE).

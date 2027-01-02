# Game triangle optimiser

A skill for Claude that cuts the triangles of a 3D model and shows, with pictures, whether it still looks the same.

1. Install Blender 4.2 or newer (free, blender.org).
2. Put this folder in `~/.claude/skills/` (Windows: `C:\Users\<you>\.claude\skills\`), so that you get `skills/game-tri-optimizer/SKILL.md`. In the Claude app you can also add the zip under the skills settings, but the tool needs Blender, so use Claude Code on your own computer.
3. Say: "This model has too many triangles, optimise it: C:/models/tree.glb".

It works without Claude too:
`blender -b --factory-startup -P scripts/tri_cut.py -- in=tree.glb out=result`

Your original file is never changed. Open `compare.png` in the result folder: before, after, difference.
To try it first: `BLENDER="path to blender" sh tests/run.sh` makes five sample models and runs every mode (about a minute).

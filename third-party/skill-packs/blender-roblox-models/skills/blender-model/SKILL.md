---
name: blender-model
description: Use when a Roblox game needs a new or changed 3D model (prop, tool, pet, building, rock, map piece), when the user says "make a model", "model this" or "use Blender", or when a Blender model arrives in Roblox with wrong colours, the wrong size, turned around, flickering or with loose pieces.
---

# Blender models for Roblox

For a character that walks, use the `roblox-character` skill, which builds on this one.

A model is a short Python file in the game's project. One Blender command builds it, checks it, draws it from six sides and exports it for Roblox. It needs no open Blender window and no Blender connection.

## Rules

1. Every model is made in Blender with this kit. Parts in Studio are only grey test shapes.
2. Grey shapes first, then details, colours last.
3. Original designs, and every model has its own outline. The same body with a new colour or hat is not a new model.
4. Follow the game's own look: read its style notes and open pictures of its existing models first.
5. An upload is permanent on the user's account. Show the picture, ask, wait for a yes. Every new file and every new version needs its own yes.

## Steps

| Step | Do | Done when |
|---|---|---|
| 1 Brief | Write in the file's first lines: what it is, where players see it, its size in studs, where a player has it (`ground`, `hand`, `back`, `head`) and its look. Ask the user only what the game's files cannot answer. | The size makes sense beside a 5-stud player |
| 2 Grey | Copy [example.py](example.py) to `<game>/assets/source/<name>.py`. Build the big shapes, then `if m.grey: return`. Run the command with `grey`. Run `export/<name>_grey.luau` in Studio (Edit) next to the spot where the model goes, then delete the `Grey_` models. | You can tell what it is from the shape alone, and it fits in the game |
| 3 Detail | Add details and colours below the `return`. Run without `grey`. | `RESULT all checks passed` |
| 4 Look | Open the picture and answer the five questions. Fix, run again. | Five times yes |
| 5 Try it | Put it in the game without uploading, see below. Look at it in the game's own light, beside a player, and take a screenshot. Then remove it. | It looks right in the game itself |
| 6 Ask | Send both pictures to the user with one question that names the file to upload. | The user said yes to this file |
| 7 Upload | See below. | The asset id is noted in the game's project |
| 8 Install | Insert the asset, run [install.luau](install.luau) with the two names set, playtest. It replaces models of the same name in the target folder. | Right size, front and colours seen in a playtest, place saved |

**The five questions:** Can you tell what it is in the small view beside the player? Does its outline differ from its neighbours in the game? Is there one main colour, one second and one accent? Is its front in the "front" view? (For something worn on the back that is the strap side, against the wearer.) Do the back and top look finished?

## The command (Bash)

Set `BLENDER` to the Blender program on this computer first, for example `BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"`. `<game>` is the full path of the game's folder.

```bash
"$BLENDER" --background --factory-startup --python-exit-code 1 --python ~/.claude/skills/blender-model/make.py -- <game>/assets/source/<name>.py grey 2>&1 | grep "studs,\|FAULT\|WROTE\|PICTURE\|RESULT\|Error\|line "
```

10 seconds per model, up to a minute when the computer is busy. Run at most two at a time. The `RESULT` line says whether it passed. One file can hold many models (one function each); it becomes one upload, so put things that belong together in one file.

## Shapes

Roblox studs and axes: x right, y up, the front faces **-z**. `0, 0, 0` is the spot on the ground it stands on, the grip in the hand, the middle of the back of the torso, or the top of the head. Worn things face the same way as the wearer. [shapes.png](shapes.png) shows every shape, [shapes.py](shapes.py) the calls.

| Call | Makes |
|---|---|
| `m.box(x, y, z, w, h, d, key, r, studs)` | Bevelled brick; `studs="tsk"` puts toy studs on top, sides, back |
| `m.wedge(x, y, z, w, h, d, key, r)`, `m.ball(x, y, z, w, key, h, d)` | Ramp, ball |
| `m.disc(x, y, z, w, h, key, r, n, fin, top)` | Upright wheel, barrel or cone, `n` sides, `top` wide at the top |
| `m.spike(x, y, z, w, h, key, r)`, `m.gem(x, y, z, w, h, key, r, n)` | Point standing on the spot, cut stone around it |
| `m.hoop(x, y, z, across, h, d, key, r, n, part)`, `m.star(x, y, z, across, thick, key)`, `m.cog(x, y, z, across, thick, key, r)` | Flat ring, star, gear |
| `m.tube(points, widths, key)`, `m.chain(points, sizes, key)` | Round or square bar along a line: ropes, straps, handles, tails. For `chain` a size may be `(w, h)`; on a line that slants sideways w and h trade places |
| `m.plate("..c../.ccc.", size, thick, x, y, z)` | Pixel picture as a plate: signs, faces |
| `with m.both():` | Everything inside twice, mirrored left and right, always at x = 0, also inside `m.at` |
| `with m.at(x, y, z, rx, ry, rz, s):` | Everything inside moved, turned, scaled |

Colours are keys set with `m.colors.update(a="F2A81D")` or hex. `"a+"` lighter, `"a--"` darker, `"a!"` glows. `fin=` picks the material: smooth, studs, glow, metal, foil, glass, slate, marble. Each one used becomes a MeshPart, so three or four per model is plenty. `studs` needs a MaterialVariant named `Studs` in the game's MaterialService; without it the part is plain plastic, although the picture shows studs. Studs made with `studs=` are real shapes and always work.

## When a check says FAULT

| Fault | Fix |
|---|---|
| size | Change the shapes, or the `size` if the brief was wrong. Never scale in Studio: studs would no longer match |
| triangles | Fewer sides (`n=`), fewer studs, no detail players cannot see |
| hang loose | Move the piece until it sinks 0.02 into its neighbour. `floats=True` only for things that really hover |
| will flicker | Two colours share a plane: make one piece 0.04 bigger or move it |
| lost its colours, changed size | The file is wrong, do not upload. Read `check_file` in make.py |

## Try it in Studio without uploading

```bash
python ~/.claude/skills/blender-model/try_in_studio.py <game>/assets/export/<name>.glb
```

Run [try_in_studio.luau](try_in_studio.luau) in Edit, then `install.luau`, exactly as after an upload. To see a worn or held model on a player, start a playtest and weld a copy to the character: `RightHand`, `UpperTorso` or `Head`, at the attachment `RightGripAttachment`, `BodyBackAttachment` or `HatAttachment`. The game needs that code of its own for the finished model too.

Look for what Blender's pictures hide: glow colours, gaps you can see through (Roblox does not draw the back of a face), and things that end up in front of signs or buttons.

Afterwards delete the test models and run `python .../try_in_studio.py clean`. **Never save the place with test models in it:** players could not load them. A Team Create place stores every change at once, also without saving. So when the test replaces something the game already has, move the original into a folder in ServerStorage first, and move it back at the end.

Take one screenshot before you start. If the whole view is white, Studio's 3D drawing has stopped: ask the user to restart Studio.

## Upload

`open_cloud_invoke`, POST `/assets/v1/assets`, scopes `asset:read` and `asset:write`, file `fileContent` = the .glb with content type `model/gltf-binary`, body:

`{"request": {"assetType": "Model", "displayName": "<name>", "description": "<what it is>", "creationContext": {"creator": {"userId": "<game.CreatorId>"}}}}`

When `game.CreatorType` is Group, the creator is `{"groupId": "<game.CreatorId>"}` instead.

Then GET `/assets/v1/operations/<id>` until it is done. "Unknown Error" means try again. To replace an earlier upload, PATCH `/assets/v1/assets/<id>` instead of making a new asset; that needs the user's yes too. Bring it in with `insert_asset`.

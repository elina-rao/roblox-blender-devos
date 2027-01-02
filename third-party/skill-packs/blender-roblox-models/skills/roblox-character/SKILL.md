---
name: roblox-character
description: Use when a Roblox game needs a 3D character that moves - an NPC, shopkeeper, guard, enemy, boss, monster or playable character - when the user says "make a character" or "model a person or creature that walks", or when a character's limbs come off, bend in the wrong place, float above the ground or stand still while moving.
---

# Characters for Roblox

One Python file draws a character limb by limb in Blender. One script joins the limbs into a Roblox R15 character in Studio, so Roblox's own walk, run, jump and idle movements work on it. Nothing to rig or animate by hand.

**REQUIRED:** read the `blender-model` skill first. Its rules, shapes, command, checks, picture questions, upload and OK all hold here. This file only says what is different for something that moves. Something that does not walk on two legs (a pet, a snake, a cart) is a `blender-model` job.

## Steps

| Step | Do | Done when |
|---|---|---|
| 1 Brief | In the file's first lines: who it is, where players meet it (behind a counter? then measure the counter: it must show over it), its height beside a player (Roblox's body is 5.4 studs), and **the one thing you know it by from far away** (huge hands, a tall hat, a hunch). | You can say it in one sentence |
| 2 Joints and grey | Copy [example.py](example.py) (stocky, simple) or [example_thin.py](example_thin.py) (tall, stooped, with a face, beard and pack) to `<game>/assets/source/<name>.py`. Set the proportions with the joints, draw one big shape per limb, then `if c.grey: return`. Run `make.py ... grey`. | You know it by its outline alone, and legs, arms and head have the lengths you want |
| 3 Detail | Face, clothes, colours below the `return`. Run without `grey`. | `RESULT all checks passed`, five times yes in the picture, and `<name>_<Name>_MidStep.png` shows no gap at a hip, knee, shoulder or elbow |
| 4 Walk it | Try it in a playtest, see below. | It walks, its feet touch the ground, and nothing opens at a joint |
| 5 OK, upload, install | As in `blender-model`: ask, upload the one `.glb`, `install.luau`. Then run `export/<Name>_rig.luau` in Edit. It replaces a character of the same name in `ReplicatedStorage.Characters`. | `ReplicatedStorage.Characters.<Name>` stands and walks in a playtest, place saved |

## Drawing

```python
@character(size=(5.1, 6.25, 2.3), scale=1.2, Neck=(0, 5.0, -0.25), RightElbow=(1.95, 3.1, 0))
def mossback(c):
    c.colors.update(a="8C93A3")
    m = c.limb("Head")            # m is a model of blender-model: m.box, m.ball, m.both ...
    m.box(0, 5.55, -0.3, 1.7, 1.35, 1.5, "a")
    for m in c.pair("UpperArm"):  # draw the right one at +x, the left one is its mirror image
        m.box(1.92, 3.85, 0, 0.98, 1.8, 1.05, "a")
```

Everything is in the character's own space: 0, 0, 0 on the ground between the feet, front **-z**, its right hand at **+x**.

The 15 limbs, all needed: `LowerTorso UpperTorso Head`, and as pairs `UpperArm LowerArm Hand UpperLeg LowerLeg Foot`. For one side only, such as an eye patch or a hook: `c.limb("RightHand")`. A tool it can put down is a model of its own.

The **first** shape on a limb is its body: that box bumps into walls, and the grip sits in the middle of it. Draw hats, packs and hair after it.

**Joints** start at Roblox's own body of 5.4 studs, times `scale`. Move single ones in studs; the left side follows the right. Set `scale` to height / 5.4 even when you move them all: it also sizes the root part. `size` is everything together, with hat and pack:

| Joint | Default | Joint | Default |
|---|---|---|---|
| `Root` (hips) | 0, 2.19, 0 | `RightShoulder` | 0.97, 3.99, 0 |
| `Waist` | 0, 2.59, 0 | `RightElbow` | 1.5, 3.21, 0 |
| `Neck` | 0, 4.24, 0 | `RightWrist` | 1.5, 2.44, 0 |
| `RightHip` | 0.5, 2.19, 0 | `RightKnee` | 0.5, 1.32, 0 |
| | | `RightAnkle` | 0.5, 0.4, 0 |

- `Root` and `RightHip` have the same height.
- A limb reaches 0.2 to 0.4 past its joints, into its neighbour. Limbs that only touch open up when they bend.
- Give the lower of two overlapping limbs another width (0.1 is enough), or their sides flicker.
- Each detail belongs to the limb it moves with: a belt to `LowerTorso`, a backpack to `UpperTorso`, a sleeve's edge to `LowerArm`.
- Leave room in front of the hips and beside the body: legs swing 40 degrees forward, arms brush past the chest. A long coat ends above the knee, or hangs from the upper legs.
- `m.both()` always mirrors at x = 0, also inside `m.at()`: for a pair of eyes on the head it is right, for a symmetric thing beside the middle it is not (loop `for s in (1, -1)` instead). Never use it inside `c.pair()`, which mirrors already.
- Posture says who it is. A stoop: lean the chest with `with m.at(0, 3, 0, -24):`, move `Neck` and `RightShoulder` forward, and keep arms and legs straight. A proud one: chest wide, chin up. It shows from the side, so give the front a sign of it too (a beard that hangs free, arms before the body).
- Face, read from 30 studs away: eyes a fifth of the head wide or more, dark, each with a small white glint; brows make the mood; glasses need arms to the ears, or they read as coloured eyes. The head is a fifth to a quarter of the height for toy characters.
- One main colour, one second, one accent over the whole body. Skin and hair come on top of that, so keep the clothes to two.

## When a check says FAULT

The faults of `blender-model`, and:

| Fault | Fix |
|---|---|
| has no LeftHand ... | Draw at least one shape on that limb |
| joint ... is 0.40 outside ... | Move the joint in `@character(...)`, or let the limb reach it |
| `<Name>_<Limb>` hangs loose | That piece touches another limb, not its own. Draw it on the limb it touches |

## Walk it without uploading

Do this in a running playtest, on the **Server**: everything disappears when it stops, so the saved place never holds test models. First `get_studio_state`: a playtest you did not start is the user's.

1. `python ~/.claude/skills/blender-model/try_in_studio.py <game>/assets/export/<name>.glb`
2. Start the playtest. On the Server run `try_in_studio.luau`, then `install.luau` with `IMPORT = "<name>"`, then `export/<Name>_rig.luau`.
3. Put one beside the player and let it walk:
   ```lua
   local npc = game.ReplicatedStorage.Characters.Mossback:Clone()
   npc:PivotTo(game.Players:GetPlayers()[1].Character:GetPivot() * CFrame.new(4, 2, -10))
   npc.Parent = workspace
   local walk = npc.Humanoid.Animator:LoadAnimation(npc.Moves.walk)
   walk.Looped = true
   walk:Play()
   npc.Humanoid.WalkSpeed = 8
   npc.Humanoid:MoveTo(npc:GetPivot().Position + Vector3.new(20, 0, 0))
   ```
4. Look from the front corner and the side with the legs apart (`video_capture`, or a few `screen_capture`). Gaps at a hip or shoulder, a foot in the ground, an arm through the body: move the joint or the shape, run again.
5. Stop the playtest, then `try_in_studio.py clean`.

## In the game

`Moves` holds `idle`, `walk`, `run`, `jump` and `fall`. A script plays them: walk when `Humanoid.Running` fires with a speed above 0.5, idle otherwise. On the Server for an NPC. As a character for players (`StarterPlayer.StarterCharacter`) it has not been tried yet: say so, and test it before promising it. The joints are Motor6Ds, which Roblox keeps for rigs of your own (only players' avatars lose them on 2027-02-18).

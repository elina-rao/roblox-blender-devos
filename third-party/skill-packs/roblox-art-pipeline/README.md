# roblox-art-pipeline

13 agent skills for taking Roblox art from a reference image to a playable scene and a gameplay clip.

## What it does

These Markdown playbooks help Roblox developers and small teams brief a modeler, stage a scene in Blender, check it in Studio and save the decisions that worked. Each skill lists what to bring, what to make and how to check it.

Start with the skill that fits your task. For a new prop, try [3D model spec](skills/3d-model-spec/SKILL.md), then [Rodin model generation](skills/rodin-model-gen/SKILL.md) if you need a new mesh. For game loops, interaction and HUD reviews, see [roblox-design-critic](https://github.com/arcade-kitten/roblox-design-critic).

## Before and after

**Before**

“Make a wooden planter that fits this garden.”

**After**

“Match the raised bed in the reference. Use a 4 × 2 × 2 stud planter with a bottom-center pivot, matte wood and soil. Use at most 800 triangles. In Studio, place a crop at the soil attachment and show that its leaves clear the rim from the player camera.”

## Install

```bash
npx skills add arcade-kitten/roblox-art-pipeline
```

For a manual install, copy the skill folders you want from `skills/` into your project.

- **Claude Code** uses `.claude/skills/`.
- **Codex** uses `.agents/skills/`.
- **Cursor** can use `.cursor/skills/` or `.agents/skills/`.

Each folder contains a `SKILL.md` in the [Agent Skills](https://agentskills.io/specification) format. The skills are instructions. You supply the project files and any tools needed for the steps you choose.

## Skills

| Skill | What it does |
|---|---|
| [`art-style-bible`](skills/art-style-bible/SKILL.md) | Separate approved art decisions from open choices and check a scene against them. |
| [`3d-model-spec`](skills/3d-model-spec/SKILL.md) | Specify mesh budgets, materials, scale, pivots and attachments. |
| [`rodin-model-gen`](skills/rodin-model-gen/SKILL.md) | Turn a reference into an FBX or GLB and track it in the asset manifest. |
| [`animation-idle`](skills/animation-idle/SKILL.md) | Check idle loops, emotes and outfit fit in a gameplay clip. |
| [`level-map-design`](skills/level-map-design/SKILL.md) | Test a hub, landmarks and optional routes before adding finished art. |
| [`interior-design`](skills/interior-design/SKILL.md) | Furnish a room while keeping its entrance and interactions clear. |
| [`lighting-preset`](skills/lighting-preset/SKILL.md) | Compare four times of day at full size and in phone crops. |
| [`blender-beauty-scene`](skills/blender-beauty-scene/SKILL.md) | Match three camera views and export a contact sheet for review. |
| [`ui-kit-clean`](skills/ui-kit-clean/SKILL.md) | Separate reusable frames, controls and icons from an approved mockup. |
| [`ui-recipe-capture`](skills/ui-recipe-capture/SKILL.md) | Save a screen recipe after the owner approves the in-game comparison. |
| [`luau-systems`](skills/luau-systems/SKILL.md) | Change client and server modules in isolation and test gameplay behavior. |
| [`sound-music`](skills/sound-music/SKILL.md) | Map sound cues to game events and check loops and transitions by ear. |
| [`marketing-clips`](skills/marketing-clips/SKILL.md) | Cut a vertical gameplay clip and choose a thumbnail from the same take. |

## Contributing

Small fixes, worked examples and new checks are welcome. Pick a [good first issue](ISSUES-TO-OPEN.md) or open an issue to discuss a larger change. See [CONTRIBUTING.md](CONTRIBUTING.md) for the skill format and what to include in a pull request.

## License

[MIT](LICENSE)

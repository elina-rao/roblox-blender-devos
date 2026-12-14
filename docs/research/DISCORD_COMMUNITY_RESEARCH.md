# Community Research

Date: 2026-12-14. Method: read-only reading of public channels in four Roblox developer Discord communities.
Nothing was sent, joined or downloaded. Communities and people are not named; the patterns are written in our own words.
Every item is a **CREATOR CLAIM** unless marked otherwise. Attachments were not opened.

## What the communities share

| Kind of post | Seen in | Use for this OS |
|---|---|---|
| Free kits and agent skills as zip files (story shorts, game planning docs, ragdoll, video-to-frames) | A creator community's free-kits channel | Not reviewed. A kit is used only after the user downloads it and an agent reads every file |
| Reference-photo → Blender model prompts | A prompt-sharing community | Same rule as our `REFERENCE_TO_ROBLOX_BUILD_WORKFLOW.md`: the photo is the source of truth; vanilla Blender + bpy; no brand logos |
| Studio plugins (for example a weld tool) and tutorial links | A large Roblox Studio help community | Optional tools; nothing installed |
| Very high-poly AI meshes (140k–240k triangles) | A general dev community | Confirms why `devos_asset.py` enforces a triangle budget |
| Installing a vault as a Claude Code plugin from a GitHub marketplace | A vault community | Not done: plugins are installed only after inspection |

## Patterns adopted as guidance

1. **Cutscenes:** the server fires one remote with a cutscene id and start time; each client plays it locally; camera and controls are always restored, even on error; all timings live in one config module.
2. **UI:** one style module (corner radius, stroke, fonts); colours by role; spacing only 4/8/12/16/24; real named instances in StarterGui; test on PC and phone.
3. **Reference models:** the photo wins any disagreement with the text.

## Decisions

1. No kit, plugin or skill from these communities was installed or downloaded.
2. The three patterns above are guidance only, not copied text.

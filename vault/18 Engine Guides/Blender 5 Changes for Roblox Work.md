---
title: Blender 5 Changes for Roblox Work
date: 2026-12-28
tags: [blender, pipeline, updates]
status: researched
---

# Blender 5 Changes for Roblox Work

What changed in Blender 5 that breaks scripts or changes an export to Roblox. Checked against the official release notes on 28 December 2026.

## Which version
- **5.2 LTS** (14 July 2026, supported to July 2028): use this for game work. This repo's exporter is tested on 5.2.2.
- 5.3 is the newest stable version (10 November 2026; 5.3.1 on 8 December). 5.4 is in alpha.
- 4.5 LTS is supported to July 2027.

## What breaks in scripts

| Old | Now |
|---|---|
| `action.fcurves`, `action.groups` | removed in 5.0: `action.fcurve_ensure_for_datablock(obj, "location")` or channelbags per slot |
| `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` |
| `eevee.use_gtao` | removed |
| `scene.node_tree` (compositor) | `scene.compositing_node_group` |
| `bgl` | removed: use `gpu` |
| `scene['cycles']` for built-in settings | normal properties |
| `modifier["Socket_2"]` (geometry nodes) | from 5.2: `modifier.properties.inputs.<id>.value` |
| `bpy.ops.import_scene.fbx` | still there, but old: `bpy.ops.wm.fbx_import` |
| Collada `.dae` | removed |

Python is 3.13 from version 5.1, so add-ons with compiled parts need new builds.

## What it means for Roblox
- FBX stays the main way in. In 5.1 the exporter also writes normals for shape keys.
- Imported animations get a slot named "Slot". Scripts that look for a fixed name fail.
- Roblox's own Blender add-on (MIT, v1.0.5, April 2026) uploads through Open Cloud. Roblox calls it a reference. It has not been checked on 5.2 or 5.3.
- There is an official Blender Lab MCP server (GPL-3.0, v1.0.3, September 2026). It runs Python inside Blender, so use it only on files you can lose.

## Make a script work on both

```python
def curves(action, datablock):
    """F-curves of one object's slot, on Blender 4.3 and older as well as 5.x."""
    if hasattr(action, "fcurves"):
        return action.fcurves
    slot = datablock.animation_data.action_slot
    return [c for layer in action.layers for strip in layer.strips
            for bag in strip.channelbags if bag.slot == slot for c in bag.fcurves]
```

## How to test
Run the script headless: `blender -b --factory-startup --python-exit-code 1 --python your_script.py`. The exporter self-test in this repo passed on 5.2.2 on 2026-12-28. The helper above has **not** been run.

## References
- [Blender release notes](https://developer.blender.org/docs/release_notes/) — official docs
- [Blender 5.3 fixes](https://developer.blender.org/docs/release_notes/5.3/corrective_releases/) — official docs
- [Roblox Blender plugin](https://github.com/Roblox/roblox-blender-plugin) — official repository
- [Blender Lab MCP](https://projects.blender.org/lab/blender_mcp) — official repository

See also: [[Modeling for Roblox]] · [[Blender and Other Animation Tools]]

Links: [[Engine Guides MOC]] · [[00 Home]]

# Roblox 3D Design Skills

Two portable agent skills in one repository: Three.js asset creation and previews, Blender modeling and rigging, Roblox validation, and 3D world design.

| Skill | Use it for | Default delivery |
| --- | --- | --- |
| [roblox-3d-asset-forge](skills/roblox-3d-asset-forge/SKILL.md) | Characters, creatures, props, equipment, skinning, bones, and animation | Runnable Three.js asset viewer, GLB, editable Blender source, required Roblox exports, validation evidence |
| [threejs-world-design](skills/threejs-world-design/SKILL.md) | Environments, terrain, modular maps, and image-matched worlds | Runnable Three.js world, Blender-compatible GLB, placement manifest, source assets, validation evidence |

**Three.js applies to both skills.** Blender supplies editable geometry, rigs, weights, and animation. Roblox Studio verifies Roblox behavior. A browser preview does not establish that an asset works in Roblox.

Supplied images control visible shapes, proportions, layout, and colors. Both workflows require camera-matched comparisons and correction of visible differences. Hidden geometry inferred from one image is disclosed; exact reconstruction is not guaranteed.

## Repository layout

```text
roblox-3d-design-skills/
  README.md
  LICENSE
  AGENTS.md
  CLAUDE.md
  skills/
    roblox-3d-asset-forge/
      SKILL.md
      LICENSE
      README.md
      agents/openai.yaml
      references/
      examples/
    threejs-world-design/
      SKILL.md
      LICENSE
      agents/openai.yaml
      references/
```

Each skill is self-contained so it can also be installed separately. Supporting references are intentionally included in both folders where needed. Keep matching export guidance synchronized when editing it.

## Install for Claude Code

Copy both complete folders inside `skills/` into your project's `.claude/skills/`, or `~/.claude/skills/` for personal local use. The final paths must end in `.claude/skills/roblox-3d-asset-forge/SKILL.md` and `.claude/skills/threejs-world-design/SKILL.md`; do not copy only this repository's outer folder.

Then invoke:

```text
/roblox-3d-asset-forge Build a creature from my image, with idle and walk animations, a Three.js viewer, GLB, and Blender source.
/threejs-world-design Build a world from my image and export a runnable Three.js project and Blender-compatible GLB.
```

These paths apply to local Claude Code. Claude web/Cowork uses its account-level skill setup; local folders do not automatically install there. Follow the relevant product's upload/setup flow. See [Claude's official skill documentation](https://code.claude.com/docs/en/skills).

## Install for Codex

Copy both complete skill folders into the target project's `.agents/skills/`, or your personal `~/.agents/skills/`. Invoke `$roblox-3d-asset-forge` or `$threejs-world-design`. Avoid duplicate installations with the same names. The `agents/openai.yaml` files provide optional Codex UI metadata; the core instructions remain plain Markdown. See [official OpenAI skill documentation](https://learn.chatgpt.com/docs/build-skills).

## Other agents

The skills use the [Agent Skills format](https://agentskills.io/specification): a named directory with YAML frontmatter and Markdown instructions in `SKILL.md`, plus relative supporting files. For an agent that supports this format, copy each skill into its documented discovery location. Installation paths and invocation syntax vary by product; no universal auto-discovery is claimed.

For an agent without skill discovery, open this repository and explicitly ask:

```text
Read skills/roblox-3d-asset-forge/SKILL.md and its relevant linked references, then create the asset described below. Use Three.js for the viewer/export and Blender for rigging and animation. Report only checks you actually performed.
```

Use `skills/threejs-world-design/SKILL.md` for worlds. `AGENTS.md` and `CLAUDE.md` route agents working directly in this repository; they do not install slash commands or enable tools.

## Requirements and validation

These are workflow instructions, not a bundled 3D engine or generation service. Asset production needs an agent with file/tool access, Node.js and a package manager for a typical Three.js project, a browser for visual review, Blender for native editing/import checks, and Roblox Studio for Roblox validation. MCP bridges are optional; use supported local automation or manual checks when appropriate.

Tools, credentials, models, and packages are not installed by this repository. No proprietary connector is required by the instructions. An agent must inspect which capabilities are available and mark unavailable checks `NOT TESTED`.

Verify skill discovery, then test a small asset with one deforming joint and one clip through Blender, GLB, and Three.js before relying on a production pipeline. Check final GLB reload, dimensions, materials, bones, skin weights, and clip playback. Validate Roblox separately. Documentation/format validation does not prove a working 3D pipeline or compatibility with every agent.

## Publish on GitHub

Use this folder as the repository root and upload or commit its contents. Keep both skill directories intact. No account names, credentials, generated assets, or local absolute paths are required. This package has not been pushed to a remote repository.

## License

[MIT](LICENSE). The license covers this package's original instructions and documentation, not third-party software or assets used by a workflow.

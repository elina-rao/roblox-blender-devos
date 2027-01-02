# Roblox 3D Asset Forge

A reusable agent skill for planning, creating, rigging, skinning, optimizing, exporting, and validating Roblox-ready 3D assets. It emphasizes reference-matched appearance, appropriate rig architecture, Motor6D assemblies, skinned bones, weight painting, deformation tests, and honest reporting of what was actually verified. A reference-driven workflow applies to every asset category, not just creatures.

Three.js is part of the default individual-asset workflow: deliver a runnable asset viewer and Blender-compatible GLB alongside the required Roblox exports. Blender remains the authoring environment for editable models, bones, skin weights, and animation. Explicitly narrower tasks retain their requested scope.

> **Important:** This repository contains workflow instructions, not a 3D-generation engine. It does not bundle Blender, a 3D model-generation AI, Roblox Studio, exporters, or MCP servers. Automatic end-to-end creation depends on the tools installed and accessible to your agent.

## What it helps with

- Characters, humanoids, monsters, bosses, dragons, pets, mounts, weapons, armor, and accessories.
- Motor6D-driven rigid assemblies and bone-driven skinned meshes.
- Skin-weight cleanup and deformation testing.
- Blender scene organization, UVs, materials, export preparation, and Roblox Studio validation.
- Runnable Three.js delivery, GLB interchange with Blender, animation clip preservation, and image-matched camera comparisons.
- Geometry budgets, reproducible checks, source preservation, and a validation report that distinguishes `PASS`, `FAIL`, and `NOT TESTED`.

The skill guides an agent through a process; it cannot guarantee that every tool can perform every stage automatically.

## Repository layout

```text
roblox-3d-asset-forge/
├── SKILL.md
├── LICENSE
├── README.md
├── references/
│   ├── reference-driven-workflow.md
│   ├── rigging-and-skinning.md
│   ├── image-matching.md
│   ├── threejs-blender-export.md
│   └── roblox-export-validation.md
└── examples/
    ├── reference-driven-asset.md
    ├── dragon.md
    ├── humanoid.md
    ├── monster.md
    ├── pet.md
    ├── weapon.md
    └── accessory.md
```

## Installation

Agent products and versions can use different skill discovery paths and metadata conventions. Use the path documented by your installed version and verify that the agent actually discovers the skill.

### Claude Code

For project-local use, a common layout is:

```text
your-project/
└── .claude/
    └── skills/
        └── roblox-3d-asset-forge/
            ├── SKILL.md
            ├── references/
            └── examples/
```

Copy the complete skill folder into `.claude/skills/`. For personal use across projects, consult the current Claude Code documentation for the supported user-level skills directory.

Then ask Claude Code to use the `roblox-3d-asset-forge` skill. Confirm it recognizes the skill before relying on it.

### OpenAI Codex

Codex skill locations can vary by product, configuration, and version. Consult the current Codex documentation for the supported skills directory and format. Place the complete folder there, keeping `SKILL.md` at the skill root. If your Codex setup supports project-local skills, a typical project structure may look like:

```text
your-project/
└── .agents/
    └── skills/
        └── roblox-3d-asset-forge/
            ├── SKILL.md
            ├── references/
            └── examples/
```

Treat this as a suggested layout, not a guarantee for every Codex release. Verify discovery in your installed version.

### Other compatible agents

1. Read the agent's current documentation for custom skills, reusable instructions, or agent workflows.
2. Copy the complete skill folder into the documented skills directory.
3. Preserve `SKILL.md` and the `references/` directory. Keep the examples as prompt templates.
4. If the agent requires a different metadata format, adapt the frontmatter without removing the skill's workflow and quality gates.
5. Ask the agent to identify the skill and summarize its operating procedure before starting a real asset.

### Manual fallback

If an agent does not support skills, provide `SKILL.md` as project instructions and attach the relevant reference and example files. This is a manual fallback, not automatic skill discovery.

## Tool requirements

### Core requirements

- **An AI agent that can read the skill files.** The skill itself is plain Markdown.
- **A modeling environment.** Blender is a practical option for mesh editing, armatures, weight painting, UVs, and export preparation. Install it separately from its official distribution.
- **A Roblox validation environment.** Roblox Studio is needed to verify imports, joints, skinned meshes, and runtime behavior in the actual target workflow.
- **An export path.** Use a compatible exporter and import workflow for the chosen asset type. Verify current supported formats and restrictions.

### Optional capabilities

- **3D generation model or service:** useful for generating a base mesh, but generated geometry often needs topology cleanup, retopology, UV work, rigging, and manual review.
- **Image-generation tool:** useful for concept art and visual references. A concept image is not a 3D asset.
- **Blender Python access:** useful for repeatable scene inspection, naming, batch processing, and automated checks.
- **Roblox Studio MCP or other bridge:** optional and only useful if available, trusted, and configured. The skill does not install or provide an MCP server.
- **Texture painting or baking tools:** optional, depending on the material workflow.
- **Animation tooling:** needed if you expect the agent to author and validate animation clips, rather than only prepare a rig.

### What is not bundled

This repository does **not** include or install:
- Blender or another 3D editor.
- A 3D-generation model, weights, API credits, or hosted generation service.
- Roblox Studio.
- Exporter plugins, texture tools, or animation tools.
- Claude Code, Codex, or another coding agent.
- Roblox Studio MCP, Blender MCP, or other connectors.
- A guarantee of unattended, end-to-end asset generation.

The agent can only use capabilities that are installed, accessible, and permitted in your environment.

## Reference-first workflow

When a user supplies an image, drawing, blueprint, texture, model, or other reference, the skill requires the agent to inspect the actual file, write a Reference Match Brief, select `MATCH`, `ADAPT`, or `REDESIGN`, and compare/correct the model iteratively. It explicitly prevents an existing model from biasing the result when its silhouette conflicts with the requested reference. If a tool cannot access the reference or does not support image-conditioned 3D generation, the agent must say so and use an honest fallback instead of claiming the reference was used. See [Reference-Driven Workflow](references/reference-driven-workflow.md) and the [reusable prompt](examples/reference-driven-asset.md).

## Example workflows

Each file under `examples/` is a reusable prompt template. Adapt the asset brief, style, budget, rig choice, and output location to your project.

- [Dragon](examples/dragon.md) — wings, tail, jaw, legs, flight and ground poses.
- [Humanoid](examples/humanoid.md) — anatomy, shoulder/hip deformation, and R6/R15/custom rig decision.
- [Monster](examples/monster.md) — distinctive silhouette, creature anatomy, and attack poses.
- [Pet](examples/pet.md) — compact silhouette, expressive face, and optional follow/idle motion.
- [Weapon](examples/weapon.md) — rigid geometry, pivots, grips, and Motor6D attachment planning.
- [Accessory](examples/accessory.md) — attachment points, fit checks, clipping, and material optimization.
- [Reference-driven asset](examples/reference-driven-asset.md) — reusable workflow for any asset category when the user supplies a reference file.

## Recommended first-run validation

Before advertising this as an automatic asset-generation system, run a small proof of capability in your own environment:

1. **Skill discovery:** verify the agent loads `SKILL.md` and can reference the example and reference files.
2. **Blender access:** ask it to inspect a test `.blend` file or create a simple primitive scene. Verify the file exists and opens.
3. **Rigging test:** create a simple two-part Motor6D test and, separately, a simple bone-skinned mesh if that is part of your target workflow.
4. **Export test:** export a minimal asset and confirm the file exists and is non-empty.
5. **Studio test:** import the exported file into Roblox Studio and verify scale, materials, hierarchy, and movement.
6. **Deformation test:** move the relevant joints/bones through representative poses and inspect the result.
7. **Repeatability test:** rerun the process in a clean working copy and check that scripts do not duplicate objects or damage the source.
8. **Record results:** document the tested operating system, tool versions, rig type, export format, and any manual steps.

Only describe stages as automated if your agent actually completed them in this test. Distinguish `PASS`, `FAIL`, and `NOT TESTED`; never infer success from generated instructions alone.

## Example invocation

```text
Use the roblox-3d-asset-forge skill and the dragon example. Inspect the available tools and project constraints first. Create the asset type I requested, following the supplied reference as closely as practical and choosing a suitable rig only if needed. Preserve the source scene, test deformations, export using a supported workflow, and validate in Roblox Studio if available. Report exact files and measured budgets. Mark anything you could not directly verify as NOT TESTED.
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

The license applies to this repository's original skill text and documentation. It does not grant rights to third-party tools, models, textures, trademarks, or assets referenced or used by a workflow. Check the applicable licenses for those separately.

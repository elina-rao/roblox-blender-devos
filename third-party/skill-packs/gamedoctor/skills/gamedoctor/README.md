# GameDoctor

**Catch a moved building or a blocked entrance before shipping a Roblox map edit.**

GameDoctor compares part geometry across two snapshots. A small policy tells it what may change, what needs protection and which world-space boxes should stay clear. It runs locally as a CLI or a project skill for Codex and Claude Code.

**v0.1.0 · Experimental** — Offline checks and local skill scripts were tested on Windows. The Windows launcher connected to Studio MCP for discovery. Live part capture, gameplay and invocation inside Codex and Claude Code remain unverified. GameDoctor has no edit, rollback, save or publish command.

![Synthetic Market Street report with 13 parts, four changes and three intentional errors](demo.png)

## Try it without Studio

Use Node.js 20 or later in the extracted repository. No npm install, account, API key or network is required for these commands.

```sh
node src/cli.mjs demo --html demo.local.html
node --test
```

Open the new HTML file in a browser. Select a finding, then switch between Before, Overlay and After. The **FAIL** badge is deliberate. In this fictional block, one permitted tree moves, the protected café shifts +0.4 studs along X, invisible glass crosses the front entry and a planter obstructs the pickup lane. Demo exits 0 after rendering. Use diff for real exit codes.

```sh
node src/cli.mjs diff examples/before.json examples/after.json --policy examples/policy.json --json
```

| Exit | Meaning |
| --- | --- |
| 0 | No new issues within the tested scope |
| 1 | Protected geometry changed or a new obstruction appeared |
| 2 | Input, output or transport failed. No verdict |
| 3 | Review unexpected changes or identical solid bounds |

Use fresh filenames. Output files are created exclusively. Existing reports and snapshots are never replaced.

## Add to a project

Keep this repository in its own folder. In the **target project directory**, run the CLI using its full path. Example with GameDoctor in a sibling directory:

```sh
node ../GameDoctor/src/cli.mjs init --agent both
node ../GameDoctor/src/cli.mjs status
```

Choose `codex`, `claude` or `both` (default). The installer copies a self-contained skill into the corresponding project folders:

| Client | Location | Explicit request |
| --- | --- | --- |
| Codex | `.agents/skills/gamedoctor/` | `$gamedoctor run the offline demo only` |
| Claude Code | `.claude/skills/gamedoctor/` | `/gamedoctor run the offline demo only` |

Reopen the project if needed. The CLI checks names on PATH without running either agent. Desktop-only clients may not appear in that list. Skill discovery and automatic selection depend on the client and workspace trust. There is no background daemon, auto-download, global configuration edit or forced hook. An agent can skip a skill. Explicit invocation is more reliable. The installed scripts do not need the original folder for scans.

To remove the installed files use `node ../GameDoctor/src/cli.mjs uninstall --agent both` from the same project, using the original distribution. The installer refuses conflicting files, modified copies and symlinked target directories. Keep any modified copies separately before upgrading. No registry package has been published.

## Define a check

See [examples/policy.json](examples/policy.json). Omit the policy to review every change. Unmatched allow/protect prefixes stop a comparison to catch typos.

- `allow` covers intended edits under exact path prefixes. `protect` takes priority. Zone checks apply even to allowed changes.
- `studs` is the maximum translation distance or per-axis size difference. `degrees` is relative 3D rotation tolerance. Defaults are 0.02 and 0.25.
- Each zone needs a unique id, world center `pos` and full `size` in XYZ order. Keep the bottom at or above the floor. Optional `axes` are three orthonormal local basis vectors expressed in world coordinates, X then Y then Z. Defaults to world axes.
- The separating-axis test checks oriented bounding boxes. Touching faces do not count. A solid with transparency at least 0.99 is marked invisible. Existing blockers are listed separately. A blocker becoming invisible is escalated.
- The HTML plan projects boxes onto XZ. Vertical overlap is checked in 3D. Dashed prior outlines show movement. Color indicates change or error. A selected part has a dark outline when present.

### Offline snapshots

The exact format is in [examples/before.json](examples/before.json). Each document has `schema: 1`, a place label, root path, optional Studio ID, and an array of BaseParts. Parts have an absolute id, pos, size, optional axes, solid (CanCollide), and alpha (Transparency). The CLI accepts JSON snapshots only. It never opens binary or XML place files. Raw name segments encode % as %25, / as %2F and # as %23. Same-name siblings get ordinal suffixes. Renames or reparenting appear as removal and addition. Reordering identical names may cause false changes. Prefer unique names.

## Optional Studio trial on a disposable copy only

For a first smoke test, open a **new blank unpublished Baseplate** in a separate window and follow [START-HERE.txt](START-HERE.txt). Run `node baseplate-check.mjs` from this directory. The launcher checks the Studio listing before both reads. Only you can confirm that the window is a fresh Baseplate. Cancel if uncertain. The launcher compares two readings of one part and simulates a 0.4 stud change in memory. It writes no snapshot files.

1. For your own checks on Windows or macOS, open a disposable copy manually and follow [Roblox Studio MCP setup](https://create.roblox.com/docs/studio/mcp). Only enable MCP for trusted clients. The underlying Studio server has wider capabilities than this scanner.
2. Review [the probe](src/scan.luau) or print it without connecting via `node src/cli.mjs probe --root /Workspace/Block`. The live client launches the standard local Studio MCP command. It uses list_roblox_studios for discovery or execute_luau in Edit mode for the fixed probe. A compatible server must expose explicit studio_id and datamodel_type fields. The probe reads part properties and names, never script source.
3. Use `node src/cli.mjs studios` and identify the exact target ID. Use a fresh baseline per Studio session. Never guess the ID. Use literal root segments separated by /, with unique names and no embedded slash.
4. Adapt the following examples to the test copy. Replace ID and paths. Save all private output outside Git. Run capture before the separate authorized edit and check after. Never replace the baseline just to clear a failure.

```sh
node src/cli.mjs capture before.local.json --studio ID --root /Workspace/Block
node src/cli.mjs check before.local.json --studio ID --root /Workspace/Block --policy rules.local.json --html inspection.local.html
```

For bounded repeated checks instead of a single check:

```sh
node src/cli.mjs watch before.local.json --studio ID --root /Workspace/Block --policy rules.local.json --samples 6 --interval 10
```

Watch checks immediately, then waits the interval after each result. It stops on a regression, an error, Ctrl+C or the sample limit. It returns the final sample code. Limits are 1–60 samples and 5–300 seconds. Watch can miss changes between samples. No report is a guarantee of playability.

## Privacy and limits

- Names, transforms and IDs are in the JSON and embedded HTML. Keep them private. A connected coding agent may send tool output to its provider and use subscription quota. GameDoctor itself has no model calls or hosted backend.
- A capture covers at most 5,000 BaseParts under one root. Transport limits may be lower. Reduce the root if output is truncated. The engine excludes terrain voxels, scripts, visual mesh surfaces, collision groups, individual character physics, pivots without part movement and navigation. Zones indicate potential clearance problems, not NPC path tests.
- No automatic correction or undo. Review actions in the editor on a copy. A skill provides instructions, not a sandbox for other tools. Do not grant an agent access to places you need to keep untouched.

## Development

`node --test` exercises the geometry, installation, CLI, report interactions with a minimal DOM, and mocked stdio transport. Optionally run `lua5.4 tests/probe.lua` for the read probe with fake instances. For a contribution, include a minimal synthetic fixture and failing test. Never submit private place files.

References: [Codex skills](https://developers.openai.com/codex/skills) · [Claude Code skills](https://code.claude.com/docs/en/skills) · [Studio MCP](https://create.roblox.com/docs/studio/mcp)

[MIT license](LICENSE)

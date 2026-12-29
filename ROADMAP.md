# Roadmap

Status labels: DONE (implemented and verified), IN PROGRESS, PLANNED, CONSIDERING, BLOCKED. No dates are promised.
Evidence for DONE items is in `docs/reports/VERIFICATION_REPORT.md`. Open problems are tracked in `docs/reports/WEAKNESS_AND_IMPROVEMENT_REGISTER.md`.

## Versioning

Semantic Versioning, applied to the repository as a whole:
- MAJOR: a change that breaks installed users (skill renamed or removed, folder moved, script arguments changed).
- MINOR: new skills, standards, notes or scripts that do not break existing use.
- PATCH: fixes and wording.

A release needs a passing `scripts/check.sh`, a dated `CHANGELOG.md` section, a bumped `version` in `.claude-plugin/plugin.json`, and the user's approval to tag and publish. Installed plugin copies update only when that version number goes up.

## Core foundation

| Item | Status |
|---|---|
| Public repo, MIT licence, credits, release v1.0.0 | DONE |
| Single workspace in this repo (ADR-18, ADR-19) | DONE |
| Changelog (Keep a Changelog), roadmap, contributing, security policy, templates | DONE (merged to `main` 2026-12-15 via PR 1) |
| CI on GitHub (`.github/workflows/check.yml`) | DONE: the `static` job passed on PR 1 (runs 49521303228 and 49522883729, 2026-12-15) |
| Skill registry | DONE (`docs/SKILL_REGISTRY.md`) |

## Knowledge base

| Item | Status |
|---|---|
| Vault of about 1,566 notes, 0 check errors (2026-12-14) | DONE |
| Cross-community synthesis | IN PROGRESS: first pass in `docs/mission/CROSS_COMMUNITY_SYNTHESIS.md`; P1, P3, P4 applied, P2 deferred. Vault notes PLANNED |
| Index linking skills, prompts, resources and notes | PLANNED |

## Skills

| Item | Status |
|---|---|
| Five Dev OS skills | DONE (small; see registry) |
| Research skills: community research, resource and archive inspection with licence review, synthesis | IN PROGRESS: written 2026-12-15, not yet run on real material |
| Blender depth: Geometry Nodes, UV, rigging, batch export | PLANNED |
| Skill tests against sample tasks | PLANNED |

## Research

| Item | Status |
|---|---|
| First read-only Discord pass (4 communities, attachments not opened) | DONE |
| Deep read-only pass (user chose full, ADR-20) | PAUSED 2026-12-15 (ADR-21), not completed: bounded pass done at list/top level 2026-12-15; deep thread reads and other servers remain |
| Resource inventory with statuses (DISCOVERED to VERIFIED) | PLANNED |
| Downloads | BLOCKED until the user approves each batch |

## Roblox and Blender development

| Item | Status |
|---|---|
| Blender validator and FBX export, 175 self-tests | DONE |
| Rojo template, Guard module, 16 Luau tests, 2-player Studio test | DONE |
| Building standard walk-tested in Studio | DONE |
| Reference-photo workflow on a real building | PLANNED: needs photos from the user |
| First real game slice (player housing plan) | PLANNED: needs the user to start a game |

## AI workflows

| Item | Status |
|---|---|
| Prompt library | PLANNED |
| Hooks enforcing rules (W11) | CONSIDERING: only if a rule is broken in practice |

## Quality and maintenance

| Item | Status |
|---|---|
| `scripts/check.sh` | DONE (8 steps; passes locally 2026-12-15) |
| Link check for vault and docs in CI | PLANNED |
| Clean-clone install test | PLANNED |

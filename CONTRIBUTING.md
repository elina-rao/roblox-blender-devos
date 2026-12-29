# Contributing

This is an independent project with one maintainer. Issues and pull requests are welcome; replies may take a while.

## Before you start

- Open an issue for anything bigger than a typo, so the idea can be checked against `ROADMAP.md`.
- Read `CLAUDE.md` (the rules) and `docs/README.md` (where things live).

## Make a change

1. Fork and create a branch.
2. Make one logical change.
3. Run `scripts/check.sh` (macOS, Linux or Git Bash). Steps that need Blender or luau-lsp print SKIPPED if the tool is missing; say so in your pull request.
4. Update the docs that mention what you changed, and add a line under `[Unreleased]` in `CHANGELOG.md`.
5. Open a pull request using the template.

## Rules for content

- Label evidence: planned, generated, tested, verified. Never write "tested" for something you did not run.
- Research notes use the evidence labels in `CLAUDE.md` (VERIFIED FACT, DOCUMENTED CLAIM, DEMONSTRATED, CREATOR CLAIM, INFERENCE, NEEDS VERIFICATION).
- Paraphrase sources. Quote at most one short line, with attribution.
- Do not edit `vault/11 LihFolk V2`; it is a copy of third-party work (CC BY 4.0).
- Add only files you have the right to share. New third-party material needs its licence and a line in `CREDITS.md`.
- No secrets, private chat logs, personal data, or `.blend`, `.fbx`, `.zip` files.
- Notes in `vault/` start with the frontmatter described in `vault/AGENTS.md`. Run `python3 -I vault/_tools/vault.py check` after editing notes.

## Skills

A skill is a folder in `.claude/skills/<name>/` with a `SKILL.md` whose `name` matches the folder and whose `description` says when to use it. Keep it short, point to docs instead of copying them, and add it to `docs/SKILL_REGISTRY.md`.

## Deprecating things

Do not delete a skill or doc silently. Mark it deprecated in `docs/SKILL_REGISTRY.md`, say what replaces it, and list the change under "Removed" in the changelog when it goes.

## Triage

Maintainer labels issues `bug`, `docs`, `feature` or `question`. Bugs with reproduction steps come first.

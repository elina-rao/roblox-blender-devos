# Git Workflow and Release Policy

## Everyday loop

1. Inspect: `git status`, read the files you will change.
2. Change.
3. Validate: `scripts/check.sh` (Luau tests, format, lint, Rojo build, Blender self-test, doc paths, secret patterns).
4. Review: `git diff` and `git diff --staged`. Check every new file's origin and licence.
5. Commit: one logical change per commit, message says what and why (`Add stair collision rule to building standard`).
6. Push: only to an approved remote, and only after the user agreed to publish.

Branches: work on `main` while one person works alone. Use a short-lived branch for risky or long changes (`git switch -c try/<name>`), merge when checks pass.
Recovery: `git log --oneline`, `git restore <file>`, `git revert <commit>`. Never `push --force` or rewrite pushed history without the user's approval.

## Releases

No releases yet. When the Dev OS is used by a second machine or person: tag `v0.x.0` after a passing `scripts/check.sh`, and list changes in `CHANGELOG.md`. No packages, no GitHub Releases without approval.

## Task tracking

Markdown, not GitHub Issues: `docs/reports/WEAKNESS_AND_IMPROVEMENT_REGISTER.md` holds open items for the Dev OS; each game repo keeps its own task file (template: `roblox-template/docs/TASKS.md`). Reason: one user, no collaborators, and Obsidian already holds personal tasks; a third system would duplicate. Revisit when a collaborator joins.

## Security

- `.gitignore` blocks builds, archives, `.blend`, exports and local settings. It does not untrack files already committed: use `git rm --cached` if that happens.
- The secret scan in `check.sh` looks for GitHub, AWS, Slack and Discord token shapes and private keys. It is a net, not a guarantee: still read the diff.
- If a secret is ever committed: rotate it first, then clean history. Deleting the file is not enough.

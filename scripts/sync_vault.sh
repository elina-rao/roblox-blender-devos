#!/usr/bin/env bash
# Copy an outside Obsidian vault over the repo's vault/. The two vaults differ on purpose (ADR-23),
# so this deletes repo-only changes and copies in private or unlicensed files: run it only on purpose, then review `git diff --stat vault`.
# Usage: scripts/sync_vault.sh <path-to-obsidian-vault>
set -eu
cd "$(dirname "$0")/.."
[ $# -eq 1 ] || { echo "Usage: $0 <path-to-obsidian-vault> (no default since ADR-19)" >&2; exit 2; }
SRC=$1
[ -f "$SRC/_tools/vault.py" ] || { echo "Not a vault: $SRC" >&2; exit 1; }
# Personal Obsidian state, third-party plugin code and old agent skills stay out of the repo.
rsync -a --delete \
	--exclude '.obsidian/plugins/' --exclude '.obsidian/themes/' --exclude '.obsidian/workspace*.json' --exclude '.obsidian/cache' \
	--exclude '.claude/' --exclude '.DS_Store' --exclude '__pycache__/' --exclude '*.pyc' --exclude '.trash/' \
	"$SRC/" vault/
echo "vault/ refreshed from $SRC"

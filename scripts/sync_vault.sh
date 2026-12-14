#!/usr/bin/env bash
# Refresh the repo's vault/ snapshot from your working Obsidian vault. Review `git diff --stat vault` before committing.
# Usage: scripts/sync_vault.sh [path-to-obsidian-vault]
set -eu
cd "$(dirname "$0")/.."
SRC=${1:-$HOME/Documents/Roblox-Obsidian-Vault-2.5.0/Roblox-Obsidian-Vault-2.5.0}
[ -f "$SRC/_tools/vault.py" ] || { echo "Not a vault: $SRC" >&2; exit 1; }
# Personal Obsidian state, third-party plugin code and old agent skills stay out of the repo.
rsync -a --delete \
	--exclude '.obsidian/plugins/' --exclude '.obsidian/themes/' --exclude '.obsidian/workspace*.json' --exclude '.obsidian/cache' \
	--exclude '.claude/' --exclude '.DS_Store' --exclude '__pycache__/' --exclude '*.pyc' --exclude '.trash/' \
	"$SRC/" vault/
echo "vault/ refreshed from $SRC"

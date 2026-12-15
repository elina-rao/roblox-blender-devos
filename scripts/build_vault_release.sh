#!/usr/bin/env bash
# Build the vault zip for a release from committed files only, so every user gets the same bytes
# the updater compares against (vault/_tools/update.py). Usage: scripts/build_vault_release.sh [out-dir]
set -eu
cd "$(dirname "$0")/.."
OUT=${1:-dist}
VERSION=$(python3 -I -c 'import json; print(json.load(open(".claude-plugin/plugin.json"))["version"])')
VAULT_VERSION=$(git show HEAD:vault/_tools/release.json | python3 -I -c 'import json,sys; print(json.load(sys.stdin)["version"])')
[ "$VERSION" = "$VAULT_VERSION" ] || { echo "plugin.json says $VERSION, vault/_tools/release.json says $VAULT_VERSION" >&2; exit 1; }
[ -z "$(git status --porcelain vault)" ] || { echo "vault/ has uncommitted changes; commit them first" >&2; exit 1; }
mkdir -p "$OUT"
git archive --format=zip --prefix=Roblox-DevOS-Vault/ -o "$OUT/Roblox-DevOS-Vault-$VERSION.zip" HEAD:vault
git show HEAD:vault/_tools/update.py > "$OUT/update.py"  # separate asset: lets 1.0.0 vaults get the updater
echo "Built $OUT/Roblox-DevOS-Vault-$VERSION.zip and $OUT/update.py. Attach both to release v$VERSION."

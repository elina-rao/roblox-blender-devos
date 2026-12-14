#!/usr/bin/env bash
# Start live sync for this game: installs the pinned tools, then serves to Studio.
# In Studio: Plugins > Rojo > Connect. One-time Studio permissions are in the pipeline doc.
set -eu
cd "$(dirname "$0")/.."
rokit install
exec rojo serve

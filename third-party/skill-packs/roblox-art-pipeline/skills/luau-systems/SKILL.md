---
name: luau-systems
description: Use when changing Roblox server or client Luau modules. Follow existing configuration patterns, work in an isolated checkout and pair gameplay changes with a Studio playtest.
license: MIT
---
# Luau systems

## Inputs

- Feature brief, expected player behavior, relevant modules and test place.
- A nearby feature that uses the project's configuration and module conventions.

## Steps

1. Verify the working directory, branch and test place. Use an isolated worktree on a feature branch and a copy of the place. Leave the main branch, live place and test flags alone.
2. Trace a similar action from client input to the server decision and back to the UI. Identify the existing `Config` entries, shared modules and events to reuse.
3. Put display and input handling on the client. Have the server check the request and own changes to shared state. Follow the existing module structure and keep the diff focused.
4. Check asset references against the project manifest. Leave missing IDs unresolved, keep credentials out of code and logs, and preserve existing prices and reward rules.
5. For gameplay changes, playtest the normal action, a rejected request and a repeated input. Check the server state and what each client sees. Save a real capture for review.

## Example

For a display cabinet, let the client request an item by slot. The server checks that the slot exists and the player owns the item. Test an empty slot and a rapid second tap. A rejected request should leave the display unchanged for both players.

## Output and check

Return a reviewable diff, the modules changed and expected versus observed results. Mark any skipped playtest explicitly. Leave publishing to the maintainer.

---
title: Permissions and Administration for RP
date: 2026-12-13
tags: [roleplay, permissions, admin, security]
status: untested
---

# Permissions and Administration for RP

RP servers run on ranks: department ranks, staff ranks and civilian roles. Hard-coding "if rank == X" everywhere becomes unmaintainable. Original design guidance; the Luau below is an untested sketch.

## Model: roles grant permission flags

```luau
--!strict
-- Untested sketch. Server-only module: Permissions
local ROLE_PERMISSIONS: {[string]: {[string]: boolean}} = {
	civilian = {},
	officer = { cuff = true, fine = true, searchRecords = true },
	sergeant = { cuff = true, fine = true, searchRecords = true, assignUnits = true },
	moderator = { kick = true, viewLogs = true },
}

local Permissions = {}

function Permissions.can(role: string, permission: string): boolean
	local perms = ROLE_PERMISSIONS[role]
	return perms ~= nil and perms[permission] == true
end

return Permissions
```

Every server handler asks `Permissions.can(roleOf(player), "cuff")`, never `rank == "Officer"`.

## Where roles come from

- Group ranks are convenient and managed outside the game: [[Groups Roles and Permissions for Studios]] and [[Animation Asset Permissions and Groups]] show group handling. Cache group lookups; do not call per action.
- In-game roles (on duty, job) are server state, saved with the profile.

## Admin tools

- Every command is permission-checked, rate limited and written to an audit log: [[Admin Commands Done Safely - Permissions and Audit Logs]].
- Separate *staff* (moderation) from *department command* (gameplay promotion); mixing them causes abuse.
- Moderation and reports: [[Community and Moderation Start Here]].

> [!security] UI is not security
> Hiding a button does nothing against an exploiter. The server must re-check the permission on every request ([[Anti-Exploit Start Here]]).

Links: [[Roleplay Systems MOC]] · [[00 Home]]

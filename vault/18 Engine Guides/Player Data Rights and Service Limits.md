---
title: Player Data Rights and Service Limits
date: 2026-12-28
tags: [engine, data, privacy]
status: researched
---

# Player Data Rights and Service Limits

Two things to settle before the first save: keys that let Roblox delete a player's data on request, and what happens when you pass the free limits.

## Right to be forgotten
Roblox can delete a player's data for you, but only where the user ID is in the name in a fixed pattern.

```lua
local key = "User_" .. player.UserId
store:UpdateAsync(key, function(old, info)
	return merge(old), { player.UserId } -- the second value keeps the link to the user
end)
```

Then register the pattern `User_{UserId}` in **Creator Hub → Data Stores Manager → RTBF Deletion**. Nothing is deleted until you do. Up to 100 patterns.

- One key for a whole crew or family: keep only user IDs in it, and remove a member by script.
- Audit logs and MDT records are player data too. Give them an end date.

## Service limits
Data stores, memory stores, speech and text-to-speech have free limits that grow with players. *Extended Services* lets you pay above them. It needs an ID-checked owner of 18+, so a younger owner must design inside the free limits: save every few minutes and on leave, not on each change.

## Common mistakes
- Usernames in keys. They change, and automatic deletion cannot find them.
- Returning only the data from `UpdateAsync`, which clears the user IDs.

## How to test
Save, read `DataStoreKeyInfo:GetUserIds()`, and check that your ID is there after three saves. **Not tested here**: it needs a published place with API access.

## References
- [Right to be forgotten](https://create.roblox.com/docs/en-us/cloud-services/data-stores/right-to-be-forgotten.md) — official docs · opened 2026-12-28
- [Extended Services](https://create.roblox.com/docs/en-us/cloud-services/extended-services.md) — official docs · opened 2026-12-28

See also: [[Data Saving and Player Profiles]] · [[Session Locking and Profile Libraries]]

Links: [[Engine Guides MOC]] · [[00 Home]]

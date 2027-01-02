---
tags: [roblox, code, data]
---
# Saving Player Data

Losing someone's progress is the bug they don't forgive. Build saving early and test it on purpose.

## The rules
1. **A failed load is not a new player.** If loading errors, don't hand out a blank profile and save it over the real one. Retry, then ask them to rejoin.
2. **Lock the save to one server.** Without a lock, a player hopping servers can have the old server overwrite the new one, or can copy items.
3. **Use `UpdateAsync` for profiles.** It reads and writes in one step, so you can check the lock before writing.
4. **Retry with growing waits.** 1 second, 2, 4, 8.
5. **Autosave**, save on leaving, and save in `game:BindToClose`.
6. **Keep a version number** in the data, and a function that upgrades old versions.
7. **Key by user id**, not by name. Names change.
8. **Save facts, not objects.** Item ids and counts, never Instances.
9. **Check what you load.** Drop item ids that no longer exist and clamp numbers into range.

## A store with a lock
The lock logic was tested outside Studio with a fake data store. It hasn't been tested on live servers, so publish a private place and try it on two servers first.

```luau
-- logic-test: store
local Store = {}
Store.__index = Store

local STALE = 180 -- seconds before another server may take over a dead lock

-- backend needs UpdateAsync(key, callback), as a Roblox DataStore has.
-- serverId must be different on every server. now() returns seconds.
function Store.new(backend, serverId: string, now: () -> number)
	return setmetatable({ backend = backend, id = serverId, now = now }, Store)
end

-- Returns "ok", data | "locked" | "error", message
function Store:load(key: string, fresh)
	local result, data = "locked", nil
	local ok, err = pcall(function()
		self.backend:UpdateAsync(key, function(old)
			result, data = "locked", nil -- the callback can run more than once
			local record = old or { data = fresh() }
			local lock = record.lock
			if lock and lock.id ~= self.id and self.now() - lock.at < STALE then
				return nil -- cancels the write
			end
			record.lock = { id = self.id, at = self.now() }
			result, data = "ok", record.data
			return record
		end)
	end)
	if not ok then
		return "error", err
	end
	return result, data
end

-- Set release to true when the player leaves.
function Store:save(key: string, data, release: boolean?)
	local result = "lost"
	local ok, err = pcall(function()
		self.backend:UpdateAsync(key, function(old)
			result = "lost"
			if not old or not old.lock or old.lock.id ~= self.id then
				return nil -- another server owns this save now
			end
			old.data = data
			old.lock = if release then nil else { id = self.id, at = self.now() }
			result = "ok"
			return old
		end)
	end)
	if not ok then
		return "error", err
	end
	return result
end

return Store
```

How to use the answers:
- `"locked"`: wait a few seconds and try again. If it stays locked, ask them to rejoin.
- `"error"`: retry with growing waits. **Never** start a blank profile.
- `"lost"` on save: stop saving and remove the player from this server, because their real save is somewhere else.

Autosave more often than the stale time, or a healthy server looks dead. Make the server id with `HttpService:GenerateGUID(false)`.

If you would rather not own this code, a well-known community profile library is a sensible choice.

## Developer products
A product can be bought twice on purpose, and Roblox can also send you the same receipt twice. So:
1. Look up the `PurchaseId` in the player's saved data. If it's there, return `PurchaseGranted`.
2. Give the item and record the `PurchaseId` in the same data.
3. Save.
4. Return `PurchaseGranted` only if the save worked. Otherwise return `NotProcessedYet`, and Roblox will ask again.

Only one server script may set `ProcessReceipt`. Don't grant anything from the client-side "prompt finished" event, because it can be faked. Read [Developer Products](https://create.roblox.com/docs/production/monetization/developer-products) and [player data and purchasing](https://create.roblox.com/docs/cloud-services/data-stores/player-data-purchasing).

## In Studio
- A place that has never been published can't use data stores. Publish it privately, then turn on Studio API access in the experience's security settings.
- Studio then talks to the **same data as the live game**. Use a separate test experience or a different store name.
- Put data store calls inside functions, not at the top of a module. If one errors while the module loads, every script that needs that module fails too.
- Give yourself a "session only" mode so the game still runs with saving off, and show a clear message that it's off.

## Things to test
- [ ] Join, change something, leave, rejoin
- [ ] Join a second server quickly after leaving the first
- [ ] Make loading fail on purpose and check nothing is overwritten
- [ ] Load a save from an older version
- [ ] Shut the server down with players inside

Limits on requests and sizes: [error codes and limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits). They changed in 2026, so check them there.

Next: [[18 Testing in Studio]]

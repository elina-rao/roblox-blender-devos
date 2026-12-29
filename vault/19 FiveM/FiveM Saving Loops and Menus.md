---
title: FiveM Saving Loops and Menus
date: 2026-12-29
tags: [fivem, lua, database, nui]
status: researched
---

# FiveM Saving Loops and Menus

Three things that every resource needs: money that cannot be copied, loops that cost nothing when nobody is near, and a menu that never locks the player.

## Save under the right name
A server ID changes between visits, and on GTAV Enhanced it is reused after someone leaves. Save under the licence instead.

```lua
local id = GetPlayerIdentifierByType(source, 'license')
if not id then return end -- do not save anything without it
```

Always send values apart from the SQL text, with `?`:

```lua
local cash = MySQL.scalar.await('SELECT balance FROM accounts WHERE id = ?', { id })
```

## Move money without creating any
A transaction undoes everything when one query *fails*. A query that changes **zero rows has not failed**. That is the trap:

| Version | 80 sent from an account with 50 | Result |
|---|---|---|
| `... SET balance = balance - 80 WHERE id = ? AND balance >= 80` | changes no row, no error | sender keeps 50, receiver gets 80: **money from nothing** |
| `balance` has `CHECK (balance >= 0)`, no condition in the query | error, all undone | 50 and 0, correct |

```sql
CREATE TABLE accounts (
  id VARCHAR(64) PRIMARY KEY,
  balance INT NOT NULL DEFAULT 0 CHECK (balance >= 0)
);
```

```lua
-- server only. amount comes from your own price list, never from the client.
local function send(from, to, amount)
	if from == to or amount % 1 ~= 0 or amount <= 0 then return false end
	if not MySQL.scalar.await('SELECT 1 FROM accounts WHERE id = ?', { to }) then return false end
	return MySQL.transaction.await({
		{ query = 'UPDATE accounts SET balance = balance - ? WHERE id = ?', values = { amount, from } },
		{ query = 'UPDATE accounts SET balance = balance + ? WHERE id = ?', values = { amount, to } },
	})
end
```

The look-up of the receiver matters too. Without it, a wrong name changes no row, and the money is gone.

MariaDB enforces `CHECK`. Old MySQL versions accept the rule and ignore it (we could not open MySQL's page to confirm which), so run the test below on your own database.

## Loops that sleep
`Wait(0)` runs on every frame. Do that only when the player is close.

```lua
CreateThread(function()
	local desk = vector3(-1037.0, -2737.0, 20.0)
	while true do
		local wait = 1000
		if #(GetEntityCoords(PlayerPedId()) - desk) < 10.0 then
			wait = 0
			-- draw the marker and read the key here
		end
		Wait(wait)
	end
end)
```

With ox_lib, `lib.points.new({ coords = desk, distance = 10 })` does this for you: `onEnter`, `onExit`, and `nearby` for the work on every frame.

## A menu that always lets go
```lua
-- client.lua
local function close()
	SetNuiFocus(false, false)
	SendNUIMessage({ type = 'close' })
end
RegisterNuiCallback('close', function(_, cb)
	close()
	cb({}) -- always answer, or the page waits until it times out
end)
AddEventHandler('onResourceStop', function(name)
	if name == GetCurrentResourceName() then SetNuiFocus(false, false) end
end)
```

- In the page, close on Escape as well, and send `close` back.
- The page is a wish list. Price, job and distance are checked again on the server: [[FiveM Resources and Safe Events]].
- List the page and its files under `ui_page` and `files` in the manifest.

## Common mistakes
- Saving on every change. Save after important events, on leaving, and every few minutes.
- `WHERE balance >= ?` inside a transaction, without looking at the number of changed rows.
- Opening the menu with focus before the page has loaded.

## How to test
1. Send 80 from an account with 50. Both balances must stay the same.
2. Send to a name that does not exist. Nothing may change.
3. Restart the resource with the menu open. The mouse must be free again.
4. Look at `resmon` far from the desk. It should be close to zero.

**Tested here:** the money table above and the missing receiver, in SQLite, which follows the same rule about zero rows. **Not tested:** MySQL, MariaDB, oxmysql, the loop and the menu. There is no FiveM server on this machine.

## References
- [Secure your events](https://docs.fivem.net/docs/developers/server-security/) — official docs · opened 2026-12-29
- [NUI callbacks](https://docs.fivem.net/docs/scripting-manual/nui-development/nui-callbacks/) and [full-screen NUI](https://docs.fivem.net/docs/scripting-manual/nui-development/full-screen-nui/) — official docs · opened 2026-12-29
- [oxmysql transactions](https://overextended.dev/docs/oxmysql/Functions/transaction) and [placeholders](https://overextended.dev/docs/oxmysql/placeholders) — library docs · opened 2026-12-29
- [ox_lib points](https://overextended.dev/docs/ox_lib/Points/Lua/Client) — library docs · opened 2026-12-29
- [MariaDB constraints](https://mariadb.com/docs/server/reference/sql-statements/data-definition/constraint) — official docs · opened 2026-12-29

See also: [[FiveM Resources and Safe Events]] · [[FiveM Versions Frameworks and Rules 2026]]

Links: [[FiveM MOC]] · [[00 Home]]

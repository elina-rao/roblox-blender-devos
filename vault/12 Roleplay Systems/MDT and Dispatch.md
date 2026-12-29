---
title: MDT and Dispatch
date: 2026-12-28
tags: [roleplay, mdt, dispatch, ui]
status: verified
---

# MDT and Dispatch

The Mobile Data Terminal (MDT) is the in-game computer officers and dispatchers use for calls, records and unit status. Dispatch is the role (player or automated) that creates calls and assigns units. This note is original design guidance; the call and unit logic below is tested, the UI is not built.

## Data model

| Entity | Fields (suggested) |
|---|---|
| Call | id, type, location, priority, status (new, assigned, on scene, closed), createdAt, notes |
| Unit | player, callsign, role (police, EMS, fire), status (available, en route, on scene, off duty) |
| Record | subject (character id), kind (fine, arrest, warning), author, time, text |
| Citizen | character id, name, licences, vehicles ([[Character and Identity Systems]]) |

Keep the authoritative copy on the server. Clients receive only what their role may see.

## Flow

1. A player or script raises a call (panic button, 112-style command, fire alarm).
2. Dispatch (or an auto-dispatcher) assigns units by role and distance.
3. Units change status from the MDT; the server broadcasts updates to the right audience only.
4. Closing a call writes a record entry and an audit log line.

## Working code

`roblox-template/src/shared/Kit/Dispatch.luau` holds calls, units and a log. The server owns one board.

```lua
local board = Dispatch.new()
board:setUnit("Fjord 21", "sea", x, z) -- when a crew goes on duty, and as it moves
local call = board:create(now, "personInWater", 1, x, z, "Person overboard")
if call then
	local missing = board:autoAssign(now, call.id) -- sends the nearest free unit of each service
	if #missing > 0 then askForVolunteers(missing) end
end
board:arrive(now, "Fjord 21")
board:close(now, call.id, "Fjord 21")
```

Which services a call needs is a table at the top of the module. Open calls stop at 60 and the log at 200 lines, so spam cannot fill memory. Call `removeUnit` from `PlayerRemoving`: a call that loses its last unit becomes new again.

**Tested 2026-12-28** (`luau tests/Kit.spec.luau`): nearest unit, busy units, missing services, players who leave, closing twice, spam.

## Common mistakes

- Sending the whole board to everyone. Send a unit its own call, and the dispatcher the list.
- Free text from players without a filter: see [[Player-Written Text on Signs and Names]].
- No dispatcher online. Auto-assign after 20 seconds.

## UI

- One MDT window with tabs: Calls, Units, Search, Records. Build it responsively; see [[Mobile Console and Responsive UI]] and [[UI Design Principles for Roblox]].
- Search must be rate limited and logged; searching a citizen is a gameplay action that should leave a trace.
- Prefer lists with pagination over loading everything. See [[Network Bandwidth Budgets and Measuring Them]].

## Security

- Role checks on every request; never rely on hiding the UI. See [[Permissions and Administration for RP]].
- Rate limit call creation to stop spam ([[Rate Limiting and Abuse Prevention]]).
- Validate and length-limit free text; never trust it for formatting.

Links: [[Roleplay Systems MOC]] · [[Police Systems]] · [[00 Home]]

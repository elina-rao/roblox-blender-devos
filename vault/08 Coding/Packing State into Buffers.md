---
title: Packing State into Buffers
date: 2026-12-29
tags: [coding, networking, performance]
status: verified
---

# Packing State into Buffers

A buffer is a block of raw bytes. Use one when the same small numbers go out many times a second: NPC positions, vehicles, map blips.

Tested 2026-12-29: `Pack.luau` in `luau` and in Studio. Sending it between a real server and client was not tested.

## When to use it
- Many rows, sent often, and the network is a measured problem.
- Not for menus, purchases or anything sent now and then. A normal table is easier to read and to debug.

## How much it saves
A row with id, x, yaw, health and an on/off flag takes **42 bits** with the layout below. As five plain numbers it would be 40 bytes of data.

| Field | Bits | Range | Largest error |
|---|---|---|---|
| id | 10 | 0–1023 | none |
| x | 16 | −2048 to 2048 studs | 0.03 studs |
| yaw | 8 | 0–360° | 0.7° |
| health | 7 | 0–100 | 0.4 |
| alarm | 1 | off / on | none |

## The module
`roblox-template/src/shared/Kit/Pack.luau`. Both sides use the same layout.

```luau
local Pack = require(Shared.Kit.Pack)
local layout = {
	{ name = "id", bits = 10, min = 0, max = 1023 },
	{ name = "x", bits = 16, min = -2048, max = 2048 },
}

-- server
updates:FireAllClients(Pack.encode(layout, rows), #rows)

-- client: nil means the message was not valid
local rows = Pack.decode(layout, data, count)
```

`Pack.precision(field)` gives the largest rounding error, so you can pick the number of bits on purpose.

## Common mistakes
- Reading a buffer from a client without checking its length. `Pack.decode` returns `nil` instead of failing.
- Changing the layout on one side only. Keep it in one shared module.
- Values outside the range are clamped, not refused. Choose the range from the map, with room to spare.
- Too many rows for an unreliable remote. Large messages are dropped, so split them. See [[Networking and Remotes]].
- Selene 0.32 does not know `buffer.readbits` yet. The module turns that one rule off at the top.

## References
- [buffer library](https://create.roblox.com/docs/en-us/reference/engine/libraries/buffer.md) — official docs · opened 2026-12-29

See also: [[Networking and Remotes]] · [[Code Performance and Optimization]] · [[Parallel Luau With Actors]]

Links: [[Coding MOC]] · [[00 Home]]

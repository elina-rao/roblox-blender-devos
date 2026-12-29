---
title: Parallel Luau With Actors
date: 2026-12-29
tags: [coding, performance]
status: verified
---

# Parallel Luau With Actors

Actors let scripts run on several processor cores at once. It helps for heavy maths and many raycasts. For light work it is slower than one plain script.

## Measured in Studio, 2026-12-29
20,000 items, one ray each plus some arithmetic. One script against 16 Actors on an M4 Pro Mac, one run. All results were identical.

| Work per item | One script | 16 Actors, one write per result | 16 Actors, one buffer each |
|---|---|---|---|
| Ray only | **8 ms** | 158 ms | 18 ms |
| Ray + 50 steps | 45 ms | 170 ms | **18 ms** |
| Ray + 200 steps | 113 ms | 132 ms | **21 ms** |
| Ray + 1,000 steps | 418 ms | 128 ms | **82 ms** |

What to take from it:
- **Write results in one piece.** Many small writes to a `SharedTable` from several Actors cost more than the work itself.
- Below about 20 ms of work, stay with one script. Handing out the work and waiting for it takes a frame or more.
- These are numbers from one fast computer. Phones and Roblox servers have other cores. Measure there.

## Step by step
1. Measure first with [[Reading the MicroProfiler]].
2. Put a script under an `Actor`. Make 8–16 copies. Scripts in the same Actor never run at the same time.
3. `require` modules and set up `RaycastParams` **before** the parallel part.
4. Bind the work with `BindToMessageParallel` and send each Actor its share.
5. Fill a buffer, write it to the shared table once, and count up a `done` field.
6. Change parts and properties only after `task.synchronize()`.

```luau
-- Script inside the Actor
actor:BindToMessageParallel("Work", function(results: SharedTable, id: number, first: number, last: number)
	local data = buffer.create((last - first + 1) * 8)
	for i = first, last do
		buffer.writef64(data, (i - first) * 8, compute(i))
	end
	results[id] = buffer.tostring(data)
	SharedTable.increment(results, "done", 1)
end)
```

The full test you can run yourself: `roblox-template/tests/studio/parallel/`. Build it with `rojo build parallel-test.project.json`.

## Errors we hit
- `FilterDescendantsInstances is not safe to modify in parallel`: the ray settings were changed inside the parallel part.
- Results that differ from the serial version: something moved between the two runs. It was a player's hat under the rays.
- A message sent before the script has bound its topic. The test waits for a `Ready` attribute on every Actor.

## Not tested
A live server, a phone, and `ConnectParallel` on events.

## References
- [Parallel Luau](https://create.roblox.com/docs/en-us/scripting/multithreading.md) — official docs · opened 2026-12-29
- [SharedTable](https://create.roblox.com/docs/en-us/reference/engine/datatypes/SharedTable.md) — official docs · opened 2026-12-29

See also: [[Code Performance and Optimization]] · [[Packing State into Buffers]] · [[Reading the MicroProfiler]]

Links: [[Coding MOC]] · [[00 Home]]

---
title: Project Architecture and Frameworks
date: 2026-12-28
tags: [coding]
status: untested
---

# Project Architecture and Frameworks

One obvious home for every script, one server entry point and one client entry point. You do not need a framework to get that.

Code blocks marked `check: run` were run with the `luau` command-line tool. Nothing here was run in Studio.

## When to use
Before the second system. Moving files later is expensive.

## Layout (Rojo)
```text
src/shared   -> ReplicatedStorage  pure rules, config, types
src/server   -> ServerScriptService  one Script that requires and starts services
src/client   -> StarterPlayerScripts  one LocalScript that starts controllers
```

## Core rules
1. Modules do nothing when required. They expose `init` and `start`.
2. The bootstrap calls every `init`, then every `start`, in a written order.
3. Game numbers live in one config module.
4. Rules that need no engine (money, ranges, state steps) go in `shared` so you can test them without Studio.

## Code: two-phase start
```luau
--!strict
-- check: run
type Service = { name: string, init: (() -> ())?, start: (() -> ())? }

local function boot(services: { Service })
	for _, service in services do
		if service.init then
			service.init()
		end
	end
	for _, service in services do
		if service.start then
			service.start()
		end
	end
end

local log = {}
local function make(name: string): Service
	return {
		name = name,
		init = function()
			table.insert(log, "init " .. name)
		end,
		start = function()
			table.insert(log, "start " .. name)
		end,
	}
end
boot({ make("data"), make("shop") })
assert(table.concat(log, ",") == "init data,init shop,start data,start shop")
```

Players can join before your code is ready: after connecting `Players.PlayerAdded`, also loop over `Players:GetPlayers()`.

## Common mistakes
- Many loose Scripts that wait for each other with `task.wait(1)`.
- Server code in `ReplicatedStorage`, where clients can read it.
- Adding Knit or another framework to a new project (Knit is archived).

## How to test
`rojo build` must pass. Start a server with two clients and read the output for errors and infinite yield warnings.

## See also

[[Project Structure and Bootstrapping]] · [[Luau Engineering Standards]] · [[Open Source Libraries]]

## Mentioned in

- [[Audio Implementation in Luau]]
- [[UI Implementation in Luau]]
- [[UI Tools Plugins and Kits]]

Links: [[Coding MOC]] · [[00 Home]]

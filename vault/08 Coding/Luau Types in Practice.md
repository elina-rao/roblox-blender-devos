---
title: Luau Types in Practice
date: 2026-12-29
tags: [coding, types]
status: verified
---

# Luau Types in Practice

Types find mistakes before the game runs. Start every file with `--!strict` and describe your data once, at the edge.

The code below was run with `luau` and passes the type checker (`luau-analyze`) on 2026-12-29.

## The patterns that pay off
```luau
--!strict
-- check: run

-- 1. A tagged union: each kind carries only its own fields, and the checker knows which one you have.
type Call =
	{ kind: "fire", address: string, floors: number }
	| { kind: "medical", address: string, patients: number }

local function unitsFor(call: Call): number
	if call.kind == "fire" then
		return 1 + call.floors // 2 -- call.patients here is a type error
	else
		return call.patients
	end
end

-- 2. A literal union instead of a free string: "offduty" with a typo is an error.
type Status = "available" | "busy" | "offduty"
local status: Status = "available"

-- 3. A generic keeps the type of what you put in.
local function first<T>(list: { T }, test: (T) -> boolean): T?
	for _, item in list do
		if test(item) then
			return item
		end
	end
	return nil
end

-- 4. Data from a remote or a save file is `unknown` until you have checked it.
local function readAmount(value: unknown): number?
	if type(value) == "number" and value == value and value >= 1 and value <= 100 then
		return value // 1
	end
	return nil
end

-- 5. A class: the type comes from the constructor.
local Account = {}
Account.__index = Account
type AccountData = { owner: string, balance: number }
export type Account = typeof(setmetatable({} :: AccountData, Account))

function Account.new(owner: string): Account
	return setmetatable({ owner = owner, balance = 0 }, Account)
end

function Account.pay(self: Account, amount: number): boolean
	if amount > self.balance then
		return false
	end
	self.balance -= amount
	return true
end

assert(unitsFor({ kind = "fire", address = "Quay 1", floors = 4 }) == 3)
assert(unitsFor({ kind = "medical", address = "Quay 2", patients = 2 }) == 2)
assert(status == "available")
assert(first({ 3, 8, 12 }, function(n)
	return n > 5
end) == 8)
assert(readAmount("5") == nil and readAmount(0 / 0) == nil and readAmount(7.9) == 7)
assert(not Account.new("Kari"):pay(10))
```

## Common mistakes
- **Trusting types on remotes.** `player: Player, amount: number` on `OnServerEvent` checks nothing at run time. A cheater sends what they like. Use pattern 4.
- **`:: any` to silence an error.** It moves the bug to the player. Narrow with `if`, or fix the type.
- **`table.create(n)` in a typed variable.** The checker may say it got `{unknown}`. Start with `{}`.
- **Checking a captured variable.** `if running then list[running]` fails when `running` can change in a closure. Copy it to a local first.
- **Types in the editor only.** Run the checker for every change: `luau-lsp analyze` in `scripts/check.sh` does it here. See [[Automatic Checks and Publishing]].

## References
- [Type checking](https://create.roblox.com/docs/en-us/luau/type-checking.md) — official docs · opened 2026-12-29
- [Luau type system](https://luau.org/types) — Luau project

See also: [[Networking and Remotes]] · [[Security and Anti-Exploit]] · [[Project Architecture and Frameworks]]

Links: [[Coding MOC]] · [[00 Home]]

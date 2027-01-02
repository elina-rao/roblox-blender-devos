---
tags: [combat, anti-exploit, remotes, remoteevent, rate-limit, validation, honeypot, fuzzing, cooldowns, luau]
source_confidence: medium-high (validation, NaN, rate-limit, honeypot and directional-remote guidance from Roblox security docs fetched 5 Nov 2026; LihFolk fuzzing and remote notes; limits are rules of thumb; code untested)
updated: 2026-11-05
---
# Remote Hardening for Combat

> [!tldr]
> - **Every combat remote goes through one router.** Order: direction check → **rate limit** (per remote and a global per-player budget) → argument count → strict types with **NaN/inf/range** → state (alive, not stunned, cooldown, resource) → plausibility (swing record, reach) → handler inside `pcall`. Cheap checks first, and drop failures **silently**.
> - **Clients send intent, never outcomes:** `moveId` (an enum string checked against a server table), `seq` (an integer), aim as a unit vector, target as an `Instance` re-validated on the server. **Never** damage, multipliers, crit flags, cooldown state, timestamps used for windows, or positions the server should know already.
> - **Cooldown bypass and damage abuse die on the server.** Cooldowns are server timestamps read through one effective-cooldown function, with about 0.95x tolerance for bunched honest inputs. Damage comes only from server move data and the swing record.
> - **Free near-certain detection [Docs]:** a **honeypot** remote no legitimate script uses (log and kick on use), and **directional** remotes (server→client remotes the server watches; any client fire is a detection).
> - **No `InvokeClient`** for gameplay: a client can make it hang forever. Use RemoteEvent request/response with a timeout.
> - **Fuzz your own remotes** in Studio before launch: nil, NaN, inf, huge, deep tables, fake instances, wrong types, spam, races, and leaving mid-action. Every handler error counts as a finding.

Canonical name: `Attack`/`Defend`/`Move` are verbs of `Intent(verb, seq, ...)`, `Hit` is `HitClaim`, and the `CombatState` remote is `CombatEvents` (avoids clashing with the attribute); see [[Combat Network Protocol]].

Labels: **[Docs]** Roblox creator docs (fetched 5 Nov 2026) · **[LihFolk]** · **[Patch]** Deepwoken patch notes via the wiki · **[Rule of thumb]** · **[Inference]**.

## 1. Threats this note covers

| Threat | What the attacker does | Defence |
|---|---|---|
| **Remote spam** | Hundreds of calls per second to an attack, skill or VFX remote, to lag the server or overload the attack logic | Token bucket per remote per player, plus a global budget; drop excess; never relay without validation |
| **Fuzzing / malformed args** | nil, NaN, ±inf, huge numbers, 10,000-entry tables, deep nesting, invalid UTF-8 strings, instances from the wrong place, wrong types | Arg-count cap, `typeof`, NaN check, range clamp, length caps, `utf8.len`, instance ancestry checks [Docs] |
| **Cooldown bypass** | Fires the skill remote again before the cooldown ends; edits the local cooldown UI | Server cooldown timestamps; the UI is display only |
| **Damage remote abuse** | Sends damage, a target list or a crit flag to a remote that trusts it | The client never sends these; the server computes damage from move data |
| **Replay / out-of-order** | Re-sends an old valid `Hit` claim; sends `Hit` without `Attack` | `seq` per player increases monotonically; each hit claim must reference an open swing record (action token) |
| **Relay abuse** | A remote that re-broadcasts client data (VFX, emotes) carries garbage to every client | Validate, rebuild a server payload, then relay [LihFolk] |
| **Probing** | Fires every remote it can find to see what happens | Honeypot plus directional detection; silent drops reveal nothing |
| **Settings remotes in the punish path** | Honest players flagged for unusual but legal settings traffic | Settings and cosmetic remotes have their own limits and **never** feed suspicion. Deepwoken fixed "getting banned for setting too many custom keybinds" (Nov 2024) [Patch] |

## 2. Remote inventory for our combat game

| Remote | Type | Direction | Payload (client → server) | Rate (rule of thumb: 1.5-2x fastest legit) |
|---|---|---|---|---|
| `Attack` | RemoteEvent | C→S | `moveId: string, seq: number, aim: Vector3` | ~12/s burst 6 (M1 pacing bank handles the real cadence) |
| `Hit` | RemoteEvent | C→S | `seq: number, target: Instance` | ~20/s burst 10; one claim per target per swing |
| `Defend` | RemoteEvent | C→S | `kind: "Parry" \| "BlockStart" \| "BlockEnd" \| "Dodge", seq: number, dir: Vector3?` | ~10/s burst 5 |
| `Move` | RemoteEvent | C→S | `kind: string` (Slide, WallJump...) | ~8/s burst 4 ([[Slide Wall-run and Climb on Roblox]]) |
| `Settings` | RemoteEvent | C→S | small table, schema-checked | ~2/s burst 10; **never** feeds suspicion |
| `CombatFx` | UnreliableRemoteEvent | S→C only | server-built hint | client fire = **directional detection** |
| `CombatState` | RemoteEvent | S→C only | server state | client fire = directional detection |
| `AdminDamage` (decoy) | RemoteEvent | **Honeypot** | nothing legit | any fire = certain |

Global per-player budget across all combat remotes: ~60 calls/s, burst 40. Beyond it, drop everything for 1 s and log once. [Rule of thumb]

Remote names don't need to be secret, since exploit tools list them. Don't name the honeypot "Honeypot". [Inference]

## 3. Validation rules [Docs + LihFolk]

- **Rate limit first**, before any table walks or spatial queries. The docs call out "exploitable mechanics" such as granting invulnerability, teleporting players or awarding currency as things to rate-limit. In combat, that means i-frames (dodge), parry, and anything that moves a character.
- **Arg count:** read `select("#", ...)` and reject extras. That cheaply stops giant varargs.
- **Numbers:** `typeof(x) == "number"`, `x == x` (NaN fails), not ±`math.huge`, inside range. The docs warn about `-1/0`, `0/0` and `math.huge` causing "infinite" values.
- **Integers** (`seq`): also `x % 1 == 0` and within ±2^31.
- **Strings:** a length cap first, then `utf8.len(s)` must not return nil, then look up an allow-list table (`MoveData[s]`). Never `require` or `FindFirstChild` with a client string.
- **Vectors:** each component finite; magnitude in range for unit vectors.
- **Instances:** `typeof(x) == "Instance"`, the right class, `IsDescendantOf(workspace)`, and resolved through the server's **combatant registry** (a server table from character to state), not by trusting whatever model the client named.
- **Tables:** avoid them in combat payloads. If you must accept one, cap the entry count and depth, and check every key's type (no NaN or nil keys) [Docs: DataStore section].
- **State:** alive, not stunned, not in a grab, not on cooldown, has the resource, and the move is equipped and unlocked.
- **Plausibility:** the hit references an open swing record; target within rewound reach; angle and LOS ([[Server Validation and Lag Compensation]]).
- Drop silently, log the reason **aggregated** (counters per reason per player per minute), and report to the scorer only reasons that indicate intent: wrong direction, honeypot, impossible enum, hit without a swing.

### Cooldowns [LihFolk]
- One function `effectiveCooldown(player, moveId)` that applies all modifiers. Never scatter cooldown maths across scripts.
- Accept a request when `now ≥ readyAt − 0.05·cooldown` (≈0.95x tolerance) so network-bunched honest inputs aren't refused. Set `readyAt` from **server** time when the move is accepted.
- M1s use the pacing bank from [[M1 Combo System]] rather than a strict gap.

## 4. Strict Luau sketch: combat remote router (UNTESTED)

```lua
--!strict
-- ServerScriptService/Net/CombatRouter.luau  (UNTESTED sketch, not run in Studio)
local Players = game:GetService("Players")

export type Report = (player: Player, ruleId: string, info: { [string]: any }) -> ()
export type Spec = {
	remote: RemoteEvent,
	direction: "c2s" | "s2c" | "honeypot",
	rate: number?, burst: number?, -- c2s only
	maxArgs: number?,
	validate: ((player: Player, ...any) -> { [string]: any }?)?, -- returns a clean payload or nil
	handler: ((player: Player, payload: { [string]: any }) -> ())?,
	feedsSuspicion: boolean?,      -- false for Settings and cosmetics
}

type Bucket = { n: number, t: number }

local GLOBAL_RATE, GLOBAL_BURST = 60, 40
local report: Report = function() end
local buckets: { [Player]: { [string]: Bucket } } = {}
local rejects: { [Player]: { [string]: number } } = {}

local Router = {}

function Router.setReporter(fn: Report)
	report = fn
end

local function take(player: Player, key: string, rate: number, burst: number): boolean
	local per = buckets[player]
	if not per then
		per = {}
		buckets[player] = per
	end
	local now = os.clock()
	local b = per[key]
	if not b then
		b = { n = burst, t = now }
		per[key] = b
	end
	b.n = math.min(burst, b.n + (now - b.t) * rate)
	b.t = now
	if b.n < 1 then return false end
	b.n -= 1
	return true
end

local function reject(player: Player, reason: string)
	local per = rejects[player]
	if not per then
		per = {}
		rejects[player] = per
	end
	per[reason] = (per[reason] or 0) + 1 -- flushed to logs once a minute (not shown)
end

function Router.register(spec: Spec)
	local name = spec.remote.Name
	spec.remote.OnServerEvent:Connect(function(player: Player, ...: any)
		if spec.direction == "honeypot" then
			report(player, "remote.honeypot@1", { remote = name })
			return
		elseif spec.direction == "s2c" then
			report(player, "remote.wrongDirection@1", { remote = name })
			return
		end
		if not take(player, "*", GLOBAL_RATE, GLOBAL_BURST) then
			reject(player, "global_rate")
			return
		end
		if not take(player, name, spec.rate or 10, spec.burst or 5) then
			reject(player, name .. ":rate")
			return
		end
		if select("#", ...) > (spec.maxArgs or 4) then
			reject(player, name .. ":argc")
			return
		end
		local validate = spec.validate
		local payload = if validate then validate(player, ...) else {}
		if not payload then
			reject(player, name .. ":invalid")
			return
		end
		local handler = spec.handler
		if handler then
			local ok, err = pcall(handler, player, payload)
			if not ok then
				warn(("[CombatRouter] %s handler error: %s"):format(name, tostring(err)))
				reject(player, name .. ":handler_error") -- every handler error is a bug to fix
			end
		end
	end)
end

Players.PlayerRemoving:Connect(function(p)
	buckets[p] = nil
	rejects[p] = nil
end)

-- Example validator for Attack(moveId: string, seq: number, aim: Vector3)
function Router.attackValidator(moveData: { [string]: any }): (Player, ...any) -> { [string]: any }?
	return function(_player: Player, moveId: any, seq: any, aim: any): { [string]: any }?
		if typeof(moveId) ~= "string" or #moveId > 32 or utf8.len(moveId) == nil then return nil end
		if moveData[moveId] == nil then return nil end
		if typeof(seq) ~= "number" or seq ~= seq or seq % 1 ~= 0 or math.abs(seq) > 2 ^ 31 then return nil end
		if typeof(aim) ~= "Vector3" then return nil end
		if aim.X ~= aim.X or aim.Y ~= aim.Y or aim.Z ~= aim.Z then return nil end
		local m = aim.Magnitude
		if m < 0.5 or m > 1.5 then return nil end
		return { moveId = moveId, seq = seq, aim = aim.Unit }
	end
end

return Router
```

Wiring: the handler checks `seq` against the player's last accepted `seq` (strictly greater), opens the swing record, and stamps the cooldown from server time. `Hit` validators require an open swing record for that `seq`. Rejection counters go to logs every minute. Only `remote.honeypot@1` and `remote.wrongDirection@1` (category `certain`) and "hit without swing" (category `combat`) feed suspicion ([[Anti-Cheat Response Ladder and Ban API]]).

## 5. Fuzz and abuse tests [LihFolk]
- Register handlers as plain functions so a Studio-only harness can call them directly. Gate the harness three ways: it lives in a Studio-only location, it checks `RunService:IsStudio()`, and no remote can trigger it.
- **Corpus:** nil, booleans, 0, -0, ±1e308, NaN, ±inf, 2^53, long and invalid-UTF-8 strings, deep and huge tables, NaN keys, Instances from `ServerStorage` and other players, wrong vector types, CFrame instead of Vector3.
- **Invariants after each call:** no HP change without a swing, no cooldown reset, no state stuck "busy", no error.
- **Abuse scenarios:** 1,000 `Attack` calls in one frame; `Hit` before `Attack`; replaying an old `seq`; `Defend` spam during stun; leaving mid-grab; concurrent `task.spawn` calls on every resource-spending handler.
- Wire-level test from a second client in a local server to compare with the direct calls. Turn every finding into a regression test ([[Automated Combat Tests]]).

## Common mistakes
- Validation after the expensive work, or after damage was already applied.
- Rate limit only on "important" remotes, so the VFX relay becomes the lag vector.
- Kicking on bucket overflow (network bunching produces honest bursts).
- Client-sent damage, crit or cooldown fields "for convenience".
- `FindFirstChild(clientString)` or `require` from client strings.
- `InvokeClient` in combat flow.
- Settings or cosmetic remotes feeding the suspicion score (Deepwoken's keybind ban).
- Debug remotes (give damage, set level) shipped to production.
- Treating handler errors as harmless because `pcall` caught them. They can leave half-written state.

## Checklist
- [ ] One router; every remote registered with direction, rate, burst, max args and validator.
- [ ] Global per-player budget.
- [ ] Payloads are intent only; no outcomes from the client.
- [ ] `seq` monotonic; hits reference open swing records.
- [ ] Server cooldown timestamps through one function with 0.95x tolerance.
- [ ] Honeypot and directional detection wired to the `certain` category.
- [ ] No `InvokeClient`; no debug remotes in production builds.
- [ ] Fuzz corpus, invariants and abuse scenarios pass in Studio before every release.

## Sources
- Roblox docs (fetched 5 Nov 2026): [Securing the client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) (type, value and NaN validation, rate limiting, token bucket, client-to-client relays, DataStore string/table rules, weapon targeting) · [Server-side detection and consequencing](https://create.roblox.com/docs/scripting/security/server-side-detection) (honeypots, directional remotes) · [Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote)
- DevForum: [Security Tactics and Cheat Mitigation Docs Update (Sept 2025)](https://devforum.roblox.com/t/security-tactics-and-cheat-mitigation-docs-update/3959613) (reply noting `InvokeClient` can yield indefinitely and `AnimationPlayed` spam)
- Deepwoken patch notes via the wiki: [Version History/2024](https://deepwoken.fandom.com/wiki/Version_History/2024) (keybind ban fix, 16 Nov 2024)
- LihFolk Vault V2: Testing Your Own Remotes - Fuzzing and Abuse Tests (Common mistakes and Checklist read in full) · Detecting Combat Exploits - Reach Rate and Aim (Common mistakes and Checklist read in full) · How Exploits Work - The Client Boundary (Common mistakes and Checklist read in full) · Autoclicker and Macro Detection for Combat Remotes

Related: [[Anti-Exploit for Combat]] · [[Exploit Case Studies in Roblox Combat]] · [[Cooldowns Stamina and Resources]] · [[Combat State Machine]] · [[Combat Systems MOC]]

---
tags: [combat, testing, training-dummy, frame-data, dps, combo, juggle, debug-ui, npc, tooling]
source_confidence: medium-low (dummy features modelled on fighting-game training modes and the vault's own pipeline; Roblox APIs from the docs; no public Roblox kit found that does all of this; code untested)
updated: 2026-11-05
---
# Training Dummies for Combat Testing

> [!tldr]
> - A training dummy is a **server-owned NPC that goes through the real combat path** ([[One Combat Path for Players and NPCs]]) plus a **readout**. It never uses its own damage code. If the dummy needs a special case, so will the real game.
> - **The server measures; the client only displays.** On each hit the server logs one row: move, damage after scaling, combo hit number, stun applied, juggle points, gravity scale, and **frame advantage** = victim `StunUntil` − attacker recovery end. It sends the row to the tester only.
> - The two readouts that pay off most are the **true-combo checker** (any gap where the victim could have acted between hits is shown in red with the gap length) and **on-block advantage** (shown when the dummy is set to block). Together they cover most balance questions in [[Combat Balancing Numbers]].
> - A DPS meter is useful mainly to *compare* moves and builds. Use a rolling 5 s window, a total since the first hit, and a reset after about 3 s of no hits. Show damage before and after scaling, so proration bugs stand out.
> - **Dummies lie about PvP.** A server-owned dummy skips client-applied knockback, ping and client prediction. Every move also needs a two-client test with the incoming replication lag setting at 100 and 250 ms. An optional "player-like" dummy lends its ownership to the tester to exercise the client knockback path.

## 1. Dummy modes

| Mode | Behaviour | What it tests |
|---|---|---|
| `Idle` | Stands, takes everything | Damage, scaling, juggle curves, knockback distances |
| `Block` | Holds block (facing the attacker) | Blockstun, posture damage, on-block advantage, guard break |
| `BlockAfterFirst` | Takes hit 1, blocks as soon as it can act | Whether strings are real (fighting-game "block after first hit") |
| `Parry` | Parries the first hit whose server hit time falls in its window | Whiff penalties, parry punish timings ([[Block Parry and Posture]]) |
| `Mash` | Tries an M1 the moment it can act | True combos: if the dummy's M1 comes out mid-string, the string has a gap |
| `Counter` | After blockstun ends, attacks with move X | Whether "minus on block" is really punishable |
| `Dodge` | Uses the dash at the first chance | Dodge i-frames vs meaty hits; roll-catch windows ([[Dodge Dash and I-frames]]) |
| `Juggle` | Idle, but has no landing tech | Juggle limits, gravity scaling, drop points ([[Launchers and Air Combo System]]) |
| `Record / Replay` | Replays a recorded input list (move id + time) | Repeatable mix-up and feint tests ([[Input Buffering Cancels and Feints]]) |

Dummy moves call the same `tryStartMove` as every NPC. Dummies are normal NPCs with a `Dummy` attribute and a mode attribute.

Health: set the `Dummy` attribute, and have the pipeline clamp the dummy's health to at least 1 and refill it after 3 s without hits. Don't give it `math.huge` health, which hides health-based scaling and execute thresholds. Option: a "lethal" toggle to test knock/death flows ([[Carry Grip and Execute]]).

## 2. What to display

| Readout | Computed on | Formula / source |
|---|---|---|
| Damage (raw / scaled) | Server | Pipeline result before and after proration |
| Combo counter + hit number | Server | Per-victim combo record ([[Combo Scaling Resets and Air Combos]]) |
| **Gap / TRUE** | Server | At hit *n*: `gap = hitTime − previous StunUntil`. `gap > 0` means the victim could act, so show "GAP 0.12 s" in red. Otherwise show "TRUE" |
| **Frame advantage** | Server | `adv = victim StunUntil − attacker recovery end` (attacker `CombatStateUntil` when the attacker is in `Recovery`). Show it in seconds and in 60 fps frames (`× 60`) |
| Startup as measured | Server | `hitTime − server receive time of the action`. Compare with `MoveData.hitTime`; a difference means a timing bug ([[Hit Timing - Markers vs Timers]]) |
| Stun bar | Client, from attributes | `StunUntil − GetServerTimeNow()` on a `BillboardGui` above the dummy |
| Posture bar | Client, from attributes | `Posture / MaxPosture` |
| Juggle state | Server → attributes | `JugglePoints`, `GravityScale`, air time, hits left before the drop |
| OTG / bounce counts | Server → attributes | [[Ground Slams Bounces and OTG]] counters |
| DPS | Server | Rolling 5 s window and total since the first hit; resets after 3 s idle |
| Knockback distance | Server | Root displacement from hit to rest, plus flight time |
| Hitbox draw | Client (debug only) | The query shape sent with the hit row ([[Hitbox Design]]) |

Frame conversion: Roblox has no fixed frame clock for combat. Store seconds and show frames at 60 fps only to talk in fighting-game terms. A 1-frame difference is about 16.7 ms, which is well below normal network jitter, so compare to the nearest 0.05 s, not the nearest frame. [Rule of thumb]

## 3. Server sketch (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/DummyStats.luau  (UNTESTED sketch)
-- Logs every hit on a dummy and sends one row to the attacker. Called from applyHit.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ReadoutRemote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("DummyReadout") :: RemoteEvent

local DPS_WINDOW = 5
local IDLE_RESET = 3

type Sample = { t: number, dmg: number }
type Session = {
	firstT: number,
	lastT: number,
	total: number,
	samples: { Sample },
	prevStunUntil: number,
	hits: number,
}

export type HitInfo = {
	moveId: string,
	rawDamage: number,
	damage: number,          -- after scaling
	stunUntil: number,       -- victim StunUntil after this hit
	attackerRecoveryEnd: number?,
	receivedAt: number?,     -- server time the attacker's action arrived (nil for NPC attackers)
}

local sessions: { [Model]: { [Player]: Session } } = {}

local DummyStats = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

function DummyStats.isDummy(model: Model): boolean
	return model:GetAttribute("Dummy") == true
end

function DummyStats.onHit(attacker: Model, dummy: Model, info: HitInfo)
	if not DummyStats.isDummy(dummy) then return end
	local player = Players:GetPlayerFromCharacter(attacker)
	if not player then return end -- NPC vs dummy: not shown to anyone
	local t = now()
	local perDummy = sessions[dummy]
	if not perDummy then
		perDummy = {}
		sessions[dummy] = perDummy
		dummy.Destroying:Connect(function() sessions[dummy] = nil end)
	end
	local s = perDummy[player]
	if not s or t - s.lastT > IDLE_RESET then
		s = { firstT = t, lastT = t, total = 0, samples = {}, prevStunUntil = 0, hits = 0 }
		perDummy[player] = s
	end

	-- True-combo check: did the previous hit's stun run out before this hit arrived?
	local gap = if s.hits > 0 then t - s.prevStunUntil else 0
	s.hits += 1
	s.prevStunUntil = info.stunUntil
	s.lastT = t
	s.total += info.damage
	table.insert(s.samples, { t = t, dmg = info.damage })
	while #s.samples > 0 and t - s.samples[1].t > DPS_WINDOW do
		table.remove(s.samples, 1) -- small lists only; fine for a debug tool
	end
	local windowDmg = 0
	for _, sample in s.samples do windowDmg += sample.dmg end
	local elapsed = math.max(t - s.firstT, 0.001)

	local adv: number? = if info.attackerRecoveryEnd then info.stunUntil - info.attackerRecoveryEnd else nil
	local startup: number? = if info.receivedAt then t - info.receivedAt else nil

	ReadoutRemote:FireClient(player, {
		move = info.moveId,
		raw = info.rawDamage,
		dmg = info.damage,
		hit = s.hits,
		gap = if gap > 0 then gap else 0, -- > 0 means NOT a true combo
		adv = adv,
		startup = startup,
		dpsWindow = windowDmg / math.min(DPS_WINDOW, elapsed),
		dpsTotal = s.total / elapsed,
		juggle = dummy:GetAttribute("JugglePoints"),
		gScale = dummy:GetAttribute("GravityScale"),
	})
end

-- Keep the dummy alive: call from the pipeline before writing health.
function DummyStats.clampHealth(dummy: Model, humanoid: Humanoid, newHealth: number): number
	if not DummyStats.isDummy(dummy) or dummy:GetAttribute("DummyLethal") == true then
		return newHealth
	end
	return math.max(newHealth, 1)
end

Players.PlayerRemoving:Connect(function(p)
	for _, perDummy in sessions do perDummy[p] = nil end
end)

return DummyStats
```

A health refill loop (every 1 s: if `now - lastHitT > 3`, set `Health = MaxHealth`, `Posture = MaxPosture`, clear combo counters) and the client panel are left out. The panel is a `ScreenGui` list of the last 20 rows, plus a `BillboardGui` above each dummy showing the stun bar, posture bar and juggle numbers from attributes.

## 4. Settings remote: still a remote

Dummy mode, lethal toggle and record/replay are changed by players, so the server treats them like any other input ([[Anti-Exploit for Combat]]):
- Enum-check the mode string against the mode table; rate limit to about 2 per second.
- Allow it only in the training area (server distance check to the dummy) or in a private test place. Restrict it to an allowlist of `UserId`s in live servers if the tool ships at all.
- Never let the client say "this hit did X damage" for the readout. The server computes the row.

## 5. Making dummies tell the truth about PvP

| Gap between dummy and real player | Mitigation |
|---|---|
| Server-owned body: knockback is applied on the server, not by the victim's client | **Player-like mode:** `root:SetNetworkOwner(testerPlayer)` while one tester uses the dummy, and route its knockback through a client path like a player's. Exploit risk: only in training areas, never on loot or XP NPCs. Re-lock with `SetNetworkOwner(nil)` when the tester leaves [DevForum suggestion] |
| No ping on the victim side | Studio incoming replication lag setting plus a two-client Start (Test tab), at 100 and 250 ms ([[Network Feel and Latency Budgets]]) |
| Air hitboxes pass on dummies, fail on players (victim trails below by ping) | Test air moves on a second client; widen the air hitboxes ([[Launchers and Air Combo System]], section 5) |
| No client prediction or echo on the victim | Second-client test for parry and feint reads ([[Ping and Parry Fairness]]) |
| Dummy reactions read differently from a player's reaction clips | Use the same R6 rig and reaction clips as players |
| A dummy built in Studio differs from live characters | Build dummies the way live characters spawn (same rig, scale, joints) [LihFolk] |

For footage-based checks (does the hit-stop land on the contact frame?), record the dummy fight and step through it ([[Frame-Stepping Method for Combat Footage]]).

## 6. Suggested training room

- 5 dummies in a row: Idle, Block, Mash, Counter, Juggle. One more on a ledge (ledge slams) and one against a wall (wall bounce/splat).
- A floor grid with 5-stud lines, for reading knockback distance at a glance.
- A reset pad that clears every combo record and refills every dummy.
- A "frame data" toggle that turns the per-hit panel and the hitbox draw on or off.

## Common mistakes
- A dummy with its own damage script, so it disagrees with the pipeline.
- `math.huge` health: health-based effects and execute thresholds are never tested.
- The readout computed on the client from what the client saw: wrong under latency, and forgeable.
- The DPS meter only shows total damage over time since the session started, so idle time drags the number down. Use a window and an idle reset.
- Frame advantage written as frames from a fixed-step engine. Roblox combat runs on server timestamps; compare in seconds with a tolerance.
- Balancing entirely against dummies; skipping the two-client latency tests.
- Leaving the player-like (client-owned) mode on in live servers or on NPCs that drop rewards.
- An unvalidated settings remote that lets anyone put every dummy in the server into lethal mode.

## Checklist
- [ ] Dummies are ordinary NPCs with a `Dummy` attribute; they use the shared pipeline and `tryStartMove`.
- [ ] Server per-hit row: damage raw/scaled, hit number, gap/TRUE, advantage, measured startup, juggle values.
- [ ] Rows sent only to the attacking player; panel and billboards read attributes.
- [ ] Modes: Idle, Block, BlockAfterFirst, Parry, Mash, Counter, Dodge, Juggle, Record/Replay.
- [ ] Health clamp and idle refill; a lethal toggle.
- [ ] Settings remote validated, rate limited and area-gated.
- [ ] Two-client latency test for every move, plus optional player-like dummy mode in the training area only.

## Sources
- Builds on [[One Combat Path for Players and NPCs]], [[NPC Knockback Juggles and Ragdoll]], [[Combat Balancing Numbers]], [[Combo Scaling Resets and Air Combos]]
- [Roblox docs: Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow) · [BasePart:SetNetworkOwner](https://create.roblox.com/docs/reference/engine/classes/BasePart#SetNetworkOwner) · [BillboardGui](https://create.roblox.com/docs/reference/engine/classes/BillboardGui) · [Remote events](https://create.roblox.com/docs/scripting/events/remote)
- [DevForum: Player-accurate physics on an NPC dummy](https://devforum.roblox.com/t/2519228) (the dummy feels laggy for launch combos; suggestion to give ownership to the fighting player)
- [Dustloop: Using Frame Data](https://dustloop.com/w/Using_Frame_Data) (advantage, true combos, on-block advantage)
- LihFolk Vault V2: Custom Characters and StarterCharacter (build test rigs the way live characters spawn); AnimationConstraint and Physically Simulated Characters (test dummies vs live rigs)

Related: [[Server Validation and Lag Compensation]] · [[Hit-Stop and Impact Frames]] · [[Combat Systems MOC]]

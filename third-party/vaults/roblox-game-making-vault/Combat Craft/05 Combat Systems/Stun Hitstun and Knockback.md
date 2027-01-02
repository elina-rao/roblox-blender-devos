---
tags: [combat, stun, hitstun, blockstun, knockback, network-ownership]
source_confidence: medium
updated: 2026-11-05
---
# Stun Hitstun and Knockback

> [!tldr]
> - **Hitstun** = time the victim cannot act after being hit. **Blockstun** = the same on block, usually shorter. Their length relative to the attacker's recovery decides who acts next ("plus" or "minus" frames).
> - Store stun as a **server-time deadline** (`StunUntil`), merged with `max`. Clients read the attribute for UI and to lock local input.
> - Hitstun **slows** the victim (WalkSpeed 2–6, no jump) rather than freezing them completely, unless the move is a hard stun. Freezing feels like lag on Roblox.
> - **Knockback on a player must be applied by the victim's client** (it owns the root). The server decides the vector, sends it, and optionally sets the velocity server-side as a fallback.
> - Add **immunity after hard control** (stun, freeze, knockdown). The reference project freezes for 1.2 s, then grants 2 s of immunity. Decay hitstun across a combo to prevent infinites: ×0.93 per landed hit already in the combo, **starters included**, and every M1 chain stays a true combo after one starter hit (see the decay section).

Canonical name: the `Knockback` remote is a `Knockback` record in `CombatEvents` (with a server-time event stamp); see [[Combat Network Protocol]].

Revised 2026-11-05: heavy on-block rule now says to check punishability on the last active frame, with the new default heavy values from [[Combat Balancing Numbers]] (found by [[Frame Advantage and Pressure in Roblox Combat]]).
Revised 2026-11-05: stun decay changed from ×0.9 to ×0.93 per hit (the `STUN_DECAY` in [[Combo Scaling Resets and Air Combos]] that [[Combat Balancing Numbers]] uses); the parried attacker moved out of the 0.6–1.5 s hard-stun row (0.40 s per [[Choosing Parry and Feint Values for Roblox]]).
Revised 2026-11-05: airborne victims clarified: AirStun lasts until landing or juggle end, so air links use airtime, not the decayed timer (Sable's air links re-verified, [[Kit Showcase]]).

Revised 2026-11-05: **decay model decided**: every landed hit in the combo counts, starters included, and every M1 chain must stay a true combo after up to one starter hit (new section below; the framework now applies and validates it). Combo drop time aligned to 1.2 s (was "about 1.5 s"). Fixes inconsistencies 1–3 in [[Kit Showcase]].

## Stun types

| Type | Can move | Can act | Typical | Use |
|---|---|---|---|---|
| Micro-stun (flinch) | slowed | no | 0.25–0.45 s | M1 hits |
| Blockstun | slowed | parry only (optional) | 0.15–0.35 s | Blocked hits |
| Hard stun | no | no | 0.6–1.5 s | Guard break, skills (a parried attacker gets 0.40 s, [[Choosing Parry and Feint Values for Roblox]]) |
| Knockdown | no (ragdoll) | no | 1.0–2.0 s + get-up i-frames 0.5–1 s | Finishers, slams |
| Launch (airborne) | no | no | until landing / juggle rules | Uppercuts ([[Combo Scaling Resets and Air Combos]]) |
| Root | no | yes | short | Traps |
| Silence | yes | M1 only | status | [[Status Effects]] |

## Frame advantage on Roblox

Fighting-game frame data uses startup/active/recovery and `advantage = stun − (remaining active + recovery)`. At Roblox latency, design in **seconds with a margin**:

- On hit, the attacker should be **+0.10 s or more** so they keep the turn and the next M1 is a true combo at about 150 ms.
- On block, M1s should be roughly **even to slightly minus** (−0.05 to 0 s), so the defender can parry or act after a blocked string.
- Heavies and criticals: **minus on block** (punishable) unless they guard-break. Check it on the **last** active frame, where a meaty hit gains the whole active time: `blockstun − recovery ≤ −0.23 s` against a 0.18 s M1 (default heavy: blockstun 0.25, recovery 0.55).
- A parried attack leaves the attacker very minus (a stagger of 0.5–1.0 s).

See [[Combat Balancing Numbers]] for the full table.

## Knockback: who applies it

Player characters are simulated by their owner. If the server sets `AssemblyLinearVelocity` on a player's root, the owner's next physics update overwrites it, so you get a twitch or nothing. Approaches:

| Approach | How | Artefacts |
|---|---|---|
| Server → victim client (recommended) | Server sends `Knockback(vector, duration)` to the victim. The victim applies `LinearVelocity` or `ApplyImpulse` | Others see it after the victim's latency; the attacker sees a small delay |
| Server applies it too | Also set it on the server in case the client ignores it | Small double-push risk; harmless if values match |
| Temporary server ownership | `root:SetNetworkOwner(nil)` from the server, later `SetNetworkOwner(player)` | Works, but the player's controls become laggy while the server simulates them. Use only briefly (ragdoll, grab cutscene) and always hand ownership back |
| NPCs | Server owns them, so apply directly | — |

An exploiter can ignore knockback on their own client. That is unavoidable. Detect it ([[Anti-Exploit for Combat]]) by checking that the victim's root moved roughly as far as commanded within about 0.3 s.

## Server: apply a hit reaction (untested)

```lua
--!strict
-- ServerScriptService/Combat/Reactions.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local KnockbackRemote = ReplicatedStorage.Remotes.Knockback :: RemoteEvent

local Reactions = {}

function Reactions.stun(victim: Model, duration: number, walkSpeed: number?)
	local now = Workspace:GetServerTimeNow()
	local immuneUntil = victim:GetAttribute("StunImmuneUntil") :: number? or 0
	if now < immuneUntil then return end
	local prev = victim:GetAttribute("StunUntil") :: number? or 0
	victim:SetAttribute("StunUntil", math.max(prev, now + duration))
	victim:SetAttribute("StunSpeed", walkSpeed or 4) -- the client applies the WalkSpeed override while stunned
end

function Reactions.knockback(victim: Model, from: Vector3, strength: number, up: number, duration: number)
	local root = victim:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then return end
	local flat = (root.Position - from) * Vector3.new(1, 0, 1)
	local dir = if flat.Magnitude > 1e-3 then flat.Unit else -root.CFrame.LookVector
	local vel = dir * strength + Vector3.new(0, up, 0)
	local player = Players:GetPlayerFromCharacter(victim)
	if player then
		KnockbackRemote:FireClient(player, vel, duration)
	end
	-- fallback / NPC path: the server owns NPCs so this sticks for them
	root.AssemblyLinearVelocity = vel
end

return Reactions
```

The victim's client handler: on `Knockback(vel, duration)`, check that `vel` is a finite Vector3 under the expected magnitude (guard against bad data), create a `LinearVelocity` for `duration`, and turn off `Humanoid.AutoRotate` meanwhile.

### WalkSpeed during stun
The **client** owns its Humanoid movement. Let the client apply `WalkSpeed = StunSpeed` while `StunUntil > GetServerTimeNow()`. Set it on the server too, since `WalkSpeed` replicates from server to client, but never trust that the client obeyed. Movement validation catches speed exploits.

## Hitstun decay model and the M1 design rule (decided 2026-11-05)

**Model.** Every landed hit already in the victim's combo shortens the next hit's hitstun: `hitstun × max(0.50, 0.93 ^ hitsAlreadyInCombo)`. **Every landed hit counts**: starters, M1s, skills, grabs and hits from other attackers, because the counter belongs to the victim (as `ComboTracker.onHit` in [[Combo Scaling Resets and Air Combos]] and `Resolve.hitstunScale` in [[Starter Combat Framework]] compute it). Blocked, parried, armored and invulnerable hits don't count. The combo, and its decay, ends **1.2 s** after the last landed hit. A counter-hit bonus is added after the decay.

**Airborne victims.** While juggled, the victim stays in AirStun until landing or the juggle ends ([[Launchers and Air Combo System]] §3), so air links are judged on airtime, not on the decayed timer; the juggle limit, pop decay and air-time cap are the air anti-infinite. Air hits still count in the combo, so the first ground hit after a juggle is decayed. Sable's air links pass this way ([[Move Sheet Template]] frame checks); her decayed timer alone would drop them.

**Design rule.** Every M1 chain must stay a **true combo after up to one starter hit** before M1 1: for link *n*, `hitstun[n] × 0.93^n ≥ gap to the next hit + 0.10 s`. The framework validator checks every chain this way (`MoveRegistry.validate(set, starterHits)`, default 1). Anything longer before the string (two starters, a multi-hit skill, a string after a juggle) is checked per route in the kit specs, and routes normally cancel out of the string into a skill there.

**Why this and not the alternatives:**

| Option | Problem |
|---|---|
| Exempt starters (decay counted from M1 1 only) | The counter then depends on which move is "the starter", so every move needs a flag and every attacker its own bookkeeping. A move that skips the count becomes an infinite starter (the DBFZ oddity in [[Crowd Control Diminishing Returns]]). It also contradicts `ComboTracker` |
| Tune chains for a raw string only (0 starters) | The most common route in every kit (starter → M1s) drops at 150 ms: fists M1 2→3 had 0.389 s against 0.40 s needed, dagger 3→4 0.330 against 0.35 ([[Kit Showcase]]) |
| Tune for two or more starters | Fist hit 3 would need about 0.77 s, so a raw string stopped after hit 3 hands the attacker a large free turn; no listed route needs it |
| Drop decay or raise the margin instead | Decay is the anti-infinite rule; a larger margin doesn't fix the drift down the string |

**Cost.** Only hitstun went up (startup, gaps and blockstun are unchanged, so every blocked-gap verdict holds). Each later link carries more base hitstun to cover the decay: fists 0.45 / 0.48 / 0.71, dagger 0.41 / 0.42 / 0.45 / 0.69, sword 0.50 / 0.50 / 0.74, greatsword 0.82 / 0.88 / 1.07, spear 0.61 / 0.65 / 0.86, scythe 0.66 / 0.71 / 0.95 ([[M1 Combo System]], [[Combat Balancing Numbers]]); every link has at least +0.01 s over the rule after one starter.

## Anti-infinite rules
1. **Stun decay:** each successive hit in a combo gets less hitstun (×0.93 per landed hit already in the combo, starters included, floor 50%, as in [[Combo Scaling Resets and Air Combos]]), tracked per victim with a combo counter that resets 1.2 s after the last hit.
2. **Combo cap:** a time cap (about 4–6 s) or a hit cap. After it, the victim gets `StunImmuneUntil = now + 1.0`.
3. **Knockdown immunity:** after a knockdown, give 0.5–1.0 s of get-up i-frames.
4. **Burst/evasive** on a long cooldown ([[Dodge Dash and I-frames]]).

## Common mistakes
- Freezing the victim's `WalkSpeed = 0` and `JumpPower = 0` from the server and restoring with `task.delay`. A second stun restores early, and a script error freezes forever. Use deadlines.
- `BodyVelocity` / `BodyPosition` (deprecated) for knockback. Use `LinearVelocity`, `VectorForce` or `ApplyImpulse`.
- Knockback set only on the server for player characters.
- No immunity after hard CC, so a group of players can lock someone forever.
- Hitstun the same on hit and block.
- Stun applied before checking parry/block/i-frames.
- Checking a chain's frame data from M1 1 and forgetting the starter. Decay counts the starter, so a chain sized for a raw string drops in the most common route.

## Checklist
- [ ] `StunUntil` deadlines with `max` merge; client reads them for input lock and WalkSpeed.
- [ ] Separate hitstun, blockstun and hard-stun values per move.
- [ ] Knockback sent to the owning client plus a server fallback; NPCs applied directly.
- [ ] Stun decay (every landed hit counts), combo cap, get-up i-frames and post-CC immunity.
- [ ] Every M1 chain passes `MoveRegistry.validate` (true combo after one starter hit).
- [ ] Knockback compliance logged.

## Sources
- LihFolk V2: Server-Authoritative Freeze and Stun Timestamps; Combat Systems Architecture (knockback, freeze immunity); Genre Playbook - Battlegrounds and Arena Fighters (network ownership and knockback)
- [Roblox docs: Network ownership](https://create.roblox.com/docs/physics/network-ownership)
- [Roblox docs: BasePart:SetNetworkOwner](https://create.roblox.com/docs/reference/engine/classes/BasePart#SetNetworkOwner)
- [Roblox docs: LinearVelocity](https://create.roblox.com/docs/reference/engine/classes/LinearVelocity)
- [Dustloop: Using Frame Data](https://dustloop.com/w/Using_Frame_Data)
- [Critical Points: Understanding Framedata](https://critpoints.net/2016/11/29/understanding-framedata-combos-traps-and-turns/)
- [YouTube: ArTheDev - Don't Build Your Combat System Until You Watch This](https://www.youtube.com/watch?v=Aoc9HkGHu_8) (stun-lock prevention)

Related: [[Block Parry and Posture]] · [[Ragdoll on R6]] · [[Hit-Stop and Impact Frames]] · [[Combat Systems MOC]]

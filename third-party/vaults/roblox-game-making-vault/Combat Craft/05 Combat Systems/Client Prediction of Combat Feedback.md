---
tags: [combat, networking, prediction, reconciliation, rollback, hit-feedback, vfx, luau]
source_confidence: medium (pattern from the LihFolk field note, measured there in a shipped game; Gambetta/Overwatch for the general model; code written for this note and not run)
updated: 2026-11-05
---
# Client Prediction of Combat Feedback

> [!tldr]
> - **Predict what is yours and cosmetic. Confirm what touches another player's state.** Your swing, trail, whoosh, cooldown UI and stamina spend are predicted. The impact *flash, spark, sound and hit-stop* on your own screen are predicted at the contact frame. Damage numbers, health, stun, knockback, ragdoll and death wait for the server.
> - **Every action carries a sequence number.** The server answers `(seq, outcome)`. The client keeps a pending list and rolls back exactly the action that failed.
> - **Rollback on Roblox is presentation-only.** You can't resimulate other players, so "roll back" means: cut the animation, refund the predicted cost, play a small "clank/whiff" overlay. Keep predicted effects small enough that a rejection reads as a graze, not a lie.
> - **Suppress the server echo per target** for about 0.35 s so the attacker doesn't see each impact twice. If the server hits a target the client missed, play it late. That is correct.
> - **Measure the misprediction rate.** More than about 1 in 10 predicted hits rejected means client and server disagree on shapes or timings. Fix the shared data, not the rollback.

Canonical name: `Attack` is `Intent` verb Attack (`seq` second), `HitClaim` stays, `HitResult` is a record in the batched `CombatEvents`; see [[Combat Network Protocol]].

Revised 2026-11-05: the 0.06 s cap on predicted hit-stop is intended, and the note now explains it against the ladder in [[Hit-Stop and Impact Frames]]. Light M1s (0–40 ms) predict their full stop. Mediums (60–90 ms) and heavies (90–150 ms) predict only the first 60 ms on the attacker's screen. The victim and onlookers play the full value from the confirmed hit. Outcome stops (parry, guard break) are never predicted. See section 1a.

Labels: **[LihFolk measured]** field-tested in the LihFolk reference project · **[Rule of thumb]** · **[Unverified]**.

## 1. Predict / confirm / roll back

| Effect | Predict on attacker client? | Confirmed by | On rejection |
|---|---|---|---|
| Own swing animation, whoosh, trail | **Yes**, on input | — | Stun/death snaps it via state; otherwise let it finish |
| Cooldown UI, stamina/ether spend | **Yes**, with seq | Server `(seq, accepted, value)` | Refund, clear the cooldown ring |
| Impact flash and highlight on target | **Yes**, at the client contact frame | Hit result | Nothing; it already faded (keep ≤ 0.1 s) |
| Impact sound, small spark, camera kick | **Yes** | Hit result | Nothing; keep them small |
| Hit-stop on own animation | **Yes**, capped at 0.06 s (section 1a) | — (the full ladder value plays on the victim and onlookers from the confirmed hit) | Nothing (the server doesn't pause) |
| Big impact VFX, impact frame, screen flash | **No**: wait for confirm | Hit result | — |
| Damage number, health bar | **No** | Hit result | — |
| Target flinch / hit reaction animation | **No**: the victim's client plays it from the server's stun | Stun attribute | — |
| Knockback / launch of the target | **Never** (you don't own them) | Server → victim owner | — |
| Parry clank / block spark (attacker side) | **No**: the outcome decides | Outcome in hit result | Play the correct one late |
| Own dash / roll movement | **Yes** (you own your character) | Server validates distance | Rubber-band only if flagged |
| Kill, knock, carry, grip | **Never** | Server | — |

Rule from LihFolk: anything embarrassing for 200 ms if wrong is presentation and can be predicted. Anything that changes game state waits. **[LihFolk measured]** Moving the impact feel to the attacker's client fixed the "hits land at the end of the animation" complaint without touching the damage model.

### 1a. Why predicted hit-stop is capped at 0.06 s
The ladder in [[Hit-Stop and Impact Frames]] runs 0–40 ms for light M1s, 60–90 ms for mediums and enders, 90–150 ms for heavies, parries and crits, and 150 ms+ for kills. The cap is deliberate:
- **A rejected stop must read as a graze.** A 60 ms freeze followed by a clank looks like a near miss. A 150 ms freeze on a hit that was really parried is a lie the attacker definitely saw, and heavies are the moves that get parried most.
- **Light hits are not cut at all.** 0–40 ms is under the cap, and 60 ms is the bottom of the medium row, so only mediums above 60 ms and heavies lose anything on the attacker's own screen.
- **No second stop on confirm.** The confirm usually arrives after the predicted stop and its catch-up have finished (round trip > 60 ms). A second freeze then would read as a stutter, not weight. On heavies, the attacker's weight on confirm comes from the confirmed big impact VFX, impact frame and sub, which wait for the server anyway (table above). `HitStop.apply` also ignores a call while a stop is running, so you can't extend one that way.
- **Everyone else gets the full value.** Victim and onlooker clients pause both characters for the move's full ladder value when the confirmed hit arrives. That is the recommended approach in [[Hit-Stop and Impact Frames]].
- **Outcome stops are never predicted.** The 120–180 ms parry, perfect-parry and guard-break stops follow the server outcome ([[Special Moment Feedback Tiers]]).

## 2. How a predicted hit flows

```
Attacker client                         Server                          Victim / others
input -> anim (seq=41)  --Attack(41)-->  accept swing record 41
contact marker -> local box query
  targets {B}: flash B, sound, hitstop
                       --Hit(41,{B})-->  validate (rewind, reach, angle,
                                          swing 41 alive) -> applyHit
                  <--Result(41,B,"Hit",dmg)--   ---- stun/VFX hint ---->  B reacts
echo for B within 0.35 s? -> show number only
```

Outcome codes the server sends back: `Hit`, `Blocked`, `Parried`, `Dodged` (i-frames), `Rejected` (validation failed). The attacker client plays a **correction overlay** only when the outcome differs from what it predicted (spark → clank for `Parried`).

## 3. Strict Luau sketch: attacker-side prediction (UNTESTED)

```lua
--!strict
-- StarterPlayerScripts/Combat/HitPrediction.luau  (UNTESTED sketch, not run in Studio)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local AttackRemote = Remotes:WaitForChild("Attack") :: RemoteEvent
local HitClaimRemote = Remotes:WaitForChild("HitClaim") :: RemoteEvent
local ResultRemote = Remotes:WaitForChild("HitResult") :: RemoteEvent

export type Outcome = "Hit" | "Blocked" | "Parried" | "Dodged" | "Rejected"

export type Feedback = {
	flash: (target: Model) -> (),
	hitStop: (seconds: number) -> (),
	correction: (target: Model, outcome: Outcome) -> (), -- clank / whiff overlay
	damageNumber: (target: Model, amount: number) -> (),
	cancelSwing: (seq: number) -> (),                    -- fade the animation, refund the cost UI
}

type Pending = { seq: number, moveId: string, sentAt: number, predicted: { [Model]: number } }

local ECHO_WINDOW = 0.35 -- s; covers a slow round trip
local PREDICTED_STOP_CAP = 0.06 -- s; light hits fully, the start of medium/heavy stops (section 1a)
local PENDING_TIMEOUT = 1.5

local HitPrediction = {}

local localPlayer = Players.LocalPlayer
local nextSeq = 0
local pending: { [number]: Pending } = {}
local feedback: Feedback? = nil
local stats = { predicted = 0, rejected = 0 }

function HitPrediction.init(fb: Feedback)
	feedback = fb
end

-- Call on input, after local state checks pass. Returns the seq for the animation code.
function HitPrediction.startSwing(moveId: string): number
	nextSeq += 1
	pending[nextSeq] = { seq = nextSeq, moveId = moveId, sentAt = os.clock(), predicted = {} }
	AttackRemote:FireServer(nextSeq, moveId)
	return nextSeq
end

-- Call from the client's contact marker with the targets from the SHARED hitbox module.
function HitPrediction.contact(seq: number, targets: { Model }, hitStop: number)
	local p = pending[seq]
	local fb = feedback
	if not p or not fb then return end
	local now = os.clock()
	local claimed: { Model } = {}
	for _, target in targets do
		if target == localPlayer.Character or p.predicted[target] then continue end
		p.predicted[target] = now
		fb.flash(target)
		table.insert(claimed, target)
		stats.predicted += 1
	end
	if #claimed > 0 then
		fb.hitStop(math.min(hitStop, PREDICTED_STOP_CAP)) -- no top-up on confirm; others play the full value
		HitClaimRemote:FireServer(seq, claimed)
	end
end

ResultRemote.OnClientEvent:Connect(function(seq: unknown, target: unknown, outcome: unknown, amount: unknown)
	local fb = feedback
	if not fb or typeof(seq) ~= "number" or typeof(outcome) ~= "string" then return end
	local p = pending[seq]
	if outcome == "Rejected" and target == nil then
		-- whole swing refused (stunned, cooldown, rate): undo the presentation once
		if p then fb.cancelSwing(seq); pending[seq] = nil end
		return
	end
	if typeof(target) ~= "Instance" or not target:IsA("Model") then return end
	local model = target :: Model
	local predictedAt = p and p.predicted[model]
	local fresh = predictedAt ~= nil and os.clock() - predictedAt <= ECHO_WINDOW
	local o = outcome :: Outcome
	if o == "Hit" then
		if not fresh then fb.flash(model) end -- server hit something we missed: play it late
		if typeof(amount) == "number" then fb.damageNumber(model, amount) end
	elseif predictedAt ~= nil then
		fb.correction(model, o) -- we showed a spark, the truth was block/parry/dodge/reject
		if o == "Rejected" then stats.rejected += 1 end
	end
	if p then p.predicted[model] = nil end
end)

-- Housekeeping: forget swings the server never answered (dropped by rate limit, death).
task.spawn(function()
	while true do
		task.wait(0.5)
		local now = os.clock()
		for seq, p in pending do
			if now - p.sentAt > PENDING_TIMEOUT then pending[seq] = nil end
		end
	end
end)

function HitPrediction.rejectionRate(): number
	return if stats.predicted > 0 then stats.rejected / stats.predicted else 0
end

-- Reset on respawn so a stale pending list doesn't leak into the new life.
localPlayer.CharacterAdded:Connect(function()
	table.clear(pending)
end)

return HitPrediction
```

Server side (outline): the `Attack` handler validates and creates the swing record keyed by `(player, seq)`, rejecting `seq` that isn't greater than the last one. `HitClaim` runs the validation in [[Server Validation and Lag Compensation]] per target and answers each target with `HitResult:FireClient(attacker, seq, target, outcome, damage)`. If the swing itself is refused, it sends `(seq, nil, "Rejected")`. Broadcast the confirmed impact VFX to everyone **except** the attacker ([[Client-side VFX Replication Pattern]]).

## 4. When the server says no

| Case | What the player sees | Do |
|---|---|---|
| Swing refused before the contact frame | Animation fades in about 0.1 s, cost refunded | `cancelSwing`; no error text |
| Hit refused after a predicted flash | A flash with no number | Nothing; the missing number tells the story |
| Predicted hit was parried | Spark, then clank and attacker stagger (server stun) | `correction` overlay; the stun attribute drives the stagger |
| Server hit a target the client missed | Late flash and number | Correct; don't suppress |
| Attacker was stunned mid-swing on the server | Stun animation cuts the swing | State machine handles it ([[Combat State Machine]]) |

Overwatch's approach is the same idea at a higher level: predict locally, and when the server disagrees, return to the authoritative state and replay. Their movement is deterministic, so corrections are invisible. Ours aren't, which is why we predict only cosmetics. **[Edgegap summary of GDC 2017]**

## Common mistakes
- Predicting damage numbers or health bars. A number that turns into "blocked" erodes trust.
- Echo suppression keyed per swing instead of per target, so multi-target sweeps double-flash.
- Big screen-flash or impact-frame VFX predicted. A rejected one is a lie the player definitely saw.
- Client and server using different hitbox shapes or contact times. Share one module and one `MoveData`.
- Never clearing pending swings after respawn.
- Letting the client tell the server "play this VFX for others". The server decides what follows a confirmed hit.

## Checklist
- [ ] Swing, trail and whoosh start on input; small impact feedback at the client contact frame.
- [ ] Seq numbers on every predicted action; server rejects non-increasing seq.
- [ ] Per-target echo window (about 0.35 s).
- [ ] Outcome codes in results; correction overlay for block/parry/dodge.
- [ ] Numbers, health, stun and knockback only from the server.
- [ ] Rejection rate logged per move; investigate above about 10 %.
- [ ] Tested at 0, 150 and 300 ms simulated lag with two clients.

## Sources
- LihFolk Vault V2: Client Hit Prediction for Melee Feedback (field note, measured); Client Prediction and Reconciliation for Combat (seq numbers, rejection UX)
- [Gabriel Gambetta: Client-side prediction and server reconciliation](https://www.gabrielgambetta.com/client-side-prediction-server-reconciliation.html)
- [Edgegap: Overwatch netcode deep dive (summary of Tim Ford, GDC 2017)](https://edgegap.com/blog/game-backend-deep-dive-overwatch-2016-netcode-architecture-rollback)
- [Infil: rollback netcode explained, part 4](https://words.infil.net/w02-netcode-p4.html)
- [DevForum: How to handle responsiveness in a combat system with high ping (Jan 2026)](https://devforum.roblox.com/t/how-to-handle-responsiveness-in-a-combat-system-with-high-ping/4257883)

Related: [[Network Feel and Latency Budgets]] · [[Replicating VFX and Sounds]] · [[Hit-Stop and Impact Frames]] · [[Combat Systems MOC]]

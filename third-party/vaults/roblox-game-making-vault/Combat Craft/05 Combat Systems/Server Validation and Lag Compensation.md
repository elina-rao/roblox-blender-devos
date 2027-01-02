---
tags: [combat, networking, latency, lag-compensation, validation, server-authority]
source_confidence: high
updated: 2026-11-04
---
# Server Validation and Lag Compensation

> [!tldr]
> - Three screens disagree: the attacker's, the victim's and the server's. Choose a hit model per move and accept its trade-off.
> - For PvP melee, use **client-detected, server-validated with rewind**. The server keeps about 1 s of position history per character and checks the claimed target where the attacker plausibly saw them, with the **rewind capped at about 250 ms**.
> - **Rewind the target only.** Use the attacker's current server position plus a small slack.
> - Estimate latency on the server with `Player:GetNetworkPing()`, which returns round-trip seconds, and halve it for one way. **Never trust client timestamps.**
> - For defensive actions (parry, dodge), **favour the defender**: start the window when the server receives the input, and give it a small grace period. Don't rewind defensive timings.
> - Log the distances you reject before you tighten tolerances.

## Why it's hard

The attacker sees the victim where the victim was roughly (victim ping/2 + server tick + attacker ping/2 + interpolation buffer) ago. At typical ping that adds up to 100–300 ms. At walk speed 16 that is 1.6–5 studs of disagreement, and much more during dashes (60–80 studs/s). A DevForum poster measured about 2 studs of drift at WalkSpeed 16, even in Studio.

## Hit-decision models

| Model | Attacker feels | Defender feels | Security | Use |
|---|---|---|---|---|
| Server detects at server positions | Late, whiffs on visible hits | Fair | Strong | AoE, ultimates, NPC attacks |
| Server detects with velocity prediction | Better | Can be hit "after dodging" | Strong | Server-owned lunges |
| Client detects, server validates (distance, angle, rate) | Great | Hit "around corners" sometimes | Only as good as the validation | Most PvP melee |
| Client detects, server validates with rewind | Great | Mostly fair | Good | Recommended for PvP M1/heavy |

MuchachoHitbox's author found that velocity prediction alone did not make server hitboxes feel accurate during fast lunges, and suggested client-side combat with safety checks instead.

## Validation steps (in order, all cheap)

1. **Rate limit** the remote (token bucket). Drop excess requests silently and log them.
2. **Types:** `typeof` checks, NaN (`x ~= x`), finite numbers, instance ancestry (`target:IsDescendantOf(workspace)`), and a model with a Humanoid.
3. **Swing record exists:** the server must have accepted a `StartAttack` for this move (sequence id) within its active window plus latency, not yet expired, and not cancelled by a stun or feint (action token).
4. **Target count** ≤ `move.maxTargets`; each target is hit at most once per swing.
5. **Attacker state** is still valid at hit time (not stunned, not dead).
6. **Reach:** distance from the attacker's **current server root** to the target's **rewound** position, under `move.reach + bodyRadius + slack`.
7. **Angle:** the target is within the move's cone relative to the attacker's facing (use the server's facing; allow ±20° slack for turning).
8. **Line of sight:** a ray between roots, excluding both characters, must not hit world geometry.
9. **Victim state** is resolved by the server: i-frames, parry, block ([[Block Parry and Posture]]).

## Position history with rewind (untested)

```lua
--!strict
-- ServerScriptService/Combat/Rewind.luau  (UNTESTED sketch)
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local RATE = 30           -- samples/s
local KEEP = 1.0          -- seconds of history
local SIZE = math.ceil(RATE * KEEP)
local MAX_REWIND = 0.25   -- s, hard cap
local INTERP = 0.1        -- s, client interpolation guess (tunable; Roblox does not document it)

type Ring = { t: { number }, p: { Vector3 }, head: number, count: number }
local rings: { [Model]: Ring } = {}

local Rewind = {}

function Rewind.track(model: Model)
	rings[model] = { t = table.create(SIZE, 0), p = table.create(SIZE, Vector3.zero), head = 0, count = 0 }
	model.Destroying:Connect(function() rings[model] = nil end)
end

local acc = 0
RunService.Heartbeat:Connect(function(dt: number)
	acc += dt
	if acc < 1 / RATE then return end
	acc = 0
	local now = Workspace:GetServerTimeNow()
	for model, ring in rings do
		local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root then
			ring.head = ring.head % SIZE + 1
			ring.t[ring.head] = now
			ring.p[ring.head] = root.Position
			ring.count = math.min(ring.count + 1, SIZE)
		end
	end
end)

function Rewind.positionAt(model: Model, at: number): Vector3?
	local ring = rings[model]
	if not ring or ring.count == 0 then return nil end
	local i = ring.head
	local newerT, newerP = ring.t[i], ring.p[i]
	if at >= newerT then return newerP end
	for _ = 2, ring.count do
		i = (i - 2) % SIZE + 1
		local t, p = ring.t[i], ring.p[i]
		if t <= at then
			-- teleport guard: do not interpolate across a jump of more than 20 studs
			if (newerP - p).Magnitude > 20 then return p end
			return p:Lerp(newerP, (at - t) / math.max(newerT - t, 1e-6))
		end
		newerT, newerP = t, p
	end
	return ring.p[i] -- oldest sample
end

-- How far back the attacker saw the world.
function Rewind.viewTime(attacker: Player): number
	local oneWay = attacker:GetNetworkPing() / 2 -- GetNetworkPing is round trip, in seconds
	local back = math.clamp(oneWay + INTERP, 0, MAX_REWIND)
	return Workspace:GetServerTimeNow() - back
end

return Rewind
```

## Verifying a claimed hit (untested)

```lua
--!strict
local Rewind = require(script.Parent.Rewind)

local SLACK = 2.5 -- studs; start generous, log, then tighten

local function verifyHit(attacker: Player, attackerChar: Model, target: Model, reach: number, halfAngle: number): (boolean, string?)
	local aRoot = attackerChar:FindFirstChild("HumanoidRootPart") :: BasePart?
	local tRoot = target:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not aRoot or not tRoot then return false, "noroot" end
	local seenPos = Rewind.positionAt(target, Rewind.viewTime(attacker)) or tRoot.Position
	local offset = seenPos - aRoot.Position
	local flat = Vector3.new(offset.X, 0, offset.Z)
	local dist = flat.Magnitude
	if dist > reach + 1.5 + SLACK then return false, ("reach %.1f"):format(dist) end
	if math.abs(offset.Y) > 8 then return false, "height" end
	if dist > 2 then
		local look = aRoot.CFrame.LookVector * Vector3.new(1, 0, 1)
		local cosA = look.Unit:Dot(flat.Unit)
		if cosA < math.cos(math.rad(halfAngle + 20)) then return false, "angle" end
	end
	return true, nil
end
```

Log every rejection with its reason, move, distance and ping. Per player, count rejections over a sliding window. A few are normal lag. A steady stream is a reach exploit ([[Anti-Exploit for Combat]]).

## Server-detected hits at marker time

If the server detects hits itself, it waits until the hit time and queries then. The client fired the input about one-way-latency ago, so shorten the wait:

```lua
local function serverDelay(player: Player, hitTime: number): number
	local oneWay = math.clamp(player:GetNetworkPing() / 2, 0, 0.15)
	return math.max(0, hitTime - oneWay)
end
```

Query the box from the attacker's **server** root, and rewind the targets. The vault's reference project did exactly this and asserted in a test that `hitTime == the animation's Hit marker time` ([[Combat Animation Timing]]).

## Defensive timing (parry and dodge)

- When the parry input arrives, the server opens the window from receive time for `window + grace`. Grace is about 0.05–0.08 s and covers jitter.
- An attack that lands during the window is parried. Do **not** let the attacker's rewind decide a parry. The defender pressed the button on their own screen, so give them the benefit.
- Some games also accept a parry if the hit landed up to about 0.1 s **before** the parry arrived, provided the victim's client already showed the parry animation. That needs care and logging. Leave it off until playtests show "I parried and still got hit" complaints.

## Common mistakes
- Rewinding **both** attacker and target. That doubles the compensation and opens reach exploits.
- Trusting a client timestamp to choose the rewind time.
- No cap on rewind. A 600 ms player can then hit people long after they dodged.
- Interpolating across teleports, knockback snaps or respawns.
- `table.remove(buf, 1)` on large buffers every frame. Use a ring buffer.
- Tolerances tightened before you have logged real rejection distributions.

## Checklist
- [ ] Hit model chosen per move type.
- [ ] Ring-buffer history at 20–30 Hz, about 1 s, for every combatant (players and NPCs).
- [ ] Rewind = ping/2 + interp, capped at 0.25 s; target only.
- [ ] Reach, angle, height and LOS checks with logged rejections.
- [ ] Parry and dodge windows start at server receive time plus grace.
- [ ] Test with Studio's incoming replication lag setting and two clients.

## Sources
- [Roblox docs: Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing)
- [Roblox docs: Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow)
- LihFolk V2: Detecting Combat Exploits - Reach Rate and Aim; Hitboxes and Hit Detection; Genre Playbook - Battlegrounds and Arena Fighters
- [DevForum: Combat System with Rollback](https://devforum.roblox.com/t/combat-system-with-rollback/3685525)
- [DevForum: Hitbox Detection, Client or Server?](https://devforum.roblox.com/t/hitbox-detection-client-or-server/754529)
- [DevForum: Is this method of validating a hit valid?](https://devforum.roblox.com/t/is-this-method-of-validating-a-hit-valid-serverside-v-clientside-and-hitboxes/2642999)
- [DevForum: MuchachoHitbox (velocity prediction discussion)](https://devforum.roblox.com/t/muchachohitbox-an-easy-to-use-spatialquery-based-hitbox-system/3682320)
- [Valve: Source Multiplayer Networking (lag compensation)](https://developer.valvesoftware.com/wiki/Source_Multiplayer_Networking)

Related: [[Hitbox Design]] · [[Anti-Exploit for Combat]] · [[Combat Systems MOC]]

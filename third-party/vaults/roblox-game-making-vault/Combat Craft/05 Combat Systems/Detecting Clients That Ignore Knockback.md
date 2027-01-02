---
tags: [combat, anti-exploit, knockback, launcher, float, network-ownership, movement-validation, luau]
source_confidence: medium-low (approach from Roblox movement-validation principles via LihFolk, DevForum suggestions and our own launcher/knockback design; thresholds are rule of thumb to be tuned from logs; code untested)
updated: 2026-11-05
---
# Detecting Clients That Ignore Knockback

> [!tldr]
> - **You can't stop it, only notice and limit the payoff.** The victim's client owns its character, so a modified client can drop the `LinearVelocity` you told it to create. Body movers made on the client don't replicate, only the resulting motion does. Check **the replicated root motion** against **what the server commanded**.
> - **First make it worthless.** Game state follows the **server's** timeline, not the body. Stun, `AirStun` and juggle state run from server deadlines and the server's predicted curve, so a victim who "stays on the ground" is still in air-stun until the server's curve lands. Hits on that victim are validated against the **expected** position as well as the actual one.
> - **Compliance check:** after each knockback (start time `t0`, velocity `v`, duration `T`), wait `T + victimRTT + 0.2 s`, then compare the displacement the server saw with the expected displacement, after a wall cast. Flag when the achieved/expected ratio is **below about 0.35** with a clear path. For floats, compare root height with the curve at a few sample times (tolerance about 3 studs + ping slack).
> - **Respond in steps:** log (shadow mode) → score → server correction for flagged players (server `PivotTo` to the expected end point, or temporary server ownership during their knockbacks) → review/ban only on sustained patterns. Never act on one sample: lag spikes, walls, ledges and other knockbacks all cause honest misses.

Labels: **[Docs]** · **[LihFolk]** · **[Community]** · **[Rule of thumb]** · **[Unverified]**.

## 1. What an exploiter gains, and how to remove it

| Gain from ignoring knockback/float | Removal (design) |
|---|---|
| Stays in melee range after a "push away" and keeps hitting | Actions refused while `StunUntil > now` regardless of position ([[Stun Hitstun and Knockback]]) |
| Drops out of a juggle by standing on the ground | Juggle state and landing follow the **server curve** (launcher note: landing checked only when predicted vy < 0). Ground hits on an `AirStun` victim still count as air hits |
| Avoids wall-splat or ring-out | Wall/ring-out decided by the server from the expected trajectory plus a raycast, not by where the body ended |
| Attacker's follow-up whiffs because the victim isn't where expected | Validate follow-up hits against **both** the rewound actual position and the expected position, accept either ([[Server Validation and Lag Compensation]]) |
| Takes no fall/slam damage | Slam damage applied on the server's expected landing time |

Once these hold, ignoring knockback only changes visuals for the cheater. Detection is then about catching the same client's other cheats (it is rarely the only script they run).

## 2. The compliance check

**Timing.** The server fires `Knockback` at `t0`. The victim's client receives it about `RTT/2` later, applies it, and its new positions reach the server about another `RTT/2` later. Expect motion to **start** around `t0 + RTT` (plus a physics replication step) and evaluate after `t0 + T + RTT + 0.2 s`. **[Computed + Rule of thumb]**

**Expected displacement.** A `LinearVelocity` holding horizontal velocity `v` for `T` seconds moves the root about `|v_xz| · T`. Shorten it by a wall cast: `Workspace:Blockcast` or `Spherecast` from the start position along `v_xz` for that distance, excluding characters. If it hits, expected = hit distance − body radius. **[Docs: WorldRoot casts]**

**Achieved displacement.** Project the root's movement between `t0` and the evaluation time onto the commanded direction: `achieved = (pEnd − pStart):Dot(dir)`. Using the projection rather than the raw distance stops a cheater from "complying" by walking sideways.

**Verdict.**

| ratio = achieved / expected | Meaning | Signal |
|---|---|---|
| ≥ 0.6 | Complied (friction, slopes, collisions with players) | none |
| 0.35-0.6 | Ambiguous | log only |
| < 0.35 with expected ≥ 6 studs and no wall | Likely ignored | +2 suspicion |
| < 0 (moved toward the attacker) | Ignored and walked back | +3 |

Skip the check when: expected < 6 studs (too small to judge), another knockback/launch/grab/teleport started inside the window (the latest command wins), the victim died or ragdolled into server ownership, or the victim's ping is above about 0.4 s or spiking (log only). **[Rule of thumb]**

**Floats and launches.** Sample at `t0 + RTT + 0.15`, `+0.35` and `+0.55` s. Expected height above launch: `y = vy0·τ − ½·g·gScale·τ²` with `τ = sample − t0`, floored at 0 (ground). Flag if `actualY − launchY < expectedY − (3 + 16·RTT)` studs at two or more samples, **and** a server raycast down from the root shows ground within hip height (actually standing). Hitting a ceiling explains a shortfall, so cast upward too. **[Computed + Rule of thumb]**

Replicated root velocity (`AssemblyLinearVelocity` as the server sees it) is a useful second signal: a victim whose velocity never rises above walking speed during a 60 studs/s knockback didn't apply it. Don't rely on it alone, because it is a snapshot. **[Community suggestion, Unverified]**

## 3. Correction strategies (least to most intrusive)

| Strategy | How | Cost | Use for |
|---|---|---|---|
| **Shadow log** | Record ratio, ping, platform, move | None | First week of any new check (LihFolk: shadow-mode every new movement check) |
| **Design immunity** (section 1) | Server timeline decides | None | Always |
| **Hit acceptance on the expected position** | Follow-ups validate against the expected point too | Slight reach leniency vs that player | Players with any knockback flags |
| **Server snap** | Server `PivotTo` the root to the expected end point | The client may fight it briefly; repeated snaps are themselves a signal (LihFolk) | Flagged players, ratio < 0.35 twice in 60 s |
| **Temporary server ownership** | `root:SetNetworkOwner(nil)` for the knockback/float, then hand it back | Controls feel laggy for that player during the knockback; must always return ownership | Repeat offenders only; honest players never see it |
| **Review / ban** | Score threshold → review queue → `Players:BanAsync` | False-ban risk is severe in a permadeath game | Sustained patterns plus other signals |

Route every server-initiated move (snaps, grabs, respawns) through **one exemption helper** so your own movement checks don't flag them (LihFolk: every system that moved players needed the exemption). Whether a server `SetNetworkOwner(nil)` on a **player** character sticks reliably while welded or under movers is an open item in the open questions. Test it before you build the "temporary ownership" tier.

## 4. Strict Luau sketch: knockback compliance monitor (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/KnockbackCompliance.luau  (UNTESTED sketch, not run in Studio)
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

export type Signal = (player: Player, kind: string, weight: number, info: { [string]: any }) -> ()

type Pending = {
	id: number, start: Vector3, dir: Vector3, expected: number,
	evalAt: number, ping: number, kind: "push" | "float",
	vy0: number, gScale: number, t0: number, launchY: number,
	samples: { number }, -- server times at which to sample float height
	shortfalls: number,
}

local CFG = {
	MinExpected = 6,      -- studs; smaller pushes are not judged
	BodyRadius = 1.5,
	Ignored = 0.35,       -- ratio below this with a clear path = likely ignored
	Ambiguous = 0.6,
	MaxPing = 0.4,        -- s; above this, log only
	FloatBase = 3,        -- studs tolerance
	FloatPerRtt = 16,     -- studs per second of RTT
	HipRay = 3.6,         -- R6 root to floor plus margin
}

local GRAVITY = Workspace.Gravity
local pending: { [Player]: Pending } = {}
local nextId = 0
local signal: Signal = function() end
local castParams = RaycastParams.new()
castParams.FilterType = Enum.RaycastFilterType.Exclude

local KnockbackCompliance = {}

function KnockbackCompliance.setSignal(fn: Signal)
	signal = fn
end

local function rootOf(player: Player): BasePart?
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

local function clearDistance(from: Vector3, dir: Vector3, dist: number, ignore: { Instance }): number
	castParams.FilterDescendantsInstances = ignore
	local hit = Workspace:Spherecast(from, CFG.BodyRadius, dir * dist, castParams)
	return if hit then math.max(0, hit.Distance - CFG.BodyRadius) else dist
end

-- Call right after the server sends a push to the victim's client.
function KnockbackCompliance.onPush(player: Player, velocity: Vector3, duration: number)
	local root = rootOf(player)
	if not root then return end
	local flat = velocity * Vector3.new(1, 0, 1)
	if flat.Magnitude < 1e-3 then return end
	local dir = flat.Unit
	local ignore: { Instance } = {}
	for _, p in Players:GetPlayers() do
		if p.Character then table.insert(ignore, p.Character) end
	end
	local expected = clearDistance(root.Position, dir, flat.Magnitude * duration, ignore)
	local ping = math.clamp(player:GetNetworkPing(), 0, 1)
	local now = Workspace:GetServerTimeNow()
	nextId += 1
	pending[player] = { -- a newer command replaces an older one: only the latest is judged
		id = nextId, start = root.Position, dir = dir, expected = expected,
		evalAt = now + duration + ping + 0.2, ping = ping, kind = "push",
		vy0 = 0, gScale = 1, t0 = now, launchY = root.Position.Y, samples = {}, shortfalls = 0,
	}
end

-- Call when the server sends a launch/float curve (same numbers as the AirState payload).
function KnockbackCompliance.onFloat(player: Player, vy0: number, gScale: number, t0: number)
	local root = rootOf(player)
	if not root or vy0 <= 0 then return end
	local ping = math.clamp(player:GetNetworkPing(), 0, 1)
	nextId += 1
	local base = t0 + ping + 0.15
	pending[player] = {
		id = nextId, start = root.Position, dir = Vector3.yAxis, expected = 0,
		evalAt = base + 0.45, ping = ping, kind = "float",
		vy0 = vy0, gScale = gScale, t0 = t0, launchY = root.Position.Y,
		samples = { base, base + 0.2, base + 0.4 }, shortfalls = 0,
	}
end

-- Call when a grab, teleport, respawn or newer reaction makes the current check meaningless.
function KnockbackCompliance.cancel(player: Player)
	pending[player] = nil
end

local function standing(root: BasePart, char: Model): boolean
	castParams.FilterDescendantsInstances = { char }
	return Workspace:Raycast(root.Position, Vector3.new(0, -CFG.HipRay, 0), castParams) ~= nil
end

local function step()
	local now = Workspace:GetServerTimeNow()
	for player, p in pending do
		local root = rootOf(player)
		local char = player.Character
		if not root or not char then
			pending[player] = nil
			continue
		end
		if p.kind == "float" then
			while #p.samples > 0 and now >= p.samples[1] do
				local tau = (table.remove(p.samples, 1) :: number) - p.t0
				local expectedY = math.max(0, p.vy0 * tau - 0.5 * GRAVITY * p.gScale * tau * tau)
				local actualY = root.Position.Y - p.launchY
				local tol = CFG.FloatBase + CFG.FloatPerRtt * p.ping
				if actualY < expectedY - tol and standing(root, char) then
					p.shortfalls += 1
				end
			end
		end
		if now < p.evalAt then continue end
		pending[player] = nil
		local info: { [string]: any } = { ping = p.ping, kind = p.kind }
		if p.ping > CFG.MaxPing then
			info.note = "high ping, log only"
			signal(player, "knockback_unjudged", 0, info)
		elseif p.kind == "float" then
			info.shortfalls = p.shortfalls
			if p.shortfalls >= 2 then signal(player, "float_ignored", 2, info) end
		elseif p.expected >= CFG.MinExpected then
			local achieved = (root.Position - p.start):Dot(p.dir)
			local ratio = achieved / p.expected
			info.ratio, info.expected = ratio, p.expected
			if ratio < 0 then
				signal(player, "knockback_reversed", 3, info)
			elseif ratio < CFG.Ignored then
				signal(player, "knockback_ignored", 2, info)
			elseif ratio < CFG.Ambiguous then
				signal(player, "knockback_short", 0, info)
			end
		end
	end
end

local acc = 0
game:GetService("RunService").Heartbeat:Connect(function(dt: number)
	acc += dt
	if acc >= 0.05 then -- 20 Hz is plenty; positions replicate at about that rate
		acc = 0
		step()
	end
end)

Players.PlayerRemoving:Connect(function(player) pending[player] = nil end)

return KnockbackCompliance
```

Wire `signal` into the suspicion scorer in [[Anti-Exploit for Combat]] with decay. Start with weight-0 logging for a week, and look at the ratio distribution by ping and platform before enabling weights. Honest mobile players on 250 ms who often land near walls should sit well above 0.6.

## Common mistakes
- Comparing the end position immediately at `t0 + T`, forgetting that the server sees the motion a full round trip late.
- Raw distance instead of distance along the commanded direction.
- No wall cast: honest players knocked into a wall get flagged.
- Judging overlapping commands (combo hits re-push every 0.3 s). Judge only the latest command, and only once it has had time to play out.
- Kicking on the first flag. Lag spikes and ledges produce single misses.
- Letting the body's position decide juggle state, wall-splat or ring-out, so ignoring knockback actually pays.
- Server snapping honest players because the check ran during their own dash cancel. Cancel the check on evasive or roll-cancel.

## Checklist
- [ ] Juggle, stun, wall and slam outcomes follow the server timeline, not the victim's body.
- [ ] Follow-up hits accept the expected position as well as the rewound actual position.
- [ ] Compliance check with ping-shifted evaluation time, wall cast and projection.
- [ ] Float check at three samples with ping-scaled tolerance and a standing raycast.
- [ ] Every server-initiated move goes through one exemption helper; checks cancelled on grabs, teleports, dashes.
- [ ] Shadow mode first; weights only after reviewing distributions.
- [ ] Escalation tiers documented; temporary server ownership tested first (queue item).

## Sources
- LihFolk Vault V2: Detecting Movement Exploits - Speed Fly Noclip Teleport (tolerances, exemption helper, shadow mode, rubber-band as signal; quotes Roblox's movement-validation guidance: account for latency, average over time, leaky buckets, explicit exemptions); Server-Authoritative Freeze and Stun Timestamps
- DevForum: [Best way to design a PvP knockback system / exploiters](https://devforum.roblox.com/t/the-best-way-to-design-a-pvp-knockback-system-how-to-deal-with-exploiters/3768765) (flag players far from the expected knockback point) · [Should I handle knockback on the server or client?](https://devforum.roblox.com/t/should-i-handle-knockback-on-the-server-or-client/3738501) · [Server-Sided AntiCheat](https://devforum.roblox.com/t/server-sided-anticheat/2135105/16) (client body movers don't replicate; compare CFrame and velocity)
- Roblox docs: [WorldRoot (Spherecast, Raycast)](https://create.roblox.com/docs/reference/engine/classes/WorldRoot) · [BasePart:SetNetworkOwner](https://create.roblox.com/docs/reference/engine/classes/BasePart#SetNetworkOwner) · [Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing)

Related: [[Stun Hitstun and Knockback]] · [[Launchers and Air Combo System]] · [[Anti-Exploit for Combat]] · [[Combat Systems MOC]]

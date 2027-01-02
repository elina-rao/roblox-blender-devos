---
tags: [vfx, launcher, uppercut, downslam, air-combo, ground-bounce, wall-bounce, crater, shockwave, roblox, battlegrounds]
source_confidence: medium-low (structure built on this vault's crater, ring and trail notes; numbers rule of thumb unless marked; code not run)
updated: 2026-11-05
---
# Slam and Launch VFX

> [!tldr]
> - An air combo has **four VFX moments**, and they should escalate: **launch** (vertical burst, upward ring, dust at the feet), **air hits** (small, bright, no ground effects), **slam** (biggest: crater, dust ring, flying rocks, crack, shockwave) and **bounce / landing** (a small echo of the slam).
> - The launch effect points **up**: a vertical funnel ring around the victim, a column of speed lines and a short trail on the victim's body. A flat ground ring alone reads as "stomp", not "launch".
> - Air hits are **smaller than ground hits of the same tier**: no crater, no dust, and a slightly tighter flash. The sky has no ground to show weight, so contrast comes from the slam later.
> - Spawn slam ground effects at the **server-predicted impact point** (raycast down from the victim at slam time), fired when the victim's replicated body actually arrives (or at predicted time + small grace). Never at the attacker's feet.
> - A **wall bounce** reuses the crater module with the wall normal as "up". A **ground bounce** gets a smaller crater, a dust puff and a second, lower thud.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. The escalation ladder

| Moment | Layers | Size / life | Shake | Sound |
|---|---|---|---|---|
| Uppercut launch | Contact flash, vertical funnel ring (cone mesh pointing up), 6-10 speed-line cards moving up, dust puff at the attacker's feet, victim trail 0.2-0.4 s | Ring 6-10 studs tall, 0.25 s | Small upward kick for attacker | Whoosh up + punch layer |
| Air M1 | Flash, 1 small spark burst, tiny air ring on the punch axis | 60-80% of a ground M1 | Tiny or none | Lighter punch layer |
| Air finisher / spike | Flash, larger air ring angled along the spike direction, downward speed lines on the victim | Ground-heavy size | Medium | Heavy swing + crack |
| Slam impact | Crater ring (9-12 rocks), dust disc ring, 4-8 flying rocks, crack decal, 2-layer ground shockwave, impact frame optional | Crater radius 8-14, rocks 3-5 s then sink | Large within 30 studs | Lowest thud + crunch |
| Ground bounce | Small crater (5-6 rocks, radius 5), dust puff | 50% of slam | Small | Second thud, quieter |
| Wall bounce / splat | Wall crater on `hit.Normal`, chunk debris, cracks | Like slam | Large | Crunch + thud |
| OTG hit on a downed body | Dust puff, flash, no crater | Small | Small | Body thump |
| Landing from juggle (no slam) | Dust puff at the feet | Small | none | Soft land |

Crater numbers and pooling are in [[Ground Debris and Craters]]; ring construction in [[Shockwaves and Rings]]; trails in [[Dash and Movement Trails]].

## 2. Launch effect

- **Funnel ring:** a cone/funnel mesh with Neon or a ForceField material, base at the victim's feet, axis = world up (or tilted 10-20 degrees toward the launch direction). Pop to 30% size on frame 1, then ease out to full height over 0.2-0.3 s while transparency goes 0.2 to 1 ([[Shockwaves and Rings]]).
- **Speed lines:** thin stretched cards (`ParticleEmitter` with `Orientation = VelocityParallel`, `Speed` 60-100, `Lifetime` 0.1-0.2, `EmitCount` 8) on an attachment in the victim's root, emitting upward. They sell velocity better than the trail alone.
- **Victim trail:** enable a `Trail` between two attachments on the Torso for the rise (0.3 s window), then fade. Use the same trail for the slam fall so the arc is readable.
- **Feet dust:** a small disc dust ring at the attacker's feet, because the uppercut pushes off the ground. It ties the launch to the floor.
- **Timing:** everything spawns on the launch hit, **after** hit-stop ends for the trail and speed lines (they describe movement), but the flash plays **during** the stop ([[Hit-Stop and Impact Frames]]).

## 3. Slam effect

1. **Predict the floor point** on the server when the spike/slam hits: raycast straight down (or along the slam direction) from the victim root against the map. Send `(point, normal, tier, eta)` to all clients with the hit ([[Client-side VFX Replication Pattern]]).
2. On each client, schedule the impact at `eta`, but **trigger early** if the victim's replicated root gets within 2-3 studs of the point first, and **trigger late at most +0.15 s** if it hasn't arrived. Effects that fire before the body lands look like a mine went off.
3. Layer order on the impact frame: flash and impact frame (optional, heavies only) → crater pop (0.1 s) → dust disc ring → shockwave rings 1-2 frames apart → flying rocks → crack decal fade-in.
4. If the raycast missed (slam over a ledge), skip the ground layers and spawn only the air ring. The victim just falls.

Aligning to slopes and walls: build the crater's CFrame from the hit normal, as the existing crater module does. The look vector can be any vector perpendicular to the normal.

## 4. Bounce, wall and OTG effects

- **Ground bounce:** half-size crater, one dust ring, no flying rocks. The bounce is a promise of a follow-up, not a second climax.
- **Wall bounce:** crater rocks on the wall plane plus chunks falling with gravity. Server prediction with a `Blockcast` along the knockback path is in [[Throw Feel and Wall Impacts]].
- **OTG:** a short dust puff from under the body and a flash. Keep it small so OTG hits read as "extra", not as a new combo.

## 5. Client helper (untested)

```lua
--!strict
-- StarterPlayerScripts/Vfx/SlamImpact.luau  (UNTESTED sketch)
-- Waits for the victim body to reach the predicted floor point, then plays the slam layers once.
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local ARRIVE_DIST = 3      -- studs
local LATE_GRACE = 0.15    -- s after eta

export type SlamInfo = { point: Vector3, normal: Vector3, tier: number, eta: number }

local function playSlam(info: SlamInfo, victimRoot: BasePart?, spawnLayers: (Vector3, Vector3, number) -> ())
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function()
		local arrived = victimRoot ~= nil and victimRoot.Parent ~= nil
			and (victimRoot.Position - info.point).Magnitude <= ARRIVE_DIST
		if arrived or Workspace:GetServerTimeNow() >= info.eta + LATE_GRACE then
			conn:Disconnect()
			spawnLayers(info.point, info.normal, info.tier)
		end
	end)
end

return playSlam
```

`spawnLayers` is your crater + ring + rocks function from [[Ground Debris and Craters]] and [[Shockwaves and Rings]]. The `eta` is server time, so all clients agree on the latest moment.

## Common mistakes
- Slam crater spawned at the attacker's position or at the hit position in the air instead of on the floor under the victim.
- Ground effects that fire before the victim's body arrives on that client.
- Air hits with dust and debris (there is no ground to kick up).
- Launch effect that is a flat ring only, so it reads as a stomp.
- Every bounce and landing using the full slam crater, so the slam has no contrast and the crater budget is blown.
- Crater on a wall oriented to world up.

## Checklist
- [ ] Four moments designed: launch, air hits, slam, bounce/landing, escalating.
- [ ] Launch: funnel ring, upward speed lines, victim trail, feet dust.
- [ ] Slam: server-predicted floor point, client fires on arrival or eta + grace.
- [ ] Bounce, wall and OTG effects smaller than the slam.
- [ ] Ledge case (raycast miss) handled.
- [ ] Crater counts inside the budget in [[VFX Performance Budgets]].

## Sources
- Builds on [[Ground Debris and Craters]] (DevForum battlegrounds crater module numbers), [[Shockwaves and Rings]], [[Dash and Movement Trails]], [[Throw Feel and Wall Impacts]]
- [Roblox docs: ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter) · [Trail](https://create.roblox.com/docs/reference/engine/classes/Trail) · [WorldRoot raycasting](https://create.roblox.com/docs/reference/engine/classes/WorldRoot)
- [YouTube: TSB uppercut dash tutorial](https://www.youtube.com/watch?v=KICWkiluWSg) (launch and follow-up read in footage)
- LihFolk Vault V2: Replicating VFX - Server Validates, Clients Render

Related: [[Launchers and Air Combo System]] · [[Ground Slams Bounces and OTG]] · [[Air Combo Camera and Feel]] · [[Anime PvP VFX MOC]]

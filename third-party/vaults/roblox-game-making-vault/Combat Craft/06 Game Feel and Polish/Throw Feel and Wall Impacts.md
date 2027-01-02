---
tags: [game-feel, throw, grab, wall-splat, ground-slam, knockback, camera, roblox]
source_confidence: medium-low (feel numbers are rule of thumb, extended from the vault's knockback and hit-stop notes; API usage checked against the docs)
updated: 2026-11-05
---
# Throw Feel and Wall Impacts

> [!tldr]
> - A grab has **three feel beats**: the **catch** (small, sharp: the victim knows it's caught), the **hold** (rhythm of hits, each with its own small stop) and the **payoff** (release, travel, impact). The impact deserves the biggest feedback, not the release.
> - Throws feel good when travel is **predictable**: the same distance and arc every time, set by data, ending in a readable landing. Physics is for the flourish after the landing (ragdoll), not for the trip.
> - **Wall splat:** predict the throw path on the server at release with a `Blockcast`. If a wall is closer than the throw distance, stop the victim there, add a second hit-stop (60–100 ms), debris, shake and extra damage or stun. Walls make positioning matter.
> - **Ground slam:** the victim hits the floor at the authored slam frame, bounces 1–3 studs, and stays down for a knockdown. Dust ring, crater decal, low thud.
> - Give the victim's camera a **gentle** cinematic, never a long lock. Give the attacker's camera the drama. Both end before control returns.

## The three beats

| Beat | What sells it | Timing (rule of thumb) |
|---|---|---|
| Catch | Grip sound (cloth or flesh grab), tiny flash on contact, 30–50 ms hit-stop on both, short FOV pinch for the attacker | First frame of pre-hold |
| Hold | Each hit: 40–80 ms stop, small shake, sound; victim flinch keyed to contact | Every `Hit` marker |
| Release | Whoosh, attacker follow-through pose held 3–6 frames, trail on the victim | `Release` marker |
| Travel | Fast start, ease-out, slight lift; trail or dust streak; spin optional | 0.2–0.5 s |
| Impact | Biggest stop of the move (80–120 ms on walls), debris, thud, crater or wall crack decal, shake scaled by distance to camera | Collision |
| Aftermath | Knockdown or ragdoll; get-up i-frames | [[Ragdoll on R6]] |

Hit-stop happens on **clients only** ([[Hit-Stop and Impact Frames]]): pause both paired tracks with `AdjustSpeed(0)` for the stop, then catch up. Because the paired clips share a timeline, pause both together or contact breaks.

## Throw travel

The victim's client owns its root again after release ([[Grab System Architecture]]), so it runs the travel:
- Server sends `(velocity, duration, impactTime?, impactPoint?)`. The victim client applies a `LinearVelocity` (attachment in the root, `RelativeTo = World`, high `MaxForce`) and eases `VectorVelocity` each step: `v = v0 * (1 - t/d)^2`, as in [[Knockback Feel]].
- Keep **throw distances** on a short table so players learn routes: light toss 8–15 studs, standard throw 20–30, ultimate or wall-carry throw 35–60.
- Lift: 15–25% of horizontal speed for a skidding throw, 40–60% for an arc. Arcs read better for long throws; low skids feel heavier.
- Third parties see the victim's flight after its latency. Spawn trails and dust from the **victim's replicated position** on each client, not from a server prediction, so the effects stay on the body.

## Wall splat (server-predicted)

Don't wait for the victim's client to report a collision (it can lie, and it's late). At release, the server predicts:

```lua
--!strict
-- Inside release(), server side. UNTESTED sketch.
local Workspace = game:GetService("Workspace")

local function predictWall(victimRoot: BasePart, dir: Vector3, distance: number, ignore: { Instance }): (RaycastResult?, number)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore -- both characters, debris folders
	local flat = dir * Vector3.new(1, 0, 1)
	if flat.Magnitude < 1e-3 then return nil, 0 end
	-- Body-sized box swept along the throw direction at chest height.
	local hit = Workspace:Blockcast(victimRoot.CFrame, Vector3.new(2, 4, 1), flat.Unit * distance, params)
	if not hit then return nil, 0 end
	return hit, hit.Distance
end
```

- If `hit` exists and `hit.Normal` is mostly horizontal (`math.abs(hit.Normal.Y) < 0.5`), it's a wall: time to impact ≈ wall distance ÷ average speed of your ease curve. Send `impactTime` and the impact point to the victim's client, which stops the mover at that time, and to all clients for effects.
- At impact time, the server applies the wall bonus (extra damage, longer stun or a "wall stun" state that allows one follow-up), so the outcome doesn't depend on the victim's client.
- Validate later: if the victim's root is far from the predicted impact point 0.3 s after impact time, log it ([[Anti-Exploit for Combat]]).
- **Wall bounce** (optional): after the splat, a small velocity back along `hit.Normal` (5–10 studs) so the victim drops in front of the wall, catchable for a follow-up.
- Knockback with no wall: nothing special; it ends in a ground skid or a ragdoll.

Wall impact feedback: 80–120 ms stop, wall crack or crater decal at the hit point aligned to `hit.Normal`, chunks spawned on clients (JJS-style block debris: [[Jujutsu Shenanigans Combat Breakdown]]), strong shake within 30 studs, low thump plus a crunch layer ([[Combat Sound Design]]).

## Ground slam
- The slam's contact is in the paired clip (the victim's body hits the floor at the `Impact` marker). Release right after it with the victim root reconciled to the floor point (raycast down from the authored end position).
- Bounce: a small upward velocity on the victim's client (1–3 studs of lift), then knockdown or ragdoll.
- Effects: dust ring, crater decal, rocks around the impact (TSB's downslam is the genre reference: [[The Strongest Battlegrounds Combat Breakdown]]), shake, the lowest thud in the sound kit.
- If the floor is missing (ledge), the slam becomes a fall: skip the bounce and let the knockdown play out.

## Camera during grabs

| Who | What | Rules |
|---|---|---|
| Attacker | Optional cinematic: offset, slight FOV change, or a scripted path authored in Moon or Styl, played relative to the attacker root | Under 2 s for normal grabs; skip it if the move is spammable; always end at the default camera before control returns |
| Victim | Small zoom-out or keep the default; a short shake on each hit | Don't take the camera for long; the victim already lost control of the body |
| Bystanders | Nothing beyond shake falloff | Never move another player's camera for someone else's move |

A tutorial converts Moon camera keys into CFrames relative to the attacker's root and tweens `Camera.CFrame` with `CameraType = Scriptable`; Styl exports camera tracks into its module ([[Styl Camera Tracks and Shake]]). Either way, store the camera path **relative to the attacker root**, so it works anywhere. See [[Combat Camera]].

## Common mistakes
- Biggest hit-stop on the release instead of the impact.
- Physics-only throws: distance changes with ping and device, so combos after a throw are unreliable.
- Wall collisions detected by the victim's client: late, and exploitable.
- Pausing only one paired track for hit-stop: the hand leaves the victim's collar.
- Long victim camera locks: players feel the game took control twice.
- Crater decals oriented to world up on walls.

## Checklist
- [ ] Catch, hold and impact beats each have sound, flash and a sized hit-stop; impact is the largest.
- [ ] Throw distances from a short data table; ease-out curve on the victim client.
- [ ] Server predicts walls with a `Blockcast`, applies the wall bonus at impact time, logs mismatches.
- [ ] Ground slams reconcile to the floor and bounce; ledges handled.
- [ ] Camera paths stored relative to the attacker root; victim camera kept gentle.

## Sources
- Vault notes this builds on: [[Knockback Feel]], [[Hit-Stop and Impact Frames]], [[Camera Shake]], [[Combat Camera]]
- [Roblox docs: WorldRoot (Blockcast, Spherecast)](https://create.roblox.com/docs/reference/engine/classes/WorldRoot)
- [Roblox docs: LinearVelocity](https://create.roblox.com/docs/reference/engine/classes/LinearVelocity)
- [YouTube: How to make a grab skill with a cutscene](https://www.youtube.com/watch?v=YeCvlQcNhsI) (Moon camera keys to attacker-relative CFrames, tweened scriptable camera)
- [YouTube: How to make a Grab Ability from The Strongest Battlegrounds](https://www.youtube.com/watch?v=jnZWGkMuDxg) (beginner version: timed sounds with `task.wait`, a LinearVelocity launch on release; shows what to improve)
- LihFolk Vault V2: Grabs, Carries and Throws - Moving Players Safely (throws computed on the server, applied by the victim's client)

Related: [[Grab System Architecture]] · [[Paired Grab Animations]] · [[Grab Escapes Techs and Edge Cases]] · [[Screen Effects]] · [[Game Feel MOC]]

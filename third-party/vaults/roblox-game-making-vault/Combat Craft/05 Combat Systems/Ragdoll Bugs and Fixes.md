---
tags: [combat, ragdoll, r6, bugs, debugging, physics, network-ownership, humanoid, flinging, triage]
source_confidence: medium-low (causes from Roblox docs and the LihFolk vault; many fixes are DevForum anecdotes from single threads; label on each row)
updated: 2026-11-05
---
# Ragdoll Bugs and Fixes

> [!tldr]
> - Most ragdoll bugs fall into **five families**: (1) **the Humanoid fights the physics** (wrong state, state set on the wrong machine), (2) **collision setup** (limbs not colliding, neighbours colliding, root propping), (3) **leftover forces** (movers, momentum, overlap pushes), (4) **ownership and replication** (owner switch, missed toggles, streaming), (5) **lifecycle races** (death, respawn or leaving mid-ragdoll, recovery order).
> - **Flinging** almost always means one of: overlapping parts colliding (HumanoidRootPart or neighbouring limbs), a mover still active, unclamped momentum carry, or an ownership hop mid-fall.
> - **Limbs through the floor:** R6 limbs don't collide by default. Turn `CanCollide` on while ragdolled, check the collision group still collides with the map, and give thin arena floors thicker invisible slabs.
> - **Stuck ragdolls:** `GettingUp` disabled and never re-enabled, a toggle the owner missed, or death or respawn landing during the ragdoll. Fix with one deadline (`RagdollUntil`), a sequence counter, and a **respawn watchdog** that forces everything back for the first seconds.
> - Debug with **two clients plus latency**, the constraint visualiser, and `Humanoid.StateChanged` logs on the owner. Ownership bugs only show to *other* players.

Labels: **[Docs]** · **[LihFolk]** · **[DevForum]** (often one thread) · **[Rule of thumb]** · **[Unverified]**.

Setup this note assumes: [[Ragdoll on R6]] (flow) and [[R6 Ragdoll Joint Limits and Setup]] (limits, collisions, recovery code).

## 1. Flinging and exploding bodies

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Body launches upward the moment the ragdoll starts | HumanoidRootPart still colliding and overlapping the Torso volume | `root.CanCollide = false` during the ragdoll; `NoCollisionConstraint` HRP–limbs | LihFolk, Quenty |
| Body jitters, then explodes | Neighbouring limbs colliding at the joints | NoCollide Leg–Leg and Head–Arms; limbs in a group that doesn't collide with itself | LihFolk, Quenty |
| Socket snaps a limb across the body | An attachment in the wrong place (pivot off the limb, or wrong part) | Turn on the constraint visualiser; check that each pair coincides in the rest pose | DevForum ("constraint snapping to an attachment in the air") |
| Flies off in a direction after a hit | A knockback `LinearVelocity`/`BodyVelocity` still enabled | Disable every mover when the ragdoll starts; movers made once and toggled, never left from a `Debris` timer | LihFolk, [[NPC Knockback Juggles and Ragdoll]] |
| Limbs whip violently at low FPS | `ApplyJointVelocities` sampled over a long frame overshoots | Clamp per-limb speed (about 40 to 60 studs/s) after applying | LihFolk |
| Body spins wildly on landing | `Restitution` above 0, or `MaxFrictionTorque` 0 | `Restitution = 0`; raise friction until limbs settle in about 0.5 s | Docs + rule of thumb |
| Body floats or drifts slowly | Leftover mover, or the root's ownership flipping between machines | Disable movers; for NPCs re-assert `SetNetworkOwner(nil)` after the toggle | DevForum ("Ragdoll floats away"), LihFolk |
| Ragdoll launches people near it | Ragdoll limbs collide with live characters and depenetrate | `RagdollLimb` group not collidable with live characters | Rule of thumb |
| Big accessory makes the body tumble or pull sideways | Accessory handle mass or collision | Handles `Massless`, `CanCollide` off | LihFolk |
| R15 only: body hovers or flings | Humanoid `HipHeight` pushing off the ground | One DevForum fix set `HipHeight = 0` during the ragdoll. **R6 already uses 0**, so this doesn't apply to us | DevForum |
| Body jumps when the get-up starts | Motors re-enabled into an upright `GettingUp` from a tilted root | Snap the root upright over the torso with a ground ray, then play the matching-side clip at fade 0 | LihFolk, [[R6 Ragdoll Joint Limits and Setup]] |

## 2. Limbs through the floor

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Arms and legs sink into the floor; torso rests on it | R6 limbs have `CanCollide = false` by default | Set limbs' `CanCollide = true` while ragdolled, or weld small collider parts | DevForum, [[Ragdoll on R6]] |
| Entire body falls through the map | Limb group set not to collide with `Default` (or the map's group) | Check `CollisionGroupSetCollidable(RagdollLimb, <map group>, true)` | Rule of thumb |
| Limbs tunnel through thin floors on hard slams | Fast, thin limbs against a thin part | Thicker floors or invisible slabs under arenas; lower slam speed | LihFolk |
| Limbs phase through the floor only while some state is active | Reported: `PlatformStand` set together with `Physics` interferes | Use `Physics` alone for ragdolls; `PlatformStand` is for upright airborne knockback | DevForum (one thread) **[Unverified]** |
| Collision is on, but limbs still pass through | Something resets `CanCollide` (your own script, or the Humanoid in a non-Physics state) | Confirm the owner is actually in `Physics` (`GetState`), or use separate collider parts | LihFolk **[Unverified for R6]** |
| Head stuck in the floor on face-down landings | Neck cone too loose plus head collision | Tighten the neck (cone 20 to 30) | Rule of thumb |

## 3. Stuck ragdolls and stuck states

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Player never gets up | `GettingUp` disabled on the owner and never re-enabled; or the server tried `ChangeState(GettingUp)` on a client-owned character | Owner re-enables `GettingUp` before `ChangeState(GettingUp)`; the server only flips attributes | Docs, LihFolk |
| Player can walk while visually limp, or the reverse | Server-side `ChangeState` on a player character doesn't stick; the owner never switched | The state change runs on the owner (attribute → LocalScript) | Docs, LihFolk |
| Owner missed a fast on→off (a stun refreshed in the same frame) | Attribute set twice before replication; the client saw no change | Sequence counter (`RagdollSeq`) or a deadline (`RagdollUntil` in server time) the owner evaluates | Rule of thumb |
| Ragdoll survives into the next life | Death or respawn during the ragdoll; attribute or state left on a new character, or anchored root left | **Respawn watchdog** for the first ~4 s: unanchor the root, clear `PlatformStand`/`Sit`, force `Physics`/`FallingDown` to `GettingUp` | LihFolk (production project: "players get stuck on respawn") |
| NPC stands up mid-ragdoll | `GettingUp` still enabled on the server-owned Humanoid | `SetStateEnabled(GettingUp, false)` during the ragdoll (server) | LihFolk |
| Ragdoll never ends after an error | The exit lived in a `task.delay` that errored or was cancelled | One update loop checks `RagdollUntil` deadlines; a watchdog forces exit past a max (e.g. 5 s) | Rule of thumb |
| Body lies there after the owner leaves | Character destroyed, but server-side bookkeeping kept it | Clean up on `character.Destroying`; despawn corpses after 3 to 8 s | LihFolk |
| Using `Enum.HumanoidStateType.Ragdoll` gives odd recovery | That state is **deprecated** in the docs | Use `Physics` | Docs via LihFolk |

## 4. Network and ownership

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| "Works for me, others see a T-pose" | Steps run on the wrong machine (see the who-runs-what table) | Server builds and toggles joints; owner sets state, stops tracks and carries momentum | LihFolk |
| Owner sees a rigid pop before the get-up | Server re-enabled motors about half a round trip before the owner's clip | Owner starts locally as soon as it's told; server mirrors | LihFolk |
| NPC corpse hitches mid-fall | Automatic ownership hops to a nearby player | `SetNetworkOwner(nil)`, re-asserted after each toggle | Docs, LihFolk |
| Ragdolled player ends up somewhere impossible | The owner controls its own ragdoll position (exploit) | Validate the get-up position against start + max launch distance | LihFolk, [[Exploit Case Studies in Roblox Combat]] |
| Ragdoll pops when it comes back into view | StreamingEnabled: the body left a client's stream radius | Accept it for corpses; the owner always streams their own area | LihFolk |
| Server physics time climbs during long fights | Corpses never despawned; ragdolls colliding with each other | Despawn or anchor after 3 to 8 s; `RagdollLimb` not self-colliding; cap concurrent ragdolls | LihFolk, [[Combat Performance Budget at 20+ Players]] |

## 5. Animation and recovery

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Limbs twitch or fight during the ragdoll | Tracks still playing (locomotion or hit reactions) | Stop all tracks on entry; animation controller stands aside while `Ragdolled` | LihFolk |
| Hit reactions fire on a ragdolled body | Reaction code ignores the ragdoll flag | Skip flinch and reaction clips while `Ragdolled` ([[Procedural Flinch Layer]]) | LihFolk |
| Get-up flips through the floor | Face-up clip on a face-down body | Pick the clip by `Torso.CFrame.LookVector.Y` | LihFolk, [[Ragdoll and Get-up]] |
| Body spins 90° or 180° on the first get-up frame | Root yaw not aligned to where the head lies | Face the root along the head direction before playing; author clips head-forward | LihFolk |
| Get-up clip does nothing | Clip played before the motors were re-enabled | Re-enable motors first; owner waits for the attribute | [[Ragdoll and Get-up]] |
| Player dies on knock | `RequiresNeck` left true | False at spawn | Docs |
| Body falls apart on death | `BreakJointsOnDeath` left true | False at spawn | Docs |
| Capes and cosmetics stretch across the map after a recovery snap | The chain saw a large one-frame jump | Re-seed chains when the torso moves more than about 8 studs in one frame ([[Procedural Secondary Motion on R6]]) | Rule of thumb |

## 6. Debug procedure

1. **Reproduce in a two-client local server** (Test tab, Clients and Servers) with incoming replication lag set in Studio's network settings. Watch from the *other* client ([[Reproducing Combat Desyncs]]).
2. **Visualise:** turn on constraint details and the collision fidelity display. Check the cone directions on each joint in a still, rest-pose ragdoll (anchor the Torso for a moment).
3. **Log state on the owner:** `humanoid.StateChanged:Connect(function(old, new) print(old, new) end)`. A ragdoll should go `Physics` → `GettingUp` → `Running`, nothing else.
4. **Log ownership on the server:** `root:GetNetworkOwner()` at toggle time and 0.5 s later, for NPCs ([[Combat Debug Overlays]]).
5. **List leftover forces:** on entry, print every enabled `LinearVelocity`, `VectorForce`, `AlignPosition`, `AlignOrientation` and legacy `Body*` under the character.
6. **Stress:** 10 ragdolls at once, slopes, stairs, walls, a moving platform, death mid-ragdoll, respawn mid-ragdoll, leaving mid-ragdoll. Then the [[Combat QA Test Matrix]] rows for knockdowns.
7. File what you find under the ragdoll family in [[Combat Bug Taxonomy and Triage]].

## Common mistakes
- Fixing flinging with a big downward `BodyVelocity` on the root (a DevForum suggestion). It hides the overlap cause, can be exploited when bodies are carried, and is a deprecated mover.
- Testing alone in Play Solo: ownership and replication bugs don't show.
- Enabling `PlatformStand` and `Physics` together.
- Exit logic in `task.delay` with no watchdog.
- Disabling `RootJoint` to "free" the body: the camera detaches and the root slides away.
- Letting every ragdoll collide with every other ragdoll in team fights.

## Checklist
- [ ] HRP collision off and NoCollide pairs in place; limbs collide with the map.
- [ ] All movers disabled on entry; momentum carry clamped.
- [ ] `Restitution` 0; friction tuned.
- [ ] Owner-side state changes; `GettingUp` re-enabled on every exit path.
- [ ] `RagdollSeq` or `RagdollUntil`; one update loop; watchdog max duration.
- [ ] Respawn watchdog for the first ~4 s.
- [ ] NPC ownership re-asserted after each toggle.
- [ ] Get-up position validated; corpses despawned; concurrent ragdolls capped.
- [ ] Tested with two clients plus lag, on slopes, stairs and walls, and with death, respawn and leaving mid-ragdoll.

## Sources
- [Roblox docs: Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid) · [HumanoidStateType](https://create.roblox.com/docs/reference/engine/enums/HumanoidStateType) · [BallSocketConstraint](https://create.roblox.com/docs/reference/engine/classes/BallSocketConstraint) · [Network ownership](https://create.roblox.com/docs/physics/network-ownership) · [Collision filtering](https://create.roblox.com/docs/workspace/collisions)
- DevForum: [Ragdoll flying issue](https://devforum.roblox.com/t/ragdoll-flying-issue/432268) (no confirmed fix; suspected misplaced attachments; a downward BodyVelocity workaround) · [Ragdoll floats away](https://devforum.roblox.com/t/ragdoll-floats-away/1043662) (root ownership flipping) · [Ragdoll collision trouble](https://devforum.roblox.com/t/ragdoll-collision-trouble/2798973) (PlatformStand reported to interfere with the Physics state) · [Ragdoll system problem](https://devforum.roblox.com/t/ragdoll-system-problem/2304279) (resetting the root CFrame fixed one case) · [Ragdoll instantly kills player](https://devforum.roblox.com/t/ragdoll-instantly-kills-player/2892239) (RequiresNeck; R6 limbs don't collide) · [Limb collision issues with ragdoll](https://devforum.roblox.com/t/limb-collision-issues-with-ragdoll/3548075) · [Humanoid tripping after ragdoll](https://devforum.roblox.com/t/humanoid-tripping-upon-getting-up-from-ragdoll-even-with-tripfix-code-solution/3891736)
- Quenty NevermoreEngine `ragdoll` package (R6 no-collide pairs, limits)
- LihFolk Vault V2: Ragdolls and Physics-Based Animation (common mistakes table, testing list, respawn watchdog); Snippets - Ragdoll (production mistakes, nuances); Debugging Physics and Network Ownership

Related: [[Ragdoll on R6]] · [[R6 Ragdoll Joint Limits and Setup]] · [[NPC Knockback Juggles and Ragdoll]] · [[Combat Bug Taxonomy and Triage]] · [[Combat Systems MOC]]

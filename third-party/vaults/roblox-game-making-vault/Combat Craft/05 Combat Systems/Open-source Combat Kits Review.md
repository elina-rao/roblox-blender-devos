---
tags: [combat, open-source, libraries, hitbox, frameworks, review]
source_confidence: medium
updated: 2026-11-04
---
# Open-source Combat Kits Review

> [!tldr]
> - **Hitbox libraries:** ShapecastHitbox (successor to RaycastHitboxV4, attachment-driven ray/block/sphere casts per frame), MuchachoHitbox (spatial-query boxes, velocity prediction), HitboxClass (OOP spatial-query hitboxes with client-side support), ClientCast (client-side raycast hitboxes). All of them detect. **None of them validate for you.**
> - **Frameworks:** WCS (roblox-ts, usable from Luau) handles skills, status effects, movesets and replication, but has **no hit detection**.
> - Tutorials and free kits mostly get the **feel** right (animations, M1 counters, markers) and the **authority** wrong (`Touched` damage, client-sent damage, client cooldowns, global debounces).
> - Use a library for detection if it saves time. Write your own state machine, validation and damage pipeline.

## Hitbox libraries

| Library | Method | Strengths | Weaknesses / gotchas | Verdict |
|---|---|---|---|---|
| **RaycastHitboxV4** (Swordphin) | Raycasts between `DmgPoint` attachment positions each frame | Matches blade arcs; widely used; Rojo-compliant | **Deprecated**, superseded by ShapecastHitbox; first-hit misses reported on new enemies | Don't start new projects on it |
| **ShapecastHitbox** (Swordphin) | Ray/Blockcast/Spherecast per attachment, previous → current frame | Chainable API (`HitStart`, `HitStop`, `OnHit`, `OnUpdate`, `OnStopped`), typed, resolution control, bones and mesh deformation supported, better with many hitboxes | Misses targets the ray **starts inside**; stationary hitboxes don't work; wide weapons need many attachments; `OnHit` fires per cast, so you dedupe | Good for weapons on the **client** with server sanity checks (the author's own advice) |
| **MuchachoHitbox** (SushiMaster) | Spatial-query box (OverlapParams), detection modes (constant, hit-once, hit-parts), `Touched`/`TouchEnded`-style events, velocity prediction | Very easy; box follows a part or CFrame | Not type-checked in early versions; velocity prediction still lags when the attacker turns fast (author admits it); the author argued client hitboxes "double latency" (they don't if you predict feedback locally) | Fine for prototypes and server AoE |
| **HitboxClass** | OOP spatial-query hitboxes, client-side support | Typed; client-side mode | Still needs your validation | Reasonable middle ground |
| **ClientCast** | Client-side raycast hitboxes, server receives results | Designed for client detection | Same trust problem as any client detection | Pair with rewind validation |

## Frameworks

| Framework | What it gives | What it lacks | Notes |
|---|---|---|---|
| **WCS** (roblox-ts) | `Character` wrapper, Skills (incl. holdable with `SetMaxHoldTime`), StatusEffects (`.new(Character)`, `:Start()`, `:End()`), movesets, server lifecycle hooks (`OnConstructServer`, `OnStartServer`, `OnEndServer`), cooldown helpers (`ExtendCooldown`, `CancelCooldown`, `GetStartTimestamp`) | Hit detection, damage pipeline, posture/parry rules | Docs are considered hard to follow by some users; good if you're already on roblox-ts |
| **ArTheDev's framework** (YouTube) | State manager, animation handler, server hitboxes, knockback, block, perfect block, evasive; modular weapon modules | Hit timing noted by hand in seconds (no marker test); not a maintained package | A good architecture reference for beginners |
| **Paid kits** (BuiltByBit "CombatSystemV4" and similar) | Fast start | Unknown security; often client-trusting | Audit before use |

## Tutorials: what they get right and wrong

| Source | Right | Wrong / dated |
|---|---|---|
| Ludius, "How To Script Hitboxes Properly" | Spatial queries (`GetPartBoundsInBox`), hitbox at the animation's `Hit` marker, dedupe characters | **Client detects and sends damage through a RemoteFunction**. Any exploiter can deal any damage to anyone |
| Ludius, "How To Make an M1 System" | Named, ordered M1 animations; combo counter and reset; input separated from mechanics | Combo state lives in a LocalScript only |
| Verity, "Parry System in Under 10 Minutes" | Shows the parry concept: a short server-side flag checked before damage | `Touched` sword damage; one server debounce shared by every player; a 0.5 s window with no whiff penalty |
| ArTheDev, "The Combat System Tutorial Everyone's Been Waiting For" | Server hitboxes, state checks before actions, combo reset 1.5 s, evasive with i-frames, modular | Hit time hard-coded from the editor timeline; server-only hit detection without rewind will feel late at high ping |
| DevForum, "The Basics of Combat Games: Hitboxes" | Explains magnitude/box/raycast trade-offs; early hitbox data sent before the windup to save a round trip | Calls the API "GetPartsInBox" (it's `GetPartBoundsInBox`); latency on server checks left open |
| DevForum, "Combat System with Rollback" | Rewinds only the target, ignores client timestamps, confirmed-hit message with VFX id | Hard to tune; still needs robust anti-spam |
| Open Source "Simple Combat System" (2023) | Block, stun, R6 ragdoll credit | Author discontinued it and discourages building on it; had a 360° block bug |

## How to adopt a hitbox library safely
1. Run it on the **attacker's client** for feel (weapons) or on the **server** for AoE.
2. On a client hit, send `HitClaim(swingSeq, targetModel)`, never damage.
3. On the server, validate with the swing record, maxTargets, rewound reach, angle and LOS ([[Server Validation and Lag Compensation]]).
4. Resolve with your own `applyHit` ([[Block Parry and Posture]]).
5. Dedupe per target per swing on both sides.

## Common mistakes
- Treating a library's `OnHit` as "apply damage".
- Mixing two hitbox libraries with different dedupe semantics.
- Vendoring an old, deprecated version (RaycastHitboxV4) into a new game.
- Paid kits shipped without reading the server code.

## Checklist
- [ ] Library chosen per use (weapon arcs versus boxes versus AoE).
- [ ] Library output treated as a claim; validation is yours.
- [ ] Version pinned via Wally/pesde or vendored with a licence check.
- [ ] Debug visualisation off in production.

## Sources
- [DevForum: ShapecastHitbox](https://devforum.roblox.com/t/shapecasthitbox-for-all-your-melee-needs/3624241)
- [DevForum: Raycast Hitbox 4.01](https://devforum.roblox.com/t/raycast-hitbox-401-for-all-your-melee-needs/374482)
- [GitHub: Swordphin/raycastHitboxRbxl](https://github.com/Swordphin/raycastHitboxRbxl)
- [DevForum: MuchachoHitbox](https://devforum.roblox.com/t/muchachohitbox-an-easy-to-use-spatialquery-based-hitbox-system/3682320)
- [YouTube: SushiMaster - MuchachoHitbox Update (velocity prediction)](https://www.youtube.com/watch?v=2LNv2KcQ4bU)
- [DevForum: HitboxClass v2.0](https://devforum.roblox.com/t/hitboxclass-v20-a-powerful-oop-based-hitbox-module/3929512)
- [DevForum: ClientCast](https://devforum.roblox.com/t/clientcast-a-client-based-idiosyncratic-hitbox-system/895217)
- [DevForum: WCS - A combat system framework](https://devforum.roblox.com/t/25-wcs-a-combat-system-framework/2843521)
- [YouTube: Ludius - How To Script Hitboxes Properly](https://www.youtube.com/watch?v=gmz904QpfxU)
- [YouTube: Ludius - How To Make an M1 System](https://www.youtube.com/watch?v=8sdPq9mDLfE)
- [YouTube: Verity - Parry System in Under 10 Minutes](https://www.youtube.com/watch?v=H3YLqg_s5dU)
- [YouTube: ArTheDev - The Combat System Tutorial Everyone's Been Waiting For](https://www.youtube.com/watch?v=Pi8rQ9gGTKE)
- [DevForum: The Basics of Combat Games: Hitboxes](https://devforum.roblox.com/t/the-basics-of-combat-games-hitboxes/3002930)
- [DevForum: Combat System with Rollback](https://devforum.roblox.com/t/combat-system-with-rollback/3685525)
- [DevForum: Open Source Simple Combat System](https://devforum.roblox.com/t/open-source-simple-combat-system-with-blocking-and-stun/2484521)

Related: [[Hitbox Design]] · [[Anti-Exploit for Combat]] · [[Combat Systems MOC]]

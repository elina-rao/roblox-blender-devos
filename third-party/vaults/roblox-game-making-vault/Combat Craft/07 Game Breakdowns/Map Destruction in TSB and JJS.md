---
tags: [breakdown, destruction, tsb, jjs, crater, wall-break, voxel, battlegrounds]
source_confidence: low-medium (no developer write-ups exist; game behaviour is observed or community-reported and labelled; implementation guesses are marked Unverified; module facts from DevForum threads)
updated: 2026-11-05
---
# Map Destruction in TSB and JJS

> [!tldr]
> - **TSB** (The Strongest Battlegrounds): destruction is mostly **dressing**. Slams leave tilted rock rings and cracked decals that sink away after a few seconds, and heavy knockback throws bodies into the arena's buildings and trees with big dust and debris. The arena layout stays the same through a fight **[Observed; earlier vault breakdown]**.
> - **JJS** (Jujutsu Shenanigans): destruction is part of the **identity**. Big moves shred the box-built city and ground into **grey and black cube chunks** that scatter and pile up, the battlefield visibly changes for a while, and a guide notes that the damage can open new escape routes **[Observed; Twinfinite guide]**.
> - The JJS look is **voxel splitting of box parts**. DevForum developers name JJS as the target when building VoxBreaker-style and Shatterbox-style modules, and Shatterbox ships a "JJS M1 recreation" effect. How JJS replicates it is not public; community posts call it custom replication **[DevForum; implementation Unverified]**.
> - Lesson for us: a Deepwoken-style mesh map suits **TSB-style dressing plus a few hero breakables**, not JJS-style voxel destruction. Voxel destruction needs a grid-of-boxes art style and a large engineering investment.

Labels: **[Observed]** (footage, earlier vault notes) · **[Reported]** (guides, forums) · **[Unverified]** (our inference).

## 1. Side by side

| Aspect | TSB | JJS |
|---|---|---|
| Map style | Plain grey arena with trees and buildings ([[The Strongest Battlegrounds Combat Breakdown]]) | Clean pastel city built from simple blocks ([[Jujutsu Shenanigans Combat Breakdown]]) |
| Ground slams | Rock ring crater + crack decal, sinks after a few seconds **[Observed]** | Cube chunks torn out and scattered; decals on big craters **[Observed]** |
| Wall impacts | Dust, debris and craters on the wall surface **[Observed]**; persistent holes not documented | Walls break into chunks; changes persist for a short time **[Reported, Twinfinite]** |
| Duration | Seconds | A short time, then regenerates **[Reported]**; exact timer unknown |
| Gameplay effect | Mostly none (readability, feel) | Can open escape routes **[Reported]** |
| Likely tech | Client-side rock modules of the kind DevForum "battlegrounds crater" resources copy **[Unverified]** | Voxel splitting with custom client replication **[Unverified]** |
| Camera | Shake and comic impacts | High overhead shots for big destruction radii ([[Cinematic Camera for Ultimates]]) **[Observed]** |

## 2. What the open-source clones teach about JJS-style destruction

The DevForum modules built to imitate it show the costs **[DevForum]**:
- **Part explosion.** VoxBreaker's author warns that big hitboxes with small voxels create huge part counts. Users cap voxels per blast, raise the minimum voxel size to a fixed 2×2×2-ish target, and stop voxels from re-voxelizing on every hit.
- **Replication is the hard part.** One user voxelizes and spawns debris on the client, then deletes the matching voxels on the server. Another hit a race where the server destroyed voxels before the client finished, and needed a short delay. Commenters say every replication method they tried lagged, and point at JJS's custom replication.
- **Shatterbox's answer:** clients copy the map, and both sides run the same destruction. Server destruction parts are not sent to existing clients (only late joiners get fresh parts). The pieces are computed mathematically before any part is created, then greedy-meshed. It has a `Reset` and a 60 s default smooth cleanup. Limits: static box maps only, no MeshPart targets, and part flashing on very laggy servers.

Inference **[Unverified]**: JJS-style destruction is almost certainly "every client runs the same deterministic voxel operation from a small message", with the server keeping the authoritative grid, which is the [[Destructible Environments Architecture]] seed-and-impact model applied to a voxel grid.

## 3. What to copy, what to skip

| Copy | From | How in your game |
|---|---|---|
| Ground-matched rock ring that sinks away | TSB | [[Ground Debris and Craters]] |
| Big dust and debris on wall impacts, no persistent change | TSB | [[Wall Breaks and Map Damage VFX]] "wall holds" row |
| A few breakables that change the fight for a short time | JJS (scaled down) | hero walls and pillars with regen timers ([[Map Restoration and Destruction Budgets]]) |
| Overhead camera for huge destruction | JJS | ultimates only |
| Simple map materials so debris reads | both | Deepwoken-style maps need a "combat zone" palette with readable ground |

Skip: full voxel destruction of the map (art style mismatch, engineering cost, bandwidth risk), and server physics debris (the JJS breakdown's own warning).

## 4. Open questions
- JJS's regeneration timer and whether it is per chunk or per area: no written source found.
- Whether TSB ever leaves persistent wall holes, and whether its trees and lamp posts break or only shake: no written source found (the community wiki was not reachable). Frame-step footage when video is available ([[Frame-Stepping Method for Combat Footage]]).
- Whether either game uses `GeometryService`. Both games predate the July 2026 Fragment API, so voxel splitting and pre-made pieces are the likely answer **[Unverified]**.

## Common mistakes
- Copying JJS destruction onto a mesh map: the voxel modules split box parts only.
- Copying the spectacle without the cleanup. Both games clear or regenerate debris; a long-lived server without that turns into rubble.
- Treating "the battlefield changes" as free. Every persistent change must be authoritative and restorable.

## Checklist
- [ ] Decided: TSB-style dressing plus hero breakables (recommended), or a voxel art direction with the full engineering plan.
- [ ] Cleanup and regeneration designed alongside the effect.
- [ ] Footage verification pending for the open questions.

## Sources
- [Twinfinite: JJS guide](https://twinfinite.net/?p=1087595) (attacks affect the environment for a short time, which can open escape routes; paraphrased)
- [DevForum: VoxBreaker](https://devforum.roblox.com/t/voxbreaker-an-oop-voxel-destruction-module/2935099) and [page 8 replies](https://devforum.roblox.com/t/voxbreaker-an-oop-voxel-destruction-module/2935099?page=8) (JJS replication requests, client-debris/server-delete pattern, voxel caps)
- [DevForum: Shatterbox](https://devforum.roblox.com/t/shatterbox-client-server-voxel-destruction-simple-and-optimized-release-6/3674163) (client-server model, "JJS M1 recreation" effect, Reset)
- [DevForum: Battlegrounds crater module](https://devforum.roblox.com/t/battlegrounds-crater-module/3370194)
- Earlier vault breakdowns: [[The Strongest Battlegrounds Combat Breakdown]], [[Jujutsu Shenanigans Combat Breakdown]]

Related: [[Game Breakdowns MOC]] · [[Reference Game Comparison]] · [[Destructible Environments Architecture]]

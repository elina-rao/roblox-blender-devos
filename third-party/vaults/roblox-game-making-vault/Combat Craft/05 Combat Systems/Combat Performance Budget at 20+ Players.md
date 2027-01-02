---
tags: [combat, performance, budgets, animation, vfx, audio, network, server, heartbeat, memory, mobile, thermal, roblox]
source_confidence: medium (hard limits from the Roblox docs and creator-docs reference; animation and network budgets from LihFolk measured notes; per-row budgets are rule of thumb and arithmetic for a 20-24 player server, to be replaced by your own profiling)
updated: 2026-11-05
---
# Combat Performance Budget at 20+ Players

> [!tldr]
> - **One table, five systems:** animation, VFX, audio, network and server, each with a per-character, per-client or per-server number and an owner. A new move must say which row it spends from. All values are **starting budgets for 20–24 players on a mid phone and a standard server**. Replace them with measured values ([[Combat Load Testing Plan]]).
> - **Hard limits [Docs]:** server heartbeat capped at 60 (16.67 ms frame); client capped at 60 fps by default; UnreliableRemoteEvent payloads over 1,000 bytes are dropped; about 500 client-to-server requests per second for each remote type; particle emitters run 400/s on desktop and **100/s on mobile**; 255 Highlights; server memory guidance is `6.25 GiB + 100 MiB × max players`, kept **below 50%** (about 8.2 GiB total and about 4.1 GiB used at 20 players).
> - **Fan-out is the 20-player killer.** Anything broadcast per action grows N × N on the server: 20 players × 3 combat events/s × 20 recipients = 1,200 messages/s. Batch to one message per frame per client, and send cosmetics only to clients within range.
> - **Tracks:** at most about 6 playing tracks per character in normal play, 8 at a peak. The engine warns at 256 tracks on one Animator, which in practice is a `LoadAnimation`-per-use leak. Leave `Animator.PreferLodEnabled` on for crowds.
> - **Phones throttle after 5–15 minutes.** Roblox can't read the thermal state, so the governor watches sustained frame time and drops the VFX tier. Test on a real mid phone for 15 minutes.

Revised 2026-11-05: Server Authority status made consistent with the vault (fully released 9 Jul 2026 per the DevForum announcement; the movement-validation docs page's "beta" line is stale), checked against Roblox sources as flagged by [[Build Roadmap - From Zero to First Playable Combat]].
Revised 2026-11-05: rewind history changed from 60 Hz × 0.5 s to 20–30 Hz × 1 s, matching [[Server Validation and Lag Compensation]].

Labels: **[Docs]** · **[LihFolk-M]** measured in the LihFolk reference project · **[Community]** DevForum · **[Rule of thumb]** · **[Computed]**.

## 1. The budget table

Scenario: 24-player server, about 8 players in one brawl, mid-range phone at 30–60 fps.

| System | Item | Budget | Basis |
|---|---|---|---|
| **Animation** | Playing tracks per character | ≤ 6 normal (core locomotion 1–2, stance 1, action 1, a fading action 1, flinch 1), ≤ 8 peak | **[Rule of thumb]**. Server authority (fully released 9 Jul 2026, opt-in) limits Animators to 8 actively playing tracks ([DevForum, 9 Jul 2026: "[Full Release] Ship Fair And Competitive Games with Server Authority"](https://devforum.roblox.com/t/full-release-ship-fair-and-competitive-games-with-server-authority/4727993); LihFolk agrees) |
| | Loaded tracks per character | One per clip, cached; kit + reactions ≈ 40–80 | `LoadAnimation` creates a new track every call **[Docs]**; warning at 256 per Animator (reported to count *playing* tracks) **[Community]** |
| | Evaluation | Engine Animator with `PreferLodEnabled` on for remote characters | Engine LOD by distance, screen size and frame budget **[Docs via LihFolk]** |
| | Lua-driven procedural layers (flinch, look-at) | ≤ 0.5 ms/frame on the client for all characters | Lua player measured at about 22 µs per rig per frame **[LihFolk-M]** |
| | Kit clip instances in ReplicatedStorage | ≤ 2,500 instances per kit folder | **[LihFolk-M]** project budget |
| **VFX** | Particles alive on one client | ≤ 1,500–2,000 (global cap, governor) | [[VFX Performance Budgets]] |
| | Per cast | M1 ≤ 40, skill ≤ 150–250, ult ≤ 600 (caster view) | [[VFX Performance Budgets]] |
| | Onlooker scale | 50% within 60 studs, 25% to 150 studs, decor culled beyond 150 (telegraphs never culled) | **[Rule of thumb]**, [[Client-side VFX Replication Pattern]] |
| | Large transparent pieces on screen | ≤ 3 per cast; transparent within 0.15 s | Overdraw is the phone killer **[Docs]** |
| | Highlights | 1 persistent per character, animated (≤ 24 in use) | 255 cap; the first costs up to about 1 ms of GPU on mobile **[Docs]** |
| | Shadow-casting VFX lights | 0 | **[Docs]** shadows are expensive |
| **Audio** | Live combat one-shots per client | ~24, priority stealing | [[Combat Mix and Priority]] |
| | Copies of one file | 2–3, choke the oldest | [[Combat Mix and Priority]] |
| | Engine audible cap | Unknown; DevForum reports dropouts around 50–65 playing sounds | **[Community, unverified]** |
| | Sounds beyond max roll-off | Not started | Distance gate |
| **Network S→C** | Combat remotes per client | ≤ 6 kbps steady, ≤ 10 kbps in a brawl | LihFolk worked budget (about 30 kbps total per player) |
| | Messages per client per second | ≤ 60 (one batched message per frame max) | **[Rule of thumb]** |
| | Unreliable payload | ≤ 900 bytes (margin under the 1,000 drop) | **[Docs]** |
| | Replicated attribute writes for combat state | Change-only, ≤ 10/s per character (`StunUntil`, `Posture`, state) | Per-frame attribute writes replicate every change **[LihFolk]** |
| **Network C→S** | Intents per client | ≤ 15/s typical, rate limit at 12–20/s | About 500/s per remote type, shared by all remotes of that type **[Docs]** |
| | Aim/look stream | Unreliable, ≤ 20 Hz, only while a skill aims | Stays far below the throttle |
| **Server** | Heartbeat | 60 Hz held; alarm < 55 sustained | **[Docs]** cap 60, Server Jobs → Heartbeat → Steps Per Sec |
| | Combat Lua per frame | ≤ 3 ms average, ≤ 6 ms at peak (of 16.67) | **[Rule of thumb]**; leaves room for physics, replication and GC |
| | Hitbox queries | ≤ 4 per frame average; each ≤ 0.1 ms; ≤ 0.5 ms per frame for all | **[Rule of thumb]**; query cost grows with parts in the region **[Community]** |
| | Rewind history | 20 roots × 20–30 Hz × 1 s ring buffer, preallocated | [[Server Validation and Lag Compensation]] |
| | Ragdolls simulating at once | ≤ 6; ragdoll ≤ 1–2 s, then get up | **[LihFolk]** playbook; [[Ragdoll on R6]] |
| | Debris parts alive | Per [[Map Restoration and Destruction Budgets]] | – |
| **Memory** | Server | < 50% of `6.25 GiB + 100 MiB × players` | **[Docs]** |
| | Client (phone) | Flat after warm-up over a 15-minute fight; crash rate < 2–3% | **[Docs]** Performance dashboard guidance |
| **Client frame** | Mid phone | 30 fps floor in a brawl (33.3 ms), steady rather than oscillating | **[Docs via LihFolk]**: steady 30 beats swinging between 60 and 25 |
| | PC | 60 fps in an 8-player brawl at quality 10 | **[Rule of thumb]** |

## 2. Worked arithmetic

**Fan-out of combat messages [Computed].** 24 players, 8 in one brawl at 2 M1/s each plus 0.3 skills/s. Each action makes about 1.5 messages (start hint plus hit result).
- Naive broadcast to all: 24 × (2.3 × 1.5) × 24 ≈ **1,990 msgs/s** server outbound, about 83 msgs/s per client.
- With range culling (cosmetics only to clients within 150 studs, about 10 clients) and outcomes only to the people involved: about 8 × 3.45 × 10 ≈ 276 msgs/s, about 28 per client in the brawl.
- With per-frame batching (one `FireClient` per client per frame, only when something happened): at most 60 per client, and usually far fewer.
- Bytes: about 28 hints/s × about 24 bytes ≈ 670 B/s ≈ **5.4 kbps**. Inside the 6 kbps row. Without culling, about 16 kbps.

**Server hit queries [Computed].** 24 players × (2 M1/s + 0.3 skills/s) ≈ 55 hit events/s. Multi-sample sweeps of 2–3 samples → about 140 queries/s ≈ **2.3 per frame**. At 0.1 ms each, about 0.25 ms per frame: fine. The risk is not the count but *cost per query*: a big AoE box in a debris-filled crater region touches hundreds of parts. Keep debris `CanQuery = false` and use `OverlapParams` with a character-only collision group.

**Animation [Computed].** 24 characters × 6 playing tracks = 144 tracks to evaluate on each client before LOD. The engine throttles far characters. Your own Lua layers must have their own distance LOD (full rate within 60 studs, every second frame to 150, off beyond) **[LihFolk-M schedule]**.

**Server memory [Docs, Computed].** 20 players: 6.25 GiB + 20 × 100 MiB ≈ 8.2 GiB → aim for under about 4.1 GiB. 30 players ≈ 9.18 GiB (the docs' own example) → under about 4.6 GiB.

## 3. Mobile thermal throttling

- Sustained load heats the phone, and the OS lowers clock speeds. The typical symptom is a fine frame rate for about 5 minutes, then a steady decline **[LihFolk]**. Android's ADPF guidance tells developers to scale quality gradually *before* severe throttling, and to test for 15 minutes or more. One case study showed a Pixel 6 falling from 60 to 32 fps at about 4 minutes without adaptation (Android Developers).
- Roblox exposes no thermal API to scripts. Use a **proxy**: a 10 s rolling median frame time. If it rises above the target for 20 s, drop the VFX tier by one ([[Graphics Quality and VFX Scaling]]). Never raise it back sooner than about 60 s (hysteresis).
- Don't burn GPU in menus or the lobby: pause background particles behind full-screen UI **[LihFolk]**.
- The tier drop affects decor only. Telegraphs, parry flashes and hit confirms are the same at every tier.

## 4. Who owns which row

| Row | Owner | Enforced by |
|---|---|---|
| Tracks per character | Animation | Track cache module; a dev warning when `#animator:GetPlayingAnimationTracks() > 8` |
| VFX per cast | VFX | Template cost attribute plus governor ([[VFX Performance Budgets]]) |
| Voices | Audio | Pooled player with priority ([[Combat Audio in Roblox - Sound vs Audio API]]) |
| Network | Combat systems | Instrumented remote layer, estimated kbps per remote ([[Combat Load Testing Plan]]) |
| Server ms | Combat systems | MicroProfiler labels plus heartbeat sampler ([[Profiling Combat with the MicroProfiler]]) |

## Common mistakes
- Budgets checked with 2 clients in Studio, then shipped to 24-player servers.
- `FireAllClients` for every hit, with no range culling or batching.
- `LoadAnimation` per swing: track leak, 256 warning, and `Animation` memory climbing.
- Writing combat attributes every Heartbeat (posture regen 0.1 per frame replicates 60×/s per character).
- Treating the frame-rate average as the metric; worst frame and 95th percentile matter for parries.
- A thermal-blind VFX tier: fine for 5 minutes on a phone, unplayable at 15.
- Spatial queries that include debris and map parts.
- Ragdolls that never end, piling physics cost in long fights.

## Checklist
- [ ] Table copied into the design doc with an owner for each row.
- [ ] Each new move lists its cost: tracks, particles, voices, messages, queries.
- [ ] Cosmetic broadcasts range-culled and batched per frame; outcomes only to the people involved.
- [ ] Track cache plus a dev warning above 8 playing tracks.
- [ ] Debris `CanQuery = false`; hit queries use a character-only filter.
- [ ] Server heartbeat holds 60 at 24 players (load test); combat Lua ≤ 3 ms average.
- [ ] Server memory < 50% of the docs formula; client memory flat over 15 minutes.
- [ ] Thermal-proxy governor; 15-minute phone soak passes at a steady 30+ fps.

## Sources
- Roblox docs: [Identify performance issues](https://create.roblox.com/docs/performance-optimization/identify) (heartbeat cap 60, Steps Per Sec, 16.67 ms, server memory formula, keep below 50%, crash rate 2–3%, data ping vs network ping, shortcuts) · [Improve performance](https://create.roblox.com/docs/performance-optimization/improve) · [UnreliableRemoteEvent](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent) · [Remote events](https://create.roblox.com/docs/scripting/events/remote) · [Particle emitters](https://create.roblox.com/docs/effects/particle-emitters) · [Highlighting](https://create.roblox.com/docs/effects/highlighting)
- DevForum: [AnimationTrack limit of 256](https://devforum.roblox.com/t/animationtrack-limit-of-256-tracks-for-one-animator-exceeded-new-animations-will-not-be-played/2971287) · [OverlapParams launch thread (query cost scaling)](https://devforum.roblox.com/t/introducing-overlapparams-new-spatial-query-api/1435720?page=3) · [How exactly are spatial queries checking parts?](https://devforum.roblox.com/t/how-exactly-are-spatial-queries-checking-parts/2975280) · [Sound behaviour with many playing sounds](https://devforum.roblox.com/t/how-do-i-prevent-this-weird-sound-behavior-when-there-are-a-lot-of-playing-sounds/927669)
- Android Developers: [Best practices for ADPF](https://developer.android.com/games/optimize/adpf/best-practices-adpf) · [Lineage W ADPF case study](https://developer.android.com/stories/games/lineagew-adpf)
- LihFolk Vault V2: Network Bandwidth Budgets and Measuring Them; Performance and Memory (animation); Animator Deep Dive; Mobile and Low-End Optimization; Developer Console and Stats; Genre Playbook - Battlegrounds and Arena Fighters

Related: [[Network Feel and Latency Budgets]] · [[Hitbox Design]] · [[Profiling Combat with the MicroProfiler]] · [[Combat Load Testing Plan]] · [[Combat Systems MOC]]

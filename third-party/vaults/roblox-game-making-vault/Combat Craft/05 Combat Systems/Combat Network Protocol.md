---
tags: [combat, networking, remotes, protocol, unreliable-remote, batching, buffer, sequence-numbers, server-time, bandwidth, attributes, anti-exploit, luau]
source_confidence: medium (Roblox remote facts re-checked against the creator-docs RemoteEvent.yaml, UnreliableRemoteEvent.yaml and "Remote events and callbacks" on 2026-11-05; byte sizes are estimates because Roblox does not publish its wire format; rates and budgets are rule of thumb; canonical names are a reconciliation decision made in this note; code untested)
updated: 2026-11-05
---
# Combat Network Protocol

> [!tldr]
> - This note lists **every combat remote** in one table. Use it when you wire remotes in [[Starter Combat Framework]]. The vault's sketches used about 30 different remote names for about 14 jobs, so each job now has one **canonical name**. Old names are listed as aliases (section 2).
> - **Client to server: 2 reliable remotes and 2 unreliable ones.** `Intent` is a RemoteEvent that carries one verb enum per action: Attack, Feint, Defend, Move, Grab, Tech, Escape, Burst, Stance, Ult, Grip, Heal. `HitClaim` is a RemoteEvent that names the targets of a predicted hit. `DIStream` and `AimStream` are UnreliableRemoteEvents. Every action carries a **`seq`**. Clients send intent, never outcomes.
> - **Server to client: 2 batched channels.** `CombatEvents` (RemoteEvent) carries outcomes: acks, hit results, knockback, juggle curve, moments, cinematic start, projectiles. `CombatFx` (UnreliableRemoteEvent) carries cosmetics: swing start, impact preset (its SFX bank comes with it), move FX, DI streak. Each channel sends **at most one `buffer` per client per flush**: every Heartbeat for `CombatEvents`, every second Heartbeat for `CombatFx`. Each message is stamped with server time, and cosmetics go only to clients in range.
> - **Docs facts (re-checked 2026-11-05):** unreliable payloads **over 1,000 bytes are dropped**. Unreliable messages are not resent and their order is not guaranteed. Encoding and compression make the size "difficult to verify" before firing, so keep under **900 bytes**. Both remote types allow about **500 client→server requests per second per client**, and each type shares that limit across all its remotes. Reliable messages arrive **in order, even across different RemoteEvent instances**. Unreliable messages have **no ordering relationship** with reliable ones.
> - **Bandwidth when all 24 players fight within range of each other:** about **1.4 KB/s per client of content** (11.5 kbps), or about 15 kbps with an assumed transport overhead. That is over the 10 kbps brawl row in [[Combat Performance Budget at 20+ Players]]. Two cuts bring it to about 10 kbps (section 8). With 8 of 24 in the brawl it is about 5 to 8.5 kbps. Unbatched and unculled, the same 24-player fight costs about 63 kbps per client.
> - **Fixed now:** stance, stun, meter and every other piece of state replicates as **server-written attributes**, not remotes (section 9). The old `CombatState` *remote* is renamed `CombatEvents`, so it no longer collides with the `CombatState` attribute.

Labels: **[Docs]** creator-docs, fetched 2026-11-05 · **[Vault]** defined in the linked note · **[Ours]** a decision made in this note · **[Est]** byte estimate (wire format unpublished) · **[Rule of thumb]** · **[Unverified]**.

## 1. Message map

```
Client                                   Server                                    Other clients
Intent(verb, seq, ...)  ───reliable───►  CombatRouter: dir → rate → argc →
HitClaim(seq, targets)  ───reliable───►    types/NaN → state → plausibility
DIStream(dir)           ──unreliable──►    → handler (pcall)
AimStream(seq16, dir)   ──unreliable──►
                                         resolvers write ATTRIBUTES (StunUntil, Posture, Stance, Meter...)
                                         NetBatch queues records per recipient
◄── CombatEvents(buffer) reliable, flushed every Heartbeat ─────────────────────► (participants + range)
◄── CombatFx(buffer)  unreliable, flushed every 2nd Heartbeat ─────────────────► (range-culled, caster skipped)
```

Everything lives in `ReplicatedStorage.Remotes`, and every remote is registered with the router from [[Remote Hardening for Combat]]. The [[Combat Moment Event Bus]] sketch created `CombatMoment` with `Instance.new` at the root of ReplicatedStorage. That message is now a record inside `CombatEvents` (section 2).

## 2. Canonical names, aliases and merges

| Canonical | Type, direction | Absorbs these names (note) | Why merged or renamed |
|---|---|---|---|
| `Intent` | RemoteEvent, C→S | `Attack`, `Defend`, `Move` ([[Remote Hardening for Combat]]); `Attack` ([[Client Prediction of Combat Feedback]]); `Action` ([[Combat Architecture Overview]]); `M1Request` ([[Styl Worked Example - 3-Hit R6 M1 Chain]]); `CombatIntent` ([[Cross-Device Combat Input Architecture]]); `Dash` ([[Dodge Dash and I-frames]]); `Move` ([[Slide Wall-run and Climb on Roblox]]); `GrabRequest` ([[Grab System Architecture]]); `TechRequest` ([[Grab Escapes Techs and Edge Cases]]); `GripRequest` ([[Carry Grip and Execute]]); `HealRequest` ([[Healing and Lifesteal in PvP]]); `FireProjectile` ([[Projectiles in Melee PvP]]); the unnamed activation remotes in [[Combo Breakers and Bursts]], [[Ultimate and Awakening Meters]], [[Designing a Combat Meter]] and [[Stance Systems Design]] | All of these are "player wants to act". One ordered remote shares one `seq` counter, one router entry and one ack path. Each verb keeps its own rate bucket |
| `HitClaim` | RemoteEvent, C→S | `Hit` ([[Remote Hardening for Combat]]); `HitClaim` ([[Client Prediction of Combat Feedback]]) | Kept separate: it has a different rate and must reference an open swing. Reliable order holds across instances, so it never overtakes its `Intent` **[Docs]** |
| `DIStream` | UnreliableRemoteEvent, C→S | `DIIntent` ([[Directional Influence and Knockback Escapes]]) | Renamed so it is not confused with `Intent` |
| `AimStream` | UnreliableRemoteEvent, C→S | Unnamed aim/look stream ([[Network Feel and Latency Budgets]], [[Combat Performance Budget at 20+ Players]]) | Named |
| `CombatEvents` | RemoteEvent, S→C, batched | `CombatState` (remote, [[Remote Hardening for Combat]]); `HitResult` ([[Client Prediction of Combat Feedback]]); `Knockback` ([[Stun Hitstun and Knockback]], [[Grab System Architecture]], [[One Combat Path for Players and NPCs]]); `AirState` ([[Launchers and Air Combo System]]); `Reaction` ([[One Combat Path for Players and NPCs]]); `CombatMoment` ([[Combat Moment Event Bus]]); `UltCinematic` ([[Multiplayer Cinematics and Fairness]]); `FxR` ([[Replicating VFX and Sounds]]); `VfxImportant` ([[Client-side VFX Replication Pattern]]); `CombatOutcome` ([[Combat Audio in Roblox - Sound vs Audio API]]); `VfxState` ([[Forge Recipe Book]]); `ProjectileEnded` ([[Projectiles in Melee PvP]]); `MapBreak` ([[Destructible Environments Architecture]]) | Each of these is an outcome that must arrive. Batching gives one message per client per frame instead of N × N separate fires ([[Combat Performance Budget at 20+ Players]]) |
| `CombatFx` | UnreliableRemoteEvent, S→C, batched | `CombatFx` ([[Remote Hardening for Combat]]); `FxU` ([[Replicating VFX and Sounds]]); `VfxCosmetic` ([[Client-side VFX Replication Pattern]]); `PlayVfx` ([[VFX Forge Emitting Effects in Game]], [[Forge Worked Example - Full Punch Impact]]); `VfxHint` ([[Elemental Reactions as Data]], [[Elemental Reaction VFX]]); `ImpactFx` ([[Combat Audio in Roblox - Sound vs Audio API]]); `MoveFx` ([[Slide Wall-run and Climb on Roblox]]); `ProjectileVisual` ([[Projectiles in Melee PvP]], used only for cosmetic projectiles) | Cosmetics where a loss doesn't matter. An impact preset id implies its SFX bank, so VFX and SFX for one impact travel as one record |
| `KillCamData` | RemoteEvent, S→C, unbatched | as in [[Spectating and Kill Cams]] | Sent once per death, about 14 KB, and must not stall the batch |
| `DebugDraw` | UnreliableRemoteEvent, S→C, batched | as in [[Combat Debug Overlays]] | Developers only. Kept separate so production can strip it |
| `DummyReadout` | RemoteEvent, S→C | as in [[Training Dummies for Combat Testing]] | Test places only |
| `SubmitCombatReport` | RemoteFunction, C→S | as in [[In-game Bug Reports with Combat Logs]] | `InvokeServer` is fine here. Never `InvokeClient` |
| `Settings`, `HostCommand`, `DevToggle`, `GuildAction`, `RankedQueue` | RemoteEvent, C→S | `Settings` ([[Remote Hardening for Combat]]); `HostCommand` ([[Custom Servers and Tournament Mode]]); the "toggle remote" ([[Developer-only Combat Tools and Permissions]]); the guild remote surface ([[Guild System Architecture]]); the "join remote" ([[Cross-Server Matchmaking on Roblox]]) | Outside combat. They never feed the suspicion score |
| *(honeypot)* | RemoteEvent | the decoy in [[Remote Hardening for Combat]] | Give it a plausible name. Any fire from a client counts as a certain detection |

**Other conflicts settled here [Ours]:**
- **Argument order.** `Attack` was `(moveId, seq, aim)` in Remote Hardening, `(seq, moveId)` in Client Prediction and `(moveId, seq)` in the Overview. Canonical: `Intent(verb, seq, ...)`, so `seq` is always the second argument.
- **Move id or slot.** Remote Hardening has the client send `moveId` and checks it against an allow-list. [[Stance Systems Design]] has the client send a **slot**. Canonical: the client sends a **slot** (`"M1"`, `"Heavy"`, `"Skill1"`…), and the server resolves `moveset[weapon][stance][slot]`. This is stricter, since the client can't even name a move it doesn't have. `M1Request(nextIndex)` let the client pick the chain index. The server now owns the index through the M1 pacing bank ([[M1 Combo System]]).
- **Dodge.** It appeared both as a `Defend` kind and as a separate `Dash(dirEnum)` remote. Canonical: `Defend` kind `Dodge` with a flat `Vector3` direction. The server snaps it to 8 directions if the kit uses enums.
- **Projectile spawn.** [[Replicating VFX and Sounds]] says reliable. [[Projectiles in Melee PvP]] sends the spawn unreliably. Canonical: a projectile that **can hit the receiver** spawns through `CombatEvents`, because a lost spawn would mean an invisible projectile that still hits. Purely cosmetic projectiles go through `CombatFx`. `FireProjectile(origin, dir)` took an origin from the client. The server now derives the origin from its own root plus the move's offset.
- **Rejections.** Remote Hardening says "drop failures silently". Client Prediction sends `Rejected`. Canonical: failures that suggest an exploit (types, argc, rate overflow, wrong direction) are **silent**. Honest refusals (stunned, on cooldown, no resource) get an `Ack` with code `Refused` and no detail. Unanswered swings expire on the client after 1.5 s.
- **Echo and age windows.** The echo window was 0.3 s in one note and 0.35 s in another. Use **0.35 s**, per target. The cosmetic age cutoff was 0.3 s in one note and 0.35 s in another. Use **0.3 s**.
- **Range radii.** Notes used 320, 250, 150 and 60 studs. Canonical: per-preset `maxDistance` from the VFX registry (default 150), times 1.25 on the server and capped at 320. Moments and cinematic onlookers use 60 studs. Outcomes go to participants and spectators, plus clients within 150 studs for parry, guard break, knock and kill. Onlookers get those through a `Moment` record, not a second copy.
- **`FireAllClients`.** The elemental `VfxHint`, `UltCinematic`, `MapBreak` and `ProjectileEnded` sketches broadcast to everyone. All of them now go through `NetBatch` with range culling. Clients outside the range get state from attributes (`BrokenUntil`, `CinematicUntil`).

## 3. Client → server messages

Byte estimates follow the LihFolk ranking convention **[Est]**: number 8, `Vector3` 12, `CFrame` about 24, `Instance` about 4, string length + 2, boolean 1, table 2 plus its contents. Validation runs after the router's direction, rate and argc checks. Order: types and NaN first, then state, then plausibility ([[Remote Hardening for Combat]]).

`Intent:FireServer(verb: number, seq: number, a1: any?, a2: any?)` is reliable and ordered. Remote bucket: 40/s, burst 25. Global budget across all remotes: 60/s, burst 40, then drop everything for 1 s and log once.

| Verb (id) | Args after `seq` | Bytes [Est] | Rate (bucket/burst) | Server validation (beyond types) | Defining note |
|---|---|---|---|---|---|
| `Attack` (1) | `slot: string` (≤ 16, allow-listed), `aim: Vector3` (unit ±0.5) | 32 | 12/s, burst 6; M1 cadence from the pacing bank | Alive, not stunned, grabbed or in a cinematic; slot resolves in the current stance; cooldown via `effectiveCooldown` with 0.95x tolerance; resource; opens the swing record keyed by `(player, seq)` | [[Remote Hardening for Combat]], [[Stance Systems Design]], [[M1 Combo System]] |
| `Feint` (2) | `swingSeq: number` | 24 | 4/s, burst 2 | The swing record is open; `now − moveStartedAt < hit − 0.25 s` on the server clock; startup ≥ 0.35 s; bumps the action token | [[Input Buffering Cancels and Feints]] |
| `Defend` (3) | `kind: number` (1 Parry, 2 BlockStart, 3 BlockEnd, 4 Dodge), `dir: Vector3?` (Dodge only, flattened) | 36 | 10/s, burst 5 | Parry window from **server receive time** plus ping grace; dodge stamina and charges; writes `ParryUntil`, `Blocking` or `IFrameUntil` and `DashUntil` | [[Block Parry and Posture]], [[Dodge Dash and I-frames]], [[Ping and Parry Fairness]] |
| `Move` (4) | `kind: number` (1 Slide, 2 SlideJump, 3 WallJump, 4 Climb) | 24 | 8/s, burst 4 | State and stamina; wall and ledge raycasts on the server; writes `LowUntil` for slides | [[Slide Wall-run and Climb on Roblox]] |
| `Grab` (5) | `slot: string` (no target) | 28 | 3/s, burst 2 **[Rule of thumb]** | The server picks the target; the victim is not in a session and `GrabImmuneUntil` has passed; double-grab clash rule within 0.1 s | [[Grab System Architecture]], [[Grab Escapes Techs and Edge Cases]] |
| `Tech` (6) | none | 16 | 6/s, burst 3; 2-3 press cooldown | `now ≤ TechUntil` (server time); the session exists; not a command grab. Also used for breakfalls in their window | [[Grab Escapes Techs and Edge Cases]], [[Techs Breakfalls and Ragdoll Cancels]] |
| `Escape` (7) | none | 16 | 15/s, burst 5; presses capped per second | Only counts while `GrabbedBy` is set; no suspicion from mashing | [[Grab Escapes Techs and Edge Cases]] |
| `Burst` (8) | none | 16 | 2/s, burst 1 | `BurstMeter` full; `NoBurstUntil` and `CinematicUntil` have passed; stunned or ragdolled as the kit requires | [[Combo Breakers and Bursts]] |
| `Stance` (9) | `to: string` (≤ 16) | 26 | 4/s, burst 2 | Stance exists for the weapon; switch cooldown; not mid-action | [[Stance Systems Design]] |
| `Ult` (10) | none | 16 | 2/s, burst 1 | Meter ready; not stunned, in a cinematic or grabbed; writes `MeterActiveUntil` or `AwakenedUntil` | [[Designing a Combat Meter]], [[Ultimate and Awakening Meters]] |
| `Grip` (11) | `kind: number?` (grip or carry, per the note) | 24 | 2/s, burst 2 | The server picks the nearest `Knocked` body within 6 studs in front that is not in a session | [[Carry Grip and Execute]] |
| `Heal` (12) | `slot: string` | 28 | 2/s, burst 2 | Out of hitstun; anti-heal; the cast is a server timer with an action token | [[Healing and Lifesteal in PvP]] |

Other client → server messages:

| Message | Payload | Bytes [Est] | Rate | Server validation | Defining note |
|---|---|---|---|---|---|
| `HitClaim` (RE) | `seq: number, targets: { Model }` (≤ the move's max targets, default 4) | 22 for one target | 20/s, burst 10; one claim per target per swing | The swing record for `seq` is open and inside its active window; each target is in the combatant registry; rewound reach, angle and line of sight with the rewind capped at 0.25 s; `CinematicUntil`, i-frames and block are resolved by the server | [[Server Validation and Lag Compensation]], [[Client Prediction of Combat Feedback]] |
| `DIStream` (URE) | `dir: Vector3` | 12 | Sent on change, on entering stun and every 0.25 s; ≤ 15/s; only while stunned, air-stunned or ragdolled | Finite, magnitude ≤ 1.01, Y flattened; store `{dir, t = GetServerTimeNow()}`; use it only if ≤ 0.5 s old | [[Directional Influence and Knockback Escapes]] |
| `AimStream` (URE) | `seq16: number, dir: Vector3` | 20 | ≤ 20 Hz, only while a skill aims; bucket 25/s | Finite unit vector; newest `seq16` wins (unordered) | [[Network Feel and Latency Budgets]] |
| `Settings` (RE) | small table, schema-checked | ≤ 200 | 2/s, burst 10 | Schema, counts and depth; **never feeds suspicion** | [[Remote Hardening for Combat]] |
| `SubmitCombatReport` (RF) | `{category, text, fps, device, errors}` | ≤ 60,000-byte body cap | 1 per 60 s per player; 6 per minute per server; queue cap 20 | Text length cap and filtering; the server attaches its own log ring | [[In-game Bug Reports with Combat Logs]] |
| `HostCommand` (RE) | `command: string, arg: any` | small | 5/s | Referee or host role; allow-listed commands; the router rejects intents while paused | [[Custom Servers and Tournament Mode]] |
| `DevToggle` (RE) | `tool: string, on: boolean` | small | 5/s | `DevRole` ≥ the tool's `minRole`; `live` flag; logged | [[Developer-only Combat Tools and Permissions]] |
| `GuildAction` (RE) | ids and enums only; the actor is always `player.UserId` | small | 1/s; 1 name submission per 30 s | Same-server invite rule; text filtering | [[Guild System Architecture]] |
| `RankedQueue` (RE) | `join: boolean` (no rating or region from the client) | small | 1 per 2 s | The server reads rating and region itself | [[Cross-Server Matchmaking on Roblox]] |

## 4. Server → client: the batching envelope

**One buffer per client per flush per channel.** The server queues records for each recipient during the frame. A Heartbeat handler flushes `CombatEvents` every frame (≤ 16.7 ms added) and `CombatFx` every second frame (≤ 33 ms added). Sending a `buffer` through a remote is supported, and the receiver gets a copy (LihFolk: Buffers and Binary Data). Use a plain table for v0 if you need to; that roughly doubles or triples the bytes.

```
Envelope (both channels)
  u8   version (high nibble) | channel (low nibble)
  u32  serverTimeMs mod 2^32       -- floor(GetServerTimeNow()*1000) at flush
  records...                       -- until end of buffer

Record header
  u8   kind
  u8   ageMs                       -- flush time − event time, clamped 0..255
```

Event time on the client: `nowMs = floor(GetServerTimeNow()*1000)`, `d = (nowMs − t32) mod 2^32` (subtract 2^32 if it is above 2^31), `eventMs = nowMs − d − ageMs`. Durations always travel as an offset from the event time, so the client can compute an absolute end, which [[Network Feel and Latency Budgets]] requires.

**Combatant slots [Ours].** Records name fighters by a `u8` slot, not an `Instance`. The server writes a `CombatSlot` attribute on every combatant model: players 1-63, NPCs 64-255, with a slot recycled only after 5 s. Clients map slot to model from that attribute. A slot whose model has not streamed in resolves to nil, and the client falls back to the position. Instance references would arrive as `nil` in that case anyway **[Docs: non-replicated instances arrive as nil]**.

### `CombatFx` records (unreliable, ≤ 900 bytes per message)

| Kind | Record | Bytes | Replaces | Recipients |
|---|---|---|---|---|
| 1 `SwingStart` | casterSlot u8, moveId u16 | 5 | "swing / cast started" hint | Within range, caster skipped |
| 2 `Impact` | presetId u16, attackerSlot u8, victimSlot u8, pos f32×3, dir i8×2 (yaw, pitch), seed u16 | 22 | hit spark VFX + `ImpactFx` SFX (the preset → bank map is in the registry) | Within the preset's range, excluding the attacker and victim (they get `HitResult` and `Outcome`) |
| 3 `Vfx` | presetId u16, casterSlot u8, pos f32×3, rot i16×3, seed u16 | 25 | `PlayVfx`, `VfxCosmetic` (preset at a CFrame: `presetId + CFrame + seed + server time`) | Within range, caster skipped if predicted |
| 4 `Sfx` | bankId u16, pos f32×3, variant u8 | 17 | standalone bank events | Within the bank's roll-off |
| 5 `MoveFx` | slot u8, kind u8 | 4 | `MoveFx` | Within range, mover skipped |
| 6 `DIStreak` | slot u8, yaw i8 | 4 | the DI streak hint | Within range |
| 7 `ReactionFx` | reactionId u16, victimSlot u8 | 5 | elemental `VfxHint` | Within range |
| 8 `ProjectileVisual` | projId u16, specId u16, origin f32×3, vel f32×3 | 30 | `ProjectileVisual` (cosmetic only) | Within range, shooter skipped |

Overflow rule: if a recipient's batch would pass 900 bytes, drop the lowest-priority records first (`SwingStart`, then far `Impact`s). Never split a cosmetic batch into a second message in the same flush. Clients skip records older than 0.3 s, too far away or off screen, as in [[Client-side VFX Replication Pattern]].

### `CombatEvents` records (reliable, ordered)

| Kind | Record | Bytes | Replaces | Recipients |
|---|---|---|---|---|
| 1 `Ack` | seq16 u16, code u8 (0 Ok, 1 Refused, 2 Expired), value u16 (resource after spend) | 7 | swing `Rejected` with a nil target; `(seq, accepted, value)` | The actor |
| 2 `HitResult` | seq16 u16, targetSlot u8, outcome u8 (Hit, Blocked, Parried, Dodged, Rejected), amount u16 (×10) | 8 | `HitResult` | The attacker |
| 3 `Outcome` | outcome u8, attackerSlot u8, victimSlot u8, amount u16, pos f32×3, presetId u16, seed u16 | 23 | `FxR`, `VfxImportant`, `CombatOutcome`, "confirmed hit" | The victim and spectators |
| 4 `Knockback` | vel f32×3, durationMs u16, flags u8 (ragdoll, wall-splat) | 17 | `Knockback(vel, duration)`, now with an event time | The victim's owner (it applies the velocity) |
| 5 `AirState` | vy0 f32, gScale u8 (×100), hover u8 (×100 s), flags u8 (victim, ended) | 9 | `AirState` (juggle float; `t0` = event time) | Victim and attacker |
| 6 `Reaction` | reactionKey u16 | 4 | `Reaction` | The victim's owner |
| 7 `Moment` | kind u8, role u8, attackerSlot u8, victimSlot u8, pos f32×3 | 18 | `CombatMoment` | Per the role rules in [[Combat Moment Event Bus]] |
| 8 `Cinematic` | ultId u16, attackerSlot u8, victimSlot u8, anchor pos f32×3, anchor yaw i16 | 20 | `UltCinematic` (start time = event time; clients skip ahead) | Participants plus onlookers within 60 studs |
| 9 `VfxState` | slot u8, stateId u16, value u8 (0 = stop) | 6 | `VfxState` (aura or charge loops; a lost stop must not happen) | Within range; on streaming in, read the state attribute |
| 10 `ProjectileSpawn` | projId u16, specId u16, ownerSlot u8, origin f32×3, vel f32×3 | 31 | the reliable spawn | Within range, **including** the shooter's predicted copy id |
| 11 `ProjectileEnd` | projId u16, pos f32×3, reason u8 | 17 | `ProjectileEnded` | Same set as the spawn |
| 12 `MapBreak` | breakId u16, point f32×3, normal i8×3, tier u8, seed u16 | 22 | `MapBreak` | Within range; others read `BrokenUntil` |
| 13 `Notice` | templateId u16, argc u8, userIds f64×argc | 5 + 8n | guild and match notices (templates, never free text) | The targets |

## 5. Sequence and ack scheme for predicted actions

1. **One counter per client**, starting at 1 each session and continuing across respawns. Every `Intent` carries the next `seq`. The server stores `lastSeq[player]` and accepts only `seq > lastSeq` (an integer within ±2^31, per [[Remote Hardening for Combat]]). `Intent` is reliable and ordered, so honest clients are always monotonic. A gap means a dropped (rate-limited) message, which is fine.
2. **The server answers every accepted or refused `seq` with `Ack`**, using the low 16 bits. The client matches `seq16` against its pending list, which only holds about 1.5 s of actions, so the 16-bit form is never ambiguous. Silent drops are never acked, and the client's 1.5 s timeout cleans them up.
3. **Predicted hits.** At the contact marker the client plays the small impact feedback, capped at 0.06 s of hit-stop ([[Client Prediction of Combat Feedback]]), and sends `HitClaim(seq, targets)`. Reliable order holds across RemoteEvent instances, so `HitClaim` can't arrive before its `Intent` **[Docs]**. The server answers **per target** with `HitResult{seq16, targetSlot, outcome, amount}`.
4. **Echo suppression.** A `HitResult` of `Hit` within 0.35 s of the local prediction for the same target shows only the number. If the outcome is something else, play the correction overlay (spark → clank). If the server reports a hit on a target the client never predicted, play it late, because that is correct.
5. **Misprediction metric.** Log `rejected / predicted` per move. Above about 10 % means the client and server disagree on shapes or timings. Fix the shared data, as [[Reproducing Combat Desyncs]] describes.
6. **Unreliable streams** (`AimStream`) use their own wrapping `seq16`. Newest wins and older samples are dropped. `DIStream` needs no seq, because the server timestamps each sample on receipt.

## 6. Server-time stamping

- **Every start or end the server shares** is in `Workspace:GetServerTimeNow()` seconds. That applies to attributes (`StunUntil`, `IFrameUntil`, `CinematicUntil`…) and to batch event times. Durations are sent only as offsets from a stamped event time ([[Network Feel and Latency Budgets]]).
- **The client never sends a timestamp the server trusts.** Windows such as parry, tech and feint are judged at **server receive time** plus a clamped ping grace ([[Ping and Parry Fairness]]).
- **Late arrival.** Cosmetics older than 0.3 s are skipped. Reliable records are never skipped; they **fast-forward** instead: `AirState` follows its curve from `t0`, `Cinematic` skips ahead in camera and tracks, and a `Knockback` with a passed end stamp applies only the remaining part.

## 7. Strict Luau sketch: server batch writer (UNTESTED)

```lua
--!strict
-- ServerScriptService/Net/NetBatch.luau  (UNTESTED sketch: not run in Studio, not type-checked)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local CombatEvents = Remotes:WaitForChild("CombatEvents") :: RemoteEvent
local CombatFx = Remotes:WaitForChild("CombatFx") :: UnreliableRemoteEvent

local FX_CAP = 900 -- margin under the documented 1,000-byte drop
local SCRATCH = 4096

type Queue = { buf: buffer, len: number }
local queues: { [Player]: { events: Queue, fx: Queue } } = {}

local function newQueue(): Queue
	return { buf = buffer.create(SCRATCH), len = 5 } -- 5 = envelope header, written at flush
end

local function queuesFor(p: Player)
	local q = queues[p]
	if not q then
		q = { events = newQueue(), fx = newQueue() }
		queues[p] = q
	end
	return q
end

local function ageMs(eventT: number, now: number): number
	return math.clamp(math.round((now - eventT) * 1000), 0, 255)
end

-- Reserve n bytes for a record; returns the offset or nil if it doesn't fit.
local function reserve(q: Queue, n: number, cap: number): number?
	if q.len + n > cap then return nil end
	local o = q.len
	q.len += n
	return o
end

local NetBatch = {}

-- CombatFx kind 2: Impact (22 bytes). Recipients are already range-culled by the caller.
function NetBatch.impact(recipients: { Player }, presetId: number, aSlot: number, vSlot: number,
	pos: Vector3, yaw: number, pitch: number, seed: number, eventT: number)
	local now = Workspace:GetServerTimeNow()
	for _, p in recipients do
		local q = queuesFor(p).fx
		local o = reserve(q, 22, FX_CAP)
		if not o then continue end -- over budget: drop this cosmetic for this client
		local b = q.buf
		buffer.writeu8(b, o, 2); buffer.writeu8(b, o + 1, ageMs(eventT, now))
		buffer.writeu16(b, o + 2, presetId)
		buffer.writeu8(b, o + 4, aSlot); buffer.writeu8(b, o + 5, vSlot)
		buffer.writef32(b, o + 6, pos.X); buffer.writef32(b, o + 10, pos.Y); buffer.writef32(b, o + 14, pos.Z)
		buffer.writei8(b, o + 18, math.clamp(math.round(yaw / math.pi * 127), -127, 127))
		buffer.writei8(b, o + 19, math.clamp(math.round(pitch / math.pi * 127), -127, 127))
		buffer.writeu16(b, o + 20, seed % 65536)
	end
end

-- CombatEvents kind 2: HitResult (8 bytes) to the attacker.
function NetBatch.hitResult(attacker: Player, seq: number, tSlot: number, outcome: number, amount: number, eventT: number)
	local q = queuesFor(attacker).events
	local o = reserve(q, 8, SCRATCH)
	if not o then
		warn("[NetBatch] reliable queue full") -- should never happen; investigate
		return
	end
	local b = q.buf
	buffer.writeu8(b, o, 2); buffer.writeu8(b, o + 1, ageMs(eventT, Workspace:GetServerTimeNow()))
	buffer.writeu16(b, o + 2, seq % 65536)
	buffer.writeu8(b, o + 4, tSlot); buffer.writeu8(b, o + 5, outcome)
	buffer.writeu16(b, o + 6, math.clamp(math.round(amount * 10), 0, 65535))
end

local function flush(q: Queue, channel: number, send: (buffer) -> ())
	if q.len <= 5 then return end -- nothing queued: send nothing
	local out = buffer.create(q.len)
	buffer.copy(out, 5, q.buf, 5, q.len - 5)
	buffer.writeu8(out, 0, 0x10 + channel) -- version 1, channel
	buffer.writeu32(out, 1, math.floor(Workspace:GetServerTimeNow() * 1000) % 4294967296)
	q.len = 5
	send(out)
end

local frame = 0
RunService.Heartbeat:Connect(function()
	frame += 1
	for p, q in queues do
		flush(q.events, 1, function(b) CombatEvents:FireClient(p, b) end)
		if frame % 2 == 0 then
			flush(q.fx, 2, function(b) CombatFx:FireClient(p, b) end)
		end
	end
end)

Players.PlayerRemoving:Connect(function(p) queues[p] = nil end)

return NetBatch
```

On the client, read the envelope, then loop `kind = readu8(o)` and dispatch through a table of decoders. Each decoder first checks that `o + size ≤ buffer.len(b)`. An unknown kind stops the loop, because its size is unknown. Wrap the decode in `pcall` so a malformed buffer is logged, not fatal. Type-check the argument (`typeof(b) == "buffer"`) even though the server sent it. Both S→C remotes are also registered as **directional** in the router, so any `FireServer` on them is a certain detection.

## 8. Bandwidth: 24 players in one brawl

**Assumptions [Rule of thumb, same as [[Combat Performance Budget at 20+ Players]]]:** each fighter makes 2.0 M1/s + 0.3 skills/s = **2.3 actions/s**. 60 % of them connect, so each fighter deals **1.38 hits/s** and, by symmetry, receives 1.38 hits/s. Each fighter also makes 1 defend/s and 0.5 moves/s, and spends 40 % of the time stunned. Knockback follows 30 % of hits (0.41/s). Each fighter takes 0.6 air records/s and sees 1 moment/s. 30 % of skills are projectiles. **Worst case: all 24 within range of every client.**

**Server → one client, `CombatFx` (from the 23 others):**
- SwingStart: 23 × 2.3 × 5 B = **264.5 B/s**
- Impact (hits that don't involve this client): 24 × 1.38 = 33.1 hits/s, minus the 2.76 this client is in = 30.4/s × 22 B = **668 B/s**
- MoveFx: 23 × 0.5 × 4 B = **46 B/s**. DIStreak: 23 × 0.41 × 4 B = **38 B/s**
- Content ≈ **1,017 B/s** in 104 records/s, flushed at 30 Hz, so about 3.5 records (≈ 39 B) per message. Envelope headers: 30 × 5 B = **150 B/s**
- Worst single message: 23 swings + 23 impacts in one 33 ms window = 23 × 27 + 5 = **626 B**, under the 900 cap

**Server → one client, `CombatEvents`:**
- Acks (2.3 + 1 + 0.5) × 7 B = 26.6 · HitResult 1.38 × 8 = 11 · Outcome as victim 1.38 × 23 = 31.7 · Knockback 0.41 × 17 = 7 · AirState 0.6 × 9 = 5.4 · Moment 1 × 18 = 18
- Projectiles: 24 × 0.3 × 0.3 = 2.2 spawns/s × (31 + 17) B = 105.6
- Content ≈ **205 B/s** in about 13 records/s; at most 13 messages/s × 5 B = **65 B/s** of headers

**Total per client:** 1,017 + 150 + 205 + 65 ≈ **1,437 B/s ≈ 11.5 kbps** of payload. Roblox doesn't publish its per-message overhead. With an **assumed** 10 B per message: (30 + 13) × 10 = 430 B/s, giving **≈ 1,867 B/s ≈ 15 kbps**.
- **Against the budget:** this is over the 10 kbps brawl row. Two cuts: (a) drop `SwingStart` if trails can come from the replicated animation on each client (−264 B/s; whether client marker signals fire on replicated tracks is **[Unverified]**, test it), and (b) halve onlooker `Impact`s beyond 60 studs, matching the onlooker scale row (−334 B/s). Together they give about **1,270 B/s ≈ 10 kbps**.
- **8 of 24 in the brawl** (the budget note's scenario): Fx content 80.5 + 182 + 14 + 11.5 = 288 B/s; events about 134 B/s; headers about 215 B/s → about **637 B/s ≈ 5.1 kbps**, or about 8.5 kbps with the assumed overhead. That matches the budget note's 5.4 kbps estimate.
- **Server outbound, worst case:** 24 × 1,867 ≈ **45 KB/s ≈ 360 kbps** in about 24 × 43 ≈ **1,030 messages/s**.
- **Naive version for comparison** (one `FireClient` per event per recipient, table arguments, no culling): swings 23 × 2.3 × (56 + 10) = 3,491 B/s, plus hits 30.4 × (spark 56 + sound 30 + outcome 30 + 3 × 10) = 4,438 B/s, ≈ **7.9 KB/s ≈ 63 kbps per client**. That is about **3,550 messages/s** from the server.

**Client → server, one client:** Attack 2.3 × 32 = 73.6, Defend 1 × 36, Move 0.5 × 36 = 18, HitClaim 1.38 × 22 = 30.4, DIStream 1.6 × 12 = 19.2 → **≈ 177 B/s** in 6.8 messages/s, or about 245 B/s (≈ 2 kbps) with the assumed overhead. That is 6.8 of the roughly 500 requests/s each remote type allows **[Docs]**, so a per-frame reliable stream is the only way to get near the limit ([[Network Feel and Latency Budgets]]).

Measure the real figures with the per-remote counters and the `Stats.DataSendKbps` A/B method in [[Combat Load Testing Plan]]. Every byte number here is an estimate.

## 9. Attribute-replicated state (no remote)

Attributes replicate from server to client. A client can set one locally, but the server's next write overwrites it, and attributes on characters are readable by **every** client ([[Designing a Combat Meter]]). Rules: **the server writes every attribute below**, writes change-only at ≤ 10/s per character, and stores deadlines as absolute server time. Clients read them for UI, input locks and VFX. The server always reads its **own** table, never the attribute ([[Grab Escapes Techs and Edge Cases]]).

| On | Attributes | Defining note |
|---|---|---|
| Character | `CombatState`, `CombatStateUntil`, `ActionLockUntil`, `ArmorUntil` | [[Combat State Machine]], [[Counter Stances and Reversals]] |
| Character | `StunUntil`, `StunSpeed`, `KnockdownUntil`, `OTGUntil` | [[Stun Hitstun and Knockback]], [[Launchers and Air Combo System]] |
| Character | `IFrameUntil`, `DashUntil`, `LowUntil` | [[Dodge Dash and I-frames]], [[Slide Wall-run and Climb on Roblox]] |
| Character | `ParryUntil`, `Blocking`, `Posture` | [[Block Parry and Posture]] |
| Character | `GrabbedBy`, `Grabbing`, `GrabImmuneUntil`, `TechUntil` | [[Grab System Architecture]], [[Grab Escapes Techs and Edge Cases]] |
| Character | `Ragdolled`, `RagdollSeq` | [[R6 Ragdoll Joint Limits and Setup]] |
| Character | `Meter`, `MeterActiveUntil`, `AwakenedUntil` | [[Designing a Combat Meter]], [[Ultimate and Awakening Meters]] |
| Character | `BurstMeter`, `NoBurstUntil`, `TeamBurstUntil` | [[Combo Breakers and Bursts]] |
| Character | `CounterId`, `CounterOpensAt`, `CounterUntil` | [[Counter Stances and Reversals]] |
| Character | `CinematicUntil`, `CinematicPartner` | [[Multiplayer Cinematics and Fairness]] |
| Character | `Stance`, `Weapon` | [[Stance Systems Design]] |
| Character | `Statuses` (comma list), `Auras` (comma list) | [[Status Effects]], [[Elemental Reactions as Data]] |
| Character | `ComboImmuneUntil`, `ControlFill`, `ControlImmuneUntil` | [[Combo Scaling Resets and Air Combos]], [[Crowd Control Diminishing Returns]] |
| Character | `AntiHeal`, `AntiHealUntil`, `HealCastEnd` | [[Healing and Lifesteal in PvP]] |
| Character | `CombatTagUntil`, `CombatTagKind`, `CombatTagCount` | [[Combat Tagging and Combat Logging]] |
| Character | `HurtExtendReach`; NPC only: `Hurt`, `HurtT`; debug: `LastDI` | [[Hitboxes vs Hurtboxes and Reach]], [[One Combat Path for Players and NPCs]], [[Directional Influence and Knockback Escapes]] |
| Character | `CombatSlot` (u8, new) | this note |
| Player | `DevRole`, `DevToolsOn`, `DevOverlayHitboxes`; `RankedSearching`, `RankedTimeout` (UI only) | [[Developer-only Combat Tools and Permissions]], [[Combat Debug Overlays]], [[Cross-Server Matchmaking on Roblox]] |
| MoveData folder | `OverridesJson`, `DataVersion`, `DisabledJson` | [[Live Tuning and Balance Configs]] |
| Map pieces | `BrokenUntil` | [[Destructible Environments Architecture]] |

Attribute conflicts: [[Ultimate and Awakening Meters]] checks `Grabbed == true`, but the grab system writes `GrabbedBy`. The canonical check is `GrabbedBy ~= nil`. `CinematicPartner` stores `Name`; use `UserId`, as that note itself says. **`ParryUntil` on the character tells every client, exploiters included, exactly when you are parrying.** Consider keeping it server-only, since the defender's own client already knows. That is an open decision, so it is left unchanged here ([[Auto-Parry Detection and Cue Design]]).

## 10. Cross-server messages (not remotes)

| Message | Transport | Payload | Limits [Docs via the defining note] | Note |
|---|---|---|---|---|
| Ranked assignment | MessagingService topic `RankedAssign` (fast path) + MemoryStore poll (reliable path) | `matchId` | 1 kB per message; best effort, usually 1-2 s | [[Cross-Server Matchmaking on Roblox]] |
| Teleport data | `TeleportOptions:SetTeleportData` | `{ matchId }` | Passes through the client, so it is spoofable; a **hint only**; the match server re-reads the MemoryStore record | [[Cross-Server Matchmaking on Roblox]] |
| Guild change hints | MessagingService `GuildEvt_0`…`GuildEvt_7` (hash shards) | `{g, r, k, j}` | 1 kB; dedupe by `rev` and `JobId` | [[Guild System Architecture]] |
| Guild notices to players | Hint, then a `CombatEvents` `Notice` record | template id + user ids | No free text across servers | [[Guild System Architecture]] |

## 11. Roblox facts used (checked 2026-11-05)

| Fact | Source |
|---|---|
| Unreliable payloads over 1,000 bytes are dropped. In Studio, Output says how many bytes over. Encoding and compression make it "difficult to verify" the size before firing | UnreliableRemoteEvent.yaml |
| Unreliable messages are not resent; their order is not guaranteed; they suit "ephemeral events" | UnreliableRemoteEvent.yaml |
| About 500 client→server requests/s per client, "shared among all remote events of the same type"; this applies to both RemoteEvent and UnreliableRemoteEvent | RemoteEvent.yaml, UnreliableRemoteEvent.yaml |
| Excess reliable messages from a client are delayed, not dropped, in a queue limited by count and memory. Excess unreliable ones are dropped | Remote events and callbacks |
| Reliable messages arrive in order, "including across different RemoteEvent instances", and lost ones are retransmitted. Unreliable messages have no ordering relationship with RemoteEvents or RemoteFunctions | Remote events and callbacks |
| Non-string table keys become strings; mixed tables are not supported; metatables are lost; non-replicated instances and functions arrive as `nil` | Remote events and callbacks |
| An event with no connected listener is discarded with a log message | UnreliableRemoteEvent.yaml |
| `InvokeClient` yields forever if the client doesn't return | Remote events and callbacks |

**Not stated in the docs:** the wire size of each argument type and the per-message overhead. Check the vault's claim that the limit is measured "after encoding/compression" against the Studio Output message: the docs only say that encoding and compression shrink some payloads. Nothing found contradicts the vault.

## Common mistakes
- Adding a new remote for each feature. That is how the vault reached about 30 names for 14 jobs. Add a verb or a record kind instead.
- `FireAllClients` for cosmetics or outcomes. Everything goes through `NetBatch` with range culling.
- One `FireClient` per event per recipient: N × N messages and about 4 times the bytes.
- Instance references in broadcasts. They arrive as `nil` for models that haven't streamed in. Use slots and positions.
- Unreliable batches that grow past 1,000 bytes and vanish without a trace. Keep a 900-byte cap and drop by priority.
- Outcomes (`Knockback`, `Ack`, `HitResult`, `Moment`, `Cinematic`, projectile spawns that can hit you) on the unreliable channel.
- Sending durations instead of event-stamped offsets.
- Client-sent `moveId`, chain index, origin, damage or timestamps.
- A rate-limit overflow feeding the suspicion score. Only wrong direction, the honeypot, an impossible enum and a hit without a swing do.
- Writing attributes every Heartbeat. Posture regen at 60 Hz replicates 60 times a second per character.
- Exposing server-only data (`ParryUntil`, other players' rewound shapes) through attributes or `DebugDraw` without a role gate.

## Checklist
- [ ] `ReplicatedStorage.Remotes` contains only the canonical names in section 2, plus one honeypot.
- [ ] Every remote is registered in the router with direction, rate, burst, max args and validator. Each `Intent` verb has its own bucket.
- [ ] `seq` is monotonic per client; every `Intent` gets an `Ack` or a silent drop; `HitClaim` references an open swing.
- [ ] `NetBatch` sends one buffer per client per flush per channel; `CombatFx` ≤ 900 bytes with a priority drop; the caster is skipped for predicted presets.
- [ ] The envelope carries a u32 server time, and each record carries an age; the client reconstructs event times, culls cosmetics at 0.3 s and fast-forwards reliable records.
- [ ] Combatant slots are written as attributes; clients fall back to the position when a slot's model isn't streamed in.
- [ ] All state goes through server-written attributes, change-only and ≤ 10/s per character.
- [ ] The bandwidth counters from [[Combat Load Testing Plan]] show ≤ 10 kbps per client in a 24-player brawl, or the two cuts in section 8 are applied.
- [ ] Two-client test at 0, 100 and 250 ms simulated lag; misprediction rate < 10 %.

## Sources
- Roblox creator docs (fetched 2026-11-05): [UnreliableRemoteEvent.yaml](https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/UnreliableRemoteEvent.yaml) · [RemoteEvent.yaml](https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/RemoteEvent.yaml) · [Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote) · [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow)
- Vault notes reconciled: [[Remote Hardening for Combat]] · [[Network Feel and Latency Budgets]] · [[Client Prediction of Combat Feedback]] · [[Replicating VFX and Sounds]] · [[Client-side VFX Replication Pattern]] · [[Combat Performance Budget at 20+ Players]] · [[Directional Influence and Knockback Escapes]] · [[Launchers and Air Combo System]] · [[Multiplayer Cinematics and Fairness]] · [[Combat Moment Event Bus]] · [[Combat Debug Overlays]] · [[In-game Bug Reports with Combat Logs]] · [[Spectating and Kill Cams]] · [[Projectiles in Melee PvP]] · [[Grab System Architecture]] · [[API Facts Checked]]
- LihFolk Vault V2: Network Bandwidth Budgets and Measuring Them (per-type byte estimates, batching and packing worked example; overhead unpublished) · Buffers and Binary Data (buffers through remotes arrive as copies)

Related: [[Starter Combat Framework]] · [[Anti-Exploit for Combat]] · [[Anti-Cheat Response Ladder and Ban API]] · [[Combat Systems MOC]]

---
tags: [combat, architecture, framework, starter, server-authority, luau, lune, testing, module-layout, roblox]
source_confidence: medium (synthesis of this vault's sketches; the pure core in `_framework/` RAN under Lune 0.10.5 on 2026-11-05, 34/34 tests passed after the hitstun-decay fix, but it was NOT type-checked (no luau-analyze on this machine) and NOT run in Studio; every Roblox-facing module in this note is UNTESTED; numbers are the 2026-11-05 consistency-pass values and keep their source notes' labels)
updated: 2026-11-05
---
# Starter Combat Framework

> [!tldr]
> - **One layout for the whole combat core.** The rules live in **pure Luau modules** under `ReplicatedStorage/Shared/Combat`: types, tuning, move data, registry, state machine, guard, timeline, priority, resolve, hit queue, M1 chain and `CombatCore`. They don't touch Roblox, so they run under Lune in CI. Thin Roblox services wrap them: `CombatService` and `FighterService` on the server, `CombatController` on the client.
> - **`CombatCore` is the server loop with no engine in it.** Players and NPCs enter through the same `tryM1` / `tryStartMove`. Hits are scheduled from data (no `task.delay` per hit) and batched through `Priority`, so trades and clashes never depend on arrival order. Each one resolves through the one `applyHit` (`Resolve`). Three hooks are injected: hitbox query, facing check and ping.
> - **It ran:** the core files are in `05 Combat Systems/_framework/`. `lune run tests/framework.spec.luau` passes **34/34 in about 0.5 s**. That covers a 4-hit true combo on a dummy, hitstun decay (×0.93 per landed hit, starter included) with the fist chain still a true combo after a heavy starter, the blocked string's trap/gap verdicts, parry, feint lockout, counter-hit, trade, clash, heavy-beats-light, guard break, i-frames, and a 1,000-brawl stuck-state fuzzer that catches an injected bug.
> - **Values used:** parry 0.20 s + grace (0.05 s + half the RTT, total grace ≤ 0.10 s); whiff cooldown 1.0 s, refunded on success; auto-parry 0.35 s; attacker parry stun 0.40 s. The hit frame is ≥ 11 f (`MIN_HIT_FRAME = 11/60`, checked on the first 60 fps frame at or after the hit, so 0.18 s is f11). Hitstun decays ×0.93 per landed hit already in the combo (floor 50%, combo drops after 1.2 s). The validator enforces heavies ≤ −0.23 s on block, feints closing 0.25 s before the hit, true combos at +0.1 s **with decayed hitstun after one starter hit**, and blocked links outside the ±0.06 s jitter band. The armor type has five kinds; schema 1 can only switch on Hyper.
> - **Remote names, payloads and batching come from [[Combat Network Protocol]].** This note only calls into it: `Intent` with verbs, `HitClaim`, and the `CombatEvents` / `CombatFx` batches written by `NetBatch`.
> - Build order: section 10 is a 3-day checklist mapped to roadmap **M1–M2** ([[Build Roadmap - From Zero to First Playable Combat]]). Decisions for you are in section 11.

Revised 2026-11-05: sample `MoveData.luau` finisher (`fist_m1_4`) aligned to [[Weapon Movesets - Full Data]]: posture 10 → 15 and hitbox 4.5 × 5 × 5, 3 ahead → 5 × 5 × 6, 2.5 ahead (far edge still 5.5). The `m1` helper takes optional `posture` and `shape`. The blocked-chain spec test now expects 45 posture (3 × 10 + 15) instead of 40; re-run, 34/34 pass.
Revised 2026-11-05: sample `MoveData.luau` SFX hooks renamed from the bank name `fist_light_hit` to the hook ids `fist_m1_<n>_hit` (`<move id>_<beat>`, [[Combat Asset Naming and Folder Structure]]); the SFX registry maps hooks to banks. Spec re-run (conflict 14 in [[Weapon Movesets - Full Data]]).
Revised 2026-11-05: hitstun decay added. `Tuning` gains `HITSTUN_DECAY = 0.93`, `HITSTUN_FLOOR = 0.50` and `CHAIN_STARTER_HITS = 1`; `COMBO_RESET` 1.25 → 1.2 s; `MIN_HIT_FRAME` 0.18 → 11 f (checked on the hit frame). `Resolve` multiplies hitstun by `hitstunScale(hits already in the combo)`; `MoveRegistry.validate(set, starterHits?)` checks chains with that decay after one starter hit. Sample data: fist M1 hitstun 0.45 / 0.48 / 0.71, damage 2.5 / 2.5 / 3 / 4, finisher blockstun 0.30, heavy 0.55 s / 0.80 hitstun / 5.5-stud reach. Spec 28 → 34 tests, all pass. Rule and reasoning: [[Stun Hitstun and Knockback]]; fixes inconsistencies 1–3 and 9 in [[Kit Showcase]] and conflicts 2, 3, 5 in [[Weapon Movesets - Full Data]].

Labels: **[Ran]** executed under Lune 0.10.5 on 2026-11-05 · **[UNTESTED]** strict Luau written for this note, not run · **[Vault]** value or rule from the linked note · **[Ours]** a framework decision made here.

## 1. File tree

```
ReplicatedStorage/
  Remotes/                         -- Intent, HitClaim, CombatEvents, CombatFx, (honeypot)   [[Combat Network Protocol]]
  Shared/
    Combat/                        -- PURE: no game, no Instances, no Roblox datatypes in data  [Ran]
      Types.luau                   -- every shared type
      Tuning.luau                  -- system-wide numbers (parry, posture, combo, latency caps)
      MoveData.luau                -- generated from the sheet (sample: fist M1 chain + heavy)
      MoveRegistry.luau            -- validate -> deepFreeze -> publish; disables broken moves live
      Timeline.luau                -- one cast as absolute server times (speed, capped lead, feint close)
      StateCore.luau               -- state machine, deadlines, action token (clock injected)
      Guard.luau                   -- parry window, whiff cooldown, refund, auto-parry, posture regen
      Priority.luau                -- contact + exchange + batch rules (adapted, logic unchanged)
      Resolve.luau                 -- the pure half of the one applyHit
      HitQueue.luau                -- hits batched per frame, sorted, stale ones dropped
      M1Chain.luau                 -- server-owned chain step with bank pacing
      CombatCore.luau              -- the server loop without Roblox (server requires it; harmless on client)
      HitQuery.luau                -- box/sweep queries for CLIENT prediction            [[Hitbox Design]]   [UNTESTED]
    VfxRegistry.luau               -- append-only preset ids                             [[Client-side VFX Replication Pattern]]
    MomentPresets.luau             -- data for the client moment bus                     [[Combat Moment Event Bus]]
ServerScriptService/
  Net/
    CombatRouter.luau              -- direction -> rate -> argc -> types -> handler       [[Remote Hardening for Combat]]
    NetBatch.luau                  -- one buffer per client per flush                     [[Combat Network Protocol]]
  Combat/
    CombatBoot.server.luau         -- the only Script: startup order (section 4)          [UNTESTED]
    CombatService.luau             -- owns the World, hooks, Heartbeat step, entry points  [UNTESTED]
    FighterService.luau            -- Model <-> fighter id, CombatSlot, attribute mirror   [UNTESTED]
    HitEffects.luau                -- applies a Resolution: HP, Bodies, NetBatch, moments  [UNTESTED]
    Intents.luau                   -- registers remotes with the router, validates, calls CombatService [UNTESTED]
    Rewind.luau                    -- position history, target rewind                    [[Server Validation and Lag Compensation]]
    Bodies.luau, NpcBody.luau      -- who owns the body                                  [[One Combat Path for Players and NPCs]]
    MomentServer.luau              -- picks recipients and roles; emits Moment records   [[Combat Moment Event Bus]]
    MoveBootChecks.luau            -- marker/asset checks in the background              [[Validating Move Data at Startup]]
ServerStorage/
  CombatSecrets/                   -- anti-cheat thresholds, honeypot names (never in ReplicatedStorage)
StarterPlayer/StarterPlayerScripts/
  Combat/
    CombatClient.client.luau       -- the only LocalScript: client startup order          [UNTESTED]
    CombatController.luau          -- input -> buffer -> local StateCore -> anim -> Intent [UNTESTED]
    HitPrediction.luau             -- predicted cosmetics, per-target echo window         [[Client Prediction of Combat Feedback]]
    CombatEventsClient.luau        -- decodes CombatEvents / CombatFx batches             [[Combat Network Protocol]]
    FxController.luau              -- pooled presets, age/distance/screen cull            [[Client-side VFX Replication Pattern]]
    MomentBus.luau                 -- presets -> channel handlers                         [[Combat Moment Event Bus]]
tests/
  framework.spec.luau              -- lune run tests/framework.spec.luau                  [Ran]
```

Rules for the tree [Ours]:
- **Only two scripts run code on their own:** `CombatBoot.server.luau` and `CombatClient.client.luau`. Everything else is a ModuleScript. Start-up order then lives in one place per side.
- **Pure means pure.** Nothing under `Shared/Combat` may call `game`, `workspace`, `task`, `os.clock` or `Random`, or hold a `Vector3`. Time always comes in as an argument. `HitQuery` is the one exception in that folder, and the spec never requires it. Move it to `Shared/CombatEngine/` if you want the rule to have no exception.
- **Sibling requires use require-by-string** (`require("./Types")`). That works in Roblox and in Lune, but `./` resolves against the *parent*, so `Combat` must be a Folder, not a ModuleScript with children ([[Move Data Schema]]).
- Rojo/Argon map only the code folders. Templates, rigs and VFX stay Studio-owned ([[Combat Asset Naming and Folder Structure]]).

## 2. Modules and public interfaces

### 2.1 Shared pure core [Ran]

| Module | Owns | Public interface (strict Luau) |
|---|---|---|
| `Types` | Every shared type: `MoveDef` (schema 1 + optional `tier`), `ChainDef`, `State`, `ActionKind`, `Armor` (5 kinds), `Victim`, `Hit`, `Contact`, `Event`, `CastPlan`, `Fighter`, `GuardState`, `Resolution` | types only |
| `Tuning` | System numbers with their source notes | frozen table: `PARRY_WINDOW`, `PARRY_GRACE_BASE`, `PARRY_GRACE_MAX`, `PUNISH_LIMIT`, `MIN_HIT_FRAME`, `CLASH_WINDOW`, `HIT_HOLDBACK`, `HITSTUN_DECAY`, `HITSTUN_FLOOR`, `CHAIN_STARTER_HITS`, … |
| `MoveData` | The move rows (generated) | `MoveSet = { moves: { [string]: MoveDef }, chains: { [string]: ChainDef } }` |
| `MoveRegistry` | Validation, freezing, live disable | `validate(set: MoveSet, starterHits: number?): ({ string }, { [string]: boolean })` · `build(raw: MoveSet, strict: boolean, starterHits: number?): Registry` · `deepFreeze<T>(t: T): T` |
| `Timeline` | One cast on the server clock | `plan(def: MoveDef, castAt: number, speed: number?, attackerOneWay: number?): CastPlan` · `phaseAt(plan, outcome: Outcome3, now): ("Startup" \| "Active" \| "Recovery")?` · `phaseEnd(plan, outcome, now): number` · `canFeint(plan, now): boolean` |
| `StateCore` | One primary state + flags, deadlines, token | `new(id: string, maxPosture: number?): Fighter` · `tick(f, now)` · `canDo(f, kind: ActionKind, now): boolean` · `startMove(f, def, plan, now, seq: number?): number` · `setOutcome(f, token, outcome)` · `interrupt(f, s: State, duration, now)` · `cancel(f, now, endlag)` · `setBlock(f, held, now)` · `startParry(f, now, duration)` · `startDash(f, now, duration, iframes)` · `kill(f, now)` · `hitLive(f, token, at): boolean` · `ALLOWED` |
| `Guard` | Defender timing state | `new(maxPosture: number?): GuardState` · `graceFor(rtt: number): number` · `pressParry(g, now, rtt): boolean` · `parryOpenAt(g, t): boolean` · `onParried(g, now)` · `setPosture(g, value, now)` · `regen(g, now, dt, blocking)` |
| `Priority` | Contact order, armor, counter-hits, exchanges | `contact(v: Victim, h: Hit): Contact` · `absorb(a: Armor, h: Hit): (boolean, Armor)` · `exchange(a: Swing, b: Swing): (Verdict, Verdict)` · `resolveStep(events: { Event }): { [string]: Verdict }` · `NO_ARMOR` |
| `Resolve` | The pure half of `applyHit` | `applyHit(ctx: HitContext): Resolution` · `commit(ctx: HitContext, res: Resolution)` · `buildVictim(v, t, exchange?)` · `buildHit(ctx, scale)` · `comboScale(f, t): (number, number)` · `hitstunScale(hits: number): number` |
| `HitQueue` | Per-frame batches | `new(): Queue` · `push(q, item: Queued)` · `drain(q, cutoff, isLive: (Queued) -> boolean, previewAbsorb: (Queued) -> boolean): { Drained }` · `dropAttacker(q, id)` |
| `M1Chain` | Chain step and pacing | `newTrack(): Track` · `tryStep(tr, chain: ChainDef, now): (number?, number?, boolean)` · `lockUntil(tr, t)` · `reset(tr)` |
| `CombatCore` | The server loop | `newWorld(registry, hooks: Hooks, holdback: number?): World` · `addFighter(w, id, maxPosture?): Fighter` · `removeFighter(w, id)` · `kill(w, id, now)` · `tryM1(w, id, chainId, now, seq?): (boolean, string)` · `tryStartMove(w, id, moveId, now, seq?): (boolean, string)` · `tryFeint(w, id, now): boolean` · `tryParry(w, id, now): boolean` · `setBlock(w, id, held, now)` · `tryDash(w, id, now): boolean` · `step(w, now): { HitRecord }` · `swapRegistry(w, registry)` |

`CombatCore.Hooks` is the whole engine boundary:

```lua
export type Hooks = {
	targets: (attacker: Fighter, def: MoveDef, hitIndex: number, at: number) -> { string },
	front: (attacker: Fighter, victim: Fighter, at: number) -> boolean,
	oneWay: (f: Fighter) -> number, -- smoothed one-way latency, s (0 for NPCs)
	rtt: (f: Fighter) -> number,    -- smoothed round trip, s (0 for NPCs)
}
```

### 2.2 Server (Roblox) [UNTESTED]

| Module | Owns | Public interface |
|---|---|---|
| `CombatBoot.server` | Start-up order | (script) |
| `CombatService` | The `World`, the hooks (box + target rewind, facing, smoothed ping), the Heartbeat step, the slot → move loadout | `start(registry: MoveRegistry.Registry)` · `attack(model: Model, slot: string, seq: number?): (boolean, string)` · `feint(model: Model): boolean` · `defend(model: Model, kind: DefendKind): boolean` · `world(): CombatCore.World?` |
| `FighterService` | Model ↔ id ↔ Player, `CombatSlot`, rewind tracking, attribute mirror | `start(cb: Callbacks)` · `byId(id: string): Entry?` · `byModel(m: Model): Entry?` · `all(): { [string]: Entry }` · `mirror(f: Fighter)` |
| `HitEffects` | Applies a resolved record to the world. Decides nothing | `apply(w: CombatCore.World, rec: CombatCore.HitRecord, now: number)` |
| `Intents` | Router registration, payload validation, `seq` monotonicity, `Ack` | `register(router: Router)` |
| `CombatRouter` | As in [[Remote Hardening for Combat]] | `register(spec: Spec)` · `setReporter(fn)` |
| `NetBatch` | As in [[Combat Network Protocol]] | one writer per record kind (`ack`, `hitResult`, `outcome`, `impact`, `swingStart`, `knockback`, `moment`) |
| `Rewind` | As in [[Server Validation and Lag Compensation]] | `track(model)` · `positionAt(model, at): Vector3?` · `viewTime(player): number` |
| `Bodies` | As in [[One Combat Path for Players and NPCs]] | `get(model: Model): Body?` (`knockback`, `lockControl`, `reaction`, `ragdoll`, `airCurve`) |
| `MomentServer` | As in [[Combat Moment Event Bus]], output as `Moment` records | `emit(kind, position, attacker: Player?, victim: Player?, options)` |

### 2.3 Client (Roblox) [UNTESTED]

| Module | Owns | Public interface |
|---|---|---|
| `CombatClient.client` | Client start-up order | (script) |
| `CombatController` | Verbs → buffer (0.15 s, latest only) → local `StateCore` + server attributes → animation → `Intent`; marker → prediction | `start(character: Model)` · `press(verb: Verb)` · `release(verb: Verb)` · `onAck(seq: number, ok: boolean)` · `onServerStun(untilT: number)` |
| `HitPrediction` | As in [[Client Prediction of Combat Feedback]], with its remote calls moved to `CombatController` | `init(fb: Feedback)` · `track(seq, moveId)` · `contact(seq, targets, hitStop)` · `onHitResult(seq, target, outcome, amount)` · `rejectionRate(): number` |
| `CombatEventsClient` | Decodes the two batch channels and routes records | `on(kind: string, fn: (record: { [string]: any }, eventT: number) -> ())` · `start()` |
| `FxController` | Pool, cull (age > 0.3 s, distance, screen), detail by distance | `play(presetId: number, cf: CFrame, seed: number, eventT: number, isMine: boolean)` |
| `MomentBus` | As in [[Combat Moment Event Bus]] | `definePresets`, `setHandler`, `setComfort`, `emitLocal`, `dispatch` (fed by `CombatEventsClient`) |

## 3. One M1, from input to VFX on every client

Assumes 100 ms RTT (50 ms one-way), the fist chain's step 1 (hit at 0.18 s), and a Heartbeat every ~16.7 ms. Times are in seconds from the key press.

```
t      ATTACKER CLIENT                    SERVER                                       VICTIM / ONLOOKERS
0.000  press M1 -> CombatController.press
       buffer? no. StateCore.canDo(me,"M1") + server attrs (StunUntil, ActionLockUntil)
       M1Chain.tryStep (local copy) -> fist_m1_1
       StateCore.startMove(me, ...)  play M1_1 (fade 0.05)
       Intent(1 Attack, seq=41, "M1", aim) ---->
0.050                                     Router: dir, rate, argc, types/NaN, seq > last
                                          Intents -> CombatService.attack(char,"M1",41)
                                          CombatCore.tryM1: canDo, M1Chain bank, Timeline.plan
                                            lead = min(0.05, 0.06) -> hit at 0.050+0.18-0.05 = 0.180
                                          StateCore.startMove (token 7)  attrs: CombatState=Startup
                                          NetBatch.ack(Ok)  CombatFx SwingStart ---------------->  (others: windup is
                                                                                                   also on the replicated
                                                                                                   Animator track)
0.180  marker "Hit": HitQuery.box (shared data shape)
       HitPrediction.contact: flash, small spark,
       sound, hit-stop <= 0.06 s; HitClaim(41,{B}) ---> (telemetry in the starter)
0.180                                     Heartbeat: hit time reached -> hooks.targets:
                                          box at attacker's SERVER root x data offset,
                                          victim rewound to viewTime (<= 0.25 s back)
                                          -> HitQueue.push(id "u1:1:41:1:u2:1")
0.230                                     Heartbeat: cutoff = now - 0.05 -> HitQueue.drain
                                          Priority.resolveStep (sorted, deterministic)
                                          Resolve.applyHit: i-frames -> parry -> block/posture
                                            -> armor -> hit  => "Hit", 4%, Hitstun 0.45
                                          Resolve.commit (victim token voided, combo=1)
                                          HitEffects: Humanoid.Health, Bodies.lockControl/
                                            reaction/knockback, NetBatch.hitResult (attacker),
                                            outcome (victim + spectators), impact (onlookers),
                                            MomentServer if counter-hit
                                          FighterService.mirror: StunUntil, CombatState=Hitstun
0.247                                     flush CombatEvents (every frame), CombatFx (every 2nd)
0.297  HitResult(41, B, Hit, 4): inside the                                                victim: Outcome -> flinch,
       0.35 s echo window -> damage number                                                 full hit-stop, number;
       only (no second flash)                                                              input locked by StunUntil
                                                                                           onlookers: Impact -> cull
                                                                                           (age <= 0.3 s) -> pooled
                                                                                           preset :Emit()
```

Where the 0.05 s hold-back comes from: a mirror hit (the victim hitting back inside the 0.05 s clash window) has to be in the same batch for the trade/clash ladder to work. The attacker doesn't feel the hold-back, because its own impact is predicted at 0.18. Victims and onlookers see the hit about 0.05 s later than they would otherwise. This is open decision 1.

## 4. Startup order

**Server (`CombatBoot.server.luau`)**
1. `require` the generated `MoveData`. Then `MoveRegistry.build(MoveData, RunService:IsStudio())`. Studio errors on any invalid row. A live server logs and **disables only the broken move** (and any chain that uses it) ([[Validating Move Data at Startup]]).
2. Apply live overrides if there are any. They go through the same `build` and give a new frozen registry ([[Live Tuning and Balance Configs]]).
3. `CombatService.start(registry)`: create the `World` with the hooks, start `FighterService` (players on `CharacterAdded`, NPCs tagged `Combatant`), and connect the Heartbeat step.
4. `NetBatch` is ready (its own Heartbeat flush).
5. `Intents.register(CombatRouter)`. **Remotes open last**, so no intent can reach combat before the World exists.
6. `task.spawn(MoveBootChecks.run, ...)` for the marker-time and asset checks. They only warn and never block combat ([[Server-side Animation Markers and Clip Timing]]).

**Client (`CombatClient.client.luau`)**
1. `WaitForChild` on `Remotes` and `Shared/Combat`. Require-by-string doesn't wait, so wait for the folder before requiring.
2. `MoveRegistry.build(MoveData, false)`. The client needs the same data for prediction and VFX hooks.
3. `FxController` builds its pools. `MomentBus.definePresets` and `setHandler` run for each channel.
4. `CombatEventsClient.start()` connects the batch decoders and routes `Ack`, `HitResult`, `Outcome`, `Knockback`, `Moment`, `Impact` and `SwingStart`.
5. `HitPrediction.init(feedback)`.
6. On every `CharacterAdded`: `CombatController.start(character)` binds the verbs through the Input Action System ([[Cross-Device Combat Input Architecture]]) and resets the local `StateCore` and `M1Chain`.

## 5. Where each existing sketch plugs in

| Source note | Sketch | Becomes | What changed |
|---|---|---|---|
| [[Combat Architecture Overview]] | Pipeline, module table, `CombatService` skeleton | Whole layout; `CombatCore.tryStartMove` + `step` | `task.delay` per hit replaced by `Timeline` times + `HitQueue` batches; the action token became `StateCore.hitLive` (below) |
| [[Combat State Machine]] | `StateRules`, `CombatState` | `StateCore` (pure) + `FighterService.mirror` | Clock injected; **fixed:** `interrupt` now uses the merged deadline (the sketch's `set(s, duration)` let a 0.3 s hit shorten a running 1.0 s stun); attack phases come from the cast plan |
| [[Move Data Schema]] | `MoveTypes`, `DeepFreeze`, example row | `Types`, `MoveRegistry.deepFreeze`, `MoveData` | Schema 1 kept; optional `tier` taken early from [[Move Data Schema v2 Proposal]]; `ChainDef` added for M1 strings; `MoveRuntime` not needed yet (hooks build CFrames per query) |
| [[Validating Move Data at Startup]] | `MoveValidator`, `MoveBootChecks`, boot order | `MoveRegistry.validate/build`; boot step 1 and 6 | Added rules: 11 f floor, feint closes 0.25 s before the hit, `tier ≥ 2` ≤ −0.23 s on block, chain true-combo (+0.1 s) and trap-or-gap (±0.06 s around 0.18 s) |
| [[M1 Combo System]] | `M1Tracker`, chain numbers | `M1Chain` + `MoveData.chains.fist_m1` | Clock injected; the finisher lock runs from the finisher's real end (`recoveryEnd.whiff + finisherCooldown`) |
| [[Hit Timing - Markers vs Timers]] | Data timers on the server, markers on the client | `Timeline` (server), marker → `HitPrediction.contact` (client) | Lead capped at 0.06 s ([[Ping and Parry Fairness]]) instead of a fixed −0.06 s |
| [[Hitbox Design]] | `HitQuery.box/sweep` | Client prediction query; server uses a point-in-oriented-box test on rewound positions inside `hooks.targets` | Same data shape on both sides; `BODY_RADIUS` pad on the server |
| [[Server Validation and Lag Compensation]] | `Rewind`, `verifyHit`, `serverDelay` | `Rewind` as is; `verifyHit` kept for when `HitClaim` becomes authoritative | `serverDelay` replaced by the capped lead in `Timeline` |
| [[Clashes Trades and Attack Priority]] | `Priority.luau` (tested) | `Priority.luau` (logic unchanged) + `HitQueue` (section 5 of that note) | Types moved to `Types`; event ids now include the victim (`attacker:seq:hit:victim`), or a 2-target hit collides; hold-back added so mirror hits share a batch; trades carry no counter bonus (decision 5) |
| [[Block Parry and Posture]] | Facing check, `Guard` | `Guard` (pure) + `hooks.front` | **Values updated:** the sketch's 0.22 s window + 0.06 s grace are replaced by 0.20 s + (0.05 + RTT/2, cap 0.10) from [[Choosing Parry and Feint Values for Roblox]]; parry open-from time stored, so a press after the hit time can't parry it |
| [[Automated Combat Tests]] | `Resolve`, `StateCore` API, fuzzer | `Priority` + `Resolve.luau`; `StateCore`; fuzzer over the whole `CombatCore` loop | The old `Resolve.contact` is superseded by `Priority.contact`; same order |
| [[Remote Hardening for Combat]] | `CombatRouter` | Used as is from `Intents.register` | Canonical names and verbs from [[Combat Network Protocol]]; per-verb buckets need a small `Router.take` export |
| [[Client Prediction of Combat Feedback]] | `HitPrediction` | Used as is | Its `Attack`/`HitClaim`/`HitResult` remotes become `Intent`, `HitClaim` and the `Ack`/`HitResult` records |
| [[Replicating VFX and Sounds]] · [[Client-side VFX Replication Pattern]] | `FxReplicator`, `VfxBroadcast`, receiver | `NetBatch` records (`Impact`, `SwingStart`, `Outcome`) + `FxController` | Server side replaced by the batch writer; the receiver's cull rules (age 0.3 s, distance, screen) stay |
| [[One Combat Path for Players and NPCs]] | `Bodies`, the `tryStartMove` split | `Bodies` from `HitEffects`; NPC brains call `CombatService.attack` / `CombatCore.try*` | NPC victims rewound for player attackers; NPC attackers get no rewind (`oneWay = 0`) |
| [[Combat Moment Event Bus]] | `MomentServer`, `MomentBus`, presets | `Resolution.moment` → `MomentServer` → `Moment` record → `MomentBus` | The remote is gone; moments ride in `CombatEvents` |
| [[Combat Network Protocol]] | Names, verbs, records, attributes | `Intents`, `NetBatch`, `FighterService.mirror` | — (that note owns the schemas) |

## 6. The pure core (ran under Lune) [Ran]

Files: `05 Combat Systems/_framework/*.luau` and `_framework/tests/framework.spec.luau`. They are copied here so the note can be read on its own. **The files are the master copy.** If you edit one, re-run the spec and paste it back.

Design points the tests pin down [Ours]:
- **No `task.delay` per hit.** `Timeline.plan` writes every hit time when the cast starts. `CombatCore.step` queries targets when a hit's time arrives, queues the hit, and resolves it `HIT_HOLDBACK` later in a sorted batch.
- **Voiding instead of comparing tokens.** An interrupt, feint or death *voids* the current token at a time `T`. Hits from it scheduled after `T` never land. A voluntary next action (the next M1, a dash cancel) doesn't void anything, so a hit that was already due still lands. A plain `token == current` check would drop a hit whenever the next M1 started inside the hold-back.
- **Liveness is checked once, at drain.** Inside a batch the verdict is final, so a trade partner still lands even though the first hit interrupted its attacker a few milliseconds earlier.
- **Contact is judged at the hit's scheduled time.** That covers parry window, block start, victim phase and armor. Commit time doesn't count, so the hold-back changes nothing about who wins.
- **Trades give no counter bonus** (`exchange = "trade"`). The winner of an exchange gets at most a CounterHit (`"won"`), never a PunishCounter for landing 0.02 s later.
- **Decay counts every landed hit in the victim's combo** (`comboHits` before this hit), starters and other attackers included; armored, blocked and parried hits don't count. The counter-hit bonus is added after the decay. The validator uses the same formula with `starterHits` (default 1) extra hits before M1 1.

### Types.luau
```lua
--!strict
-- Types.luau  ->  ReplicatedStorage/Shared/Combat/Types.luau
-- Every shared combat type in one place. Pure: no Roblox datatypes, so it runs under Lune.
-- Times are server seconds (workspace:GetServerTimeNow() in the game, plain numbers in tests).
-- Source notes: Move Data Schema (schema 1), Combat State Machine, Clashes Trades and Attack Priority,
-- Armor Types and Hyperarmor. Starter Combat Framework explains how they fit together.

---------------------------------------------------------------------------------------------
-- Move data (schema 1 from Move Data Schema; `tier` is the one field taken early from the
-- Move Data Schema v2 Proposal, optional with default 1, because Priority needs it)
---------------------------------------------------------------------------------------------
export type Vec3 = { x: number, y: number, z: number }
export type Window = { from: number, to: number } -- absolute seconds from cast start at anim.speed

export type Tag =
	"Melee" | "Projectile" | "Parryable" | "Feintable" | "Unblockable"
	| "GuardBreak" | "HyperArmor" | "HitsAirborne" | "Grab"

export type BoxShape = { kind: "Box", size: Vec3, offset: Vec3 }
export type SphereShape = { kind: "Sphere", radius: number, offset: Vec3 }
export type HitShape = BoxShape | SphereShape

export type HitEvent = {
	marker: string, -- KeyframeMarker name; `at` must equal marker time / anim.speed
	at: number,
	shape: HitShape,
	damage: number, -- % of max HP before combo scaling
	posture: number, -- posture damage when blocked
	hitstun: number,
	blockstun: number,
	knockback: { strength: number, up: number },
	hooks: { vfx: string, sfx: string }, -- hook ids, resolved by the client FX registry
}

export type CancelRule = { into: { string }, window: Window, onlyOnHit: boolean }

export type MoveDef = {
	id: string,
	name: string,
	schema: number,
	anim: { id: string, speed: number },
	startup: number, -- == hits[1].at
	recovery: { hit: number, block: number, whiff: number }, -- seconds after the LAST hit, per outcome
	cooldown: number,
	cost: { stamina: number },
	maxRange: number,
	tags: { Tag },
	hits: { HitEvent },
	cancels: { CancelRule },
	windows: { feint: Window?, armor: Window?, iframes: Window? },
	tier: number?, -- 1 Light, 2 Heavy, 3 Critical, 4 Ultimate (v2 proposal field; nil = 1)
}

-- An M1 chain is data too. minGap[n] = earliest start of step n+1 after the start of step n.
export type ChainDef = {
	id: string,
	steps: { string }, -- move ids, last one is the finisher
	minGap: { number }, -- #steps - 1 entries
	resetAfter: number, -- seconds without a press -> back to step 1
	finisherCooldown: number,
}

export type MoveSet = { moves: { [string]: MoveDef }, chains: { [string]: ChainDef } }

---------------------------------------------------------------------------------------------
-- State machine (Combat State Machine)
---------------------------------------------------------------------------------------------
export type State =
	"Idle" | "Startup" | "Active" | "Recovery" | "Blocking" | "Parrying"
	| "Dashing" | "Hitstun" | "Blockstun" | "GuardBroken" | "Knocked" | "Dead"

export type ActionKind = "M1" | "Heavy" | "Skill" | "Block" | "Parry" | "Dash" | "Feint" | "Jump"

export type Outcome3 = "hit" | "block" | "whiff" -- which recovery row the attacker ends up using

---------------------------------------------------------------------------------------------
-- Contact rules (Priority, adapted from Clashes Trades and Attack Priority)
---------------------------------------------------------------------------------------------
export type HitKind = "Strike" | "Throw" | "Projectile"
export type Tier = number
export type ArmorKind = "None" | "Reduction" | "Hits" | "Threshold" | "Hyper" | "TrueHyper"
export type Phase = "Idle" | "Startup" | "Active" | "Recovery" | "Stunned"

export type Armor = {
	kind: ArmorKind,
	untilT: number, -- armor is off when now >= untilT
	hitsLeft: number, -- "Hits"
	damageLeft: number, -- "Threshold"
	dr: number, -- damage multiplier while armored (1 = full damage)
}

export type Victim = {
	dead: boolean,
	invuln: { strike: number, throw: number, projectile: number },
	parryUntil: number,
	blocking: boolean,
	posture: number,
	maxPosture: number,
	armor: Armor,
	phase: Phase,
}

export type Hit = {
	now: number,
	kind: HitKind,
	tier: Tier,
	front: boolean,
	damage: number,
	postureDmg: number,
	tags: { [string]: boolean }, -- Unblockable, Unparryable, GuardBreak, ArmorBreak
}

export type Outcome =
	"Ignored" | "Invulnerable" | "Parried" | "GuardBreak" | "Blocked"
	| "Armored" | "ArmorBroken" | "Thrown" | "Hit" | "CounterHit" | "PunishCounter"

export type Contact = { outcome: Outcome, damage: number, stun: boolean, posture: number, armor: Armor }

export type Swing = { at: number, tier: Tier, absorbs: boolean }
export type Verdict = "Proceed" | "Cancel" | "Clash"

export type Event = {
	id: string, -- stable: attacker .. ":" .. seq .. ":" .. hitIndex .. ":" .. victim
	attacker: string,
	victim: string,
	at: number,
	tier: Tier,
	victimAbsorbs: boolean,
}

---------------------------------------------------------------------------------------------
-- Timeline (one cast scheduled on the server clock)
---------------------------------------------------------------------------------------------
export type CastPlan = {
	moveId: string,
	token: number, -- filled by StateCore.startMove
	castAt: number,
	speed: number,
	lead: number, -- capped attacker latency lead actually applied
	startupEnd: number, -- == hitTimes[1]
	activeEnd: number, -- last hit time (at least one frame after the first)
	hitTimes: { number }, -- absolute server times
	recoveryEnd: { hit: number, block: number, whiff: number },
	feintCloseAt: number?, -- nil = not feintable
	armorFrom: number,
	armor: Armor,
	iframes: Window?, -- absolute server times
}

---------------------------------------------------------------------------------------------
-- Fighter: everything the server knows about one combatant (player or NPC)
---------------------------------------------------------------------------------------------
export type GuardState = {
	parryFrom: number, -- server receive time of the last parry press
	parryUntil: number,
	parryReadyAt: number,
	posture: number,
	maxPosture: number,
	lastPostureHit: number,
}

-- def is captured once at cast time: a live data swap mid-swing cannot change a scheduled hit
export type ActiveMove = { def: MoveDef, plan: CastPlan, outcome: Outcome3, nextHit: number, seq: number }

export type Fighter = {
	id: string, -- "u<UserId>" or "npc<n>"; used in event ids and logs
	state: State,
	stateUntil: number, -- 0 = untimed (Idle, Blocking, Dead only)
	stunUntil: number, -- merged with max
	iframeUntil: number,
	actionToken: number,
	voided: { [number]: number }, -- token -> server time it was cancelled by interrupt/feint/death
	dead: boolean,
	blockHeld: boolean,
	blockFrom: number, -- when the current block started (a hit before it is not blocked)
	lockUntil: number, -- no new actions until (feint endlag)
	armorFrom: number,
	armor: Armor,
	move: ActiveMove?,
	guard: GuardState,
	combo: { hits: number, untilT: number }, -- victim-owned combo counter
}

---------------------------------------------------------------------------------------------
-- Resolve (the pure half of applyHit)
---------------------------------------------------------------------------------------------
export type MomentKind = "CounterHit" | "WhiffPunish" | "Parry" | "GuardBreak"

export type Stun = { state: State, duration: number }

export type Resolution = {
	outcome: Outcome,
	damage: number, -- % of max HP, after combo scaling, counter bonus and armor dr
	posture: number, -- victim posture after the hit
	armor: Armor, -- victim armor after the hit
	victimStun: Stun?,
	attackerStun: Stun?,
	knockback: { strength: number, up: number }?,
	attackerOutcome: Outcome3?, -- recovery row for the attacker (nil = leave as is)
	moment: MomentKind?,
	hooks: { vfx: string, sfx: string },
	comboHits: number, -- victim combo length after this hit
}

return {}
```

### Tuning.luau
```lua
--!strict
-- Tuning.luau  ->  ReplicatedStorage/Shared/Combat/Tuning.luau
-- System-wide numbers (not per move). Values are the vault's 2026-11-05 consistency-pass values.
-- Each line names the note that owns the number; change it there first, then here.
-- Public on purpose (frame data is fine to expose). Anti-cheat thresholds go in ServerStorage instead.

local FRAME = 1 / 60

local Tuning = {
	FRAME = FRAME,

	-- Move data rules (Combat Balancing Numbers, Top 50 Rules 16-19, 36)
	-- 11 f at 60 fps = 0.1833 s. The validator checks the hit FRAME: the first 60 fps frame at or after
	-- startup / speed, so the vault's 0.18 s fist and dagger hits land on f11 and pass (Top 50 Rules 36,
	-- Weapon Movesets - Full Data). Decided 2026-11-05; was 0.18 compared to the raw time.
	MIN_HIT_FRAME = 11 * FRAME,
	FASTEST_DEFENDER_M1 = 0.18, -- fist / dagger M1 hit time used by the trap-or-gap rule
	PUNISH_LIMIT = -0.23, -- tier >= 2: blockstun - recovery.block <= -(0.18 + 0.05)
	TRUE_COMBO_MARGIN = 0.10, -- hitstun >= gap to next hit + 0.1 s
	JITTER_BAND = 0.06, -- blocked gaps within +-0.06 s of FASTEST_DEFENDER_M1 are forbidden

	-- Parry and feint (Choosing Parry and Feint Values for Roblox, Ping and Parry Fairness)
	PARRY_WINDOW = 0.20,
	PARRY_GRACE_BASE = 0.05, -- grace = base + half the smoothed RTT ...
	PARRY_GRACE_MAX = 0.10, -- ... capped, so the window is 0.25-0.30 s in total
	PARRY_WHIFF_COOLDOWN = 1.0, -- from the press; refunded on success
	AUTO_PARRY_AFTER_SUCCESS = 0.35,
	PARRY_ATTACKER_STUN = 0.40,
	PARRY_POSTURE_REFUND = 10, -- defender posture back on a parry (Block Parry and Posture sketch; rule of thumb)
	FEINT_LOCKOUT = 0.25, -- feints close this long before the server hit
	FEINT_ENDLAG = 0.15,
	FEINT_COOLDOWN = 1.5,

	-- Block and posture (Block Parry and Posture)
	BLOCK_HALF_ANGLE = 105, -- degrees, 90-120 range
	POSTURE_MAX = 100,
	POSTURE_REGEN_DELAY = 1.2,
	POSTURE_REGEN_RATE = 15, -- per second, paused while blocking
	GUARD_BREAK_STUN = 1.0, -- "about 1 s" (Deepwoken measures 1.05)

	-- Counter-hits, clashes, combo scaling (Clashes Trades and Attack Priority, Combo Scaling Resets and Air Combos)
	CLASH_WINDOW = 0.05,
	CLASH_REBOUND = 0.30, -- equal freeze for both sides after a clash (0.25-0.35 s)
	HIT_HOLDBACK = 0.05, -- server resolves a hit this long after its time, so a mirror hit inside the
	-- clash window is in the same batch (open decision: 0 = faster confirms, no clash ladder)
	COUNTER_HITSTUN_BONUS = 0.05,
	PUNISH_HITSTUN_BONUS = 0.10,
	COMBO_SCALE = 0.92, -- per hit already in the combo
	COMBO_FLOOR = 0.40,
	COMBO_RESET = 1.2, -- combo ends after this long without a hit (ComboTracker DROP_AFTER, M1 chain resetAfter)
	-- Hitstun decay (Combo Scaling Resets and Air Combos, Stun Hitstun and Knockback). Every landed hit in the
	-- victim's combo counts, starters and skills included: hitstun x max(FLOOR, DECAY ^ hitsAlreadyInCombo).
	HITSTUN_DECAY = 0.93,
	HITSTUN_FLOOR = 0.50,
	-- Design rule: every M1 chain stays a true combo after this many starter hits before M1 1.
	-- MoveRegistry.validate checks chains with it (override per call for stricter checks).
	CHAIN_STARTER_HITS = 1,

	-- M1 chain (M1 Combo System, Input Buffering Cancels and Feints)
	INPUT_BUFFER = 0.15, -- client: one buffered press, the latest
	M1_BANK = 0.25, -- server: an early press up to this much is pushed back, not refused

	-- Latency (Server Validation and Lag Compensation, Ping and Parry Fairness, Client Prediction of Combat Feedback)
	ATTACKER_LEAD_CAP = 0.06,
	REWIND_CAP = 0.25,
	HISTORY_SECONDS = 1.0,
	ECHO_WINDOW = 0.35,
	VFX_MAX_AGE = 0.30,
	COOLDOWN_TOLERANCE = 0.95,

	-- Dodge (Dodge Dash and I-frames); M1 milestone values
	ROLL_IFRAMES = 0.30, -- 0.25-0.35 s
	ROLL_DURATION = 0.40, -- rule of thumb: i-frames plus a short tail
	DASH_COOLDOWN = 2.0, -- 1.5-3 s
}

return table.freeze(Tuning)
```

### MoveData.luau (sample)
```lua
--!strict
-- MoveData.luau  ->  ReplicatedStorage/Shared/Combat/MoveData.luau
-- SAMPLE data: the fist M1 chain from M1 Combo System and one heavy from Combat Balancing Numbers.
-- In the real project this file is GENERATED from the sheet (Spreadsheet to Luau Move Data Pipeline);
-- hand-edit only until the exporter exists. Raw tables: MoveRegistry validates, then deep-freezes.
-- Animation ids are placeholders.
local Types = require("./Types")

local function box(w: number, h: number, d: number, ahead: number): Types.HitShape
	return { kind = "Box", size = { x = w, y = h, z = d }, offset = { x = 0, y = 0, z = -ahead } }
end

-- Fist M1 step. hitTime 0.18 links / 0.30 finisher, blockstun 0.20 links / 0.30 finisher.
-- Hitstun 0.45 / 0.48 / 0.71 (Revised 2026-11-05): each link stays a true combo after ONE starter hit with
-- x0.93 decay per hit already in the combo (0.419 / 0.415 / 0.571 vs 0.40 / 0.40 / 0.56 needed).
-- Damage 2.5 / 2.5 / 3 / 4 = 12 raw, 10.4 after x0.92 scaling (inside the 8-12 % string target).
-- Posture 10 links / 15 finisher; box 4.5 x 5 x 5, 3 ahead links / 5 x 5 x 6, 2.5 ahead finisher (both far edge 5.5).
-- Revised 2026-11-05: finisher posture and box aligned to Weapon Movesets - Full Data (were 10 and the link box).
local function m1(n: number, at: number, hitstun: number, damage: number, kb: number, rec: { hit: number, block: number, whiff: number }, blockstun: number, posture: number?, shape: Types.HitShape?): Types.MoveDef
	return {
		id = `fist_m1_{n}`,
		name = `Fist M1 {n}`,
		schema = 1,
		anim = { id = `rbxassetid://100010{n}`, speed = 1 },
		startup = at,
		recovery = rec,
		cooldown = 0, -- M1 pacing comes from the chain's minGap bank, not a cooldown
		cost = { stamina = 0 },
		maxRange = 8,
		tags = { "Melee", "Parryable" },
		hits = {
			{
				marker = "Hit",
				at = at,
				shape = shape or box(4.5, 5, 5, 3), -- close reach tier: far edge 5.5 studs
				damage = damage,
				posture = posture or 10,
				hitstun = hitstun,
				blockstun = blockstun,
				knockback = { strength = kb, up = 0 },
				hooks = { vfx = `fist_m1_{n}_hit`, sfx = `fist_m1_{n}_hit` }, -- hook ids = <move id>_<beat>; the SFX registry maps them to the bank fist_hit_light
			},
		},
		cancels = {},
		windows = {},
	}
end

local moves: { [string]: Types.MoveDef } = {
	fist_m1_1 = m1(1, 0.18, 0.45, 2.5, 3, { hit = 0.20, block = 0.20, whiff = 0.30 }, 0.20),
	fist_m1_2 = m1(2, 0.18, 0.48, 2.5, 3, { hit = 0.20, block = 0.20, whiff = 0.30 }, 0.20),
	fist_m1_3 = m1(3, 0.18, 0.71, 3, 3, { hit = 0.20, block = 0.20, whiff = 0.30 }, 0.20),
	fist_m1_4 = m1(4, 0.30, 0.60, 4, 22, { hit = 0.35, block = 0.45, whiff = 0.55 }, 0.30, 15, box(5, 5, 6, 2.5)), -- finisher: -0.15 on block, exempt (pushback); far edge 5.5

	fist_heavy = {
		id = "fist_heavy",
		name = "Fist Heavy",
		schema = 1,
		anim = { id = "rbxassetid://1000110", speed = 1 },
		startup = 0.55, -- hit f33 (Styl Recipe - Heavy); >= 0.46 s: parryable on reaction at 150 ms
		recovery = { hit = 0.45, block = 0.55, whiff = 0.65 }, -- on block: 0.25 - 0.55 = -0.30
		cooldown = 2.5,
		cost = { stamina = 0 },
		maxRange = 8,
		tags = { "Melee", "Parryable", "Feintable" },
		hits = {
			{
				marker = "Hit",
				at = 0.55,
				shape = box(5, 6, 5, 3), -- close reach tier: far edge 5.5 studs (was 7 x 6 x 8, 4 ahead = 8.0, mid tier)
				damage = 12,
				posture = 30,
				hitstun = 0.80,
				blockstun = 0.25,
				knockback = { strength = 12, up = 0 },
				hooks = { vfx = "fist_heavy_hit", sfx = "fist_heavy_hit" }, -- hook id; the SFX registry maps it to the bank fist_hit_heavy
			},
		},
		cancels = {},
		windows = { feint = { from = 0, to = 0.30 } }, -- closes 0.25 s before the hit (feint lockout)
		tier = 2,
	},
}

local chains: { [string]: Types.ChainDef } = {
	fist_m1 = {
		id = "fist_m1",
		steps = { "fist_m1_1", "fist_m1_2", "fist_m1_3", "fist_m1_4" },
		minGap = { 0.30, 0.30, 0.34 },
		resetAfter = 1.2,
		finisherCooldown = 1.0,
	},
}

local set: Types.MoveSet = { moves = moves, chains = chains }
return set
```

Frame check on the sample [Vault numbers, computed by the validator, revised 2026-11-05]: with one starter hit counted, link 1→2 has a hit gap of 0.30 s against 0.45 × 0.93 = 0.419 (needs 0.40) and is 0.10 s on block, a clear trap; link 2→3 has 0.48 × 0.93² = 0.415; link 3→finisher has a gap of 0.46 s against 0.71 × 0.93³ = 0.571 (needs 0.56) and is 0.26 s on block, a clear gap. The heavy is 0.25 − 0.55 = **−0.30 s** on block, and its feint closes at 0.30 s, which is 0.25 s before the 0.55 s hit (f33).

### MoveRegistry.luau
```lua
--!strict
-- MoveRegistry.luau  ->  ReplicatedStorage/Shared/Combat/MoveRegistry.luau
-- Pure: validate -> deep-freeze -> publish. Runs under Lune in CI and at server boot.
-- Adapted from MoveValidator (Validating Move Data at Startup) and DeepFreeze (Move Data Schema), plus the
-- framework's game rules: 11 f hit floor, feint lockout, heavy punish limit, true-combo (with hitstun decay
-- after N starter hits) and trap-or-gap chains.
local Types = require("./Types")
local Tuning = require("./Tuning")

type MoveDef = Types.MoveDef
type ChainDef = Types.ChainDef
type MoveSet = Types.MoveSet

local SCHEMA = 1
local EPS = 1e-6

local TAGS: { [string]: boolean } = {
	Melee = true, Projectile = true, Parryable = true, Feintable = true, Unblockable = true,
	GuardBreak = true, HyperArmor = true, HitsAirborne = true, Grab = true,
}

-- Sanity ranges (rule of thumb from Validating Move Data at Startup).
local RANGES: { [string]: { number } } = {
	startup = { 0.05, 1.5 }, recovery = { 0, 2.5 }, cooldown = { 0, 120 }, maxRange = { 0, 200 },
	speed = { 0.25, 3 }, damage = { 0, 60 }, posture = { 0, 100 }, hitstun = { 0, 3 }, blockstun = { 0, 2 },
}

local MoveRegistry = {}
MoveRegistry.SCHEMA = SCHEMA

-- table.freeze is shallow and errors on an already-frozen table, so walk and skip frozen ones.
function MoveRegistry.deepFreeze<T>(t: T): T
	if type(t) == "table" and not table.isfrozen(t :: any) then
		for _, v in t :: any do
			MoveRegistry.deepFreeze(v)
		end
		table.freeze(t :: any)
	end
	return t
end

local function finite(x: number): boolean
	return type(x) == "number" and x == x and x > -math.huge and x < math.huge
end

-- Returns sorted "id: message" strings and the set of ids (moves and "chain:<id>") that failed.
-- starterHits: landed hits before M1 1 that the chain must survive (default Tuning.CHAIN_STARTER_HITS = 1).
function MoveRegistry.validate(set: MoveSet, starterHits: number?): ({ string }, { [string]: boolean })
	local errs: { string } = {}
	local badIds: { [string]: boolean } = {}
	local function bad(id: string, msg: string)
		table.insert(errs, `{id}: {msg}`)
		badIds[id] = true
	end
	local function range(id: string, field: string, key: string, v: number)
		local r = RANGES[key]
		if not finite(v) then
			bad(id, `{field} is not a finite number`)
		elseif r and (v < r[1] or v > r[2]) then
			bad(id, `{field}={v} outside [{r[1]}, {r[2]}]`)
		end
	end

	local moves = set.moves
	for key, m in moves do
		local id = m.id
		if key ~= id then bad(key, `key does not match id {id}`) end
		if m.schema ~= SCHEMA then bad(id, `schema {m.schema}, expected {SCHEMA}`) end
		if not string.match(m.anim.id, "^rbxassetid://%d+$") then bad(id, "anim.id must be rbxassetid://<digits>") end
		range(id, "anim.speed", "speed", m.anim.speed)
		range(id, "startup", "startup", m.startup)
		range(id, "recovery.hit", "recovery", m.recovery.hit)
		range(id, "recovery.block", "recovery", m.recovery.block)
		range(id, "recovery.whiff", "recovery", m.recovery.whiff)
		range(id, "cooldown", "cooldown", m.cooldown)
		range(id, "maxRange", "maxRange", m.maxRange)

		local tier = m.tier or 1
		if not (tier == 1 or tier == 2 or tier == 3 or tier == 4) then bad(id, `tier {tier} must be 1-4`) end

		local tagSet: { [string]: boolean } = {}
		for _, tag in m.tags do
			if not TAGS[tag] then bad(id, `unknown tag {tag}`) end
			tagSet[tag] = true
		end
		if tagSet.Unblockable and tagSet.GuardBreak then bad(id, "Unblockable and GuardBreak together (pick one)") end
		if #m.hits == 0 and not tagSet.Grab then bad(id, "no hits") end

		local last = -math.huge
		local markers: { [string]: boolean } = {}
		for i, h in m.hits do
			local where = `hits[{i}]`
			if h.at < last then bad(id, `{where} not sorted by time`) end
			last = h.at
			if markers[h.marker] then bad(id, `{where} duplicate marker {h.marker}`) end
			markers[h.marker] = true
			range(id, `{where}.damage`, "damage", h.damage)
			range(id, `{where}.posture`, "posture", h.posture)
			range(id, `{where}.hitstun`, "hitstun", h.hitstun)
			range(id, `{where}.blockstun`, "blockstun", h.blockstun)
			if h.shape.kind == "Box" then
				local s = h.shape.size
				if not (s.x > 0 and s.y > 0 and s.z > 0) then bad(id, `{where} box size must be positive`) end
			elseif h.shape.radius <= 0 then
				bad(id, `{where} sphere radius must be positive`)
			end
		end
		if #m.hits > 0 then
			if math.abs(m.hits[1].at - m.startup) > EPS then
				bad(id, `first hit at {m.hits[1].at} but startup is {m.startup}`)
			end
			-- framework rule: no hit earlier than the 11 f floor (Combat Balancing Numbers). The hit lands on the
			-- first 60 fps frame at or after startup / speed, so 0.18 s is f11 and 10/60 s is f10.
			local hitFrame = math.ceil(m.startup / m.anim.speed / Tuning.FRAME - EPS)
			if hitFrame * Tuning.FRAME < Tuning.MIN_HIT_FRAME - EPS then
				bad(id, `startup {m.startup} hits on f{hitFrame}, under the 11 f hit-frame floor`)
			end
			-- framework rule: heavies and above are punishable on block at the last active frame
			local lastHit = m.hits[#m.hits]
			local onBlock = lastHit.blockstun - m.recovery.block
			if tier >= 2 and onBlock > Tuning.PUNISH_LIMIT + EPS then
				bad(id, `tier {tier} is {string.format("%.2f", onBlock)} on block, needs <= {Tuning.PUNISH_LIMIT}`)
			end
		end

		local feint = m.windows.feint
		if tagSet.Feintable and not feint then bad(id, "Feintable without a feint window") end
		if feint and feint.to > m.startup - Tuning.FEINT_LOCKOUT + EPS then
			bad(id, `feint window must close {Tuning.FEINT_LOCKOUT} s before the first hit`)
		end
		for name, w in m.windows :: { [string]: Types.Window } do
			if w.from > w.to then bad(id, `window {name} has from > to`) end
		end
		if tagSet.HyperArmor and not m.windows.armor then bad(id, "HyperArmor without an armor window") end

		for _, c in m.cancels do
			if c.window.from > c.window.to then bad(id, "cancel window from > to") end
			for _, target in c.into do
				if not moves[target] then bad(id, `cancels into unknown move {target}`) end
			end
		end
	end

	-- Chains: true-combo rule and trap-or-gap rule (M1 Combo System, Frame Advantage and Pressure in Roblox Combat).
	-- True combo uses DECAYED hitstun: the link's hit finds `starterHits` + every earlier chain hit already in the
	-- combo, exactly as Resolve applies it (Combo Scaling Resets and Air Combos).
	local F, band = Tuning.FASTEST_DEFENDER_M1, Tuning.JITTER_BAND
	local S = starterHits or Tuning.CHAIN_STARTER_HITS
	if not finite(S) or S < 0 then
		bad("validate", `starterHits {S} must be a number >= 0`)
		S = Tuning.CHAIN_STARTER_HITS
	end
	for key, c in set.chains do
		local prior = S -- landed hits before the current step's first hit
		local cid = `chain:{key}`
		if #c.steps < 2 then bad(cid, "needs at least 2 steps") end
		if #c.minGap ~= #c.steps - 1 then bad(cid, `needs {#c.steps - 1} minGap entries, has {#c.minGap}`) end
		for n = 1, #c.steps - 1 do
			local a, b = moves[c.steps[n]], moves[c.steps[n + 1]]
			local gapStart = c.minGap[n]
			if not a or not b then
				bad(cid, `step {n} or {n + 1} is not a move`)
				continue
			end
			local before = prior
			prior += #a.hits
			if not finite(gapStart) or gapStart <= 0 then
				bad(cid, `minGap[{n}] must be a positive number`)
				continue
			end
			local hitA, hitB = a.hits[#a.hits], b.hits[1]
			if not hitA or not hitB then continue end
			local nextHit = gapStart - hitA.at + hitB.at -- time from hit n to hit n+1
			local priorAtA = before + #a.hits - 1 -- hits already in the combo when hitA lands
			local stun = hitA.hitstun * math.max(Tuning.HITSTUN_FLOOR, Tuning.HITSTUN_DECAY ^ priorAtA)
			if stun < nextHit + Tuning.TRUE_COMBO_MARGIN - EPS then
				bad(cid, string.format("link %d: hitstun %.2f x %.2f^%d = %.3f < %.3f + %.2f after %d starter hit(s) (not a true combo)",
					n, hitA.hitstun, Tuning.HITSTUN_DECAY, priorAtA, stun, nextHit, Tuning.TRUE_COMBO_MARGIN, S))
			end
			local gapOnBlock = nextHit - hitA.blockstun
			if gapOnBlock > F - band + EPS and gapOnBlock < F + band - EPS then
				bad(cid, `link {n}: blocked gap {string.format("%.2f", gapOnBlock)} in the jitter band around {F}`)
			end
		end
	end

	table.sort(errs)
	return errs, badIds
end

export type Registry = {
	set: MoveSet, -- deep-frozen
	disabled: { [string]: boolean }, -- move ids and chain ids the runner must refuse
	errors: { string },
	version: number,
}

local version = 0

-- strict = true (Studio, CI): any error throws. strict = false (live): broken moves are disabled,
-- chains that use a disabled move are disabled, everything else stays playable.
function MoveRegistry.build(raw: MoveSet, strict: boolean, starterHits: number?): Registry
	local errs, badIds = MoveRegistry.validate(raw, starterHits)
	if strict and #errs > 0 then
		error("move data invalid:\n" .. table.concat(errs, "\n"), 2)
	end
	local disabled: { [string]: boolean } = {}
	for id in badIds do
		disabled[id] = true
	end
	for key, c in raw.chains do
		for _, step in c.steps do
			if disabled[step] then
				disabled[`chain:{key}`] = true
			end
		end
	end
	version += 1
	return { set = MoveRegistry.deepFreeze(raw), disabled = disabled, errors = errs, version = version }
end

return MoveRegistry
```

### Timeline.luau
```lua
--!strict
-- Timeline.luau  ->  ReplicatedStorage/Shared/Combat/Timeline.luau
-- Turns one MoveDef into absolute server times for one cast. Pure.
-- Rules: data times are seconds from cast start at base speed (Move Data Schema); an attack-speed
-- multiplier divides them (Hit Timing - Markers vs Timers); the attacker's latency lead is capped
-- (Ping and Parry Fairness); feints close FEINT_LOCKOUT before the first server hit
-- (Choosing Parry and Feint Values for Roblox). Recovery runs from the last hit, per outcome.
local Types = require("./Types")
local Tuning = require("./Tuning")
local Priority = require("./Priority")

type MoveDef = Types.MoveDef
type CastPlan = Types.CastPlan

local Timeline = {}

-- castAt: server time the server accepted the cast (receive time, or the M1 bank's pushed start).
-- speed: attack-speed multiplier (1 = base). attackerOneWay: smoothed one-way latency in seconds.
function Timeline.plan(def: MoveDef, castAt: number, speed: number?, attackerOneWay: number?): CastPlan
	local s = speed or 1
	assert(s > 0 and s == s, "speed must be positive")
	local lead = math.clamp(attackerOneWay or 0, 0, Tuning.ATTACKER_LEAD_CAP)
	local function at(x: number): number
		return castAt + x / s
	end

	local hitTimes: { number } = {}
	for i, h in def.hits do
		hitTimes[i] = math.max(castAt, at(h.at) - lead)
	end
	local first = hitTimes[1] or at(def.startup) - lead
	local last = hitTimes[#hitTimes] or first
	local activeEnd = math.max(last, first + Tuning.FRAME)

	local feintCloseAt: number? = nil
	local feint = def.windows.feint
	if feint then
		feintCloseAt = math.min(at(feint.to), first - Tuning.FEINT_LOCKOUT)
	end

	local armor = Priority.NO_ARMOR
	local armorFrom = 0
	local aw = def.windows.armor
	if aw and table.find(def.tags, "HyperArmor") then
		-- schema 1 only knows one armor kind; schema 2 adds kind/hits/threshold/dr records
		armorFrom = at(aw.from)
		armor = table.freeze({ kind = "Hyper", untilT = at(aw.to), hitsLeft = 0, damageLeft = 0, dr = 1 }) :: Types.Armor
	end

	local iw = def.windows.iframes
	return {
		moveId = def.id,
		token = 0,
		castAt = castAt,
		speed = s,
		lead = lead,
		startupEnd = first,
		activeEnd = activeEnd,
		hitTimes = hitTimes,
		recoveryEnd = {
			hit = activeEnd + def.recovery.hit / s,
			block = activeEnd + def.recovery.block / s,
			whiff = activeEnd + def.recovery.whiff / s,
		},
		feintCloseAt = feintCloseAt,
		armorFrom = armorFrom,
		armor = armor,
		iframes = if iw then { from = at(iw.from), to = at(iw.to) } else nil,
	}
end

-- Which attack phase is this cast in? nil once recovery for `outcome` is over.
function Timeline.phaseAt(plan: CastPlan, outcome: Types.Outcome3, now: number): ("Startup" | "Active" | "Recovery")?
	if now < plan.startupEnd then
		return "Startup"
	elseif now < plan.activeEnd then
		return "Active"
	elseif now < plan.recoveryEnd[outcome] then
		return "Recovery"
	end
	return nil
end

-- Deadline of the phase `now` is in (used as the state machine's stateUntil).
function Timeline.phaseEnd(plan: CastPlan, outcome: Types.Outcome3, now: number): number
	if now < plan.startupEnd then
		return plan.startupEnd
	elseif now < plan.activeEnd then
		return plan.activeEnd
	end
	return plan.recoveryEnd[outcome]
end

function Timeline.canFeint(plan: CastPlan, now: number): boolean
	local close = plan.feintCloseAt
	return close ~= nil and now >= plan.castAt and now <= close
end

return Timeline
```

### StateCore.luau
```lua
--!strict
-- StateCore.luau  ->  ReplicatedStorage/Shared/Combat/StateCore.luau
-- Pure state machine with an injected clock: one primary state, flags, server-time deadlines merged
-- with max, an action token that cancels pending hits. ADAPTED from Combat State Machine (StateRules +
-- CombatState) and the StateCore API in Automated Combat Tests. The server's FighterService is a thin
-- wrapper that passes GetServerTimeNow() and mirrors fields to attributes; the client runs the same
-- canDo against those attributes for its local checks.
-- Change from the sketch: interrupt() uses the MERGED deadline for stateUntil, so a short hit never
-- shortens a longer stun that is already running (the sketch called set(s, duration)).
local Types = require("./Types")
local Timeline = require("./Timeline")
local Priority = require("./Priority")
local Guard = require("./Guard")

type Fighter = Types.Fighter
type State = Types.State
type ActionKind = Types.ActionKind

local StateCore = {}

-- [current state] -> allowed actions (Combat State Machine). Chain pacing, cooldowns and the feint
-- window are checked by their own modules on top of this table.
local ALLOWED: { [State]: { [ActionKind]: boolean } } = {
	Idle = { M1 = true, Heavy = true, Skill = true, Block = true, Parry = true, Dash = true, Jump = true },
	Startup = { Feint = true },
	Active = {},
	Recovery = { M1 = true, Dash = true },
	Blocking = { Parry = true, Dash = true },
	Parrying = {},
	Dashing = { M1 = true, Skill = true },
	Hitstun = {},
	Blockstun = {},
	GuardBroken = {},
	Knocked = {},
	Dead = {},
}
StateCore.ALLOWED = ALLOWED

local UNTIMED: { [State]: boolean } = { Idle = true, Blocking = true, Dead = true }
function StateCore.isTimed(s: State): boolean
	return not UNTIMED[s]
end

function StateCore.new(id: string, maxPosture: number?): Fighter
	return {
		id = id,
		state = "Idle",
		stateUntil = 0,
		stunUntil = 0,
		iframeUntil = 0,
		actionToken = 0,
		voided = {},
		dead = false,
		blockHeld = false,
		blockFrom = math.huge,
		lockUntil = 0,
		armorFrom = 0,
		armor = Priority.NO_ARMOR,
		move = nil,
		guard = Guard.new(maxPosture),
		combo = { hits = 0, untilT = 0 },
	}
end

local function settle(f: Fighter, now: number)
	if f.blockHeld then
		f.state = "Blocking"
		if f.blockFrom == math.huge then
			f.blockFrom = now -- block becomes effective when the fighter is free to block
		end
	else
		f.state = "Idle"
	end
	f.stateUntil = 0
end

local function clearMove(f: Fighter)
	f.move = nil
	f.armor = Priority.NO_ARMOR
	f.armorFrom = 0
end

-- Involuntary ends (interrupt, feint, death) void the current token: its hits scheduled after `now`
-- never land. Voluntary ends (next M1, dash cancel) do not, so a hit already due still resolves.
local function void(f: Fighter, now: number)
	f.voided[f.actionToken] = now
	f.actionToken += 1
end

-- Is a hit from cast `token` at time `at` still allowed to land?
function StateCore.hitLive(f: Fighter, token: number, at: number): boolean
	local v = f.voided[token]
	return v == nil or at < v
end

-- Lazy expiry: call before every read.
function StateCore.tick(f: Fighter, now: number)
	for token, t in f.voided do
		if t < now - 2 then
			f.voided[token] = nil
		end
	end
	if f.dead then
		return
	end
	local mv = f.move
	if mv then
		local phase = Timeline.phaseAt(mv.plan, mv.outcome, now)
		if phase then
			f.state = phase
			f.stateUntil = Timeline.phaseEnd(mv.plan, mv.outcome, now)
			return
		end
		clearMove(f)
		settle(f, now)
		return
	end
	if f.stateUntil > 0 and now >= f.stateUntil then
		settle(f, now)
	end
end

function StateCore.canDo(f: Fighter, kind: ActionKind, now: number): boolean
	StateCore.tick(f, now)
	if f.dead or f.stunUntil > now or f.lockUntil > now then
		return false
	end
	local allowed = ALLOWED[f.state]
	if not (allowed and allowed[kind] == true) then
		return false
	end
	if kind == "Feint" then
		local mv = f.move
		return mv ~= nil and Timeline.canFeint(mv.plan, now)
	end
	return true
end

-- Starts a cast. Returns the new action token (also written into plan.token).
function StateCore.startMove(f: Fighter, def: Types.MoveDef, plan: Types.CastPlan, now: number, seq: number?): number
	f.actionToken += 1
	plan.token = f.actionToken
	f.move = { def = def, plan = plan, outcome = "whiff", nextHit = 1, seq = seq or f.actionToken }
	f.armor = plan.armor
	f.armorFrom = plan.armorFrom
	StateCore.tick(f, now)
	return f.actionToken
end

local RANK: { [Types.Outcome3]: number } = { whiff = 0, block = 1, hit = 2 }

-- The attacker's recovery row follows the best outcome of the cast (hit > block > whiff).
function StateCore.setOutcome(f: Fighter, token: number, outcome: Types.Outcome3)
	local mv = f.move
	if mv and mv.plan.token == token and RANK[outcome] > RANK[mv.outcome] then
		mv.outcome = outcome
	end
end

-- Hit reactions: cancel pending hits, end armor, merge the stun deadline with max.
function StateCore.interrupt(f: Fighter, s: State, duration: number, now: number)
	if f.dead then
		return
	end
	void(f, now)
	clearMove(f)
	f.stunUntil = math.max(f.stunUntil, now + duration)
	f.state = s
	f.stateUntil = f.stunUntil
end

-- Feint or other voluntary cancel: cancel pending hits, short endlag in which nothing can start.
function StateCore.cancel(f: Fighter, now: number, endlag: number)
	void(f, now)
	clearMove(f)
	f.state = "Recovery"
	f.stateUntil = now + endlag
	f.lockUntil = now + endlag
end

-- Block is an intent: holding it while busy makes the fighter block as soon as it is free.
function StateCore.setBlock(f: Fighter, held: boolean, now: number)
	StateCore.tick(f, now)
	f.blockHeld = held
	if not held then
		f.blockFrom = math.huge
		if f.state == "Blocking" then
			f.state = "Idle"
		end
	elseif f.state == "Idle" and not f.dead and f.stunUntil <= now and f.lockUntil <= now then
		f.state = "Blocking"
		f.blockFrom = now
	end
end

function StateCore.startParry(f: Fighter, now: number, duration: number)
	f.state = "Parrying"
	f.stateUntil = now + duration
end

function StateCore.startDash(f: Fighter, now: number, duration: number, iframes: number)
	f.actionToken += 1 -- a dash cancel ends any cast in progress
	clearMove(f)
	f.state = "Dashing"
	f.stateUntil = now + duration
	f.iframeUntil = math.max(f.iframeUntil, now + iframes)
end

function StateCore.kill(f: Fighter, now: number)
	void(f, now)
	clearMove(f)
	f.dead = true
	f.state = "Dead"
	f.stateUntil = 0
end

return StateCore
```

### Guard.luau
```lua
--!strict
-- Guard.luau  ->  ReplicatedStorage/Shared/Combat/Guard.luau
-- Pure defender state: parry window, whiff cooldown, refund, auto-parry, posture and regen.
-- ADAPTED from the Guard sketch in Block Parry and Posture, with the clock injected and the
-- current values: base window 0.20 s + grace (0.05 s + half the smoothed RTT, capped at 0.10 s),
-- whiff cooldown 1.0 s refunded on success, auto-parry 0.35 s after a success
-- (Choosing Parry and Feint Values for Roblox, Ping and Parry Fairness).
-- Block / parry / guard-break DECISIONS are made by Priority.contact; this module only holds state.
local Types = require("./Types")
local Tuning = require("./Tuning")

type GuardState = Types.GuardState

local Guard = {}

function Guard.new(maxPosture: number?): GuardState
	return {
		parryFrom = -math.huge,
		parryUntil = 0,
		parryReadyAt = 0,
		posture = 0,
		maxPosture = maxPosture or Tuning.POSTURE_MAX,
		lastPostureHit = -math.huge,
	}
end

-- rtt: the defender's SMOOTHED round trip in seconds (server-side estimate, clamped by the caller).
function Guard.graceFor(rtt: number): number
	local r = if rtt == rtt and rtt > 0 then math.min(rtt, 2) else 0
	return math.min(Tuning.PARRY_GRACE_BASE + r / 2, Tuning.PARRY_GRACE_MAX)
end

-- Opens the window at SERVER RECEIVE TIME. Returns false while the whiff cooldown runs.
function Guard.pressParry(g: GuardState, now: number, rtt: number): boolean
	if now < g.parryReadyAt then
		return false
	end
	g.parryFrom = now
	g.parryUntil = now + Tuning.PARRY_WINDOW + Guard.graceFor(rtt)
	g.parryReadyAt = now + Tuning.PARRY_WHIFF_COOLDOWN
	return true
end

-- Is the window open at time t (a hit's scheduled server time)?
function Guard.parryOpenAt(g: GuardState, t: number): boolean
	return g.parryFrom <= t and t < g.parryUntil
end

function Guard.onParried(g: GuardState, now: number)
	g.parryReadyAt = now -- success refunds the whiff cooldown
	g.parryUntil = math.max(g.parryUntil, now + Tuning.AUTO_PARRY_AFTER_SUCCESS)
	g.parryFrom = math.min(g.parryFrom, now)
	g.posture = math.max(0, g.posture - Tuning.PARRY_POSTURE_REFUND)
end

function Guard.setPosture(g: GuardState, value: number, now: number)
	if value ~= g.posture then
		g.lastPostureHit = now -- a block raising it, or a guard break resetting it, both delay regen
	end
	g.posture = math.clamp(value, 0, g.maxPosture)
end

function Guard.regen(g: GuardState, now: number, dt: number, blocking: boolean)
	if not blocking and g.posture > 0 and now - g.lastPostureHit >= Tuning.POSTURE_REGEN_DELAY then
		g.posture = math.max(0, g.posture - Tuning.POSTURE_REGEN_RATE * dt)
	end
end

return Guard
```

### Priority.luau
```lua
--!strict
-- Priority.luau  ->  ReplicatedStorage/Shared/Combat/Priority.luau
-- Pure armor, invulnerability, counter-hit and exchange rules. No engine calls.
-- ADAPTED from the tested module in Clashes Trades and Attack Priority (Lune 0.10.5, 2026-11-05).
-- Changes: types now come from Types.luau, CLASH_WINDOW from Tuning.luau. The logic is unchanged.
local Types = require("./Types")
local Tuning = require("./Tuning")

export type HitKind = Types.HitKind
export type Tier = Types.Tier
export type ArmorKind = Types.ArmorKind
export type Phase = Types.Phase
export type Armor = Types.Armor
export type Victim = Types.Victim
export type Hit = Types.Hit
export type Outcome = Types.Outcome
export type Contact = Types.Contact
export type Swing = Types.Swing
export type Verdict = Types.Verdict
export type Event = Types.Event

local Priority = {}

Priority.NO_ARMOR = table.freeze({ kind = "None", untilT = 0, hitsLeft = 0, damageLeft = 0, dr = 1 }) :: Armor
Priority.COUNTER_MULT = 1.1 -- hit during the victim's startup or active time
Priority.PUNISH_MULT = 1.2 -- hit during the victim's recovery
Priority.CLASH_WINDOW = Tuning.CLASH_WINDOW
local EPS = 1e-6 -- 1.05 - 1 is 0.05000000000000004 in doubles; without this the window edge flips

local function invulnTo(v: Victim, h: Hit): boolean
	local deadline = if h.kind == "Strike" then v.invuln.strike
		elseif h.kind == "Throw" then v.invuln.throw
		else v.invuln.projectile
	return deadline > h.now
end

local function armorActive(a: Armor, now: number): boolean
	return a.kind ~= "None" and now < a.untilT
end

-- Can the armor take this hit without the victim being interrupted? Returns (absorbs, newArmor).
function Priority.absorb(a: Armor, h: Hit): (boolean, Armor)
	if not armorActive(a, h.now) or a.kind == "Reduction" then
		return false, a
	end
	if h.kind == "Throw" then
		return false, a -- throws ignore armor
	end
	if a.kind == "TrueHyper" then
		return true, a
	end
	if h.tags.ArmorBreak then
		return false, Priority.NO_ARMOR
	end
	if a.kind == "Hyper" then
		return true, a
	elseif a.kind == "Hits" then
		if a.hitsLeft >= 1 then
			return true, table.freeze({ kind = a.kind, untilT = a.untilT, hitsLeft = a.hitsLeft - 1, damageLeft = a.damageLeft, dr = a.dr })
		end
		return false, Priority.NO_ARMOR
	elseif a.kind == "Threshold" then
		if h.damage <= a.damageLeft then
			return true, table.freeze({ kind = a.kind, untilT = a.untilT, hitsLeft = a.hitsLeft, damageLeft = a.damageLeft - h.damage, dr = a.dr })
		end
		return false, Priority.NO_ARMOR
	end
	return false, a
end

local function result(outcome: Outcome, damage: number, stun: boolean, posture: number, armor: Armor): Contact
	return { outcome = outcome, damage = damage, stun = stun, posture = posture, armor = armor }
end

-- One hit against one victim. Order: dead, invulnerability (per kind), throw, parry, block, armor, hit.
function Priority.contact(v: Victim, h: Hit): Contact
	local p, a = v.posture, v.armor
	if v.dead then return result("Ignored", 0, false, p, a) end
	if invulnTo(v, h) then return result("Invulnerable", 0, false, p, a) end

	if h.kind == "Throw" then
		return result("Thrown", h.damage, true, p, Priority.NO_ARMOR)
	end

	if v.parryUntil > h.now and h.front and not h.tags.Unparryable then
		return result("Parried", 0, false, p, a)
	end

	if v.blocking and h.front and not h.tags.Unblockable then
		if h.tags.GuardBreak or p + h.postureDmg >= v.maxPosture then
			return result("GuardBreak", 0, true, 0, a)
		end
		return result("Blocked", 0, true, p + h.postureDmg, a)
	end

	local reduced = if armorActive(a, h.now) then h.damage * a.dr else h.damage
	local absorbs, newArmor = Priority.absorb(a, h)
	if absorbs then
		return result("Armored", reduced, false, p, newArmor)
	end
	if armorActive(a, h.now) and a.kind ~= "Reduction" then
		return result("ArmorBroken", h.damage, true, p, newArmor)
	end

	if v.phase == "Startup" or v.phase == "Active" then
		return result("CounterHit", reduced * Priority.COUNTER_MULT, true, p, a)
	elseif v.phase == "Recovery" then
		return result("PunishCounter", reduced * Priority.PUNISH_MULT, true, p, a)
	end
	return result("Hit", reduced, true, p, a)
end

-- Two characters hitting each other. Returns the verdict for A's hit and for B's hit.
function Priority.exchange(a: Swing, b: Swing): (Verdict, Verdict)
	if math.abs(a.at - b.at) <= Priority.CLASH_WINDOW + EPS then
		if a.absorbs or b.absorbs then
			return "Proceed", "Proceed"
		end
		if a.tier == b.tier then
			if a.tier >= 2 then return "Clash", "Clash" end
			return "Proceed", "Proceed"
		end
		if a.tier > b.tier then return "Proceed", "Cancel" end
		return "Cancel", "Proceed"
	end
	if a.at < b.at then
		return "Proceed", if b.absorbs then "Proceed" else "Cancel"
	end
	return if a.absorbs then "Proceed" else "Cancel", "Proceed"
end

local function before(x: Event, y: Event): boolean
	if x.at ~= y.at then return x.at < y.at end
	if x.tier ~= y.tier then return x.tier > y.tier end
	return x.id < y.id
end

-- All hits queued in one server step, resolved in an order that never depends on arrival order.
function Priority.resolveStep(events: { Event }): { [string]: Verdict }
	local list = table.clone(events)
	table.sort(list, before)
	local verdict: { [string]: Verdict } = {}
	local stunnedAt: { [string]: number } = {}
	local reboundAt: { [string]: number } = {}

	local function interrupted(who: string, t: number): boolean
		local s, r = stunnedAt[who], reboundAt[who]
		if r ~= nil and r <= t then return true end
		return s ~= nil and s < t - Priority.CLASH_WINDOW - EPS
	end
	local function stun(who: string, t: number)
		local s = stunnedAt[who]
		stunnedAt[who] = if s then math.min(s, t) else t
	end

	for i, e in list do
		if verdict[e.id] then continue end
		if interrupted(e.attacker, e.at) then
			verdict[e.id] = "Cancel"
			continue
		end
		local mirror: Event? = nil
		for j = i + 1, #list do
			local f = list[j]
			if f.at - e.at > Priority.CLASH_WINDOW + EPS then break end
			if not verdict[f.id] and f.attacker == e.victim and f.victim == e.attacker
				and not interrupted(f.attacker, f.at) then
				mirror = f
				break
			end
		end
		if mirror then
			local va, vb = Priority.exchange(
				{ at = e.at, tier = e.tier, absorbs = mirror.victimAbsorbs },
				{ at = mirror.at, tier = mirror.tier, absorbs = e.victimAbsorbs }
			)
			verdict[e.id], verdict[mirror.id] = va, vb
			if va == "Clash" then
				reboundAt[e.attacker] = e.at
				reboundAt[mirror.attacker] = mirror.at
			end
			if va == "Proceed" and not e.victimAbsorbs then stun(e.victim, e.at) end
			if vb == "Proceed" and not mirror.victimAbsorbs then stun(mirror.victim, mirror.at) end
		else
			verdict[e.id] = "Proceed"
			if not e.victimAbsorbs then stun(e.victim, e.at) end
		end
	end
	return verdict
end

return Priority
```

### Resolve.luau
```lua
--!strict
-- Resolve.luau  ->  ReplicatedStorage/Shared/Combat/Resolve.luau
-- The pure half of the ONE applyHit (Top 50 Rules 2): build Victim/Hit from the server's own Fighter
-- records and the frozen move, ask Priority.contact (i-frames -> parry -> block/posture -> armor -> hit),
-- then turn the Contact into consequences: stuns, combo scaling, hitstun decay, counter bonus, moments, hooks.
-- commit() writes the result back into the Fighter records. The Roblox wrapper then mirrors attributes
-- and calls Bodies / FX / moments; it never decides anything itself.
-- Replaces the earlier Resolve sketch in Automated Combat Tests (that module's order is kept by Priority).
local Types = require("./Types")
local Tuning = require("./Tuning")
local Priority = require("./Priority")
local StateCore = require("./StateCore")
local Guard = require("./Guard")
local Timeline = require("./Timeline")

type Fighter = Types.Fighter
type Resolution = Types.Resolution

export type HitContext = {
	at: number, -- the hit's scheduled server time (contact is judged at this time)
	attacker: Fighter,
	victim: Fighter,
	def: Types.MoveDef,
	hitIndex: number,
	token: number, -- the attacker's cast token
	front: boolean, -- facing check from the Roblox side (victim's server CFrame, BLOCK_HALF_ANGLE)
	-- set by CombatCore when the victim's own hit met this one inside the clash window:
	-- "trade" = both landed (no counter bonus either way), "won" = this one won the exchange
	-- (at most a CounterHit, never a PunishCounter for being 0.02 s later)
	exchange: ("trade" | "won")?,
}

local Resolve = {}

-- Victim phase at time t, from its cast plan (historical, so the hold-back does not change it).
function Resolve.phaseAt(f: Fighter, t: number): Types.Phase
	if f.stunUntil > t then
		return "Stunned"
	end
	local mv = f.move
	if mv then
		local p = Timeline.phaseAt(mv.plan, mv.outcome, t)
		if p then
			return p
		end
	end
	return "Idle"
end

function Resolve.comboScale(f: Fighter, t: number): (number, number)
	local hits = if t < f.combo.untilT then f.combo.hits else 0
	return math.max(Tuning.COMBO_FLOOR, Tuning.COMBO_SCALE ^ hits), hits
end

-- Hitstun multiplier for a hit that finds `hits` landed hits already in the victim's combo.
-- Every landed hit counts (starter, M1s, skills, any attacker): the counter is the victim's.
function Resolve.hitstunScale(hits: number): number
	return math.max(Tuning.HITSTUN_FLOOR, Tuning.HITSTUN_DECAY ^ hits)
end

local function tagSetOf(def: Types.MoveDef): { [string]: boolean }
	local s: { [string]: boolean } = {}
	for _, t in def.tags do
		s[t] = true
	end
	return s
end

function Resolve.buildHit(ctx: HitContext, scale: number): Types.Hit
	local def = ctx.def
	local h = def.hits[ctx.hitIndex]
	local tags = tagSetOf(def)
	return {
		now = ctx.at,
		kind = if tags.Grab then "Throw" elseif tags.Projectile then "Projectile" else "Strike",
		tier = def.tier or 1,
		front = ctx.front,
		damage = h.damage * scale,
		postureDmg = h.posture,
		tags = {
			Unblockable = tags.Unblockable == true,
			GuardBreak = tags.GuardBreak == true,
			Unparryable = tags.Parryable ~= true, -- schema 1 marks parryable moves, not unparryable ones
		},
	}
end

function Resolve.victimArmorAt(v: Fighter, t: number): Types.Armor
	return if t >= v.armorFrom then v.armor else Priority.NO_ARMOR
end

function Resolve.buildVictim(v: Fighter, t: number, exchange: ("trade" | "won")?): Types.Victim
	local g = v.guard
	local phase = Resolve.phaseAt(v, t)
	if exchange == "trade" and phase ~= "Stunned" then
		phase = "Idle"
	elseif exchange == "won" and phase == "Recovery" then
		phase = "Active"
	end
	local blocking = (v.state == "Blocking" or v.state == "Blockstun") and v.blockFrom <= t
	return {
		dead = v.dead,
		invuln = { strike = v.iframeUntil, throw = v.iframeUntil, projectile = v.iframeUntil },
		parryUntil = if Guard.parryOpenAt(g, t) then g.parryUntil else 0,
		blocking = blocking,
		posture = g.posture,
		maxPosture = g.maxPosture,
		armor = Resolve.victimArmorAt(v, t),
		phase = phase,
	}
end

function Resolve.applyHit(ctx: HitContext): Resolution
	local t = ctx.at -- the caller ticked both fighters at the real server time already
	local h = ctx.def.hits[ctx.hitIndex]
	local scale, comboHits = Resolve.comboScale(ctx.victim, t)
	local c = Priority.contact(Resolve.buildVictim(ctx.victim, t, ctx.exchange), Resolve.buildHit(ctx, scale))

	local res: Resolution = {
		outcome = c.outcome,
		damage = c.damage,
		posture = c.posture,
		armor = c.armor,
		victimStun = nil,
		attackerStun = nil,
		knockback = nil,
		attackerOutcome = nil,
		moment = nil,
		hooks = h.hooks,
		comboHits = comboHits,
	}
	local o = c.outcome
	if o == "Parried" then
		res.attackerStun = { state = "Hitstun", duration = Tuning.PARRY_ATTACKER_STUN }
		res.moment = "Parry"
	elseif o == "Blocked" then
		res.victimStun = { state = "Blockstun", duration = h.blockstun }
		res.attackerOutcome = "block"
	elseif o == "GuardBreak" then
		res.victimStun = { state = "GuardBroken", duration = Tuning.GUARD_BREAK_STUN }
		res.attackerOutcome = "block"
		res.moment = "GuardBreak"
	elseif o == "Armored" then
		res.attackerOutcome = "hit" -- connected, but no stun and no combo count
	elseif o == "Thrown" or o == "Hit" or o == "ArmorBroken" or o == "CounterHit" or o == "PunishCounter" then
		local bonus = if o == "CounterHit" then Tuning.COUNTER_HITSTUN_BONUS
			elseif o == "PunishCounter" then Tuning.PUNISH_HITSTUN_BONUS
			else 0
		-- decay the move's hitstun by the hits already in the combo; the counter-hit bonus is added undecayed
		res.victimStun = { state = "Hitstun", duration = h.hitstun * Resolve.hitstunScale(comboHits) + bonus }
		res.knockback = if h.knockback.strength > 0 then h.knockback else nil
		res.attackerOutcome = "hit"
		res.comboHits = comboHits + 1
		res.moment = if o == "CounterHit" then "CounterHit" elseif o == "PunishCounter" then "WhiffPunish" else nil
	end
	-- "Ignored" / "Invulnerable": nothing changes; the attacker keeps its whiff recovery
	return res
end

function Resolve.commit(ctx: HitContext, res: Resolution)
	local t, a, v = ctx.at, ctx.attacker, ctx.victim
	Guard.setPosture(v.guard, res.posture, t)
	v.armor = res.armor
	if res.outcome == "Parried" then
		Guard.onParried(v.guard, t)
	end
	if res.victimStun then
		StateCore.interrupt(v, res.victimStun.state, res.victimStun.duration, t)
	end
	if res.comboHits > (if t < v.combo.untilT then v.combo.hits else 0) then
		v.combo.hits = res.comboHits
		v.combo.untilT = t + Tuning.COMBO_RESET
	end
	if res.attackerStun then
		StateCore.interrupt(a, res.attackerStun.state, res.attackerStun.duration, t)
	elseif res.attackerOutcome then
		StateCore.setOutcome(a, ctx.token, res.attackerOutcome)
	end
end

return Resolve
```

### HitQueue.luau
```lua
--!strict
-- HitQueue.luau  ->  ReplicatedStorage/Shared/Combat/HitQueue.luau
-- Hits are queued when their scheduled time arrives and resolved in sorted batches by
-- Priority.resolveStep, so trades and clashes never depend on remote arrival or task order
-- (Clashes Trades and Attack Priority, section 5). Pure.
-- Rules:
--  * Event ids include the victim (attacker:seq:hit:victim); without it a multi-target hit collides.
--  * Stale hits (cast voided by an interrupt, feint or death before the hit time) are dropped BEFORE
--    resolving, so a feinted or interrupted swing can never pair up as a trade partner.
--  * Liveness is checked once, here. Inside a batch the verdict is final: a trade partner still lands
--    even though the first hit of the pair interrupted its attacker a few ms earlier.
local Types = require("./Types")
local Priority = require("./Priority")

export type Queued = {
	id: string,
	attacker: string,
	victim: string,
	at: number,
	tier: number,
	token: number,
	seq: number, -- the client's action seq (for HitResult / Ack records)
	moveId: string,
	hitIndex: number,
	def: Types.MoveDef, -- the def captured at cast time
}
export type Queue = { items: { Queued } }
export type Drained = { item: Queued, verdict: Types.Verdict }

local EPS = 1e-6

local HitQueue = {}

function HitQueue.new(): Queue
	return { items = {} }
end

function HitQueue.push(q: Queue, item: Queued)
	table.insert(q.items, item)
end

function HitQueue.dropAttacker(q: Queue, attacker: string)
	local keep: { Queued } = {}
	for _, it in q.items do
		if it.attacker ~= attacker then
			table.insert(keep, it)
		end
	end
	q.items = keep
end

-- cutoff: resolve every live hit with at <= cutoff (server now - HIT_HOLDBACK).
-- Mirror hits (victim hitting the attacker back) up to CLASH_WINDOW later join the batch.
function HitQueue.drain(
	q: Queue,
	cutoff: number,
	isLive: (Queued) -> boolean,
	previewAbsorb: (Queued) -> boolean
): { Drained }
	local live: { Queued } = {}
	for _, it in q.items do
		if isLive(it) then
			table.insert(live, it)
		end
	end

	local inBatch: { [string]: boolean } = {}
	local batch: { Queued } = {}
	for _, it in live do
		if it.at <= cutoff then
			inBatch[it.id] = true
			table.insert(batch, it)
		end
	end
	if #batch == 0 then
		q.items = live
		return {}
	end
	local due = table.clone(batch)
	for _, it in live do
		if not inBatch[it.id] then
			for _, d in due do
				if it.attacker == d.victim and it.victim == d.attacker
					and it.at - d.at <= Priority.CLASH_WINDOW + EPS then
					inBatch[it.id] = true
					table.insert(batch, it)
					break
				end
			end
		end
	end

	local events: { Types.Event } = {}
	for _, it in batch do
		table.insert(events, {
			id = it.id, attacker = it.attacker, victim = it.victim,
			at = it.at, tier = it.tier, victimAbsorbs = previewAbsorb(it),
		})
	end
	local verdicts = Priority.resolveStep(events)

	local rest: { Queued } = {}
	for _, it in live do
		if not inBatch[it.id] then
			table.insert(rest, it)
		end
	end
	q.items = rest

	table.sort(batch, function(x: Queued, y: Queued): boolean
		if x.at ~= y.at then return x.at < y.at end
		if x.tier ~= y.tier then return x.tier > y.tier end
		return x.id < y.id
	end)
	local out: { Drained } = {}
	for _, it in batch do
		table.insert(out, { item = it, verdict = verdicts[it.id] })
	end
	return out
end

return HitQueue
```

### M1Chain.luau
```lua
--!strict
-- M1Chain.luau  ->  ReplicatedStorage/Shared/Combat/M1Chain.luau
-- Server-owned M1 step tracker with bank pacing. ADAPTED from M1Tracker in M1 Combo System:
-- clock injected, chain data from ChainDef, finisher lock set by the caller from the real move end.
local Types = require("./Types")
local Tuning = require("./Tuning")

export type Track = { step: number, last: number, nextAllowed: number, lockUntil: number }

local M1Chain = {}

function M1Chain.newTrack(): Track
	return { step = 0, last = -math.huge, nextAllowed = 0, lockUntil = 0 }
end

-- Returns (stepIndex, startAt, isFinisher) or nil when the press must be refused.
-- An early press (up to M1_BANK before nextAllowed) is accepted and its start pushed back,
-- so bunched packets after a lag spike are not eaten.
function M1Chain.tryStep(tr: Track, chain: Types.ChainDef, now: number): (number?, number?, boolean)
	if now < tr.lockUntil then
		return nil, nil, false
	end
	if now - tr.last > chain.resetAfter then
		tr.step = 0
		tr.nextAllowed = 0
	end
	if now < tr.nextAllowed - Tuning.M1_BANK then
		return nil, nil, false
	end
	local startAt = math.max(now, tr.nextAllowed)
	local step = tr.step % #chain.steps + 1
	tr.step = step
	tr.last = now
	local finisher = step == #chain.steps
	if finisher then
		tr.step = 0
		tr.nextAllowed = 0
	else
		tr.nextAllowed = startAt + chain.minGap[step]
	end
	return step, startAt, finisher
end

-- Finisher cooldown runs from the end of the finisher (caller passes that time).
function M1Chain.lockUntil(tr: Track, t: number)
	tr.lockUntil = math.max(tr.lockUntil, t)
end

-- On stun, feint, death: the string starts over.
function M1Chain.reset(tr: Track)
	tr.step = 0
	tr.nextAllowed = 0
end

return M1Chain
```

### CombatCore.luau
```lua
--!strict
-- CombatCore.luau  ->  ReplicatedStorage/Shared/Combat/CombatCore.luau (required by the SERVER only)
-- The whole server combat loop without Roblox: action entry points for players AND NPCs
-- (One Combat Path for Players and NPCs: tryStartMove), cooldowns, M1 chain, feint, parry, block,
-- dash, scheduling hits from the Timeline, batching them through HitQueue/Priority, and the one
-- applyHit (Resolve). The engine-facing bits are injected as Hooks: hitbox query (with rewind),
-- facing check and latency. CombatService (Roblox) is a thin wrapper around this.
local Types = require("./Types")
local Tuning = require("./Tuning")
local Priority = require("./Priority")
local Timeline = require("./Timeline")
local StateCore = require("./StateCore")
local Guard = require("./Guard")
local M1Chain = require("./M1Chain")
local HitQueue = require("./HitQueue")
local Resolve = require("./Resolve")
local MoveRegistry = require("./MoveRegistry")

type Fighter = Types.Fighter
type MoveDef = Types.MoveDef

export type Hooks = {
	-- fighter ids inside hit `hitIndex` of `def` at server time `at` (server box + target rewind)
	targets: (attacker: Fighter, def: MoveDef, hitIndex: number, at: number) -> { string },
	-- is the attacker inside the victim's front arc (BLOCK_HALF_ANGLE) at `at`?
	front: (attacker: Fighter, victim: Fighter, at: number) -> boolean,
	oneWay: (f: Fighter) -> number, -- smoothed one-way latency, seconds (0 for NPCs)
	rtt: (f: Fighter) -> number, -- smoothed round trip, seconds (0 for NPCs)
}

export type HitRecord = {
	item: HitQueue.Queued,
	verdict: Types.Verdict,
	ctx: Resolve.HitContext?,
	res: Types.Resolution?,
}

export type World = {
	registry: MoveRegistry.Registry,
	hooks: Hooks,
	holdback: number,
	fighters: { [string]: Fighter },
	tracks: { [string]: M1Chain.Track },
	readyAt: { [string]: { [string]: number } }, -- fighter -> move -> cooldown end
	feintReadyAt: { [string]: number },
	dashReadyAt: { [string]: number },
	chainOf: { [string]: string }, -- move id -> chain id, for M1 steps
	queue: HitQueue.Queue,
	lastStep: number,
}

local CombatCore = {}

function CombatCore.newWorld(registry: MoveRegistry.Registry, hooks: Hooks, holdback: number?): World
	local chainOf: { [string]: string } = {}
	for cid, c in registry.set.chains do
		for _, step in c.steps do
			chainOf[step] = cid
		end
	end
	return {
		registry = registry,
		hooks = hooks,
		holdback = holdback or Tuning.HIT_HOLDBACK,
		fighters = {},
		tracks = {},
		readyAt = {},
		feintReadyAt = {},
		dashReadyAt = {},
		chainOf = chainOf,
		queue = HitQueue.new(),
		lastStep = 0,
	}
end

-- Live tuning: new casts use the new registry; casts in flight keep the def they captured.
function CombatCore.swapRegistry(w: World, registry: MoveRegistry.Registry)
	w.registry = registry
end

function CombatCore.addFighter(w: World, id: string, maxPosture: number?): Fighter
	local f = StateCore.new(id, maxPosture)
	w.fighters[id] = f
	w.tracks[id] = M1Chain.newTrack()
	w.readyAt[id] = {}
	return f
end

function CombatCore.removeFighter(w: World, id: string)
	HitQueue.dropAttacker(w.queue, id)
	w.fighters[id] = nil
	w.tracks[id] = nil
	w.readyAt[id] = nil
	w.feintReadyAt[id] = nil
	w.dashReadyAt[id] = nil
end

function CombatCore.kill(w: World, id: string, now: number)
	local f = w.fighters[id]
	if f then
		StateCore.kill(f, now)
		HitQueue.dropAttacker(w.queue, id)
	end
end

local function begin(w: World, f: Fighter, def: MoveDef, castAt: number, now: number, seq: number?): Types.CastPlan
	local plan = Timeline.plan(def, castAt, 1, w.hooks.oneWay(f))
	StateCore.startMove(f, def, plan, now, seq)
	return plan
end

-- Skills and heavies. Returns (ok, reason). Reasons are for logs and NPC brains, never shown to players.
function CombatCore.tryStartMove(w: World, id: string, moveId: string, now: number, seq: number?): (boolean, string)
	local f = w.fighters[id]
	if not f then return false, "no fighter" end
	local def = w.registry.set.moves[moveId]
	if not def then return false, "unknown move" end
	if w.registry.disabled[moveId] then return false, "disabled" end
	if w.chainOf[moveId] then return false, "chain step (use tryM1)" end
	local kind: Types.ActionKind = if (def.tier or 1) >= 2 then "Heavy" else "Skill"
	if not StateCore.canDo(f, kind, now) then return false, "state" end
	local ready = w.readyAt[id][moveId] or 0
	if now < ready - (1 - Tuning.COOLDOWN_TOLERANCE) * def.cooldown then return false, "cooldown" end
	begin(w, f, def, now, now, seq)
	w.readyAt[id][moveId] = now + def.cooldown
	return true, "ok"
end

function CombatCore.tryM1(w: World, id: string, chainId: string, now: number, seq: number?): (boolean, string)
	local f = w.fighters[id]
	if not f then return false, "no fighter" end
	local chain = w.registry.set.chains[chainId]
	if not chain then return false, "unknown chain" end
	if w.registry.disabled[`chain:{chainId}`] then return false, "disabled" end
	if not StateCore.canDo(f, "M1", now) then return false, "state" end
	local step, startAt, finisher = M1Chain.tryStep(w.tracks[id], chain, now)
	if not step or not startAt then return false, "pacing" end
	local moveId = chain.steps[step]
	local def = w.registry.set.moves[moveId]
	local plan = begin(w, f, def, startAt, now, seq)
	if finisher then
		M1Chain.lockUntil(w.tracks[id], plan.recoveryEnd.whiff + chain.finisherCooldown)
	end
	return true, moveId
end

function CombatCore.tryFeint(w: World, id: string, now: number): boolean
	local f = w.fighters[id]
	if not f or not StateCore.canDo(f, "Feint", now) then return false end
	if now < (w.feintReadyAt[id] or 0) then return false end
	StateCore.cancel(f, now, Tuning.FEINT_ENDLAG)
	w.feintReadyAt[id] = now + Tuning.FEINT_COOLDOWN
	M1Chain.reset(w.tracks[id])
	return true
end

function CombatCore.tryParry(w: World, id: string, now: number): boolean
	local f = w.fighters[id]
	if not f or not StateCore.canDo(f, "Parry", now) then return false end
	if not Guard.pressParry(f.guard, now, w.hooks.rtt(f)) then return false end
	StateCore.startParry(f, now, Tuning.PARRY_WINDOW)
	return true
end

function CombatCore.setBlock(w: World, id: string, held: boolean, now: number)
	local f = w.fighters[id]
	if f then
		StateCore.setBlock(f, held, now)
	end
end

function CombatCore.tryDash(w: World, id: string, now: number): boolean
	local f = w.fighters[id]
	if not f or not StateCore.canDo(f, "Dash", now) then return false end
	if now < (w.dashReadyAt[id] or 0) then return false end
	StateCore.startDash(f, now, Tuning.ROLL_DURATION, Tuning.ROLL_IFRAMES)
	w.dashReadyAt[id] = now + Tuning.DASH_COOLDOWN
	M1Chain.reset(w.tracks[id])
	return true
end

-- Call once per server frame (Heartbeat). Returns every resolved hit, clash and cancel in order.
function CombatCore.step(w: World, now: number): { HitRecord }
	local dt = if w.lastStep > 0 then math.max(0, now - w.lastStep) else 0
	w.lastStep = now

	-- 1. Expire states, regenerate posture, query every hit whose time has come.
	for id, f in w.fighters do
		StateCore.tick(f, now)
		Guard.regen(f.guard, now, dt, f.state == "Blocking" or f.state == "Blockstun")
		local mv = f.move
		if mv then
			local plan = mv.plan
			while mv.nextHit <= #plan.hitTimes and plan.hitTimes[mv.nextHit] <= now do
				local i = mv.nextHit
				local at = plan.hitTimes[i]
				for _, vid in w.hooks.targets(f, mv.def, i, at) do
					if vid ~= id and w.fighters[vid] then
						HitQueue.push(w.queue, {
							id = `{id}:{mv.seq}:{i}:{vid}`,
							attacker = id, victim = vid, at = at, tier = mv.def.tier or 1,
							token = plan.token, seq = mv.seq, moveId = mv.def.id, hitIndex = i, def = mv.def,
						})
					end
				end
				mv.nextHit += 1
			end
		end
	end

	-- 2. Resolve hits older than the hold-back as one sorted batch.
	local drained = HitQueue.drain(w.queue, now - w.holdback, function(it: HitQueue.Queued): boolean
		local a = w.fighters[it.attacker]
		return a ~= nil and w.fighters[it.victim] ~= nil and StateCore.hitLive(a, it.token, it.at)
	end, function(it: HitQueue.Queued): boolean
		local v = w.fighters[it.victim]
		local a = w.fighters[it.attacker]
		local probe: Resolve.HitContext = {
			at = it.at, attacker = a, victim = v, def = it.def, hitIndex = it.hitIndex, token = it.token, front = true,
		}
		local absorbs = Priority.absorb(Resolve.victimArmorAt(v, it.at), Resolve.buildHit(probe, 1))
		return absorbs
	end)

	-- exchange flag: did the victim's own hit meet this one inside the clash window?
	local function exchangeOf(it: HitQueue.Queued): ("trade" | "won")?
		for _, o in drained do
			local m = o.item
			if m.attacker == it.victim and m.victim == it.attacker
				and math.abs(m.at - it.at) <= Priority.CLASH_WINDOW + 1e-6 then
				return if o.verdict == "Proceed" then "trade" elseif o.verdict == "Cancel" then "won" else nil
			end
		end
		return nil
	end

	local out: { HitRecord } = {}
	for _, d in drained do
		local it = d.item
		local a, v = w.fighters[it.attacker], w.fighters[it.victim]
		if d.verdict == "Proceed" then
			local ctx: Resolve.HitContext = {
				at = it.at, attacker = a, victim = v, def = it.def, hitIndex = it.hitIndex,
				token = it.token, front = w.hooks.front(a, v, it.at), exchange = exchangeOf(it),
			}
			local res = Resolve.applyHit(ctx)
			Resolve.commit(ctx, res)
			if res.victimStun then M1Chain.reset(w.tracks[v.id]) end
			if res.attackerStun then M1Chain.reset(w.tracks[a.id]) end
			table.insert(out, { item = it, verdict = d.verdict, ctx = ctx, res = res })
		elseif d.verdict == "Clash" then
			StateCore.interrupt(a, "Hitstun", Tuning.CLASH_REBOUND, it.at) -- same rebound for both sides
			M1Chain.reset(w.tracks[a.id])
			table.insert(out, { item = it, verdict = d.verdict })
		else
			table.insert(out, { item = it, verdict = d.verdict })
		end
	end
	return out
end

return CombatCore
```

### Test excerpt (`tests/framework.spec.luau`, 34 tests)
```lua
-- (header)
--!strict
-- tests/framework.spec.luau   run from the _framework folder:  lune run tests/framework.spec.luau
-- Pure tests for the Starter Combat Framework core. No Roblox APIs.
local Types = require("../Types")
local Tuning = require("../Tuning")

-- ... helpers: test/eq/near, deepCopy, xorshift32 rng, world(ids, opts) with stub hooks, run(w, t0, t1, each) at 60 Hz ...

test("validator catches six injected bugs", function()
	local b = deepCopy(MoveData)
	b.moves.fist_m1_1.startup = 0.20 -- re-timed without moving the hit
	b.moves.fist_m1_2.hits[1].damage = 0 / 0 -- NaN
	b.moves.fist_heavy.recovery.block = 0.40 -- heavy only -0.15 on block
	b.moves.fist_heavy.windows.feint = { from = 0, to = 0.35 } -- feint open 0.15 s before the hit
	b.moves.fist_m1_1.hits[1].blockstun = 0.12 -- blocked gap 0.30 - 0.12 = 0.18: centre of the jitter band
	b.moves.fist_m1_3.hits[1].hitstun = 0.50 -- no longer combos into the finisher
	local errs = MoveRegistry.validate(b)
	eq(#errs, 6, table.concat(errs, " | "))
end)

test("4-hit chain on an idle dummy is a true combo with x0.92 scaling", function()
	local w = world({ "A", "D" })
	local press = mashChain(w, "A")
	local hits: { CombatCore.HitRecord } = {}
	local gaps = 0
	local now = 1
	while now <= 3 do
		press(now)
		for _, r in CombatCore.step(w, now) do
			if r.res then table.insert(hits, r) end
		end
		if #hits >= 1 and #hits < 4 and StateCore.canDo(w.fighters.D, "M1", now) then
			gaps += 1 -- the true-combo checker: the victim must never be free inside the string
		end
		now += FRAME
	end
	eq(#hits, 4, "four hits landed")
	eq(outcomes(hits), "Hit,Hit,Hit,Hit", "all clean hits")
	near(hits[2].item.at - hits[1].item.at, 0.30, "link gap", 1e-6)
	near(hits[4].item.at - hits[3].item.at, 0.46, "finisher gap", 1e-6)
	near((hits[2].res :: Types.Resolution).damage, 2.5 * 0.92, "2nd hit scaled")
	near((hits[4].res :: Types.Resolution).damage, 4 * 0.92 ^ 3, "finisher scaled")
	eq(gaps, 0, "victim never free between hit 1 and the finisher")
end)

local FIST_HITSTUN = { 0.45, 0.48, 0.71 }

test("decay: a starter counts, and the fist chain is still a true combo after it", function()
	local w = world({ "A", "D" })
	CombatCore.tryStartMove(w, "A", "fist_heavy", 1) -- starter hits at 1.55 (hitstun 0.80, first hit: no decay)
	local presses = 0
	local hits: { CombatCore.HitRecord } = {}
	local gaps = 0
	local now = 1
	while now <= 4 do
		if presses < 4 and CombatCore.tryM1(w, "A", "fist_m1", now) then
			presses += 1
		end
		for _, r in CombatCore.step(w, now) do
			if r.res then
				table.insert(hits, r)
				local m1 = #hits - 1 -- which M1 this is (0 = the starter)
				if r.res.outcome == "Hit" and m1 >= 1 and m1 <= 3 then
					near(((r.res :: Types.Resolution).victimStun :: any).duration, FIST_HITSTUN[m1] * 0.93 ^ m1, `M1 {m1} stun decayed by the starter too`)
				end
			end
		end
		if #hits >= 1 and #hits < 5 and StateCore.canDo(w.fighters.D, "M1", now) then
			gaps += 1 -- the victim must never be free between the starter and the finisher
		end
		now += FRAME
	end
	eq(outcomes(hits), "Hit,Hit,Hit,Hit,Hit", "heavy + 4 M1s")
	eq(gaps, 0, "victim never free between the starter and the finisher")
end)

test("validator: chains are checked with decay after 1 starter hit by default", function()
	eq(#MoveRegistry.validate(MoveData), 0, "sample passes with 1 starter")
	eq(#MoveRegistry.validate(MoveData, 0), 0, "and as a raw string")
	local old = deepCopy(MoveData)
	old.moves.fist_m1_2.hits[1].hitstun = 0.45 -- the pre-2026-11-05 values
	old.moves.fist_m1_3.hits[1].hitstun = 0.65
	eq(#MoveRegistry.validate(old, 0), 0, "old values pass a raw string")
	local errs = MoveRegistry.validate(old)
	eq(#errs, 2, table.concat(errs, " | "))
	assert(string.find(errs[1], "link 2", 1, true) and string.find(errs[2], "link 3", 1, true), table.concat(errs, " | "))
	local two = MoveRegistry.validate(MoveData, 2)
	eq(#two, 3, "two starter hits break every fist link: " .. table.concat(two, " | "))
	assert(string.find(two[3], "0.93^4", 1, true), two[3])
	local neg = MoveRegistry.validate(MoveData, -1)
	assert(#neg >= 1 and string.find(neg[1], "starterHits", 1, true), "negative starterHits rejected")
end)

test("simultaneous M1s trade; simultaneous heavies clash; heavy beats light", function()
	local w = world({ "A", "B" })
	CombatCore.tryM1(w, "A", "fist_m1", 1)
	CombatCore.tryM1(w, "B", "fist_m1", 1.02)
	eq(outcomes(run(w, 1, 2)), "Hit,Hit", "lights trade, no counter bonus on either side")

	local w2 = world({ "A", "B" })
	CombatCore.tryStartMove(w2, "A", "fist_heavy", 1)
	CombatCore.tryStartMove(w2, "B", "fist_heavy", 1.03)
	local c = run(w2, 1, 2.5)
	eq(outcomes(c), "Clash,Clash", "heavies clash")
	near(w2.fighters.A.stunUntil, 1.55 + Tuning.CLASH_REBOUND, "A rebound")
	near(w2.fighters.B.stunUntil, 1.58 + Tuning.CLASH_REBOUND, "B rebound (same length)")

	local w3 = world({ "A", "B" })
	CombatCore.tryM1(w3, "A", "fist_m1", 1.35) -- light hits at 1.53
	CombatCore.tryStartMove(w3, "B", "fist_heavy", 1) -- heavy hits at 1.55
	local r3 = run(w3, 1, 2.5)
	local byAttacker = {}
	for _, r in r3 do byAttacker[r.item.attacker] = if r.res then r.res.outcome else r.verdict end
	eq(byAttacker.A, "Cancel", "light cancelled")
	eq(byAttacker.B, "CounterHit", "heavy proceeds")
end)

-- ... 29 more tests: registry, timeline, StateCore, Guard, Priority shuffle, M1Chain, parry, feint,
--     counter-hit, guard break, block facing, i-frames, hold-back 0, four more decay tests, the 11 f floor,
--     and the 1,000-brawl fuzzer + injected bug ...
```

## 7. Roblox modules [UNTESTED]

> [!warning] Untested
> Strict Luau against documented APIs (`Workspace:GetServerTimeNow`, `Player:GetNetworkPing`, `CFrame:PointToObjectSpace`, `Instance:SetAttribute`, `RunService.Heartbeat`, `CollectionService`). None of it has run in Studio or been type-checked. `NetBatch` writer names follow the record kinds in [[Combat Network Protocol]]; only `impact` and `hitResult` are written out there, so add the others the same way.

### CombatBoot.server.luau
```lua
--!strict
-- ServerScriptService/Combat/CombatBoot.server.luau  (UNTESTED)
-- The only server Script for combat. Order matters: data, core, fighters, remotes, background checks.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Combat")
local MoveData = require(Shared.MoveData)
local MoveRegistry = require(Shared.MoveRegistry)
local CombatService = require(script.Parent.CombatService)
local Intents = require(script.Parent.Intents)
local MoveBootChecks = require(script.Parent.MoveBootChecks)
local CombatRouter = require(ServerScriptService.Net.CombatRouter)
require(ServerScriptService.Net.NetBatch) -- starts its Heartbeat flush

-- 1-2. data: strict in Studio (error), lenient live (disable the broken move only)
local registry = MoveRegistry.build(MoveData, RunService:IsStudio())
for _, line in registry.errors do
	warn(`[CombatBoot] disabled: {line}`) -- and send to your logging
end

-- 3. core + fighters + Heartbeat step
CombatService.start(registry)

-- 5. remotes open last
Intents.register(CombatRouter)

-- 6. engine checks in the background (warn only)
task.spawn(MoveBootChecks.run, registry.set.moves)
```

### FighterService.luau
```lua
--!strict
-- ServerScriptService/Combat/FighterService.luau  (UNTESTED)
-- Maps bodies to CombatCore fighter ids, owns CombatSlot, tracks rewind history and mirrors
-- Fighter fields to the attributes listed in Combat Network Protocol section 9 (server-written,
-- change-only). The server never reads these attributes back: CombatCore's tables are the truth.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Types = require(ReplicatedStorage.Shared.Combat.Types)
local Rewind = require(script.Parent.Rewind)

export type Entry = {
	id: string,
	model: Model,
	player: Player?,
	slot: number,
	root: BasePart,
	humanoid: Humanoid,
}
export type Callbacks = {
	added: (e: Entry) -> (),
	removed: (e: Entry) -> (),
	died: (e: Entry) -> (),
}

local SLOT_REUSE_DELAY = 5 -- s, Combat Network Protocol
local NPC_TAG = "Combatant"

local FighterService = {}

local byId: { [string]: Entry } = {}
local byModel: { [Model]: Entry } = {}
local slotFreeAt: { [number]: number } = {} -- nil = never used, 0 = in use, > 0 = reusable after
local lives: { [number]: number } = {}
local npcCount = 0
local mirrored: { [string]: { [string]: any } } = {}
local cb: Callbacks? = nil

local function takeSlot(isPlayer: boolean): number?
	local lo, hi = if isPlayer then 1 else 64, if isPlayer then 63 else 255
	local t = os.clock()
	for s = lo, hi do
		local freeAt = slotFreeAt[s]
		if freeAt == nil or (freeAt > 0 and t >= freeAt) then
			slotFreeAt[s] = 0
			return s
		end
	end
	return nil
end

local function remove(model: Model)
	local e = byModel[model]
	if not e then return end
	byModel[model] = nil
	byId[e.id] = nil
	mirrored[e.id] = nil
	slotFreeAt[e.slot] = os.clock() + SLOT_REUSE_DELAY
	if cb then cb.removed(e) end
end

local function add(model: Model, player: Player?)
	local root = model:WaitForChild("HumanoidRootPart", 5)
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if not (root and root:IsA("BasePart") and humanoid) or byModel[model] then return end
	local slot = takeSlot(player ~= nil)
	if not slot then
		warn("[FighterService] out of combat slots")
		return
	end
	local id: string
	if player then
		lives[player.UserId] = (lives[player.UserId] or 0) + 1
		id = `u{player.UserId}:{lives[player.UserId]}` -- one id per life: stale hits can't follow a respawn
	else
		npcCount += 1
		id = `npc{npcCount}`
	end
	local e: Entry = { id = id, model = model, player = player, slot = slot, root = root, humanoid = humanoid }
	byId[id] = e
	byModel[model] = e
	mirrored[id] = {}
	model:SetAttribute("CombatSlot", slot)
	Rewind.track(model)
	if cb then cb.added(e) end
	humanoid.Died:Once(function()
		if cb and byModel[model] then cb.died(e) end
	end)
	model.Destroying:Once(function() remove(model) end)
end

function FighterService.start(callbacks: Callbacks)
	cb = callbacks
	local function onPlayer(p: Player)
		p.CharacterAdded:Connect(function(char) add(char, p) end)
		p.CharacterRemoving:Connect(remove)
		if p.Character then task.spawn(add, p.Character, p) end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, p in Players:GetPlayers() do onPlayer(p) end
	Players.PlayerRemoving:Connect(function(p)
		if p.Character then remove(p.Character) end
		lives[p.UserId] = nil
	end)
	CollectionService:GetInstanceAddedSignal(NPC_TAG):Connect(function(inst)
		if inst:IsA("Model") then add(inst, nil) end
	end)
	CollectionService:GetInstanceRemovedSignal(NPC_TAG):Connect(function(inst)
		if inst:IsA("Model") then remove(inst) end
	end)
	for _, inst in CollectionService:GetTagged(NPC_TAG) do
		if inst:IsA("Model") then task.spawn(add, inst, nil) end
	end
end

function FighterService.byId(id: string): Entry? return byId[id] end
function FighterService.byModel(m: Model): Entry? return byModel[m] end
function FighterService.all(): { [string]: Entry } return byId end

local function put(e: Entry, cache: { [string]: any }, key: string, value: any)
	if cache[key] ~= value then
		cache[key] = value
		e.model:SetAttribute(key, value)
	end
end

-- Change-only writes; posture rounded so regen doesn't write every frame.
function FighterService.mirror(f: Types.Fighter)
	local e = byId[f.id]
	local cache = mirrored[f.id]
	if not e or not cache then return end
	put(e, cache, "CombatState", f.state)
	put(e, cache, "CombatStateUntil", f.stateUntil)
	put(e, cache, "StunUntil", f.stunUntil)
	put(e, cache, "ActionLockUntil", f.lockUntil)
	put(e, cache, "IFrameUntil", f.iframeUntil)
	put(e, cache, "ArmorUntil", f.armor.untilT)
	put(e, cache, "Blocking", f.state == "Blocking" or f.state == "Blockstun")
	put(e, cache, "Posture", math.floor(f.guard.posture + 0.5))
	put(e, cache, "ParryUntil", f.guard.parryUntil) -- public on purpose for now: open decision 7
end

return FighterService
```

### CombatService.luau
```lua
--!strict
-- ServerScriptService/Combat/CombatService.luau  (UNTESTED)
-- Owns the CombatCore World. Provides the three hooks (server box + target rewind, facing, ping),
-- steps the loop every Heartbeat, applies results, mirrors attributes. Entry points are shared by
-- player intents and NPC brains (One Combat Path for Players and NPCs).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage.Shared.Combat
local Types = require(Shared.Types)
local Tuning = require(Shared.Tuning)
local CombatCore = require(Shared.CombatCore)
local MoveRegistry = require(Shared.MoveRegistry)
local FighterService = require(script.Parent.FighterService)
local HitEffects = require(script.Parent.HitEffects)
local Rewind = require(script.Parent.Rewind)

export type DefendKind = "Parry" | "BlockStart" | "BlockEnd" | "Dodge"
type LoadoutEntry = { chain: string?, move: string? }

local BODY_RADIUS = 1.0 -- studs added to every hit shape (R6 torso half-width)
local RANGE_SLACK = 6 -- studs: cheap distance cull before the box test
local PING_SMOOTH = 0.05 -- EMA factor per frame: spikes don't count (Ping and Parry Fairness)

-- Slot -> move. Stance Systems Design resolves moveset[weapon][stance][slot]; the starter has one loadout.
local LOADOUT: { [string]: LoadoutEntry } = {
	M1 = { chain = "fist_m1" },
	Heavy = { move = "fist_heavy" },
}

local CombatService = {}
local world: CombatCore.World? = nil
local smoothedRtt: { [Player]: number } = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function rttOf(f: Types.Fighter): number
	local e = FighterService.byId(f.id)
	local p = e and e.player
	return if p then math.clamp(smoothedRtt[p] or 0, 0, 0.3) else 0
end

local function inBox(cf: CFrame, size: Vector3, p: Vector3, pad: number): boolean
	local lp = cf:PointToObjectSpace(p)
	return math.abs(lp.X) <= size.X / 2 + pad
		and math.abs(lp.Y) <= size.Y / 2 + pad
		and math.abs(lp.Z) <= size.Z / 2 + pad
end

local function isFrontal(victimRoot: BasePart, attackerPos: Vector3, halfAngleDeg: number): boolean
	local toAttacker = (attackerPos - victimRoot.Position) * Vector3.new(1, 0, 1)
	if toAttacker.Magnitude < 0.5 then return true end
	local look = victimRoot.CFrame.LookVector * Vector3.new(1, 0, 1)
	return look.Unit:Dot(toAttacker.Unit) >= math.cos(math.rad(halfAngleDeg))
end

local hooks: CombatCore.Hooks = {
	-- Server-detected at the hit time, from the attacker's SERVER root, with the TARGET rewound to
	-- where a player attacker saw it (capped at 0.25 s inside Rewind.viewTime). NPC attackers: no rewind.
	targets = function(attacker: Types.Fighter, def: Types.MoveDef, hitIndex: number, _at: number): { string }
		local a = FighterService.byId(attacker.id)
		if not a then return {} end
		local shape = def.hits[hitIndex].shape
		local cf = a.root.CFrame * CFrame.new(shape.offset.x, shape.offset.y, shape.offset.z)
		local viewT = if a.player then Rewind.viewTime(a.player) else nil
		local out: { string } = {}
		for id, e in FighterService.all() do
			if id == attacker.id or e.humanoid.Health <= 0 then continue end
			local p = if viewT then (Rewind.positionAt(e.model, viewT) or e.root.Position) else e.root.Position
			if (p - a.root.Position).Magnitude > def.maxRange + RANGE_SLACK then continue end
			local inside = false
			if shape.kind == "Box" then
				inside = inBox(cf, Vector3.new(shape.size.x, shape.size.y, shape.size.z), p, BODY_RADIUS)
			else
				inside = (p - cf.Position).Magnitude <= shape.radius + BODY_RADIUS
			end
			if inside then table.insert(out, id) end
		end
		return out
	end,
	-- Victim's own server CFrame (it owns its rotation): favours the defender, the right bias for blocks.
	front = function(attacker: Types.Fighter, victim: Types.Fighter, _at: number): boolean
		local a, v = FighterService.byId(attacker.id), FighterService.byId(victim.id)
		if not a or not v then return false end
		return isFrontal(v.root, a.root.Position, Tuning.BLOCK_HALF_ANGLE)
	end,
	oneWay = function(f: Types.Fighter): number
		return math.clamp(rttOf(f) / 2, 0, 0.15)
	end,
	rtt = rttOf,
}

function CombatService.start(registry: MoveRegistry.Registry)
	local w = CombatCore.newWorld(registry, hooks)
	world = w
	FighterService.start({
		added = function(e) CombatCore.addFighter(w, e.id) end,
		removed = function(e) CombatCore.removeFighter(w, e.id) end,
		died = function(e) CombatCore.kill(w, e.id, now()) end,
	})
	RunService.Heartbeat:Connect(function()
		local t = now()
		for _, p in Players:GetPlayers() do
			local raw = math.clamp(p:GetNetworkPing(), 0, 1) -- round trip, seconds; client-influenced
			local prev = smoothedRtt[p]
			smoothedRtt[p] = if prev then prev + (raw - prev) * PING_SMOOTH else raw
		end
		for _, rec in CombatCore.step(w, t) do
			local ok, err = pcall(HitEffects.apply, w, rec, t)
			if not ok then warn(`[CombatService] HitEffects: {err}`) end
		end
		for _, f in w.fighters do
			FighterService.mirror(f)
		end
	end)
	Players.PlayerRemoving:Connect(function(p) smoothedRtt[p] = nil end)
end

function CombatService.world(): CombatCore.World?
	return world
end

-- Players (through Intents) and NPC brains call the same three functions.
function CombatService.attack(model: Model, slot: string, seq: number?): (boolean, string)
	local w, e = world, FighterService.byModel(model)
	if not w or not e then return false, "no fighter" end
	local entry = LOADOUT[slot]
	if not entry then return false, "slot" end
	local ok, why
	if entry.chain then
		ok, why = CombatCore.tryM1(w, e.id, entry.chain, now(), seq)
	else
		ok, why = CombatCore.tryStartMove(w, e.id, entry.move :: string, now(), seq)
	end
	if ok then
		HitEffects.swingStarted(e, w.fighters[e.id]) -- CombatFx SwingStart to others in range
	end
	return ok, why
end

function CombatService.feint(model: Model): boolean
	local w, e = world, FighterService.byModel(model)
	return w ~= nil and e ~= nil and CombatCore.tryFeint(w, e.id, now())
end

function CombatService.defend(model: Model, kind: DefendKind): boolean
	local w, e = world, FighterService.byModel(model)
	if not w or not e then return false end
	local t = now()
	if kind == "Parry" then
		return CombatCore.tryParry(w, e.id, t)
	elseif kind == "BlockStart" or kind == "BlockEnd" then
		CombatCore.setBlock(w, e.id, kind == "BlockStart", t)
		return true
	end
	return CombatCore.tryDash(w, e.id, t) -- the owning client moves the root; the server audits distance
end

return CombatService
```

### HitEffects.luau
```lua
--!strict
-- ServerScriptService/Combat/HitEffects.luau  (UNTESTED)
-- Applies one resolved record to the Roblox world. Decides nothing: every number came from Resolve.
-- The only place that writes Humanoid.Health for combat.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Types = require(ReplicatedStorage.Shared.Combat.Types)
local CombatCore = require(ReplicatedStorage.Shared.Combat.CombatCore)
local VfxRegistry = require(ReplicatedStorage.Shared.VfxRegistry) -- add id(name): the reverse of `names`
local FighterService = require(script.Parent.FighterService)
local Bodies = require(script.Parent.Bodies)
local MomentServer = require(script.Parent.MomentServer)
local NetBatch = require(ServerScriptService.Net.NetBatch)

local STUN_WALKSPEED = 4 -- 2-6 (Stun Hitstun and Knockback)
local KNOCKBACK_TIME = 0.2

-- HitResult outcome codes from Combat Network Protocol: 1 Hit, 2 Blocked, 3 Parried, 4 Dodged, 5 Rejected
local RESULT_CODE: { [Types.Outcome]: number } = {
	Hit = 1, CounterHit = 1, PunishCounter = 1, ArmorBroken = 1, Armored = 1, Thrown = 1,
	Blocked = 2, GuardBreak = 2, Parried = 3, Invulnerable = 4, Ignored = 5,
}
local REACTION: { [Types.Outcome]: string } = {
	Blocked = "BlockHit", GuardBreak = "GuardBreak", Hit = "HitFront", CounterHit = "HitFront",
	PunishCounter = "HitFront", ArmorBroken = "HitFront", Thrown = "HitFront",
}

local HitEffects = {}

function HitEffects.swingStarted(e: FighterService.Entry, f: Types.Fighter?)
	local mv = f and f.move
	if mv then
		NetBatch.swingStart(e, mv.def.id) -- CombatFx, others in range, caster skipped
	end
end

function HitEffects.apply(_w: CombatCore.World, rec: CombatCore.HitRecord, _now: number)
	local a = FighterService.byId(rec.item.attacker)
	local v = FighterService.byId(rec.item.victim)
	if not a or not v then return end
	local at = rec.item.at
	local res = rec.res
	if not res then
		if rec.verdict == "Clash" then
			NetBatch.impact(NetBatch.inRange(a.root.Position, nil), VfxRegistry.id("Clash"), a.slot, v.slot,
				(a.root.Position + v.root.Position) / 2, at)
		end
		return
	end

	-- 1. HP. Death fires Humanoid.Died -> FighterService -> CombatCore.kill.
	if res.damage > 0 then
		local hum = v.humanoid
		hum.Health = math.max(0, hum.Health - hum.MaxHealth * res.damage / 100)
	end

	-- 2. Bodies: control lock, reaction, knockback. Who owns the body is Bodies' business.
	local vb = Bodies.get(v.model)
	if vb and res.victimStun then
		vb.lockControl(at + res.victimStun.duration, STUN_WALKSPEED)
		vb.reaction(REACTION[res.outcome] or "HitFront")
	end
	if vb and res.knockback then
		local flat = (v.root.Position - a.root.Position) * Vector3.new(1, 0, 1)
		local dir = if flat.Magnitude > 1e-3 then flat.Unit else a.root.CFrame.LookVector
		vb.knockback(a.root.Position, dir * res.knockback.strength + Vector3.yAxis * res.knockback.up, KNOCKBACK_TIME)
	end
	local ab = if res.attackerStun then Bodies.get(a.model) else nil
	if ab and res.attackerStun then
		ab.lockControl(at + res.attackerStun.duration, STUN_WALKSPEED)
		ab.reaction("Parried")
	end

	-- 3. Network: who learns what (Combat Network Protocol, section 4).
	local presetId = VfxRegistry.id(res.hooks.vfx)
	local hitPos = v.root.Position
	if a.player then
		NetBatch.hitResult(a.player, rec.item.seq, v.slot, RESULT_CODE[res.outcome], res.damage, at)
	end
	NetBatch.outcome(v, a, res, presetId, at) -- victim + spectators, reliable
	NetBatch.impact(NetBatch.inRange(hitPos, { a.player, v.player }), presetId, a.slot, v.slot, hitPos, at)
	if res.moment then
		MomentServer.emit(res.moment, hitPos, a.player, v.player, { onlookers = true })
	end
end

return HitEffects
```

### Intents.luau
```lua
--!strict
-- ServerScriptService/Combat/Intents.luau  (UNTESTED)
-- Registers the combat remotes with CombatRouter using the canonical names and verb ids from
-- Combat Network Protocol, validates payloads (types, NaN, allow-lists, seq), calls CombatService
-- and answers with Ack. No game rules here: CombatCore owns state, cooldowns and windows.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local CombatService = require(script.Parent.CombatService)
local NetBatch = require(ServerScriptService.Net.NetBatch)
local Telemetry = require(script.Parent.Telemetry) -- predicted-vs-server mismatch counters (your logging)

local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local HONEYPOT_NAME = require(game:GetService("ServerStorage").CombatSecrets.Names).honeypot -- a plausible name

local VERB_ATTACK, VERB_FEINT, VERB_DEFEND = 1, 2, 3
local DEFEND_KIND: { [number]: CombatService.DefendKind } = { "Parry", "BlockStart", "BlockEnd", "Dodge" }
local SLOTS: { [string]: boolean } = { M1 = true, Heavy = true } -- grows with the loadout
local MAX_TARGETS = 4

local lastSeq: { [Player]: number } = {}

local function int(x: any): boolean
	return typeof(x) == "number" and x == x and x % 1 == 0 and math.abs(x) <= 2 ^ 31
end

local function unit(x: any, flatten: boolean): Vector3?
	if typeof(x) ~= "Vector3" or x.X ~= x.X or x.Y ~= x.Y or x.Z ~= x.Z then return nil end
	local v = if flatten then Vector3.new(x.X, 0, x.Z) else x
	local m = v.Magnitude
	if m < 0.5 or m > 1.5 then return nil end
	return v.Unit
end

local function validateIntent(player: Player, verb: any, seq: any, a1: any, a2: any): { [string]: any }?
	if not int(verb) or not int(seq) or seq <= (lastSeq[player] or 0) then return nil end
	if verb == VERB_ATTACK then
		if typeof(a1) ~= "string" or #a1 > 16 or utf8.len(a1) == nil or not SLOTS[a1] then return nil end
		local aim = unit(a2, false)
		if not aim then return nil end
		return { verb = verb, seq = seq, slot = a1, aim = aim }
	elseif verb == VERB_FEINT then
		if not int(a1) then return nil end
		return { verb = verb, seq = seq, swingSeq = a1 }
	elseif verb == VERB_DEFEND then
		if not int(a1) or DEFEND_KIND[a1] == nil then return nil end
		local dir = if a1 == 4 then unit(a2, true) else nil
		if a1 == 4 and not dir then return nil end
		return { verb = verb, seq = seq, kind = DEFEND_KIND[a1], dir = dir }
	end
	return nil -- verbs 4-12 (Move, Grab, Tech, ...) arrive with their systems
end

local function onIntent(player: Player, p: { [string]: any })
	lastSeq[player] = p.seq
	local char = player.Character
	if not char then return end
	local ok: boolean
	if p.verb == VERB_ATTACK then
		ok = (CombatService.attack(char, p.slot, p.seq))
	elseif p.verb == VERB_FEINT then
		ok = CombatService.feint(char)
	else
		ok = CombatService.defend(char, p.kind)
	end
	NetBatch.ack(player, p.seq, if ok then 0 else 1, 0) -- Ok / Refused, never a reason
end

local function validateClaim(_player: Player, seq: any, targets: any): { [string]: any }?
	if not int(seq) or typeof(targets) ~= "table" or #targets > MAX_TARGETS then return nil end
	local clean: { Model } = {}
	for i, t in targets do
		if typeof(i) ~= "number" or typeof(t) ~= "Instance" or not t:IsA("Model") then return nil end
		table.insert(clean, t)
	end
	return { seq = seq, targets = clean }
end

local Intents = {}

function Intents.register(router: any)
	router.register({
		remote = Remotes.Intent, direction = "c2s", rate = 40, burst = 25, maxArgs = 4,
		validate = validateIntent, handler = onIntent, feedsSuspicion = true,
	})
	router.register({ -- telemetry only in the starter: the server detects hits itself (decision 2)
		remote = Remotes.HitClaim, direction = "c2s", rate = 20, burst = 10, maxArgs = 2,
		validate = validateClaim,
		handler = function(player: Player, p: { [string]: any }) Telemetry.claim(player, p.seq, p.targets) end,
	})
	router.register({ remote = Remotes.CombatEvents, direction = "s2c" })
	router.register({ remote = Remotes.CombatFx :: any, direction = "s2c" }) -- UnreliableRemoteEvent
	router.register({ remote = Remotes:WaitForChild(HONEYPOT_NAME), direction = "honeypot" })
	Players.PlayerRemoving:Connect(function(p) lastSeq[p] = nil end)
end

return Intents
```

Per-verb rate buckets ([[Combat Network Protocol]], section 3) need the router's `take` function exported. Until then, `Intent` shares one 40/s bucket.

### CombatController.luau (client)
```lua
--!strict
-- StarterPlayerScripts/Combat/CombatController.luau  (UNTESTED)
-- Verbs -> one buffered press (latest, 0.15 s) -> local StateCore (same rules as the server) plus the
-- server's attributes -> animation now -> Intent. The "Hit" marker drives predicted cosmetics only.
-- Input bindings (InputAction per verb, KBM / gamepad / touch) live in Cross-Device Combat Input Architecture.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Combat")
local Types = require(Shared:WaitForChild("Types"))
local Tuning = require(Shared:WaitForChild("Tuning"))
local StateCore = require(Shared:WaitForChild("StateCore"))
local Timeline = require(Shared:WaitForChild("Timeline"))
local M1Chain = require(Shared:WaitForChild("M1Chain"))
local MoveRegistry = require(Shared:WaitForChild("MoveRegistry"))
local MoveData = require(Shared:WaitForChild("MoveData"))
local HitQuery = require(Shared:WaitForChild("HitQuery"))
local HitPrediction = require(script.Parent:WaitForChild("HitPrediction"))

local Intent = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("Intent") :: RemoteEvent

export type Verb = "M1" | "Heavy" | "Block" | "Parry" | "Dodge" | "Feint"

local LOADOUT: { [string]: { chain: string?, move: string? } } = { -- must match CombatService
	M1 = { chain = "fist_m1" },
	Heavy = { move = "fist_heavy" },
}
local PREDICTED_STOP = 0.04 -- light hit-stop; the cap in HitPrediction keeps it <= 0.06 s
local FADE_IN = 0.05 -- 0.03-0.08 s; the default 0.1 s swallows 6 frames

local registry = MoveRegistry.build(MoveData, false)
local player = Players.LocalPlayer

local CombatController = {}

local character: Model? = nil
local root: BasePart? = nil
local animator: Animator? = nil
local me = StateCore.new("local")
local chainTrack = M1Chain.newTrack()
local tracks: { [string]: AnimationTrack } = {}
local playing: AnimationTrack? = nil
local buffered: { verb: Verb, at: number }? = nil
local seq = 0
local swingSeq = 0

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function attr(name: string): number
	local c = character
	local v = if c then c:GetAttribute(name) else nil
	return if typeof(v) == "number" then v else 0
end

-- The server's word on stun and locks (it can know about a hit the client hasn't seen yet).
local function serverFree(t: number): boolean
	return attr("StunUntil") <= t and attr("ActionLockUntil") <= t
end

local function stopSwing()
	if playing then
		playing:Stop(0.1)
		playing = nil
	end
end

local function play(def: Types.MoveDef, mySeq: number)
	local anim = animator
	if not anim then return end
	local track = tracks[def.id]
	if not track then
		local a = Instance.new("Animation")
		a.AnimationId = def.anim.id
		track = anim:LoadAnimation(a)
		track.Priority = Enum.AnimationPriority.Action
		tracks[def.id] = track
	end
	stopSwing()
	track:Play(FADE_IN, 1, def.anim.speed)
	playing = track
	local conn: RBXScriptConnection? = nil
	conn = track:GetMarkerReachedSignal("Hit"):Connect(function()
		if conn then conn:Disconnect() end
		local c, r = character, root
		if not c or not r or mySeq ~= swingSeq then return end
		local shape = def.hits[1].shape
		if shape.kind ~= "Box" then return end
		local targets = HitQuery.box(c, r, {
			size = Vector3.new(shape.size.x, shape.size.y, shape.size.z),
			offset = CFrame.new(shape.offset.x, shape.offset.y, shape.offset.z),
		})
		HitPrediction.contact(mySeq, targets, PREDICTED_STOP) -- cosmetics + HitClaim (telemetry)
	end)
end

local function aim(): Vector3
	local r = root
	return if r then r.CFrame.LookVector else Vector3.zAxis
end

local function tryVerb(verb: Verb): boolean
	local t = now()
	if not serverFree(t) then return false end
	if verb == "M1" or verb == "Heavy" then
		local kind: Types.ActionKind = if verb == "M1" then "M1" else "Heavy"
		if not StateCore.canDo(me, kind, t) then return false end
		local entry = LOADOUT[verb]
		local moveId: string
		if entry.chain then
			local chain = registry.set.chains[entry.chain]
			local step = M1Chain.tryStep(chainTrack, chain, t)
			if not step then return false end
			moveId = chain.steps[step]
		else
			moveId = entry.move :: string
		end
		local def = registry.set.moves[moveId]
		StateCore.startMove(me, def, Timeline.plan(def, t), t)
		seq += 1
		swingSeq = seq
		play(def, seq)
		HitPrediction.track(seq, moveId)
		Intent:FireServer(1, seq, verb, aim())
		return true
	elseif verb == "Feint" then
		if not StateCore.canDo(me, "Feint", t) then return false end
		StateCore.cancel(me, t, Tuning.FEINT_ENDLAG)
		M1Chain.reset(chainTrack)
		stopSwing()
		seq += 1
		Intent:FireServer(2, seq, swingSeq)
		return true
	elseif verb == "Parry" then
		if not StateCore.canDo(me, "Parry", t) then return false end
		StateCore.startParry(me, t, Tuning.PARRY_WINDOW) -- the server opens the real window on receipt
		seq += 1
		Intent:FireServer(3, seq, 1)
		return true
	elseif verb == "Block" then
		StateCore.setBlock(me, true, t)
		seq += 1
		Intent:FireServer(3, seq, 2)
		return true
	elseif verb == "Dodge" then
		if not StateCore.canDo(me, "Dash", t) then return false end
		StateCore.startDash(me, t, Tuning.ROLL_DURATION, Tuning.ROLL_IFRAMES)
		seq += 1
		Intent:FireServer(3, seq, 4, aim()) -- the movement itself is applied locally (Dodge Dash and I-frames)
		return true
	end
	return false
end

function CombatController.press(verb: Verb)
	if not tryVerb(verb) and verb ~= "Block" then
		buffered = { verb = verb, at = now() } -- keep only the latest press
	end
end

function CombatController.release(verb: Verb)
	if verb == "Block" then
		StateCore.setBlock(me, false, now())
		seq += 1
		Intent:FireServer(3, seq, 3)
	end
end

-- From CombatEventsClient: Ack(Refused) undoes the presentation once.
function CombatController.onAck(ackSeq: number, ok: boolean)
	if not ok and ackSeq == swingSeq then
		StateCore.cancel(me, now(), 0)
		M1Chain.reset(chainTrack)
		stopSwing()
	end
end

-- From a StunUntil attribute change: the server's stun wins over the local prediction.
function CombatController.onServerStun(untilT: number)
	local t = now()
	if untilT > t then
		StateCore.interrupt(me, "Hitstun", untilT - t, t)
		M1Chain.reset(chainTrack)
		stopSwing()
	end
end

function CombatController.start(char: Model)
	character = char
	root = char:WaitForChild("HumanoidRootPart") :: BasePart
	local hum = char:WaitForChild("Humanoid") :: Humanoid
	animator = hum:WaitForChild("Animator") :: Animator
	me = StateCore.new("local")
	chainTrack = M1Chain.newTrack()
	table.clear(tracks)
	buffered = nil
	char:GetAttributeChangedSignal("StunUntil"):Connect(function()
		CombatController.onServerStun(attr("StunUntil"))
	end)
end

RunService.Heartbeat:Connect(function()
	local b = buffered
	if b then
		if now() - b.at > Tuning.INPUT_BUFFER then
			buffered = nil
		elseif tryVerb(b.verb) then
			buffered = nil
		end
	end
end)

return CombatController
```

`HitPrediction` is the sketch from [[Client Prediction of Combat Feedback]] with two edits. `startSwing` becomes `track(seq, moveId)`, which no longer fires a remote. `ResultRemote.OnClientEvent` becomes an `onHitResult` function that `CombatEventsClient` calls for each `HitResult` record. `FxController` is the receiver from [[Client-side VFX Replication Pattern]], fed by `Impact`/`Outcome` records instead of its own remotes.

## 8. Test results

`lune run tests/framework.spec.luau` from `_framework/`, Lune 0.10.5, 2026-11-05: **passed 34, failed 0** after the hitstun-decay change (first run of the new spec: 32 passed, 2 failed, both test bugs: one asserted the merged stun deadline instead of the hit's own stun, one expected 1 error where all three fist links fail with two starters). Before the change: passed 28, failed 0, about 0.48 s wall time including Lune start-up. **[Ran]**

| Group | Tests | What they prove |
|---|---|---|
| Move data | 5 | The sample passes; 6 injected bugs give exactly 6 errors (re-timed startup, NaN, heavy −0.15 on block, feint open too late, blocked gap 0.18 in the jitter band, finisher link no longer a true combo); 10 f M1 rejected; live build disables one move and its chain; deep freeze |
| Hitstun decay and floors | 6 | `hitstunScale` = 0.93^hits, floor 0.50, `COMBO_RESET` 1.2; `Resolve` decays every hit of a raw chain; after a heavy starter each M1's stun is decayed by the starter too and the victim is **never free** from the starter to the finisher; the combo and its decay restart after 1.2 s; validator: sample passes with 1 and 0 starters, the old 0.45 / 0.65 values pass raw but fail links 2 and 3 after one starter, two starters fail all three links, negative `starterHits` rejected; 0.18 s accepted as f11, 0.15 s (f9) rejected |
| Timeline | 1 | Lead cap 0.06 s at 200 ms; speed 1.25× divides times; feint closes at hit − 0.25; phase edges |
| StateCore | 3 | Merged stun deadline (regression for the sketch); interrupt voids, voluntary chain doesn't; blockstun returns to Blocking; dead can't parry |
| Guard | 3 | Grace 0.05 / 0.09 / 0.10 (cap) / NaN → 0.05; whiff cooldown 1.0, refund, auto-parry to +0.35; regen delay and pause |
| Priority | 1 | Window edge inclusive, armor over tier, 200 shuffled batches give identical verdicts |
| M1Chain | 1 | Bank pushes a 0.2 s-early press to minGap, refuses 0.29 s early, resets after 1.2 s |
| CombatCore loop | 13 | 4-hit chain lands Hit×4 with ×0.92 scaling and **zero free frames** for the victim; blocked chain is Blocked×4, posture 45 (3 × 10 + finisher 15), gaps 0.10 (trap) and 0.26 (gap); defender's 0.18 s M1 counter-hits the finisher in the gap but is counter-hit in the trap; parry at −0.10 s parries, attacker stunned to hit + 0.40, cooldown refunded; parry ending 0.01 s early whiffs; M1 counter-hits a heavy's startup (×1.1, +0.05 s hitstun) and cancels it; feint at 0.20 s removes the hit, at 0.35 s refused (closes at 0.30 for the 0.55 s heavy); M1s trade (Hit, Hit), heavies clash (equal 0.30 s rebound), heavy beats a simultaneous light; posture 95 + 10 → GuardBreak 1.0 s; block from behind fails; roll i-frames → Invulnerable; hold-back 0 → first hit wins (the decision 1 trade-off, shown) |
| Fuzzer | 2 | 1,000 seeded two-fighter brawls (300 random actions each, the whole loop) end Idle with every timed state carrying a deadline; an injected untimed GuardBroken is caught (`seed 1 ... at step 261`) |

The first run failed 2 of 28, both test bugs: an injection that broke two rules at once, and a `string.find` pattern with an unescaped `-`. No framework code changed after that. Earlier iterations found three design bugs that are now fixed and described in section 6: token comparison dropping already-due hits, trade partners losing their hit at commit, and asymmetric counter bonuses in trades.

Not covered: anything with Roblox APIs, type checking (no `luau-analyze` available), real latency, physics, animation.

## 9. Deliberately left out

| Left out | Why / where it goes |
|---|---|
| Grabs and throws | `Priority` already returns `Thrown` (beats block and armor); the session lives in [[Grab System Architecture]]. Add a `Grab` verb and a grab service at M4 |
| Armor kinds other than Hyper on moves | The type has all five; schema 1 only has a `HyperArmor` tag + window. Wait for [[Move Data Schema v2 Proposal]] (`ArmorWindow` records) ([[Armor Types and Hyperarmor]]) |
| Stun immunity, combo hit/time caps, control budget | M4 ([[Combo Scaling Resets and Air Combos]], [[Crowd Control Diminishing Returns]]). ×0.92 scaling (floor 40%) and ×0.93 hitstun decay (floor 50%) are in since 2026-11-05 |
| Guard-break bonus damage, perfect parry | Not in the current values (no perfect tier at launch) |
| Stamina, ether, cooldown modifiers | `cost.stamina` is in the data but not spent. Add `ResourceService` with one `effectiveCooldown` ([[Cooldowns Stamina and Resources]]) |
| Hit-confirm cancels | Cancel rules are validated, not executed. Add to `CombatCore` when the first kit needs them ([[Input Buffering Cancels and Feints]]) |
| Multi-sample active windows, sweeps, projectiles | One query per hit event. Long actives get several hit events or samples ([[Hitbox Design]], [[Projectiles in Melee PvP]]) |
| Knockback physics, DI, techs, ragdoll | The server sends the vector through `Bodies`. The rest is M4 |
| `HitClaim` as authority | Telemetry only (decision 2) |
| Server-side input buffer | The server refuses an M1 during Startup/Active; the client buffer covers honest early presses. Add a one-press server buffer if logs show refused honest presses |
| Live overrides | `CombatCore.swapRegistry` exists; the JSON path is in [[Live Tuning and Balance Configs]] |
| Stances, meter, ultimates, statuses | M6 ([[Stance Systems Design]], [[Status Effects]]) |
| Anti-cheat scoring, dev overlays | The router reports; the ladder and overlays come later ([[Combat Debug Overlays]]) |
| Studio/Jest specs, multi-client tests | [[Automated Combat Tests]] sections 4–5, once the Roblox modules exist |

## 10. First 3 days of building

The roadmap milestones are **M1** (one character moving) and **M2** (server-authoritative core on a dummy) in [[Build Roadmap - From Zero to First Playable Combat]]. Run Week 1 of [[Two-Week Practice Plan - Animation and VFX]] alongside: the 3-hit chain from [[Styl Worked Example - 3-Hit R6 M1 Chain]] gives the M1 clips.

**Day 1: skeleton, data, movement verbs (M0 leftovers → M1)**
- [ ] Rojo/Argon project with the section 1 tree; copy `_framework/*.luau` to `ReplicatedStorage/Shared/Combat` and `tests/` to the repo. **[M0]**
- [ ] CI step: `lune run tests/framework.spec.luau` on every push; it must stay 34/34. **[M0]**
- [ ] Create `Remotes` with the canonical names from [[Combat Network Protocol]]; drop in `CombatRouter` and `NetBatch`. **[M2 prep]**
- [ ] `FighterService` + `CombatBoot` with an empty loadout; check `CombatSlot` and the mirrored attributes in the Properties pane on two Studio clients. **[M1]**
- [ ] `CombatController.start` with Input Action System bindings for M1, Heavy, Block, Parry, Dodge and Feint on KBM, pad and touch ([[Cross-Device Combat Input Architecture]]). **[M1 DoD: one verb list on three devices]**
- [ ] Dodge: `tryDash` grants i-frames (0.30 s) and the 2 s cooldown on the server; the owning client moves the root; front dash has no i-frames ([[Dodge Dash and I-frames]]). **[M1 DoD]**

**Day 2: the M1 chain on a dummy (M2)**
- [ ] `CombatService` hooks: box at the server root, `Rewind.track` on every fighter, `isFrontal`, smoothed ping. Tag a dummy model `Combatant`. **[M2]**
- [ ] `HitEffects`: HP, `Bodies.lockControl` / `reaction`, `NetBatch.hitResult` / `outcome` / `impact`. **[M2]**
- [ ] Replace the sample anim ids; set `fist_m1_*.hits[1].at` from the clip markers; run `MoveBootChecks`; `hitTime == markerTime / speed` within 1/60 s ([[Hit Timing - Markers vs Timers]]). **[M2 test]**
- [ ] 4-hit chain on the dummy: the dummy readout shows 4 hits, no free frames, finisher knockback ([[Training Dummies for Combat Testing]]). **[M2 DoD]**
- [ ] Remote fuzz corpus against `Intent` (nil, NaN, inf, huge, fake instances, spam, old seq) in Studio: no error, no HP change without a swing ([[Remote Hardening for Combat]]). **[M2 test]**

**Day 3: defence, prediction, verification (M2)**
- [ ] Block (front only), parry (0.20 s + grace, whiff 1.0 s), posture bar from `Posture`, guard break at 100 → 1.0 s. Dummy modes Block / Mash / Counter. **[M2 DoD]**
- [ ] Feint on the heavy: closes 0.25 s before the hit, 0.15 s endlag, 1.5 s cooldown. **[M2 → M4 preview]**
- [ ] `HitPrediction` + `FxController`: predicted flash at the marker, confirmed number within the 0.35 s echo window; log the rejection rate (< 1 in 10) ([[Client Prediction of Combat Feedback]]). **[M3 preview]**
- [ ] Dummy Counter mode punishes the blocked heavy (−0.30 s) with a 0.18 s M1; Mash mode loses to links 1–3 and wins in the 0.26 s finisher gap. These are the same results as the spec, now in the engine. **[M2 test]**
- [ ] Two Studio clients at 0 / 100 / 250 ms (Network Simulator): parry the heavy, trade M1s, check a stun during startup cancels the swing. Note the numbers; the full pass is M5. **[M2 → M5]**
- [ ] Write down what disagreed with this note, and update the note or the code.

## 11. Open decisions

1. **Hit hold-back (0.05 s).** With it, the trade/clash ladder works (tested). Without it (`holdback = 0`), the first hit wins outright and confirms reach victims and onlookers 50 ms sooner (also tested). The attacker's own feel is predicted either way.
2. **Hit model for player M1s.** The framework detects on the server at the hit time with target rewind (simple, nothing to trust). The roadmap's M2 definition of done says "client-detected, server-validated". To switch, have `hooks.targets` merge validated `HitClaim`s (reach, angle, LOS, `verifyHit`) and wait up to about 0.1 s for claims. Decide after measuring the misprediction rate.
3. **The 11 f floor (decided 2026-11-05).** `MIN_HIT_FRAME = 11/60` (0.1833 s) and the validator checks the **hit frame**, the first 60 fps frame at or after `startup / speed`, as [[Weapon Movesets - Full Data]] and [[Top 50 Rules]] #36 define it. Fist and dagger hits stay at 0.18 s (f11); 10 f is rejected. Side effect: a hit at 0.17 s also lands on f11 and passes; no move uses one.
4. **`tier` before schema 2.** It is used as an optional field (nil = 1) because `Priority` needs it. Accept it as an additive v2 field, or keep it until the whole v2 decision ([[Move Data Schema v2 Proposal]]).
5. **No counter bonus on trades** (and the winner of an exchange gets at most CounterHit). This is our rule; [[Clashes Trades and Attack Priority]] doesn't say.
6. **Guard-break stun 1.0 s vs 1.05 s, and the parry posture refund of 10.** Roadmap "about 1 s" vs the Deepwoken measurement; the refund comes from the [[Block Parry and Posture]] sketch and is a rule of thumb.
7. **`ParryUntil` as a public attribute.** It tells exploit clients when you are parrying. The framework writes it to follow the protocol table; [[Combat Network Protocol]] and [[Auto-Parry Detection and Cue Design]] leave it open.
8. **Feint minimum startup.** The protocol's `Feint` row says "startup ≥ 0.35 s". The validator doesn't enforce it yet; add it as a rule if you adopt it.

## Common mistakes
- Requiring `CombatCore` on the client and "simulating" other players. The client uses `StateCore`, `Timeline` and `M1Chain` only for its own prediction.
- Reading combat attributes on the server. They are a mirror; the server's `Fighter` tables are the truth.
- Adding a `task.delay` for a hit "just this once". It skips the batch, so trades start depending on scheduler order.
- Putting a `Vector3`, `os.clock()` or `game` inside a shared core module. Lune stops running it and nobody notices until CI goes quiet.
- Re-checking the action token at commit inside a batch. Trade partners lose their hit.
- Voiding the token on voluntary actions (next M1, dash cancel). A hit that was already due disappears.
- Changing `Priority` without re-running the spec. Its 200-shuffle determinism test is the only thing standing between you and "random" trades.
- Two loadout tables (client and server) drifting apart. Generate both from the sheet, or put the loadout in `MoveData`.
- Copying remote payload shapes into comments here and in the protocol note. [[Combat Network Protocol]] owns them.
- Treating the `[Ran]` label as "works in Roblox". It means the pure logic ran under Lune; nothing was type-checked or run in Studio.

## Checklist
- [ ] The section 1 tree exists; only `CombatBoot.server` and `CombatClient.client` are scripts.
- [ ] `Shared/Combat` modules stay pure; the Lune spec runs on every push (34/34 or more).
- [ ] `MoveRegistry.build` is strict in Studio and disables only broken moves live.
- [ ] All hits go through `Timeline` → `HitQueue` → `Priority` → `Resolve`; no per-hit `task.delay`.
- [ ] Players and NPCs enter through `CombatService.attack` / `CombatCore.try*`.
- [ ] Remote names, verbs and records match [[Combat Network Protocol]]; remotes open last at boot.
- [ ] Attributes are server-written, change-only; the client's `canDo` uses the same `StateCore.ALLOWED`.
- [ ] Every bug fixed in the engine adds a row to the spec first.
- [ ] Open decisions 1–8 answered and this note updated.

## Sources and links
- Built from (read 2026-11-05): [[Build Roadmap - From Zero to First Playable Combat]] · [[Top 50 Rules]] · [[Combat Systems MOC]] · [[Combat Architecture Overview]] · [[Combat State Machine]] · [[Move Data Schema]] · [[Validating Move Data at Startup]] · [[Hitbox Design]] · [[Server Validation and Lag Compensation]] · [[Clashes Trades and Attack Priority]] · [[Block Parry and Posture]] · [[Remote Hardening for Combat]] · [[Client Prediction of Combat Feedback]] · [[Replicating VFX and Sounds]] · [[Client-side VFX Replication Pattern]] · [[One Combat Path for Players and NPCs]] · [[Automated Combat Tests]] · [[Combat Moment Event Bus]] · [[Combat Network Protocol]]
- Numbers from: [[Choosing Parry and Feint Values for Roblox]] · [[Ping and Parry Fairness]] · [[Combat Balancing Numbers]] · [[M1 Combo System]] · [[Frame Advantage and Pressure in Roblox Combat]] · [[Armor Types and Hyperarmor]] · [[Hit Timing - Markers vs Timers]] · [[Hitboxes vs Hurtboxes and Reach]] · [[Dodge Dash and I-frames]] · [[Stun Hitstun and Knockback]] · [[Combo Scaling Resets and Air Combos]]
- Roblox docs (as cited by the source notes): [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow) · [Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing) · [CFrame](https://create.roblox.com/docs/reference/engine/datatypes/CFrame) · [Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote) · [Lune](https://lune-org.github.io/docs)
- Run log: `_framework/` (12 modules + spec), Lune 0.10.5, Windows, 2026-11-05: 28/28 passed; after the hitstun-decay change 34/34 passed

Related: [[Combat Systems MOC]] · [[Combat Network Protocol]] · [[Automated Combat Tests]] · [[Training Dummies for Combat Testing]]

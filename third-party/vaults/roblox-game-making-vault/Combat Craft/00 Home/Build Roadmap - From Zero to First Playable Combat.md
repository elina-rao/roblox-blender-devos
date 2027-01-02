---
tags: [home, roadmap, workflow, combat, milestones, testing, planning]
source_confidence: rule-of-thumb (an ordering of this vault's notes into milestones; every number is cited to the note that holds it and keeps that note's own label; the milestone order and definitions of done are ours and untried)
updated: 2026-11-05
---
# Build Roadmap - From Zero to First Playable Combat

> [!tldr]
> - **Nine milestones in order, M0 → M8.** Each one ends with something you can play and test: tooling → one character moving → a server-authoritative M1/block/parry core on a dummy → feel → the defensive layer and mix-ups → two players under latency → one full kit with an ultimate → HUD, onboarding, performance and QA → ranked, arena and monetisation readiness.
> - **Don't skip ahead.** Feel (M3) can't save a broken core (M2), and a kit (M6) can't be balanced before the latency test (M5) has told you what the network does to your timings.
> - Each milestone lists: **goal, definition of done, 5–10 notes to read in order (TL;DR first), starting numbers with their source note, tests, and traps.** The numbers are starting values: replace them with your own measurements.
> - Run the art track alongside: Week 1 of [[Two-Week Practice Plan - Animation and VFX]] during M1–M2, Week 2 during M3. From M6 on, every new move goes through [[New Move Production Workflow]].
> - All numbers use the **2026-11-05 consistency-pass values** (heavy −0.30/−0.40 on block, M1 strings out of the jitter band, reach tiers 3 studs apart, ping formula without the a/2 term, five armor kinds, Shield silver-white). Rules in one page: [[Top 50 Rules]]. Open decisions are at the end.

Revised 2026-11-05: dash FOV punch +5 to +6° (was +5 to +10°), per the ±6° kick clamp in [[Feel Preset Library]] conflict 7.

Revised 2026-11-05: the Server Authority open item is resolved (fully released 9 Jul 2026 per the DevForum announcement; the docs' movement-validation page is stale), as this note had flagged; see [[Exploit Case Studies in Roblox Combat]].
Revised 2026-11-05: M2 M1 startup changed from 0.15–0.22 s to 0.18–0.25 s (the 11 f / 0.18 s floor in [[Combat Balancing Numbers]]) and the jitter band from ±0.05 to ±0.06 s, matching [[Top 50 Rules]] and [[M1 Combo System]]; see an earlier check.
Revised 2026-11-05: M1 hitstun starting numbers now per link (fists 0.45 / 0.48 / 0.71, swords 0.50 / 0.50 / 0.74), from the 2026-11-05 decay rule in [[Stun Hitstun and Knockback]]: decay ×0.93 counts every landed hit, starter included, and every M1 chain stays a true combo after one starter hit.

## Overview

| # | Milestone | You can show | Main section |
|---|---|---|---|
| M0 | Project setup and tooling | A repo, a group-owned place, the data pipeline running in CI | [[Combat Systems MOC]] |
| M1 | One character moving | Stance, run, sprint, dash, shoulder camera on KBM, pad and touch | [[Combat Animation MOC]] |
| M2 | Server-authoritative core | 4-hit M1 chain, block, parry, posture, guard break on a dummy | [[Combat Systems MOC]] |
| M3 | Feel pass | Hit-stop, shake, layered sound, impact VFX on every hit | [[Game Feel MOC]] · [[Anime PvP VFX MOC]] |
| M4 | Defence and mix-ups | Roll, feint, heavy/critical, knockback, armor, clashes | [[Combat Systems MOC]] |
| M5 | Two players under latency | A clean fight at 100 and 250 ms with overlays and traces | [[Combat Systems MOC]] |
| M6 | One full kit with an ultimate | Identity sentence, 4 skills, special rule, meter, ultimate | [[New Move Production Workflow]] |
| M7 | HUD, onboarding, performance, QA | A stranger finishes the tutorial and a 20-player fight runs on a phone | [[Game Feel MOC]] |
| M8 | Ranked, arena and monetisation readiness | Duel ring, queue, ratings, receipts, anti-cheat ladder | [[Combat Systems MOC]] |

---

## M0: Project setup and tooling

**Goal.** A place and repo where code lives in files, assets belong to the group, both plugins are installed, and move data flows from a sheet into a validated Luau module.

**Definition of done**
- The experience and every asset are owned by the group. Asset Privacy is on **before** the first texture upload.
- Rojo or Argon maps only code folders. VFX templates, weapon models and rigs stay Studio-owned.
- The folder layout and naming scheme are in place (`ReplicatedStorage.Combat`, `ServerStorage.Combat`, `lower_snake_case` ids).
- `moves.csv` + `hits.csv` → `Moves.luau` + JSON snapshot through the exporter; `MoveValidator` runs under Lune on every push.
- Styl Animator and VFX Forge are installed, and you've decided whether to stay on Forge 1.4.5 or move to v2 (see Decisions).
- A weekly backup routine exists (`.rbxl`, `.rbxm` of the VFX library, Git, source files).

**Read in order**
1. [[Combat Architecture Overview]]
2. [[Combat Asset Naming and Folder Structure]]
3. [[Move Data Schema]]
4. [[Spreadsheet to Luau Move Data Pipeline]]
5. [[Validating Move Data at Startup]]
6. [[Asset Ownership Backups and Creator Store Hygiene]]
7. [[Styl Overview and Install]]
8. [[VFX Forge Install and Setup]]
9. [[VFX Forge Gotchas and Version Differences]]
10. [[Animation Tools Compared - Styl Moon Blender Editor]]

**Starting numbers**
- All move times are **seconds from cast start** at base playback speed; recovery is written per outcome (hit/block/whiff) ([[Move Data Schema]]).
- Experience-config JSON overrides up to **100,000 characters**, live in about 15 s–1 min ([[Live Tuning and Balance Configs]]).
- Installed Forge **v1.4.5**; current plugin **v2.1.0**, Emit Module **v2.4.0** ([[VFX Forge Gotchas and Version Differences]]). Styl **v17.0**, 17 major versions in 3 weeks, so expect UI drift ([[Styl Overview and Install]]).

**Tests**
- Run the exporter twice: the output must be byte-identical ([[Spreadsheet to Luau Move Data Pipeline]]).
- Inject the three known bugs (re-timed startup, cancel-target typo, NaN damage): the validator must catch all three ([[Validating Move Data at Startup]]).
- Publish a test clip as the group and play it in a **live** server: `track.Length > 0` ([[Asset Ownership Backups and Creator Store Hygiene]]).

**Traps**
- Clips published under your personal account: in a group game they don't error, the character just stands still.
- Two-way syncing Forge curve attributes (binary strings) through Rojo corrupts them.
- Keying code off display names, or renaming a shipped id. Ids are append-only.
- A Forge plugin and Emit Module on different major versions.

---

## M1: One character moving (locomotion and camera)

**Goal.** One R6 character with a combat stance, run, sprint and dash, a shoulder camera, and the same verb list on keyboard/mouse, gamepad and touch.

**Definition of done**
- Combat idle and locomotion clips on the agreed priority ladder; no foot skating at 60 fps frame-step.
- Dash moves the root in code on the owning client; the server grants i-frames and cooldown and audits distance.
- Shift-lock style shoulder camera with FOV punches, one system owning the final camera write.
- Input built on the Input Action System: one `InputAction` per verb with KBM, gamepad and `UIButton` bindings; prompts follow `PreferredInput`.
- Avatars filtered on the server before they are applied ([[Avatar Filtering for Fair Combat]]).

**Read in order**
1. [[Combat Idle and Stances]]
2. [[Styl Rigs and R6 Setup]]
3. [[Animation Priorities Blending and Layering in Roblox]]
4. [[Root Motion vs Velocity in Roblox]]
5. [[Animating Movement Tech on R6]]
6. [[Combat Movement Tech]]
7. [[Dodge Dash and I-frames]]
8. [[Combat Camera]]
9. [[Movement Feel - Leniency Camera and Momentum]]
10. [[Cross-Device Combat Input Architecture]]

See also: [[Starter Combat Framework]]. Day 1 of its build checklist sets up the module tree, the Lune CI step, the verb bindings and the server dodge with i-frames.

**Starting numbers**
- Stance: torso dropped **0.2–0.5 studs**, yawed **15–35°**; idle loop **60–120 f** ([[Combat Idle and Stances]]).
- Walk **16**, sprint **24** studs/s ([[Combat Movement Tech]]).
- Roll i-frames **0.25–0.35 s**, starting 0–0.05 s after the press; dash cooldown **1.5–3 s or 2 charges**; front dash has **no** i-frames ([[Dodge Dash and I-frames]]).
- RootJoint offsets only up to about **1–2 studs**; anything that ends displaced goes on the HRP ([[Root Motion vs Velocity in Roblox]]).
- Fades into movement loops **0.06–0.1 s**, out **0.12–0.2 s**; procedural lean capped at **9–12°** ([[Animating Movement Tech on R6]]).
- Base FOV **70**; dash FOV punch **+5 to +6°**, 0.05–0.1 s in, 0.2–0.3 s out (the measured +9° is clamped: all gameplay kicks sum to ±6°, [[Feel Preset Library]]) ([[Combat Camera]]).

**Tests**
- Frame-step a recording of run, sprint and dash for skating and pops.
- Dash into walls and off ledges; the server audit accepts honest dashes and rejects a teleport.
- Switch device mid-session: prompts and touch UI change with `PreferredInput`.
- Play 5 minutes on a real phone with the touch cluster ([[Mobile Combat Button Layout]]).

**Traps**
- Animating root travel in the clip: the HRP (hitbox, camera, network position) stays behind.
- The default 0.1 s fade on `Play()` swallows the first 6 frames of a 60 fps move.
- `TouchEnabled` for device detection (true on touchscreen laptops); `InputAction:Fire()` is deprecated, use `InputBinding:Fire()`.
- "Leniency" that widens hitboxes or i-frames instead of staying in movement.

---

## M2: Server-authoritative M1 chain, hitboxes, block and parry on a dummy

**Goal.** The combat core: one state machine, one `applyHit`, one data table, tested against a training dummy that measures frame advantage.

**Definition of done**
- One primary state per character with flags; timed states are **server-time deadlines**; an action token cancels pending hits.
- One `applyHit`: i-frames → parry → block/posture → armor → damage → stun.
- 4-hit M1 chain with a finisher, step tracked on the server, early presses buffered for 0.1–0.2 s.
- Box hitbox queried at the hit time from data, deduped per character model; client-detected, server-validated hits with target rewind.
- Block from the front only; parry with ping grace and a whiff penalty; posture with guard break.
- Every remote through one router; a training dummy with Block, Mash and Counter modes and the true-combo checker.
- In parallel: the 3-hit chain from Week 1 of the practice plan, exported Baked step 1 ([[Styl Worked Example - 3-Hit R6 M1 Chain]]).

**Read in order**
1. [[Combat State Machine]]
2. [[Hitbox Design]]
3. [[Server Validation and Lag Compensation]]
4. [[Hit Timing - Markers vs Timers]]
5. [[M1 Combo System]]
6. [[Block Parry and Posture]]
7. [[Choosing Parry and Feint Values for Roblox]]
8. [[Combat Balancing Numbers]]
9. [[Remote Hardening for Combat]]
10. [[Training Dummies for Combat Testing]]

See also: [[Starter Combat Framework]], which turns this milestone's sketches into one tested pure core (state machine, one `applyHit`, chain pacing, parry and posture, batched trades and clashes). Days 2–3 of its checklist cover the chain on a dummy, defence and the latency spot-check.

**Starting numbers**
- M1 startup (hit frame) **0.18–0.25 s**, never under 11 f; true combo needs hitstun **≥ gap to next hit + 0.1 s** ([[Combat Balancing Numbers]]).
- M1 `minGap`: fists **0.30 s**, **0.34 s** into the finisher; swords **0.32 / 0.40 s**. Blocked strings: trap links **0.10 s**, gap before the finisher **0.26 s**; hitstun fists **0.45 / 0.48 / 0.71 s**, swords **0.50 / 0.50 / 0.74 s**, sized so chains stay true combos after one starter hit with ×0.93 decay ([[M1 Combo System]], [[Stun Hitstun and Knockback]]).
- Combo step reset about **1.0–1.5 s**; finisher cooldown about **0.8–1.2 s** ([[M1 Combo System]]).
- Parry: base window **0.20 s** + grace **0.05–0.10 s**; whiff cooldown **1.0 s**, refunded on success; auto-parry after success **0.35 s**; attacker parry stun **0.40 s**; no perfect tier at launch ([[Choosing Parry and Feint Values for Roblox]]).
- Block facing about **90–120° half-angle**; guard break about **1 s** stun plus bonus damage ([[Block Parry and Posture]]).
- Rewind capped at about **0.25 s**, target only; position history about 1 s ([[Server Validation and Lag Compensation]]).
- Rate limiter 1.5–2× above the fastest legitimate use ([[Cooldowns Stamina and Resources]]); cooldown tolerance about 0.95× for bunched honest inputs ([[Remote Hardening for Combat]]).

**Tests**
- Pure `Resolve` table tests and the seeded stuck-state fuzzer under Lune ([[Automated Combat Tests]]).
- `MoveData.hitTime == markerTime / speed` for every hit ([[Hit Timing - Markers vs Timers]]).
- Dummy: true-combo checker shows no red gaps on the chain; on-block advantage matches the sheet ([[Training Dummies for Combat Testing]]).
- Remote fuzz: nil, NaN, inf, huge values, fake instances, spam, leaving mid-action ([[Remote Hardening for Combat]]).

**Traps**
- `Touched` for damage; booleans reset by `task.delay`; relying on server marker events.
- Trusting client timestamps; rewinding defensive timings.
- Blocked strings in the **jitter band** (within ±0.06 s of the fastest defender M1): the network decides whether mashing works ([[Frame Advantage and Pressure in Roblox Combat]]).
- Building parry or ragdoll before the state machine and damage pipeline exist ([[Combat Systems MOC]]).

---

## M3: Feel pass (hit-stop, shake, sound, VFX)

**Goal.** Every hit reads and feels like it connected, on the attacker's screen immediately and on everyone else's from server confirmation.

**Definition of done**
- The attacker predicts the cosmetic impact (flash, spark, sound, hit-stop) at the contact frame; damage, stun and knockback wait for the server.
- Hit-stop scaled by tier, both bodies, with catch-up; trauma shake by rotation; victim Highlight flash.
- Hit sounds layered and peak-aligned; defensive cues on top of the mix.
- Impact VFX built as pooled templates; the server sends preset ids, clients render and cull.
- Shake, flash and motion sliders exist. In parallel: Week 2 of the practice plan ([[Forge Worked Example - Full Punch Impact]]).

**Read in order**
1. [[Game Feel Principles for Combat]]
2. [[Client Prediction of Combat Feedback]]
3. [[Hit-Stop and Impact Frames]]
4. [[Camera Shake]]
5. [[Screen Effects]]
6. [[Hit Sound Layering Recipes]]
7. [[Combat Mix and Priority]]
8. [[Anime Impact VFX Anatomy]]
9. [[Client-side VFX Replication Pattern]]
10. [[VFX Performance Budgets]]

**Starting numbers**
- Hit-stop: **0–40 ms** light, **60–150 ms** heavy, **150 ms+** finishers ([[Hit-Stop and Impact Frames]]).
- Visible shake = **trauma²**, noise-driven, rotation only ([[Camera Shake]]).
- Impact: **5–7 layers**, flash **1–3 frames** (Lifetime about 0.05 s), body **0.15–0.35 s**, secondaries up to about 0.8 s ([[Anime Impact VFX Anatomy]]).
- Particles: M1 hit **≤ 40**, skill **≤ 150**, ultimate **≤ 600**, one client **≤ 1,500–2,000** alive; mobile emitters **100/s** ([[VFX Performance Budgets]]).
- Echo suppression per target about **0.35 s**; more than **1 in 10** predicted hits rejected means a shared-data bug ([[Client Prediction of Combat Feedback]]).
- Cull VFX events older than about **0.3 s** of server time ([[Client-side VFX Replication Pattern]]).
- Music and ambience duck **3–6 dB** under heavy hits, release **250–500 ms** ([[Combat Mix and Priority]]).

**Tests**
- Record at 60 fps, frame-step, compare with a reference game doing the same action ([[Feel Refinement Process]], [[Frame-Stepping Method for Combat Footage]]).
- Greyscale test on bright and dark ground; VFX rubric from the practice plan.
- Log the misprediction rate in a two-client session.
- Run [[Polish Checklist]] in its order: responsiveness, contact, consequence, clarity, comfort, performance.

**Traps**
- Pausing the server's hit timing for hit-stop; shaking the hurtbox or translating the camera.
- Toggling `Enabled` for bursts instead of `:Emit(n)`; building VFX on the server.
- Escalating with volume instead of layers; impacts ducking telegraphs instead of the other way round.
- Forge v2: a ParticleEmitter without `EmitCount` is skipped; `scale` is ignored (use `resize`) ([[VFX Forge v2 Upgrade Guide]]).

---

## M4: Dodge, posture, feint, knockback (defence and mix-ups)

**Goal.** The read-and-punish layer: rolls, feints, heavies and criticals that force a guess, knockback that the server owns, armor and clashes with clear rules.

**Definition of done**
- Roll with server i-frames and a roll cancel; feints with lockout, endlag and cooldown, impossible after the hit frame.
- Heavy and critical moves, punishable on block in the worst case; guard-break or grab as the "throw" that beats parry.
- Knockback vector decided by the server and applied by the victim's client; knockback compliance monitor in shadow mode.
- Combo scaling, hitstun decay, stun immunity; armor as one of five kinds with a deadline; clash/trade ladder resolved in sorted batches.

**Read in order**
1. [[Input Buffering Cancels and Feints]]
2. [[Feint and Mix-up Design Across Games]]
3. [[Anti-Spam and Whiff Penalties]]
4. [[Frame Advantage and Pressure in Roblox Combat]]
5. [[Stun Hitstun and Knockback]]
6. [[Knockback Feel]]
7. [[Combo Scaling Resets and Air Combos]]
8. [[Armor Types and Hyperarmor]]
9. [[Clashes Trades and Attack Priority]]
10. [[Detecting Clients That Ignore Knockback]]

Then, when you add escapes: [[Directional Influence and Knockback Escapes]] and [[Techs Breakfalls and Ragdoll Cancels]].

**Starting numbers**
- Feint lockout **0.25 s before the server hit**, endlag **0.15 s**, cooldown **1.5 s** ([[Choosing Parry and Feint Values for Roblox]]).
- Heavy/critical: startup **0.45–0.60 s**, active **0.10**, recovery **0.55**, blockstun **0.25** → **−0.40 s** on the first active frame, **−0.30 s** on the last. Rule: `blockstun − recovery ≤ −(fastest M1 startup + 0.05)`, i.e. ≤ −0.23 s ([[Combat Balancing Numbers]]).
- Reactable startup (trained 0.25 s reaction): **0.40 s at 100 ms, 0.46 s at 150 ms, 0.56 s at 250 ms** ([[Ping and Parry Fairness]]).
- Whiff penalty ratio `window ÷ (window + cost)` ≈ **0.25–0.35** ([[Anti-Spam and Whiff Penalties]]).
- Combo scaling **×0.92 per hit, floor 40%**; combo ends after about **1.0–1.5 s** without a hit ([[Combo Scaling Resets and Air Combos]]).
- Hitstun slows to WalkSpeed **2–6**; immunity after hard control (reference: 1.2 s freeze then **2 s** immunity) ([[Stun Hitstun and Knockback]]).
- Clash window **0.05 s**; counter-hit **×1.1**, punish counter **×1.2** ([[Clashes Trades and Attack Priority]]).
- Knockback compliance: flag when achieved/expected displacement is **below about 0.35** on a clear path ([[Detecting Clients That Ignore Knockback]]).
- DI cap **12°** (×1.5 on long combos, hard cap 18°), only on knockback **≥ 25 studs/s** ([[Directional Influence and Knockback Escapes]]). Tech window **−0.25/+0.10 s** with a **0.6 s** anti-mash lockout ([[Techs Breakfalls and Ragdoll Cancels]]).

**Tests**
- CI on-block check at the **last** active frame for every heavy ([[Combat Balancing Numbers]]).
- `Priority.luau` batch test: shuffled orders give identical verdicts ([[Clashes Trades and Attack Priority]]).
- Dummy: feint after the hit frame is impossible; Counter mode punishes a blocked heavy with a 0.18 s M1.
- Knockback at 100 and 250 ms on two clients; monitor logs no honest player.

**Traps**
- Heavies safe when meaty (the old −0.10 s case).
- Armor stored as a boolean; copying Deepwoken's True Hyperarmor that looks identical to normal hyperarmor.
- Launching knockback during hit-stop (the pause is lost); writing velocity to a player's root from the server.
- Equality at the clash-window edge without an epsilon (`1.05 - 1 > 0.05`).

---

## M5: Two-player test with latency

**Goal.** Prove the fight is fair at real pings, and have the tools to explain any bug a tester reports.

**Definition of done**
- Parry grace from smoothed ping (capped), attacker latency lead capped, defensive windows from server receive time.
- Saved Network Simulator profiles at 0/100/250 ms; every action logged with `(slot, seq)` on one clock.
- Debug overlays (predicted / server / rewound shapes), state inspector, network graph, developer-only.
- QA smoke set (8 cells per move) passes at all three latencies; reach tiers set.

**Read in order**
1. [[Network Feel and Latency Budgets]]
2. [[Ping and Parry Fairness]]
3. [[Spacing Footsies and Whiff Punishing]]
4. [[Hitboxes vs Hurtboxes and Reach]]
5. [[Reproducing Combat Desyncs]]
6. [[Combat Debug Overlays]]
7. [[Developer-only Combat Tools and Permissions]]
8. [[Combat QA Test Matrix]]
9. [[Combat Bug Taxonomy and Triage]]

**Starting numbers**
- Roblox interpolation of other characters: assume **about 100 ms or more** on top of network latency, and measure it ([[Network Feel and Latency Budgets]]).
- Defender reaction budget: **startup − 0.10 s** at 50 ms, **− 0.21 s** at 150 ms, **− 0.31 s** at 250 ms (no a/2 term: the server times from receive) ([[Choosing Parry and Feint Values for Roblox]]).
- Parry grace = about 0.05 s + half the smoothed defender ping, total **≤ 0.1 s**; attacker lead cap **≤ 0.06–0.1 s** ([[Ping and Parry Fairness]]).
- Position error about **3.2 studs** at walk speed and 100 ms; whiff punish on reaction needs about **0.65 s** recovery at 100 ms (0.7 s at 150 ms) ([[Spacing Footsies and Whiff Punishing]]).
- Reach tiers **≥ 3 studs apart**: close **4.5–5.5**, mid **7.5–8.5**, long **10.5–11.5** ([[Hitboxes vs Hurtboxes and Reach]]).
- Unreliable remotes drop payloads over **1,000 bytes**; about **500/s** per client shared by all unreliable remotes ([[Network Feel and Latency Budgets]]).

**Tests**
- Every move: smoke cells at 0/100/250 ms, KBM and touch at least ([[Combat QA Test Matrix]]).
- Repro rate as a number ("8 out of 10 at 250 ms") before and after each fix ([[Reproducing Combat Desyncs]]).
- Team Test over real internet paths after the simulator.

**See also:** [[Studio Test Plan]], Session 3 (21 two-client tests at 0/100/250 ms: parry fairness, knockback ownership, grabs and `SetNetworkOwner`, juggles, DI, cinematic camera respawn, interpolation delay) and the Network Simulator setup in its Session 0.

**Traps**
- Approving moves tested only at 0 ms; trusting dummies for PvP feel (they skip client knockback and ping).
- Reach tiers closer than 3 studs (they feel identical).
- Trusting `GetNetworkPing()` unclamped on the server (it is client-influenced).
- Overlays drawn with server-created parts (they replicate to everyone and can enter queries).

---

## M6: One full kit with an ultimate

**Goal.** One kit, built move by move through the production workflow, balanced against the budget, with a meter and an ultimate that stay fair in a crowd.

**Definition of done**
- Identity sentence written; slot grammar filled (M1 string + 4 skills + special rule + ultimate).
- Every move passed the 8 gates of [[New Move Production Workflow]] (data before art; greybox playable on dummies).
- Kit power within budget; combo routes capped; every move has a counterplay contract.
- Meter on the server, ultimate cinematic only after server confirmation, protection capped.

**Read in order**
1. [[New Move Production Workflow]]
2. [[Ability Kit Design Principles]]
3. [[Move Roles and Counterplay]]
4. [[Power Budget and Kit Balancing]]
5. [[Move Sheet Template]]
6. [[Ability Framework]]
7. [[Designing a Combat Meter]]
8. [[Ultimate and Awakening Meters]]
9. [[Ultimate Move Staging]]
10. [[Multiplayer Cinematics and Fairness]]

Then [[Cinematic Camera for Ultimates]] and [[Ultimate VFX Escalation]] for the film itself.

**Starting numbers**
- Full route **25–35% HP** after scaling → OTK **3–4** without ultimate, **2–3** with; duel TTK **20–30 s** ([[Power Budget and Kit Balancing]]).
- Budget: `P = D×R + 0.5F + T` within **±15%** of `B = r×CD×S`; kits within **±10%** of each other ([[Power Budget and Kit Balancing]]).
- One launch, one bounce, one ender per combo ([[Move Roles and Counterplay]]).
- Meter: dealt **0.8** + taken **1.2** points per 1% HP, catch-up `1 + 1.0 × deficit`, parry +8, per-event cap **25**, **40 per 2 s** ([[Designing a Combat Meter]]).
- Awakening **25 s**, **0.8 s** protected intro, heal 10% HP, one-use finisher **≤ 30% HP** ([[Ultimate and Awakening Meters]]).
- Hit-confirmed ultimate film **2–4 s**; protection = film length **+ about 0.25 s** ([[Ultimate Move Staging]], [[Multiplayer Cinematics and Fairness]]).

**Tests**
- Dummy routes at 0/150/250 ms; budget test on the sheet ([[Power Budget and Kit Balancing]]).
- Cinematic: respawn mid-film, shift-lock, first person, two clients at 200 ms (still open in the open questions).
- FlashGate on every ultimate flash ([[Photosensitivity and Motion Settings]]).

**Traps**
- The "do everything" kit (mobility + damage + safety + control, no weakness).
- Animating before the data row exists; polishing VFX for a move that fails as a greybox.
- Starting the cinematic before the server confirms the hit; long invulnerability; taking an onlooker's camera.
- A meter that buys an unblockable *and* undodgeable hit, or refills itself.

---

## M7: HUD, onboarding, performance and QA

**Goal.** A new player understands the fight within three minutes, and a 20-player server holds up on a mid phone.

**Definition of done**
- HUD answers "Can I act? Can they act? What happened?" with status at the edges and the centre kept for callouts.
- Mobile cluster and layout editor; accessibility menu with presets; FlashGate and motion sliders.
- A teach-by-doing tutorial under about 3 minutes, using the real defence windows.
- Load test passed against thresholds written in advance; full QA grid run once.

**Read in order**
1. [[Combat HUD Design]]
2. [[Health and Posture Bars - Implementation]]
3. [[Cooldown and Status Display]]
4. [[Mobile Combat Button Layout]]
5. [[Combat Onboarding and Tutorials]]
6. [[Accessibility Settings Menu for Combat Games]]
7. [[Photosensitivity and Motion Settings]]
8. [[Combat Performance Budget at 20+ Players]]
9. [[Combat Load Testing Plan]]
10. [[Polish Checklist]]

**Starting numbers**
- Tutorial: objective line **≤ 8 words**, hints after **2–3 failures or about 8 s**, whole tutorial **under about 3 min**; Discovery counts sessions **under about 60 s** against you ([[Combat Onboarding and Tutorials]]).
- Flashes: WCAG allows **3 per second**; FlashGate allows **≤ 2 per rolling second** ([[Photosensitivity and Motion Settings]]).
- Touch buttons sized against the jump button (**70 px** small screens, **120 px** large); smallest tap target about **44–48 px** ([[Mobile Combat Button Layout]]).
- About **6** playing tracks per character, **8** at a peak; server memory `6.25 GiB + 100 MiB × max players`, kept **below 50%** ([[Combat Performance Budget at 20+ Players]]).
- Pass thresholds: heartbeat **≥ 58 Hz**, `Combat.*` **≤ 3 ms** per frame, **≤ 10 kbps** combat traffic per client, phones **30+ fps for 15 min** ([[Combat Load Testing Plan]]).

**Tests**
- 24 synthetic NPC fighters through `tryStartMove`; up to 8 Studio clients; a human playtest on phones; a soak with churn on a published private server ([[Combat Load Testing Plan]]).
- MicroProfiler with `Combat.*` labels, 30–90 frames in Timers mode ([[Profiling Combat with the MicroProfiler]]).
- Colour-blind presets checked on the status palette ([[Colour-blind Safe Combat]]).
- Full QA grid before the first public test ([[Combat QA Test Matrix]]).

**Traps**
- A tutorial with a wider parry window than the real game.
- A telegraph that only shows on high graphics quality ([[Graphics Quality and VFX Scaling]]).
- N × N fan-out of combat events; `Clone`/`Destroy` per hit (GC spikes).
- Testing only in Studio: Studio servers don't behave like production servers.

---

## M8: Ranked, arena and monetisation readiness

**Goal.** The game can host fair ranked duels, earn money without selling power, and answer cheaters with a ladder rather than a guess.

**Definition of done**
- 96-stud duel ring built to spec; normalised stats in ranked (template policy).
- Queue with MemoryStore tickets, a leased matcher and reserved-server teleports; ratings and visible ranks; leave = loss.
- One `ProcessReceipt` with `PurchaseId`s in the profile; cosmetics only, telegraph layer locked.
- Anti-cheat ladder: log → mitigate → review → restrict → kick → temp → perm.

**Read in order**
1. [[PvP Arena Design for Melee]]
2. [[Normalised PvP Modes]]
3. [[Rating Systems for PvP]]
4. [[Cross-Server Matchmaking on Roblox]]
5. [[Ranked Integrity - Smurfs Leavers Boosting]]
6. [[Seasons Tiers and Leaderboards]]
7. [[Auto-Parry Detection and Cue Design]]
8. [[Anti-Cheat Response Ladder and Ban API]]
9. [[Cosmetic Monetisation for Combat Games]]
10. [[Purchases and Receipts for Combat Cosmetics]]

See also: [[1v1 Arena Mode Spec]], the whole ranked duel mode end to end, with a round-logic module tested in Lune and a QA table.

**Starting numbers**
- Duel ring about **96 studs** across puts a wall in reach of a 20–30 stud ender from about a quarter to a third of positions ([[PvP Arena Design for Melee]]).
- Glicko-2 for 1v1; display `rating − 2×RD`; placement is the first ~**10** games ([[Rating Systems for PvP]]).
- Seasons **8–12 weeks**; soft reset `mean + (r − mean) × 0.5`, RD ≥ 150; ordered-store writes `30 + 5 × players` per minute ([[Seasons Tiers and Leaderboards]]).
- Queue-dodge lockouts **5 → 15 → 60 min** ([[Ranked Integrity - Smurfs Leavers Boosting]]).
- Built-in custom matchmaking: at most **2 custom signals**; `ReserveServerAsync` is marked deprecated, use `TeleportOptions.ReservedServerId` ([[Cross-Server Matchmaking on Roblox]]).
- US 18+ DevEx rate needs R15, so model an R6 game at the standard rate ([[Cosmetic Monetisation for Combat Games]]).

**Tests**
- Studio test purchases with forced save failures ([[Purchases and Receipts for Combat Cosmetics]]).
- `Pairing` and `Season` modules under Lune; leave mid-match resolves as a loss on the server.
- Anti-cheat dispatcher in shadow mode for a week before any automatic action.

**Traps**
- Selling stats, cooldowns, hitbox size or information; VFX skins that change the telegraph layer.
- A second `ProcessReceipt` assignment silently replacing the first; refusing at receipt time instead of prompt time.
- Using the TrueSkill name commercially; per-match leaderboard writes.
- Banning on the first violation (lag makes false positives).

---

## Decisions you still have to make

From the open questions (open decisions and follow-ups) and the schema 2 proposals:

| Decision | Options | Where it bites | Read |
|---|---|---|---|
| Move Data Schema v2 | Add: `cost.ether`, dash movement, interruptible flag, `HitEvent.status`, `branch.onConfirm`, per-move scaling group, armor windows as records (`kind`, `hits`, `threshold`, `dr`) plus an `ArmorBreak` tag and `tier`, invuln and counter windows (`vs`, `intangible`, `frontOnly`); and decide which Sable sheet-only fields (role, budget inputs, marker times) become schema | M4 (armor), M6 (kits) | [[Move Data Schema v2 Proposal]] (drafted 2026-11-05) · [[Move Data Schema]] · [[Armor Types and Hyperarmor]] · [[Invincibility Types]] · [[Move Study Template]] · [[Move Study - Fire Blade]] |
| Colour clashes | Lightning vs daze stars (notes make shock blue-white); poison vs regen vs wind (acid / mint / pale teal); show buffs on the body or not; one element owns gold; dark element violet; Light/holy vs stun gold | M3, M7 | [[Status Effect VFX Language]] · [[Colour-blind Safe Combat]] · [[Element Themes]] |
| Server authority status | **Resolved 2026-11-05:** fully released on 9 Jul 2026, opt-in ([DevForum, 9 Jul 2026: "[Full Release] Ship Fair And Competitive Games with Server Authority"](https://devforum.roblox.com/t/full-release-ship-fair-and-competitive-games-with-server-authority/4727993)). The movement-validation docs page's "beta" line is stale. Still a migration (BindToSimulation, 8 tracks per Animator) before relying on it for slides and anti-exploit | M1, M4 | [[Slide Wall-run and Climb on Roblox]] · [[Exploit Case Studies in Roblox Combat]] |
| Audio upload quota | 100/month via Open Cloud vs 2,000/30 days; check current docs | M3 | [[Combat Audio in Roblox - Sound vs Audio API]] |
| VFX Forge version | Stay on 1.4.5 or upgrade to v2 before building the library | M0, M3 | [[VFX Forge v2 Upgrade Guide]] |
| Data gaps to fill | **Filled 2026-11-05:** dagger, greatsword and scythe blockstun and link gaps; spear (and greatsword, scythe) extended hurtbox now 1–2 studs short of the hitbox; Fire Blade base tier punishable on block. | M4, M5 | [[Combat Balancing Numbers]] · [[Hitboxes vs Hurtboxes and Reach]] |
| Footage | TSB dash distances and cooldowns; Deepwoken slide and wall-run numbers | M1 | [[Movement in Deepwoken TSB and JJS]] |
| Studio checks parked under decisions | Bloom threshold above 1, Atmosphere haze on particles, ExposureCompensation on unlit VFX; run the load test; accessory handle defaults and Avatar Settings on an R6 StarterCharacter | M3, M7 | [[Post-processing and VFX Interaction]] · [[Combat Load Testing Plan]] · [[Avatar Filtering for Fair Combat]] |

Design choices the roadmap leaves to you (the notes give a default):
- **First weapon class.** The learning path starts with fists, then katana ([[Combat Animation MOC]]).
- **Perfect-parry tier.** Default none at launch, or a cosmetic-plus-posture one on the first 0.08 s ([[Choosing Parry and Feint Values for Roblox]]).
- **Stamina bar or not.** "One meter too many is worse than none" ([[Combat Movement Tech]]).
- **Lock-on.** Soft assist or an option, not the only mode ([[Combat Camera]], [[Mobile Targeting and Soft Lock-on]]).
- **Ultimate shape.** Default: awakening with one one-use finisher ([[Ultimate and Awakening Meters]]).
- **Ranked format and rating.** 1v1 → Glicko-2; teams → OpenSkill ([[Rating Systems for PvP]]); normalisation default is template ([[Normalised PvP Modes]]).

## Sources and links
- Built from: [[Combat Craft Start Here]], every folder MOC, [[New Move Production Workflow]], [[Two-Week Practice Plan - Animation and VFX]], and the TL;DR sections of the notes linked above (read 2026-11-05).
- Companion notes: [[Top 50 Rules]] · [[Glossary]] · [[API Facts Checked]] · [[Move Study Template]]
- Maps: [[Styl Animator MOC]] · [[VFX Forge MOC]] · [[Combat Animation MOC]] · [[Anime PvP VFX MOC]] · [[Combat Systems MOC]] · [[Game Feel MOC]] · [[Game Breakdowns MOC]]

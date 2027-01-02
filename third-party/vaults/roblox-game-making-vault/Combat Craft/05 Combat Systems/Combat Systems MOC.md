---
tags: [moc, combat, index]
source_confidence: medium
updated: 2026-11-05
---
# Combat Systems MOC

> [!tldr]
> Combat systems engineering for a Deepwoken-style R6 anime PvP game on Roblox. The server owns outcomes, the client owns feel, all numbers live in data, and every remote is validated. Start with the architecture, then the state machine, hitboxes and validation. Mechanics and references come after.

Revised 2026-11-05: index lines for the frame-advantage and spacing notes updated to the fixed defaults and the recomputed whiff-punish floor (see [[Frame Advantage and Pressure in Roblox Combat]]).

## Start here
1. [[Combat Architecture Overview]]: the pipeline, module split, authority table, choosing a hit model.
2. [[Combat State Machine]]: states, flags, deadlines, action tokens.
3. [[Hitbox Design]]: the real spatial-query APIs, boxes vs sweeps, dedupe.
4. [[Server Validation and Lag Compensation]]: rewind, reach/angle/LOS, defender-favoured windows.
5. [[Hit Timing - Markers vs Timers]]: markers for feel, data timers for the server, tests that keep them equal.
6. [[Starter Combat Framework]]: the sketches above combined into one module layout. It has the file tree, strict interfaces, one M1 traced from input to VFX, the startup order, and a table of where each sketch plugs in. The pure core (`Types`, `MoveRegistry`, `Timeline`, `StateCore`, `Guard`, `Priority`, `Resolve`, `HitQueue`, `M1Chain`, `CombatCore`) is in `_framework/` and ran in Lune, 34/34 (with hitstun decay since 2026-11-05). Server and client services are untested. Also has a 3-day checklist for roadmap M1–M2.

## Mechanics
- [[M1 Combo System]]: chains, finisher, server step tracker, the true-combo rule.
- [[Block Parry and Posture]]: resolve order, parry windows, posture and guard break.
- [[Counter Stances and Reversals]]: five counter shapes (stance, parry-riposte, invincible reversal, armored, reflect/aura), what beats counters, risk/reward table (TSB, JJS, Deepwoken), starting values, window-vs-hit resolution cases, cinematic counters, strict Luau `Counter` module (untested).
- [[Combo Breakers and Bursts]]: TSB evasive and Burst Out, JJS evasive meter and anti-team burst, Deepwoken Vent, GGST Psych Burst, Tekken 8 Heat Burst, SF6 Drive Reversal; baitable-burst rules, our design, strict Luau `Burst` module (untested).
- [[Dodge Dash and I-frames]]: client movement, server i-frames, roll cancel, evasives.
- [[Combat Movement Tech]]: movement verb set (dash, slide, slide-jump, air dash, wall-jump, climb, momentum), gates and chain caps, movement into attack, movement as defence with attack-height tags, chase vs escape balance, starting values.
- [[Slide Wall-run and Climb on Roblox]]: client-owned slide, slide-jump, wall-jump, climb and wall-run on one LinearVelocity, Spherecast ground and slope, wall probes, Humanoid states, server move audit with budgets and chain caps, minimal movement monitor, observer intent (strict Luau, untested).
- [[Stun Hitstun and Knockback]]: stun types, frame advantage, owner-applied knockback.
- [[Ragdoll on R6]]: Motor6D to BallSocket, Humanoid state on the owner.
- [[R6 Ragdoll Joint Limits and Setup]]: per-joint BallSocket values (neck 30/±40, shoulders 110/±85, hips 40/−5..80 as a hinge), dedicated R6 attachment layout vs copied C0/C1, NoCollide pairs and kept Torso–limb collisions, collision group, owner recovery snap plus get-up (strict Luau, untested).
- [[Ragdoll Bugs and Fixes]]: flinging, limbs through the floor, stuck ragdolls, ownership and recovery bugs by symptom → cause → fix, debug procedure.
- [[Combo Scaling Resets and Air Combos]]: proration, hitstun decay, juggles, caps.
- [[Launchers and Air Combo System]]: launch-to-landing state flow, gravity scaling and juggle decay numbers, same-curve float on both owners (Line-mode LinearVelocity), strict Luau sketch (untested).
- [[Ground Slams Bounces and OTG]]: landing outcomes, slam physics, one bounce per combo, OTG window and scaling, techs, wall-hit counting.
- [[Directional Influence and Knockback Escapes]]: escape ladder by phase, Smash DI/SDI/LSI numbers and JJS directional influence, how much victim agency helps vs breaks combos (Smash 64 to Ultimate), 3D DI maths (perpendicular bend with a 12° cap growing to 18°, ×0.90–×1.10 speed band, 25 studs/s floor), server-resolved DI from an unreliable intent stream (`MoveDirection` is NotReplicated), latency and cheat bounds, defaults per move; pure `KnockbackDI.luau` ran in Lune (40 checks with the tech module), server `DIService` (untested).
- [[Techs Breakfalls and Ragdoll Cancels]]: Smash, Tekken, DBFZ, GGST, SF6 and JJS tech rules, tech vs ragdoll cancel vs wake-up, our set (quick rise, tech roll, air tech after per-hit untechable time, held-direction wall recovery), −0.25/+0.10 s window with 0.6 s anti-mash lockout and capped grace, tech chasing in 3D, mash vs timing vs hold; pure `TechWindow.luau` ran in Lune, `TechService` wiring (untested).
- [[Input Buffering Cancels and Feints]]: buffer, cancel rules, feints, trades.
- [[Cross-Device Combat Input Architecture]]: one verb list on the Input Action System (KBM, gamepad, touch `UIButton`), IAS vs CAS vs UIS, PreferredInput, device-neutral dash direction, hold-to-repeat M1, strict Luau sketch (untested), flagged IAS uncertainties.
- [[Cooldowns Stamina and Resources]]: server timestamps, stamina, mana/ether.
- [[Meter Systems Across Games]]: SF6 Super/Drive/Burnout, GGST Tension/R.I.S.C./Positive Bonus/Burst, Tekken 8 Heat and Rage, For Honor Revenge, Overwatch ult charge, TSB/JJS awakening, Deepwoken Ether/Tempo; fill sources, drains, purchases, comeback vs snowball, take/leave.
- [[Designing a Combat Meter]]: meter jobs, gain maths solved from the target fill point, 3-shape comeback/snowball simulation, decay and banking, anti-loop and anti-farm rules, what meter must never buy; pure `Meter.luau` ran in Lune (27 checks), server wrapper with attributes (untested).
- [[Ultimate and Awakening Meters]]: install vs single move vs awakening with one-use finishers, recurring rules (kept on death, heal, protected intro, timer bar, no gain while active), keeping awakened players answerable, our 25 s awakening spec, server flow sketch (untested).
- [[Ultimate Design - Bedrock Hundred]]: worked ultimate (melee rush): 0.55 s blockable, parryable dash-in; on a server-confirmed hit, a 2.90 s shared cinematic with both fighters locked and protected; 27% HP; two MoveDefs, beat sheet, shots, Styl, Forge, SFX, QA card ([[Ultimate Showcase]]).
- [[Ultimate Design - Umbral Meridian]]: worked ultimate (beam): rooted void beam with a locked aim line 0.85 s before it fires, no camera taken from anyone, unblockable but dodgeable, 10 ticks for 26% HP; MoveDef, telegraph, fairness, Styl, Forge, SFX, QA card.
- [[Ultimate Design - Inkwell Sanctum]]: worked ultimate (domain): awakening as a JJS-style domain, 0.8 s protected intro, visual-only environment swap behind an ink wipe, 25 s zone giving the caster ×1.20 damage to targets inside; counterplay, clash rule, Styl, Forge, SFX, QA card.
- [[Ability Framework]]: data-driven skills, runner, armor, aim clamp.
- [[Status Effects]]: stacking rules, central tick, combat tag.
- [[Projectiles in Melee PvP]]: ranged as gated moves, travel time vs hitscan, server-simulated shots with capped fast-forward, spawn checks, FastCast status, strict Luau service (untested).
- [[Hitboxes vs Hurtboxes and Reach]]: disjoints, extended and shrunk hurtboxes, whiff punishing, reach tiers, extended-hurtbox part plus reach-validation change, strict Luau sketch (untested).

## Armor, priority and invincibility
- [[Armor Types and Hyperarmor]]: one vocabulary (Reduction, Hits, Threshold, Hyper, TrueHyper) replacing the vault's mixed "super armor" terms, answers that beat every armor (throw, parry, dodge, `ArmorBreak`), poise as threshold armor, armor as a deadline record in move data (schema 2), red-rim readability with absorb/break/TrueHyper cues.
- [[Clashes Trades and Attack Priority]]: armor > tier > same-tier ladder (lights trade, heavies clash) inside a 0.05 s window, counter-hit and punish-counter multipliers, deterministic batched server resolution sorted by time/tier/id, float-epsilon trap; pure `Priority.luau` ran in Lune (25 contact rows, 200 shuffled batches).
- [[Invincibility Types]]: strike/throw/projectile deadlines, control immunities (stun, ragdoll, grab, combo) vs damage invulnerability, intangible vs invincible and hit-set dedupe, counters in the parry slot, schema fields and cues.
- Game examples: [[Armor in Souls For Honor SF6 and Roblox Games]].

## Grabs, throws and carries
- [[Grab System Architecture]]: phase flow, weld vs anchor vs per-frame CFrame, ownership, Humanoid states, who plays the paired clips, strict Luau session sketch (untested).
- [[Grab Escapes Techs and Edge Cases]]: normal vs command grabs, tech windows at Roblox latency, throw immunity, mash escapes, edge-case table, anti-exploit.
- [[Carry Grip and Execute]]: Deepwoken knock/carry/grip as a death gate, our rules, carry and grip engineering.

## NPCs, mobs, bosses and dummies
- [[NPC Knockback Juggles and Ragdoll]]: server-owned bodies (`SetNetworkOwner(nil)`, re-assert after ragdoll/weld), Humanoid state fights (PlatformStand + upright AlignOrientation airborne, Physics + GettingUp off for ragdoll), brain interrupt for paths and movers, shared juggle curves, client smoothness options incl. client-simulated NPC visuals, AnimationController vs Humanoid, performance levers, strict Luau `NpcBody` (untested).
- [[One Combat Path for Players and NPCs]]: one `applyHit` with a `Body` interface (`PlayerBody` vs `NpcBody`), NPC brains through `tryStartMove`, which differences stay in the pipeline (rewind NPC victims, defender-favoured NPC attacks), strict Luau sketch (untested).
- [[Training Dummies for Combat Testing]]: dummy modes (Block, Mash, Counter, Juggle, Record/Replay), true-combo gap checker, frame advantage, DPS meter, juggle and stun readouts, player-like dummy mode, strict Luau `DummyStats` (untested).
- [[Boss Combat Design]]: test/teach/gate, pattern bags plus trigger strings (Duke's Strong Left → golem quiz), range and anti-kite filters, delayed attacks as separate moves, punish windows (signalled openings, anti-greed teleport, earned openings), parryable vs other answers (Sekiro perilous, Deepwoken tags, 60-80% parryable), phases, boss posture and stagger, Souls/Sekiro/MMO take-leave table.
- [[Boss Telegraphs and Fairness]]: pose/hold/sound/mark layers, timing floors (0.5 s tell, 0.45 s aim lock, ~3 s room-wide, 1-1.5 s sweet spot), latency budget for reading a boss, speed-up re-check, distinct tells per answer, ten fairness rules (off-screen, hitbox = visual, one hit never kills), auto-parry cheats, arena escape formula and camera rules, Deepwoken arena bug classes.
- [[Boss AI Architecture on Roblox]]: server perception/decision/action vs client presentation from one cast message, HFSM with global interrupts + pattern bag + follow-up queue, boss-only move data validated at load, who the boss sees (no melee lead, defender-side hit timing), skip-ahead client playback, ownership and giant rigs, performance, strict Luau BossBrain/PatternBag/presenter (untested).
- [[Multiplayer Boss Scaling and Aggro]]: attention dilution maths (4 players ≈ 6.4× solo), Deepwoken HP scaling table, scale vs don't-scale knobs, WoW threat and FFXIV terms vs our tankless threat (decayed damage + parry credit + proximity, 110/130% hysteresis, forced rotation), flinch budget, contribution gates, strict Luau Threat (untested).
- [[PvP Practice Bots]]: player-like bots through `tryStartMove` with human handicaps (0.15 s perception, log-normal reaction with floor, virtual input lag, readable-tell rule against input reading), four decision layers (spacing, turn from frame advantage, EV + softmax option choice, decayed habit memory for conditioning), computed react-in-time table per tier, SF6/KI Shadow/Tekken Ghost references, labelled bots in low-population queues; pure `BotBrain.luau` ran in Lune (28 checks), Roblox wrapper (untested).
- [[PvE Loop That Trains PvP]]: loop tiers (open world → elites/events → dungeons → raids → faction raids → PvP), a 9-stage verb curriculum (Deepwoken Depths Trial ladder, Trial of One parry check), mob timing at vault values (≥ 0.46 s reactable, 0.20 s + grace, no wider PvE windows), bad-habit table (no whiff punish, AoE/kite/sky-camp, out-heal, immunity, infinite NPC stun, non-combat grind), PvE-only `vsMob` stat channel vs GPO Slayer's Armor leak, Depths risk/yield rules, third-party heat rule.
- [[Mob Archetypes for Combat Games]]: nine archetypes (fodder, bruiser, pack, exploder, ranged, summoner, duelist, elite variant, mini-boss) with Deepwoken examples and hits-to-kill, per-archetype rules, attack tokens on the target (2 melee / 1 heavy / 1 ranged, 0.35 s stagger, release on death), duelist mobs as low-tier practice-bot brains, `MobDef`/`MobVariant` data shape (untested), server cost per archetype, bait caps (Sharko Rumbling).
- [[Dungeons Raids and Encounter Pacing]]: formats table (Blox Fruits Pirate Raid/Factory/raids, GPO Colosseum/Impel Down/Whole Cake, Deepwoken trials, Type Soul faction raids), build/breather/peak/boss rhythm, spawn director, scale counts not hits, contribution and points-shop rewards vs last-hit loot, PvP around PvE, server cost and streaming (alive caps, sleep, reserved servers, `Persistent` bosses).
- [[Bot Difficulty Without Cheating]]: allowed knobs vs forbidden stat cheats, SF6-style tactics + execution axes and pressure gauge, four-tier parameter table, mistakes that teach, fixed tier per match, self-play and per-tier Glicko-2 calibration.

## Networking, presentation and security
- [[Replicating VFX and Sounds]]: hints over unreliable remotes, echo suppression.
- [[Anti-Exploit for Combat]]: threat table, guards, rate limiter, suspicion scoring.
- [[Network Feel and Latency Budgets]]: the three clocks of feel, latency chain table, budgets per layer, what Roblox interpolates (undocumented, measure it), GetServerTimeNow / GetNetworkPing / UnreliableRemoteEvent facts, favour-attacker vs favour-defender table, what to borrow from rollback netcode.
- [[Client Prediction of Combat Feedback]]: predict / confirm / roll back table, seq numbers and outcome codes, per-target echo suppression, strict Luau sketch (untested).
- [[Ping and Parry Fairness]]: where the defender's reaction time goes (worked table), ping-scaled parry grace (Deepwoken: up to +0.1 s), capped latency lead, combos under ping, smoothed-ping sketch (untested).
- [[Server-side Animation Markers and Clip Timing]]: server `GetMarkerReachedSignal` evidence to Oct 2025 (not reliable for hits), reading marker times with `AnimationClipProvider` (KeyframeSequence and CurveAnimation), start-up audit sketch (untested).
- [[Detecting Clients That Ignore Knockback]]: make it worthless first, push and float compliance checks with ping-shifted timing and wall casts, escalation tiers, strict Luau monitor (untested).
- [[Avatar Filtering for Fair Combat]]: one server owner for appearance on our R6 StarterCharacter; filter the HumanoidDescription before applying (blocky parts, capped Hair/Hat/Face/Neck, no layered, banned ids, colour clamp), `ApplyDescriptionResetAsync`, accessory sanitising (CanQuery/CanTouch/CanCollide false, Massless, effects stripped), honesty-envelope check, Include-list hit queries, Avatar Settings as backup; strict Luau sketch (untested).
- [[Exploit Case Studies in Roblox Combat]]: master table (mechanism, what the client controls, server signals, mitigation, false-positive risk) for auto-parry bots, reach, kill aura, speed/fly, teleport/noclip, animation spoofing and hiding, remote spam, cooldown bypass, damage abuse, Humanoid god mode, lag switching, macros; Deepwoken patch-note incident log (macro design fixes, anim-hide fixes, anti-cheat false positives); platform context (Hyperion, Device Trust, Ban API).
- [[Auto-Parry Detection and Cue Design]]: why bots can't be blocked, server reaction/lead model, bot signatures vs rhythm readers, cue = what's visible (telegraphs from server intent, no hit time in hints, feint/delay variants, ±1-2 frame jitter, sound-cue trade-offs, decoy cues), strict Luau `ParryStats` (untested).
- [[Anti-Cheat Response Ladder and Ban API]]: signal confidence classes, log → mitigate → review → restrict → kick → temp → perm ladder, BanAsync/UnbanAsync/GetBanHistoryAsync facts, alt and device-block policy, Device Trust levels and a combat-game policy (Windows still `Unknown`), strict Luau consequence dispatcher (untested).
- [[Combat Network Protocol]]: every combat remote and message in one place, with canonical names and aliases (`Intent`, `HitClaim`, `DIStream`, `AimStream`, `CombatEvents`, `CombatFx`…), payloads with byte estimates, rates, validation, the buffer batching envelope, seq/ack for predicted hits, server-time stamping, 24-player bandwidth arithmetic, the attribute inventory and the docs facts re-checked 2026-11-05; strict Luau `NetBatch` (untested).
- [[Remote Hardening for Combat]]: router order, remote inventory with rates, intent-only payloads, validation rules, server cooldowns, honeypot and directional remotes, fuzz/abuse tests, strict Luau `CombatRouter` (untested).

## Performance at 20+ players
- [[Combat Performance Budget at 20+ Players]]: one budget table for animation tracks, VFX, voices, network (S→C and C→S), server heartbeat and hit queries, and memory; fan-out arithmetic; the docs' server memory formula; a thermal-throttling proxy for phones.
- [[Profiling Combat with the MicroProfiler]]: opening it everywhere (Studio, phone browser, live server dump), reading frames and engine labels, the `Combat.*` label scheme, error-safe `Prof.run` plus counters (strict Luau, untested), Script Profiler and memory categories, combat recipes.
- [[Combat Load Testing Plan]]: test ladder (synthetic NPC brawlers through `tryStartMove`, up to 8 Studio clients, human playtests on phones, soak with churn, soft launch), sampler fields, pass thresholds written in advance, curve reading, a 45-minute playtest script.

## QA and testing
- [[Combat QA Test Matrix]]: 14 situations per move (hit, block, parry, dodge, whiff, trade, clash, stun interrupt, during hit-stop, wall, air, NPC, death, respawn) × 0/100/250 ms × KBM/touch/gamepad, smoke/change/full tiers, test card format, balance regression flow, playtest session types, what fighting-game frame-data QA teaches.
- [[Combat Bug Taxonomy and Triage]]: eleven classes (desync, ghost vs phantom hit, double hit, stuck state/animation/camera, infinite, exploit, eaten input, device-only) with causes and first checks, severity by fairness, priority = severity × reach, triage flow, structural fixes, tracker fields.
- [[Reproducing Combat Desyncs]]: two pictures on one clock, `(slot, seq)` action ids, Network Simulator (Beta) profiles and `NetworkSettings` properties vs legacy `IncomingReplicationLag`, `CombatTrace` sketch, log-joining table, seeded outcome randomness, `StudioTestService` scenarios (untested).
- [[In-game Bug Reports with Combat Logs]]: per-player combat ring buffer and report sanitizer (ran in Lune), server report service with three-level rate limits, Secrets and 429 backoff (untested), client button with `LogService.MessageOut`, no personal data, own endpoint vs Discord webhook.
- [[Automated Combat Tests]]: pure `Resolve` contact/exchange rules and table-driven matrix, stuck-state fuzzer (5,000 seeded fights, catches an injected bug; ran in Lune), TestEZ vs Jest-Lua, `StudioTestService` multi-client scenarios, Open Cloud Luau Execution CI limits and runner, balance regression gates.
- [[Combat Debug Overlays]]: client-drawn overlays from server data (no first-party debug-draw API found; HandleAdornments and `WireframeHandleAdornment` facts), predicted/server/rewound colour language, limb-adorned hurtboxes, frame-data strip, state inspector, network graph from `Stats` plus router counters, trace scrub replay; strict Luau `HitboxDraw` (untested).
- [[Developer-only Combat Tools and Permissions]]: server-side roles (UserId, owner, `GetRolesInGroupAsync`, Studio), per-tool min role and live policy, overlays-as-information leak table, unranked when tools are on, watermark, kill switch, audit log; strict Luau `DevAccess` (untested).

## Destructible environments
- [[Destructible Environments Architecture]]: cosmetic / state / geometry classes, swap vs `GeometryService` (verified member list, Fragment and Sweep live since Jul 2026) vs voxel modules vs Terrain, seed-and-impact replication with attribute state, knock-through rules, strict Luau `DestructionService` (untested).
- [[Map Restoration and Destruction Budgets]]: regen timers and round resets, terrain snapshots (`ReadVoxels`/`WriteVoxels`, `CopyRegion`/`PasteRegion`), occupancy check before restore, debris lifecycle, sleep thresholds, Workspace collision groups (PhysicsService methods deprecated), budget table, strict Luau terrain crater helper (untested).
- [[Walls Ledges and Hazards in Combat]]: surface roles as tags (`SplatWall`, `NoSplat`, `Climbable`, `NoParkour`, `Hazard`, `RingOut`), wall rules from Tekken and Strive (one splat per combo, corner relief), ledge heights vs our climb verbs, ring-out policies per mode, hazard rules after For Honor's ledge camping, strict Luau splat cast and server hazard and ring-out loop with kill credit (untested). Layout side: [[PvP Arena Design for Melee]].

## Ability kit design
- [[Ability Kit Design Principles]]: identity sentence (range, win condition, rule, weakness), fighting-game archetypes, slot grammar (starter/extender/ender/mobility/counter + special + ult), Riot and Blizzard principles, "do everything" score, synergy.
- [[Stance Systems Design]]: what a stance changes (moveset, numbers, defence, mobility, weapon form), switching costs (time, cooldown, resource, exposure, enders), anti-rock-paper-scissors rules (edge under ~15%, visible stances, universal answers), transformations as stance keys, strict Luau `Stances` data + `StanceService` slot-to-move resolver (untested).
- [[Weapon Arts and Criticals]]: fixed crits (Deepwoken, Type Soul) vs socketed arts (Elden Ring Ashes of War, Sekiro Combat Arts), one job per art, telegraph and cooldown floors, stance arts (Unsheathe), talent modifiers as data (`ArtMods`, untested).
- [[Move Roles and Counterplay]]: seven roles with frame and cooldown bands, the counterplay contract (tell, startup, answer, punish or condition), answer matrix, cooldown vulnerability windows, capped combo routes, mix-up coverage per kit.
- [[Power Budget and Kit Balancing]]: TSB/JJS damage per cooldown second (computed), OTK and TTK targets, budget formula `P = D×R + 0.5F + T` vs `B = r×CD×S`, untested budget test, tuning loop and telemetry.
- [[Move Sheet Template]]: fill-in kit and move template plus a fully worked kit (Sable, Gale Fist) with frame data, hitboxes, tags, hooks, routes with scaled damage, frame checks and a Luau data row.
- [[Kit - Wren]]: worked rushdown kit (daggers): 0.28 s lunge starter, cross-up extender, Sting-stack ender, i-frame hop with a feintable stab; 33.3% full route (OTK 3.0), kit power 56.6; validated MoveDef rows, routes with decay from the starter, matchups, Styl/Forge/SFX hooks, QA card ([[Kit Showcase]]).
- [[Kit - Oriel]]: worked zoner kit (spear and glass projectiles): three-shard volley, 8–16 stud launching lance with a dead zone, delayed ground eruption, backward blink with a reflecting decoy; 25.3% full route (OTK 4.0), kit power 61.2; beam ultimate.
- [[Kit - Torva]]: worked grappler kit (fists): Hits-armor lunge, 0.46 s untechable command grab into a bounce, strike-confirmed slam, Threshold-armor tackle, wall-splat passive; 26.6% full route (29.5% at a wall), kit power 60.7 (armor in startup priced 2026-11-05); domain ultimate.

## Elements
- [[Elemental Mechanics Design]]: one verb per element (fire pressure, ice control, lightning speed and chain, wind displacement, shadow deception, metal armour, blood sustain at a cost), designed weaknesses and universal answers, "never gets" list, soft-counter wheel (±4 points, uniform-pick win rates 49.4-50.6%, ran in Lune), reaction set and spam rules, primary/secondary builds, telemetry and balancing by element.
- [[Elemental Reactions as Data]]: element tags on hits, decaying auras, reaction table as data (Genshin gauge, aura tax and ICD, simplified to one reaction per hit), deterministic resolve order, pure `ElementReactions.luau` + `ReactionConfig.luau` (ran in Lune, 58 checks incl. shuffled-table determinism), server `ElementService` wiring and step order (untested).
- VFX side: [[Elemental Reaction VFX]]. Game examples: [[Elements in Deepwoken Genshin and DOS2]].

## Progression vs PvP balance
- [[Progression vs Skill in PvP]]: opening-race model (ran in Lune), power ratio E and break-even opening share `E ÷ (1+E)`, OTK breakpoints, power-gap targets per mode, Deepwoken P15 vs P20 and Blox Fruits bounty worked examples, power creep rules.
- [[Stat Soft Caps and Diminishing Returns]]: piecewise, breakpoint, hyperbolic, saturating and soft/hard curves, additive-vs-multiplicative stacking (Deepwoken resist formula), curve picks per stat, `StatCurve.luau` (ran in Lune, reproduces the wiki's resist examples).
- [[Normalised PvP Modes]]: full, clamp, band, compress, template and fixed policies; GW2 sPvP, WoW Legion templates and their BfA removal, GPO BR, TSB, Deepwoken Chime, Elden Ring ranges; server-side `StatPolicy.luau` (ran in Lune).
- [[Build Meta Management and Telemetry]]: AnalyticsService custom events and limits, archetype labels, Wilson intervals and sample sizes, Riot-style flag rule (`BuildStats.luau`, ran in Lune), pick × win quadrants, counter design, respec costs, creep tracking.
- [[Weapon Enchants and Modifiers]]: five layers of item power (class, quality, affinity, enchant, cosmetic), rarity buys options not size, perk budget and per-mode caps, stacking rules (no duplicates, one per group, flat proc damage), enchants priced in power ratio E (Blox Fruits Deadly + Vampiric ≈ 1.22), two `applyHit` hooks, persistence and trade/dupe basics; `EnchantRules.luau` (ran in Lune).
- [[On-hit Procs Deterministic vs Random]]: counter, buildup, true chance and PRD triggers with ICDs; measured proc spread in a 12-hit duel; trigger choice per mode; secret-seed hash for replayable, unpredictable procs; `ProcEngine.luau` (ran in Lune, 23 assertions, PRD constant matches Dota's).
- Game example: [[Deepwoken Builds and Progression]].
- [[Races and Passive Traits in PvP]]: how much a race passive can matter (E and break-even share), 5-point trait budget, six example races with Lune duel win rates (0.500–0.519), meta-race causes and telemetry triggers, head-slot visual rules, race rules per mode.
- [[Rerolls Gacha and Policy for Race Systems]]: pick vs earned vs paid rerolls, paid-random-item rules for race rolls, conditional no-repeat odds (Deepwoken Capra 2.13% not 1.82%; wiki tables sum to 99.83% and 104.11%), fail-closed `PolicyGate`, `RerollOdds.luau` (ran in Lune), earned-token `RerollService` (untested).
- [[Race Data and Passives - Server Implementation]]: `RaceData` as pure data, race-then-`StatPolicy` stat building, one clamped race bucket in `applyHit`, policy + race-rule table per mode, spawn wiring; 39 Lune checks.

## Move data and tooling
- [[Move Data Schema]]: one typed pure-data `MoveDef` per move in `ReplicatedStorage/Combat/MoveData` (require-by-string, `{x,y,z}` vectors, per-outcome recovery, marker-named hits, tags, hooks), recursive `deepFreeze` (table.freeze is shallow), runtime compile to Vector3/CFrame, how SF6 wikis and Unreal DataTables store frame data. Pure modules ran under Lune.
- [[Move Data Schema v2 Proposal]]: **proposal awaiting your decision**; every field the vault reported missing from schema 1 (mana/Ether cost, movement, interruptible, status on hit, on-confirm branch, scaling group, tier and armor/invuln/counter records, registry-key `anim`, height, hurtExtend) with type, default, who asked and migration impact; four breaking changes and a `migrate1to2` plan.
- [[Weapon Movesets - Full Data]]: one full moveset per weapon class (fists, dagger, sword, greatsword, spear, scythe): M1 chain, heavy, critical, running attack, aerial, chip and posture, as schema-1 `MoveDef` rows plus a v2-shaped sidecar (reach tier, extended hurtbox, lunge, height), with Forge/SFX hooks and Styl clip pointers. All six Luau blocks passed the unmodified framework validator plus decay, jitter, punish, reach and art checks under Lune (647 checks); 17 source conflicts listed.
- [[Validating Move Data at Startup]]: three layers (export, pure invariants in CI and at boot, engine checks), the `MoveValidator` (ran under Lune, caught all injected bugs), Lune/Jest-Lua/TestEZ specs, marker and asset checks via `AnimationClipProvider` and `GetProductInfoAsync`, fail-hard vs warn policy.
- [[Live Tuning and Balance Configs]]: four speeds of change (attribute dev panel, `SetTestingValue`, experience configs JSON overrides + kill switch, publish), all-or-nothing `MoveOverrides.apply` (ran under Lune), registry swap and client sync, refresh policy, Open Cloud configs endpoints (Beta), clone-require hot reload.
- [[Spreadsheet to Luau Move Data Pipeline]]: moves.csv + hits.csv → validated, deterministic, typed `Moves.luau` + JSON snapshot (Python exporter run on sample CSVs), patch notes from snapshot diffs with buff/nerf labels, Rojo JSON vs generated Luau, CI stale-file gate.
- [[Public Test Servers and Balance Rollouts]]: hotfix / balance patch / season cadence with freeze windows, three ways to build a PTS on Roblox (separate test experience, secure test place in the live universe, per-player config targeting), PTS rules (unlock all, nothing saved to live, env-tagged telemetry, feedback form), rollout pipeline with outdated-only restarts and bleed-off, abort criteria, strict Luau `EnvInfo` (untested).

## Asset production pipeline
- [[New Move Production Workflow]] (in 00 Home): pitch → data → greybox → animation → VFX → SFX → integration → test → approval, with a gate, reviewer and pass list per stage, a `status` column in the sheet, and a send-back table.
- [[Combat Asset Naming and Folder Structure]]: one move id as the root of every name (clip keys, `<move id>_<beat>` hook ids and template names, `CC_` asset titles with `_v<n>`), ReplicatedStorage vs ServerStorage layout, what lives in Rojo/Argon files vs the place, sync-by-id checks.
- [[Asset Registry and Preloading]]: `AssetIds` data module with owner and source per entry, `AssetRegistry` lookups and per-kit `PreloadAsync` (client), `AssetAudit` cross-check of moves, templates and banks, CI grep for stray ids, Open Cloud bulk uploads (strict Luau, untested).
- [[Roblox Packages for Combat Content]]: what to package (VFX library, weapons, dummies) and what not (code, data, clips), package facts checked against the docs, lobby + match release order, BuildId handshake, dev/stable pairs, drift check.
- [[Asset Ownership Backups and Creator Store Hygiene]]: group ownership and universe grants, live clip load check, Asset Privacy scope, Creator Store distribution rules, backup table and restore drill.

## Reference
- [[Combat Balancing Numbers]]: frame data vocabulary and starting values.
- [[Deepwoken Mechanics Reference]]: verbs, sourced numbers table with confidence per row, disagreements, patterns to borrow.
- [[Deepwoken Parry Feint and Posture Numbers]]: parry cooldown, reset and auto-parry, guard break, posture caps, hitstun, feint rules.
- [[Deepwoken Dodge Roll and Tempo]]: roll i-frames, roll-cancel penalty, rollcatch gap, Tempo and Vent, sprint momentum.
- [[Open-source Combat Kits Review]]: hitbox libraries, WCS, tutorials (right vs wrong).

## Parry, feint and anti-spam design across games
- [[Parry Systems Across Games - Numbers]]: big sourced table (Sekiro, Elden Ring, DS3, For Honor, Mordhau, Chivalry 2, SF6, SF3, Garou, Guilty Gear, Smash, Absolver, Hellish Quart, Deepwoken, Blade Ball, Combat Warriors, Arcane Odyssey and more) with confidence per row and disagreements.
- [[Feint and Mix-up Design Across Games]]: feints, morphs, bashes, throws vs parry, the defender's safe answers, a mix-up triangle for your game.
- [[Anti-Spam and Whiff Penalties]]: the five levers, penalty table, break-even coverage maths, cooldown + shrink + refund sketch (untested).
- [[Choosing Parry and Feint Values for Roblox]]: recommended starting values and tuning ranges, reaction budget by ping (50–250 ms), feint lockout maths, data module, tuning procedure.

## Offense theory (fighting games → 3D melee)
- [[Offense Theory for 3D Melee]]: concept → 3D Roblox translation table (turn, pressure, block strings, frame traps, tick throws, shimmy, oki, footsies, reversal, conditioning, OS) mapped to Deepwoken/TSB/JJS, answer-type "high/low" axes, the defence loop, computed payoff equilibria (even −2.5%, plus +0.8%, free feints +70%, grab threat halves turtling), yomi and latency.
- [[Frame Advantage and Pressure in Roblox Combat]]: advantage, gap and punish formulas; worked tables with our timings (found the old M1 strings in the jitter band and heavies safe when meaty; both fixed 2026-11-05), tick-throw timeline, latency floors (parry on sight, reaction whiff punish, tech window), commitment vs reaction, gap classifier (strict Luau, untested).
- [[Spacing Footsies and Whiff Punishing]]: neutral loop, latency position error (≈3 studs), reach tiers ≥ 3 studs apart, reaction vs pre-emptive vs spatial whiff punishes (≈0.65 s recovery for reaction at 100 ms), footsies in Deepwoken/TSB/JJS/Mordhau.
- [[Wake-up Pressure and Okizeme]]: meaty timing on server time (≥ 0.10 s active), buffered wake-up choices, oki matrix, 3D roll and cross-up rules, loop breakers (JJS 20% evasive refund, 0.5 s stun immunity), wake-up buffer sketch (untested).

## Ranked PvP and matchmaking
- [[Rating Systems for PvP]]: Elo, Glicko-2, TrueSkill/OpenSkill formulas and which fits 1v1 vs teams, hidden MMR vs visible rank, Luau Elo + Glicko-2 module (ran in Lune, reproduces Glickman's example).
- [[Cross-Server Matchmaking on Roblox]]: built-in custom matchmaking (signals, limits) vs your own queue, MemoryStore sorted-map tickets + leased leader + CAS claims + reserved-server GUID teleports, mutual widening window, region and ping, low-population fallbacks, idempotent result writes; pure `Pairing` ran in Lune, service sketch untested.
- [[Ranked Integrity - Smurfs Leavers Boosting]]: threat table, smurf gate and fast-track, leave = loss, escalating dodge lockouts, win-trade and boosting prevention and detection, BanAsync alt propagation, enforcement ladder.
- [[Seasons Tiers and Leaderboards]]: absolute vs position tiers, converging points and demotion shield, apex-only banked-days decay, soft resets, season profile schema, OrderedDataStore vs MemoryStore boards and budgets; `Season.luau` ran in Lune.
- [[Custom Servers and Tournament Mode]]: public / private / hosted-custom / tournament server kinds and powers, TSB and JJS owner-panel toggles compared, bounded `RuleSet` with presets, lock and rules hash, host commands, `PauseClock` that stops match time, tournament flow (roster by UserId, per-match reserved GUIDs, idempotent results, spectator slots, caster chat isolation), replays for review, tournament anti-cheat (strict Luau, untested).
- [[1v1 Arena Mode Spec]]: the ranked duel mode end to end, in the style of Deepwoken's Chime of Conflict. Covers NPC and menu entry, the queue, reserved-server matches with a build-id handshake, template stats, the 96-stud ring, best of 3 with 120 s rounds, a ring that shrinks from 48 to 16 studs, time-over by HP margin, sudden death, draw and round-cap rules, the countdown lock, the between-round reset, idempotent rating writes, leave = loss, spectators, cosmetic rewards, anti-abuse, telemetry, the HUD flow, a QA table and a Mermaid lifecycle diagram. The pure `ArenaRules.luau` ran in Lune (45 checks); the `ArenaMatch` server sketch is untested.
- Game examples: [[Ranked in Roblox Combat Games]] (Deepwoken Chime of Conflict, Type Soul, TSB).

## Team fights and open-world PvP
- [[Team Fights and Outnumbered Combat]]: what breaks from 1v1 to groups, soft lock-on and peel vs focus fire, For Honor Revenge numbers, TSB Burst, JJS lives pools, Deepwoken tag counts, our "Resolve" comeback meter, healing and support rules, team comps, team-first spectating, defaults per mode.
- [[Crowd Control Diminishing Returns]]: WoW DR categories (50/25/immune, 18 s from effect end), League tenacity (0.3 s floor), victim-keyed combo protection, shared per-victim control budget with attacker-count scaling and a worked 2v1 table, strict Luau `ControlBudget` (untested).
- [[Healing and Lifesteal in PvP]]: five heal kinds, Deepwoken potions (2.35 s / 3.55 s in combat, wasted on damage, 20 s sickness, −75% in combat), Estus and Crimson Tears (phantoms get half the flasks), League lifesteal (post-mitigation, area ×0.33, NPC ×0.2), replace Roblox's 1%/s `Health` script, punishable casts, strict Luau `HealService` with cast/interrupt, anti-heal, hitstun block and window cap (untested).
- [[Anti-heal and Recovery Pacing]]: healing vs TTK (computed), Grievous Wounds −40% and its patch history, Overwatch Biotic Grenade −100% 3 s, Deepwoken anti-heal exemptions and Blood Poisoning, tag-gated regen pacing, per-mode table, rescue revives (Mercy 1.75 s), support healer caps, telemetry.
- [[Combat Tagging and Combat Logging]]: Deepwoken tag rules (PvE 30 s, boss 3 min, PvP 80 s, death on leave), `PlayerExitReason` can't tell crash from quit, crash-fair body-in-world penalty, clean logout via server kick, ganking/third-party/bounty countermeasures, strict Luau `CombatTag` (untested).
- [[Friendly Fire and AoE Rules]]: Mordhau 50% team damage and 5-TK auto-kick, JJS/TSB 2v2 FF, per-mode relation × effect matrix (ally damage without ally stun), AoE filtering, caps and falloff, teamkill controls, strict Luau `Relations` (untested).

## Guilds, territory and open-world rules
- [[Guild System Architecture]]: guild record as membership owner, `UpdateAsync` with permission and cap checks inside, name claims + TextService filtering (reject if changed), MessagingService hints, MemoryStore presence, in-server `TextChatService` guild chat, leader leave/ban/claim, idempotent bank deposits, disband tombstones, batched monthly score; strict Luau `GuildService` (untested).
- [[Territory Wars and Sieges]]: Deepwoken Banners and War Mode, GPO captures, EVE vulnerability windows, reinforce, ADM and paid war declarations, Rust upkeep; per-server Shrines now, scheduled reserved-server sieges later, declared feuds with fee, prep, surrender and cool-down.
- [[Bounties Flags and Safe Zones]]: Blox Fruits safe-zone rules and holes, GPO forced PvP at 10k bounty, Deepwoken bounty board; Sanctuary/Wilds/Contested zones, flag rules, bounty as heat, hunts paid from a game pool, griefing controls.

## Spectating, kill cams, replays and purchases
- [[Spectating and Kill Cams]]: `CameraSubject` spectating (team first, smooth switch, knock/respawn handling), duel spectators out of hit queries, clamped free cam, what ghosting can and can't be stopped (delayed spectate, ranked kill-cam participants from the damage ledger), three kill-cam levels (killer framing, victim-view client ring, server-truth ring), 28-byte samples + action log, strict Luau `MotionRecorder` ring buffer and playback (untested).
- [[Replay Systems on Roblox]]: state + event recording (not inputs), 13-byte quantised samples and size table per mode, Zstd via `EncodingService`, DataStore buffers in chunks with header-last saves, storage budget policy (one copy per match, capped index, manual deletion, `userIds` for RTBF), MemoryStore and MessagingService limits, live spectating by teleport, strict Luau `ReplayStore` (untested).
- [[Purchases and Receipts for Combat Cosmetics]]: ProcessReceipt contract from the docs, profile-embedded `PurchaseId` markers, cosmetic/bundle/Shards/season-premium grants with duplicate compensation, prompt-time refusal, Shards spending and equip remotes, tests; strict Luau `ReceiptService` and `ShopService` (untested).

## Sibling notes in other sections
- [[Combat Animation Timing]]: anticipation, contact and recovery in the animation itself.
- [[Hit-Stop and Impact Frames]]: client-side freeze frames and shake.
- [[Client-side VFX Replication Pattern]]: the general VFX replication pattern.

## The ten rules
1. Clients send intents; the server computes results.
2. One state machine, one `applyHit`, one data table.
3. Box at hit time for melee; sweeps for travel; never `Touched`.
4. Rewind the target only, capped at about 0.25 s; log rejections before tightening.
5. Defensive windows start at server receive time, plus grace.
6. Hitstun must outlast the gap to the next hit plus about 0.1 s of latency margin.
7. Parry needs a whiff penalty; feints need a cooldown and must end before the hit frame.
8. Knockback and dashes are applied by the owning client; the server decides.
9. Scaling, hitstun decay, caps and immunity prevent infinites.
10. VFX are hints; outcomes are reliable; nothing cosmetic is created on the server.

## Common mistakes
- Starting with mechanics (parry, ragdoll) before the state machine and damage pipeline exist, then bolting rules onto whichever script is nearest.
- Copying tutorial code that trusts the client (see [[Open-source Combat Kits Review]]).
- Copying Deepwoken wiki numbers without measuring them.

## Checklist
- [ ] Architecture, state machine, hitbox and validation notes read and applied first.
- [ ] Every move in data, with frame-data tests.
- [ ] Two-client latency tests at 100 ms and 250 ms before any balance pass.
- [ ] Anti-exploit fuzz test before launch.

## Sources
- LihFolk Vault V2: Combat Systems Architecture, Hitboxes and Hit Detection, Detecting Combat Exploits - Reach Rate and Aim, Teardown - Deepwoken, Genre Playbook - Battlegrounds and Arena Fighters
- [Roblox docs: WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot)
- [Roblox docs: Remote events](https://create.roblox.com/docs/scripting/events/remote)
- Per-note source lists.

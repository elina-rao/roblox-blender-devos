---
tags: [home, rules, reference, combat, animation, vfx, game-feel, networking]
source_confidence: mixed (a distillation; each rule carries the label of its linked source note: docs-backed API facts, computed frame maths, measured references and rules of thumb; numbers are the 2026-11-05 consistency-pass values)
updated: 2026-11-05
---
# Top 50 Rules

> [!tldr]
> - The 50 rules from this vault that matter most for a Deepwoken-style R6 anime PvP game, **one line each, grouped by area, each linked to the note that explains it**. Rules with numbers are starting values: measure and replace them.
> - The values follow the **2026-11-05 consistency pass**: heavy on block −0.40/−0.30 s, M1 strings out of the jitter band, reach tiers 3 studs apart, ping budget without the a/2 term, five armor kinds, Shield silver-white. They also include the later passes 25–27: hitstun decay counted from the starter with the one-starter combo rule, fist damage 2.5 / 2.5 / 3 / 4, FOV kicks ±6°, films ≤ 3.0 s, the ult cap after the low-HP bonus, the [[Feel Preset Library]], VFX detail levels and the canonical remote names from [[Combat Network Protocol]].
> - Use it as a review checklist before a playtest. For the order to build things in, see [[Build Roadmap - From Zero to First Playable Combat]].

Revised 2026-11-05: rule 36 now gives the M1 hit frame (11–15 f, ≥ 0.18 s) instead of "6–12 f", matching [[Combat Animation Timing]] and [[Weapon Classes Overview]]; rule 46 says v2.3+ for the `EmitCount` requirement ([[VFX Forge Gotchas and Version Differences]]); rule 47 clarified to match [[Hit-Stop and Impact Frames]] (both bodies shake, victim about 3×).
Revised 2026-11-05: rule 18 hitstun now per link (fists 0.45 / 0.48 / 0.71, swords 0.50 / 0.50 / 0.74, was 0.65 / 0.68 on the hit before the finisher), from the 2026-11-05 decay rule in [[Stun Hitstun and Knockback]]: decay ×0.93 counts every landed hit, starter included, and every M1 chain stays a true combo after one starter hit.
Revised 2026-11-05 (refresh after passes 20–27): rule 21 is now the hitstun decay and one-starter rule (it absorbs the old "combo limits belong to the victim"); rule 18 adds fist damage 2.5 / 2.5 / 3 / 4; rule 46 is now the ultimate caps (film ≤ 3.0 s, protection ≤ 3.25 s, ≤ 30% HP after the low-HP bonus) and the old Forge-version rule moved to the list below; rules 1 and 6 use the canonical names from [[Combat Network Protocol]] (`Intent` verbs, `HitClaim`, `DIStream`, `CombatEvents`, `CombatFx`, `NetBatch`, `CombatSlot`); rule 44 adds detail levels and the Core level; rule 47 adds the 140 ms per 0.6 s hit-stop cap; rule 48 adds the ±6° FOV kick cap; the feel line names `FeelPresets.luau`. Numbering is unchanged, because other notes cite rules by number.
Revised 2026-11-05: rule 47 "150 ms+ finishers" now reads "kills and ultimate finishers" (the M1 finisher is a 60–90 ms chain ender, 70 ms in `FeelPresets.luau`). Found by an earlier check; every other number checked there matched the framework and the preset modules.

## Authority and architecture
1. **Clients send intents, the server decides results.** Use the canonical remotes: `Intent` (one verb enum: Attack, Feint, Defend, Move, Grab, Tech, Escape, Burst, Stance, Ult, Grip, Heal) and `HitClaim`, both reliable, plus unreliable `DIStream` / `AimStream`. Each carries a move id, a `seq` and a unit aim, never damage, multipliers, crit flags, cooldown state or timestamps used for windows ([[Combat Network Protocol]], [[Remote Hardening for Combat]]).
2. **One `applyHit` for every move, player and NPC,** in a fixed order: i-frames → parry → block/posture → armor → damage → stun ([[Combat State Machine]], [[One Combat Path for Players and NPCs]]).
3. **Every remote goes through one router:** direction → rate limit → argument count → types with NaN/inf/range → state → plausibility → handler in `pcall`; drop failures silently, and never use `InvokeClient` for gameplay ([[Remote Hardening for Combat]]).
4. **Timed states are server-time deadlines** (`StunUntil = GetServerTimeNow() + x`) merged with `max`, never booleans reset by `task.delay`; an action token cancels pending hits on stun or feint ([[Combat State Machine]]).
5. **Knockback and dashes are applied by the owning client;** the server decides the vector, grants i-frames and audits the distance ([[Stun Hitstun and Knockback]], [[Dodge Dash and I-frames]]).
6. **The server never builds VFX, and it talks back on two batched channels only:** outcomes in `CombatEvents` (reliable, every Heartbeat), cosmetics such as `(presetId, slots, cframe, seed, serverTime)` in `CombatFx` (unreliable, every 2nd Heartbeat, range-culled), at most one `buffer` per client per flush via `NetBatch`, fighters named by their `CombatSlot`; state goes in server-written attributes. Clients pool, render and cull anything older than about 0.3 s ([[Combat Network Protocol]], [[Client-side VFX Replication Pattern]]).

## Move data
7. **Every number lives in one typed `MoveDef`:** times in seconds from cast start, recovery per outcome, hits named by marker, deep-frozen ([[Move Data Schema]]).
8. **The data is the truth.** A timing change goes through the sheet, never into the clip only ([[New Move Production Workflow]]).
9. **Validate on every push:** `startup == hits[1].at`, feint closes before the first hit, cancel targets exist, no NaN; a live server disables only the broken move ([[Validating Move Data at Startup]]).
10. **Ids are append-only.** Never rename or reuse a shipped move id or hook id; template names equal hook ids (`<move id>_<beat>`) ([[Combat Asset Naming and Folder Structure]]).
11. **Live overrides are all-or-nothing** and build a new frozen table; casts already running keep the move they started with ([[Live Tuning and Balance Configs]]).

## Hitboxes and validation
12. **Melee uses a box queried at the hit time,** deduped per character model; sweeps for fast motion, paired with an overlap at the origin; never `Touched` ([[Hitbox Design]]).
13. **Rewind the target only, capped at about 0.25 s;** never rewind defensive timings; log rejected distances before tightening ([[Server Validation and Lag Compensation]]).
14. **Server hit times come from data, not server marker events;** test `hitTime == markerTime / speed` for every hit ([[Hit Timing - Markers vs Timers]]).
15. **Reach tiers at least 3 studs apart:** close 4.5–5.5, mid 7.5–8.5, long 10.5–11.5; closer tiers feel identical under latency ([[Hitboxes vs Hurtboxes and Reach]]).

## Frame data and combos
16. **`advantage = stun − (remaining active + recovery)`;** a true combo needs the **decayed** hitstun (rule 21) ≥ gap to the next hit + 0.1 s ([[Combat Balancing Numbers]]).
17. **A blocked string is clearly a trap (gap ≤ fastest startup − 0.06 s) or clearly a gap (≥ + 0.06 s),** never in the jitter band between ([[Frame Advantage and Pressure in Roblox Combat]]).
18. **M1 defaults:** `minGap` fists 0.30 / 0.34 s into the finisher, swords 0.32 / 0.40 s; blocked trap links 0.10 s, gap before the finisher 0.26 s; hitstun fists 0.45 / 0.48 / 0.71 s, swords 0.50 / 0.50 / 0.74 s (rising down the string so the one-starter rule in 21 holds); fist damage 2.5 / 2.5 / 3, finisher 4 (12 raw, about 10% HP scaled) ([[M1 Combo System]], [[Combat Balancing Numbers]]).
19. **Heavies are punishable on block in the worst case:** recovery 0.55, blockstun 0.25 → −0.40 s on the first active frame, −0.30 s on the last; CI checks `blockstun − recovery ≤ −0.23` at the last active frame ([[Combat Balancing Numbers]]).
20. **Cap every combo:** scaling ×0.92 per hit with a 40% floor; one launch, one bounce, one ender; 25–35% HP per full opening ([[Move Roles and Counterplay]], [[Combo Scaling Resets and Air Combos]]).
21. **Hitstun decay belongs to the victim:** `hitstun × max(0.50, 0.93 ^ hitsAlreadyInCombo)`, where every landed hit counts (starters, skills, grabs, other attackers), so two players can't build an infinite; every M1 chain must stay a true combo after up to one starter hit, checked by the validator ([[Stun Hitstun and Knockback]], [[Crowd Control Diminishing Returns]]).
22. **Simultaneous hits inside 0.05 s:** armor first, then tier; lights trade, heavies clash; resolve in a sorted batch with an epsilon at the window edge ([[Clashes Trades and Attack Priority]]).

## Block, parry, feint and armor
23. **Parry: base window 0.20 s plus ping grace** (about 0.05 s + half the smoothed ping, total ≤ 0.1 s), opened at server receive time ([[Choosing Parry and Feint Values for Roblox]], [[Ping and Parry Fairness]]).
24. **Parry whiff cooldown 1.0 s, refunded on success;** auto-parry 0.35 s after a success; attacker parry stun 0.40 s; no perfect tier at launch ([[Choosing Parry and Feint Values for Roblox]]).
25. **Keep `window ÷ (window + whiff cost)` near 0.25–0.35;** a bigger window needs a bigger penalty ([[Anti-Spam and Whiff Penalties]]).
26. **Feints lock out 0.25 s before the server hit,** with 0.15 s endlag and a 1.5 s cooldown, and are impossible after the hit frame ([[Choosing Parry and Feint Values for Roblox]]).
27. **Every parry game needs a "throw":** a guard break or grab that parry can't stop; throws ignore all armor ([[Feint and Mix-up Design Across Games]]).
28. **Five armor kinds, one per window:** Reduction, Hits, Threshold, Hyper, TrueHyper (ultimates only); stored as deadline + kind; every armor has an answer; the pulsing red rim shows before the opponent commits ([[Armor Types and Hyperarmor]]).
29. **Roll i-frames 0.25–0.35 s; the front dash has none** (it's a gap closer) ([[Dodge Dash and I-frames]]).

## Latency
30. **Moves meant to be parried on reaction need startup ≥ 0.40 s at 100 ms, 0.46 s at 150 ms, 0.56 s at 250 ms;** M1s are parried on rhythm and reads ([[Ping and Parry Fairness]]).
31. **Cap the attacker's latency lead at 0.06–0.1 s;** a high-ping attacker must not get faster on the defender's screen ([[Ping and Parry Fairness]]).
32. **Whiff punishing on reaction needs about 0.65 s of recovery at 100 ms;** faster whiffs can only be punished pre-emptively ([[Spacing Footsies and Whiff Punishing]]).
33. **Predict your own cosmetics, confirm anything that touches another player;** suppress the server echo for about 0.35 s; more than 1 in 10 rejected predictions means the shared data is wrong ([[Client Prediction of Combat Feedback]]).
34. **Unreliable remotes carry cosmetics only;** payloads over 1,000 bytes are dropped ([[Network Feel and Latency Budgets]]).
35. **Test every move on two clients at 0, 100 and 250 ms;** dummies skip client knockback and ping, so they lie about PvP ([[Training Dummies for Combat Testing]], [[Combat QA Test Matrix]]).

## Animation
36. **Something moves on frame 1, the strike accelerates into contact,** the M1 hit frame is 11–15 f (11 f = the 0.18 s floor; first visible motion on f1–3); reactable heavies need at least 24–30 f of startup ([[Combat Animation Timing]]).
37. **On R6 the torso does the work** (twist, lean, drop); smears and trails stand in for elbows and knees ([[Posing and Silhouette on R6]]).
38. **Animate the pose, move the root in code;** RootJoint offsets only up to about 1–2 studs ([[Root Motion vs Velocity in Roblox]]).
39. **One fixed priority ladder and short fades:** 0.03–0.08 s into attacks; the default 0.1 s fade swallows the first 6 frames ([[Animation Priorities Blending and Layering in Roblox]]).
40. **Weapons hang on a Motor6D (`BodyAttach`), not a weld;** part names match between rig and game; one writer per joint ([[Weapon Rigging on R6]]).
41. **Export Baked step 1 and publish with the group as creator;** a clip the group can't use plays as `Length 0` with no error ([[Styl Exporting and Publishing]], [[Asset Ownership Backups and Creator Store Hygiene]]).

## VFX
42. **An impact is 5–7 layers a few frames apart:** flash 1–3 frames, white core, element body, dark contrast; fire with `:Emit(n)`, never by toggling `Enabled` ([[Anime Impact VFX Anatomy]]).
43. **Particle budgets on a mid phone:** M1 hit ≤ 40, skill ≤ 150, ultimate ≤ 600, one client ≤ 1,500–2,000 alive; mobile emitters cap at 100/s ([[VFX Performance Budgets]]).
44. **Detail levels scale decor only:** templates are pre-baked at High / Medium / Low (×1 / ×0.6 / ×0.35), and far or off-screen onlookers get the **Core** level, which keeps only Gameplay layers; telegraphs, hit confirms, block, parry and guard break look the same at every level ([[VFX Detail Levels - Selection Logic]], [[Forge Recipe LOD Table]], [[Graphics Quality and VFX Scaling]]).
45. **Reserved signals stay reserved:** red rim = hyperarmor, pale-gold stars = stun, white flash = hit confirm; Shield is a silver-white (235,240,255) outline; colour only confirms what shape, location and motion already say ([[Status Effect VFX Language]], [[Colour-blind Safe Combat]]).
46. **Ultimates are capped:** the cinematic starts only after the server confirms the hit, every taken-camera film is ≤ 3.0 s with symmetric protection ≤ 3.25 s, and finisher damage is ≤ 30% HP **after** the +10% low-HP bonus (base ≤ 27.3%) ([[Multiplayer Cinematics and Fairness]], [[Ultimate and Awakening Meters]]).

## Feel, sound and comfort
47. **Hit-stop pauses both bodies** (0–40 ms light, 60–150 ms heavy, 150 ms+ kills and ultimate finishers), shakes visuals only (victim about 3× the attacker, never the hurtbox), then catches up; at most 140 ms per rolling 0.6 s, kept under reduced motion because it is timing; never pause the server's hit timing ([[Hit-Stop and Impact Frames]], [[Feel Preset Library]]).
48. **Camera shake = trauma², noise-driven, rotation only,** with a player slider; gameplay FOV kicks sum to ±6° or less through one FOV owner; at most 2 large flashes per rolling second (FlashGate) ([[Camera Shake]], [[Combat Camera]], [[Photosensitivity and Motion Settings]]).
49. **Build hits from whoosh → transient → body → tail, aligned to the contact frame;** escalate with layers, not volume; defensive cues sit above everything ([[Hit Sound Layering Recipes]], [[Combat Mix and Priority]]).

Values for all three rules, per move tier, in one table and one data module (`FeelPresets.luau`, 16 rows): [[Feel Preset Library]]. Handlers read the preset; they never hard-code feel numbers.

## Shipping
50. **Sell how a fight looks, never how it plays:** the telegraph VFX layer is locked, hitboxes come from data not meshes, and grants happen only in one idempotent `ProcessReceipt` ([[Cosmetic Monetisation for Combat Games]], [[Purchases and Receipts for Combat Cosmetics]]).

## Also worth knowing (didn't make the 50)
- Keep the Forge plugin and Emit Module on one major version; on v2 (2.3+) every ParticleEmitter needs `EmitCount` and `scale` is ignored (use `resize`) ([[VFX Forge Gotchas and Version Differences]]). Was rule 46 until 2026-11-05.
- About 6 playing tracks per character; a 24-player brawl costs about 15 kbps per client batched, about 10 kbps with two cuts ([[Combat Performance Budget at 20+ Players]], [[Combat Network Protocol]]).
- Races shift a fair duel by at most ±2 win-rate points (power ratio E ≤ 1.05, 5 trait points); on-hit procs use PRD or counters, not true chance ([[Races and Passive Traits in PvP]], [[On-hit Procs Deterministic vs Random]]).
- Mobs share attack tokens per target: 2 melee plus 1 heavy or ranged, hits at least 0.35 s apart so each can be parried ([[Mob Archetypes for Combat Games]]).
- Tutorials make attacks easier, never defence windows wider ([[Combat Onboarding and Tutorials]]).
- Log and score cheats; don't act on one sample ([[Anti-Exploit for Combat]], [[Anti-Cheat Response Ladder and Ban API]]).

## Sources and links
- Distilled from the TL;DRs of the linked notes, the ten rules in [[Combat Systems MOC]], the pass-1 rules that were on [[Combat Craft Start Here]], and the 2026-11-05 consistency pass in the research notes.
- Build order: [[Build Roadmap - From Zero to First Playable Combat]] · Terms: [[Glossary]] · API checks: [[API Facts Checked]]

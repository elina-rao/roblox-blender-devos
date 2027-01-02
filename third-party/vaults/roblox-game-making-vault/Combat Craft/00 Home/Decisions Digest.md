---
tags: [home, decisions, planning, roadmap, meta]
source_confidence: synthesis (collects the open decision rows written in the linked notes as of 2026-11-05; each "recommended default" is the source note's own recommendation where it gives one, marked (note), otherwise ours, marked (ours); nothing here is decided until you say so)
updated: 2026-11-05
---
# Decisions Digest

> [!tldr]
> - **55 open decisions, one page.** Every choice the vault has parked for you, grouped by area: combat rules (14), data schema (16), netcode and framework (3), feel, VFX and audio (1, plus parry colour under C1), modes and progression (16), monetisation and policy (3), tools and plugins (2).
> - Each row gives the question, the options, a **recommended default** with the reason, what changes downstream, the **roadmap milestone it blocks** (M0–M8 in [[Build Roadmap - From Zero to First Playable Combat]]), and the note with the detail.
> - **Decide first (blocks M0–M3):** the VFX Forge version (M0), stamina (M1), lock-on (M1), the M1 hit model and the 0.05 s hold-back (M2), `ParryUntil` visibility (M2), guard-break stun and parry refund (M2), the go/no-go on schema v2's breaking changes plus `tier` (M2), SFX loudness standard (M3), parry colour together with who owns gold (M3).
> - The defaults below are suggestions. **No decision was written into another note** (the only other edit is the link from [[Combat Craft Start Here]]): every source note still says "open" until you pick, and the open questions decision lines stay as they are.
> - Not decisions (Studio tests, fixes, doc checks that were parked under open decisions) are listed at the end so they don't get lost.

Revised 2026-11-05: C1 gained the computed distances from the element colour audit (amber vs the old fire/Burn orange and the armour-break glints; blue vs lightning, ice and Chill); C4 notes the revised Chill/Shock proposal. Still open: nothing here is decided.

Labels: **(note)** the default is the source note's own recommendation · **(ours)** the source gives no default, so this digest suggests one · **Needed by** = the first milestone whose definition of done depends on the answer.

## Decide these first (they block M0–M3)

| # | Decision | Default | Needed by | Row |
|---|---|---|---|---|
| 1 | VFX Forge: stay on 1.4.5 or move to v2 | Upgrade now, on a copy, before the effect library exists | M0 | T1 |
| 2 | Stamina bar or not | No stamina bar; dash on charges plus cooldown | M1 | C8 |
| 3 | Lock-on | Free camera by default, soft lock-on as an option | M1 | C9 |
| 4 | Player M1 hit model: server-detected or client-detected | Server-detected with rewind (as the framework is built); measure at M5 | M2 | N1 |
| 5 | Hit hold-back 0.05 s or 0 | Keep 0.05 s | M2 | N2 |
| 6 | `ParryUntil` public or server-only | Server-only | M2 | N3 |
| 7 | Guard-break stun 1.0 or 1.05 s; parry posture refund 10 | 1.0 s and 10, tune at M4 | M2 | C3 |
| 8 | Schema v2: go/no-go on the four breaking changes, and `tier` now | Approve the breaking set before many rows exist; accept `tier` now | M2 | D1, D16 |
| 9 | SFX loudness standard | Vault rule: peak −1 dBFS one-shots, level per bank by measurement | M3 | F1 |
| 10 | Parry colour, and which element (if any) owns gold | Amber (255,170,40); no element owns gold | M3 | C1, C5 |

## Combat rules

| ID | Decision | Options | Recommended default (why) | What changes downstream | Needed by | Detail |
|---|---|---|---|---|---|---|
| C1 | **Parry colour**, one vault-wide | (a) gold/yellow · (b) amber (255,170,40) · (c) blue/cyan | **(b) amber** (ours). Two Forge recipes already use it; gold/yellow is the reserved stun colour; blue sits on Chill, Shock and ice. Amber is 0.14 Oklab from stun gold, so the shape (spark ring at the weapons, never stars) must carry the difference. **Distances to weigh (computed 2026-11-05, [[Forge Elemental Variants]] §2):** amber is only **0.07** Oklab from the old fire/Burn orange (255,140,30) (0.05 deutan), which is why fire and Burn moved to ember (255,95,20) (now 0.16, deutan 0.11), and **0.05** from the armour-break crack glints (255,150,60), which still use that orange. Blue (100,190,255) is close to lightning and ice: 0.04 (deutan) from lightning periwinkle (150,160,255), was 0.03 from the old (120,200,255); 0.09-0.10 from ice and Chill (150,220,255); 0.01 from the proposed Chill (110,190,255). The Protan/Deutan preset's Burn → amber (255,170,0) swap is dropped (0.00 from amber; not needed with ember Burn) | `PARRY_COLOUR_TOKEN` in [[Feel Preset Library]]; recolour [[Special Moment Feedback Tiers]], [[Damage Numbers and Hit Indicators]], [[Cosmetic Monetisation for Combat Games]], [[KO and Finishing Blow Presentation]], [[Enchant VFX Without Losing Readability]], [[Combat Moment Event Bus]] (`GoldParryBurst`), [[Screen Effects]], [[Procedural Secondary Motion on R6]]; confirm [[Forge Recipe - Block Spark and Perfect-Parry Flash]] and [[Forge Recipe Book]]; re-run the audit in [[Colour-blind Safe Combat]] | M3 | the open questions (row 30) |
| C2 | Lightning colour vs the stun/daze stars (both yellow) | (a) shock and lightning blue-white · (b) yellow lightning, arcs on the body, stars only above the head | **(a)** (note). [[Status Effect VFX Language]] already makes shock blue-white so pale-gold stars stay a reserved CC signal | Lightning palette in [[Element Themes]]; Shock and Chill tokens (pushed apart in lightness per C4) | M3 (tokens), M6 (first lightning move) | [[Status Effect VFX Language]] · [[Colour-blind Safe Combat]] |
| C3 | Guard-break stun 1.0 s or 1.05 s, and the parry posture refund of 10 | 1.0 (roadmap "about 1 s") · 1.05 (Deepwoken measurement); refund 10 or another value | **1.0 s and 10** (ours). The framework already ships both; 0.05 s is inside the ±0.06 s jitter band, so players can't feel it. Tune the refund in the M4 posture pass | `Tuning.GUARD_BREAK_STUN`, `Tuning.PARRY_POSTURE_REFUND` in [[Starter Combat Framework]]; [[Block Parry and Posture]] | M2 | [[Starter Combat Framework#11. Open decisions]] (6) |
| C4 | Green clash (poison vs regen vs wind) and the other pale pairs | (a) adopt the proposed palette (Regen deeper mint, Silence saturated violet, Chill/Shock split in lightness) plus Protan/Deutan and Tritan presets · (b) keep the current hues and rely on shape and motion only | **(a)** (note). Poison vs Regen is 0.10 Oklab for every eye; the fixes are already computed. Revised 2026-11-05: the Chill/Shock part is now Chill kept at (150,220,255) and Shock on the lightning periwinkle (150,160,255), because the first proposal put Chill 0.01 from the blue parry candidate; the proposed Silence (175,95,235) sits 0.03 from the shadow rim ([[Colour-blind Safe Combat]] §4) | Status tokens in [[Status Effect VFX Language]] and [[Element Themes]]; HUD tokens in [[Cooldown and Status Display]]; preset data per [[Colour-blind Safe Combat]] §4 | M3 (tokens), M7 (presets in the settings menu) | [[Colour-blind Safe Combat]] |
| C5 | Which element owns gold (Light/holy (255,230,150) is the stun gold) | (a) no element owns gold; Light/holy stays off the launch roster or goes white-only · (b) Light/holy owns a deeper gold, verified by the audit · (c) lightning owns yellow | **(a)** (ours). Light/holy isn't one of the seven verbs in [[Elemental Mechanics Design]], and the gold/amber band is already crowded (stun, parry candidate, Burn in the CVD preset). Decide together with C1 | [[Element Themes]] Light/holy row; any future holy kit | M3 (with C1) | [[Colour-blind Safe Combat]] |
| C6 | Dark element colour | (a) violet only · (b) keep the crimson variant | **(a)** (note). Crimson reads as bleed for everyone and as earth under deutan | [[Element Themes]] dark row; shadow kits | M6 | [[Colour-blind Safe Combat]] §4 |
| C7 | Show buffs on the body? | (a) visible when the buff changes fight timing (haste, hyperarmor, shield), subtle; the rest HUD-only · (b) all visible · (c) none, as in Deepwoken | **(a)** (note). Hidden timing changes hurt readable PvP; always-on glows get mistaken for abilities | Buff rows in [[Status Effect VFX Language]]; [[Cooldown and Status Display]] | M4 (first armor and haste effects) | [[Status Effect VFX Language]] |
| C8 | Stamina bar or not | (a) none: dash on charges plus cooldown · (b) movement-only stamina (sprint, dash, climb) · (c) full stamina on attacks and blocks too | **(a)** (ours, leaning on the notes). "One meter too many is worse than none"; posture, Ether and the ult meter are already three. Keep `cost.stamina = 0` in data so (b) stays possible | Dash and `Defend` rules in [[Combat Network Protocol]]; [[Cooldowns Stamina and Resources]]; HUD in [[Cooldown and Status Display]] | M1 | [[Combat Movement Tech]] · [[Deepwoken Dodge Roll and Tempo]] |
| C9 | Lock-on | (a) free camera, soft lock-on as an option · (b) hard lock-on as the only mode · (c) none | **(a)** (note). Lock-on is an assist or option, never the only mode; mobile needs the soft version | Camera controller in [[Combat Camera]]; touch targeting in [[Mobile Targeting and Soft Lock-on]] | M1 | [[Build Roadmap - From Zero to First Playable Combat]] (design choices) |
| C10 | First weapon class | (a) fists, then katana · (b) katana first · (c) another class | **(a)** (note). Fists have no weapon rig or trail, so the core is tested on the plainest case | Which rows in [[Weapon Movesets - Full Data]] get built first; art track | M2 | [[Combat Animation MOC]] |
| C11 | Perfect-parry tier | (a) none at launch (`perfectWindow = 0`) · (b) first 0.08 s gives extra posture damage and a distinct spark | **(a)** (note). 33 ms windows are coin flips at Roblox jitter; add (b) later if playtests ask. Never a free combo | `perfectWindow` in [[Choosing Parry and Feint Values for Roblox]]; Perfect-parry row in [[Feel Preset Library]]; [[Forge Recipe - Block Spark and Perfect-Parry Flash]] | M4 | [[Choosing Parry and Feint Values for Roblox]] |
| C12 | Counter-hit bonus on trades | (a) no bonus; the winner of an exchange gets at most CounterHit · (b) trades can counter-hit | **(a)** (note: the framework's rule; [[Clashes Trades and Attack Priority]] is silent) | `Priority` / `Resolve` in [[Starter Combat Framework]]; [[Clashes Trades and Attack Priority]] | M4 | [[Starter Combat Framework#11. Open decisions]] (5) |
| C13 | Enforce feint minimum startup 0.35 s in the validator | (a) yes, a validator rule · (b) leave it as a protocol note only | **(a)** (ours). With the feint lockout at hit − 0.25 s, a faster move leaves a feint window under 0.10 s, which nobody can use | `MoveRegistry.validate` in [[Starter Combat Framework]] and [[Validating Move Data at Startup]]; `Feint` row in [[Combat Network Protocol]] | M4 | [[Starter Combat Framework#11. Open decisions]] (8) |
| C14 | Ultimate shape | (a) awakening plus one one-use finisher · (b) a plain ult move on a meter · (c) both per kit | **(a)** (note) | `ult` record (D9); kit sheets; [[Designing a Combat Meter]] | M6 | [[Ultimate and Awakening Meters]] · [[Ultimate Showcase]] |

## Data schema (Move Data Schema v2)

Every row is in [[Move Data Schema v2 Proposal#4. Decisions for you]] unless noted. The live shape stays schema 1 in [[Move Data Schema]] until you approve.

| ID | Decision | Options | Recommended default (why) | What changes downstream | Needed by | Detail |
|---|---|---|---|---|---|---|
| D1 | Approve which fields | All · additive only first · per row | **Additive fields as needed; the four breaking changes together, now** (ours, built on the note's "breaking ones together"). `windows.armor` → record, `iframes` → `invuln`, `anim.id` → registry key and the `HyperArmor` tag retiring are cheapest while M2 has a dozen rows | `MoveTypes.luau`, `MoveRegistry.validate`, the CSV exporter, every existing row, [[Armor Types and Hyperarmor]], [[Invincibility Types]] | M2 (breaking set), M4 at the latest | [[Move Data Schema v2 Proposal]] §3 |
| D2 | Resource name | `cost.mana` shown as "Ether" · `cost.ether` | **`cost.mana` in code, "Ether" in UI** (ours). The Ability Framework already uses it; one key only | [[Move Study - Fire Blade]] rows; resource code in [[Cooldowns Stamina and Resources]] | M6 | D-row "Resource name" |
| D3 | Height | `HitEvent.height` field · `HitsHigh` tag | **Field** (ours). Covers Low/Mid/High in one place; the tag covers one height | [[Invincibility Types]]; [[Ultimate Design - Umbral Meridian]] | M4 | "Height" |
| D4 | Per-tier rows (Fire Blade level 5) | Separate generated rows · `tiers` array in one MoveDef | **Separate rows** (note). Keeps the schema flat | Exporter | M6 | "Per-tier rows" |
| D5 | Sable sheet-only fields (role, budget inputs, marker times) | Into schema · stay in the sheet | **Stay in the sheet** (note). They feed design tests, not the runtime; markers are already checked against the clip | [[Move Sheet Template]] | M6 | "Sable sheet-only fields" |
| D6 | Feint cost rule | Per move (`feintCost`) · one global rule (resource spent, cooldown kept) | **One global rule** (ours, from the note's "simpler") | Runner feint path; [[Move Study - Fire Blade]] | M4 | "Feint cost rule" |
| D7 | Per-move parry stun `parriedStun` | Approve as an exception field (0.30–0.60) · one game-wide 0.40 s | **Approve, ship every move on 0.40 s** (note) | Validator range; [[Move Sheet Template]] (Downburst first candidate) | M4 | "Per-move parry stun" · an earlier check |
| D8 | Terrain destruction | `destroysTerrain` flag · hook id | **Hook** (note). Keeps balance data clean | `hooks.onHit`; [[Destructible Environments Architecture]] | M6 | "Terrain destruction" |
| D9 | Ult gating shape | One `ult` record · flat top-level fields | **Record** (note). Non-ult rows stay clean; the validator checks the package at once | The three Ultimate Design notes; [[Ultimate and Awakening Meters]] | M6 | "Ult gating shape" |
| D10 | Domain environment swap | `env` field · hook id | **Hook** (note) | [[Ultimate Design - Inkwell Sanctum]] | M6 | "Domain environment swap" |
| D11 | Hitless moves | Approve `hitless` (retire the `Grab` empty-hits exemption) · keep "every move has a hit" | **Approve** (note). A zero-damage fake hit confuses scaling, decay and logs | Validator; Sable's Still Air in [[Move Sheet Template]] | M6 | "Hitless moves" · [[Kit Showcase]] (10) |
| D12 | Grab record | Approve `grab` (`whiffFrom = "AttemptEnd"`, `techable`) · keep it in the sheet | **Approve** (note) | [[Kit - Torva]]; [[Grab Escapes Techs and Edge Cases]] | M6 | "Grab record" · [[Kit Showcase]] (11) |
| D13 | Projectile record | Approve `projectile` (speed, range, radius, gravity, falloff, pierce) · keep in the projectile service | **Approve** (note). Budget check and QA read one row (Top 50 #7) | [[Kit - Oriel]]; [[Projectiles in Melee PvP]] | M6 | "Projectile record" · [[Kit Showcase]] (12) |
| D14 | Shape origin | Approve `HitShape.origin` + `spawn` · remote-origin hits sheet-only | **Approve** (note). Glass Rain and the decoy are designed around it | [[Kit - Oriel]] | M6 | "Shape origin" · [[Kit Showcase]] (13) |
| D15 | Scripted hits on grabs | Widen `HitEvent.scripted` to `paired` and `grab` · keep it for cinematics | **Widen** (note). A slam hitbox on a held partner can miss after a desync | [[Kit - Torva]]; [[Multiplayer Cinematics and Fairness]] | M6 | "Scripted hits on grabs" · [[Kit Showcase]] (15) |
| D16 | `tier` before the rest of schema 2 | Accept as an additive v2 field now · keep it provisional until the whole v2 decision | **Accept now** (ours). `Priority` already needs it and nil = 1 changes nothing for old rows | `Types.luau`, `Priority.luau` in [[Starter Combat Framework]] | M2 | [[Starter Combat Framework#11. Open decisions]] (4) |

## Netcode and framework

| ID | Decision | Options | Recommended default (why) | What changes downstream | Needed by | Detail |
|---|---|---|---|---|---|---|
| N1 | **Hit model for player M1s** | (a) server-detected at the hit time with target rewind (what the framework does) · (b) client-detected, server-validated (the roadmap's M2 definition of done and [[Server Validation and Lag Compensation]]) · (c) per move type, as in [[Combat Architecture Overview]] | **(a) for M2, revisit at M5** (note: the framework says decide after measuring the misprediction rate). Nothing to trust, already tested; switching later means `hooks.targets` merges validated `HitClaim`s and waits up to about 0.1 s | Roadmap M2 definition of done wording; `hooks.targets` and `Intents` in [[Starter Combat Framework]]; `HitClaim` message in [[Combat Network Protocol]]; M5 latency tests | M2 | [[Starter Combat Framework#11. Open decisions]] (2) |
| N2 | **Hit hold-back 0.05 s** | (a) keep 0.05 s: trades and clashes resolve fairly · (b) `holdback = 0`: first hit wins outright, victims and onlookers see hits 50 ms sooner | **(a)** (ours). Both paths are tested; the attacker's feel is predicted either way, and the trade/clash ladder only works with (a) | `Tuning.HIT_HOLDBACK`, `HitQueue` in [[Starter Combat Framework]]; [[Clashes Trades and Attack Priority]]; latency budget in [[Network Feel and Latency Budgets]] | M2 | [[Starter Combat Framework#11. Open decisions]] (1) |
| N3 | **`ParryUntil` visible to all clients** | (a) server-only; the defender's own client already knows · (b) keep the public attribute · (c) server-only, plus a role-gated copy for debug overlays | **(c)** (ours). A public attribute tells auto-parry and exploit clients exactly when you parry; overlays still need it in Studio | Attribute table §9 in [[Combat Network Protocol]]; `FighterService` in [[Starter Combat Framework]]; the sketch in [[Block Parry and Posture]]; [[Combat Debug Overlays]]; [[Auto-Parry Detection and Cue Design]] | M2 | [[Combat Network Protocol]] §9 · [[Starter Combat Framework#11. Open decisions]] (7) |

## Feel, VFX and audio

| ID | Decision | Options | Recommended default (why) | What changes downstream | Needed by | Detail |
|---|---|---|---|---|---|---|
| F1 | **SFX loudness standard** | (a) vault: one-shots peak-normalised to −1 dBFS, runtime layers −3 to −6 dBFS, loops about −20 LUFS, game about −16 LUFS on a recorded fight · (b) LihFolk `lihfolk-sfx`: every one-shot at −18 LUFS momentary max, −1 dBTP | **(a)** (ours; the book says both are defensible and pick one per project). All 13 recipes and [[Editing and Mastering Combat SFX]] already follow it | Every recipe in [[SFX Recipe Book]]; bank volumes in [[Combat Audio in Roblox - Sound vs Audio API]]; if (b), per-layer `volume` becomes the mix | M3 | [[SFX Recipe Book]] (gaps and conflicts) |

## Modes and progression

Arena rows A1–A10 are in [[1v1 Arena Mode Spec#19. Open decisions]]; the default is the spec's own.

| ID | Decision | Options | Recommended default (why) | What changes downstream | Needed by | Detail |
|---|---|---|---|---|---|---|
| A1 | Arena format | Best of 3 ranked, best of 5 finals · one round like Chime | **Bo3 / Bo5 finals** (note). Less swingy than one round | `ArenaRules.luau`, match-record TTL (1,800 s) in [[Cross-Server Matchmaking on Roblox]] | M8 | [[1v1 Arena Mode Spec]] §8 |
| A2 | Round timer and ring | 120 s, ring 60 → 110 s · 99 s (fighting games) · 90 → 180 s single round | **120 s** (note) | `ArenaRules`; HUD timer | M8 | §8 |
| A3 | Meter between rounds | Carry capped at 50% · reset to 0 · carry fully | **Carry, capped at 50%** (note). Keeps banking strategy without a round-3 full-bar snowball | `resetFighter(p, 0.5)` in `ArenaMatch`; [[Designing a Combat Meter]] | M8 | §9 |
| A4 | Reconnect grace | None (leave = loss) · 30–60 s grace with paused round | **None** (note) | Leave handling, [[Ranked Integrity - Smurfs Leavers Boosting]] | M8 | §11 |
| A5 | Abandoned-match flag on profile load | Add it · rely on `PlayerRemoving` alone | **Add it** (note: recommended, not yet in the sketch). Covers an arena server dying after the leaver's session was lost | Profile schema (`activeMatch`), result write | M8 | §11 |
| A6 | Accept screen | None · accept step with dodge strikes | **None** (note) | Queue flow, UI | M8 | §4 |
| A7 | Spectators in ranked | Friends, follow-cam, no delay · off in ranked · delayed only | **Friends, follow-cam, no delay** (note) | [[Spectating and Kill Cams]] | M8 | §12 |
| A8 | Time-over judge | HP only, 5-point margin · include posture · damage dealt | **HP only, 5-point margin** (note) | `ArenaRules` | M8 | §8 |
| A9 | Casual MMR | Hidden casual rating for pairing · none | **Hidden casual rating** (note) | Matchmaking record | M8 | §4 |
| A10 | Ranked gate | Progression level + 30-day account age · hours played · a milestone | **Level + 30-day age** (note) | [[Ranked Integrity - Smurfs Leavers Boosting]] | M8 | §3 |
| A11 | Ranked format and rating | 1v1 Glicko-2, teams OpenSkill; normalisation = template · fixed stats | **Glicko-2 / OpenSkill, template** (note) | [[Rating Systems for PvP]]; [[Normalised PvP Modes]] | M8 | [[Build Roadmap - From Zero to First Playable Combat]] (design choices) |
| P1 | Race power level | (a) power-neutral sidegrades: ±2 pp win rate, 5 trait points, utility and conditional effects · (b) Type Soul / Blox Fruits-size passives · (c) no races | **(a)** (note) | [[Race Data and Passives - Server Implementation]]; race visuals on the head | After M8 (progression layer) | [[Races and Passive Traits in PvP]] |
| P2 | Race and enchant numbers per mode | (a) ranked: off (hit hooks off too); casual arena compressed; open world on · (b) on everywhere | **(a)** (note, both notes agree) | Mode resolver at match start; [[Normalised PvP Modes]] | M8 (ranked) | [[Races and Passive Traits in PvP]] §6 · [[Weapon Enchants and Modifiers]] §5 |
| P3 | Element model | (a) one primary plus optional secondary (tier-1 moves, about 60% scaling), none = stat refund · (b) one element only · (c) Deepwoken-style point-budgeted breadth | **(a)** (note). Breadth costs depth; self-reactions share the per-target cooldown | Kit design, talents, [[Elemental Reactions as Data]] | M6 if the first kit is elemental, otherwise after M8 | [[Elemental Mechanics Design]] §5 |
| P4 | Elemental reactions and counters | (a) soft counters by verb (±4 pp, never past 40/60) plus reactions with 5–10 s per-target cooldown, capped 10–15% of a combo · (b) type multipliers · (c) no reactions at launch | **(a)** (note) | Reaction table; telemetry buckets in [[Build Meta Management and Telemetry]] | Same as P3 | [[Elemental Mechanics Design]] §3–4 |
| P5 | What weapon rarity means | (a) options and looks; the enchant budget stops rising at Rare · (b) bigger numbers · (c) more rolls · (d) cosmetic only | **(a)** (note). Gear adds at most E 1.15 in open world, E = 1 in ranked | `EnchantRules.luau`; item tooltip; [[Progression vs Skill in PvP]] | After M8 | [[Weapon Enchants and Modifiers]] §2 |

## Monetisation and policy

| ID | Decision | Options | Recommended default (why) | What changes downstream | Needed by | Detail |
|---|---|---|---|---|---|---|
| M1 | How races are handed out | (a) pick at creation (or a free "Surprise me"), change later with earned lineage tokens Robux can't reach · (b) random with earned rerolls only · (c) paid rerolls · (d) spins | **(a)** (note). Not a paid random item, best fairness | Creation UI; `RerollService`; token currency kept off every Robux path | Before races ship | [[Rerolls Gacha and Policy for Race Systems]] §5 |
| M2 | Sell anything race-related? | (a) direct cosmetic variants only · (b) paid rolls with odds and a `PolicyService` gate · (c) nothing | **(a)** (note). A paid roll of a stat-bearing race is a paid random item and paid power | `PolicyGate`, receipts in [[Purchases and Receipts for Combat Cosmetics]]; [[Cosmetic Monetisation for Combat Games]] | M8 | [[Rerolls Gacha and Policy for Race Systems]] |
| M3 | Sell enchant stones or rerolls? | (a) sell enchant looks only · (b) sell stones/rerolls as paid random items with odds and a gate | **(a)** (note). "Sell how a fight looks, never how it plays" | Shop catalogue; [[Monetisation in Roblox Combat Games]] | M8 | [[Weapon Enchants and Modifiers]] §9 |

## Tools and plugins

| ID | Decision | Options | Recommended default (why) | What changes downstream | Needed by | Detail |
|---|---|---|---|---|---|---|
| T1 | **VFX Forge version** | (a) stay on 1.4.5 (Creator Store copy, frozen) · (b) upgrade to plugin v2.1.0 + runtime forge-vfx v2.4.0 before building the library · (c) upgrade after M3 | **(b)** (ours). The code side barely changes, but templates break (no `EmitCount` = skipped emitter, every `Sound` plays, `scale` ignored), so migrate before there are 50 templates. Caveats: the v2 plugin is an obfuscated build from itch.io or Discord, nothing has been run in Studio, do it on a copy | Every recipe in [[Forge Recipe Book]] (`EmitCount` attributes, `resize` instead of `scale`); [[Forge Recipe LOD Table]]; the `ForgeFx` wrapper; [[VFX Forge Gotchas and Version Differences]] | M0 | [[VFX Forge v2 Upgrade Guide]] |
| T2 | Audio upload account | (a) upload from an ID-verified account to the owning group (2,000 per 30 days) · (b) unverified (100 per 30 days) | **(a)** (ours). The docs give 2,000 vs 100 by ID verification; the "100/month via Open Cloud" line in LihFolk still needs a docs check | Asset pipeline; [[Combat Audio in Roblox - Sound vs Audio API]] | M3 | the open questions |

## Parked under "decisions" but not decisions

These sit in the decision lists but need a test, a fix or a docs check, not a choice:
- Studio tests: Bloom threshold above 1, Atmosphere haze on particles, ExposureCompensation on unlit VFX ([[Post-processing and VFX Interaction]]); accessory Handle and Avatar Settings on an R6 StarterCharacter ([[Avatar Filtering for Fair Combat]]).
- Run the [[Combat Load Testing Plan]] (8 clients plus a 15-minute phone soak), M7.
- Footage: TSB dash distances and cooldowns, Deepwoken slide and wall-run numbers ([[Movement in Deepwoken TSB and JJS]]).
- Fix: `Block_Spark_Chip` lists 11 particles but its layers sum to 12 ([[Forge Recipe - Block Spark and Perfect-Parry Flash]], [[Forge Recipe LOD Table]]).
- Already resolved, listed so nobody re-opens them: server authority status (released 9 Jul 2026), the 11 f hit floor, hitstun decay counting the starter, awakening intro protection 0.8 s, projectile parry rule (negate, stun within 10 studs, never reflect), Shield silver-white, marker name `Hit`.

## Sources and links
- [[Build Roadmap - From Zero to First Playable Combat]] ("Decisions you still have to make" and "Design choices the roadmap leaves to you")
- [[Move Data Schema v2 Proposal#4. Decisions for you]]
- [[Starter Combat Framework#11. Open decisions]]
- [[1v1 Arena Mode Spec#19. Open decisions]]
- [[Combat Network Protocol]] §9 (`ParryUntil`)
- [[Kit Showcase]] and [[Ultimate Showcase]] (parry colour undecided, schema v2 rows awaiting approval)
- [[VFX Forge v2 Upgrade Guide]] · [[SFX Recipe Book]] · [[Colour-blind Safe Combat]] · [[Status Effect VFX Language]] · [[Element Themes]] · [[Feel Preset Library]]
- [[Elemental Mechanics Design]] · [[Races and Passive Traits in PvP]] · [[Weapon Enchants and Modifiers]] · [[Rerolls Gacha and Policy for Race Systems]]
- Method: grep of the vault for "decision", "your call", "user decides", "open decision", "awaiting", "undecided" on 2026-11-05; rows already marked resolved were left out.

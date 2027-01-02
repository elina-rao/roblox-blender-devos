---
tags: [home, showcase, kit-design, rushdown, zoner, grappler, matchups, power-budget, move-data, index, working-file]
source_confidence: rule-of-thumb (index and comparison of three kit designs written 2026-11-05 from the Move Sheet Template and the vault's current values; data rows, routes and budgets checked under Lune 0.10.5 against the framework validator; nothing built, animated or playtested; matchup numbers are hypotheses)
updated: 2026-11-05
---
# Kit Showcase

> [!tldr]
> - Three complete kits designed with [[Move Sheet Template]] (Sable, Gale Fist is the worked example there): **[[Kit - Wren]]** (rushdown, daggers), **[[Kit - Oriel]]** (zoner, spear and glass projectiles), **[[Kit - Torva]]** (grappler, fists, command grab, armor). Each has an identity statement, slot layout, every move's MoveDef row, counterplay contract, budget check, routes with frame checks, matchups, VFX/SFX/Styl hooks and a QA card.
> - Each ultimate uses one shape from [[Ultimate Showcase]]: Wren the **melee-rush cinematic**, Oriel the **dodgeable beam**, Torva the **domain**.
> - **Validation [Ran]:** 31 schema-1 rows (the three kits plus the shared fists) and 3 chains pass `MoveRegistry.validate` from `05 Combat Systems/_framework/` with **0 errors**; 10 mutation tests (feint past the lockout, safe heavies, jitter-band links, hit under 11 f, broken cancels) are all caught; routes, OTK and budgets pass. **19/19 tests passed**; the framework's own spec still passes 28/28. Re-run 2026-11-05 after the decay fix: **24/24** (13 mutations, the former drops now link, the pre-fix values still drop) and framework **34/34**. Re-run after the armor, air-link and parry decisions: **27/27**.
> - **Balance:** kit power 56.6 / 61.2 / 60.7 vs Sable's 58.5 (spread 8%, inside ±10%; Torva +1.0 since Threshold armor in startup is priced +3); every move inside ±15% of its budget; full routes 33.3 / 25.3 / 26.6% (29.5% at a wall), so OTK 3.0 / 4.0 / 3.8. Matchups form a soft triangle (rushdown > zoner > grappler > rushdown) at 58/42, never past 60/40.
> - **15 inconsistencies** turned up while building (table below). The biggest: **hitstun decay is not counted from the starter** in the template's frame checks, so Sable's bread-and-butter (Gale Step → M1 ×4) drops at M1 2→3 under the vault's own decay rule, and the framework applies no decay at all. **Resolved 2026-11-05 (1, 2, 3 and 9):** decay counts every landed hit, starters included, and every M1 chain must stay a true combo after one starter hit ([[Stun Hitstun and Knockback]]); the framework applies and validates it; M1 hitstun was re-tuned in every class (fists 0.45 / 0.48 / 0.71, dagger 0.41 / 0.42 / 0.45 / 0.69, spear 0.61 / 0.65 / 0.86); fist damage is 2.5 / 2.5 / 3 / 4 everywhere.
> - **All 16 resolved 2026-11-05** (the 15 found plus Sable's borderline air link): armor in startup priced (Hits ×1 +2, Threshold ≤ 12 +3); five schema v2 fields proposed (`hitless`, `grab`, `projectile`, `HitShape.origin` + `spawn`, wider `scripted`), awaiting your decision; a parry negates a projectile and stuns the shooter only within 10 studs, never reflects; Sable's air links pass on airtime (+0.257 s at the old borderline).

Revised 2026-11-05: inconsistencies 4–8 and 10–15 resolved and a row 16 (Sable's air links) added and resolved: armor pricing and budget code ([[Power Budget and Kit Balancing]]), five v2 field proposals ([[Move Data Schema v2 Proposal]]), the projectile parry rule ([[Projectiles in Melee PvP]], [[Block Parry and Posture]]), air links re-verified ([[Move Sheet Template]], [[Stun Hitstun and Knockback]]), command-grab read floor ([[Grab Escapes Techs and Edge Cases]]). Torva's kit total 59.7 → 60.7; Oriel's and Torva's v2 comments, QA and checklists updated; kit spec 27/27.

Revised 2026-11-05: decay model decided and applied (inconsistencies 1–3), fist damage unified (9); the status column, validation results, footnote, checklist and kit rows below are updated. Routes, damage, budgets and OTK did not change, because only hitstun moved.

Labels: **[Ours]** design values · **[Vault]** values from linked notes · **[Ran]** checked by the Lune spec · **[Hypothesis]** needs playtests. The **parry colour stays undecided**: no kit uses gold, amber or blue, and every parry reference says "parry colour".

## The three kits

| Kit | Archetype | One line | M1 class | Element look | Ultimate (shape) |
|---|---|---|---|---|---|
| [[Kit - Wren]] (Hornet Step) | Rushdown | Lunge in, stack Sting with a cross-up, cash out; i-frame hop with a feintable stab | Dagger, 5 hits (trap ×3, then gap) | Fuchsia thorns, plum dark | *Thousand Stings*: melee-rush cinematic, 25% ([[Ultimate Design - Bedrock Hundred]] shape) |
| [[Kit - Oriel]] (Glass Choir) | Zoner | Hold 12–30 studs; launching lance with a dead zone; shard juggle; reflecting decoy | Spear, 4 hits (gaps only) | Lilac glass, faceted | *Choir of Glass*: dodgeable beam, 25% ([[Ultimate Design - Umbral Meridian]] shape) |
| [[Kit - Torva]] (Clay Colossus) | Grappler | Armored strikes make you block; the command grab beats block; slams near walls splat | Fists, 4 hits (shared) | Wet umber clay | *Clay Coliseum*: domain, ×1.15 for 25 s ([[Ultimate Design - Inkwell Sanctum]] shape) |
| [[Move Sheet Template]] (Sable, Gale Fist) | Rushdown / all-rounder | Reference kit | Fists | Green-white wind | *Eye of the Storm*: hit-confirmed grab cinematic |

## Comparison table

| | Sable | Wren | Oriel | Torva |
|---|---|---|---|---|
| Range | Close, lunge 14 | Close, lunge 12, hop 10 | Long: spear 11.5, lance 8–16, shards 40 | Close: grab 4.5 (+1), lunge 10 |
| Win condition | Gale Step → Cyclone air string → Downburst | Dart → Weave → Hive Burst with Sting | Keep away, Lance launch → Volley juggle | Armor → grab → bounce → Fault Line, at a wall |
| Special rule | Tailwind (dash refund on skill hit) | Sting stacks, spent by Hive Burst | Refraction (long-range shard slow) | Earthbound (wall splat on slams) |
| Weakness | No projectile, no armor | Shortest reach, no armor/projectile/counter | Weak inside 8 studs, one 17 s escape | No projectile, no i-frames, 0.95 s grab whiff |
| "Do everything" | 6/12 | 6/12 | 7/12 | 6/12 |
| Starter (startup / on block) | Gale Step 0.30 / −0.35 | Hornet Dart 0.28 / −0.35 | Prism Lance 0.40 / −0.35 (feintable) | Lariat 0.40 / −0.35 (feintable, Hits armor) |
| Feintable moves | none | Mirage Step (0–0.21) | Prism Lance (0–0.15) | Lariat (0–0.15), Rampart (0–0.25) |
| Reactable at 150 ms (≥ 0.46 s) | Downburst 0.50 | Mirage stab 0.46, ult 0.50 | Glass Rain 0.80, ult 0.95 | Quarry Hold 0.46, Rampart 0.50 |
| Armor | none | none | none | Hits ×1 (Lariat), Threshold 10 (Rampart) |
| I-frames | none (counter) | Mirage 0.05–0.30 | Blink 0.05–0.30 | none |
| Beats block | Downburst (guard break) | — | — (projectiles chip posture only) | Quarry Hold (command grab) |
| Kit power P (vs 58.5) | 58.5 | 56.6 (−3.2%) | 61.2 (+4.5%) | 60.7 (+3.8%) |
| Damage per CD second | 0.53–0.75 | 0.47–1.14 | 0.29–0.82 | 0.64–0.93 |
| Bread-and-butter | 15.6 | 20.4 | 21.2 (lane trap) | 21.6 |
| Full route (OTK) | 28.0 (3.6)* | 33.3 (3.0) | 25.3 (4.0) | 26.6 (3.8); 29.5 at a wall (3.4) |
| Ult damage | 25 | 25 (27.5 low HP) | 25 (27.5) | 0 (×1.15 zone) |
| Schema-1 rows | 1 shown | 11 | 10 | 6 + shared fists |

\* Sable's route damage is from the template. Since 2026-11-05 its frame checks count the starter in hitstun decay and the ground links of all four routes pass under Lune (inconsistency 1, resolved).

## Matchup matrix

Row kit's expected duel win rate against the column kit. **Design hypotheses**, to be replaced by the round-robin (10+ duels per pair, mixed ping) in [[Power Budget and Kit Balancing]] §4. Target: no cell outside 40/60; soft counters only.

| Row vs column | Sable | Wren | Oriel | Torva | Row average |
|---|---|---|---|---|---|
| **Sable** | — | 52 | 45 | 48 | 48.3 |
| **Wren** | 48 | — | **58** | **42** | 49.3 |
| **Oriel** | 55 | **42** | — | **58** | 51.7 |
| **Torva** | 52 | **58** | **42** | — | 50.7 |

| Pair | Lean | The mechanic behind it |
|---|---|---|
| Wren > Oriel | 58/42 | Dart and Mirage Step's i-frames get inside Prism Lance's 8-stud dead zone; blocked spear links give Wren turns |
| Oriel > Torva | 58/42 | No projectile and the slowest approach; the third Volley shard breaks Rampart's Threshold 10; Glass Rain pops him up en route |
| Torva > Wren | 58/42 | Armor shrugs off 2% dagger pokes; Wren's trap links train blocking, and Quarry Hold beats blocking |
| Sable vs the three | 45–52 | Still Air beats Wren's committal skills but not grabs (Torva) or projectiles (Oriel); Gale Step closes on Oriel; Tailwind keeps her outside Torva's grab |

## Shared rules all three follow

| Rule | Value | Source |
|---|---|---|
| Hit frame | Every first hit ≥ 0.18 s (11 f) | [[Top 50 Rules]] #36, `Tuning.MIN_HIT_FRAME` |
| Parry | 0.20 s + 0.05–0.10 s grace; parried attacker stun 0.40 s on every move (no `parriedStun` overrides). Projectiles: a parry negates the shot, the shooter is stunned only within 10 studs, and a parry never reflects | [[Choosing Parry and Feint Values for Roblox]], [[Projectiles in Melee PvP]] §7 |
| Feints | Only on moves with startup ≥ 0.35 s; window closes at hit − 0.25 s; 0.15 s endlag, 1.5 s cooldown | [[Choosing Parry and Feint Values for Roblox]] |
| Punish | Every tier-2+ move and every starter ≤ −0.23 s at the last active frame (all are −0.30 to −0.40); non-punishable moves have a written condition | [[Combat Balancing Numbers]], [[Move Roles and Counterplay]] |
| Reaction | Moves meant to be answered on sight ≥ 0.46 s (150 ms) | [[Ping and Parry Fairness]] |
| Blocked strings | Every blocked gap a trap (≤ 0.12) or a gap (≥ 0.24) | [[Frame Advantage and Pressure in Roblox Combat]] |
| Combo caps | One launch, one bounce, one ender; ×0.92 per hit, floor 40%; decay ×0.93 counted from the first hit of the combo (starter included) | [[Combo Scaling Resets and Air Combos]] |
| M1 chains | Every chain a true combo after up to one starter hit (`MoveRegistry.validate`, `starterHits = 1`) | [[Stun Hitstun and Knockback]] |
| Armor | Five kinds; only Hits and Threshold used here, in startup only, with the red rim before commitment. Priced in startup: Hits ×1 +2, Threshold ≤ 12 +3, Hyper +4 | [[Armor Types and Hyperarmor]], [[Power Budget and Kit Balancing]] |
| Grabs | Server detection, one session, one `release()`, throw-on-stun +0.15 s, post-grab immunity 1.5 s, command grabs untechable and shown by glyph | [[Grab System Architecture]], [[Grab Escapes Techs and Edge Cases]] |
| Feedback | Feel rows from [[Feel Preset Library]]; one hit-stop per multi-hit cast; white body flash only on a confirmed victim | [[Hit-Stop and Impact Frames]] |
| Colour | No gold, amber or blue (parry candidates), no red rims except armor, no pale gold (stun), no pale teal (Haste) | [[Status Effect VFX Language]], [[Colour-blind Safe Combat]] |
| Ultimates | ≤ 30% after the low-HP bonus; films ≤ 3.0 s, protection film + 0.25; never unblockable + undodgeable + unparryable | [[Ultimate and Awakening Meters]], [[Multiplayer Cinematics and Fairness]] |

## Validation results [Ran]

Spec: `kits/kits.luau` (rows) and `kits/kits.spec.luau`, run with `lune run kits.spec.luau` (Lune 0.10.5) through a `.luaurc` alias to `05 Combat Systems/_framework/`.

| Check | Result |
|---|---|
| `MoveRegistry.validate` on 31 moves + 3 chains (Wren dagger, Oriel spear, shared fists) | **0 errors**; strict `build` succeeds and deep-freezes |
| Mutations that must fail | 10/10 caught: feint window past hit − 0.25, Hive Burst / Rampart / Prism Lance made −0.20 on block, dagger and spear minGap moved into the jitter band, dagger hit 4 hitstun cut (finisher no longer a true combo), Thorn Weave at 0.15 s (under 11 f), Quarry Hold startup ≠ first hit, cancel to a misspelled move. 2026-11-05: **13/13**, adding dagger M1 3, spear M1 2 and shared fist M1 2 put back to their pre-fix hitstun (each rejected by the framework validator after one starter hit) |
| Routes (decay from the starter) | All listed routes link; tight links: Wren M1 2 → Weave +0.033 s (was +0.025), Mirage → M1 +0.02, Oriel tip shard 3 +0.01, Torva M1 1 → 2 +0.019 |
| Former drops (2026-11-05) | **Now link:** Dart → dagger M1 ×5 (tightest +0.012 at 3→4), Sable's Gale Step → M1 ×4 (+0.019 / +0.015 / +0.011) and the ground parts of her other three routes, Lariat → M1 ×4. With the pre-fix hitstun both still drop (Dart at 3→4, 0.330; Sable at M1 2→3, 0.389 < 0.40), kept as regression tests |
| Budget | 12/12 moves within ±15%; kit totals within ±10% of Sable and of each other (spread 8.0%) |
| OTK | Full routes 25–35% (OTK 3–4) for all three |
| Air links (2026-11-05) | Sable's max route on airtime (Cyclone launch 0.9 s, juggle defaults): kick 3 → air M1 +0.520, air M1 1 → 2 +0.291, air M1 2 → air Downburst **+0.257** (was "borderline"), positional kick 3 → Downburst +0.450. The decayed timer alone (0.271 / 0.269 s) would drop them, printed as a reference |
| Armor pricing and parry rule (2026-11-05) | `armorPoints` rule tested (Hits 1/2/5 → 2/3/4, Threshold 10/15 → 3/4); Lariat and Rampart priced from it; Rampart +6.1%, Torva 60.7, spread 8.0%. Projectile parry: shard at 30 or 40 studs negated with no stun, at 8 studs 0.40 s, never reflected |
| Framework's own spec | 28/28 still passed; after the decay change **34/34** (framework not touched since) |
| Kit spec totals | 19/19 → 24/24 (decay) → **27/27** (air links, armor pricing, projectile parry) |

What the validator does **not** check (by design or by gap): decay on whole routes (it checks each M1 chain after one starter hit; skills, longer openers and air links are checked in the kit spec), projectile travel, remote-origin hit shapes, grab whiff timing, armor kind, sheet-only conditions (Thorn Weave's stunned-only continuation, Glass Rain's spent-launch stagger).

## Inconsistencies found

| # | Where | What | Suggested resolution | Status (2026-11-05) |
|---|---|---|---|---|
| 1 | [[Move Sheet Template]] frame checks vs [[Combo Scaling Resets and Air Combos]] `ComboTracker` | The template applies ×0.93 decay starting at M1 1 and ignores the starter. `ComboTracker.onHit` decays by `0.93^(hits − 1)` counting every hit, starter included. With Gale Step counted, Sable's BnB link M1 2→3 has 0.389 s vs 0.40 needed and M1 3→finisher 0.523 vs 0.56: the BnB, max and positional routes drop at 150 ms | Decide whether decay counts the starter. If yes: re-route Sable (cancel after M1 2, as these kits do) or raise link hitstun; if no: say so in the combo note and in `ComboTracker` | **Resolved.** Decay counts every landed hit, starter included; chains must survive one starter. Fist hitstun 0.45 / 0.48 / 0.71: Sable's routes link (M1 2→3 0.415, M1 3→finisher 0.571) |
| 2 | [[Combat Balancing Numbers]], [[M1 Combo System]] (class table) | Every class chain is sized for a raw string. With decay, dagger links pass by +0.005 / +0.007 s and spear by +0.008 / +0.012 s, and after any starter the dagger's link 3→4 and the fists' link 2→3 drop | Add a "decay from a starter" column, or a rule that routes leave the M1 string after two hits | **Resolved.** Every class re-tuned (hitstun only) to stay a true combo after one starter; dagger 3→4 and fist 2→3 link after a starter ([[Combat Balancing Numbers]], [[M1 Combo System]], [[Weapon Movesets - Full Data]]) |
| 3 | `_framework/Resolve.luau`, `Tuning.luau`, `MoveRegistry.luau` vs the notes | The framework applies **no** hitstun decay (no `STUN_DECAY` in `Tuning`; `Resolve` uses `h.hitstun + bonus`), and the chain true-combo check uses undecayed hitstun. The notes' frame checks all assume ×0.93 | Add `STUN_DECAY`/`STUN_FLOOR` to `Tuning` and apply them in `Resolve`, or remove decay from the notes; then add a decayed route check to CI | **Resolved.** `Tuning.HITSTUN_DECAY` 0.93 / `HITSTUN_FLOOR` 0.50, `Resolve.hitstunScale`, `MoveRegistry.validate(set, starterHits = 1)`; `COMBO_RESET` 1.2, `MIN_HIT_FRAME` 11 f. Spec 34/34 ([[Starter Combat Framework]]) |
| 4 | [[Power Budget and Kit Balancing]] (budget sketch code) | `risk()` still uses the old bands (`onBlock <= -0.25` → 1.15, `>= -0.10` → 0.85) after the table moved to 0.85 above −0.23, 1.0 from −0.23 to −0.35, 1.15 at −0.35 or worse | Update the sketch to the table's bands | **Resolved.** The sketch's `risk()` uses 0.85 above −0.23, 1.0 to −0.35, 1.15 at −0.35 or worse (revision line in the note) |
| 5 | [[Power Budget and Kit Balancing]] tag table | Prices Hyper armor in startup (+4) and Hits/Threshold armor "on land" (+2), but not Hits or Threshold **in startup** (Lariat, Rampart). These kits used +2 | Add a row (suggest +2 Hits ×1, +3 Threshold) | **Resolved.** In startup: Hits ×1 +2 (+1 per extra hit, cap +4), Threshold ≤ 12 +3 (> 12 priced as Hyper +4), Hyper +4; on land +2. Budget code prices armor from a record (`armorPoints`). Lariat stays +2; Rampart +3: 12.2 vs 11.5 (+6.1%), Torva 60.7 (+3.8%) ([[Kit - Torva]]) |
| 6 | [[Combat QA Test Matrix]] §4 example card | Still says Gale Step is "Feintable (window to 0.05 s)"; Gale Step is not feintable since the follow-up pass | Drop the feint from the example card | **Resolved.** The card says Gale Step is not feintable (revision line in [[Combat QA Test Matrix]]) |
| 7 | [[Move Roles and Counterplay]] contract table | "≥ 0.45 s for guard-breaks" at 150 ms; [[Top 50 Rules]] #30 and [[Ping and Parry Fairness]] say **0.46 s** at 150 ms | Change to 0.46 s | **Resolved.** 0.46 s in the contract table (revision line in [[Move Roles and Counterplay]]) |
| 8 | [[Grab Escapes Techs and Edge Cases]] | Normal grab startup "0.15–0.25 s": the bottom of the range is under the 0.18 s (11 f) hit-frame floor that the validator enforces; command grabs "0.35–0.6 s" straddle the 0.46 s reaction floor | Normal grabs 0.18–0.25 s; say command grabs meant as a read must be ≥ 0.46 s | **Resolved.** Normal grabs 0.18–0.25 s; command grabs meant to be read on sight ≥ 0.46 s (both in the note's TL;DR); the proposed v2 `grab` validator enforces it |
| 9 | Fist M1 damage in three places | [[Move Sheet Template]] 2.5 / 2.5 / 3 / 4 (12 raw); `_framework/MoveData.luau` 4 / 4 / 4 / 6 (18 raw, **15.7% scaled**, above the 8–12% M1-string target in [[Power Budget and Kit Balancing]]); [[Combat Balancing Numbers]] 3–4 per hit, 6–8 finisher | Pick one row; the template's is the only one inside the target | **Resolved.** 2.5 / 2.5 / 3 / 4 (10.4 % scaled) in the template, the framework sample, [[Combat Balancing Numbers]], [[M1 Combo System]] and the fist rows of [[Weapon Movesets - Full Data]] |
| 10 | Schema 1 / validator | A move with **no hit** fails (`no hits`) unless tagged `Grab`, so pure stances, hops and trap placements can't be data (Sable's Still Air stance, a placed sigil). These kits gave every move a real hit | Allow `hits = {}` for a declared role (v2 candidate) | **Resolved (proposed).** `hitless = "Stance" \| "Movement" \| "Placement"` in [[Move Data Schema v2 Proposal]]; empty hits legal only with it; the `Grab` empty-hits exemption retires. Awaiting your decision |
| 11 | Schema 1 grabs | `recovery` is "seconds after the LAST hit", but a whiffed grab never reaches its slam; Quarry Hold's 0.95 s whiff counts from the grab check. Also no field marks Normal vs Command (techable), though [[Grab Escapes Techs and Edge Cases]]'s checklist asks for it "in data" | New v2 candidate `grab = { techable, techWindow, holdMax, immunityAfter, whiffFrom }` | **Resolved (proposed).** `grab` record: whiff recovery from the end of the attempt (`whiffFrom = "AttemptEnd"` default), `techable` flag (false = command grab, ≥ 0.46 s if read on sight, whiff 0.8–1.2 s). Quarry Hold's v2 comment updated. Awaiting your decision |
| 12 | Schema 1 / v2 projectiles | No slot for projectile speed, range, falloff or gravity; `hits[].at` can only be the release time | New v2 candidate `projectile` record | **Resolved (proposed).** `projectile = { speed, range, radius, gravity, falloffFrom, falloffMult, pierce }`; `hits[].at` stays the release time. Oriel's Shard Volley comment: 90 / 40 / 1 / falloff from 30 to ×0.7. Awaiting your decision |
| 13 | Schema 1 / v2 shapes | `offset` is caster-relative, so hits centred at the aim point (Glass Rain) or at a left-behind decoy (Refraction Blink) can't be expressed | New v2 candidate: shape `origin = "Caster" \| "AimPoint" \| "CastStart"` | **Resolved (proposed).** `HitShape.origin = "Caster" \| "AimPoint" \| "Spawned"` plus a `spawn` record (`place = "CastStart" \| "AimPoint"`) for decoys and traps. Glass Rain and the decoy comments updated. Awaiting your decision |
| 14 | Parry rules for projectiles | The 0.40 s parried-attacker stun is a melee rule; [[Projectiles in Melee PvP]] leaves "reflect or negate" open; nothing says whether a parried shard stuns a shooter 40 studs away | Decide: negate only, no stun beyond about 10 studs (these kits assume that) | **Resolved.** A parry negates the shot; the shooter takes the 0.40 s stun only within 10 studs (server positions at resolve); a parry never reflects (reflect counters only). Written into [[Projectiles in Melee PvP]] §7 and [[Block Parry and Posture]]; Oriel's tags, QA S3 and checklist updated |
| 15 | `HitEvent.scripted` in [[Move Data Schema v2 Proposal]] | The proposal allows `scripted` only on moves with a `cinematic` record, but grab slams (Quarry Hold, Fault Line) are scripted partner hits too | Widen the rule to `paired` moves | **Resolved (proposed).** `scripted` allowed on moves with `cinematic`, `paired` or `grab`; it must follow a confirming event, applies only to the held partner, skips block and parry, counts for scaling and decay. Awaiting your decision |
| 16 | [[Move Sheet Template]] frame checks | Sable's Air M1 2 → air Downburst was marked "borderline" against an assumed 0.35 s air hitstun, unchecked under the decay rule. Under decay alone the air M1 timers are 0.271 / 0.269 s (would drop) | Re-verify under decay and the airtime model of [[Launchers and Air Combo System]]; raise air M1 hitstun if it drops | **Resolved, no data change.** AirStun lasts until landing or juggle end, so air links use airtime: +0.520 / +0.291 / **+0.257** / +0.450 (positional) under Lune. Rule stated in the template and [[Stun Hitstun and Knockback]] |

Status 2026-11-05: **all 16 resolved.** 1, 2, 3 and 9 first (framework, [[Stun Hitstun and Knockback]], [[Combo Scaling Resets and Air Combos]], [[Combat Balancing Numbers]], [[M1 Combo System]], [[Move Sheet Template]], [[Weapon Movesets - Full Data]] and the three kits); then 4–8 and 10–16 ([[Power Budget and Kit Balancing]], [[Move Data Schema v2 Proposal]], [[Projectiles in Melee PvP]], [[Block Parry and Posture]], [[Grab Escapes Techs and Edge Cases]], [[Move Sheet Template]], [[Stun Hitstun and Knockback]], [[Kit - Oriel]], [[Kit - Torva]], [[Combat Systems MOC]]). Rows 10–13 and 15 are proposals: the v2 fields wait for your decision. [[Kit - Wren]] needed no change. the open questions and research notes were not touched.

## How to use these

1. Read the kit's header and slot layout, then its routes table: the rest of the note justifies those numbers.
2. Build order: **Torva first** (it exercises the grab session, paired clips and armor, which no other kit uses), then Oriel (projectiles, remote-origin shapes), then Wren (fast cancels, the tightest links).
3. All inconsistencies are decided (decay counts every hit; chains survive one starter; air links use airtime; projectile parries negate and stun only within 10 studs). Re-run the kit spec after any hitstun, armor or juggle change.
4. Run the QA cards at 0/100/250 ms on two clients, tight links first ([[Combat QA Test Matrix]]).

## Common mistakes

- Reading the matchup matrix as data. It is a design target; replace every cell with measured win rates.
- Tuning one kit's totals against Sable only. The ±10% rule is between every pair (spread is 8% now).
- Copying a route's numbers into another kit without re-running decay from that kit's starter.
- Using the framework validator as proof that whole routes link. It checks each M1 chain with decay after one starter hit; routes with skills, two-hit openers or air links are checked in the kit spec.
- Picking a parry colour inside a kit. It stays an open decision.

## Checklist

- [x] Three kits with identity, slots, data rows, counterplay, budget, routes, matchups, hooks, Styl notes and QA cards.
- [x] Rows validated under Lune against the framework (0 errors; 10/10 mutations caught).
- [x] Every wikilink in the four notes resolves (checked 2026-11-05).
- [x] Inconsistencies 1–3 decided (decay counts every hit; chains survive one starter) and 9 fixed (2026-11-05).
- [x] The other eleven (4–8, 10–15) fixed in their notes, plus Sable's air links (16) re-verified (2026-11-05).
- [ ] Round-robin duels run; matchup matrix replaced with measurements.
- [ ] Schema v2 decisions taken for the new candidates (`grab`, `projectile`, shape `origin`, hitless moves, wider `scripted`): proposed with decision rows 2026-11-05, awaiting you.

## Sources

- Templates: [[Move Sheet Template]], [[Move Data Schema]], [[Move Data Schema v2 Proposal]], [[Combat QA Test Matrix]]
- Values: [[Top 50 Rules]] and an earlier check (read first), [[Feel Preset Library]], [[Power Budget and Kit Balancing]], [[Move Roles and Counterplay]], [[Combat Balancing Numbers]], [[M1 Combo System]], [[Armor Types and Hyperarmor]], [[Grab System Architecture]], [[Ultimate Showcase]]
- Recipe books: [[Forge Recipe Book]], [[SFX Recipe Book]], [[Styl Recipe Book]]
- Framework: `05 Combat Systems/_framework/` (`MoveRegistry.validate`, `Tuning`, `MoveData`), read-only

Related: [[Combat Craft Start Here]] · [[Combat Systems MOC]] · [[Ultimate Showcase]]

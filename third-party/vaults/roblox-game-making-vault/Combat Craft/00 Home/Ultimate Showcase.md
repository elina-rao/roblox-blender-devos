---
tags: [home, showcase, ultimate, cinematic, beam, domain, move-design, index, working-file]
source_confidence: rule-of-thumb (index and comparison of three design notes written 2026-11-05 from the vault's templates and current values; nothing built, run or playtested)
updated: 2026-11-05
---
# Ultimate Showcase

> [!tldr]
> - Three complete ultimates, designed end to end with [[Move Study Template]]'s build sections and the 2026-11-05 values: **[[Ultimate Design - Bedrock Hundred]]** (melee rush, shared cinematic, attacker and victim locked), **[[Ultimate Design - Umbral Meridian]]** (dodgeable beam, no camera taken from anyone), **[[Ultimate Design - Inkwell Sanctum]]** (JJS-style domain, environment swap, buff zone).
> - All three use one climax meter ([[Designing a Combat Meter]]) and the 25 s awakening ([[Ultimate and Awakening Meters]]). The rush and the beam are one-use **finishers inside** the awakening; the domain **is** the awakening.
> - Shared contract: the presentation starts only from a server-confirmed result, damage ≤ 30% HP even with the low-HP bonus, every ult has at least three answers, colours avoid reserved signals and all three parry-colour candidates, and at most one large flash per rolling second.
> - **Nine inconsistencies** turned up in the source notes while designing. **All nine were resolved on 2026-11-05** in the notes they name (table below). The biggest: the cinematic server sketch kept ult damage (35%) outside `MoveDef`; it now reads the proposed `cinematic` record and a ≤ 27% hit.

Revised 2026-11-05: the nine inconsistencies are resolved in their notes (status column below); the shared-rules table now gives the single 0.8 s intro protection and the 3.0 s film / 3.25 s protection caps; the schema v2 candidates are in [[Move Data Schema v2 Proposal]] as proposals. Feedback values per tier: [[Feel Preset Library]].

Labels: **[Ours]** design values · **[Vault]** values from the linked notes.

## The three notes
| Note | One line | Kit / element | Shape |
|---|---|---|---|
| [[Ultimate Design - Bedrock Hundred]] | 0.55 s dash-in palm; on a confirmed hit, a 2.90 s shared film: rush, coil, climax punch into a crater | Fist brawler, Earth | Finisher inside the awakening; ends it on hit |
| [[Ultimate Design - Umbral Meridian]] | Rooted void beam; aim line from 0.10 s, fires at 0.95 s, 10 ticks over 1.0 s; the target keeps full control and dodges | Void caster, Dark/void violet | Finisher inside the awakening; refunded if interrupted before it fires |
| [[Ultimate Design - Inkwell Sanctum]] | Hand-sign intro, 0-damage push, ink wipe; 25 s monochrome zone, caster ×1.20 damage to targets inside | Ink sage, no hue (ink and paper) | The awakening itself (replaces the default skill swaps) |

## Comparison table
| | Bedrock Hundred | Umbral Meridian | Inkwell Sanctum |
|---|---|---|---|
| Role | Finisher / punish | Zoner / space control | Area control / pressure amplifier |
| Gate | Awakened, finisher unused | Awakened, finisher unused | Full bar (activation) |
| Cost of use | Ends the awakening on hit; spent on whiff | Spent at `Fire`; refunded before it (6 s relock) | The bar becomes the 25 s timer |
| Startup / tell | 0.55 s, plant and coil from f2 | 0.95 s to the first tick; aim line from 0.10 s (0.85 s of warning) | 0.80 s hand signs, banner to players inside |
| Damage (base / low-HP) | 3% + 24% = 27% / 29.7% | 10 × 2.6% = 26% / 28.6% | 0% (push); ×1.20 on the caster's hits inside, per-opening ceiling kept |
| Block / parry | Blockable (−0.50 / −0.40 s), parryable | Unblockable, not parryable | Push unblockable; nothing else changes |
| Main answers | Parry, block-punish, roll, interrupt startup, whiff-punish 0.80 s | Leave the line, hit the rooted caster, flank, cover, punish 0.75 s | Deny the cast, hit the reveal (0.80–1.45 s), walk out (r = 28), out-wait, clash |
| Camera | Shared cinematic for attacker and victim (Scriptable, about 2.9 s + 0.45 s blend) | None taken; caster gets additive FOV and a banner; target's screen untouched | None taken; banner and wipe on screens inside the zone |
| Protection | `CinematicUntil` 3.15 s on both (film + 0.25 s) | None (the caster is fully exposed) | Caster i-frames 0–0.80 s only |
| Victim control | Locked 2.90 s | Full (normal hitstun only if caught) | Full |
| Special-moment tier | T4 Climax | T2 on catch, T4 on a KO | T3 on activation |
| Large flashes | 1 (impact frame) | 0 | 1 (ink blackout) |
| Peak particles [Ours] | about 200 | under 150 | about 60 burst, 40–60 sustained |
| Schema 1 records | 2 (opener + film) | 1 (ten `Tick` hits) | 1 (one 0-damage `Seal` hit) |
| Schema v2 fields used | `tier`, `branch.onConfirm`, `movement` Lunge, `interruptible`, `paired`, `scalingGroup`, `windows.armor` TrueHyper | `tier`, `movement` Root, `interruptible` Always, `scalingGroup`, `HitEvent.kind`, `HitEvent.height` | `tier`, `windows.invuln` |
| New v2 candidates | `cinematic` record, `ult` gating, `HitEvent.scripted` | `Line` hit shape, `HitEvent.ticks`, `ult` refund rules | `zone` record, `ult` awakening package, `env` (or a hook) |

## Shared rules all three follow
| Rule | Where it comes from |
|---|---|
| Server confirm before any presentation: film on confirmed hit, beam callout on confirmed tick, domain banner on confirmed activation | [[Ultimate Move Staging]], [[Multiplayer Cinematics and Fairness]] |
| ≤ 30% HP per ult **after** the optional +10% low-HP bonus, one combo-scaling step per ult | [[Ultimate and Awakening Meters]], [[Power Budget and Kit Balancing]] |
| No activation or cast in stun, grab, ragdoll or a cinematic; intro protection 0.8 s (one value); films ≤ 3.0 s, film protection ≤ 3.25 s | [[Ultimate and Awakening Meters]], [[Multiplayer Cinematics and Fairness]] |
| Never-buy table: none is unblockable + undodgeable + unparryable; none kills from neutral | [[Designing a Combat Meter]] |
| Onlookers keep their camera and controls | [[Multiplayer Cinematics and Fairness]] |
| Reserved signals untouched (white body flash, red rim, pale-gold stun, silver-white Shield, pale-teal Haste); no gold, amber or blue so the **parry colour stays undecided** | [[Status Effect VFX Language]], the open questions |
| FlashGate ≤ 2 large flashes per rolling second; reduced-motion and flashes-off paths keep identical timing | [[Photosensitivity and Motion Settings]] |
| Particle peaks under the ultimate row (≤ 600); Forge copies with `EmitCount` on every emitter (v1.4.5 and v2.3+) | [[VFX Performance Budgets]], [[Forge Recipe Book]] |
| One 14-row QA card per move with expected values written first, at 0/100/250 ms | [[Combat QA Test Matrix]] |

## Inconsistencies found (resolved 2026-11-05)
| # | Where | What | Suggested resolution | Status |
|---|---|---|---|---|
| 1 | [[Multiplayer Cinematics and Fairness]] (server sketch) | `ULTS.Example` deals `damage = 35`, above the ≤ 30% ult cap in [[Ultimate and Awakening Meters]] and [[Power Budget and Kit Balancing]] | Change the example to ≤ 27 (see #2) | **Resolved**: the sketch reads the MoveDef; example film hit 24 + opener 3 = 27 |
| 2 | [[Ultimate and Awakening Meters]] §2 | The optional low-HP +10% finisher bonus pushes any ult at the cap over 30% (30 × 1.1 = 33) | State that the cap applies after bonuses, i.e. base ≤ 27.3% | **Resolved**: tl;dr, §2, §4 and checklist say "after the bonus, base ≤ 27.3%" |
| 3 | [[Multiplayer Cinematics and Fairness]] | The `UltDef` table (`length`, `climax`, `damage`, `landing`) is a second data shape outside `MoveDef`, against Top 50 #7 ("every number lives in one typed MoveDef") | Fold it into a `cinematic` record in [[Move Data Schema v2 Proposal]] (proposed in [[Ultimate Design - Bedrock Hundred]]) | **Resolved**: `UltDef` removed; `cinematic` record added to the proposal |
| 4 | [[Ultimate VFX Escalation]] §1 step 5 and §3 | "1-frame white Highlight on the attacker" on release, while a white body flash is the reserved hit confirm (Top 50 #45) | Use an element-coloured card at the fist, as the three designs do | **Resolved**: step 5, §3 and §4 use an element card; no white on the attacker |
| 5 | [[Ultimate and Awakening Meters]] vs [[Multiplayer Cinematics and Fairness]] | Awakening intro i-frames "≤ 1 s" (0.8 s) vs "awakening protection only for the caster, capped (2–3 s)" | Pick one; the designs use 0.8 s | **Resolved**: 0.8 s in both notes; film protection one cap, 3.25 s |
| 6 | [[Ultimate and Awakening Meters]] §4 vs [[Ultimate Move Staging]] | The finisher cinematic is "≤ 3 s", but the staging note's top tier is about 4 s (and the protection cap is 4.5 s), so a top-tier finisher film would break the spec | Say top-tier films are not finishers, or raise the finisher cap to 4 s | **Resolved**: every taken-camera film ≤ 3.0 s (our only films are finishers); TSB's ~4 s is reference only. Explained in [[Ultimate Move Staging]] |
| 7 | [[Ultimate and Awakening Meters]] §3 | "The finisher is ≥ −0.4 s on block" reads as "no worse than −0.4", the opposite of the intent (punishable) | Reword to "−0.40 s or worse on block" | **Resolved**: "≤ −0.40 s (punishable)" |
| 8 | [[Special Moment Feedback Tiers]] | T4 lists "ultimate finish" without saying whether every landed ult is T4 or only an ult that KOs; T4 is also the only tier allowed to take the camera | Split it: "cinematic ult" T4, "non-cinematic ult hit" T2–T3, KO by ult T4 (as used here) | **Resolved**: landed vs KO defined; cinematic ult T4, non-cinematic hit T2, activation T3, KO by ult T4 |
| 9 | [[Move Data Schema v2 Proposal]] | No fields for ult gating (requires awakened, uses per awakening, ends awakening, refund), multi-tick hits, a line shape or a zone, although [[Ultimate and Awakening Meters]] and [[Forge Recipe - Beam Attack]] describe all four | Add the candidates listed in the comparison table | **Resolved** (as proposals): `ult`, `cinematic`, `HitEvent.ticks`, `"Line"` shape, `zone`, `HitEvent.scripted`; `env` left as a hook decision |

Already known and left alone: the parry colour (row 30 of an earlier check; the designs avoid gold, amber and blue), and the missing beam SFX recipe ([[SFX Recipe Book]] gaps; [[Ultimate Design - Umbral Meridian]] specifies one without writing a recipe note).

## How to use these
1. Treat each note as a filled-in build plan: data → greybox → anim → VFX → SFX → integration → test, in the order of [[New Move Production Workflow]].
2. Push the MoveDef records through [[Validating Move Data at Startup]] first. Most of the v2 fields are optional; the ults work in schema 1 with the sheet-only lists.
3. Build Bedrock Hundred first: it exercises the cinematic pipeline (anchor, protection, late start, restore), which the other two only partly use.

## Common mistakes
- Reading the three designs as balanced against each other. They are starting values; balance them with the [[Combat QA Test Matrix]] change tier and telemetry on awakening win rate by HP at activation.
- Copying one ult's protection rules to another. The rush protects both fighters, the beam protects nobody, and the domain protects the caster for 0.8 s; each fits what that ult locks.
- Ticking the research-queue item from here. It stays open until you review it.

## Checklist
- [ ] Each design's QA card run at 0/100/250 ms on two clients.
- [x] The nine inconsistencies reviewed and fixed in their notes (2026-11-05).
- [x] Schema v2 candidates from the comparison table added to [[Move Data Schema v2 Proposal]] as proposals (still awaiting approval there).
- [ ] Parry colour decided before any of these ships (their parried presentation uses the normal parry preset).

## Sources
- Templates: [[Move Study Template]], [[Move Sheet Template]], [[Combat QA Test Matrix]]
- Values: [[Top 50 Rules]] and an earlier check (read first), [[Ultimate and Awakening Meters]], [[Designing a Combat Meter]], [[Move Data Schema]], [[Move Data Schema v2 Proposal]], [[Ultimate Move Staging]], [[Cinematic Camera for Ultimates]], [[Multiplayer Cinematics and Fairness]], [[Styl Recipe Book]], [[Forge Recipe Book]], [[Ultimate VFX Escalation]], [[SFX Recipe Book]], [[Special Moment Feedback Tiers]], [[Photosensitivity and Motion Settings]]

Related: [[Combat Craft Start Here]] · [[Combat Systems MOC]]

---
tags: [combat, armor, hyperarmor, super-armor, poise, damage-reduction, armor-break, readability, move-data, server-authority, luau]
source_confidence: medium (Deepwoken hyperarmor rules from the wiki Status Effects page read through the MediaWiki API on 2026-11-05; Smash armor types from SmashWiki; fighting-game definitions from Infil's glossary; Souls poise from Fextralife; For Honor from Ubisoft's terminology guide and the For Honor wiki; the five-kind model, the numbers and the resolver are ours; the resolver ran under Lune 0.10.5 but was not run in Studio)
updated: 2026-11-05
---
# Armor Types and Hyperarmor

> [!tldr]
> - **Armor means "you can be hit without being interrupted".** It protects against **stun**, not damage. Damage reduction is a separate knob that can sit on top. Mixing the two up is how the vault ended up with three meanings of "super armor".
> - Use **five kinds**, one per move window: **Reduction** (less damage, still stunned), **Hits** (absorbs N hits; SF6 Drive Impact takes 2), **Threshold** (absorbs until cumulative damage passes X; Smash damage-based armor), **Hyper** (absorbs everything except moves tagged `ArmorBreak`; Deepwoken hyperarmor, For Honor uninterruptible stance), **TrueHyper** (nothing breaks it; rare, short, ultimates only).
> - **Every armor needs an answer** that is not "trade damage": a throw (throws ignore all armor, in Smash and in our rules), a parry or dodge (armor does nothing against them), an `ArmorBreak` move (Deepwoken: Vent and Shock), or out-waiting a short window. Deepwoken's True Hyperarmor looks identical to normal hyperarmor; **don't copy that**.
> - **Store armor as a deadline plus a kind** (`ArmorUntil`, `ArmorKind`, `ArmorHits`), set at cast time from move data and cleared by the action token when the move is cancelled. Never a boolean flipped back by `task.delay`.
> - **Readability:** the reserved **pulsing red rim** means "this character can't be interrupted right now". Each absorbed hit gets a dull thud and a rim flash instead of a flinch; a break gets a glass-shatter cue. Opponents must see armor **before** they commit.

Labels: **[Docs]** official docs · **[Wiki]** community wiki or guide · **[Ran]** executed under Lune here · **[Ours]** our design · **[Rule of thumb]** · **[Unverified]**.

## 1. Vocabulary: one meaning per word

The same words mean different things across games, and inside this vault:

| Term | Fighting games (Infil glossary) **[Wiki]** | Smash (SmashWiki) **[Wiki]** | Deepwoken **[Wiki]** | This vault until now | **Our term from here on** |
|---|---|---|---|---|---|
| Armor | Absorb a hit without hitstun; often limited hits; can be broken | Limited armor (damage or knockback threshold) | Outfit durability (unrelated) | Generic | **Armor** = the family |
| Super armor | Same as armor | **Unlimited**, can't be broken normally, but grabs still work | — | "Damage but no stun" ([[Ability Framework]]) | Don't use; say **Hyper** or **Hits** |
| Hyper armor | Armor with **unlimited** hits | — | Uninterruptible, immune to most stun; broken by Vent and Shock | "Ignores stun completely" ([[Combat State Machine]]) | **Hyper** |
| True hyperarmor | — | — | Nothing breaks it; same red highlight | — | **TrueHyper** |
| Poise | — | — | — | Passive stagger resistance ([[Knockdown Get-up and Wake-up Options]]) | A **Threshold** pool that is always on (see section 4) |
| Guard point | Auto-block during an attack; you usually take no damage | — | — | — | A **counter stance**, not armor ([[Invincibility Types]]) |

**Migration:** [[Ability Framework]]'s "super armor" becomes `Hyper` with `dr = 1`. Its "hyper armor with reduced damage" becomes `Hyper` with `dr < 1`. The `ArmorUntil`/`ArmorHP` flag in [[Combat State Machine]] becomes the armor record below.

## 2. The five kinds [Ours]

| Kind | Absorbs | Broken by | Damage taken while absorbing | Reference | Use it for |
|---|---|---|---|---|---|
| **Reduction** | Nothing (still stunned) | n/a | × `dr` | Deepwoken ragdoll gives slight damage reduction **[Wiki]** | Defensive buffs, ragdoll, tank passives |
| **Hits** | The next N hits (N = 1–3) | The N+1th hit, `ArmorBreak`, throws | × `dr` | SF6 Drive Impact absorbs at least 2 hits; a third breaks it **[Wiki]** | Gap-closers, anti-pressure tools, "armor once it lands" grabs |
| **Threshold** | Hits until the total damage passes X | A hit that pushes the total over X, `ArmorBreak`, throws | × `dr` | Smash damage-based armor: Byleth's Aymr holds up to 30%; Ryu and Ken's Focus Attack 14% rising to 28%; thresholds are cumulative on some moves **[Wiki]** | Heavy weapon swings: light pokes bounce off, a critical breaks through |
| **Hyper** | Every hit in the window | `ArmorBreak` tag, throws | × `dr` | Deepwoken hyperarmor (Vent and Shock break it); For Honor uninterruptible stance (parry, dodge and guard break still work) **[Wiki]** | Heavy criticals, a few signature heavies, Brace-style moves |
| **TrueHyper** | Everything except throws | Nothing (only the window ending) | × `dr` | Deepwoken True Hyperarmor (Darksteel crit, Iron Hug) **[Wiki]** | Ultimate cinematics after the hit-confirm, boss phase transitions |

Design rules that follow:
- **Armor never beats parry, dodge or throws.** Parry and dodge resolve *before* armor in `applyHit` ([[Block Parry and Posture]]), and throws skip armor. That gives every armored move three answers before anyone says "armor break".
- **Hits armor and Threshold armor are honest against multi-hits.** A 10-hit flurry should break 2-hit armor. Smash's 1v1 damage multiplier means two 7% hits can break 15% armor that one 14% hit can't **[Wiki]**, so Threshold must be cumulative, or rapid jabs become useless against it.
- **Hyper and TrueHyper need a short window**, a long recovery, or both. For Honor puts uninterruptible stance in the **startup** of heavies, so you trade into it but can still parry or dodge it **[Wiki]**.
- **Damage reduction under armor (`dr`)** is a separate balance knob. Leave it at 1 for most moves: the armored player already wins the exchange. Ubisoft cut a 50% damage-reduction feat to 20% in a 2024 patch, and Revenge lost its damage reduction because the shield already covered it **[Wiki]**. Stacking reductions is a common balance trap.

## 3. Armor breaking

| Breaker | What it does | Reference | Our version |
|---|---|---|---|
| Throw / grab | Ignores all armor kinds | Smash: grabs ignore all armor **[Wiki]**; SF6: throw beats Drive Impact **[Wiki]** | `kind = "Throw"` skips armor ([[Grab Escapes Techs and Edge Cases]]) |
| Dedicated breaker move | Hits as if armor weren't there | Deepwoken Vent and Shock **[Wiki]**; Killer Instinct grounded heavies break armor; SF4 plays a glass-shatter sound when armor breaks (Infil) **[Wiki]** | `ArmorBreak` tag. Give it to a few moves per kit, never to an M1 |
| Enough hits / damage | Exhausts Hits or Threshold armor | SF6: hit Drive Impact 3 times **[Wiki]**; Smash thresholds | Natural from the record |
| Status | A status that interrupts armor | Deepwoken Shock: 1 s stun that interrupts hyperarmor but not parry **[Wiki]** | Status sets `ArmorBreak` on its hit |
| Guard break | Not an armor breaker by itself | For Honor: guard break works on uninterruptible attacks (the armor doesn't stop grabs) **[Wiki]** | Our guard break hits a **blocking** player; an attacking, armored player is answered by the throw |
| Out-wait | Armor windows end | Every game | Windows end on the deadline, or early when the move is cancelled |

**What happens on a break:** full damage, normal hitstun, armor gone for the rest of the move, and a loud cue (section 6). Don't add bonus damage; the armored move's recovery is the punish.

**Deepwoken detail worth keeping:** hyperarmor **ends early if the user casts a mantra** **[Wiki]**. In our terms: any cancel out of an armored move clears the armor. Otherwise a player cancels a heavy into a skill and keeps the armor.

## 4. Poise: armor that is always on

Souls games separate **poise** (passive) from **hyperarmor** (frames of an attack):
- **Dark Souls III:** a hidden poise pool takes poise damage on every hit, but it only prevents stagger during attacks with "active poise" (hyperarmor frames on ultra greatswords, greataxes, great hammers, two-handed greatswords, full charges and most weapon skills). Armor poise reduces incoming poise damage by a percentage. The pool refills every 30 s or when it breaks **[Wiki]**.
- **Elden Ring:** a poise bar that drains per hit; at 0 you stagger and it refills; it fully resets after 30 s without being hit. For NPCs the same bar is stance, and breaking it opens a critical **[Wiki]**.

For a PvP game with posture ([[Block Parry and Posture]]), **don't add a third bar**. Use poise only as a `Threshold` armor value on heavy weapon attacks: a greatsword swing ignores one M1 but not a heavy. That is the Souls feel without a hidden meter players can't read.

## 5. Server implementation [Ours, the pure part Ran]

### Move data (schema 2)

Extend `windows.armor` in [[Move Data Schema]] from a bare window to a record, and add an `ArmorBreak` tag:

```lua
--!strict
-- MoveTypes.luau additions (schema 2)
export type ArmorKind = "None" | "Reduction" | "Hits" | "Threshold" | "Hyper" | "TrueHyper"
export type ArmorWindow = {
	from: number, to: number,   -- seconds from cast start, absolute like every window
	kind: ArmorKind,
	hits: number?,              -- Hits
	threshold: number?,         -- Threshold (% max HP, same unit as HitEvent.damage)
	dr: number?,                -- damage multiplier while armored, default 1
}
-- windows = { feint: Window?, armor: ArmorWindow?, invuln: { InvulnWindow }? }
-- Tag gains "ArmorBreak"; MoveDef gains tier: number (1 Light, 2 Heavy, 3 Critical, 4 Ultimate)
```

[[Validating Move Data at Startup]] should reject: `Hits` without `hits >= 1`; `Threshold` without `threshold > 0`; `TrueHyper` on anything but tier 4; `Hyper` covering the whole move (`from = 0` and `to >=` total time); an armor window that ends after recovery ends.

### Armor as a deadline

At cast start the server writes one record per character and mirrors it to attributes:

| Attribute | Value | Who reads it |
|---|---|---|
| `ArmorKind` | `"Hyper"` etc. | Client rim VFX, `applyHit` |
| `ArmorFrom` / `ArmorUntil` | `castStart + window.from/to` (server time) | Both; armor is active only while `ArmorFrom <= now < ArmorUntil` |
| `ArmorHits` / `ArmorLeft` | Remaining hits or threshold | UI pips, `applyHit` |

- Compute `from`/`to` with the same speed multiplier as hit times ([[Hit Timing - Markers vs Timers]]).
- On interrupt, feint or any cancel, `interrupt()` bumps the action token **and** sets `ArmorUntil = 0` ([[Combat State Machine]]).
- `applyHit` calls the pure `Priority.contact` (in [[Clashes Trades and Attack Priority]]), which returns the outcome **and the new armor record**. The server writes `ArmorHits`/`ArmorLeft` back. The function never mutates its input, so a test can replay any sequence.

The tested contact rows include: hyperarmor absorbs a critical; `ArmorBreak` breaks Hyper but not TrueHyper; 2-hit armor goes Armored, Armored, ArmorBroken; two 7-damage hits break 13-threshold armor; throws beat Hyper; parry resolves before armor; armor ending exactly at hit time doesn't absorb **[Ran]**.

## 6. Readability

| Signal | Recipe **[Rule of thumb]** | Why |
|---|---|---|
| Armor active | **Pulsing red rim** Highlight (outline only, no fill), on from `ArmorFrom`, off at `ArmorUntil` or on cancel | Reserved in [[Status Effect VFX Language]] and [[Deepwoken Mantra VFX Language]]; the pulse is what survives colour-blind presets ([[Colour-blind Safe Combat]]) |
| Hits armor | Same rim plus a pip per remaining hit (small shards orbiting the chest, or pips over the head) | The attacker can count down to the break |
| Threshold armor | Same rim; the pulse speeds up as `ArmorLeft` drops | No numbers on screen, still readable |
| TrueHyper | Same rim plus a **steady** white inner edge (doesn't pulse) | Deepwoken makes True Hyperarmor look identical to normal **[Wiki]**; players then waste breakers on it. We don't |
| Hit absorbed | Dull metallic thud, a small spark at the contact point, one bright rim flash, **no flinch**, short shared hit-stop | SF6 slows the game when armor absorbs a hit **[Wiki]**. The attacker must know the hit connected and didn't interrupt |
| Armor broken | Glass-shatter sound, rim bursts into shards, normal flinch | SF4 does the shatter **[Wiki]**. A break is a T1 or T2 moment in [[Special Moment Feedback Tiers]] |

The rim must start **with the wind-up pose**, not with the first absorbed hit. An opponent who learns about armor by being hit through it feels cheated. Heavy wind-ups already need a unique silhouette by frame 6–8 ([[Heavy and Critical Attacks]]); the rim confirms it.

## Common mistakes
- Using "super armor" and "hyper armor" for different things in different notes. Pick the five kinds and stop.
- Armor that also blocks throws, so the armored move has no answer except a parry read.
- Hyperarmor on the whole move including recovery. The punish window disappears.
- Threshold armor that compares each hit separately instead of the total, so a fast multi-hit never breaks it.
- Damage reduction stacked on hyperarmor on a heavy that already wins the trade.
- Armor left on after a feint or cancel because it was cleared by `task.delay` instead of by the action token.
- True hyperarmor that looks like normal hyperarmor.
- The rim appearing on the first absorbed hit instead of at the start of the wind-up.
- `applyHit` checking armor before parry or dodge.

## Checklist
- [ ] Every armored move has one of the five kinds, a window, and `dr` (default 1).
- [ ] Armor windows sit in startup/active, never in recovery; TrueHyper only on tier 4.
- [ ] Throws, parry and dodge all beat every armor kind; a few `ArmorBreak` moves exist per kit.
- [ ] Armor stored as `ArmorKind` / `ArmorFrom` / `ArmorUntil` / `ArmorHits` / `ArmorLeft`, cleared on cancel by the action token.
- [ ] `Priority.contact` returns the new armor record; contact rows run in CI ([[Automated Combat Tests]]).
- [ ] Red rim starts with the wind-up; absorb, break and TrueHyper cues are distinct.
- [ ] [[Ability Framework]] and [[Combat State Machine]] terms migrated to this note's names.

## Sources
- Deepwoken Wiki, Status Effects (MediaWiki API, read 2026-11-05): hyperarmor (uninterruptible, immune to most stun, broken by Vent and Shock, red highlight, ends on mantra cast), True Hyperarmor (visually identical), Shock, ragdoll damage reduction: https://deepwoken.fandom.com/wiki/Status_Effects
- Deepwoken Wiki, Combat Mechanics (MediaWiki API, read 2026-11-05): heavy criticals with hyperarmor (Darksteel Greatsword), Vent rules: https://deepwoken.fandom.com/wiki/Combat_Mechanics
- SmashWiki, Armor (super armor, damage-based and knockback-based armor, thresholds, 1v1 multiplier, grabs ignore armor): https://www.ssbwiki.com/Armor
- Infil, The Fighting Game Glossary (Armor, Armor Break, Guard Point; read from the site's glossary data file): https://glossary.infil.net/
- Infil, SF6 beta notes part 2 (Drive Impact: 26 frames, at least 2 hits of armor, slowdown on absorb, beaten by throw, 3 hits, own DI, jump, super, parry): https://words.infil.net/w03-sf6beta-p2.html
- Fextralife, Dark Souls 3 Poise (active poise, hyperarmor weapon classes, 30 s reset): https://darksouls3.wiki.fextralife.com/Poise
- Fextralife, Elden Ring Poise (poise bar, 30 s reset, stance for NPCs): https://eldenring.wiki.fextralife.com/Poise
- Ubisoft, For Honor terminology guide (uninterruptible stance; parry and dodge still work): https://www.ubisoft.com/en-us/game/for-honor/news-updates/6XEM2qUiwcokp753uCzgkz/for-honor-terminology-guide
- Ubisoft, For Honor patch notes 2.51.1 (June 2024; damage reduction cut, guard-break throws no longer give the victim uninterruptible stance): https://www.ubisoft.com/en-gb/game/for-honor/news-updates/OPiocYhVYNwaM6SclB9cD/patch-notes-2511-for-honor
- For Honor Wiki, Revenge (MediaWiki API): https://forhonor.fandom.com/wiki/Revenge
- LihFolk Vault V2: Combat Systems Architecture (one damage entry point, order of checks); Server-Authoritative Freeze and Stun Timestamps (deadlines)
- Run log: `Priority.luau` and its spec ran under Lune 0.10.5 on 2026-11-05 (25 contact rows, 2 stateful armor checks, 7 exchange cases, 200 shuffled batch trials passed)

Related: [[Clashes Trades and Attack Priority]] · [[Invincibility Types]] · [[Armor in Souls For Honor SF6 and Roblox Games]] · [[Block Parry and Posture]] · [[Stun Hitstun and Knockback]] · [[Heavy and Critical Attacks]] · [[Combat Systems MOC]]

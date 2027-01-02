---
tags: [combat, critical, weapon-arts, ashes-of-war, combat-arts, deepwoken, type-soul, sekiro, elden-ring, move-data, design]
source_confidence: medium (Deepwoken, Type Soul, Sekiro, Elden Ring and For Honor facts from their wikis read 2026-11-05 via the MediaWiki API and Fextralife; Type Soul crit jobs come from the vault's earlier Destructoid-based breakdown; values are patch-dependent; our rules and numbers are rule of thumb; the data sketch is UNTESTED)
updated: 2026-11-05
---
# Weapon Arts and Criticals

> [!tldr]
> - A **weapon art** is one special move bound to the weapon instead of the character kit. It goes on one button (Deepwoken and Type Soul **R**, Sekiro **guard + attack**, Elden Ring the skill button) and is gated by a **cooldown** (Deepwoken crits) or a **resource** (Elden Ring FP, Sekiro Spirit Emblems: Mortal Draw costs **3 per slash, 6 total**).
> - Two models: **fixed** (each weapon or fist style has its own crit: Deepwoken, Type Soul) gives weapon identity. **Socketed** (Elden Ring Ashes of War, Sekiro's one equipped Combat Art) gives build identity. Elden Ring limits sockets by **weapon compatibility** (a thrust art needs a thrusting weapon).
> - Every art needs **one clear job**: guard break, posture damage, mobility, forced parry, launcher, counter. Type Soul's crits sort neatly by job; Deepwoken heavy crits usually get **hyperarmor, an instant guard break if blocked, and knockdown**.
> - Arts are the readable "big" move of a weapon, so they must pass the heavy telegraph rules: unique silhouette by f6–8, **≥24 f readable windup**, a long punishable recovery ([[Heavy and Critical Attacks]]). Deepwoken notes most crits **can't be feinted**, which keeps them honest.
> - **Stance arts** (Elden Ring Unsheathe, For Honor anticipation stances) are a stance you enter and then release with light or heavy. Unsheathe: entering costs no stamina, the light follow-up hits for **190%** and the heavy for **245%** attack power (24 / 40 stamina), and both are **parryable**.
> - **Talents modify arts, they don't replace them:** Deepwoken has talents that double the crit cooldown for +50% damage, refresh the crit cooldown on a mantra cast, or change the crit while a meter state is active. Write these as data modifiers on the art record.

Revised 2026-11-05: the scythe joins the fast-crit column (0.40–0.50 s; its Harvest Hook hits at 0.47 s = f29, above the 24 f telegraph floor) and **pull / reposition** is added as a job, both from [[Scythe Move Sets]] (conflict 8 in [[Weapon Movesets - Full Data]]).

Labels: **[Wiki]** game wikis, 2026-11-05 · **[Vault]** earlier Combat Craft notes · **[Rule of thumb]** · **[Untested]**.

## 1. How games bind arts

| Game | Name | Binding | Gate | Notes |
|---|---|---|---|---|
| Deepwoken | Critical | Per weapon (R / M3). Fists: per **fighting style**; style swap (Y) has an 8 s cooldown and changes M1 animations and crit | Cooldown (Way of Navae crit: **5 s**) | Heavy crits: hyperarmor, guard break on block, knockdown. Some weapons have up to **5 unique crits** (Ysley's Pyre Keeper). A handful of crits have their own base damage and scaling separate from the weapon [Wiki] |
| Type Soul | Crit (R) | Per weapon **and race** (the same weapon differs between races) | Cooldown (the Katana shikai crit was raised from 4 s) | Crit jobs: guard break, posture, mobility, forced parry, directional [Vault: [[Type Soul Combat Breakdown]]] |
| Sekiro | Combat Art | **One equipped** at a time, from skill trees; guard + attack | Some cost Spirit Emblems (Mortal Draw 3 per slash) | Ichimonji: heavy overhead, high posture damage, **recovers your own posture** on the step in. Whirlwind Slash hits guarding foes [Wiki] |
| Elden Ring | Skill / Ash of War | Socketed on compatible armaments; can change the weapon's **affinity** | FP (some basic skills free) | 91 Ashes in the base game. Removable and transferable without being consumed [Wiki] |
| Nioh | Skills | Per weapon type, often **per stance** ("High stance only") | Ki | Skills and stances interlock: the stance decides which arts are live [Wiki] |
| For Honor | Hero moves | Per hero; stances unlock moves you can't use from neutral | Stamina | Augmented stances glow magenta while active [Wiki] |

## 2. Fixed vs socketed

| | Fixed per weapon (Deepwoken, Type Soul) | Socketed (Elden Ring, Sekiro) |
|---|---|---|
| Identity | The weapon *is* its crit. Players learn "katana crit = X" | The build is the art. The same weapon plays many ways |
| Readability for opponents | High: weapon model tells you the crit | Lower: any compatible weapon could hold anything |
| Balance surface | weapons × 1 | weapons × compatible arts |
| Grind hook | Weapon drops and rarity | Art drops (Teardrop Scarabs in Elden Ring) |
| PvP fit for us | **Better**. Reading is the core skill | Use sparingly: a small "art slot" on rare weapons only |

**Our choice (rule of thumb):** one fixed crit per **weapon × stance** (so a katana has 1–3 crits through its stances, see [[Stance Systems Design]]), plus legendary weapons with a unique crit, the Deepwoken model. If we add sockets later, restrict them by **weapon tag** (thrust, sweep, blunt) like Elden Ring, and keep the art visible on the weapon (a coloured trail), so it stays readable.

## 3. Jobs

| Job | Examples | Required counterplay |
|---|---|---|
| Guard break | Deepwoken heavy crits and Way of Navae's overhead kick; Type Soul greatsword and longsword crits | Long windup; parryable or dodgeable; never feint into it free |
| Posture pressure | Sekiro Ichimonji; Type Soul Muay Thai | Recovery punishable on parry |
| Self-posture recovery | Sekiro Ichimonji (step-in restores posture) | Only on hit or on the step, not passively |
| Mobility / gap close | Type Soul rapier and dagger dash crits; Elden Ring Unsheathe's dash slash | Whiff recovery; capped distance |
| Forced parry / mini-stun | Type Soul Unstable and Formless crits | Short stun; can't loop into itself |
| Counter | Deepwoken Unbidden Counter crit enchant ([[Counters in TSB JJS and Deepwoken]]) | Grab beats it; full cooldown on whiff |
| Launcher / ragdoll | Deepwoken Fang and Coil leg sweep ragdolls | Combo scaling and immunity ([[Combo Scaling Resets and Air Combos]]) |
| Pull / reposition | Our scythe Harvest Hook (hook, drag 2.5 studs, turn 180°, [[Scythe Move Sets]]); Zasalamel's hook reverse ring-out | Long telegraph (≥ 24 f); drag ≤ 3 studs and never into a guaranteed combo |
| Execute | Deepwoken dagger talent: a crit that knocks a foe unconscious executes them | Only at a death gate |

Rule: **one job per art**. An art that guard-breaks, launches and moves 20 studs is the "do everything" kit in one button ([[Ability Kit Design Principles]]).

## 4. Numbers (rule of thumb for your game)

| Field | Fast crit (dagger, fist, scythe) | Mid crit (sword, spear) | Heavy crit (greatsword) |
|---|---|---|---|
| Startup | 0.40–0.50 s | 0.50–0.65 s | 0.65–0.80 s |
| Readable telegraph after latency | ≥ 0.40 s | ≥ 0.45 s | ≥ 0.5 s |
| Recovery on whiff | 0.6 s | 0.7 s | 0.9 s |
| Cooldown | 5–7 s | 6–9 s | 8–12 s |
| Armor | none | none or Hits(1) | Hyper during the strike ([[Armor Types and Hyperarmor]]) |
| Feintable | no | no | no |

The 5 s floor matches Deepwoken's fist crit. Below that, crits become the neutral game instead of the punctuation. Cooldowns start at **press**, not at hit (LihFolk's stance-move rule), so whiffing still costs the cooldown.

## 5. Data shape (UNTESTED)

An art is a normal `MoveDef` ([[Move Data Schema]]) with tags. The weapon or stance points at it through the `Critical` slot. Modifiers from talents are a separate list applied when the registry compiles a player's loadout, never by mutating the move.

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/ArtMods.luau  (UNTESTED sketch, pure data)
-- Talent-style modifiers on the Critical slot, applied when building a player's runtime loadout.

export type ArtMod = {
	id: string,
	requiresWeaponTag: string?,       -- e.g. "Greatcannon", like Deepwoken's weapon conditions
	cooldownMul: number,
	damageMul: number,
	refundOn: { string }?,            -- events that reset the crit cooldown, e.g. { "MantraCast" }
	replaceWith: string?,             -- swap the crit move while a state is active (Sovereign State style)
	whileState: string?,
}

local ArtMods: { [string]: ArtMod } = {
	heavy_payload = { id = "heavy_payload", requiresWeaponTag = "Heavy",
		cooldownMul = 2, damageMul = 1.5 },                                -- Heavy Cannonball pattern
	art_refresh = { id = "art_refresh", cooldownMul = 1, damageMul = 1,
		refundOn = { "SkillCast" } },                                      -- Plasma Refresh pattern
	storm_state = { id = "storm_state", cooldownMul = 1, damageMul = 1,
		replaceWith = "storm_crit", whileState = "Awakened" },             -- Sovereign State pattern
}

return ArtMods
```

Server rules:
- Validate at startup that `replaceWith` ids exist, that `cooldownMul × damageMul` stays inside the power budget ([[Power Budget and Kit Balancing]]), and that no two mods with `replaceWith` can be active together.
- Crit cooldowns are server timestamps keyed by **slot**, not by move id, so swapping stance or weapon can't reset a cooldown ([[Cooldowns Stamina and Resources]]). Decide once whether stance arts share one cooldown (recommended) or have one each.
- Refund events are counted server-side and rate-limited (one refund per cooldown cycle), or a fast skill loop becomes a crit loop.

## Common mistakes
- Crits that start like M1s. Opponents can't react, and the crit becomes an unreactable guard break.
- Feintable guard-break crits, so the crit becomes a 50/50 with no tell.
- Per-move-id cooldowns that reset when the player swaps stance or weapon.
- Socketed arts that make the weapon unreadable in PvP.
- Talent modifiers written by mutating the move table ([[Live Tuning and Balance Configs]]).
- Cooldown starting on hit, so whiffing the art is free.
- One art doing three jobs.

## Checklist
- [ ] Every art has one job and a named answer (parry, dodge, grab, spacing).
- [ ] Unique silhouette by f6–8; telegraph meets the floor after latency.
- [ ] Cooldown floor 5 s; cooldown starts at press; keyed by slot.
- [ ] Arts are `MoveDef`s; modifiers are data applied at loadout compile.
- [ ] Stance arts reuse the stance state ([[Stance Systems Design]]).
- [ ] Unique crits on rare weapons stay inside the power budget.

## Sources
- Deepwoken wiki, Weapons (heavy crits: hyperarmor, guard break, knockdown; unique crits; per-weapon crit damage): https://deepwoken.fandom.com/wiki/Weapons
- Deepwoken wiki, Fists and Way of Navae (style crits, 5 s cooldown, guard-breaking kick): https://deepwoken.fandom.com/wiki/Fists · https://deepwoken.fandom.com/wiki/Way_of_Navae
- Deepwoken wiki, Talents (Heavy Cannonball, Plasma Refresh, Sovereign State, Finishing Touch): https://deepwoken.fandom.com/wiki/Talents
- Type Soul wiki, Weapons (M1s and crits differ per race; shikai weapons): https://type-soul.fandom.com/wiki/Weapons
- Sekiro wiki, Combat Arts, Ichimonji, Mortal Draw: https://sekiro.fandom.com/wiki/Combat_Arts · https://sekiro.fandom.com/wiki/Ichimonji · https://sekiro.fandom.com/wiki/Mortal_Draw · Fextralife Combat Arts (one slot, guard + attack input): https://sekiroshadowsdietwice.wiki.fextralife.com/Combat+Arts
- Elden Ring wiki, Ashes of War, Skill, Skill: Unsheathe: https://eldenring.fandom.com/wiki/Ashes_of_War · https://eldenring.fandom.com/wiki/Skill · https://eldenring.fandom.com/wiki/Skill:_Unsheathe
- Nioh wiki, Combat and skill pages (stance-gated skills): https://nioh.fandom.com/wiki/Combat
- LihFolk Vault V2: Stance and Charge Moves (cooldown at press, partial refund on cancel)

Related: [[Heavy and Critical Attacks]] · [[Weapon Classes Overview]] · [[Stance Systems Design]] · [[Counters in TSB JJS and Deepwoken]] · [[Deepwoken Mechanics Reference]] · [[Combat Systems MOC]]

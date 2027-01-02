---
tags: [combat, pve, mobs, npc, enemy-design, archetypes, attack-tokens, duelist, elites, deepwoken, luau]
source_confidence: medium (Deepwoken mob data from the Fandom wiki via the MediaWiki API, read 2026-11-05; Blox Fruits raid mob HP from its wiki; attack tokens from secondhand write-ups of the Doom (2016) GDC talk and indie devlogs, not the talk itself; LihFolk spawn director and NPC numbers are rule of thumb or measured in one game; all tier numbers are [Ours], untested)
updated: 2026-11-05
---
# Mob Archetypes for Combat Games

> [!tldr]
> - **Every mob is a question about one verb.** Pick the archetype by the verb it tests, then give it player-rule moves ([[One Combat Path for Players and NPCs]]). Nine archetypes cover most needs: **fodder, bruiser, pack, exploder, ranged kiter, summoner, duelist, elite variant, mini-boss**.
> - **Deepwoken reference set:** Mudskipper (fodder, 150 HP, high-hitstun scratches, packs take turns), Megalodaunt (bruiser, 900 HP, posture-heavy slashes that break a block in 2 hits, never repeats a move), Thresher (always in pairs in the Depths, bleed that chips through block), Bloatskipper (explodes on death), Watcher (summons 2 Hollow Angels), Hollow Angel (duelist: feints, keeps spear range, very high posture resistance), Enforcer (a mini-boss that fights like a player).
> - **Duelist mobs are the best PvP teachers.** Build them as a low-tier [[PvP Practice Bots]] brain on a player moveset: honest perception delay, feints only on moves with a block fallback, openings after a whiff. They are expensive (a full R6 rig with a brain), so place few of them.
> - **Groups need attack tokens.** One shared pool per target: at most **2 melee attackers** and **1 heavy or ranged** at a time (LihFolk measured 2 per target). Space hits from different mobs at least **0.35 s** apart so each can be parried with a 0.20 s + grace window [Ours]. Deepwoken's Mudskippers already swap in and out instead of piling on.
> - **Variants are data, and they need a visible marker.** Deepwoken Corrupted mobs have 2.5× HP, 1.5× damage and move faster, with a purple aura that the wiki warns is hard to see on very low graphics. Attuned mobs resist one element by 50% and take 2× from its opposite. Use a marker that survives the lowest graphics setting.
> - **Cost scales with the body, not the brain.** Humanoid rigs, server animation and ragdolls cost most. Brains at 5 to 10 Hz within about 200 studs of a player, pooled models, and capped player-spawned mobs. Deepwoken's uncapped Megalodaunt Bait flooded servers with tens to hundreds of mobs (the "Sharko Rumbling") until it was changed.

Labels: **[Wiki]** · **[LihFolk]** · **[Vault]** · **[Secondhand]** blog write-ups of a talk · **[Rule of thumb]** · **[Ours]**.

Companion notes: [[PvE Loop That Trains PvP]] (why mobs matter for PvP), [[Dungeons Raids and Encounter Pacing]] (putting mobs together), [[Boss Combat Design]] (the top of the ladder).

## 1. The archetypes

| Archetype | Verb it tests | Deepwoken / other example | HP (player hits to kill) [Ours] | Danger |
|---|---|---|---|---|
| **Fodder** | Basic parry and block; don't panic | Mudskipper: 150 HP, scratches with high hitstun "that can easily stunlock unexperienced players" [Wiki] | 3 to 6 | Low alone, real in groups |
| **Bruiser** | Don't turtle; dodge the big one | Megalodaunt: 900 HP, heavy posture damage, kick with a red circle that ragdolls, ~25% physical resistance [Wiki] | 15 to 30 | Medium |
| **Pack** | Positioning, 1-vs-2 | Thresher: always in pairs in the Depths, bleed that chips through block [Wiki] | 8 to 15 each | Medium |
| **Exploder** | Spacing after a kill | Bloatskipper: dies when knocked, explodes a moment later, can auto-grip a low-HP player [Wiki] | 1 to 3 | Spiky |
| **Ranged kiter** | Closing distance, anti-zoning | Hollow Angel backs off but keeps you in spear range; Blox Fruits Sorcerer (Bomb, Spike or Smoke) [Wiki] | 6 to 12 | Medium |
| **Summoner** | Target priority | Watcher summons 2 Hollow Angels; Mudskipper Brutes spawn Miniskippers, which die on knock and give no health pack [Wiki] | 10 to 20 | Rises over time |
| **Duelist** | Feints, parry-trading, whiff punishing | Hollow Angel (Feint, Critical, Exhaustion Strike); Sworn Angels with enchanted weapons [Wiki] | About 1 to 1.5 player EHP | High |
| **Elite variant** | The same mob at higher stakes | Corrupted: 2.5× HP, 1.5× damage, faster, better chests [Wiki]; Blox Fruits "Tanky" raid mobs at about 2.5× HP [Wiki] | 2.5× base | Base +1 |
| **Mini-boss** | Everything so far | Enforcer: low stats, feints, blocks and parries like a player, permanent hyperarmour ([[Deepwoken Bosses Breakdown]]) | 2 to 4 player EHP | High |

Notes on the table:
- Hits-to-kill is the number that matters, not raw HP. The Trial of One Megalodaunt has 350 HP and takes **22 sword hits** at Power 1; the Rock Golem has 400 HP and takes **36** [Wiki]. Tune by hits at the intended level.
- Blox Fruits raid mobs carry **player kits**: the Bladesmith uses Dual Katana, the Bone Breaker uses Dark Step, the Shocker uses Electric, all with old movesets; Tanky versions have about 2.5× HP (7,700 → 19,250 for Bone Breakers; Shockers go from 8,300 to about 30,000) [Wiki]. Player kits on mobs are the right idea. Old, retired movesets are not: they teach moves the PvP game no longer has.

## 2. Archetype rules [Ours unless marked]

**Fodder**
- Only reactable attacks: startup ≥ 0.46 s (the 150 ms floor), one or two swings, then a 0.6 to 1.2 s recovery ([[Boss Combat Design]] 3, LihFolk range for mobs).
- Flinches on every hit (no armour). Hitstun on the player is capped so a pack can't chain it: use the player hitstun values and the same combo scaling.
- Deals 3 to 6% of player max HP per hit at its tier.

**Bruiser**
- One heavy that breaks a block in 2 hits, so blocking everything fails, as with the Megalodaunt [Wiki].
- One dodge-only move with an answer glyph and a ground marker ([[Boss Telegraphs and Fairness]]).
- **No repeats.** The Megalodaunt never uses the same move twice in a row, and its three Slash variants count as separate moves, which the wiki notes makes it predictable [Wiki]. A small pattern bag per mob does this.
- Armour on wind-ups only ([[Armor Types and Hyperarmor]]). The Deepwoken wiki says most non-humanoid monsters have hyperarmour on most attacks [Wiki]. That's fine for bruisers and wrong for fodder.

**Pack**
- Two to four members, sharing one token pool on the target (section 3).
- One member flanks; flanking attacks need an audio cue ([[Boss Telegraphs and Fairness]] fairness rules).
- Kill one, and the rest change behaviour (retreat, enrage or call for help). Killing one Sworn Angel kills the other [Wiki], which rewards focus fire.

**Exploder**
- Warning before the blast ≥ 0.5 s with a ground marker; the blast radius fits `R ≤ walkSpeed × (warning − 0.25)` from the vault formula.
- Never auto-grips or executes on its own. The Bloatskipper's auto-grip of downed players [Wiki] is a cheap death.

**Ranged kiter**
- Retreats to a fixed band, then holds. It needs a dead zone where a player who closes in is rewarded.
- Projectiles are parryable or blockable like player projectiles ([[Projectiles in Melee PvP]]).

**Summoner**
- Summons are capped (2 alive per summoner) and announced (a cast with a sound).
- Killing the summoner removes or weakens its summons, so target priority pays.

**Duelist** (section 4).

**Elite variant**
- Same moves, more HP and damage, plus one extra behaviour at most. Deepwoken Corrupted mobs keep the same behaviour [Wiki], so players can apply what they know.
- Marker: aura plus a name-plate colour or icon. The Corrupted aura can be missed on very low graphics [Wiki], so never rely on particles alone.

**Mini-boss**
- A duelist with boss rules: answer mix, punish windows and a posture bar ([[Boss Combat Design]]).

## 3. Groups: attack tokens and turn-taking

The problem: five mobs that each attack whenever ready land overlapping hits nobody can parry. Two working models:

| Model | How | Source |
|---|---|---|
| **Turn-taking** | Mobs attack one at a time and rotate | Deepwoken Mudskippers "only attack you one at a time, and will tend to swap out" [Wiki] |
| **Attack tokens** | A shared pool; an enemy must hold a token to attack; some can steal one, forcing the holder to cancel | Doom (2016) as described in devlogs [Secondhand]; The Last of Us Part II reportedly used per-attack-type limits for melee [Secondhand] |

Our rules [Ours, with LihFolk measured 2 per target]:
- The pool lives **on the target**. Default: 2 melee tokens, 1 heavy token, 1 ranged token.
- A mob requests a token before its wind-up, all or nothing. Release it on hit, whiff, cancel, stun **or death** (leaked tokens shrink the pool silently, a known pitfall in the write-ups).
- **Stagger:** a new token is granted no sooner than 0.35 s after the previous hit lands. With a 0.20 s parry window plus up to 0.10 s grace, two hits 0.35 s apart need two separate parries and are both possible.
- **Stage 8+ of the curriculum** ([[PvE Loop That Trains PvP]]) can raise melee tokens to 3, so packs feel like a real 1-vs-many ([[Team Fights and Outnumbered Combat]]).
- Tokens are per target, so two players fighting a pack each face at most two attackers.

## 4. Duelist mobs: fighting like a player

A duelist is a [[PvP Practice Bots]] brain at a low tier with a fixed kit. Rules:

| Rule | Value | Why |
|---|---|---|
| Moveset | A real player kit (weapon + 1 or 2 mantras), through `tryStartMove` | Teaches the PvP game directly. Hollow Angels use an Iron Spear and a real mantra [Wiki] |
| Perception | Sees the world about 0.15 s late, like a player at 100 ms ([[PvP Practice Bots]]) | No input reading |
| Reaction | Log-normal, floor 0.16 to 0.25 s; Rookie to Regular tiers ([[Bot Difficulty Without Cheating]]) | Humans can beat it on reaction |
| Feints | At most 1 in 4 swings; only on moves with a block fallback; the follow-up has a known answer | The Enforcer advice: hold block against feints [Wiki]; [[Feint and Mix-up Design Across Games]] |
| Defence | Parries and blocks on the same windows as players; posture breaks normally | Angels' very high posture resistance [Wiki] is a mini-boss trait, not a duelist default |
| Openings | After its own whiff or a parried string, it stays open for the player recovery it would face in PvP | Whiff punishing is the lesson |
| Spacing | Holds its weapon's ideal range | Hollow Angels keep you at spear range [Wiki] |
| Tier | Rookie at stage 6, Regular at stage 7, Veteran only on mini-bosses | Rises with the curriculum |

Duelists cost as much as a player: full R6 Humanoid, animations, VFX. Budget a handful per area, not packs of them.

## 5. Mob data [Ours, UNTESTED shape]

Mob rows sit beside player move data ([[Move Data Schema]]). Variants are modifiers, not new mobs.

```lua
--!strict
-- UNTESTED: shape only. Moves reference MoveData ids used by players.
export type MobDef = {
	id: string,
	archetype: "Fodder" | "Bruiser" | "Pack" | "Exploder" | "Ranged" | "Summoner" | "Duelist" | "Elite" | "MiniBoss",
	hitsToKill: number,          -- at the intended level; HP derived from it
	damagePctPerHit: number,     -- of player max HP at its tier
	moves: { string },           -- MoveData ids, run through tryStartMove
	bag: boolean,                -- no back-to-back repeats (pattern bag)
	tokenCost: { melee: number?, heavy: number?, ranged: number? },
	armourOnWindup: boolean,
	brain: "Simple" | "Duelist",
	duelistTier: ("Rookie" | "Regular" | "Veteran")?,
	creditCost: number,          -- spawn director price (fodder 1 ... mini-boss 60)
	dropTable: string,           -- named, versioned drop table
}

export type MobVariant = {
	id: string,                  -- "Corrupted", "Flamewreathed", ...
	hpMult: number,              -- Corrupted 2.5
	damageMult: number,          -- Corrupted 1.5
	speedMult: number,
	marker: "Aura+Plate",        -- never particles only
	dropTableOverride: string?,
}
```

Credit costs follow the LihFolk spawn director starting ratios: fodder 1, ranged 3, tank 8, elite 20, mini-boss 60 [LihFolk, rule of thumb]. Drop tables are data, named and versioned, with expected drops tested on every change [LihFolk].

## 6. Server cost per archetype

| Archetype | Body | Brain | Notes |
|---|---|---|---|
| Fodder, pack, exploder | Humanoid with unused states disabled, or AnimationController + movers past a few dozen | Simple, 5 to 10 Hz, staggered | Pool models; animate on clients in crowds ([[NPC Knockback Juggles and Ragdoll]] 8) |
| Bruiser, summoner | Humanoid or AnimationController | Simple + pattern bag | Big rigs: real pathfinding agent size per size class [LihFolk] |
| Ranged | Any | Simple | Projectiles are the cost; cap them per mob |
| Duelist, mini-boss | Full R6 Humanoid, server-owned | Bot brain at 10 Hz + event-driven defence | Costs like a player in the fighter budget ([[Combat Performance Budget at 20+ Players]]) |

- Brains run only within about **200 studs** of a player [LihFolk, measured]. Mobs out of range sleep: no brain, no movers, anchored.
- Server ownership on every combat mob: `SetNetworkOwner(nil)` after `CanSetNetworkOwnership()` [Vault].
- **Cap player-spawned mobs** (bait, summon items): for example 2 alive per player and a server-wide cap. The Megalodaunt Bait flood ("Sharko Rumbling") killed many players and caused heavy lag until the item was changed [Wiki].
- Ragdolls: cap concurrent NPC ragdolls (about 6), then use a knockdown clip ([[NPC Knockback Juggles and Ragdoll]]).

## Common mistakes

- **Mobs with no verb.** HP bags that only test damage output.
- **Armour on fodder.** New players learn to trade instead of parry.
- **No token pool.** Overlapping hits from several mobs that no parry can answer.
- **Leaked tokens.** A mob dies holding a token and the pool shrinks for the rest of the fight.
- **Duelists that read inputs** or react faster than the 0.16 s floor. Unbeatable bots teach nothing.
- **Variants told only by particles.** Invisible on low graphics.
- **Retired player movesets on mobs** (Blox Fruits raid mobs use old kits). Mobs teach moves PvP no longer has.
- **Uncapped player-spawned mobs.** One bait item can take a server down.
- **Exploders that execute downed players.** Deaths with no counterplay.

## Checklist

- [ ] Each mob names the verb it tests and its curriculum stage.
- [ ] Fodder: reactable startup (≥ 0.46 s), flinches, 3 to 6 hits to kill.
- [ ] Bruiser: block breaks in 2 heavy hits, one dodge-only move with a glyph, pattern bag with no repeats.
- [ ] Token pool on each target (2 melee, 1 heavy, 1 ranged), 0.35 s stagger, release on every exit path including death.
- [ ] Duelists run the practice-bot brain with honest perception, feint cap 1 in 4, openings after whiffs.
- [ ] Variants as data with a marker visible on the lowest graphics setting.
- [ ] Brains sleep beyond about 200 studs; models pooled; player-spawned mobs capped.
- [ ] Every mob move tested against a player client and a dummy ([[Training Dummies for Combat Testing]]).

## Sources

- Deepwoken Fandom wiki via the MediaWiki API, read 2026-11-05: Monsters, Enemies, Mudskipper, Megalodaunt, Thresher, Hollow Angel, Trial of One, Cathedral of the Interstice.
- Blox Fruits wiki: Raids (raid mob kits and HP), Enemies.
- Attack tokens [Secondhand]: [Enemy AI Tech Talk (itch.io devlog)](https://serfofcinder.itch.io/archetype-portal-to-hell/devlog/738495/enemy-ai-tech-talk) and [Attack token system: group combat that feels fair (StraySpark blog)](https://www.strayspark.studio/blog/attack-token-system-ue5-group-combat-that-feels-fair), both describing the Doom (2016) GDC talk and the The Last of Us Part II approach. The talks themselves were not read.
- LihFolk Vault V2: Spawn Director - Credit Budgets and Player-Count Scaling, Drop Tables Rarity and Pity Systems, Pathfinding, Physics Performance.
- Vault: [[NPC Knockback Juggles and Ragdoll]], [[PvP Practice Bots]], [[Bot Difficulty Without Cheating]], [[Boss Combat Design]], [[Boss Telegraphs and Fairness]].

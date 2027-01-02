---
tags: [combat, bosses, npc, multiplayer, scaling, aggro, threat, targeting, rewards, deepwoken, mmo, luau]
source_confidence: medium (Deepwoken HP and contribution rules from the wiki, read 2026-11-05; WoW threat rules from the Warcraft Wiki page, which is marked outdated; FFXIV terms from fight guides; scaling formula measured in one Roblox game via LihFolk; uptime maths is our worked example with assumed numbers; code UNTESTED)
updated: 2026-11-05
---
# Multiplayer Boss Scaling and Aggro

> [!tldr]
> - **Groups don't add damage linearly. They dilute the boss's attention.** A boss that attacks one player at a time lets everyone else hit freely. With assumed uptimes (50% solo, 90% for non-targets), a group of 4 does about **6.4× solo damage**, not 4×. Either scale HP super-linearly or, better, give the boss **attacks that threaten everyone** (per-player markers, room-wide moves, adds per player).
> - **Deepwoken's scaling is all over the place, and the wiki shows the effect.** Duke: 15,000 HP per player. Chaser: 25,000 + 2,500 per player. Ferryman: 30,000 + 22,500 per player, **plus** higher speed, damage and mantra potency per player, so the wiki recommends fighting him alone. Chaser pays an extra Knowledge for a solo kill. If your scaling makes groups worse, players will solo, which is fine only if that's the intent.
> - **Scale the things that keep a hit meaning the same thing:** HP (from a target time to kill), posture pool, adds per player, number of per-player attacks. **Don't scale** damage per hit, telegraph speed or punish windows with player count.
> - **Aggro without tanks.** MMO threat (WoW: 1 threat per damage, a challenger needs 110% in melee or 130% at range, taunts copy the top threat) assumes a tank role. We have none. Use **decayed recent damage + proximity + defensive credit (parries)**, the 110%/130% hysteresis, and a **forced rotation** after about 6 to 8 s on one target. Telegraph who is targeted.
> - **Stop group stun-locks.** Four players can keep a boss in hitstun forever. Give bosses a flinch budget, then armour; stagger immunity after a posture break; and shorter crowd-control on bosses (LihFolk measured 0.5 s freezes on bosses against 2 s on enemies).
> - **Contribution thresholds decide whether groups stay together.** Chaser's 35% damage requirement for Knowledge means at most **2 of 4 players** can qualify. Primadon's 20% lets everyone in an even group qualify. Keep thresholds low enough to exclude only AFK players.

Labels: **[Wiki]** Deepwoken Fandom wiki · **[WoW]** Warcraft Wiki · **[FFXIV]** fight guides · **[LihFolk]** LihFolk vault (measured) · **[Computed]** our arithmetic · **[Rule of thumb]** · **[Ours]**.

Related: [[Boss Combat Design]] · [[Boss Telegraphs and Fairness]] · [[Boss AI Architecture on Roblox]] · [[Deepwoken Bosses Breakdown]].

## 1. Why groups break bosses

### 1.1 Attention dilution [Computed, assumed uptimes]

Let solo DPS be `D`. A solo player spends much of the fight defending, so assume they deal damage 50% of the time. In a group, the targeted player still has 50% uptime, but the others have perhaps 90%.

| Players | Group damage rate | × solo | Linear HP would give | Fight length vs solo (linear HP) |
|---|---|---|---|---|
| 1 | 0.5 D | 1.0× | 1× HP | 100% |
| 2 | 0.5 D + 0.9 D = 1.4 D | 2.8× | 2× HP | 71% |
| 3 | 0.5 D + 1.8 D = 2.3 D | 4.6× | 3× HP | 65% |
| 4 | 0.5 D + 2.7 D = 3.2 D | 6.4× | 4× HP | 63% |

With linear HP, a 4-player fight lasts under two-thirds as long as solo, and it is *easier* per player, because three of them are rarely attacked. LihFolk's measured size bonus (HP × 1.00 / 1.12 / 1.24 / 1.36 for 1 to 4 players) points the same way: groups need more than linear HP. The deeper fix is to **raise group uptime pressure**, not only HP:

| Lever | Example | Effect |
|---|---|---|
| Per-player attacks | LihFolk's event boss spawned a ring under **each** player [LihFolk]; the Ferryman's Grand Volley fires at any player in the arena [Wiki] | Non-targets also defend |
| Room-wide moves | Chaser's Miasma Blast covers the whole area (jump to avoid) [Wiki] | Everyone defends at once |
| Adds per player | Duke teleports 3 servants per player during phase 2 [Wiki] | Work scales with headcount |
| Target rotation | Section 3 | Spreads defensive load |
| Cleaves | Wide melee arcs that punish stacking behind the target | Stops "three players hugging its back" |

### 1.2 What Deepwoken does

| Boss | HP scaling | Other scaling | Reward rule | Result per the wiki |
|---|---|---|---|---|
| Duke Erisia | 15,000 per player; shield 5,000 to 10,000 per player | 3 servants per player in phase 2 | Uncaps, Resonance progress | Linear and fair-ish; servants are health packs for everyone |
| Ferryman | 30,000 + 22,500 per player | Speed, damage and mantra potency all scale "greatly" with players present | Knowledge, chests | The wiki recommends fighting him **alone** |
| Chaser | 25,000 + 2,500 per player | n/a | Knowledge if you deal ≥ 35%; **+1 Knowledge for a solo kill** | Solo rewarded on purpose |
| Primadon | 40,000, fixed | Attack speed after Enrage | 1 Knowledge per kill for ≥ 20% damage (8,000) in groups | Group-friendly world-boss feel |
| Enforcer | 3,600 to 4,100 by variant, fixed | Deepwoken's PvE scaling by Power: the wiki estimates about 890 effective HP at Power 16 | Trial progress | "Skill check, not stat check" |

Takeaways:
- **Steep per-player scaling of speed and damage pushes players to solo.** The Ferryman wiki says so outright. If you want co-op, scale HP and add parallel threats, and leave the per-hit numbers alone.
- **A low per-player HP add** (Chaser: +10% per player) makes groups trivialise the fight. Deepwoken compensates with a solo reward. Choose deliberately.
- **Per-player adds (Duke)** are the cleanest scaling in the set: more players, more work, and the same read for each.

## 2. Scaling knobs [Ours, with LihFolk numbers where noted]

| Knob | Scale with players? | How | Why |
|---|---|---|---|
| HP | **Yes**, from target time to kill | `HP = groupDamageRate × TTK`, where groupDamageRate comes from real gear, or a size bonus on top of linear | Fight length stays in band (60 to 120 s pop-up, 2 to 4 min region boss [LihFolk]) |
| Posture pool | **Yes, sub-linear** (about `√N`) | Parries from several players stack posture damage | Otherwise groups break posture every few seconds |
| Posture regen | Slightly up | n/a | Same reason |
| Adds | **Yes, per player** | Duke-style batches | Work scales with headcount |
| Per-player attacks | **Yes, by design** | One marker per player | Raises group uptime pressure |
| Damage per hit | **No** | Optionally a share of each player's own max HP [LihFolk] | A hit must mean the same thing at every group size and gear level |
| Telegraph speed | **No** | n/a | Fairness floors are absolute ([[Boss Telegraphs and Fairness]]) |
| Punish windows | **No** | n/a | Openings are a promise |
| Stagger duration | **Down** a little with players | e.g. 3 s solo → 2 s at 4 | More players fill the window faster |
| Crowd control on boss | Reduced always | 0.5 s freezes on bosses vs 2 s on enemies [LihFolk] | Stops lock-downs |

Join and leave rules [LihFolk]:
- **Lock the group at the barrier.** Duke teleports everyone in once the first player starts the barrier [Wiki]. The Ferryman's ritual teleports everyone in the circle, but not players who are combat-tagged [Wiki].
- If you rescale on join, **keep the HP fraction**; never heal the boss above its current fraction.
- **Never lower HP when someone leaves.** Optionally lower outgoing damage a little so a 4-player fight that becomes solo stays survivable.
- **Instance the arena per group** when you can. It removes most late-join problems.

## 3. Aggro and target selection

### 3.1 What MMOs do

| System | Rule | Source |
|---|---|---|
| Threat table | Each NPC keeps a per-unit table; the top unit is usually its target | [WoW] |
| Threat sources | 1 threat per 1 damage; healing gives 1 threat per 2 effective healing, split among enemies that observed it | [WoW] |
| Pull hysteresis | A challenger must exceed **110%** of the current target's threat in melee range, **130%** outside it | [WoW] |
| Tank modifier | Tank stances multiply threat (5× after a 2011 hotfix) | [WoW] |
| Taunt | Sets your threat equal to the current top | [WoW] |
| Threat drops | Feign Death, Vanish and similar wipe or reduce threat | [WoW] |
| Tank buster | A big hit on the current aggro holder | [FFXIV] |
| Raidwide, stack, spread | Whole-party damage; stack markers share damage; spread markers keep players apart | [FFXIV] |

The Warcraft Wiki page is flagged as outdated, so treat the numbers as the classic model, not current WoW.

### 3.2 Why it doesn't drop into your game

- There's **no tank role**. Every player is a duellist with parry, block and dodge. A pure damage table targets the best damage dealer forever. That player never gets to deal damage, and the rest never get to practise defending.
- **Nearest-target** logic punishes melee and rewards hiding [LihFolk].
- Deepwoken leans on simple rules. Duke's Aero Spear goes to whoever he's provoked or aggroed on [Wiki]. The Enforcer pulls the nearest player, or one who runs too far away [Wiki]. Primadon picks moves by where the target stands (in front vs at its legs, above vs below its waist) [Wiki]. Duke's servants are split evenly among the fighters [Wiki].

### 3.3 Our threat model [Ours]

`score(p) = decayedDamage(p) + parryCredit(p) + proximityBonus(p) + baseline`

| Term | Rule |
|---|---|
| `decayedDamage` | Damage dealt to the boss, halving every 6 s, so threat reflects *recent* play |
| `parryCredit` | A flat amount per successful parry or block against the boss. Defending well draws attention, which is what a duelling game should reward |
| `proximityBonus` | Up to +X for being within melee range, falling to 0 at about 40 studs. Keeps the boss facing the people fighting it |
| `baseline` | Small, so players with zero threat still get picked when nobody else is valid |
| Hysteresis | A challenger needs > 110% of the current target's score in melee range, > 130% outside it (the WoW rule) |
| Forced rotation | After **6 to 8 s** on one target, the current target's score is halved for comparisons. Every player gets tested; no one is stuck defending forever |
| Anti-kite | A player beyond the arena's melee band for more than N seconds marks the boss's pull or gap-closer as valid next (Enforcer Space Pull) |
| Validity | Alive, not knocked, inside the arena ([[Boss AI Architecture on Roblox]] section 4) |

**Telegraph the target**:
- The boss turns its head and shoulders to the new target before the wind-up.
- The targeted player gets the full glyph and a screen-edge pulse; others see a smaller glyph over the boss. Deepwoken gives the Clutching Shadow target a red glow ([[Deepwoken Mantra VFX Language]]), and Sekiro shows its kanji over the player [Fextralife].
- Add a lock-on reticle on the target, visible to everyone, for per-target heavy attacks (the "tank buster" read).

### 3.4 Sketch (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/Boss/Threat.luau  (UNTESTED sketch: not run or type-checked)
local Workspace = game:GetService("Workspace")

export type Entry = { value: number, at: number }
export type Table = {
	entries: { [Player]: Entry },
	current: Player?,
	focusSince: number,
	halfLife: number,     -- s for decayed threat to halve
	maxFocus: number,     -- s on one target before forced rotation
	meleeRange: number,   -- studs; hysteresis 1.1 inside, 1.3 outside
	proxBonus: number,    -- max proximity bonus
	proxFalloff: number,  -- studs where the bonus reaches 0
	baseline: number,
}

local Threat = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

function Threat.new(): Table
	return {
		entries = {}, current = nil, focusSince = 0,
		halfLife = 6, maxFocus = 7, meleeRange = 12,
		proxBonus = 40, proxFalloff = 40, baseline = 1,
	}
end

local function decayed(tbl: Table, e: Entry, t: number): number
	return e.value * 0.5 ^ ((t - e.at) / tbl.halfLife)
end

local function add(tbl: Table, p: Player, amount: number)
	local t = now()
	local e = tbl.entries[p]
	if e then
		e.value = decayed(tbl, e, t) + amount
		e.at = t
	else
		tbl.entries[p] = { value = amount, at = t }
	end
end

function Threat.addDamage(tbl: Table, p: Player, amount: number)
	add(tbl, p, amount)
end

function Threat.addParry(tbl: Table, p: Player)
	add(tbl, p, 25) -- defensive credit; tune against typical damage per hit
end

function Threat.remove(tbl: Table, p: Player)
	tbl.entries[p] = nil
	if tbl.current == p then
		tbl.current = nil
	end
end

-- positionOf returns nil for players who are not valid targets (dead, knocked, outside the arena).
function Threat.pick(tbl: Table, positionOf: (Player) -> Vector3?, from: Vector3): Player?
	local t = now()
	local scores: { [Player]: number } = {}
	local dists: { [Player]: number } = {}
	for p, e in tbl.entries do
		local pos = positionOf(p)
		if pos then
			local d = (pos - from).Magnitude
			local prox = tbl.proxBonus * math.clamp(1 - d / tbl.proxFalloff, 0, 1)
			scores[p] = decayed(tbl, e, t) + prox + tbl.baseline
			dists[p] = d
		end
	end

	local best: Player? = nil
	local bestScore = -math.huge
	for p, s in scores do
		if s > bestScore then
			best, bestScore = p, s
		end
	end
	if not best then
		tbl.current = nil
		return nil
	end

	local cur = tbl.current
	local curScore = if cur then scores[cur] else nil
	if cur and curScore then
		if t - tbl.focusSince >= tbl.maxFocus then
			curScore *= 0.5 -- forced rotation
		end
		local need = if (dists[best] or math.huge) <= tbl.meleeRange then 1.1 else 1.3
		if best == cur or bestScore <= curScore * need then
			return cur
		end
	end
	tbl.current = best
	tbl.focusSince = t
	return best
end

return Threat
```

Register players as they enter the arena with `Threat.addDamage(tbl, p, 0)` and call `Threat.remove` on leave or `Players.PlayerRemoving`. Note that a single-player fight never triggers forced rotation, because there is no challenger.

## 4. Stun-locks, posture and group defence

| Problem | Example | Fix |
|---|---|---|
| Group keeps the boss in hitstun | Hitting the Ferryman during Lightning Strike cancels its damage, and the wiki notes that some heavy weapons can't stun him often enough solo [Wiki]. A group with fast weapons can | **Flinch budget**: at most N flinches per 4 s window, then hyperarmour until the window rolls over. Or the Enforcer model: permanent hyperarmour, posture as the only way in |
| Group breaks posture constantly | Four players parrying the same string | Posture pool about `√N`; stagger immunity for a few seconds after a break; posture resets to ~50% |
| Group parries trivialise "earned openings" | The Ferryman grants an extra opening after several parries, and the wiki notes that **multiple players parrying at once** counts [Wiki] | Count parries per player, or require them from the targeted player |
| Crowd control lock | Freezes, stuns and pulls chained across four kits | Boss CC duration scaled down (LihFolk measured 0.5 s vs 2 s); diminishing returns per status ([[Status Effects]]); bosses immune to move-disabling statuses (Deepwoken "Resilience" [Wiki]) |
| Ultimates and grabs on the boss | Pull ultimates dragging the boss around | Bosses take a heavy recoil instead of being pulled [LihFolk]; command grabs fail on bosses or play a boss-specific reaction ([[Grab System Architecture]]) |
| Knock and carry on the boss | Players carrying a downed boss away | Duke's "Hefty Stature" drops him instantly if carried, and hitting him while knocked doesn't reset his knock timer [Wiki] ([[Carry Grip and Execute]]) |

## 5. Rewards that keep groups together

| Rule | Example | Lesson |
|---|---|---|
| Contribution threshold | Primadon: ≥ 20% damage for Knowledge in groups. Chaser: ≥ 35% [Wiki] | **[Computed]** At 35%, at most `floor(100 / 35) = 2` of 4 players can qualify, even with perfectly even damage (25% each, nobody qualifies). At 20%, an even 4-player group all qualify (25% > 20%), but a 5th or 6th player can push everyone under |
| Solo bonus | Chaser: +1 Knowledge solo [Wiki] | Fine if solo is the intended path; it does push players away from groups |
| Per-player drops | LihFolk: per-player rolls, never shared loot one player can take | No loot fights |
| Knocked-out players | LihFolk: 60% of the win reward if knocked before the win | The first player to fall doesn't leave |
| Cooldown | Primadon has a 3-minute respawn cooldown, account-wide for the summoner and anyone who hit it [Wiki]; LihFolk event: 25 min | Stops farming one boss |
| Defensive credit | [Ours] Contribution = damage + posture damage + parries landed on the boss, each normalised | Players who tank by parrying count |

Our default [Ours]: contribution = a normalised mix of damage, posture damage and successful defences. The threshold is **10%**, or presence in the arena for 50% of the fight, whichever comes first. It exists to exclude AFK players, not to rank anyone.

## Common mistakes

- **Linear HP** with a boss that attacks one player at a time. Groups shred it, because attention dilutes.
- **Scaling damage per hit or attack speed with headcount.** Groups get punished, and the wiki ends up telling players to solo (Ferryman).
- **Damage-only threat.** The top damage dealer is stuck defending forever; everyone else never gets tested.
- **Nearest-target logic**, which rewards ranged players and anyone hiding behind a teammate.
- **Silent target switches**: a heavy attack on a player who didn't know they were targeted.
- **No flinch budget or stagger immunity.** Four players stun-lock the boss.
- **Group parries counted toward solo-tuned "earned openings".**
- **Contribution thresholds above 100 / groupSize**, which shut out most of an even group.
- **Lowering HP when a player leaves**, or healing the boss above its fraction when someone joins.

## Checklist

- [ ] TTK target set; HP derived from real group damage, with super-linear or size-bonus scaling.
- [ ] At least two attacks that threaten non-targets (per-player markers, room-wide, cleaves) per phase.
- [ ] Adds scale per player; posture pool scales about `√N`; per-hit damage, telegraphs and openings don't scale.
- [ ] Threat = decayed damage + parry credit + proximity + baseline, 110%/130% hysteresis, forced rotation at 6 to 8 s, anti-kite trigger.
- [ ] Target switches telegraphed (turn, glyph on the target, reticle for per-target heavies).
- [ ] Flinch budget, stagger immunity, reduced CC, no pulls or grabs on bosses.
- [ ] Earned openings count the targeted player's parries only.
- [ ] Contribution threshold ≤ 10% (or presence); per-player drops; knocked-out players rewarded; cooldown.
- [ ] Join and leave rules: group locked at the barrier, HP fraction kept, no HP drop on leave.
- [ ] Bot runs at 1, 2 and 4 players logging TTK and damage taken per player ([[Training Dummies for Combat Testing]]).

## Sources

- Deepwoken Fandom wiki through the MediaWiki API, read 2026-11-05: Duke Erisia, Ferryman, Chaser, Primadon, Enforcer, Bosses.
- [Warcraft Wiki: Threat](https://warcraft.wiki.gg/wiki/Threat) (page marked outdated): threat per damage and healing, 110%/130% rule, tank multipliers, taunts, threat drops.
- FFXIV raid terms (tank buster, raidwide, stack, spread) from fight guides: [Icy Veins M2 Savage guide](https://www.icy-veins.com/ffxiv/aac-cruiserweight-m2-savage-raid-guide), [Console Games Wiki O4S](https://ffxiv.consolegameswiki.com/wiki/O4S), [Materia Raiding beginner guide](https://materiaraiding.pages.dev/resources/beginnersguide).
- [Sekiro wiki (Fextralife): Perilous Attacks](https://sekiroshadowsdietwice.wiki.fextralife.com/Perilous+Attacks) (kanji over the player).
- LihFolk Vault V2: Boss Fight Design Patterns (TTK health formula and size bonus, per-player attacks, late-join rules, rewards, CC on bosses), NPC AI and Behaviour.
- Vault: [[Status Effects]], [[Carry Grip and Execute]], [[Grab System Architecture]], [[Deepwoken Mantra VFX Language]].

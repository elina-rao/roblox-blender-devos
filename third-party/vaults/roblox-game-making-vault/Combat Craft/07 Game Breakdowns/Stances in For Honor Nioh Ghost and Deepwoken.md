---
tags: [breakdown, stance, for-honor, nioh, ghost-of-tsushima, deepwoken, absolver, type-soul, sekiro, elden-ring, comparison]
source_confidence: medium (all game facts from Fandom wikis via the MediaWiki API and Fextralife, read 2026-11-05, plus one PlayStation Blog dev post; Absolver deck details from search-result snippets only; community wikis are patch-dependent; no footage watched)
updated: 2026-11-05
---
# Stances in For Honor Nioh Ghost and Deepwoken

> [!tldr]
> - **For Honor** has two layers. The **guard** (left/right/top) is a reading game: you block by matching the attack's side, parry by matching plus heavy **300–100 ms** before impact, and feints happen up to **400 ms** before impact. **Hero stances** are separate: Step Back, Full Block, Augmented and Anticipation, each trading offence for defence.
> - **Nioh**: high, mid and low change the moveset *and* the numbers. High hits hardest and burns Ki (one roll, 21 Ki). Mid is balanced and holds the parry skills (two dodges, 14 Ki). Low is fast and cheap (unlimited side-steps, 7 Ki). Skills are stance-gated.
> - **Ghost of Tsushima**: four stances, each strong against one enemy type (Stone vs swordsmen, Water vs shieldmen, Wind vs spearmen, Moon vs brutes). **Only the heavy chain and held heavy change**. Switching slows time. This works because PvE enemy types are fixed and readable.
> - **Deepwoken**: a modest 1H/2H swap (Y). 2H = **+10% posture**, no offhand. Heavy weapons are locked to 2H until **40 HVY**. Swing speed doesn't change. Fists swap **styles** instead (8 s cooldown), and each style changes animations and the critical.
> - **Also:** Absolver (4 orientation stances; attacks end in stances, so the deck is a graph), Type Soul (shikai/bankai as a moveset swap with heavy gates), Sekiro (one Combat Art slot), Elden Ring (socketed Ashes of War; stance skills like Unsheathe).
> - **Take:** Ghost's "only heavies change", Nioh's honest trade-offs, Deepwoken's small numbers and cooldown, For Honor's stance *types*, Absolver's enders. **Leave:** For Honor's directional guard on fast attacks at Roblox ping, and Ghost's stance-vs-type matching in PvP.

Labels: **[Wiki]** · **[Dev]** · **[Snippet]** · **[Opinion]** our reading.

## 1. For Honor [Wiki]

### The guard (Art of Battle)
- **No block button.** In Guard Mode you hold your weapon left, right or top with the right stick (or mouse). A triangle HUD shows your guard, and a **red flash** shows the side an enemy is striking from.
- **Block** = guard on the attack's side. A successful block briefly gives an all-around block for external attackers. Lights **bounce off** a non-exhausted blocker (superior block, no chip); heavies don't bounce.
- **Parry** = match the guard and press heavy **300 to 100 ms before** the hit lands. It works even on unblockables. Parried lights stagger more than parried heavies.
- **Feints** cancel heavies (not lights) up to **400 ms** before impact, with a small white flash from the hands. **Soft feints** turn a heavy into another move (most commonly a guard break) and have no white flash.
- **Guard break** = 400 ms (feint and quick guard breaks 300 ms), counterable in a 300 ms window. **Dodge** i-frames at 166–300 ms on side and back dodges.
- **Reading by pose:** the wiki says expert players read the enemy's *stance and weapon position* to predict the next move, and can block externals by reading the attacker's stance instead of their position.

### Hero stances
| Type | What it does | Example | Trade |
|---|---|---|---|
| Step Back | Dodge-like i-frames at entry, then a separate attack set | Nobushi Hidden Stance | Can't block, parry or counter guard break while in it |
| Full Block | Blocks all directions with superior block; counters on block | Conqueror (mobile), Black Prior, Warlord, Kyoshin, Khatun | Little offence outside counters |
| Augmented | Changes the combo set, entered mostly from chains; **weapon glows magenta** | Highlander Attack Form (unblockables, unique guard breaks, **no block/parry**; 12 stamina to cancel), Shaolin Qi Stance | Defence lost while augmented |
| Anticipation | Hold to wait, release to attack | Conqueror charged heavy, Valkyrie (full block while holding), Orochi and Shaman chase tools | Predictable release; feint out if disrupted |

**Lesson:** For Honor's stances are not "matchups". Each stance changes *what you can do* and pays for it in defence. That's the model we want. The guard, by contrast, is a pure reaction-and-read game whose timing (100 ms parry floor) assumes a low-latency peer setup.

## 2. Nioh [Wiki]

| Stance | Character | Dodge rule | Notes |
|---|---|---|---|
| High | Aggressive; more damage; heavy Ki use | One roll, 21 Ki | Exclusive skills ("High stance only": spear Piercing Rain, Windmill) |
| Mid | Balanced; supports parries | Two dodges in a row, 14 Ki | Only stance that regains Ki while blocking on the move |
| Low | Fast, short-range, cheap | Unlimited side-dodges, 7 Ki each | Built for nimble enemies |
| Sheathed | Works like mid | | |

- Switching (R1 + face button) changes weapon **orientation** and the moveset. Each of the 7 melee weapon types has fast and heavy sequences per stance. The HUD shows the current stance bottom right.
- **Stance change as a combat skill:** some skills fire when you change stance during a **Ki Pulse** (spear: switching in high stance during a Ki Pulse knocks the enemy back). A late Mystic Art (Fluidity) lets the spear stance change come from any stance and combo into any stance.
- **Lesson:** honest, legible trade-offs (damage vs stamina vs mobility) and stance changes woven into the resource rhythm. The high/mid/low *names* double as silhouette guidance for animators.

## 3. Ghost of Tsushima [Wiki], [Dev]

| Stance | Strong vs | Heavy chain (△△△) | Held heavy |
|---|---|---|---|
| Stone | Swordsmen | Swordbreaker: two down cuts, a strong rising strike | Piercing Strike thrust |
| Water | Shieldmen | Shieldbreaker: two slow rising cuts, a firm down cut | Flurry Strike (multi-hit) |
| Wind | Spearmen | Spearbreaker: two leaping cuts and a staggering kick | Typhoon Kick |
| Moon | Brutes | Two kicks then a strong strike | Spinning Strike (unstoppable, hits all around) |
| Ghost | Special | Earned by 7 kills without taking damage (or a stealth kill on a leader); instant kills on up to three foes | |

- **Only heavies change.** The light chain and other tools are shared. Held heavies can be delayed up to **2.5 s** before Jin attacks on his own.
- Heavies **interrupt** the enemies the stance is strong against and do extra stagger to them. Upgrades add more stagger against that type, and Wind can **auto-parry spear attacks** during its attacks.
- **Switching** (hold R2 + face button) slows time in combat so the player can pick.
- Developers' intent (PlayStation Blog): each stance works especially well against a subset of enemy types, rewarding the right attack at the right moment. Stone is Jin's ancestral duelling style; Water was invented because old techniques failed against shieldmen.
- **Lesson:** "only heavies change" is the cheapest stance system that still feels big. The matching game works in PvE because a shieldman never stops being a shieldman. In PvP the opponent can change, so matching becomes guessing.

## 4. Deepwoken [Wiki]

| Mode | Rule |
|---|---|
| One-Handed | Can use an offhand (shield, pistol, side dagger) |
| Two-Handed | **+10% posture damage** on M1s and criticals; no offhand (shield goes on your back) |
| Dual Wield | Counts as one-handed for posture (no 2H bonus) and blocks offhands like 2H |
| Locks | Light weapons locked 1H. Bows, rifles and a few medium weapons can't swap. Heavy weapons locked 2H until **40 HVY** |
| Speed | Stance does **not** change swing speed, except two named weapons |
| Forms | Ignition Deepcrusher becomes a club (2H) or sword (1H) with different stats |
| Fists | Y swaps **fighting style** (Way of Navae, Legion Kata, Imperium Kata, Fang and Coil, ...), **8 s cooldown**; each style changes animations and the critical |

- Crits are per weapon and per fist style; heavy crits usually give hyperarmor, guard break on block and knockdown ([[Weapon Arts and Criticals]]).
- **Lesson:** a stance can be almost pure numbers and loadout (posture vs an offhand) and still matter. Fist styles show the "cooldown-gated moveset swap" version. Both are cheap to animate compared with Nioh.

## 5. Others in brief

| Game | Stance model | Notable rule |
|---|---|---|
| Absolver [Snippet, Wiki] | 4 stances by orientation to the enemy; each holds a sequence of up to 3 attacks + 1 alternate; attacks may end in a different stance and some can only start from certain stances | The combat deck is a **graph**. Ending a string in a new stance is the switch |
| Type Soul [Wiki] | Shikai (J to summon, Z/X/C moves, some shikai are their own weapon with their own M1s and crit), bankai (T/G release moves, 30 min cooldown after activation) | Transformations as moveset swaps with heavy progression gates |
| Sekiro [Wiki] | No stances; one equipped Combat Art (guard + attack) | Ichimonji restores your own posture on its step-in; Mortal Draw costs 3 Spirit Emblems per slash |
| Elden Ring [Wiki] | Socketed skills; "stance" skills such as Unsheathe | Unsheathe: stance costs no stamina but slows stamina regen and movement; light follow-up 190% AP, heavy 245% AP; parryable |
| JJS (vault) | Mahito swaps blade / fist / club modes | The weapon triangle inside one character ([[Weapon Classes Overview]]) |

## 6. Side by side

| | For Honor (hero stances) | Nioh | Ghost | Deepwoken | Absolver |
|---|---|---|---|---|---|
| What changes | Move set + defence | Moveset + numbers + dodge | Heavies only | Numbers + offhand (styles: moveset) | Which attacks follow |
| Switch cost | Stamina / exposure | Ki rhythm | None (time slows) | Small (styles: 8 s cd) | Commitment by ender |
| Mind game | What I can do now | Risk profile | Match enemy type | Posture vs utility | Where the string goes |
| PvP fit for us | **High** (types) | **High** (trade-offs) | Low (matching) | **High** (cheap) | Medium (animation cost) |

## 7. Take / leave for a Deepwoken-style R6 anime PvP game

| Take | Why |
|---|---|
| Ghost's "only heavies and crits change" | Cheapest stance system that still reads as big ([[Animating Stances and Transitions on R6]]) |
| Nioh's explicit trade-offs and high/mid/low silhouettes | Legible risk profiles; readable from behind |
| For Honor's stance *types* (full block, augmented, step back, anticipation) | Each is a different question, not a matchup |
| For Honor augmented glow | Cheap readability layer |
| Deepwoken's small numbers (+10%) and cooldown-gated style swap | Stance matters without dominating |
| Absolver's enders | Free switches that reward planning |
| Type Soul transformations as moveset keys | One data path for stances and shikai/awakening ([[Stance Systems Design]]) |

| Leave | Why |
|---|---|
| For Honor's directional guard on lights | 100–300 ms windows don't survive 100–250 ms Roblox ping ([[Ping and Parry Fairness]]) |
| Ghost's stance-vs-type bonus in PvP | Becomes rock-paper-scissors guessing |
| Ghost's time slow | Can't pause a multiplayer server |
| Nioh's full per-stance movesets for every weapon | Animation cost × 3 per weapon |
| Bankai-style 30-minute cooldowns tied to grinding | Power from time played, not skill ([[Progression vs Skill in PvP]]) |

## Common mistakes (when copying these games)
- Copying For Honor's guard directions without its low-latency timing assumptions.
- Copying Ghost's enemy-type bonuses into PvP.
- Copying Nioh's full movesets per stance for every weapon on a small team.
- Treating Deepwoken's 2H bonus as a moveset change. It's a numbers trade.
- Forgetting that every game above makes the current stance visible.

## Checklist
- [ ] Our stance model named (plan, flow, or answer) per weapon.
- [ ] Changes limited to heavies, crits and 1–2 skills.
- [ ] Every stance pays on a visible axis.
- [ ] No stance-vs-stance bonuses.
- [ ] Stance visible by pose, tint and HUD.
- [ ] Transformations use the stance data path.

## Sources
- For Honor wiki: Art of Battle https://forhonor.fandom.com/wiki/Art_of_Battle · Stance https://forhonor.fandom.com/wiki/Stance · Feint https://forhonor.fandom.com/wiki/Feint · Guard Break https://forhonor.fandom.com/wiki/Guard_Break
- Nioh wiki: Combat https://nioh.fandom.com/wiki/Combat · spear skills page https://nioh.fandom.com/wiki/Stance
- Ghost of Tsushima wiki: Stances https://ghostoftsushima.fandom.com/wiki/Stances · Stone Stance https://ghostoftsushima.fandom.com/wiki/Stone_Stance
- PlayStation Blog, "Ghost of Tsushima: Mastering the Katana" (2020-06-23): https://blog.playstation.com/2020/06/23/ghost-of-tsushima-mastering-the-katana/
- Deepwoken wiki: Weapons https://deepwoken.fandom.com/wiki/Weapons · Fists https://deepwoken.fandom.com/wiki/Fists
- Absolver wiki: Combat Deck https://absolver.fandom.com/wiki/Combat_Deck · Combat Style https://absolver.fandom.com/wiki/Combat_Style · guide summaries via web search (PCGamesN, GameSkinny, Twinfinite; snippets only)
- Type Soul wiki: Shikai https://type-soul.fandom.com/wiki/Shikai · Bankai https://type-soul.fandom.com/wiki/Bankai · Weapons https://type-soul.fandom.com/wiki/Weapons
- Sekiro wiki: Ichimonji https://sekiro.fandom.com/wiki/Ichimonji · Mortal Draw https://sekiro.fandom.com/wiki/Mortal_Draw
- Elden Ring wiki: Skill: Unsheathe https://eldenring.fandom.com/wiki/Skill:_Unsheathe · Ashes of War https://eldenring.fandom.com/wiki/Ashes_of_War

Related: [[Stance Systems Design]] · [[Weapon Arts and Criticals]] · [[Animating Stances and Transitions on R6]] · [[Deepwoken Combat Breakdown]] · [[Type Soul Combat Breakdown]] · [[Armor in Souls For Honor SF6 and Roblox Games]] · [[Game Breakdowns MOC]]

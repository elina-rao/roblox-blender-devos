---
tags: [breakdown, deepwoken, progression, builds, attributes, talents, oaths, permadeath, wipe, respec, pvp-balance, roblox]
source_confidence: medium (Deepwoken Fandom wiki pages read through api.php?action=parse on 2026-11-05: Power, Attributes, Character Stats, Traits, Weapons, Mantras, Talents, Oaths, Death, Fragments of Self, Echoes, Shrine of Order, Shrine of Ego, Resonance, Chime of Conflict; the wiki is community-edited and some pages flag themselves as in progress; design reads are ours)
updated: 2026-11-05
---
# Deepwoken Builds and Progression

> [!tldr]
> - A Deepwoken character goes from **Power 1 to 20**. Each Power is **15 investment points**, for **330 points** at Power 20 (300 from levels, 15 at creation, 10 from attunement, 5 from aspect). Attributes **soft cap at 75** and reach **100** only after an "unbound" quest. That budget is the core balance tool: a max character still has to choose.
> - Raw numbers grow slowly. HP is **224 at Power 1 and 300 at Power 20** (+4 per Power). Fortitude gives **0.5 HP per point to 50, then 0.25** (37.5 HP at 100). Weapon damage scales **linearly** with investment (`0.75 × Σ stat × scaling ÷ 1000`), plus up to **+39% scaling from 6 Proficiency**. PEN caps at **50%**. Power is mostly **breadth**: talents (up to **76**), 6+ mantra slots, an **oath** (one at a time, 17 listed), traits (**12 points, max 6 each**) and a resonance.
> - Respec is deliberately limited: **Shrine of Ego** removes points at **1 Knowledge each** (refunded) and won't drop you below a held talent's requirement. **Shrine of Order** averages your stats **once per character** for 10 Knowledge (Power 8+, no oath, **≤ 25 points lost per stat**). It's widely used to grab expensive talents and then spread points, which the wiki itself describes as effectively more points than intended.
> - Permadeath: **two lives**. The first death stains your health bar (a Power-up cleans it); dying stained sends you to the **Depths**, and dying there **wipes the character**. A void-jump escape exists if your HP is above a threshold that rises **in PvP at Power 16+ (50% → 75% at Power 20)**.
> - Wipes pay into **Echoes**, an account currency (max **140** per wipe, **427** with all 13 modifiers). Echo upgrades are mostly **PvE and quality of life** (mob damage and armour up to 8%, hunger, carry load, resonance odds) plus passing down **2–6 items**. **Account progress doesn't add PvP stats.** That's the lesson to copy.
> - PvP balance levers: **Chime of Conflict** arenas match within **±5 Power** and disable resonances in 1v1; the open world has **no** level matching, only gating (Voidwalker bounty hunters can't target players below Power 5).

Labels: **[Wiki]** (Deepwoken Fandom, 2026-11-05) · **[Derived]** our arithmetic · **[Read]** our design read.

## 1. The progression stack [Wiki]

| Layer | How you get it | Size | PvP effect |
|---|---|---|---|
| Power 1–20 | EXP from kills, exploration, quests; points need both general EXP and attribute EXP from training gear | 15 points per Power; +4 HP per Power; full heal and a card hand on Power-up | Small direct stats; unlocks everything else |
| Attributes | Training gear per stat (Dumbbell, Training Vest, Ankle Weights…) | 330 points total; 75 soft cap, 100 unbound | Requirements for weapons, talents, mantras |
| Body / Mind | Highest stat in the group counts | — | Talent and weapon requirements on BDY/MND broaden builds |
| Talents | A hand of cards on each Power-up (common, rare, advanced), plus quests and draws | Up to 76 total (47 from hands) | Most of a build's identity; many are numbers, many add behaviour |
| Mantras | Cards and NPCs; 3 Combat, 1 Mobility, 1 Support, 1 Wildcard slots to start | Damage `Base × (1 + Scaling ÷ 1000 × Investment × (1 + 0.075 × Songchant))`; most attuned mantras 2.75 scaling, attunement-less 1.65 | Abilities ([[Kit Structures in TSB JJS and Deepwoken]]) |
| Oaths | Stat requirements plus a quest (e.g. 40 WLL; 20 FIR + 20 LTN + 20 FTD) | One at a time; 17 listed incl. Oathless | Unique talents and mantras; Oath damage is resisted only by Oathless and general modifiers |
| Traits | 1 point at most even Powers | 12 points, max 6 per trait | Vitality +10 HP each; Erudition +25 Ether, +5 Tempo; Proficiency +6.5% weapon scaling and +2.5% PEN; Songchant +7.5% mantra scaling and +2.5% PEN |
| Gear | Weapons (0–3 quality stars: +2% damage, +5% PEN or +4% weight per star), equipment, outfits, enchants | Resist formula: equipment adds, outfit and talents multiply | Armour and resists; under-requirement weapons lose up to 25% damage |
| Resonance ("bell") | Account-wide progress, random rolls | Random points across attributes; rerolls add a flaw | Can be decisive; disabled in Chime 1v1 |

### What a Power-20 gap actually is [Derived]

- Weapon with one scaling of 5: 60 → 80 investment changes damage from ×1.225 to ×1.30 (+6%). The Crypt Blade (base 22, HVY 4 / SDW 9) at its 40 HVY / 75 SDW requirements deals ×1.63 base, ×1.98 at 100/100.
- HP: P15 ≈ 280 + Vitality, P20 = 300 + Vitality. With 3 vs 6 Vitality: 310 vs 360 (+16%).
- That's a raw power ratio of about **E ≈ 1.28** across the Chime's ±5 band before talents and gear ([[Progression vs Skill in PvP]]). In game, the larger difference is the extra talent hands and mantra levels. Not measured.

## 2. Respec and build editing [Wiki]

| Tool | Effect | Cost | Limits |
|---|---|---|---|
| Shrine of Ego | Remove 1 attribute point (refund + 1 free training point); reallocate trait points | 1 Knowledge per point | Can't drop below a held talent's requirement; aspect points locked unless the Multifaceted Echo unlock |
| Shrine of Order | Average all invested stats | 10 Knowledge, once per character | Power 8+, no oath (Oathless OK); core and weapon stats lose ≤ 25 points; attunements can lose any amount; talents may weaken below requirements; mantra levels downgrade |
| Oathbreaking (Yun'Shul) | Remove your oath | Story cost; some oaths can't be re-taken (e.g. Arcwarder) | Weapons below requirements are removed |
| Oath skip | Skip an oath's progression next time | 10 Knowledge, account-wide after completing it once | Some oaths excluded |
| Resonance reroll | New random resonance | Adds the Tarnished flaw (1 s startup + debuff) until removed | — |

[Read] Respec in Deepwoken is a **resource sink and a skill expression**, not a balance-following tool. Because characters die, the real respec is a **new character**. That only works in a wipe game; a persistent-character game needs cheaper respecs ([[Build Meta Management and Telemetry]]).

## 3. Lives, wipes and meta-progression [Wiki]

1. **First death**: drop about half your notes and unequipped items (Soulbound items stay); the health bar is **stained**.
2. **Unstain** by Powering up (investing points). The wiki warns new players not to spend points just to unstain.
3. **Second death while stained**: you **drown** and go to the First Layer of the Depths. Voidzones and the Voidsea drown you regardless, with 2× EXP as compensation.
4. **Death in the Depths wipes the character** (Fragments of Self). Jumping into the void with HP **above the void threshold** sends you to the Second Layer instead. The threshold is 50% of max HP, rising to **75% at Power 20 if you're in PvP at Power 16+**, and drops 5% per player you're fighting (minimum 40%).
5. **Escaping** the Depths restores your lives.
6. **On wipe**: pass down 2 items (up to 6 with upgrades; a legendary or enchanted item costs 40 Echoes), and earn Echoes from **Echo Triumphs** (one-off achievements). Ranks E–S, plus W for S rank with every modifier.
7. **Modifiers** raise Echo gain (13 modifiers, up to 3.1×), e.g. Hollow (every overworld death goes to the Depths, +10%), Fragile Heart (double mob damage, +50%), Destined (random cards, +20%).
8. A **1,000 Robux** shrine in Fragments of Self returns you to the surface, once per character, Power 2+. [Read] That's a paid way out of permadeath. Weigh it against Roblox paid-power and fairness expectations before copying.

[Read] Why the wipe loop works for PvP balance:
- **Power creep resets per character.** Everyone restarts; account progress is mostly PvE and convenience.
- **Stakes make skill matter**: losing a fight costs a life, so players learn to parry instead of trading.
- **Gank risk is high**: the wiki advises logging off before being hit and staying with friends. Combat tags punish leaving. That frustration is the price.

## 4. PvP balance levers Deepwoken uses [Wiki]

| Lever | Detail |
|---|---|
| Budget | 330 points, 75 soft cap per attribute, 12 trait points, PEN cap 50% |
| Diminishing returns | Fortitude HP halves past 50; posture-damage multiplier soft 1.5x, hard 1.75x ([[Deepwoken Mechanics Reference]]) |
| Requirement penalty | Weapons below their stat requirements deal less damage: `Damage × (1 − 0.25 × m ÷ r)` as the wiki writes it (m = your stat, r = the requirement; the wiki's own formula, see the gap below) |
| Arena banding | Chime of Conflict: ±5 Power, one round, shrinking death circle (whole arena after about 4 minutes), resonances off in 1v1 |
| Account rank | Chime rating starts at 800, account-wide; titles by rating, apex by position ([[Ranked in Roblox Combat Games]]) |
| Gating | Chime from Power 5; Voidwalkers can't hunt players below Power 5 or players without a Power-15 character |
| PvE-only account power | Echo upgrades buff mob damage and armour, not player damage |

## 5. Take / leave for your game

| Take | Leave |
|---|---|
| A point budget with per-stat soft caps | Raw stats in the open world with no band or compression |
| Power as breadth (talent cards, oath kits) over big numbers | Random resonances with large PvP impact |
| Linear scaling inside a budget; DR only on defensive stats | A respec that lets you exceed the budget (Shrine of Order exploit) |
| Account progress that only touches PvE and convenience | Paying Robux to escape permadeath |
| Arena banding plus disabling incomparable items | Banding as the only fairness tool in ranked ([[Normalised PvP Modes]]) |
| A visible stake (stained bar) before the real loss | Wipe-on-death for a duel-first game where losses are frequent |

## Common mistakes when copying

- Copying permadeath into a game where most deaths are PvP duels: players stop fighting.
- Copying the 330-point budget without the 75 cap, or the reverse.
- Account-wide upgrades that add PvP damage.
- Treating the wiki's numbers as current; check each page's revision and the Version History ([[Deepwoken Mechanics Reference]]).
- Respec tools that bypass talent requirements.

## Checklist

- [ ] Point budget and per-stat cap decided; budget forces at least two meaningful choices at max level.
- [ ] Level-up rewards are mostly options (talents, moves), with small stat growth.
- [ ] Account or meta progression touches PvE and convenience only.
- [ ] Death stakes visible before the real loss; wipe only if the game is built around it.
- [ ] Arena mode bands or normalises; incomparable items disabled.

## Gaps

- The wiki has no numbers for how much a typical talent set adds in PvP; the E ≈ 1.28 estimate covers raw stats only.
- The weapon requirement-penalty formula as written on the wiki (`1 − 0.25 × m ÷ r`) gives a *larger* penalty as m approaches r, which looks inverted (likely `1 − 0.25 × (1 − m ÷ r)`). Unverified either way.
- No official Deepwoken source for any of these; the wiki mirrors patch notes but core formulas come from player testing.

## Sources

Deepwoken Fandom wiki through `https://deepwoken.fandom.com/api.php?action=parse&page=<Page>&prop=wikitext&format=json` (2026-11-05):
[Power](https://deepwoken.fandom.com/wiki/Power) · [Attributes](https://deepwoken.fandom.com/wiki/Attributes) · [Character Stats](https://deepwoken.fandom.com/wiki/Character_Stats) · [Traits](https://deepwoken.fandom.com/wiki/Traits) · [Weapons](https://deepwoken.fandom.com/wiki/Weapons) · [Crypt Blade](https://deepwoken.fandom.com/wiki/Crypt_Blade) · [Mantras](https://deepwoken.fandom.com/wiki/Mantras) · [Talents](https://deepwoken.fandom.com/wiki/Talents) · [Oaths](https://deepwoken.fandom.com/wiki/Oaths) · [Death](https://deepwoken.fandom.com/wiki/Death) · [Fragments of Self](https://deepwoken.fandom.com/wiki/Fragments_of_Self) · [Echoes](https://deepwoken.fandom.com/wiki/Echoes) · [Shrine of Order](https://deepwoken.fandom.com/wiki/Deep_Shrines/Shrine_of_Order) · [Shrine of Ego](https://deepwoken.fandom.com/wiki/Deep_Shrines/Shrine_of_Ego) · [Resonance](https://deepwoken.fandom.com/wiki/Resonance) · [Chime of Conflict](https://deepwoken.fandom.com/wiki/Chime_of_Conflict)

Related: [[Deepwoken Combat Breakdown]] · [[Deepwoken Mechanics Reference]] · [[Kit Structures in TSB JJS and Deepwoken]] · [[Ranked in Roblox Combat Games]] · [[Progression vs Skill in PvP]] · [[Stat Soft Caps and Diminishing Returns]] · [[Normalised PvP Modes]] · [[Build Meta Management and Telemetry]] · [[Carry Grip and Execute]] · [[Game Breakdowns MOC]]

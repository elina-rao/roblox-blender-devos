---
tags: [breakdown, type-soul, bleach, flashstep, ranked, roblox, pvp, feint, posture, skill-tree]
source_confidence: low-medium (Fandom wiki and the official update log reposted there are M; tier-list guides L; Roblox API numbers H for the day checked; no public frame data)
updated: 2026-11-05
---
# Type Soul Combat Breakdown

> [!tldr]
> - Type Soul (TYPE://SOUL) is a Bleach RPG. Every weapon has an **M1 string plus one R "critical"**. You also get a **feint on M2**, block and parry with **posture**, a **Q dash** and **flashstep**, skill-tree moves, and element moves on **Z / X / C** that become **T / G** when you release. Ranked runs **1v1, 2v2 and 3v3** queues. (Roblox page and wiki, M)
> - The core is Deepwoken-like: you read **feint vs parry vs guard break**. On top sit very fast **teleport skills**, and their counterplay is written into the moves. A blocked teleport leaves the attacker in endlag, a parry cancels a multi-slash, and many moves **slow or disable the enemy's flashstep**. (wiki skill lists, M)
> - Each weapon's identity comes from **three variables**: M1 speed, **hyper-armor on the first M1**, and the crit's job (guard break, posture damage, mobility, forced parry). (Destructoid tier list, L)
> - **No public parry window, M1 timing or stun numbers.** The wiki has none, the Trello it links returns "unauthorized", and guides only say the parry window is "very short". Treat every timing claim as unverified.
> - **Health check:** on 2026-11-05 the Roblox API showed **~30 concurrent players**, against ~2,200 for Deepwoken in the same query. It has 819 M visits and an **80% like ratio**. A "newly formed development team" took over in May 2026. Re-check before using it as a live benchmark. (Roblox API, H for that moment)
> - **Take:** M2 feint, a distinct crit per weapon, a global stun cooldown, mobility-disabling counters, dark-core slashes, ranked queues. **Leave:** chained teleports that become "impossible to dodge", rarity-gated power, ranked rewards that add power.

Confidence: **H** = official (Roblox API, game description) · **M** = Fandom wiki or the official update log reposted there · **L** = one guide or tier list · **Derived** = my arithmetic.

## Snapshot

| Field | Value | Source · conf. |
|---|---|---|
| Inspiration | Bleach: Shinigami (Soul Reaper), Arrancar/Hollow, Quincy, Fullbringer | Wiki home · M |
| Created / last update | 2023-07-15 / 2026-10-18 | Roblox games API · H |
| Visits / votes | 819.3 M visits; 398,812 up / 98,422 down = **80.2%** liked | Roblox API 2026-11-05 · H (% Derived) |
| Concurrent players | **30–32** at check time (one sample) | Roblox games and omni-search APIs, 2026-11-05 · H for that moment, L as a trend |
| Dev situation | The 2026-05-06 log calls itself the "first update as a newly formed development team"; boss raids and Hell content are being phased out | Update log on the wiki (copied from the official Discord) · M |
| Ranked | 1v1 / 2v2 / 3v3; needs **Elite Grade**; Elo-tiered rewards. Since May 2026, wins never cost Elo, queues pop in 0–1 s when anyone is queued, and a stats tab shows Elo history | Wiki "Ranked", update log · M |
| Private-server modes | King of the World, Thrill of the Hunt, Cascade, Gladiator, Art of Soul, FFA, Hunts, Battle Royale | Update log 2026-05-06 · M |

## Controls (official game description, H)

| Verb | Key | Notes |
|---|---|---|
| M1 string | Left click | Per weapon. The same weapon has different M1s and crits per race (wiki "Weapons") |
| Feint | M2 | Named on skills, e.g. Triple Striker is "feintable (M2) between kicks". Guides say to feint through crits that force a parry (Destructoid) · M/L |
| Critical | R | One heavy per weapon |
| Dash | Q | Flashstep is a separate movement tool that costs Reiatsu and is upgraded in the Speed tree |
| Element moves | Z X C, then T G when released | Shikai/Res/Volt on Z X C; Bankai/Res release moves on T G (wiki "Weight") |
| Transform | Ctrl + J (reaper) / Ctrl + K (mask) | |
| Grip / carry | B / V | Finishers on downed players, as in Deepwoken |
| Shift-lock / meditate | Left Alt / M | |

Pass 1 listed "Shift + Q flashstep". That key isn't in the official description, so treat it as unverified.

## Combat model

### M1, crit and feint

| Mechanic | Claim | Source · conf. |
|---|---|---|
| M1 string length / timing | **Not published.** The tier list counts crits ("fifth crit") and crit hits ("third hit"), never M1s | Gap |
| Hyper-armor M1s | Greatsword and Hammer: the first M1 has hyper-armor. Odachi M1s gained hyper-armor in a re-release buff | Destructoid · L |
| Feint resets | Greatsword: feint, then M1 again for a second hyper-armor opener, which restarts the string | Destructoid · L |
| Hitscan M1s | Muay Thai and Hakuda fists hit near-instantly; guides call them very hard to parry | Destructoid · L |
| Crit jobs | **Guard break** (Greatsword both hits, Longsword, Scythe, Petals, Hakuda); **posture damage** (Muay Thai); **mobility** (Rapier, Dagger double dash); **forced-parry mini-stun** (Unstable, Formless W crit); **directional crits** (Formless; Legacy Murasama W crit disables flashstep, its standing crit disables non-mode moves for 2 s) | Destructoid · L |
| Crit cooldowns | Crits have cooldowns: the Katana shikai crit was raised from 4 s (new value not given) and its windup increased | Update log 2024-07-10 · M |
| Soul Style meter | Landing M1s fills a meter that gives Reiatsu steal on your damage | Wiki skill trees · M |

### Block, parry, posture

| Mechanic | Claim | Source · conf. |
|---|---|---|
| Parry window | "Very short"; guides tell newer players to dodge instead | itemlevel · L |
| Posture | A real stat. Clans add +3 to +15 posture; moves deal posture damage (Tear's was cut; the Quincy bow's final arrow "destroys posture") | Wiki clans/Quincy, update log · M |
| Guard break | Mostly on crits and specific skills | Destructoid, wiki · M |
| Parry vs hyper-armor | "Hyper-armor attacks now follow the rules of parry stun": armor doesn't beat a parry | Update log · M |
| Parry cancels multi-hits | Parrying Waterfall Dance's first slash cancels the whole skill | Update log 2024-07-10 · M |
| Block punishes | Blooming Cut doesn't teleport if blocked and leaves the user in endlag. The Kendo passive **Safeguard** pushes attackers away when you block | Wiki Speed, Kendo · M |
| Counters | Kendo Pressure Shift (counter stance; a positive counter fully stuns); Hakuda Redirection (counter into a liver shot) | Wiki, update log · M |
| Anti-block | Speed's Flash Tension teleports behind the target after **3 consecutive blocked hits**; Floating Strikes and Swift Slashes bypass block | Wiki Speed · M |

### Mobility and its counters

- Flashstep costs Reiatsu. Speed-tree passives lower its cost and cooldown and lengthen it (Mastery 1 → 2 → Perfect Flashstep at 33 Speed). Enhanced Steps temporarily doubles dodge frames and teleports you behind the attacker on a successful dodge (wiki · M).
- **Anti-mobility is common.** Ankle Splitter slows the target and **disables flashstep for 10 s**. Delayed Crossings cuts flashstep and dash speed. Several Kido and element moves disable flashstep. Hakuda's passive slows opponents who are holding S on hit (wiki · M).
- Teleport chains: several Speed moves say a following Blooming Cut has "zero start-up and becomes impossible to dodge" (wiki · M). This is the weak spot (see Leave).

### Stun and combo limiters

- There is a **global stun cooldown**. Shinigami Kido stun skills don't come out, and don't go on cooldown, against a target who is under it (update log 2026-05 · M). This is a direct cap on stun-locks.
- Move-by-move tuning of combo truth: Tear got a short global cooldown, a longer windup, and "releases stun before fully arriving"; Fast Fang became blockable (update log 2024 · M).
- Comeback lever: below 20% HP, Arrancar ceros cost no Reiatsu and their cooldown is halved (wiki · M).

### Ability structure

- **Skill trees:** Kendo, Hakuda, Speed, Kido, Healing, plus Rendan from May 2026. Moves unlock at SP thresholds: Kendo runs from 3 to 50 SP, Speed from 7 to 60. Kendo and Hakuda lock each other out, and universal weapons need **50 points in one tree** (wiki · M).
- **Skill boxes, essences and ultra skills** are droppable add-on moves. They can be lost to combat-logging and come from bosses, ranked and drops (wiki · M).
- **Element:** Shikai gives 3 moves, then **Bankai / Resurrección** adds release moves on T G. Bankai has a 30-minute cooldown after activation unless an item resets it (wiki Bankai · M).
- Sample cooldowns (update log 2024-07, M): Tear 15 → **20 s**, Split 16 → **19 s**, Mortal Ties 11 → **16 s**. Kendo Vertical Down and Split Gate mark **True Pierce for 5 s** (wiki · M).

## VFX, sound and UI

- Slash VFX: big crescents with a solid **black core and a saturated rim** (cyan, red). They read on any arena colour (observed in footage, pass 1).
- The game description credits two VFX artists and one SFX artist (H). In 2026 many moves got "visually revamped" passes and skins (update log · M).
- **Readability fixes in patches:** Tear got an **indicator when it targets you**. Several fixes removed VFX that lingered after a parry, so leftover effects after a parry were a real readability bug (update log · M).
- The combat tag is a **red skull between the health and Reiatsu bars**. Combat-logging always costs currency and can drop a Hogyoku fragment or a skill box (wiki · M).
- Assets now **preload** so ranked doesn't hitch on the first use of a move; ranked waits for the server to preload (update log 2026 · M).
- The description warns of **jumpscares and flashing lights** (H).

## Progression vs PvP balance

- Builds are **not equal**. Race (defence differs), clan bonuses (+HP, +posture, +Reiatsu, passives), weapon rarity (Common to Mythical; Arrancar mythical weapons roll at 0.5%), rolled element and SP spread all change PvP power (wiki · M).
- Ranked **rewards are power**: legendary rerolls, True Hogyoku, skill boxes, +5 SP elixirs. Ranked grips also give extra Bankai/Res progress, so winning ranked makes you stronger in the open world (wiki Ranked, update log · M).
- Private servers can grant custom specs. That is the only documented level playing field (update log · M).

## Praise and complaints (thin; see Gaps)

| Praise | Complaint |
|---|---|
| Deep weapon and crit variety; 1v1 ranked with mind games (guides) · L | Parry window "very short", hard for newcomers · L |
| Fast Bleach movement and transformations · L | Hitscan M1s that guides call "incredibly hard to parry" · L |
| | Heavy reroll economy (Shikai, clan, element, mask), with rarity gating power · M |
| | 80% like ratio, the lowest of the three games here (Blox Fruits 92%, GPO 90%) · H |

## Take / leave for our Deepwoken-style game

| Take | Why |
|---|---|
| M2 feint that cancels into another hyper-armor opener | Keeps the feint / parry / guard-break triangle alive ([[Feint and Mix-up Design Across Games]]) |
| One crit per weapon with a **distinct job** | Weapon identity without long move lists ([[Heavy and Critical Attacks]]) |
| **Global stun cooldown** | A simple universal stun-lock cap ([[Stun Hitstun and Knockback]]) |
| Mobility counters (slow, flashstep disable) as normal moves | Makes teleport kits answerable ([[Dodge Dash and I-frames]]) |
| Parry cancels multi-hit skills; hyper-armor obeys parry stun | Keeps parry the master answer ([[Block Parry and Posture]]) |
| "Targeting you" indicator on big skills; clear VFX on parry | Readability under pressure ([[Color and Value for Readable VFX]]) |
| Dark-core, bright-rim slashes | Survive any lighting ([[Anime Impact VFX Anatomy]]) |

| Leave | Why |
|---|---|
| Chains that make a follow-up "impossible to dodge" | Removes the defender's read; the same trap as GPO's daze |
| Hitscan M1s nobody can parry on reaction | A parry needs a visible tell ([[Ping and Parry Fairness]]) |
| Ranked rewards that raise open-world power | Snowballs top players; keep ranked rewards cosmetic |
| Rarity rolls for PvP-relevant weapons and clans | Power from luck, not skill |

## Common mistakes when copying this style

- Teleport movement with no tell: the victim sees the opponent vanish and reappear inside a hitbox.
- Camera too close for a teleport-heavy kit ([[Combat Camera]]).
- Rewarding combos with "zero start-up" or "undodgeable" follow-ups. Reward with damage, not by removing counterplay.
- VFX that linger after a parry or cancel, so the defender reads a hit that isn't coming.
- Bright-on-bright VFX that vanish against sky or sand; Type Soul's black fills avoid this.

## Checklist

- [ ] Every teleport or dash has an audio-visual tell at origin and destination.
- [ ] A global stun cooldown or diminishing returns exists.
- [ ] Every M1 is parryable on reaction at 150 ms ping.
- [ ] Each weapon's crit has one clear job.
- [ ] Ranked rewards add no stats.

## Gaps

- M1 count, M1 timing, parry window, posture values, stun durations: unpublished. The wiki-linked Trello (board B8cRro0r) returns "unauthorized".
- Player count is one sample; re-check.
- Reddit couldn't be read automatically this pass, so sentiment comes from guides, not forums.

## Related

[[Deepwoken Combat Breakdown]] · [[Parry Systems Across Games - Numbers]] · [[Reference Game Comparison]] · [[What Top Combat Games Share]] · [[Screen Effects]] · [[Combat Camera]] · [[Hitbox Design]] · [[Game Breakdowns MOC]]

## Sources

- Roblox games API, universe 4871329703 (place 14067600077), stats and description, fetched 2026-11-05: https://games.roblox.com/v1/games?universeIds=4871329703 · votes: https://games.roblox.com/v1/games/votes?universeIds=4871329703
- Type Soul Fandom wiki via the MediaWiki API (Type Soul Wiki, Ranked, Kendo, Hakuda, Speed, Weapons, Universal Weapons, Combat tags, Combat Logging, Update Logs, Shinigami, Bankai, Skill Trees, Weight): https://type.fandom.com/api.php
- Destructoid, Type Soul Soul Reaper weapon tier list (updated 2025-09-10): https://www.destructoid.com/type-soul-soul-reaper-weapon-tier-list/
- itemlevel.net, Type Soul combat guide: https://itemlevel.net/type-soul-complete-combat-guide/
- Footage (pass 1): "What #1 Ranked Gameplay Looks Like | TYPE SOUL": https://www.youtube.com/watch?v=LcAOWzENDzI
- Destructoid, Type Soul keybinds (pass 1): https://www.destructoid.com/all-type-soul-keybinds-and-controls/
- Gamezebo, Type Soul Bankai guide (pass 1): https://www.gamezebo.com/walkthroughs/type-soul-bankai/

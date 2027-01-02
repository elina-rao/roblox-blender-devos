---
tags: [breakdown, avatar, r6, r15, accessories, cosmetics, readability, hitbox, tsb, jjs, deepwoken, rivals, arsenal, type-soul, blox-fruits, roblox]
source_confidence: low-medium (rig settings measured from the public Roblox games API on 2026-11-05; Deepwoken from its wiki via MediaWiki API; TSB cosmetics from guide sites; Arsenal from the LihFolk teardown; whether TSB and JJS keep platform accessories is observed in footage only and unverified; Rivals avatar details unverified)
updated: 2026-11-05
---
# Avatars in Roblox Combat Games

> [!tldr]
> - **The battlegrounds games force R6**: TSB, JJS, Type Soul and Arsenal all report `MorphToR6` in the public games API. Blox Fruits and Rivals report `MorphToR15`. Deepwoken reports `MorphToR15` but builds its own characters, so the setting tells you little **[Measured, 2026-11-05]**.
> - Forcing R6 is the cheap fairness fix: one body size, no tiny or invisible bundles. Arsenal is the clearest case of R6 used to normalise hitboxes (LihFolk teardown).
> - **TSB and JJS keep the player's own look** (hair, hats, shirts) on R6 and add game cosmetics on top: TSB unlocks accessories, capes and auras by kill count **[Observed / guides]**.
> - **Deepwoken replaces the avatar** with a game-built character (aspect, colour variant, features, body type) and keeps only the Roblox hair **[Wiki]**. Most readable, most work.
> - For us: **TSB/JJS pass-through with a strict filter now**, Deepwoken-style hybrid later, and every game cosmetic inside the honesty envelope.

Labels: **[Measured]** public Roblox API · **[Wiki]** · **[Guides]** · **[Observed]** footage or community, unverified · **[LihFolk]**.

## 1. Rig settings (public games API, one sample on 2026-11-05)

| Game | `universeAvatarType` | Max players per server | Players at sample time | Note |
|---|---|---|---|---|
| The Strongest Battlegrounds | MorphToR6 | 15 | ~65,600 | Root place |
| Jujutsu Shenanigans | MorphToR6 | 25 | ~78,400 | Root place |
| Type Soul | MorphToR6 | 1 | ~30 | Root place is a menu |
| Arsenal | MorphToR6 | 16 | ~2,200 | FPS reference |
| Deepwoken | MorphToR15 | 30 | ~2,700 | Characters are game-built |
| Rivals | MorphToR15 | 40 | ~168,600 | First-person shooter |
| Blox Fruits | MorphToR15 | 12 | ~289,500 | Grind RPG |

`universeAvatarType` is the universe-level avatar setting. It doesn't show StarterCharacters, custom rigs or accessory policies, so read it as a hint, not the full answer.

## 2. Game by game

### The Strongest Battlegrounds
- R6 for everyone **[Measured]**. Players' own hair, hats and shirts show in footage **[Observed]**; whether large or back accessories are stripped is not documented anywhere I found.
- Game cosmetics are **kill-gated**: guides list 13 accessories, 14 capes and 15 auras, unlocked by lifetime kills, worn from a Hat menu, with no stat effect **[Guides]**. A January 2024 change removed "certain cosmetics" without naming them **[Guides]**.
- Capes and auras are exactly the readability risks in [[R6 Silhouette and Readability]] (back silhouette, glow that competes with telegraphs). TSB's flat grey maps and black-and-white impacts give them room ([[The Strongest Battlegrounds Combat Breakdown]]).

### Jujutsu Shenanigans
- R6 for everyone **[Measured]**; players' own looks show in footage **[Observed]**. Cosmetics bought with in-game cash from kills and quests (skins, emotes, victory flashes) per [[Cosmetic Monetisation for Combat Games]] **[Wiki]**.
- No source found on accessory stripping or an "others' cosmetics" setting.

### Deepwoken
- Game-built character: random **aspect** with colour variant and head features (ears, horns, masks), body Lean/Regular/Large, eyes and markings; **Roblox hair kept**; Barber and dyes in the world; 150 Robux aspect rerolls **[Wiki]**. Details in [[Character Customisation for Combat Games]].
- Result: every player shares one outline and a controlled colour range, while hair and aspect features carry identity. Close shoulder camera and foggy, muted maps mean the body must read at short range first ([[Deepwoken Combat Breakdown]], [[Lighting for Combat Readability]]).

### Type Soul
- R6 **[Measured]** (menu place). Bleach-style factions and black-core, neon-rim VFX ([[Type Soul Combat Breakdown]]). No source found on its avatar policy.

### Arsenal (FPS reference)
- Morphs to R6 to give every player the same target shape; cosmetics (skins, characters, kill effects, announcers) change the look, not the size **[LihFolk teardown, rig Measured]**.

### Rivals (FPS reference)
- R15 **[Measured]**. A first-person duel shooter whose cosmetics are mostly weapon skins and bundles ([[Monetisation in Roblox Combat Games]]). How it normalises R15 body sizes is unverified. The likely tools are Avatar Settings or fixed hit volumes, both described in [[Avatar Filtering for Fair Combat]].

### Blox Fruits
- R15 **[Measured]** with large screen-filling elemental VFX; avatar size and readability matter less than in a parry game because fights are burst-based ([[Blox Fruits PvP Breakdown]]).

## 3. The wider Roblox problem these games dodge

- **Tiny and invisible bundles.** A 2024 DevForum request described UGC bodies that were tiny or fully transparent and nearly invisible in PvP. Jailbreak answered with a minimum hitbox; posters suggested blacklists, rescaling and visible hitboxes **[Reported]**. Forcing blocky R6 bodies removes the problem.
- **Avatar Settings (July 2025)** added Consistent Gameplay, accessory and clothing limits, a single collider with optional hit and touch detection, and accessory VFX/sound/emissive toggles. Some developers noted that combat players who used headless or thin outfits to be harder to hit would lose that edge, which is the point **[Reported]**.
- **Layered clothing** generally doesn't show on R6 player avatars **[Reported]**. In an R6 game some players will lose part of their outfit, so say so on the loading screen.
- **Money catch:** the US 18+ DevEx bonus rate needs the R15 character requirements, so an R6 game earns the standard rate ([[Cosmetic Monetisation for Combat Games]]).

## 4. Take / leave

| Game | Take | Leave |
|---|---|---|
| TSB | Equal R6 bodies; earned cosmetics (kill milestones) | Capes and auras live in fights without a dim rule |
| JJS | Equal R6 bodies; cash-earned cosmetics | No documented accessory limits |
| Deepwoken | Game-owned outline and colour range; head-top race features; keep Roblox hair; in-world Barber | Paid random rerolls of a stat-bearing aspect |
| Arsenal | R6 morph for hitbox fairness | — |
| Rivals | Cosmetics on weapons rather than bodies | R15 size variety, unless normalised |
| All | — | Letting back items, wings and particle hats into a parry game |

## Common mistakes

- Reading `MorphToR6` as "avatars are handled". The setting fixes the rig, not accessories, packages or effects.
- Copying TSB's capes and auras into a slower parry game without dimming them in combat.
- Copying Deepwoken's paid aspect rolls along with its readable outline.
- Assuming R15 games solved body-size fairness. Most need Avatar Settings or fixed hit volumes on top.

## Checklist

- [ ] Rig decision recorded (R6 forced) with the DevEx rate consequence noted.
- [ ] Accessory policy written down: what stays, what goes, envelope size ([[Avatar Filtering for Fair Combat]]).
- [ ] Game cosmetics (capes, auras) dimmed or hidden in combat.
- [ ] Hybrid character creation scoped as a later milestone ([[Character Customisation for Combat Games]]).
- [ ] Re-sample the games API after major updates.

## Related

[[Game Breakdowns MOC]] · [[Reference Game Comparison]] · [[R6 Silhouette and Readability]] · [[Avatar Filtering for Fair Combat]] · [[Character Customisation for Combat Games]] · [[Monetisation in Roblox Combat Games]] · [[Cosmetic Monetisation for Combat Games]] · [[The Strongest Battlegrounds Combat Breakdown]] · [[Jujutsu Shenanigans Combat Breakdown]] · [[Deepwoken Combat Breakdown]]

## Sources

- Roblox public APIs, queried 2026-11-05: `apis.roblox.com/universes/v1/places/{placeId}/universe` and `games.roblox.com/v1/games?universeIds=3808081382,3508322461,1359573625,6035872082,4871329703,111958650,994732206` (universeAvatarType, maxPlayers, playing)
- Deepwoken Wiki, Aspects and Character Creation (MediaWiki API, 2026-11-05): https://deepwoken.fandom.com/wiki/Aspects · https://deepwoken.fandom.com/wiki/Character_Creation
- Guides on TSB accessories (13 accessories, 14 capes, 15 auras; kill-gated; cosmetic only; January 2024 removals), search excerpts: https://allthings.how/the-strongest-battlegrounds-accessories-and-kill-requirements-2026/ · https://rblxguide.com/games/the-strongest-battlegrounds/accessories
- DevForum, "Small & Invisible Avatars Wreaking Havoc on Games" (2024): https://devforum.roblox.com/t/small-invisible-avatars-wreaking-havoc-on-games/3172363
- DevForum, "Introducing Avatar Settings" (July 2025): https://devforum.roblox.com/t/introducing-avatar-settings-more-control-for-developers-better-expression-for-players/3828640
- DevForum, "Layered Clothing on R6 Characters" (2024): https://devforum.roblox.com/t/layered-clothing-on-r6-characters/2844228
- LihFolk Vault V2: Teardown - Arsenal (R6 morph for consistent hitboxes); Case Study - Rivals (cosmetics and bundles); Avatar Body Types and Scale in Gameplay

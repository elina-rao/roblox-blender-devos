---
tags: [breakdown, monetisation, pay-to-win, gamepasses, private-servers, tsb, jjs, deepwoken, blox-fruits, gpo, rivals, roblox]
source_confidence: low-medium (offers and prices from the games' Fandom wikis read via api.php on 2026-11-05, which may lag live stores and ignore regional pricing; community "pay-to-win" opinions from search excerpts of forums, Reddit mirrors and analysis blogs; Rivals pass list via LihFolk's public-API check of 2026-10-29)
updated: 2026-11-05
---
# Monetisation in Roblox Combat Games

> [!tldr]
> - **Battlegrounds (TSB, JJS) sell almost only cosmetics and convenience:** VIP flair, kill sounds, emote slots, awakening outfits, and private servers with admin panels. Their one combat-relevant pass is **Early Access** to unfinished characters (TSB 299 R$, JJS 345 R$). JJS's wiki says no other pass affects battles.
> - **RPG PvP games sell power or insurance.** Blox Fruits sells permanent fruits, 2x drop and money passes, a mythical sword (1,200 R$), a fruit notifier (2,700 R$) and Robux rerolls and scrolls with random outcomes. Deepwoken sells character slots (200 R$), **aspect rerolls with stat bonuses (150 R$, random)** and, in Vow of Iron, a Robux return from death priced by Power (80 to 1,000 R$).
> - **How the community judges it:** cosmetics and private servers are never called pay-to-win. Early access is grumbled about but accepted, because it's temporary and the characters release for free. **Permanent power** (Blox Fruits perm fruits) splits players into "pay-to-win" and "pay-to-accelerate" camps. **Buying your way out of a loss** (revives, death escapes) is the most resented.
> - **Random-outcome Robux products** (Blox Fruits race change and blessing scrolls, Deepwoken aspect rerolls) are paid random items under Roblox's rules. Since the May 2026 clarification they need numerical odds before purchase and a `PolicyService` path. Wikis list odds, but in-game disclosure wasn't verified.
> - **Take:** TSB/JJS-style cosmetic + convenience + private-server admin, earnable cosmetics tied to kills, and a seasonal pass. **Leave:** power passes, rerolls with stats, paid death escapes, and early-access kits in ranked.

Confidence per row: **M** = wiki page read in full · **L** = search excerpt or single opinion piece · **Gap** = not found.

## Offer table

| Game | What is sold (price in R$, default region) | Combat-relevant? | Conf. |
|---|---|---|---|
| **TSB** | VIP 299 (chat tag, hide kills and kill streak, custom cape, arrival announcement); Private Server+ 499 (admin commands, plus a character playable only in PS+ private servers); Extra Emote Slots 99; Kill Sound 199; Early Access 299; Emote Pages 99; Awakening Outfit 99. Special Cosmetics+ (unlock all kill-gated cosmetics) removed July 2024. Cosmetics are earned by kill count | Early Access only; PS+ character limited to private servers | M |
| **JJS** | Early Access 345; Custom Kill Sound 100; More Emote Slots 150; Awakening Outfits 100; +1 Emote Page; More Build Saves. "Buying all gamepasses costs 950." **Private servers are free** and have an owner panel (destruction, friendly fire, gravity, knockback and damage multipliers). Skins, emotes and victory flashes are bought with **cash earned from kills, quests and minigames** | Early Access only ("No gamepass other than Early Access affects your battles") | M |
| **Deepwoken** | Character slots 200 (3 free from badges, max 100); aspect reroll 150 (random, can't roll the same aspect; small stat bonuses and innate talents); Vow of Iron "Glimmers of Return" 80 / 400 / 800 / 1,000 by Power band, to leave the death zone instead of wiping. A 2023 guide called it a paid-access experience; a forum post reports a one-time revive for Robux | Yes: stat-bearing rerolls, paid escape from permadeath, slots as insurance | M (slots, aspects, Glimmers) / L (paid entry, revive) |
| **Blox Fruits** | Fragments and Simulation Data packs; 2x EXP boosts 25 to 1,499; Respawn Bosses 50; Stat Reset 75; Change Race 90 (random); +1 Fruit Storage 400; Legendary scrolls 5× 800 (3% blessing chance) and Mythical 3× 1,500 (10%); passes 2x Boss Drops 350, Fast Boats 350, 2x Money 450, 2x Mastery 450, Dark Blade 1,200, Fruit Notifier 2,700 (all passes 5,500); permanent fruits (all of them 68,880). Passes and fruits are giftable and tradeable | Heavily: fruits, sword, drop rates, rerolls | M (shop) / L (perm-fruit total) |
| **GPO** | Emote packs 57 to 150; Face Pack 75; Private Servers 525; Music Snail 188 (broken by the audio purge); Drippy Fit 188; Dungeon Map Chooser 263 | Barely (map choice in dungeons) | M (wiki page may be dated) |
| **Rivals** (FPS reference) | Weapon bundles 59 to 1,425 R$; keys earned in play unlock weapons and skins; contracts give exclusives | Unclear whether bundled weapons can be earned (LihFolk flags this as a P2W risk) | L |
| **Type Soul** | Gap this pass | Gap | Gap |

## What the community calls pay-to-win

| Offer type | Typical reaction | Example |
|---|---|---|
| Cosmetics, emotes, kill sounds, capes | Accepted; earned cosmetics are status symbols (TSB players read skill from kill-gated cosmetics) | TSB, JJS, GPO |
| Private servers + admin tools | Accepted, even liked (practice, content creation) | TSB PS+, JJS free PS |
| Early access to characters | Grumbling, accepted: temporary, and the kit becomes free | TSB, JJS |
| Slots in a permadeath game | Mixed: "more insurance", but no direct power | Deepwoken |
| Rerolls with stat bonuses | Mixed: the wiki itself says rarity doesn't make an aspect better, but stats are stats | Deepwoken aspects, Blox Fruits race change |
| Permanent power items | Split: critics say pay-to-win, especially in PvP; defenders (Naavik) say pay-to-accelerate, since the end game is the same | Blox Fruits perm fruits |
| Paid escape from losing | Most resented: money buys safety from the game's core stake | Deepwoken revive / Glimmers of Return |

## Policy notes for these models
- **Random-outcome Robux products** (race change, blessing scrolls, aspect rerolls) count as paid random items: capsule, enhancement and probability-modifier types are all named in the docs. They need odds before purchase that total 100%, and alternatives for `ArePaidRandomItemsRestricted` players. Whether these games show odds in-game: **Gap**.
- **Tradeable paid items** (Blox Fruits gifts and trades) need the `IsPaidItemTradingAllowed` check and, with regional pricing on developer products, `GetUsersPriceLevelsAsync` gift and trade rules ([[Cosmetic Monetisation for Combat Games]]).
- **Player-pasted audio IDs** (TSB and JJS kill sounds) depend on asset permissions; JJS's wiki notes new sounds often fail with "User is not authorized to access Asset".

## Take / leave for our Deepwoken-style game

| Take | Why |
|---|---|
| TSB/JJS pass mix: kill sounds (curated), emote slots, awakening outfit, VIP flair without power | Proven, uncontroversial revenue |
| Private servers with a host panel (dummies, cooldown toggles, damage multipliers) | Practice and content creation; Plus payouts make even free-to-Plus servers pay ([[Cosmetic Monetisation for Combat Games]]) |
| Kill-milestone cosmetics plus currency earned in play | Status from skill; keeps free players invested |
| Character slots, priced as convenience | Fits a wipe/permadeath loop if slots carry no power |
| Seasonal pass with a cosmetic premium track | Retention ([[Seasons Tiers and Leaderboards]]) |

| Leave | Why |
|---|---|
| Rerolls that roll stats (aspects with stat bonuses) | Paid random item **and** paid power |
| Paid revives or death escapes | Sells the core stake; most resented |
| Early-access kits usable in ranked | Pay-gated meta; keep EA in casual and private servers only |
| Drop-rate or EXP multipliers that matter in PvP | Power gap ([[Progression vs Skill in PvP]]) |
| Free-text audio IDs | Moderation and permission failures |

## Gaps
- Type Soul's and Deepwoken's current full Robux shops; whether Deepwoken still charges for access.
- In-game odds disclosure for Blox Fruits rerolls and scrolls and Deepwoken aspect rerolls since May 2026.
- Developer revenue splits per offer (none published).
- Live prices: wiki figures may be outdated, and regional pricing changes them per player.

## Sources
- Fandom wikis via `api.php?action=parse` on 2026-11-05: [TSB Gamepasses](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Gamepasses), [TSB Cosmetics](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Cosmetics), [TSB Special Cosmetics+](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Special_Cosmetics%2B_Gamepass), [TSB Private Server+](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Private_Server%2B_Gamepass); [JJS Gamepasses](https://jujutsu-shenanigans.fandom.com/wiki/Gamepasses), [JJS Private Servers](https://jujutsu-shenanigans.fandom.com/wiki/Private_Servers), [JJS Shop](https://jujutsu-shenanigans.fandom.com/wiki/Shop); [Deepwoken Character Slots](https://deepwoken.fandom.com/wiki/Character_Slots), [Aspects](https://deepwoken.fandom.com/wiki/Aspects), [Fragments of Else](https://deepwoken.fandom.com/wiki/Fragments_of_Else), [Death](https://deepwoken.fandom.com/wiki/Death); [Blox Fruits Shop](https://blox-fruits.fandom.com/wiki/Shop), [Permanent Blox Fruits](https://blox-fruits.fandom.com/wiki/Permanent_Blox_Fruits) (search excerpt); [GPO Game Passes](https://grand-piece-online.fandom.com/wiki/Game_Passes).
- Community opinion (search excerpts, low confidence): [Naavik digest on Blox Fruits](https://naavik.co/digest/blox-fruits-lessons/) (pay-to-accelerate view); [Gfinity, "Is Deepwoken free?"](https://www.gfinityesports.com/roblox/is-deepwoken-free-2023-guides-codes-and-more) (paid access, 2023); [Arcane Odyssey forum thread](https://forum.arcaneodyssey.dev/t/hot-take-trigger-warning/82841/40) (revive for Robux claim).
- Roblox creator docs, [Paid random items](https://create.roblox.com/docs/production/monetization/paid-random-items).
- LihFolk Vault V2: Case Study - Rivals (pass list, keys and contracts, P2W caution); Teardown - Arsenal (kill effects, announcers, cosmetic-only codes).

Related: [[Cosmetic Monetisation for Combat Games]] · [[Purchases and Receipts for Combat Cosmetics]] · [[Blox Fruits PvP Breakdown]] · [[Deepwoken Builds and Progression]] · [[The Strongest Battlegrounds Combat Breakdown]] · [[Jujutsu Shenanigans Combat Breakdown]] · [[Grand Piece Online Combat Breakdown]] · [[Ranked in Roblox Combat Games]] · [[Game Breakdowns MOC]]

---
tags: [monetisation, cosmetics, vfx-skins, kill-effects, emotes, finishers, auras, battle-pass, private-servers, subscriptions, policy, readability, roblox, pvp]
source_confidence: medium (Roblox policy and API facts from the creator-docs source and the read-only LihFolk Vault V2 notes checked against docs in October 2026; reference-game offers from their Fandom wikis via api.php on 2026-11-05; the layer model, envelope rules and prices are ours, not playtested)
updated: 2026-11-05
---
# Cosmetic Monetisation for Combat Games

> [!tldr]
> - **Sell how a fight looks and sounds, never how it plays.** Combat cosmetics: weapon skins, VFX recolours and skins, kill effects and kill sounds, emotes, finisher (grip/execute) animations, auras, titles, plus convenience like emote slots and loadout pages. Never sell stats, damage, cooldowns, hitbox size or information.
> - **Three-layer VFX rule:** the **telegraph layer** (startup flash, unblockable glow, parry flash, hit-confirm spark, status icons) is **locked and the same for everyone**. The **identity layer** (trail colour, slash texture, secondary sparks) can be skinned **inside an envelope**: same timing, same size or smaller, same or lower brightness, no reserved gameplay colours. The **flourish layer** (kill effects, emotes, out-of-combat auras, titles) is free-form but **never plays during live combat**.
> - **Hitboxes come from move data, never from the mesh.** A weapon skin must fit the base weapon's silhouette, so reach reads honestly ([[Hitboxes vs Hurtboxes and Reach]]).
> - **Revenue pillars that stay fair:** direct-purchase cosmetics (no crates), a seasonal battle pass with a mostly cosmetic premium track, private servers with an admin panel (as in TSB and JJS), convenience passes, and maybe one subscription with **distinct**, non-power benefits.
> - **Policy:** grant only in a server-side, idempotent `ProcessReceipt` ([[Purchases and Receipts for Combat Cosmetics]]). Any paid random item needs numerical odds summing to 100% before purchase **and** a server-side `PolicyService` gate. Show prices with `GetProductInfoAsync`, because regional and Plus prices differ. Fill in the maturity questionnaire. Keep blood stylised.
> - **R6 catch:** the US 18+ DevEx bonus rate applies only to games that meet the R15 character requirements (LihFolk, citing Roblox's April 2026 announcement). An R6 game should model revenue at the standard rate.

Revised 2026-11-05: parry colour is an open decision (yellow/gold vs amber (255,170,40) vs blue); the colour named in this note is provisional until the single decision row in the open questions is settled.

Labels: **[Docs]** Roblox creator docs · **[LihFolk]** LihFolk vault, docs-checked Oct 2026 · **[Wiki]** game wiki, 2026-11-05 · **[Ours]** design rule or number, untested.

## 1. What to sell (and what never to sell)

| Category | Examples in your game | Fits combat? | Rules **[Ours]** |
|---|---|---|---|
| Weapon skins | Katana re-models, greatsword wraps, fist wraps | Yes | Same silhouette envelope as the base mesh (length ±5%, no extra blades or wider guards). Hitboxes come from `MoveDef`, never from the mesh |
| VFX skins / recolours | Fire slash → black flame, wind dash → petals | Yes, carefully | Identity layer only, inside the envelope (section 2) |
| Kill effects | Body dissolves into ink, petals, a lightning column after the kill | Yes | Play **after** the server confirms the death or grip. Max 2.5 s. Never hide the next enemy |
| Kill / death sounds | Stinger on kill, voice line on death | Yes | Curated list only. TSB and JJS let players paste audio IDs **[Wiki]**, which is a moderation risk and, per JJS's wiki, often fails on asset permissions |
| Finisher animations | Grip/execute variants | Yes | Same kill point and length bucket as the base clip; only the cosmetic tail varies ([[Death and Execution Animations]], [[Carry Grip and Execute]]) |
| Emotes | Taunts, idles, victory poses | Yes | Blocked while combat-tagged. No emote may lower or hide the silhouette mid-fight |
| Auras | Ambient body glow, footstep sparks | Out of combat | Dimmed to 20% or hidden while combat-tagged. Never reuse a status-effect colour ([[Persistent Body VFX on R6]], [[Status Effect VFX Language]]) |
| Titles, nameplates, banners | "Chime Champion S3", lineage banners | Yes | Earned titles stay earned-only. Never sell a ranked title |
| Convenience | Extra emote slots or pages, loadout presets, extra build saves | Yes | TSB (99 R$) and JJS (150 R$) sell extra emote slots **[Wiki]** |
| Character slots | Extra save files (Deepwoken sells slots for 200 R$, up to 100) **[Wiki]** | Borderline | Fine if a slot gives no power. In a permadeath game, more slots means more insurance. Price for that |
| **Never** | Stats, damage, cooldowns, extra lives in PvP, revives, rerolls with stat bonuses, early access to new kits in ranked, hidden information | No | See [[Monetisation in Roblox Combat Games]] for how players judge each of these |

## 2. Cosmetic VFX that never change readability

Readability is the product in a parry game. A skin that hides a startup frame is a paid cheat. Split every move's effect into three layers, built as separate template folders in the effect library ([[Building an Effect Library]]):

| Layer | Contents | Skinnable? | Who renders it |
|---|---|---|---|
| **L0 Telegraph** | Startup flash, unblockable/undodgeable glow, feint tell, parry and block flash, hit-confirm spark, guard-break burst, status icons, ult warning ring | **Never.** One standard version per move, the same on every screen | Every client, at full quality, even on Low settings ([[Graphics Quality and VFX Scaling]]) |
| **L1 Identity** | Weapon trail colour and texture, slash arc texture, secondary sparks and debris tint, dash trail | Yes, inside the envelope below | Every client, scaled by graphics setting |
| **L2 Flourish** | Kill effect, emote VFX, aura, victory pose, title flair | Free-form | Every client; hidden or dimmed in combat; "Others' cosmetics: All / Reduced / Off" setting |

**L1 envelope (enforce in a validation script at startup, like [[Validating Move Data at Startup]]) [Ours]:**
- **Timing:** emit time, lifetime and fade the same as the base, within ±10%. A skin may never start before the base's L0 tell or last past the move's recovery.
- **Size:** bounding box no bigger than the base. Particle `Size` and `Speed` are no higher than the base's.
- **Brightness:** `LightEmission` and `Brightness` no higher than the base, and no `Bloom`-driving whites near the L0 flash. A brighter skin washes out the telegraph ([[Color and Value for Readable VFX]]).
- **Reserved colours:** the hues the game uses for meaning (for example red for unblockable, gold for parry, blue-white for shock) are banned from L1 skins. Keep the reserved list next to [[Element Themes]].
- **Sound:** skin sounds replace only the "sweetener" layer. The impact transient and the parry ting stay standard ([[Hit Sound Layering Recipes]], [[Combat Mix and Priority]]).
- **Count:** at most as many emitters as the base, so skins don't break [[VFX Performance Budgets]].

**Accessibility switch:** "Show enemies with standard VFX" swaps every enemy's L1 to the base locally. It costs nothing to build once layers are separate, and it removes the "this skin is harder to read" argument.

**Ultimates and awakenings:** escalation layers ([[Ultimate VFX Escalation]]) such as cut-ins and wipes can carry a skin (portrait frame, ink colour), but the damage-window warning stays L0.

**Hitbox and hurtbox:** cosmetics must never touch hitbox or hurtbox geometry. Hitboxes come from move data ([[Hitbox Design]]); hurtboxes are server parts. Accessory skins get `CanQuery = false`, `CanTouch = false` and `Massless = true`, so they can't block raycasts or change physics.

## 3. Revenue pillars that stay fair

| Pillar | How | Roblox product | Notes |
|---|---|---|---|
| Cosmetic shop | Each item at a fixed price, in Robux or premium "Shards" | Developer products (repeatable) and an owned-items table in the profile | **No crates.** If you ever add one, follow section 5 |
| Battle pass | Free track plus premium track per season; premium is cosmetic | Developer product per season (a subscription is also allowed: docs say battle passes may be marketed as a subscription purchase) **[Docs]** | Premium unlock idempotent by receipt; retroactive tiers; every receipt resolves, even after the season ends **[LihFolk: Battle Pass and Season Design]** |
| Private servers | Paid or free, plus a host admin panel (dummies, cooldown toggles, damage multipliers) | Experience private-server setting; `game.PrivateServerId`, `game.PrivateServerOwnerId` | Plus members get unlimited paid private servers for free; creators get up to 100 R$ per subscriber per server on renewal (top 5 servers with 60+ minutes) **[LihFolk]**. Never let ranked run in a private server |
| Private-server admin pass | Extra panel commands, as in TSB's PS+ (499 R$) | Game pass | Fine, because it affects only private servers. TSB also puts a character behind PS+, playable only in private servers **[Wiki]** |
| Convenience passes | Emote slots, loadout pages, outfit-on-awakening (TSB 99 R$, JJS 100 R$) **[Wiki]** | Game passes | Check ownership with `UserOwnsGamePassAsync` on the server; cache per session |
| Subscription (optional) | Monthly Shards stipend plus a cosmetic-of-the-month | Experience subscription (minimum 49 R$, up to 50 per game, no mutually exclusive tiers) **[Docs]** | Same benefits on every platform; never revoke behind the scenes; stipend idempotent per UTC day **[Docs]**, **[LihFolk]** |

**Price ladder [Ours, rule of thumb]:** 49 to 99 R$ for emotes and small recolours, 149 to 299 R$ for weapon skins and kill effects, 399 to 799 R$ for finisher animations and full VFX sets, 499 to 999 R$ for premium pass bundles. Read the live price with `GetProductInfoAsync`; regional pricing is on by default for passes and Plus members pay 10 to 20% less **[LihFolk]**.

**Earnable path:** every cosmetic category should have some items earned through play: kill milestones like TSB's kill-gated cosmetics (Red Gloves at 25 kills up to capes at 2,800+) **[Wiki]**, JJS's cash earned from kills and quests (skins, emotes, victory flashes) **[Wiki]**, battle-pass free track, ranked titles. Earned cosmetics show skill, so they are worth more to players than bought ones. TSB removed its "unlock all kill cosmetics" pass in July 2024 **[Wiki]**.

## 4. Showing cosmetics in a fight: server rules

- The server owns the loadout. The equip remote checks ownership, slot and combat tag, then sets a player attribute. Clients read the attribute and render ([[Purchases and Receipts for Combat Cosmetics]]).
- Don't allow loadout changes while combat-tagged ([[Combat Tagging and Combat Logging]]). A mid-fight skin swap is a readability attack.
- Kill effects start from the server's death or grip-complete event, never from client-side prediction ([[Client Prediction of Combat Feedback]]).
- In **ranked**, add a server option to force L1 to standard for both players. Some players want this, and it closes the debate.

## 5. Policy you must follow

| Topic | Rule | Source |
|---|---|---|
| Granting | Only in `MarketplaceService.ProcessReceipt` (or `BindReceiptHandler`), set by **one** server script. `PromptProductPurchaseFinished` does not confirm a purchase | **[Docs]**, **[LihFolk]** |
| Paid random items | Anything random bought with Robux **or with currency bought with Robux** (keys, re-roll tokens, spin tickets). Show every outcome with numerical odds totalling 100% before purchase. A long list may sit behind a labelled "Info"/"Details" button; a bare (i) icon is not enough. Odds-modifying items must state their numerical effect, and displayed odds must update while they are active | **[Docs]** paid-random-items page; clarified May 26, 2026 **[LihFolk]** |
| Restricted players | `PolicyService:GetPolicyInfoForPlayerAsync` → `ArePaidRandomItemsRestricted`: offer a free path, a fixed disclosed order, direct purchase at expected value, hide, block, or keep them out. `IsPaidItemTradingAllowed` false → no trading of paid items. **Fail closed** if the call errors | **[Docs]**, **[LihFolk: Regional Compliance]** |
| Regional pricing | Passes on by default; developer products opt-in and require `GetUsersPriceLevelsAsync` checks on gifts and trades | **[LihFolk]**, **[Docs]** |
| Subscriptions | No tiers of the same benefit; same benefits on all platforms; no extra tasks to unlock paid benefits (battle passes exempt) | **[Docs]** |
| Age and maturity | Games without maturity info can't be played at all. Strong violence and heavy realistic blood are age-verified 18+; keep anime blood and gore cosmetics stylised so a "gore" kill effect doesn't raise the label | **[LihFolk: Policy and Age Rules 2026]** |
| Chat and text | Titles or banners with player-written text must be filtered and rate-limited (one non-chat submission per minute) | **[LihFolk]** |

Our stance: **no paid random items at launch.** Direct purchase removes the disclosure, policy-gate and restricted-path work, and nobody can call a fixed-price skin gambling.

## Common mistakes
- Skins that change trail length or weapon silhouette, so reach looks longer or shorter than the hitbox.
- A bright or red-hued VFX skin that hides the unblockable tell. In a parry game that's paying for an advantage.
- Kill effects that start on predicted death, then play on players who survived.
- Auras and emotes active mid-fight (stance hiding, visual noise in 2v2).
- Free-text kill-sound IDs: moderation risk, and asset-permission failures.
- Selling "early access" to new kits that are allowed in ranked.
- A Robux → Shards → crate path with no odds and no `PolicyService` gate. The indirect path counts.
- Hard-coded prices in the shop UI (wrong for regional and Plus players).
- Battle-pass premium refused because the receipt arrived after the season ended.
- Modelling revenue with the US 18+ DevEx rate in an R6 game.

## Checklist
- [ ] Every move's effect split into L0 telegraph / L1 identity / L2 flourish folders.
- [ ] L1 envelope validator runs at startup (timing, size, brightness, reserved hues, emitter count).
- [ ] "Standard VFX for enemies" and "Others' cosmetics" settings work.
- [ ] Weapon-skin silhouette check against the base mesh; accessories `CanQuery/CanTouch = false`, `Massless`.
- [ ] Loadout changes blocked while combat-tagged; kill effects fire from server death/grip events.
- [ ] Every category has earnable items; ranked titles are never sold.
- [ ] Receipts handled per [[Purchases and Receipts for Combat Cosmetics]]; prices read with `GetProductInfoAsync`.
- [ ] No paid random items, or full odds disclosure plus a fail-closed server `PolicyService` gate.
- [ ] Private servers excluded from ranked and rewards farming.
- [ ] Maturity questionnaire filled; gore cosmetics stylised.

## Sources
- Roblox creator docs: [Paid random items](https://create.roblox.com/docs/production/monetization/paid-random-items) (scope, odds format, rounding, restricted treatments, trading), [Subscriptions](https://create.roblox.com/docs/production/monetization/subscriptions) (49 R$ minimum, 50 per game, no tiers, battle-pass exemption), [MarketplaceService reference](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) (ProcessReceipt, BindReceiptHandler, GetUsersPriceLevelsAsync, UserOwnsGamePassAsync); read from the Roblox/creator-docs repository on 2026-11-05.
- LihFolk Vault V2: Developer Products and ProcessReceipt; Regional Compliance - Paid Random Items and Country Rules; Paid Random Items and Odds Disclosure in Practice; Policy and Age Rules 2026; Subscriptions and Premium Payouts; Discovery and Monetization Changes 2025-2026 (Plus private-server payout, US 18+ rate and its R15 requirement); Pricing and Store Design; Battle Pass and Season Design; Teardown - Arsenal (kill effects and announcers as cosmetics).
- Fandom wikis via api.php, 2026-11-05: [TSB Gamepasses](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Gamepasses), [TSB Cosmetics](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Cosmetics), [TSB Special Cosmetics+](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Special_Cosmetics%2B_Gamepass), [TSB Private Server+](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Private_Server%2B_Gamepass), [JJS Gamepasses](https://jujutsu-shenanigans.fandom.com/wiki/Gamepasses), [JJS Shop](https://jujutsu-shenanigans.fandom.com/wiki/Shop), [Deepwoken Character Slots](https://deepwoken.fandom.com/wiki/Character_Slots).

Related: [[Monetisation in Roblox Combat Games]] · [[Purchases and Receipts for Combat Cosmetics]] · [[Building an Effect Library]] · [[Ultimate VFX Escalation]] · [[Color and Value for Readable VFX]] · [[Special Moment Feedback Tiers]] · [[Seasons Tiers and Leaderboards]] · [[Game Feel MOC]]

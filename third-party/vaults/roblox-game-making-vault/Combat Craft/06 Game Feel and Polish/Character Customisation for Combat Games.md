---
tags: [character-customisation, character-creation, races, aspects, art-direction, anime, r6, clothing-templates, team-identity, clans, readability, deepwoken, roblox]
source_confidence: medium (Deepwoken creation and aspect facts from the Deepwoken wiki via MediaWiki API on 2026-11-05; classic clothing template layout from common Roblox practice; art-direction numbers rule of thumb, partly from the LihFolk readability notes; Highlight facts from Roblox docs)
updated: 2026-11-05
---
# Character Customisation for Combat Games

> [!tldr]
> - Give players **identity in the slots that don't carry combat information**: head-top (hair, horns, ears), face, colour blocks on shirt and pants, a name. Keep **pose, weapon and outline** for gameplay ([[R6 Silhouette and Readability]]).
> - Deepwoken is the model: the game builds your character (random **Aspect** with body colour variant and features such as ears, horns or masks; body Lean/Regular/Large; eyes and markings) but **keeps your Roblox hair**, and offers a Barber and dyes later. Identity is rich, yet everyone stays inside one readable shape.
> - Race or aspect features belong **on the head**, inside the honesty envelope, and must never look like a status effect or a weapon. Stat bonuses, if any, stay tiny (Deepwoken: +2 and +3, under the attribute cap).
> - Anime on R6 means **big, few-clump hair, bold 2 to 3 colour clothing blocks, faces that read only up close**, and a darker lower body.
> - Team and clan markers need **shape plus colour**, sit at **chest or upper-arm height**, come from a small palette that avoids status and telegraph hues, and ally outlines are **local to your own screen**.

Labels: **[Wiki]** Deepwoken wiki · **[Docs]** Roblox docs · **[Rule of thumb]** · **[Observed]** footage, unverified.

The server side (filtering the player's avatar) is in [[Avatar Filtering for Fair Combat]]. How each game handles avatars is in [[Avatars in Roblox Combat Games]].

## 1. Three customisation models

| Model | What the player controls | Readability | Identity | Fits us? |
|---|---|---|---|---|
| **Avatar pass-through** (TSB, JJS style) | Their whole Roblox look, forced to R6 | Weakest (needs a strong filter) | Highest, no work | Yes, with the filter |
| **Hybrid** (Deepwoken style) | Game-made body, race features, face, colours; keep their hair | Strong | High, and in-world | **Best target** for a Deepwoken-style game |
| **Fixed heroes** (fighting games, uniforms) | Choose a character or skin | Strongest | Low unless skins | Only for a ranked or tournament mode ([[Normalised PvP Modes]]) |

Our StarterCharacter plus filtered HumanoidDescription is already pass-through with a filter. Moving towards the hybrid means: replace more slots with game-made choices, keep hair, and store choices as data.

## 2. What Deepwoken does (from the wiki)

- **Aspects** (renamed from "races" in December 2024) are human subtypes with animal traits. Each character slot gets a **random** aspect; a reroll costs **150 Robux**, and you may keep the new one or go back to the previous one until you leave creation **[Wiki]**.
- Each aspect gives a small attribute bonus (two stats, +2 and +3) and an innate talent. Since a February 2026 update, the bonus can no longer push past the 100 attribute cap **[Wiki]**. Gameplay perks are mostly utility (Felinor climbing and stealth, Gremor compass and less starvation, Vesperian regenerating armour) **[Wiki]**.
- **Visual features by aspect** **[Wiki]**: Felinor cat ears; Gremor deer horns; Capra horns, goat eyes and skull masks; Vesperian an organic white mask and dark skin. Each aspect has named colour variants (for example Felinor Leopard, Lynx, Panther, Sphynx).
- **Appearance editor** **[Wiki]**: Body (torso Lean, Regular or Large; aspect variant colour with a light-to-dark slider), Face (eyes, face markings, aspect markings), Aspect Features (hats, masks, ears that come with the aspect), Hair (your Roblox hair by default, or Roblox hair ids).
- **Later changes** **[Wiki]**: a Barber NPC edits appearance (name changes cost an in-game currency); dyes recolour hair within the variant's colours; age is purely cosmetic (wrinkles, greying hair; some aspect accessories change with age).
- Deepwoken's universe reports `MorphToR15` in the public games API, but its characters are game-built, so that setting says little about the rig players see **[Measured, API 2026-11-05]**.

**Take:** the game owns the outline and the colour range; the player owns hair and choices inside it. Race features cluster on the head, the best-read silhouette slot. Customisation continues in the world (Barber, dyes), which keeps identity tied to play.

**Leave:** paid random rerolls of a stat-bearing aspect. That is a paid random item that touches power ([[Monetisation in Roblox Combat Games]], [[Progression vs Skill in PvP]]). If aspects have stats, let players pick or reroll with earned currency.

## 3. Designing races or aspects for PvP

| Rule | Why |
|---|---|
| Features on the head (ears, horns, crests, masks), inside the envelope (+1.5 studs top, +0.75 sides) | Head-top is the free silhouette slot; nothing covers the arms |
| No tails, wings or back fins longer than about 1 stud | They hide arm swings and change the outline from behind ([[R6 Silhouette and Readability]]) |
| Never use a reserved hue or glow on a feature | Glowing red horns read as hyperarmor ([[Status Effect VFX Language]]) |
| Body colour variants within the clamp (value 0.12 to 0.95) | No race should be harder to see on dark maps |
| Body type (Lean, Regular, Large) changes the **mesh only**, at most about ±10% width; the hurtbox stays the same R6 box | Bigger visuals must not mean a bigger or smaller target |
| Stats small or none; utility perks over combat perks | Race choice should not decide fights |
| Features are `CanQuery = false` game items (`GameItem = true`) | They can't become hurtboxes ([[Avatar Filtering for Fair Combat]]) |
| Each race has one strong, distinct head shape | Roster test: lay all races out black-filled at 30 studs |

## 4. Anime art direction on R6

### Faces
- R6 heads are a 2 × 1 × 1 block with a face Decal. At 20 studs a head is about 39 px tall on a 1080p screen, so a face is about 30 px wide **[Derived]**. Read faces only up close and in cinematics ([[Spectating and Kill Cams]]).
- Anime face rules for readability: eyes 1.5 to 3 times realistic size, thick dark upper lash line, high-contrast irises, a small mouth **[Rule of thumb, LihFolk proportion notes]**.
- Offer a curated face list (classic face ids or game Decals). Never put state on faces (no "stunned" face swap the opponent is meant to read).

### Hair
- Hair is the anime silhouette signature. Prefer **few big clumps** over many thin spikes: thin spikes vanish past 30 studs, clumps survive.
- Keep hair mass within the envelope: up to about 1.5 studs above the head, under 0.75 studs past the shoulders, and no long ponytails that swing across the arms.
- Hair colour is a main identity block. Bright anime hair is fine, but avoid the exact element hues your VFX use at full saturation ([[Color and Value for Readable VFX]]).
- Store hair as a game id from a curated list or as an allowed Roblox hair accessory id. Re-check the allowlist on load.

### Clothing (classic templates)
- R6's outfit layer is the classic **Shirt** and **Pants** (a 585 × 559 px template; the torso front is a 128 × 128 px region and each arm face 64 × 128) **[Rule of thumb, common Roblox template layout; check against the current template]**. Layered clothing generally doesn't render on R6 ([[Avatar Filtering for Fair Combat]]).
- At 20 studs the torso is about 77 px tall on screen, so template detail smaller than 2 to 3 template pixels is lost **[Derived]**. Design in **2 to 3 colour blocks** with a few painted dark edges for a cel-shaded look.
- **Value gradient:** lighter shirt, darker pants and boots (TF2's darker lower body) ([[R6 Silhouette and Readability]]).
- **Painted fake 3D** (folds, belts, sleeve cuffs) adds anime character without changing the outline.
- Game-made outfits and armour sets follow the same rules. Armour pieces are welded game items that stay inside the envelope; shoulder pads under about 0.3 studs past the arm.

### Weapons are part of the silhouette
The held weapon is question 3 of the read order. Weapon skins must keep the base weapon's silhouette envelope so reach reads honestly ([[Cosmetic Monetisation for Combat Games]], [[Weapon Classes Overview]]).

## 5. Team, party and clan identity

| Marker | Where | Reads at | Pros | Cons |
|---|---|---|---|---|
| Armband (welded game part) | Upper left arm | 30 studs (colour) | Cheap, on the arm the eye already watches | Small; colour-only unless shaped |
| Sash or tabard stripe | Torso front and back | 30 to 60 studs | Large colour block, TF2-style chest placement | Covers shirt identity |
| Back emblem (Decal on the Torso back face) | Torso back | 20 studs | Clan crest; shape and colour | Only seen from behind |
| Nameplate colour | Overhead BillboardGui | Any (capped) | Exact | Clutter; see [[Health and Posture Bars - Implementation]] |
| Ally outline (`Highlight`, local) | Whole body, your screen only | Any | Instant friend/foe | 255 limit; mobile cost; never on enemies through walls |
| Team cape (game item) | Back | 60 studs | Very readable | Hides arm swing from behind; keep short |

Rules:
- **Shape plus colour.** Each clan colour pairs with a crest shape so colour-blind players can tell them apart.
- **Small palette.** 6 to 8 clan colours, none equal to a status, telegraph or element hue ([[Status Effect VFX Language]], [[Deepwoken Mantra VFX Language]]).
- **Allies marked on your screen only.** A client-side `Highlight` on party members with `DepthMode` Occluded, `FillTransparency` 1 and an ally `OutlineColor` (pool them; toggle transparency rather than creating and destroying) **[Docs: Highlighting]**. Never mark enemies with AlwaysOnTop ([[Screen Effects]]).
- **Friendly fire rules depend on this.** If allies can't be told apart in a brawl, ally-safe AoE feels random ([[Friendly Fire and AoE Rules]], [[Team Fights and Outnumbered Combat]]).
- **Clan markers are game items**, created by the server from clan data, tagged `GameItem`, `CanQuery = false`.

## 6. Storing choices

- Store **small ids into curated lists**, not raw asset ids or instances: `{ v = 1, aspect = "Gremor", variant = 3, shade = 0.4, body = "Lean", eyes = 7, markings = 2, hairId = 123, hairDye = 5 }`. Rebuild the description on load.
- The creation remote sends **indices only**. The server checks each index is in range and unlocked, rate-limits the remote, and builds the description itself ([[Anti-Exploit for Combat]]).
- If any choice is sold, it goes through receipts like any cosmetic ([[Purchases and Receipts for Combat Cosmetics]]).

## Common mistakes

- Selling or rolling race features that change the outline (wings, big tails) in a PvP game.
- Race features in reserved colours or glowing.
- Body types that change the hurtbox.
- Fine detail on clothing templates that nobody sees past 15 studs.
- Hair with dozens of thin spikes, or ponytails that swing across the arms.
- Colour-only team markers, or clan colours that match status effects.
- Enemy outlines visible through walls.
- Trusting asset ids sent by the client at character creation.

## Checklist

- [ ] Customisation model chosen (pass-through with filter now, hybrid as the target).
- [ ] Race or aspect features on the head, inside the envelope, no reserved hues, game items.
- [ ] Body types change the mesh only; the hurtbox is fixed.
- [ ] Curated face, hair and outfit lists with an allowlist check on load.
- [ ] Clothing templates: 2 to 3 blocks, darker lower body, no sub-3-pixel detail.
- [ ] Clan palette of 6 to 8 colours plus crest shapes; ally outline local only.
- [ ] Choices stored as versioned index tables; creation remote validated and rate-limited.

## Related

[[Game Feel MOC]] · [[R6 Silhouette and Readability]] · [[Avatar Filtering for Fair Combat]] · [[Avatars in Roblox Combat Games]] · [[Cosmetic Monetisation for Combat Games]] · [[Deepwoken Builds and Progression]] · [[Deepwoken Combat Breakdown]] · [[Team Fights and Outnumbered Combat]] · [[Status Effect VFX Language]] · [[Posing and Silhouette on R6]]

## Sources

- Deepwoken Wiki, Aspects (redirect from Races): random aspect, 150 Robux reroll, attribute bonuses and cap change, hair from the Roblox avatar, Barber and dyes, renaming history (MediaWiki API, 2026-11-05): https://deepwoken.fandom.com/wiki/Aspects
- Deepwoken Wiki, Character Creation: appearance editor (Body Lean/Regular/Large and variant slider, Face, Aspect Features, Hair), age tiers (MediaWiki API, 2026-11-05): https://deepwoken.fandom.com/wiki/Character_Creation
- Deepwoken Wiki, Felinor, Gremor, Capra, Vesperian (appearance fields and traits) and Barber (MediaWiki API, 2026-11-05): https://deepwoken.fandom.com/wiki/Felinor
- Roblox public games API (universeAvatarType for Deepwoken), queried 2026-11-05: https://games.roblox.com/v1/games?universeIds=1359573625
- Roblox docs, Highlighting: https://create.roblox.com/docs/effects/highlighting
- Game Developer, "In-Depth: How Valve Makes Art To Enhance Gameplay" (team colour first, darker lower body, chest detail): https://www.gamedeveloper.com/art/in-depth-how-valve-makes-art-to-enhance-gameplay
- LihFolk Vault V2: Proportion Exaggeration and Gameplay Distance (eye and head exaggeration); Shape Language and Silhouette Testing (roster test); HumanoidDescription and Outfit Systems (uniform merge rules, outfits as versioned data)

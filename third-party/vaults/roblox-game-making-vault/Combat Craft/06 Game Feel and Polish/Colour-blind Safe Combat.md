---
tags: [game-feel, accessibility, colour-blindness, cvd, palette, status-effects, elements, vfx, hud, roblox, pvp]
source_confidence: medium (simulation is Machado et al. 2009 full-severity matrices plus Oklab distance, computed 2026-11-05 on this vault's palette; thresholds are rule of thumb from LihFolk "Colour-Blind Safe Design"; XAG 103 and GAG for the design rules; simulation is a screening tool, not a substitute for testing with colour-blind players)
updated: 2026-11-05
---
# Colour-blind Safe Combat

> [!tldr]
> - **Ran the numbers on this vault's palette.** Of the 15 status colours in [[Status Effect VFX Language]], dozens of pairs fall below a "small signal" distance under at least one simulated deficiency. That's expected: 15 hues can't all stay apart for every eye, so **colour can only confirm a read that shape, location and motion already give**.
> - **One real bug, for every player:** stun/daze stars (255,230,140) and Shield (255,230,150) are **the same colour** (Oklab distance 0.01, even with normal vision). The "reserved" stun gold isn't reserved. Move Shield to a silver-white (235,240,255) outline. Lightning-yellow and Light/holy collide with stun gold in the same way.
> - **Deuteranopia hits the fire side:** the old Burn (255,140,30) vs Poison dropped from 0.23 to 0.07, and vs the hyperarmor red rim to 0.11. Burn now follows the fire token, ember (255,95,20): Poison deutan 0.13, but the rim is 0.04 (tritan), so the rim's pulse and Burn's rising flames carry that pair. **Tritanopia hits the pale side:** Freeze vs Haste 0.03, Chill vs Regen 0.03, Slow vs Silence 0.04.
> - **Fix in this order:** (1) shape + location + motion per status (already the vault rule), (2) separate *lightness* for pairs that can appear on the same body, (3) a **palette preset** (Protan/Deutan, Tritan) swapping a few body hues and the HUD tokens, (4) free colour pickers for the few team/ally/enemy colours.
> - Roblox has **no channel-mixing screen filter**. `ColorCorrectionEffect` (Brightness, Contrast, Saturation, TintColor) can't remap red to blue, and it doesn't touch `ScreenGui`s. Palette modes have to be **data**: theme tables applied at load, as [[Element Themes]] already does.

Revised 2026-11-05: audit re-run on the element tokens moved in [[Forge Elemental Variants]] (fire ember (255,95,20), lightning periwinkle (150,160,255), metal gunmetal (95,100,115), blood (130,0,20), shadow rim (190,60,255), wind white at the feet, Shatter core pure white) and on the status choices in [[Status Effect VFX Language]] §2.1 (Burn follows fire, Bleed stays, Shock follows lightning). §3 now shows the current values, with the parry candidates added. §4: the Chill/Shock proposal is replaced (the proposed Chill (110,190,255) is 0.01 from the blue parry candidate), Burn gets a row, and the Protan/Deutan preset no longer swaps Burn to amber (255,170,0), which is 0.00 from the amber parry candidate.

Labels: **[Computed]** this note's simulation · **[Docs]** · **[XAG]** Xbox Accessibility Guidelines · **[GAG]** Game Accessibility Guidelines · **[LihFolk]** · **[Rule of thumb]**.

## 1. Who and what

- Roblox's accessibility page cites more than 5% of people with some colour blindness **[Docs]**. The usual figure is about 8% of men and 0.5% of women with red-green deficiency **[LihFolk]**. In a 20-player server, expect one or two.
- **Protan** (red cones) and **deutan** (green cones) both merge red, orange, brown, olive and green. Protan also darkens reds, so a red rim can vanish on a dark map. **Tritan** (blue cones, rare) merges blue with green and yellow with pink and pale violet **[LihFolk]**.
- Combat creates the worst conditions for CVD: signals are **small** (particles, 1 px outlines, status pips), **brief** (0.2 s flashes) and **far apart** (an icon in the HUD corner, an effect on a body 30 studs away) **[LihFolk]**.
- XAG 103 says colour must never be the only channel for critical information, and if colour is unavoidable the player should be able to pick presets or free colours. Cataracts also shift colour perception and are more common than colour blindness **[XAG]**.

## 2. Method (reproducible)

1. Linearise sRGB, multiply by the Machado 2009 full-severity matrix for protan, deutan and tritan, clamp to 0–1.
2. Convert to Oklab (Ottosson 2020) and take the Euclidean distance between the two colours. Also note the lightness difference `dL`, which survives every deficiency, achromatopsia included.
3. Thresholds **[LihFolk, rule of thumb]**: 0.08 for big adjacent patches, **0.15 for small or separated signals** (particles, pips), and **0.20 plus a non-colour channel** for critical reads. `dL ≥ 0.15` passes even in greyscale.

```python
# Core of the audit (Python). Matrices: Machado et al. 2009, severity 1.0.
SIMS = {"protan": [0.152286,1.052583,-0.204868, 0.114503,0.786281,0.099216, -0.003882,-0.048116,1.051998],
        "deutan": [0.367322,0.860646,-0.227968, 0.280085,0.672501,0.047413, -0.011820,0.042940,0.968881],
        "tritan": [1.255528,-0.076749,-0.178779, -0.078411,0.930809,0.147602, 0.004733,0.691367,0.303900]}
# lin(): sRGB -> linear; oklab(): Ottosson 2020; distance = Euclidean in Oklab.
```

The same pipeline exists as a strict Luau `PaletteAudit` in LihFolk "Colour-Blind Safe Design". Run it on the style module's tokens in CI.

## 3. Results: the vault palette as written

Body colours from [[Status Effect VFX Language]] and [[Element Themes]], current values (re-run 2026-11-05). Hyperarmor rim assumed (255,40,40), because the vault never gives it an RGB value. Parry candidates (decision C1, [[Decisions Digest#Combat rules]]): amber (255,170,40), gold (255,215,40), blue (100,190,255). Block steel (150,165,190). N = normal vision. **Bold** = below 0.15.

| Pair (can share a screen) | N | Protan | Deutan | Tritan | dL | Verdict |
|---|---|---|---|---|---|---|
| Stun stars vs Shield | **0.01** | **0.01** | **0.01** | **0.00** | 0.00 | Same colour. Fix for everyone |
| Lightning yellow vs Stun stars | **0.05** | **0.05** | **0.04** | **0.01** | 0.01 | Yellow lightning **banned** (2026-11-05); lightning is periwinkle |
| Lightning yellow vs Light/holy | **0.06** | **0.06** | **0.05** | **0.01** | 0.01 | Moot once yellow lightning is banned; the gold owner is C5 |
| Burn (ember (255,95,20)) vs Poison | 0.31 | 0.26 | **0.13** | 0.33 | 0.14 | Deutan close (old Burn: **0.07**); the Protan/Deutan preset's magenta Poison gives 0.27 / 0.25 |
| Burn (ember) vs Hyperarmor rim | **0.08** | **0.09** | **0.05** | **0.04** | 0.05 | Close for everyone. Old Burn was 0.17 / 0.18 / 0.11 / 0.13, but its (230,60,10) red end was 0.05 / 0.02 / 0.03 / 0.01. Carried by the rim's pulse and outline vs rising flames on the legs; Burn never claims the Highlight |
| Burn (ember) vs amber parry candidate | 0.16 | 0.17 | **0.11** | 0.17 | 0.11 | Old Burn (255,140,30) was **0.07 / 0.07 / 0.05 / 0.07**: the reason fire and Burn moved |
| Bleed vs Hyperarmor rim | 0.18 | 0.15 | 0.18 | **0.14** | 0.17 | Lightness carries it (Bleed kept at (170,10,25)) |
| Burn (ember) vs Bleed | 0.23 | 0.23 | 0.23 | 0.16 | 0.22 | Safe |
| Blood attack (130,0,20) vs Bleed | **0.09** | **0.07** | **0.09** | **0.10** | 0.09 | Location: one spatter at the contact point vs drips from the struck limb |
| Armour-break glints (255,150,60) vs amber candidate | **0.05** | **0.05** | **0.04** | **0.05** | 0.03 | Unresolved; counts against amber in C1 |
| Shield vs Regen | 0.15 | **0.02** | **0.08** | 0.17 | 0.06 | Protan failure |
| Poison vs Regen | **0.10** | **0.10** | **0.10** | **0.10** | 0.04 | Close for everyone |
| Chill vs Shock (periwinkle) | 0.16 | 0.16 | 0.15 | **0.13** | 0.12 | Was 0.07 / 0.06 / 0.07 / 0.06 with Shock (120,200,255) |
| Lightning / Shock (150,160,255) vs blue candidate | **0.09** | **0.07** | **0.04** | **0.08** | 0.04 | Arcs and zigzags vs a star and ring at the weapons; the old (120,200,255) was 0.03 |
| Ice / Chill (150,220,255) vs blue candidate | **0.10** | **0.09** | **0.11** | **0.09** | 0.09 | Shards and sinking mist vs a ring at the weapons |
| Proposed Chill (110,190,255) vs blue candidate | **0.01** | **0.00** | **0.01** | **0.00** | 0.00 | Same colour: the first §4 Chill proposal is withdrawn |
| Metal gunmetal (95,100,115) vs block steel | 0.21 | 0.22 | 0.21 | 0.21 | 0.21 | Safe (the old Ironsing grey (170,175,185): **0.04**) |
| Wind (190,255,230) vs Haste | **0.00** | **0.00** | **0.00** | **0.00** | 0.00 | Same colour: wind is white at the feet, Haste owns teal there |
| Shadow rim (190,60,255) vs Silence (140,110,190) | 0.16 | **0.11** | **0.11** | **0.10** | 0.03 | vs the proposed Silence (175,95,235): **0.07 / 0.03 / 0.05 / 0.04**. Ink at the contact point vs a ring on the neck |
| Shatter core white vs Shield | **0.05** | **0.05** | **0.05** | **0.05** | 0.04 | Better than the old (230,245,255) (0.01); tiny, ≤ 3 frames, never an outline |
| Freeze vs Haste | **0.06** | **0.05** | **0.05** | **0.03** | 0.02 | Tritan worst |
| Slow vs Silence | **0.07** | **0.06** | **0.06** | **0.04** | 0.04 | Close for everyone |
| Dark crimson vs Earth (elements) | 0.17 | **0.13** | **0.03** | 0.15 | 0.04 | Deutan failure; resolved, dark is violet only |
| Dark crimson vs Bleed | **0.07** | **0.06** | **0.07** | **0.07** | 0.07 | A crimson dark element reads as blood; resolved, dark is violet only |

Lightness cluster **[Computed]**: Freeze, Stun, Haste, Shield, Regen, Chill and Poison all sit at Oklab L 0.83–0.95. **Lightness can't split the pale buffs and CC**, so they depend entirely on shape and motion.

## 4. Proposed defaults and a CVD preset

Changes to the default palette (rule of thumb; re-run the audit after any change) **[Computed]**:

| Token | Was | Proposed | Why | Result |
|---|---|---|---|---|
| Shield | (255,230,150) | **(235,240,255)** silver-white, outline only | Frees gold for stun | Stun vs Shield 0.01 → 0.14 (tritan 0.07; shape carries it: orbiting stars vs a shell outline) |
| Regen | (120,240,160) | (60,220,120) deeper mint | Away from Shield and stun | Shield vs Regen protan 0.02 → 0.18 |
| Silence | (140,110,190) | (175,95,235) saturated violet | Away from Slow's grey-violet | Slow vs Silence 0.07 → 0.17 (tritan 0.10). **Caution (2026-11-05):** 0.03 (protan) from the shadow rim (190,60,255); location carries it (neck ring vs contact-point ink) |
| Chill / Shock | (150,220,255) / (120,200,255) | **Chill stays (150,220,255); Shock → periwinkle (150,160,255)**, the lightning token (revised 2026-11-05) | The first proposal, (110,190,255) / (170,225,255), put Chill 0.01 from the blue parry candidate and Shock 0.03 from the ice body | 0.07 → 0.13 (tritan), 0.16 normal |
| Burn | (255,140,30) → (230,60,10) | **ember (255,95,20)**, single colour (2026-11-05) | Follows the fire token; off the amber candidate; the red end sat on the hyperarmor rim | amber 0.07 → 0.16 (deutan 0.11); Poison deutan 0.07 → 0.13; rim 0.08 (tritan 0.04), carried by pulse vs rising flames |
| Dark element | crimson variant | **violet only** | Crimson collides with bleed and earth | n/a |

**Protan/Deutan preset** (swap at load): Poison → **magenta** (215,60,200). Burn vs Poison is then 0.27 protan / 0.25 deutan with the ember Burn. Keep Poison's bubble-pop motion. *Revised 2026-11-05:* the preset no longer swaps Burn to amber (255,170,0). That swap is 0.00 from the amber parry candidate, and with ember Burn and magenta Poison it isn't needed. Magenta poison then sits near Silence (protan 0.06), but those two differ in location (torso bubbles vs a neck ring).

**Tritan preset:** move Haste off pale teal to warm white streaks, and give Freeze the strongest outline. The tritan collisions are all pale-vs-pale, so lightness and outline weight help more than hue.

**Never swap:** the white hit flash, the hyperarmor *pulse* (the colour may change; the pulse may not), or anything another player relies on reading the same way. A palette preset changes what **you** see. It must not change gameplay timing or VFX size.

## 5. Shape and pattern redundancy (the real fix)

| Signal | Non-colour channel | Source |
|---|---|---|
| Status on a body | Shape + body location + motion direction per status (flames rise on legs, drips fall from a limb, stars orbit the head, ring on the neck) | [[Status Effect VFX Language]] |
| Status icon | Same silhouette as the body VFX; **border shape** by class (angular = DoT, CC border = hard CC, round = buff) | [[Cooldown and Status Display]] |
| Hit / block / parry | Different spark shape and size, different sound, block = dull, parry = bright ring + clash | [[Color and Value for Readable VFX]] |
| Hyperarmor | **Pulsing rim**, not a colour fill | [[Deepwoken Mantra VFX Language]] |
| Unblockable / grab tell | Glyph shape (Deepwoken-style) + a distinct sound, never a red tint alone | [[Boss Telegraphs and Fairness]] |
| Posture shaky | Red **and** outline pulse **and** shaking-arms animation | [[Combat HUD Design]] |
| Team / party | Blue vs orange **plus** an emblem or overhead marker; local ally outline thicker than enemy outline | [[Character Customisation for Combat Games]] |
| Health bar | Lightness steps and 20% segment ticks, not a green→red gradient | [[Health and Posture Bars - Implementation]] |
| Ground hazards | Edge pattern (dashed ring = will explode, solid = active) | [[Boss Telegraphs and Fairness]] |

The **greyscale test** (a `ColorCorrectionEffect` with `Saturation = -1` in Studio) is the cheapest check for this table. If every row still reads, the CVD presets only need to polish.

## 6. Roblox implementation notes

- **Palette as data.** Extend the `ElementTheme` table from [[Element Themes]] with optional per-mode overrides (`themes.Fire.cvd.deutan = { body = ... }`). Bake themed templates at load, once per mode in use, and rebuild the pool when the player switches mode. Don't recolour live emitters on every hit.
- **HUD tokens in one style module.** Status icon tints, team colours and posture colours are read from it. Switching preset updates the tokens and fires one change signal.
- **`Highlight`:** both `FillColor` and `OutlineColor` exist. Put the identity in a fill at modest transparency, not only in a thin outline **[LihFolk]**. Respect the client Highlight limit ([[Screen Effects]]).
- **Particles under coloured lighting:** set `LightInfluence = 0` on status VFX so a red-lit arena doesn't turn every status orange ([[Color and Value for Readable VFX]]).
- **No full-screen filter.** A CVD "simulation filter" is a design tool, not a player feature, and Roblox can't do a channel-mix post effect anyway. XAG also warns that simulation doesn't replace testing with colour-blind players **[XAG]**.

## Common mistakes

- Calling a colour "reserved" without checking every other token: Shield copied stun's gold.
- Fixing CVD with one global "colour-blind mode" filter instead of per-signal redundancy.
- Picking a CVD palette by eye on a big swatch sheet. Statuses are small particles seen for a moment, so use the 0.15 small-signal threshold.
- Swapping hues in a preset but forgetting the UI icon, so body and icon no longer match.
- Red vs green team colours, or red enemy outlines on dark maps (protan players see darker reds).
- Treating tritan as negligible. It's rare, but this palette's pale buffs and CC fail there first.

## Checklist

- [ ] Audit script run on all status, element, HUD and team tokens. Critical pairs ≥ 0.20 under every simulation or carried by shape.
- [ ] Shield moved off stun gold; one element owns gold; the dark element is violet, not crimson.
- [ ] Audit re-run when C1 (parry colour) is decided: amber sits 0.11-0.16 from Burn and 0.05 from the armour-break glints; blue sits 0.04 (deutan) from lightning and 0.09-0.10 from ice and Chill.
- [ ] Every status passes the greyscale test at 40 studs (shape + location + motion).
- [ ] Protan/Deutan and Tritan presets as theme data; body VFX, icon and HUD switch together.
- [ ] Free colour choice for team, ally and enemy markers.
- [ ] Tested with at least one colour-blind player per deficiency type available.

## Sources

- Machado, Oliveira and Fernandes (2009), "A Physiologically-based Model for Simulation of Color Vision Deficiency" (matrices as reproduced in LihFolk); Björn Ottosson (2020), Oklab definition. Computation run locally 2026-11-05.
- Microsoft, XAG 103 Additional channels for visual and audio cues (colour never alone, presets or free colour, simulation doesn't replace player testing, Forza Horizon 4 CVD presets, Black Ops Cold War map colour pickers): https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103
- Game Accessibility Guidelines, "Ensure no essential information is conveyed by a fixed colour alone": https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-a-colour-alone/
- Roblox docs, Accessibility guidelines (colour non-reliance, >5% colour blind): https://create.roblox.com/docs/production/publishing/accessibility
- LihFolk Vault V2: "Colour-Blind Safe Design" (pipeline, thresholds, PaletteAudit), "Colourblind Palettes Text Size and Tooltips"

Related: [[Audio and Visual Cue Redundancy]] · [[Accessibility Settings Menu for Combat Games]] · [[Combining Status Effects Without Clutter]] · [[Accessibility in Fighting and Action Games]] · [[Game Feel MOC]]

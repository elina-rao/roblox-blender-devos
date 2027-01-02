---
tags: [vfx, ultimates, awakening, domain, cut-in, speed-lines, impact-frame, escalation, screengui, roblox, anime]
source_confidence: medium (cut-in, wipe and domain patterns frame-stepped from TSB/JJS showcases; anime technique from sakuga breakdowns and a manga tutorial; budgets rule of thumb and reference-project figures via LihFolk)
updated: 2026-11-05
---
# Ultimate VFX Escalation

> [!tldr]
> - An ultimate must look **a full tier above** everything else in the kit, but escalation is about **contrast and control**, not particle count. Climb a ladder: world darkens → focus (speed lines, letterbox) → cut-in → release flash → impact frames → aftermath → clean dissipation.
> - The signature Roblox anime-ult layers are **2D**: a diagonal **cut-in banner** (portrait + move name), **radial speed lines**, **full-screen wipes** (ink, smoke, white flood), **kanji or glyph cards on black**, and **colour-inverted impact frames**. All are ScreenGui or ColorCorrection work, cheap compared with particles.
> - JJS domains hide an environment swap behind a 2-4 s transition (white smoke flood, black ink wipe, speed-line tunnel), often going **monochrome first and popping colour in** **[Observed]**.
> - Escalate inside the ult with **rhythm**: impact, pause, bigger impact, longer pause. Peak once.
> - Budget: the ult may spend more for 2-4 s, but only for the attacker and victim; onlookers get the 3D VFX and a reduced screen layer. Clean up everything at the end.

Revised 2026-11-05: the release flash is an **element-coloured card at the fist or blade**, not a white Highlight on the attacker. A white body flash is the reserved hit confirm (Top 50 #45, [[Status Effect VFX Language]]), so the attacker never wears it. Found by [[Ultimate Showcase]].

Labels: **[Observed]** frame-stepped footage · **[Docs]** · **[Ref]** reference project via LihFolk · **[Rule of thumb]**.

## 1. The escalation ladder

| Step | Layer | Build | When in the beat sheet |
|---|---|---|---|
| 1 | **World darkens** | `ColorCorrectionEffect` Brightness −0.1 to −0.25, Saturation −0.3 to −0.6, over 0.2-0.3 s | Wind-up |
| 2 | **Focus** | Letterbox bars, vignette ImageLabel, radial speed lines toward the subject | Cut-in, wind-up |
| 3 | **Cut-in banner** | Slanted strip with portrait art and move name, slides in 0.1 s, holds 0.6-1.0 s, slides out | Cut-in |
| 4 | **Charge** | Converging specks, imploding ring, rising Highlight pulse ([[Auras and Charge-ups]]) | Wind-up hold |
| 5 | **Release flash** | 1-frame element-coloured card at the fist or blade (no body Highlight: white on a body means "hit confirmed") | Release |
| 6 | **Impact frames** | Inverted or mono ColorCorrection, black/white silhouettes, 2-4 frames ([[Impact Frames and Screen Effects]]) | Climax |
| 7 | **Blast** | Dome, shockwave rings, beam, debris ring, crater ([[Shockwaves and Rings]], [[Ground Debris and Craters]], [[Beam Attacks and Explosions]]) | Climax and slow-mo |
| 8 | **Aftermath** | Dust columns, lingering ring, embers falling slowly, scorch decal | Aftermath wide |
| 9 | **Dissipation** | Everything fades over 0.5-1 s; grade back to 0 | Return |

Do not skip step 1. Lowering the world's brightness is what makes steps 5-7 look bright without blowing out the screen (value contrast, [[Color and Value for Readable VFX]]).

## 2. 2D layers (ScreenGui)

### Cut-in banner

Seen across JJS domains: a strip tilted about 10-15° across the upper third, with character art and the words "DOMAIN" / "EXPANSION" split to the two ends, held about 1-1.25 s while the caster holds a hand-sign pose; the 3D camera stays still **[Observed]**.

| Property | Value (rule of thumb) |
|---|---|
| Container | `Frame` with `Rotation` 10-15, width 140% of screen, height 25-35%, `ClipsDescendants` true |
| Art | `ImageLabel` portrait (pre-rendered render of the character or drawn art), slides 5-10% across the strip while held (parallax) |
| Text | Two `TextLabel`s, bold outline font, one at each end; second word lands 0.1 s after the first |
| In / out | Slide from off-screen in 0.08-0.12 s (Quart Out), out in 0.1 s (Quart In); or a white flash frame on entry |
| Background | Element-themed texture or a still of the domain (JJS uses the domain art) |
| ScreenGui | `IgnoreGuiInset = true`, `ScreenInsets = None`, `DisplayOrder` above HUD |

Who sees it: attacker and victim always; onlookers optionally (it announces the threat). Keep it under 1.2 s; it covers part of the screen.

### Speed lines

From manga practice: lines start thick and taper, grouped in threes or fours rather than evenly spaced, longest at the outer border so the centre stays clear; radial lines converge on a vanishing point (the subject or the contact point) **[Manga tutorial]**.

Roblox build: a pooled set of 12-24 thin white `Frame`s or one radial-lines `ImageLabel` texture (a flipbook of 3-4 variants swapped every 2 frames so the lines flicker like animation on twos). `AnchorPoint` at the vanishing point on screen (`Camera:WorldToViewportPoint` of the subject). Transparency 0.3-0.6. Use radial lines on charge and release; parallel lines for dashes ([[Dash and Movement Trails]]).

### Full-screen wipes and transitions

| Wipe | Build | Seen in |
|---|---|---|
| White flood | White smoke particles filling the view, then a full white Frame fade in 0.2 s, held, fade out to the new scene | JJS Infinite Void style transition **[Observed]** |
| Black ink wipe | Ink-splash ImageLabels scaling up from one side until black, then a black hold | JJS Malevolent Shrine style **[Observed]** |
| Speed-line tunnel | Camera inside a tunnel of streak meshes or Beams, coloured lines rushing past | JJS transition **[Observed]** |
| Black card + glyph | Full black screen, a glowing kanji ImageLabel draws in (stroke by stroke or a scale-and-glow), then a black/white ink impact frame with the glyph | TSB Garou "Hunter's Mark" **[Observed]** |
| Monochrome then colour | `ColorCorrection` Saturation −1 during the reveal, tween to 0 (or overshoot to +0.3) as the domain completes | JJS Malevolent Shrine **[Observed]** |

Wipes are where you **swap things**: the skybox, the floor, Lighting settings, which props are visible. Do the swap while the screen is fully covered.

### Glyph / kanji cards

A drawn card (kanji, sigil, move name in brush text) on black, with a soft red glow (an `ImageLabel` duplicate behind it, larger, `ImageTransparency` 0.6). Reveal by scaling 1.15 → 1.0 with a fade in 0.1 s, or by a `UIGradient` `Offset` sweep to fake a brush stroke. Hold 0.4-0.8 s. Follow with an inverted copy as an impact frame.

## 3. 3D layers

| Layer | Ult version vs normal move |
|---|---|
| Ground ring | 2-3× radius, two rings offset by 0.08 s |
| Debris | Full ring plus a second outer ring; chunks fly in slow-mo |
| Dome / sphere | ForceField or Neon sphere, scale up fast, fade slow |
| Beam | Stacked core + glow + spiral, width pulses on the climax |
| Light | A PointLight at the anchor ramps 0 → 8 → 0 (bright moment the camera sees) |
| Highlight | None on release (the white body flash is the reserved hit confirm and goes on the victim at the confirmed climax hit only); both black on the impact frame |
| Environment | Domain: skybox, floor material and fog swap; Lighting `Ambient` and `OutdoorAmbient` shift (client-side for the participants) |

Draw the climax effect at the **anchor**, the same point the server puts the victim and centres damage on. The reference project measured explosions up to 19 studs from the enemies before adopting one shared anchor **[Ref]**.

## 4. Rhythm inside the ult

- **Impact, pause, bigger impact, longer pause** (Demon Slayer breakdown). Concretely: release card (1 frame, element colour) → 0.15 s calm → impact frames (3 frames) → 0.3 s slow-mo with blast → aftermath.
- **Back-to-back impact frames** for the very top hit only: the Demon Slayer opener uses six in a row, then lets the flames erupt.
- **Colour burn** on big contacts: a warm tint pulse (`TintColor` orange or red, Contrast up) during the contact, as in the Broly fight's big impacts.
- **Light the pose, not just the blast**: Nakamura-style impact frames animate the light source on a held pose ([[Impact Frames and Screen Effects]]).

## 5. Budgets and who renders what

| Viewer | Gets |
|---|---|
| Attacker, victim | Everything: 2D layers, grade, impact frames, full 3D |
| Onlookers on screen within about 60 studs | 3D VFX at full or medium detail, grade at 30-50%, no cut-in (or a small corner banner), no wipes |
| Far / off screen | 3D blast only at low detail, sound |

- The reference project allowed about 5,600 particles over 2 s for the caster's ult in one version **[Ref]**; treat that as a ceiling, not a target. VFX Forge's budget table gives about 16 emitters, 250 particles and 80 parts for an ultimate effect ([[VFX Forge Performance]]).
- Pool the ScreenGui pieces; never `Instance.new` a banner per cast.
- Kits must not draw their own grade, shake or FOV during the ult; the cinematic owns them **[Ref]**.

## Common mistakes

- More particles instead of more contrast: the climax reads as mush.
- Cut-in banner held 2+ s over the fight (blocks the view of everyone).
- Environment swap visible (the sky pops) because there was no full cover at the moment of the swap.
- Every ult using the same white flash; give each a colour and a 2D motif (glyph, ink, smoke).
- Screen wipes sent to onlookers who are still fighting.
- Leaving domain Lighting changes on a client after the domain ends or the participant dies.
- No reduced-flashing path: back-to-back inverted frames are a photosensitivity risk.

## Checklist

- [ ] Ladder written per ult: darken, focus, cut-in, charge, release, impact, blast, aftermath, dissipation.
- [ ] One peak; impact-pause rhythm.
- [ ] 2D layers pooled; ScreenGui ignores insets.
- [ ] Climax VFX drawn at the server anchor.
- [ ] Environment swaps hidden behind a full-cover wipe and fully restored.
- [ ] Onlooker tier defined; budgets checked.
- [ ] Reduced-flashing version (no inversions, softer wipes).

## Related

[[Ultimate Move Staging]] · [[Cinematic Camera for Ultimates]] · [[Impact Frames and Screen Effects]] · [[Auras and Charge-ups]] · [[Screen Effects]] · [[VFX Timing and Layering]] · [[Color and Value for Readable VFX]] · [[VFX Performance Budgets]] · [[TSB Awakenings and JJS Domains Shot Breakdown]] · [[Anime PvP VFX MOC]]

## Sources

- Footage, frame-stepped for this note: "Every Domain Expansion in Jujutsu Shenanigans (2026)" (Tirepin): https://www.youtube.com/watch?v=SGez4ZSv5ys · "MONSTER & COSMIC GAROU | FULL SHOWCASE" (Foxou): https://www.youtube.com/watch?v=B8M7Pjsh_4E · "ZOMBIE MAN AWAKENING ... FULL SHOWCASE" (Av Gamer): https://www.youtube.com/watch?v=JSHPE43t3DM
- "The Secret Behind Demon Slayer's Animation! | VISUALS BREAKDOWN" (Damon Billiot): https://www.youtube.com/watch?v=lEkLJX0q6gs
- "Yuya Takahashi: Animation Breakdown - Vegeta VS Broly" (ForgottenRelics): https://www.youtube.com/watch?v=Gjvb0mP2fSE
- Draw like a Sir, "3 Manga/Comic Effects EVERYONE needs to know" (speed lines: taper, groups, vanishing point): https://www.youtube.com/watch?v=1eH9VRHbeqE
- Roblox docs, ScreenGui: https://create.roblox.com/docs/reference/engine/classes/ScreenGui · ColorCorrectionEffect: https://create.roblox.com/docs/reference/engine/classes/ColorCorrectionEffect
- LihFolk Vault V2: "Cinematic Ultimates" (anchor contract, particle budget, camera package owns grade/shake)

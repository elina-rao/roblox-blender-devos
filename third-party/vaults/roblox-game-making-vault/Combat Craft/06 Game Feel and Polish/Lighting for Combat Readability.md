---
tags: [lighting, readability, art-direction, lightingstyle, atmosphere, exposure, highlight, roblox, pvp]
source_confidence: medium-high (API facts from creator-docs YAML read 2026-11-05; starting values are rule of thumb; reference-game looks are observed in footage)
updated: 2026-11-05
---
# Lighting for Combat Readability

> [!tldr]
> - In a PvP game, the lighting has one job: **keep fighters and telegraphs readable, then make the VFX pop**. Mood comes second. A muted, mid-value world with saturation saved for VFX is what Deepwoken, TSB and JJS all do (observed).
> - `Lighting.Technology` (Future / ShadowMap / Voxel) is **deprecated and scripts cannot touch it**. It is replaced by `LightingStyle` (`Realistic` or `Soft`) and `PrioritizeLightingQuality` **[Docs]**. The docs give one mapping: Soft with Prioritize on uses shadow maps, not voxels.
> - Shadows **degrade as graphics quality drops and switch off completely below quality level 4** **[Docs, performance guide]**. Many phones run there, so the scene must read with **no shadows at all**. Colour shifts, ambient tint and value carry the look; shadows are a bonus.
> - VFX with `LightInfluence = 0` ignore the scene light. They look **brighter in dark arenas and weaker in bright ones**, so tune them against your darkest and brightest presets ([[Arena Lighting Presets]]).
> - Use `ExposureCompensation` (range -5 to 5, +1 doubles exposure **[Docs]**) to lift a whole dark set. Don't flatten night by raising `Ambient` until it looks like grey day.

Labels: **[Docs]** creator-docs / Creator Hub · **[LihFolk]** the read-only LihFolk Vault V2 (reference-project lessons) · **[Rule of thumb]** · **[Observed]** footage or community, unverified.

## 1. Choosing the lighting path

| Setting | Values | What it does **[Docs]** | Combat game pick |
|---|---|---|---|
| `Lighting.Technology` | Voxel, ShadowMap, Future (Legacy, Compatibility, Unified can't be selected) | **Deprecated.** Read and write are `RobloxScriptSecurity`. It still shows up in old tutorials | Ignore it. Map old places with the table below |
| `Lighting.LightingStyle` | `Realistic`, `Soft` | The artistic intent. Realistic is "the most advanced and realistic lighting"; Soft is the flat, retro look with softer lights and shadows | `Soft` for a toon or anime arena; `Realistic` if torch-lit dungeons and PBR matter |
| `Lighting.PrioritizeLightingQuality` | bool | As quality drops, `true` keeps advanced shadows and high-quality shaders **near the camera**; `false` keeps view distance | `true` for arenas (fights happen 10 to 30 studs away); `false` for huge open worlds |
| `Lighting.ShadowSoftness` | 0 to 1 | Blur of sun shadows. **Only valid with `Realistic`** | 0.2 to 0.4. Crisp but not jagged |
| `Lighting.GlobalShadows` | bool | Sheltered areas use `Ambient`, open areas use `OutdoorAmbient` | `true`. You need the indoor and outdoor split for dungeons |

Old place → new settings: Future ≈ Realistic with Prioritize on (rule of thumb). ShadowMap = Soft with Prioritize on (the docs give this example). Voxel ≈ Soft with Prioritize off (implied, unverified) **[LihFolk: Lighting Technologies and Settings]**.

### What the path changes for VFX

| | Soft / voxel-style path | Realistic path |
|---|---|---|
| Impact `PointLight` | lights a coarse 4-stud grid, so you get a soft blob on the floor; thin walls leak light | per-pixel pool with speculars; looks "real" |
| Local-light shadows | not drawn (historically only Future drew them) **[LihFolk, unverified for LightingStyle]** | drawn if `Light.Shadows` is on, which costs the most |
| Additive particles, Neon, Beams | unchanged; they bring their own light | unchanged |
| Low-quality phones | already the cheap path | falls back to the cheap path, so you design for it anyway |

**Lesson:** impact lights are a seasoning, not the effect. A good impact reads from the particle stack alone; the `PointLight` only makes the ground pick up the colour. Rules: `Shadows = false` on every VFX light, `Range` 6 to 18, life 0.1 to 0.3 s, a few at once ([[Post-processing and VFX Interaction]]). `Range` caps at 120 and **`Brightness` does not extend range** **[Docs]**.

## 2. Starting values for a combat arena

Base preset for a daytime toon arena. Colours are RGB 0 to 255. Adapted from the LihFolk "toon arena" recipe, rule of thumb.

| Object | Property | Start | Why |
|---|---|---|---|
| Lighting | `LightingStyle` / `PrioritizeLightingQuality` | Soft / true | flat look, keeps shading near the fight |
| | `Ambient` | (70, 70, 85) | cool shadow side, never black |
| | `OutdoorAmbient` | (100, 100, 115) | must be ≥ `Ambient` per channel **[Docs]** |
| | `Brightness` | 2 | direct sun only; it does not lift shadows |
| | `ColorShift_Top` | (255, 225, 190) | warm lit side, does the shadows' job when they are off |
| | `ColorShift_Bottom` | (0, 0, 0) to (40, 40, 70) | a little cool fill under chins and arms |
| | `EnvironmentDiffuseScale` | 0.2 | sky-derived ambient. Lower `Ambient` if you raise it **[Docs]** |
| | `EnvironmentSpecularScale` | 0 to 0.1 | keeps plastic flat; raise only for metal-heavy maps |
| | `ExposureCompensation` | 0 | the whole-scene lever, mainly for dark sets |
| | `ClockTime` | 15 to 16 | sun at an angle, so faces get a lit side |
| Atmosphere | `Density` / `Offset` / `Haze` | 0.3 / 0.15 / 1 | separates the arena from the backdrop without greying the fight |
| Bloom | `Intensity` / `Size` / `Threshold` | 1 / 32 / 1 (see the conflict in [[Post-processing and VFX Interaction]]) | only over-bright VFX should glow |
| ColorCorrection (world, in Lighting) | `Contrast` / `Saturation` | 0.1 / -0.05 to -0.1 | leaves the saturation budget for VFX |
| SunRays | `Intensity` / `Spread` | 0.05 to 0.1 / 0.6 | only if the sun is in frame; the default 0.25 is strong |
| DepthOfField | none in gameplay | off | one fighter will always be out of focus |

Defaults disagree between sources. The `Lighting` reference says `Ambient` defaults to black, `OutdoorAmbient` to (127, 127, 127) and `ShadowSoftness` to 0.2, while the engine dump and Studio templates use other values. **Set every value explicitly** in your preset; never inherit from a template **[Docs vs LihFolk]**.

## 3. Muted world, loud VFX: the budgets

Value and saturation are budgets that the world and the effects share.

| Budget | World | Fighters | VFX |
|---|---|---|---|
| **Value** | mid band; the floor and walls stay about 25 to 70% luminance | contrast with the floor; the floor never matches the average character value | owns the extremes: white-hot core and saturated dark ([[Color and Value for Readable VFX]]) |
| **Saturation** | low to medium, a grade at about -0.05 to -0.15 | normal (players pick their outfits) | highest on screen |
| **Hue** | 1 or 2 ambient hues per region (stone grey and moss, sand and sky) | free | element colours. Avoid using the region's main hue as an element colour in that region |
| **Bloom** | nothing in the world blooms except deliberate light sources | none | glow belongs to effects |

Valve's TF2 rendering talk makes the same point: important entities get extra saturation **against a desaturated environment**, with value contrast and simple forms for the world. The Game Developer article on visual confusion recommends checking that the game still reads with colour removed.

**Greyscale test:** set a world `ColorCorrectionEffect.Saturation` to -1 for a moment. Fighters, the floor and the main telegraphs must be distinct values. If a character is within about 10% of the floor value, the preset is too dark or the floor is too busy **[LihFolk: Stylized Lighting Recipes]**.

## 4. Keeping characters readable

Players wear any avatar colours, so the lighting has to separate bodies from backgrounds.

| Tool | How | Cost / risk |
|---|---|---|
| Lit side vs shadow side | warm `ColorShift_Top` plus cool `Ambient`. Works without shadows | free |
| Value separation from the floor | floors mid-value and low-detail; no black floors under dark avatars, no white floors under white ones | art cost only |
| Atmosphere band | backdrop hazier than the arena (Density 0.3 to 0.45), so bodies silhouette against lighter air | free |
| **Highlight outline** (fake rim light) | the one pooled `Highlight` per character ([[Persistent Body VFX on R6]]) at `FillTransparency` 1, `OutlineTransparency` about 0.6 to 0.8, `DepthMode` **Occluded**. Turn it on in dark regions only | 255 on screen max; the first can cost about 1 ms GPU on mobile; adding and removing Highlights rebuilds geometry, so toggle transparency instead **[Docs]** |
| Local "fill" light on your own character | a client-only `PointLight` (Range 10 to 14, Brightness 0.5 to 1, Shadows off) on your own HumanoidRootPart in dark dungeons | one light; don't do it for everyone |
| Reserved colours | keep state outlines (red hyperarmor, yellow daze) off the rim colour ([[Deepwoken Mantra VFX Language]]) | design only |

Never use `DepthMode` AlwaysOnTop as a permanent readability outline in PvP. It shows enemies through walls ([[Screen Effects]]).

## 5. Night arenas and dark dungeons

Dark is a mood, not a value. **Night is shown by hue (blue), lower saturation and a few warm lights, not by black** **[LihFolk]**.

- Keep `Ambient` around a third of full brightness (about 55 to 75 per channel, blue-shifted). Lower it and phones in sunlight show a black screen.
- Lift the whole set with `ExposureCompensation` +0.2 to +0.5 instead of raising ambient. Exposure keeps the ratios **[Docs: it biases exposure before tonemapping]**.
- Put the light where the fight is. Torches or crystals ring the arena floor, so the play space is the brightest area and the walls fall off.
- **Retune VFX per region.** `LightInfluence = 0` effects keep the same absolute brightness, so in a dark depths arena they glow harder relative to everything and blow out bloom. The LihFolk reference project hit the opposite case: daylight-tuned stylised effects nearly vanished in dark zones and had to be raised (emissive 1.1 → 1.9, plus a small coloured light on big pieces). Give each region a `VFXBrightnessScale` attribute that the effect player multiplies in ([[Building an Effect Library]]).
- Turn the Highlight outline on for all fighters in the darkest regions.
- **Deepwoken's Depths** is the reference. The wiki describes it as a sea-floor purgatory where players release bubbles but cannot drown. In footage it reads as a dark teal-blue, hazy space where bright mantras and enemy tells carry the scene (observed, unverified values). Copy the idea (cold dark field, warm or bright accents mean danger or reward), not exact numbers.

## 6. How the reference games look

All observed in footage or community-described; no values are published. Cross-check with [[Reference Game Comparison]].

| Game | World palette and air | Post-processing feel | VFX against it |
|---|---|---|---|
| Deepwoken | muted, earthy, foggy overworld; dark cold Depths; close shoulder camera | soft, low-contrast grade; fog does the depth work | translucent white M1 arcs stay modest; mantras are the only big colour ([[Deepwoken Combat Breakdown]]) |
| TSB | plain grey and green park and city in flat daylight | almost neutral | black and white comic impacts, debris; the map is a quiet canvas ([[The Strongest Battlegrounds Combat Breakdown]]) |
| JJS | flat pastel city blocks, bright | neutral; domains swap the whole environment for a moment ([[TSB Awakenings and JJS Domains Shot Breakdown]]) | saturated cursed-energy colours and black flashes pop on pastel ([[Jujutsu Shenanigans Combat Breakdown]]) |
| Type Soul | pale stone arenas, tinted skies | visible bloom on neon rims | **black-core, neon-rim** slashes read on any background ([[Type Soul Combat Breakdown]]) |

Shared pattern: a **low-detail, mid-value, low-saturation stage** plus **high-contrast effects**. None of them relies on realistic shadows for gameplay.

## Common mistakes

- Following a tutorial that says "set Technology to Future" from a script. It errors; use `LightingStyle`.
- Gameplay information that needs shadows (a dark pit edge, a shadowed telegraph). It vanishes below quality 4.
- Raising `Brightness` to fix a dark scene. It only brightens sunlit faces; shadows stay dark.
- `Ambient` brighter than `OutdoorAmbient` in a channel, so indoor ambient leaks outdoors **[Docs]**.
- VFX tuned in one arena only, then too bright in the depths and invisible in the snow map.
- Black floors and black avatar clothing. The fighter disappears.
- Depth of field left on in gameplay.
- Several scripts writing `Lighting` at once (weather, region, cutscene). Use one owner ([[Arena Lighting Presets]]).

## Checklist

- [ ] `LightingStyle` and `PrioritizeLightingQuality` chosen on purpose; no `Technology` writes anywhere.
- [ ] Every preset value set explicitly (no template defaults).
- [ ] Scene reads at Editor Quality Level 1 (no shadows) and at max.
- [ ] Greyscale test passed: fighters, floor and telegraphs are distinct values.
- [ ] World saturation below the VFX; bloom only on effects.
- [ ] Dark regions: exposure lift, lit fight floor, outline Highlights, per-region VFX brightness scale.
- [ ] VFX lights have Shadows off and short lives.
- [ ] Brightest and darkest effects tested in every region.

## Sources

- creator-docs Lighting.yaml (LightingStyle, PrioritizeLightingQuality, Technology deprecation and security, ExposureCompensation, ShadowSoftness, GlobalShadows, Ambient defaults), read 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/Lighting.yaml
- Roblox docs, Lighting properties guide: https://create.roblox.com/docs/environment/lighting
- Roblox docs, Improve performance (shadows disabled below quality level 4): https://create.roblox.com/docs/performance-optimization/improve
- Roblox docs, Light sources: https://create.roblox.com/docs/effects/light-sources
- Roblox docs, Highlighting (limits and mobile cost): https://create.roblox.com/docs/effects/highlighting
- Valve, Illustrative Rendering in Team Fortress 2 (NPAR 2007 slides): https://cdn.fastly.steamstatic.com/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2_Slides.pdf
- Game Developer, How Valve makes art to enhance gameplay: https://www.gamedeveloper.com/art/in-depth-how-valve-makes-art-to-enhance-gameplay
- Game Developer, How to reduce visual confusion in your game: https://gamedeveloper.com/design/how-to-reduce-visual-confusion-in-your-game
- Deepwoken Wiki, The Depths (MediaWiki API, 2026-11-05): https://deepwoken.fandom.com/wiki/The_Depths
- LihFolk Vault V2: Lighting Technologies and Settings · Stylized Lighting Recipes · Light Sources and Shadows · Lighting Mood and Time of Day

Related: [[Game Feel MOC]] · [[Post-processing and VFX Interaction]] · [[Arena Lighting Presets]] · [[Graphics Quality and VFX Scaling]] · [[Color and Value for Readable VFX]] · [[VFX Principles for Combat]] · [[Screen Effects]]

---
tags: [performance, graphics-quality, mobile, lighting, vfx, post-processing, fairness, roblox]
source_confidence: medium (shadow cut-off and effect caveats from Roblox docs; per-level feature list is not published; community reports unverified)
updated: 2026-11-05
---
# Graphics Quality and VFX Scaling

> [!tldr]
> - Roblox scales rendering with a **graphics quality level 1 to 10**, set to Automatic for most players. **Roblox publishes no per-level feature table.** Developers have asked for one on the DevForum for years.
> - What *is* documented: shadow quality **degrades as quality drops and shadows switch off entirely below level 4**. `SunRaysEffect` "may not render on low-end devices". `DepthOfFieldEffect` "may render differently on low-end devices". Bloom and other effects may look different by quality level. `PrioritizeLightingQuality` decides whether shading or view distance gives way first **[Docs]**.
> - Scripts **cannot read the effective level**. `UserGameSettings.GraphicsQualityLevel` is `RobloxScriptSecurity`. `SavedQualityLevel` is readable but usually returns `Automatic`. So ship your **own** effects-quality setting.
> - Your VFX tiers scale **decor only**. Telegraphs, hit confirms, parry flashes and state outlines look the same at every tier. A telegraph that only shows on high quality is a fairness bug.
> - Design the look for the **low path first** (no shadows, possibly no bloom or sun rays), then let high quality add richness.

Labels: **[Docs]** · **[LihFolk]** · **[Community, unverified]** · **[Rule of thumb]**.

## 1. What changes with quality

| Feature | What we know | Source |
|---|---|---|
| Sun and local-light shadows | degrade as level drops; **off below level 4** | **[Docs]** Improve performance |
| Shading quality vs view distance | `PrioritizeLightingQuality = true` keeps advanced shadows and high-quality shaders near the camera and gives up distance; `false` does the reverse | **[Docs]** Lighting |
| `SunRaysEffect` | may not render on low-end devices | **[Docs]** SunRaysEffect |
| `DepthOfFieldEffect` | may render differently on low-end devices | **[Docs]** DepthOfFieldEffect |
| `BloomEffect`, `ColorCorrectionEffect` | may render differently with quality settings (the docs point at the Studio quality level) | **[Docs]** |
| Flipbooks | may be disabled on low-memory devices | **[Docs]**, see [[VFX Performance Budgets]] |
| Particle rate | emitters capped at 100/s on mobile vs 400/s on desktop | **[Docs]**, see [[VFX Performance Budgets]] |
| Lower levels use the voxel light grid | local lights become soft blobs | **[LihFolk, cites docs; not re-found 2026-11-05]** |
| SSAO (dark contact edges) | reported gone at level 9 and below | **[Community, unverified]** |
| Blur | reported disabled at level 1 | **[Community, unverified]** |
| Bloom and sun rays tied to the slider | players report they can't remove them without also lowering render distance | **[Community]** |
| Draw distance and detail | shrink with level | **[LihFolk]** |

**Practical reading:** assume a mid phone on Automatic sits at levels 1 to 4. You get **no shadows**, possibly **no sun rays**, a possibly weaker or different **bloom**, coarser lights, and fewer particles per second. Your combat must read in that frame.

## 2. Reading quality from scripts

| API | Readable by scripts? | Use |
|---|---|---|
| `UserSettings():GetService("UserGameSettings").SavedQualityLevel` | yes (`Enum.SavedQualitySetting`: `Automatic`, `QualityLevel1` to `QualityLevel10`) | a hint only. Most players report `Automatic`, which tells you nothing about the device |
| `UserGameSettings.GraphicsQualityLevel` (current level) | **no**, `RobloxScriptSecurity` | none |
| `UserGameSettings.MaxQualityEnabled` | **no**, `RobloxScriptSecurity` | none |

**Your own preset** (the LihFolk reference project's pattern, measured): on first launch, show three choices (Performance, Balanced, Quality) and preselect one. Phones get Performance; tablets and consoles Balanced; PCs by the saved slider (1 to 4 Performance, 5 to 7 Balanced, 8 and up or Automatic Quality). Save it with the player's settings. The effect player and the lighting switcher read it.

## 3. What our tiers scale

| Layer | Performance | Balanced | Quality | Never scaled |
|---|---|---|---|---|
| Decor particles (dust, embers, debris count) | 30 to 40% | 60 to 70% | 100% | |
| Onlooker effects (fights you're not in) | 25% | 50% | 75 to 100% | |
| Impact `PointLight`s | off | 1 per cast, short | 2 per cast | |
| Large translucent cards (overdraw) | smallest set | trimmed | full | |
| World bloom `Intensity` | 0.5× preset | 0.8× | 1× | |
| SunRays, sky spin, ambient floaters | off | on | on | |
| Fighter outline Highlights in dark regions | on | on | on | ✔ readability |
| Telegraph glints, unblockable flash, parry flash, hit flash | full | full | full | ✔ gameplay |
| Hit-confirm core layer (the white-hot core and the dark contrast layer) | full | full | full | ✔ gameplay |
| Status outlines (hyperarmor red, daze) | full | full | full | ✔ gameplay |

Percentages are rule of thumb. The LihFolk reference project, for example, ran swing VFX at 140 beams and 30 emitters on high versus 44 and 10 on low **[LihFolk measured]**. Flag gameplay layers with an attribute (for example `Gameplay = true`) so the governor in [[VFX Performance Budgets]] never culls them.

## 4. Lighting at low quality

- **No shadows → colour does the work.** Warm `ColorShift_Top` and cool `Ambient` keep a lit and shadow side ([[Lighting for Combat Readability]]).
- **Dark regions get darker relative to VFX at low quality.** Without shadow-shaped light, rely on the exposure lift and the per-region `VFXBrightnessScale` ([[Arena Lighting Presets]]).
- **Bloom may not match.** Check that your hottest effects don't depend on bloom to look hot. The white core must be white without it ([[Post-processing and VFX Interaction]]).
- **Shadow budget helps keep shadows on.** The docs advise turning off `CastShadow` on small or moving parts and `Light.Shadows` on lights that don't need them "to increase the likelihood that shadows remain enabled". VFX parts: `CastShadow = false`. VFX lights: `Shadows = false`.
- **Highlights cost.** The first visible Highlight can cost about 1 ms GPU on mobile; adding and removing them rebuilds geometry **[Docs]**. Pool one per fighter and toggle transparency.

## 5. Testing protocol

1. Studio: File → Studio Settings → Rendering → **Editor Quality Level** at minimum and at maximum **[Docs]**. Author at max, judge at min.
2. Turn `GlobalShadows` off for a moment. This approximates "below level 4".
3. Run each region preset with the brightest and darkest effects, 4 fighters, at levels 1, 4 and 10 on a real mid phone. The Device Emulator does not emulate GPU limits.
4. Greyscale screenshot at level 1. Telegraphs and fighters must still separate.
5. MicroProfiler on the phone during a 4-player fight. The GPU frame time is the authority, not this table.

## Common mistakes

- Treating `SavedQualityLevel` as the device tier. It is `Automatic` for most players.
- Scaling telegraphs or parry flashes with quality, so phone players can't see what PC players see.
- A look built on shadows or sun rays that collapses to flat orange or grey on phones.
- Glow that only exists through bloom; at low quality the hit loses its core.
- Impact lights with `Shadows = true`.
- Judging VFX only at Studio's max quality on a fast PC.

## Checklist

- [ ] In-game effects preset (Performance, Balanced, Quality), preselected per device, saved.
- [ ] Gameplay layers flagged and never culled; identical across tiers.
- [ ] Look reads with shadows off and without sun rays.
- [ ] Hit cores are white and readable with bloom weak or absent.
- [ ] VFX parts `CastShadow` off; VFX lights `Shadows` off.
- [ ] Tested at Editor Quality Level min and max and on a real phone.

## Sources

- Roblox docs, Improve performance (shadows degrade and are disabled below quality level 4; shadow-casting advice), read 2026-11-05: https://create.roblox.com/docs/performance-optimization/improve
- creator-docs SunRaysEffect.yaml, DepthOfFieldEffect.yaml, BloomEffect.yaml, ColorCorrectionEffect.yaml (low-end and quality caveats): https://github.com/Roblox/creator-docs/tree/main/content/en-us/reference/engine/classes
- creator-docs UserGameSettings.yaml (GraphicsQualityLevel and MaxQualityEnabled RobloxScriptSecurity; SavedQualityLevel readable) and SavedQualitySetting enum: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/UserGameSettings.yaml
- Roblox docs, Lighting (PrioritizeLightingQuality): https://create.roblox.com/docs/environment/lighting
- DevForum, Enum.QualityLevel should document what is disabled per level: https://devforum.roblox.com/t/enumqualitylevel-should-contain-documentation-on-what-features-are-disabled-per-level/605651
- DevForum, Is there documentation on Roblox's quality levels?: https://devforum.roblox.com/t/is-theres-a-documentation-on-robloxs-quality-levels/3604588
- DevForum, Ability to force ambient occlusion disabled for high quality levels (SSAO at level 9): https://devforum.roblox.com/t/ability-to-force-ambient-occlusion-disabled-for-high-quality-levels/362984
- DevForum, Give users more in-depth graphics settings: https://devforum.roblox.com/t/give-users-more-in-depth-graphics-settings/909716
- LihFolk Vault V2: Mobile and Low-End Optimization (preset pattern, per-tier numbers) · Light Sources and Shadows · Stylized Lighting Recipes (no-shadow test)

Related: [[Game Feel MOC]] · [[VFX Performance Budgets]] · [[Lighting for Combat Readability]] · [[Post-processing and VFX Interaction]] · [[Arena Lighting Presets]] · [[Combat Controls Accessibility and Device Fairness]]

---
tags: [moc, vfx, anime, pvp, roblox]
source_confidence: n/a (index)
updated: 2026-11-05
---
# Anime PvP VFX MOC

> [!tldr]
> How to make The Strongest Battlegrounds-, Jujutsu Shenanigans-, Deepwoken-, Type Soul- and GPO-style combat VFX in Roblox for an R6 PvP game. Start with **principles → anatomy → timing → value**. Then pick the effect family you're building. Ship through **replication → library → budgets → refinement**.
> Labels used throughout: **[Docs]** Roblox documentation · **[Measured]** LihFolk reference project (via the LihFolk vault) · **[Rule of thumb]** · **[Unverified]**.

## 1. Foundations (read first)
- [[VFX Principles for Combat]]: VFX as information, shape language, the importance ladder
- [[Anime Impact VFX Anatomy]]: the layer stack of a punch impact, with emitter settings
- [[VFX Timing and Layering]]: anticipation, impact and dissipation; markers; the ZOffset ladder
- [[Color and Value for Readable VFX]]: the three-value stack, LightEmission, brightness by area
- [[Post-processing and VFX Interaction]]: bloom threshold vs LightEmission and Neon, atmosphere haze, exposure, per-region VFX brightness scale
- Lighting side (in Game Feel): [[Lighting for Combat Readability]] · [[Arena Lighting Presets]] · [[Graphics Quality and VFX Scaling]]

## 2. Making the assets
- [[Textures and Flipbooks]]: 1024² sheets, layouts, modes, hand-painted vs Blender vs EmberGen
- [[Mesh VFX]]: Blender noise-carved meshes, Neon and ForceField, tweened size and transparency

### Mesh VFX in Blender (deep dive)
- [[Blender Mesh VFX - Setup and Export to Roblox]]: studs, flat-in-XY convention, pivots, FBX Unit Scale, importer Stud/Front/Top, template properties
- [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]]: modifier-by-modifier recipes for crescents, swirls, rings, funnels, domes, spikes, cracks and smear ribbons
- [[UV Layout for Fading and Scrolling VFX]]: U along the fade, ring and cylinder strips, straightening islands, test texture
- [[Animating Mesh VFX in Roblox]]: SpecialMesh vs MeshPart, faking texture scroll, one-clock player (untested Luau)
- [[Mesh VFX Sorting and Transparency Issues]]: per-object sort, nested shells, alpha options, fix table
- [[Mesh VFX Library Checklist]]: starter kit, spec sheet, pipeline and QA checklist

### Texture production (deep dive)
- [[Painting VFX Textures - Workflow]]: free tools (Krita, Photopea, GIMP), alpha vs additive on black, sizes, value and shape rules, edge halos
- [[Texture Recipes - Slashes Stars Sparks Smoke]]: step-by-step slash, star, glow, spark, smoke, crack, lightning, speed-line, ring and strip recipes, plus a tested placeholder generator
- [[Flipbook Sheet Production]]: grid choice, row-major order, padding, frames from Krita, Blender, EmberGen or After Effects; tested ffmpeg and Pillow packers, ImageMagick montage
- [[Scrolling Textures for Beams and Meshes]]: seamless strips, Beam `TextureMode`, `TextureLength` and `TextureSpeed`, faking scroll on meshes
- [[Free VFX Texture Sources and Licences]]: Kenney, Unity Labs and other CC0 packs, the local CC0 library, licence hygiene
- [[Uploading and Testing VFX Textures in Roblox]]: 1024 working cap for VFX (4K rendering for meshes and decals since Jan 2026), Asset Manager, moderation, preloading, test bench, diagnosis table

## 3. Effect families
- [[Slash and Arc VFX]]: cards, beam crescents (4/3·r handles), mesh crescents
- [[Shockwaves and Rings]]: ground, air and dome rings; ease-out size curves
- [[Ground Debris and Craters]]: raycast rock rings, material matching, pooled debris
- [[Slam and Launch VFX]]: launch/air-hit/slam/bounce escalation, upward funnel rings, slam effects fired on body arrival
- [[Wall Breaks and Map Damage VFX]]: five-beat knock-through, seeded pooled chunk cones, per-material recipes (stone, brick, wood, glass, terrain, trees), pillar and tree topples, ultimate terrain craters, strict Luau chunk burst (untested)
- [[Dash and Movement Trails]]: Trail windows, afterimage ghosts, speed lines
- [[Auras and Charge-ups]]: telegraphs, looping auras, persistent Highlights
- [[Beam Attacks and Explosions]]: stacked beams, client end-point raycast, explosion stack
- [[Element Themes]]: fire, lightning, wind, water, ice and dark palettes plus motion signatures
- [[Deepwoken Mantra VFX Language]]: seven attunement colour codes, status visuals, answer-coded telegraph glyphs, metal and blood palettes
- Status effects on the body:
  - [[Status Effect VFX Language]]: per-status shape, colour, motion, sound, icon, onset and expiry; contested hues and reserved signals
  - [[Colour-blind Safe Combat]] (in Game Feel): simulated protan/deutan/tritan check of this palette, stun-vs-Shield collision, CVD presets
  - [[Persistent Body VFX on R6]]: limb-named attachment templates, one-Highlight priority, top-3 body rule, attribute-driven client applier (untested Luau)
  - [[Procedural Secondary Motion on R6]]: cosmetic capes, scarves and hair as client-only spring chains; wind and readability rules
  - [[Combining Status Effects Without Clutter]]: body-zone ownership, body vs bar vs icon, intensity display, per-character budgets, reactions
  - [[Status Effects in Reference Games]]: Deepwoken signatures, Elden Ring build-up, League and Dota clarity, Genshin aura icons
  - [[Elemental Reaction VFX]]: reactions replace both parent statuses with one 0.15-0.4 s burst of a new shape (steam, shatter, swirl, conduct, brittle steel, boil, shadowflame), fair steam clouds, cooldown puff, two aura pips, budgets, client hint sketch (untested). Mechanics: [[Elemental Mechanics Design]]
- [[Impact Frames and Screen Effects]]: ColorCorrection flips, silhouettes, accessibility
- [[Ultimate VFX Escalation]]: escalation ladder, cut-in banners, speed lines, ink/smoke wipes, glyph cards, domain environment swaps

## Weapons
- [[Weapon Trails and Impact VFX by Class]]: trail settings per weapon class, blade vs blunt vs pierce vs parry impacts, blood and maturity labels, spark orientation
- [[Enchant VFX Without Losing Readability]]: idle glow (L2), trail tint inside the envelope (L1), locked proc cues by category and victim status (L0), counter pips, delayed-hit warnings, banned info-hiding and invisible statuses, enemy-enchant setting, client clamp code
- Animation side: [[Weapon Classes Overview]] · [[Weapon Rigging on R6]]

## 4. Shipping it
- [[Client-side VFX Replication Pattern]]: server validates and sends ids; clients render and cull
- [[Building an Effect Library]]: templates plus EmitCount, EmitDelay, EmitDuration and MinDetail attributes; pooled EffectPlayer
- [[VFX Performance Budgets]]: overdraw, mobile caps, budget table, governor
- [[VFX Detail Levels - Selection Logic]]: effects preset, thermal proxy, distance and on-screen bands, budget governor, bake-at-load of Forge tier copies (`Gameplay`, `MinDetail`, `Lod<Tier>_*`); pure `VfxLod` chooser ran in Lune (126 checks), client `ForgeLod` untested; per-layer table in [[Forge Recipe LOD Table]]
- [[VFX Refinement Checklist]]: six passes and a diagnosis table
- [[Combat Asset Naming and Folder Structure]]: template names equal hook ids (`<move id>_<beat>`), `CC_tex_`/`CC_fb_` asset titles, Studio-owned VFX folders kept out of Rojo
- [[Roblox Packages for Combat Content]]: the VFX library as a group-owned dev/stable package pair shared by lobby and match places

## Sibling notes elsewhere in this vault
- [[Cosmetic Monetisation for Combat Games]]: VFX skins that never change readability (locked telegraph layer, skinnable identity layer inside an envelope, flourish layer out of combat).
- [[VFX Forge MOC]]: tool-side VFX workflow
- [[Hit-Stop and Impact Frames]]: freeze timing that pairs with impact VFX
- [[Combat Animation Timing]]: wind-up, contact and recovery frames that VFX sync to
- [[Camera Shake]]: shake profiles per hit tier

## Suggested build order for a new move
1. Write the layer table and tier ([[Anime Impact VFX Anatomy]], [[VFX Principles for Combat]]).
2. Block the timing with grey placeholder shapes on animation markers ([[VFX Timing and Layering]]).
3. Make or reuse textures and meshes ([[Textures and Flipbooks]], [[Painting VFX Textures - Workflow]], [[Flipbook Sheet Production]], [[Mesh VFX]], [[Mesh VFX Library Checklist]]).
4. Build the template with attributes ([[Building an Effect Library]]).
5. Wire it into the registry and broadcast ([[Client-side VFX Replication Pattern]]).
6. Run the cost audit and phone test ([[VFX Performance Budgets]]).
7. Do the refinement passes ([[VFX Refinement Checklist]]).

## Sources
- Roblox docs: [Particle emitters](https://create.roblox.com/docs/effects/particle-emitters) · [Beams](https://create.roblox.com/docs/effects/beams) · [Trails](https://create.roblox.com/docs/effects/trails) · [Highlighting](https://create.roblox.com/docs/effects/highlighting) · [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Videos: [Twist VFX, slash VFX](https://www.youtube.com/watch?v=zlKdwujvP2A) · [AzurusDIY, impact frames](https://www.youtube.com/watch?v=549Bk_To56g) · [MrWonderHow, impact frames](https://www.youtube.com/watch?v=8XsfwlHTmZY) · [DazMuky, mesh tornado](https://www.youtube.com/watch?v=Ro7cra2v6Yw) · [Paul1Rb, 3D VFX](https://www.youtube.com/watch?v=N6cfIpfklD4) · [Develuper, using VFX](https://www.youtube.com/watch?v=TkNZETIu0CM) · [TrendyV2, particles](https://www.youtube.com/watch?v=xzZeP65SSlA) · [MoldySugar, VFX scripting](https://www.youtube.com/watch?v=XXCGWREKpo0) · [Levi_CG, anime ability](https://www.youtube.com/watch?v=yX7y8zxBpVQ) · [Saint, mesh flipbook](https://www.youtube.com/watch?v=CqHzLBgeXok) · [Gabriel Aguiar, slash mesh](https://www.youtube.com/watch?v=Er99e0OOBgc) · [Stylized tornado](https://www.youtube.com/watch?v=QPHDfjiIJDE) · [Blender mesh VFX for Roblox 2026](https://www.youtube.com/watch?v=UmBCyFXHNvo) · [Nakamura impact frames](https://www.youtube.com/watch?v=xDBH0ehRqQs) · [Smears in Japanese animation](https://www.youtube.com/watch?v=5VgnF3QxTqM)
- Style guides: [League of Legends VFX style guide](https://nexus.leagueoflegends.com/wp-content/uploads/2017/10/VFX_Styleguide_final_public_hidpjqwx7lqyx0pjj3ss.pdf) · [VFX Apprentice on timing](https://www.vfxapprentice.com/blog/the-soul-of-effects-what-is-timing-in-vfx)
- DevForum: [Battlegrounds crater module](https://devforum.roblox.com/t/battlegrounds-crater-module/3370194) · [Bezier Debris](https://devforum.roblox.com/t/bezier-debris-10/4755754) · [Beginner's guide to anime VFX scripting](https://devforum.roblox.com/t/full-beginners-guide-on-scripting-animefighting-vfxvisual-effects-part-1/1610853)
- LihFolk Vault V2 (read-only, built on, not copied): VFX Design Playbook · Slash VFX Recipes - Crescent and Ring · Particle Emitters In Depth · VFX Performance Budgets and Culling · Replicating VFX - Server Validates, Clients Render · Elemental VFX Kits · Highlights and Selection Effects · Teardown - Jujutsu Shenanigans

---
tags: [vfx, elements, fire, lightning, wind, water, dark, ice, palette, roblox, anime]
source_confidence: medium (palettes and motion signatures are rule of thumb, cross-checked with the vault's element kits and the League style guide)
updated: 2026-11-05
---
# Element Themes

> [!tldr]
> - Each element needs a **palette** (white core, body hue, dark) and, more importantly, a **motion signature** that reads in greyscale. Fire rises and flickers, lightning snaps and jitters, wind arcs and streaks, water splashes heavily then falls, and dark energy implodes and spreads ink.
> - Colour is never the only identifier. Red fire and red blood, or blue ice and blue lightning, collide (vault).
> - Build one shared impact skeleton ([[Anime Impact VFX Anatomy]]) and swap **textures, colours, motion parameters and one signature layer** per element. Don't build five unrelated systems.
> - Additive (`LightEmission` 1) suits energy: fire, lightning, dark rims. Non-additive (`LightEmission` 0) suits matter: water, rock, ice, smoke.
> - Deepwoken's seven attunements show the value of a consistent per-element language across every move. Its official glyph colours are Flamecharm light orange, Frostdraw light blue, Thundercall yellow, Galebreathe green, Shadowcast purple, Ironsing light grey and Bloodrend red. Each also has a persistent status visual on the victim. Metal and blood starting palettes are in [[Deepwoken Mantra VFX Language]].
> - **Current element tokens are the colour-vision-audited ones from [[Forge Elemental Variants]] §2**: fire ember (255,95,20), lightning periwinkle (150,160,255), metal gunmetal (95,100,115), blood matte (130,0,20), shadow violet with an electric-violet rim (190,60,255), wind white at the feet. No element uses gold, yellow, amber or the blue parry candidate while the parry colour is open ([[Decisions Digest#Combat rules]] C1).

Revised 2026-11-05: palette tokens propagated from the colour-vision audit in [[Forge Elemental Variants]] (distances computed as in [[Colour-blind Safe Combat]]). Fire body (255,140,30) → ember (255,95,20) (0.07 from the amber parry candidate), the (230,60,10) red end and the cream core (255,250,220) dropped (0.05 from the hyperarmor rim; 0.06 from Shield). Lightning (120,200,255) → periwinkle (150,160,255) (0.03 from the blue parry candidate) and the yellow option removed (0.05 from stun gold). Wind's foot-level layers are white (pale teal is the Haste colour). Dark is violet only, with the rim (190,60,255) instead of near-white or magenta. Ice core is white. New Metal (gunmetal, not Ironsing grey (170,175,185), which is 0.04 from block steel) and Blood ((130,0,20), not (170,10,25), which is the Bleed status) rows. The `Fire` theme in §3 is updated to match.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Palette and signature table

| Element | Core / body / dark (RGB starting points) | Motion signature | Signature layer | Blending |
|---|---|---|---|---|
| **Fire** | (255,255,255) / **ember (255,95,20)**, no red end / (90,15,5) oxblood smoke | rises (`Acceleration` +Y 6-15), flickers (Loop flipbook), embers drift | rising embers + a cel-shaded flame flipbook; black-red smoke tail | additive body, non-additive smoke |
| **Lightning** | (255,255,255) / **periwinkle (150,160,255)**, never yellow / (25,20,70) indigo | instant, jittery, short (bolts live 0.05-0.15 s), re-randomised every 2-3 frames | procedural bolt segments (thin Neon parts or Beams between jittered points) + crackle flipbook | additive |
| **Wind** | (255,255,255) / (190,255,230) pale teal **above the knee only; every foot-level layer white** (pale teal at the feet is Haste) / *usually no dark layer* | curved arcs, spirals, streaks, fast fade | broken wind-ring and streak cards, spiral mesh | additive, low brightness, high transparency |
| **Water** | (240,255,255) foam / (30,140,255) / (5,30,90) navy | heavy splash sheets, gravity, droplets fall, lingering mist | non-additive splash cards at random angles, droplet emitter with `Acceleration` (0,-40,0) | **non-additive** (solid) |
| **Ice** | (255,255,255), glints tiny and ≤ 3 frames, never an outline / (150,220,255) / (20,50,90) | appears instantly (no fade-in), shatters into shards | shard meshes that pop in and break on a timer | non-additive shards, additive glints |
| **Dark / void / curse (shadow)** | **electric violet rim (190,60,255)** / violet (120,30,200), never crimson / (15,0,25) ink | implodes then spreads, ink tendrils, slow smoke | inky non-additive puffs with a bright violet rim; inverted impact frame | mostly non-additive, additive rim |
| **Metal** | white-hot sparks / **gunmetal (95,100,115)** / (45,48,55) | instant protrusion, gravity sparks that cool white → gunmetal (never orange) | spikes and rods at full size in 1-2 frames; spark fountain | non-additive metal, additive sparks |
| **Blood** | no bright core / **matte (130,0,20)** / (45,0,5) | viscous arcs, drops that fall and hold their size | drips and splash; never pulsing, never a body rim | **non-additive only** |
| **Earth** | (255,240,210) / (150,110,70) / (40,25,15) | heavy, chunky, gravity | crater + debris ([[Ground Debris and Craters]]) | non-additive |
| **Light / holy** | (255,255,255) / (255,230,150) / (120,80,20) | beams down, rays, soft bloom | vertical beam pillar, ray cards | additive (watch brightness) |

All RGB values are **[Rule of thumb]** starting points. Tune them on your own maps, then re-run the audit in [[Colour-blind Safe Combat]]: fire, lightning, metal, blood, wind and the shadow rim were moved on 2026-11-05 because the earlier values collided with the parry candidates, block steel, Bleed, Haste or Shield ([[Forge Elemental Variants]] §2).

## 2. Element notes

### Fire
- Two-layer fire (TrendyV2): an inner 4x4 OneShot core (`LightEmission` about 0.8, `Brightness` 5, bright to darker orange, life 0.5, Speed 0.001), plus an outer layer with a darker colour, lower LightEmission, bigger size, higher rate and a fade-out.
- Smoke on fire impacts should be dark red-brown and non-additive, never grey.
- Keep the whole fire ramp on ember (255,95,20): the older bright-to-red ramp ended at (230,60,10), which is 0.05 Oklab from the hyperarmor rim (0.01 tritan), and started near the amber parry candidate.

### Lightning
- The vault recipe has two layers: **crackle** (lightning flipbook on a small emitter, random rotation, short lives) and **bolts** (a chain of thin Neon parts or Beams between randomly offset points, re-randomised every few frames, removed within about 0.5 s) **[Measured]**.
- A lingering bolt looks like a crack in the screen, so keep it short.
- Colour is white core → periwinkle (150,160,255). Never yellow: (255,230,90) is 0.05 from the stun stars. Periwinkle is still only 0.04 (deutan) from the blue parry candidate, so lightning never puts a ring or star at the contact point ([[Forge Elemental Variants]] §2).
- The community LightningBolt module exists (Parts version prettier, ImageHandleAdornment version faster), but it is unmaintained, and its cleanup issues have been reported (DevForum). Read it before adopting it.

### Wind
- A dark smoke layer makes wind look like fire smoke (vault). Use contrast through *transparency and shape* instead: crisp white edges on a pale teal body.
- Demon-Slayer-style wind slashes: green base, darker green underlayer, yellow-green glow, faint transparent under-layers (Twist VFX).
- Pale teal (190,255,230) is exactly the Haste colour, and Haste's signature is teal streaks at the feet. Wind layers at the feet (dash ground rings, kick puffs) are white; teal only on arcs, rings and spirals at waist height or above.

### Water
- Solid colour requires `LightEmission` 0 with saturated colour and enough `Brightness` (vault). Additive water looks like ghost light.
- End with a faint mist that lingers 1-2 s at high transparency.

### Ice
- Ice that fades in reads as mist or magic (vault). Pop it in at full opacity in 1-2 frames, then shatter it.

### Dark
- Lean on **value inversion**: an inverted impact frame, a black flash with a bright rim. Dark effects need the brightest thin rim of any element so they don't vanish on dark maps.
- The rim is electric violet (190,60,255), ≥ 0.17 from every reserved token. Near-white rims sit on Shield, and magenta (255,110,220) fails against block steel and the parry candidates. A crimson dark element reads as blood, so dark is violet only ([[Colour-blind Safe Combat]] §4).

## 3. Implementation: an element as data

```lua
--!strict
export type ElementTheme = {
	core: Color3,
	body: ColorSequence,
	dark: Color3,
	additiveBody: boolean,
	gravity: number, -- studs/s^2 applied to secondaries (negative = falls)
	signature: string, -- name of the extra template layer, e.g. "Embers"
}

local Themes: { [string]: ElementTheme } = {
	Fire = {
		core = Color3.fromRGB(255, 255, 255), -- white; the cream (255,250,220) sat 0.06 from Shield
		body = ColorSequence.new(Color3.fromRGB(255, 95, 20)), -- ember; no (230,60,10) red end (hyperarmor rim)
		dark = Color3.fromRGB(90, 15, 5),
		additiveBody = true,
		gravity = 10,
		signature = "Embers",
	},
	Water = {
		core = Color3.fromRGB(240, 255, 255),
		body = ColorSequence.new(Color3.fromRGB(30, 140, 255)),
		dark = Color3.fromRGB(5, 30, 90),
		additiveBody = false,
		gravity = -40,
		signature = "Droplets",
	},
}

-- Applies a theme to a template once, at load time, so there are no per-hit property writes.
local function applyTheme(template: Instance, theme: ElementTheme)
	for _, d in template:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			local role = d:GetAttribute("Role") -- "Core" | "Body" | "Dark" | "Secondary"
			if role == "Core" then
				d.Color = ColorSequence.new(theme.core)
			elseif role == "Body" then
				d.Color = theme.body
				d.LightEmission = if theme.additiveBody then 1 else 0
			elseif role == "Dark" then
				d.Color = ColorSequence.new(theme.dark)
				d.LightEmission = 0
			elseif role == "Secondary" then
				d.Acceleration = Vector3.new(0, theme.gravity, 0)
			end
		end
	end
end
```

Bake themed copies of each template **at load** (one per element in use) and pool them. Applying a theme per hit means many property writes, which the docs flag as costly.

## Common mistakes

- Colour as the only difference between elements.
- Wind with dark smoke; ice that fades in; additive water.
- Lightning bolts that linger longer than about 0.15 s per jitter.
- A different code path per element instead of themed templates.
- Fire palettes that collide with blood or damage-number colours in a red-heavy UI.
- Element colours that sit on a reserved signal or a parry candidate: yellow lightning (stun), amber-orange fire or blue lightning (parry candidates), light-grey metal (block steel), Bleed-red blood, teal wind at the feet (Haste).

## Checklist

- [ ] Palette table per element, tested on the brightest and darkest maps.
- [ ] Each element distinct in greyscale through its motion signature.
- [ ] Themes are data and applied at load, not per hit.
- [ ] Matter non-additive, energy additive.
- [ ] Dark element has a bright thin rim.
- [ ] Tokens match [[Forge Elemental Variants]] §2, and the audit in [[Colour-blind Safe Combat]] was re-run after any change.

## Sources

- TrendyV2, ROBLOX VFX Guide #1 - Particles (two-layer fire): https://www.youtube.com/watch?v=xzZeP65SSlA
- Twist VFX, How to Make Slash VFX (wind breathing palette): https://www.youtube.com/watch?v=zlKdwujvP2A
- DevForum, Lightning Beams module: https://devforum.roblox.com/t/effect-lightning-beams-seamless-smooth-and-procedurally-animated-with-beam-like-properties/843534
- League of Legends VFX style guide (colour conventions): https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips
- Roblox docs, Improve performance: https://create.roblox.com/docs/performance-optimization/improve
- LihFolk Vault V2: Elemental VFX Kits - Fire, Ice, Earth, Water, Wind and Lightning, VFX Design Playbook (lightning, water)

Related: [[Anime PvP VFX MOC]] · [[Color and Value for Readable VFX]] · [[Building an Effect Library]] · [[VFX Forge MOC]]

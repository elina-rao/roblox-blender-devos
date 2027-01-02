---
tags: [vfx, lod, detail-levels, mobile, performance, governor, graphics-quality, thermal, vfx-forge, luau, lune, roblox]
source_confidence: medium (scripts can't read the effective quality level, per creator-docs UserGameSettings; 100/s mobile emitter cap and low-memory flipbook switch-off from the Roblox docs; engine Rate thinning from unofficial DevForum tests; caps, bands and thermal thresholds are vault rule of thumb; VfxLod ran in Lune 0.10.5 with 873 checks passing, no type checker run; the ForgeLod client sketch is untested)
updated: 2026-11-05
---
# VFX Detail Levels - Selection Logic

> [!tldr]
> - One decision per effect, made **once when it starts**:
>   1. **The effects preset** sets a ceiling: Quality → High, Balanced → Medium, Performance → Low. It's our own setting, because scripts can't read the real graphics level.
>   2. A **thermal proxy** can lower that ceiling by up to two steps.
>   3. **Role, distance and the on-screen test** cut onlookers down.
>   4. The **budget governor** steps the level down until the cost fits the client's caps.
>   5. **Comfort settings** remove shake, speed lines and flashes on top of that.
> - **Gameplay layers are never refused.** The worst case for a block, parry, guard break, telegraph or hit-confirm core is the **Core** cut, which contains only those layers. The caster, the victim and duelists never go below Low.
> - **Forge has no detail attribute**, so detail is baked. At load, the client clones every template in `ReplicatedStorage.VFX` once per level. It removes or rescales pieces by the vault attributes (`Gameplay`, `MinDetail`, `Lod<Tier>_<Name>`) and names each copy `Name@High`, `Name@Medium`, `Name@Low` or `Name@Core`. `ForgeFx.play` then emits the chosen copy unchanged. There are no per-cast property writes, and Forge only ever sees its own attributes.
> - **`VfxLod.luau`** is pure: the chooser, governor, thermal proxy, per-piece bake rule and validator. It **ran in Lune 0.10.5: 873 checks pass** (most are the element-by-recipe sweep). **`ForgeLod.luau`** is the strict client glue (bake, preset, on-screen test, comfort, play/loop wrappers) and is **untested**.
> - Layer-by-layer levels for every recipe are in [[Forge Recipe LOD Table]].

Revised 2026-11-05: `ForgeFx` `CULL_DISTANCE` is now 400 in [[Forge Recipe Book]] (safety net above the 300 maximum plus the 80-stud beam range); section 4 and the checklist updated.
Revised 2026-11-05: cost table: `Block_Spark_Chip` 11 → **12** particles at every level (Pop 1 + Sparks 8 + Grit 3, matching [[Forge Recipe - Block Spark and Perfect-Parry Flash]]); new rows `Pierce_Thrust` and `Pierce_Heavy` for [[Forge Recipe - Pierce Thrust]] (numbers from [[Forge Recipe LOD Table]]). Spec re-run from the scratch copy: 134 passed, 0 failed; the embedded `VfxLod.luau` below is the tested file.
Revised 2026-11-05: cost table: new rows `Slash_Heavy` (11 / 7 / 2 / 0 particles; parts 8 / 2 / 1 / 0 from the Arc, the Edge decal part and the 6-copy spark Bezier at High) and `Punch_Impact_Finisher` (15 / 9 / 6 / 1 particles, 1 Ring part at High to Low), matching the new budget rows in [[Forge Recipe LOD Table]] §4. Every template in the [[Forge Recipe Book]] list now has a row or a `RECIPE_OF` mapping. Spec re-run from the scratch copy: **142 passed, 0 failed**; the embedded `VfxLod.luau` is the tested file.
Revised 2026-11-05: cost table: new rows `Crater_Light` (3 / 2 / 1 particles, 4 / 3 / 3 debris parts, no Core), `Charge_Loop_Ult` (the `Charge_Loop` row plus a Gameplay chest ring: 4 parts at every level, Core kept) and `Dash_Heavy` (`Dash_Burst_Heavy`, 5 / 3 / 1 ghosts: 32 / 20 / 7 parts, ghost counts in `DASH_GHOSTS_HEAVY` via `VfxLod.ghostsFor`). `VfxLod.recipeFor` now strips the `__<Element>` suffix from element variants ([[Forge Elemental Variants]]) and returns `<recipe>__<Element>`. `VfxLod.recipe` builds that row from the base row plus the per-element particle, part and light deltas in `ELEMENT_COST` (Forge Elemental Variants §7; per-ghost packs scale with the ghost count; Core unchanged). `choose` reads rows through `VfxLod.recipe`, so `ForgeLod` needs no change. Spec extended and re-run from the scratch copy: **873 passed, 0 failed**; the embedded `VfxLod.luau` is the tested file.

Labels: **[Docs]** · **[Forge source]** (via [[VFX Forge Attribute Reference]]) · **[Community]** DevForum, unofficial · **[LihFolk]** · **[Rule of thumb]**.

## 1. The decision, in order

| Step | Input | Rule | Source |
|---|---|---|---|
| 1. Ceiling | effects preset | Quality 3 (High), Balanced 2 (Medium), Performance 1 (Low) | [[Graphics Quality and VFX Scaling]] |
| 2. Thermal | 10 s rolling median frame time | above 1.15× target for 20 s: drop one step (max 2). Below 0.85× for 60 s, and 60 s after the last change: raise one | [[Combat Performance Budget at 20+ Players]] (20 s / 60 s hysteresis); 1.15× from LihFolk |
| 3. Role | Owner / Involved / Onlooker | owner and involved keep the ceiling at any distance; onlookers follow the bands below | [[Client-side VFX Replication Pattern]] |
| 4. Distance | camera to the effect's nearest point (segment for beams and bolts) | onlooker ≤ 60 studs: ceiling − 1 (never below Low); 60-150: Low; beyond 150: Core; beyond the recipe's max (300 by default): skip | [[Combat Performance Budget at 20+ Players]] onlooker row |
| 5. On screen | viewport test with a radius margin | onlooker off screen and more than 30 studs away: Core (skip if the recipe has no Gameplay layer). Owner and involved always play | LihFolk (off-screen culling for strangers only) |
| 6. Governor | particles alive, pooled parts, lights | step down until `alive + cost ≤ cap`; below Low, onlookers fall to Core and owner and involved keep Low; Core is never refused | [[VFX Performance Budgets]] §4 |
| 7. Lights | lights alive vs cap | if the level's light would pass the cap, remove the Light from this clone | [[Graphics Quality and VFX Scaling]] (2 / 1 / 0 per cast) |
| 8. Comfort | shake slider, speed lines, FlashGate | scale `CameraShake` `Amplitude`; remove `ScreenFx` parts with `ComfortKind "SpeedLines"` when speed lines are off; ask the FlashGate for `ComfortKind "Flash"` | [[Photosensitivity and Motion Settings]] |

Comfort comes last and is independent of the level. A Quality-preset player with reduced motion gets High detail with no shake. A Performance player keeps the perfect-parry lines unless they turn speed lines off.

## 2. The effects preset (scripts can't read the real level)

- `UserGameSettings.GraphicsQualityLevel` and `MaxQualityEnabled` are `RobloxScriptSecurity`. `SavedQualityLevel` is readable but usually `Automatic` **[Docs]**. The engine's own scaling isn't published level by level, so we ship our own three-way setting ([[Graphics Quality and VFX Scaling]] §2).
- **Default on first launch** (the vault's pattern):
  - Console (`GuiService:IsTenFootInterface()`): Balanced.
  - Touch without a keyboard: Performance when the shorter viewport side is under 600 px (a phone), Balanced at 600 px or more (a tablet). The cut is a rule of thumb.
  - PC: by the saved slider. Levels 1-4 give Performance, 5-7 Balanced, 8+ or Automatic Quality. The thermal proxy corrects a weak PC.
- The player can change it at any time. Save it with the other settings ([[Accessibility Settings Menu for Combat Games]]). `ForgeLod.setPreset` also swaps the governor caps.

**How the engine's own scaling interacts.** Each effect decides once whether to rely on the engine:

| Emission | What the engine does at low graphics levels | Consequence here |
|---|---|---|
| `Emit(n)` bursts (most Forge layers) | Disputed: "emits regardless of graphics level" vs "does lower" **[Community]**. LihFolk measured bursts **not** thinned | We scale `EmitCount` ourselves. Gameplay bursts are never scaled |
| `Rate` streams (charge, beam) | Reported as roughly `Rate × level / 10` (a 2022 user test, unofficial) **[Community]** | Our ×0.6 and ×0.35 may stack with the engine's cut, so decor streams can look thin at level 1, which is acceptable. Telegraph streams may be thinned by the engine whatever we do, so no telegraph may rely on a stream alone ([[Forge Recipe LOD Table]] §5.4) |
| Grid flipbooks | "clients automatically deactivate flipbooks when they are low on memory" **[Docs]** | Low uses single-frame textures; Gameplay layers never use sheets |
| Per-emitter rate | 400/s desktop, 100/s mobile **[Docs]** | All recipe streams are ≤ 40/s, so nothing hits the cap |
| Shadows, SunRays, bloom | shadows off below level 4; others "may" differ **[Docs]** | No recipe relies on them; white cores are white without bloom |

## 3. Caps the governor enforces

| Cap (alive on this client) | Quality | Balanced | Performance | Basis |
|---|---|---|---|---|
| Particles | 2,000 | 1,600 | 1,200 | ≤ 1,500-2,000 per client [[VFX Performance Budgets]]; Performance set lower **[Rule of thumb]** |
| Pooled + cloned VFX parts | 120 | 100 | 80 | Forge's shared pool is 150; staying under it avoids overflow cloning and GC churn ([[VFX Forge Performance]]) |
| VFX lights | 4 | 2 | 0 | LihFolk "≤ 4 stylised effect lights at once"; Graphics note "off on Performance" |
| Highlights from VFX | **[v2]** 1 hero bolt fill | 0 | 0 | the first Highlight costs up to about 1 ms of GPU on mobile **[Docs]**; body hit-confirm Highlights are pooled per fighter, outside this governor |

The cost of each level comes from the recipe's row in [[Forge Recipe LOD Table]] §4. It is released after the level's life. For loops and holds, it is released when the caller stops the effect.

**Not done here, and worth adding:**
- A **per-caster window** (about 3,200 particles per 2 s per caster in the LihFolk reference project). A spammer can still fill the global cap with M1s, which then pushes everyone else's decor down.
- **Screen-share** accounting: overdraw can't be counted from properties.

## 4. Mapping onto Forge and the vault's EffectPlayer

Two playback paths exist in the vault. Both read the same `MinDetail` convention, but at different times:

| | `EffectPlayer` ([[Building an Effect Library]]) | Forge path (`ForgeFx` + this note) |
|---|---|---|
| Who emits | our code: `Emit`, `Enabled`, `task.delay` | Forge's `EmitModule.emit(clone)` |
| When `MinDetail` is read | at play, per piece, on a pooled clone | **once at load**, by the baker |
| Count scaling | `EmitCount × detail` at play | written into the baked copy's `EmitCount` attribute |
| Why the difference | the pool reuses one clone, and our player reads attributes anyway | Forge reads attributes from the clone it is given. 1.4.5 writes missing defaults back on every emit, and v2's `cacheAttributes` caches ReplicatedStorage effects on the client. Editing per cast would add property churn and, on v2, might hit a stale cache |

**Attribute contract** (none of these are Forge attributes; Forge ignores them):

| Attribute | On | Type | Meaning |
|---|---|---|---|
| `Gameplay` | any effect piece | boolean | L0 layer: never removed, never auto-scaled, kept in Core. Allowed overrides: `Fill_Transparency_Start/End`, `FlipbookEnabled` only |
| `MinDetail` | any instance, including a `Rings` folder or a whole `ScreenFx` part | number 0-1 | removed when the level's detail (1 / 0.6 / 0.35) is below it. Use 0.6 (gone at Low) or 1 (High only) |
| `Lod<Tier>_<Name>` | any piece | any | explicit value for that level. `Rate`, `Texture`, `FlipbookLayout` (string enum name) and `Enabled` set the **property**; every other name sets the Forge **attribute** (`LodMedium_Segments 6`, `LodLow_Amount NumberRange(2, 3)`). Explicit values beat automatic scaling |
| `ComfortKind` | `ScreenFx` part | `"SpeedLines"` / `"Flash"` | removed when speed lines are off / when the FlashGate refuses |
| `LoopStream` (existing) | ParticleEmitter | boolean | `ForgeFx.startLoop` enables it; its `Rate` scales like any decor stream |

What the baker treats as an effect piece:
- ParticleEmitter, Beam, Trail, Light and RayValue (Tween Property or `CameraShake`)
- a Model with `Start` and `End` (Mesh VFX)
- a BasePart with `Enabled = true` (Screen Effect)
- an Attachment tagged `Shockwave`, `BezierParticle`, `LightningBolt` or `ConstantVFX`
- any instance carrying one of the attributes above

Structure (Root, plain Attachments, Start/End parts) is never touched, so Forge's structural rules still hold in every copy, including the Spin attributes the 1.4.5 Screen Effect needs.

**Forge version notes:**
- Installed **1.4.5**: `emit` reads `EmitCount` with a default of 1. The baker never writes 0. Pieces are removed instead, because 1.4.5 behaviour with count 0 hasn't been checked.
- **v2.3+**: every emitter must have an `EmitCount` attribute in a live game or it is skipped. The validator warns about any that lack one.
- **v2**: whether `cacheAttributes` keys on the template or on each clone hasn't been checked. Baking before the first emit should make it moot, but test it after an upgrade ([[VFX Forge Gotchas and Version Differences]]).
- `ForgeFx.cloneTemplate` culls by distance from the effect's **origin**. Its `CULL_DISTANCE` is now **400** in [[Forge Recipe Book]] (was 300): a safety net above this module's 300 maximum plus the 80-stud beam range, so beams measured by segment aren't culled twice. Distance is decided here only.

## 5. Pure module: `VfxLod.luau` (ran in Lune)

`ReplicatedStorage/Shared/VfxLod`. It uses no Roblox API, so it loads under Lune.

**Test result (2026-11-05, Lune 0.10.5): 873 passed, 0 failed** (126 before the two pierce rows, 134 before the `Slash_Heavy` and `Punch_Impact_Finisher` rows, 142 before the three delta rows and the element costs; the per-recipe monotonic check covers each new row). The spec covers:
- preset ceilings and thermal floors
- all four onlooker distance bands, the 300 / 150 maximums and a NaN distance
- the off-screen rules, including the 30-stud grace and owner exemption
- governor pressure: one-step downgrade, owner kept at Low, onlookers falling to Core, decor-only recipes skipped, guard break never skipped
- light dropping
- governor expiry, release and life override
- the thermal proxy: no drop before 20 s, drop at 20 s, cap at 2, median ignores isolated spikes, no rise before 60 s, rise after
- every bake rule: scaling, floor 1, loop streams, Gameplay exemption, Core, `MinDetail` 0.6 and 1, attribute and property overrides, allowlist
- the validator
- monotonic per-level costs for every recipe
- the `Crater_Light`, `Charge_Loop_Ult` and `Dash_Heavy` rows (Core or none, max distance, ghost-count part sums)
- element variants: `splitElement`, `recipeFor` with mirrors, dash parts, unknown suffixes; exact deltas for fire, ice, lightning, wind and blood rows; per-ghost packs for normal and heavy dash; aliases (finisher, ult loop, heavy dash); a base cost for elements without a delta row; the cache; `choose` using the element cost and stepping down on it; and a sweep of every element × recipe row (monotonic, Core ≤ Low, non-negative, inside the M1, Heavy and Aura row caps)

Two of the first failures were mistakes in the test's own arithmetic (1/70 s isn't below 0.85 × 1/60 s; a 6-particle Low still fit under the cap). The tests were fixed, not the module.

No type checker (luau-analyze, luau-lsp) was available, so `--!strict` typing is unverified. Expect small annotation fixes in Studio.

```luau
--!strict
-- VfxLod: pure detail-level chooser, budget governor, thermal proxy and per-piece bake rules
-- for the Forge recipes. No Roblox API: time and camera facts are passed in, so it runs in Lune.

export type TierName = "High" | "Medium" | "Low" | "Core" | "Skip"
export type Preset = "Quality" | "Balanced" | "Performance"
export type Role = "Owner" | "Involved" | "Onlooker"

export type Cost = { particles: number, parts: number, lights: number, life: number? }
export type Recipe = {
	maxDistance: number,
	High: Cost,
	Medium: Cost,
	Low: Cost,
	Core: Cost?, -- nil: the recipe has no Gameplay layer, so it has no gameplay-only cut
}

export type Caps = { particles: number, parts: number, lights: number }
export type Snapshot = { particles: number, parts: number, lights: number, caps: Caps }

export type Request = {
	recipe: string,
	preset: Preset,
	thermalDrop: number, -- 0..2 steps from the thermal proxy
	role: Role,
	distance: number, -- studs from the camera to the nearest point of the effect
	onScreen: boolean,
}

export type Decision = {
	tier: TierName,
	reason: string,
	dropLights: boolean,
	cost: Cost?,
}

export type PieceResult = {
	remove: boolean,
	attrs: { [string]: any },
	props: { [string]: any },
}

local VfxLod = {}

VfxLod.DETAIL = table.freeze({ High = 1, Medium = 0.6, Low = 0.35, Core = 0 })
local RANK: { [string]: number } = { Core = 0, Low = 1, Medium = 2, High = 3 }
local NAME_OF_RANK: { [number]: TierName } = { [0] = "Core", [1] = "Low", [2] = "Medium", [3] = "High" }
local PRESET_RANK: { [string]: number } = { Performance = 1, Balanced = 2, Quality = 3 }

VfxLod.CAPS = table.freeze({
	Quality = table.freeze({ particles = 2000, parts = 120, lights = 4 }),
	Balanced = table.freeze({ particles = 1600, parts = 100, lights = 2 }),
	Performance = table.freeze({ particles = 1200, parts = 80, lights = 0 }),
})

VfxLod.NEAR = 60 -- onlookers: one tier below the ceiling inside this
VfxLod.MID = 150 -- onlookers: Low up to this, gameplay-only (Core) beyond
VfxLod.OFFSCREEN_GRACE = 30 -- off-screen onlookers closer than this still get the near rule
VfxLod.DASH_GHOSTS = table.freeze({ High = 4, Medium = 2, Low = 1, Core = 0, Skip = 0 })
VfxLod.DASH_GHOSTS_HEAVY = table.freeze({ High = 5, Medium = 3, Low = 1, Core = 0, Skip = 0 }) -- Dash_Burst_Heavy, 2-frame intervals

local function cost(p: number, parts: number, lights: number, life: number?): Cost
	return table.freeze({ particles = p, parts = parts, lights = lights, life = life })
end

-- Numbers from Forge Recipe LOD Table (peak particles, pooled + cloned parts, lights, life s).
-- life nil = held until the caller releases it (loops, beams with a per-cast hold).
VfxLod.RECIPES = table.freeze({
	Slash_Light = table.freeze({ maxDistance = 300, High = cost(11, 1, 0, 0.33), Medium = cost(7, 1, 0, 0.33), Low = cost(2, 1, 0, 0.33), Core = cost(0, 0, 0, 0.1) }),
	Slash_Heavy = table.freeze({ maxDistance = 300, High = cost(11, 8, 0, 0.33), Medium = cost(7, 2, 0, 0.33), Low = cost(2, 1, 0, 0.33), Core = cost(0, 0, 0, 0.1) }), -- Slash_Light + Edge decal part (H/M) + spark Bezier 6 parts (H only); ScreenFx not counted (Revised 2026-11-05)
	Punch_Impact_Light = table.freeze({ maxDistance = 300, High = cost(9, 0, 0, 0.45), Medium = cost(6, 0, 0, 0.45), Low = cost(3, 0, 0, 0.27), Core = cost(1, 0, 0, 0.05) }),
	Punch_Impact_Finisher = table.freeze({ maxDistance = 300, High = cost(15, 1, 0, 0.45), Medium = cost(9, 1, 0, 0.45), Low = cost(6, 1, 0, 0.3), Core = cost(1, 0, 0, 0.05) }), -- light + Burst 2/1/1 + Ring part + Sparks 10/6/4 (Revised 2026-11-05)
	Punch_Impact = table.freeze({ maxDistance = 300, High = cost(19, 8, 1, 1.6), Medium = cost(12, 5, 1, 1.6), Low = cost(6, 1, 0, 0.3), Core = cost(1, 0, 0, 0.07) }),
	Dash = table.freeze({ maxDistance = 150, High = cost(14, 26, 0, 0.45), Medium = cost(8, 14, 0, 0.45), Low = cost(1, 7, 0, 0.45) }),
	Dash_Heavy = table.freeze({ maxDistance = 150, High = cost(14, 32, 0, 0.45), Medium = cost(8, 20, 0, 0.45), Low = cost(1, 7, 0, 0.45) }), -- Dash with 5/3/1 cloned ghosts (6 parts each); ScreenFx speed lines not counted (Revised 2026-11-05)
	Charge_Loop = table.freeze({ maxDistance = 300, High = cost(25, 2, 0), Medium = cost(20, 2, 0), Low = cost(14, 2, 0), Core = cost(14, 2, 0) }),
	Charge_Loop_Ult = table.freeze({ maxDistance = 300, High = cost(25, 4, 0), Medium = cost(20, 4, 0), Low = cost(14, 4, 0), Core = cost(14, 4, 0) }), -- Charge_Loop + Gameplay ChestRing (ConstantVFX Rate 3, about 2 copies alive) (Revised 2026-11-05)
	Charge_Release = table.freeze({ maxDistance = 300, High = cost(15, 1, 0, 0.42), Medium = cost(9, 1, 0, 0.42), Low = cost(6, 1, 0, 0.42), Core = cost(1, 0, 0, 0.05) }),
	Beam_Attack = table.freeze({ maxDistance = 300, High = cost(35, 0, 0), Medium = cost(19, 0, 0), Low = cost(6, 0, 0), Core = cost(1, 0, 0) }),
	Shockwave_Ground = table.freeze({ maxDistance = 300, High = cost(1, 2, 0, 0.67), Medium = cost(1, 1, 0, 0.67), Low = cost(0, 1, 0, 0.32), Core = cost(0, 1, 0, 0.32) }),
	Shockwave_Air = table.freeze({ maxDistance = 200, High = cost(0, 2, 0, 0.27), Medium = cost(0, 2, 0, 0.27), Low = cost(0, 1, 0, 0.22) }),
	Crater_Heavy = table.freeze({ maxDistance = 150, High = cost(7, 28, 0, 6.2), Medium = cost(5, 19, 0, 4.7), Low = cost(2, 4, 0, 4.5) }),
	Crater_Light = table.freeze({ maxDistance = 150, High = cost(3, 4, 0, 2.9), Medium = cost(2, 3, 0, 2.9), Low = cost(1, 3, 0, 2.9) }), -- Debris (2,4) -> (2,3) chunks + DustPuff 3/2/1; no rings, no crack (Revised 2026-11-05)
	Lightning_Strike = table.freeze({ maxDistance = 300, High = cost(22, 1, 1, 2.0), Medium = cost(13, 1, 1, 2.0), Low = cost(7, 0, 0, 0.45), Core = cost(1, 0, 0, 0.15) }),
	Block_Spark = table.freeze({ maxDistance = 300, High = cost(6, 0, 0, 0.2), Medium = cost(6, 0, 0, 0.2), Low = cost(6, 0, 0, 0.2), Core = cost(6, 0, 0, 0.2) }),
	Block_Spark_Chip = table.freeze({ maxDistance = 300, High = cost(12, 0, 0, 0.3), Medium = cost(12, 0, 0, 0.3), Low = cost(12, 0, 0, 0.3), Core = cost(12, 0, 0, 0.3) }), -- Pop 1 + Sparks 8 + Grit 3 (was 11, Revised 2026-11-05)
	Parry_Spark = table.freeze({ maxDistance = 300, High = cost(12, 0, 0, 0.17), Medium = cost(12, 0, 0, 0.17), Low = cost(12, 0, 0, 0.17), Core = cost(12, 0, 0, 0.17) }),
	Parry_Perfect = table.freeze({ maxDistance = 300, High = cost(20, 0, 1, 0.27), Medium = cost(20, 0, 1, 0.27), Low = cost(20, 0, 0, 0.27), Core = cost(19, 0, 0, 0.27) }),
	Guard_Break = table.freeze({ maxDistance = 300, High = cost(27, 1, 0, 0.75), Medium = cost(27, 1, 0, 0.75), Low = cost(27, 1, 0, 0.75), Core = cost(26, 1, 0, 0.75) }),
	Pierce_Thrust = table.freeze({ maxDistance = 300, High = cost(7, 1, 0, 0.2), Medium = cost(5, 1, 0, 0.2), Low = cost(3, 0, 0, 0.18), Core = cost(1, 0, 0, 0.07) }),
	Pierce_Heavy = table.freeze({ maxDistance = 300, High = cost(16, 1, 0, 0.33), Medium = cost(10, 1, 0, 0.33), Low = cost(5, 0, 0, 0.22), Core = cost(1, 0, 0, 0.07) }),
} :: { [string]: Recipe })

-- Template name -> recipe key (mirrored and per-step templates share one row).
VfxLod.RECIPE_OF = table.freeze({
	Slash_Light_A = "Slash_Light",
	Slash_Light_B = "Slash_Light",
	Dash_Burst = "Dash",
	Dash_Arrive = "Dash",
	Dash_Ghost = "Dash",
	Dash_Burst_Heavy = "Dash_Heavy",
	Lightning_Strike_v2 = "Lightning_Strike",
} :: { [string]: string })

-- Per-element cost deltas from Forge Elemental Variants section 7 (packs only; Gameplay layers and
-- Core never change). Arrays are { High, Medium, Low }. perGhost = a decor pack on every dash ghost.
export type ElementCost = { particles: { number }?, parts: { number }?, lights: { number }?, perGhost: number? }
local function ec(particles: { number }?, parts: { number }?, lights: { number }?, perGhost: number?): ElementCost
	return table.freeze({ particles = particles, parts = parts, lights = lights, perGhost = perGhost })
end
VfxLod.ELEMENT_SEP = "__"
VfxLod.ELEMENT_COST = table.freeze({
	Fire = table.freeze({
		Slash_Light = ec({ 3, 2, 0 }),
		Punch_Impact_Light = ec({ 3, 2, 0 }),
		Punch_Impact = ec({ 7, 4, 1 }),
		Dash = ec({ 5, 3, 0 }),
		Charge_Loop = ec({ 3, 2, 0 }),
		Charge_Release = ec({ 4, 2, 0 }),
	}),
	Ice = table.freeze({
		Slash_Light = ec({ 0, 0, 2 }), -- -Wind, +ShatterShards 5 (K)
		Punch_Impact = ec({ 8, 5, 3 }, { -1, -1, -1 }), -- -Ring part, +ShardBloom and ShatterShards (K)
		Dash = ec(nil, nil, nil, 3), -- GhostShatter 3 per ghost (D)
	}),
	Lightning = table.freeze({
		Slash_Light = ec({ -7, -5, -1 }),
		Punch_Impact_Light = ec({ 0, 0, 1 }), -- Crackle (K)
		Punch_Impact = ec({ 3, 2, 2 }, { -1, -1, -1 }), -- -Ring part, +ArcForkA/B (K)
		Dash = ec({ -2, -1, 0 }),
	}),
	Wind = table.freeze({
		Slash_Light = ec({ -1, -1, -1 }),
		Punch_Impact = ec({ 6, 4, 0 }, { -6, -4, 0 }, { -1, -1, 0 }), -- -Rocks, -Light
		Dash = ec({ 2, 1, 0 }),
		Charge_Loop = ec({ -3, -2, 0 }),
		Charge_Release = ec({ -2, -1, -1 }),
	}),
	Shadow = table.freeze({
		Slash_Light = ec({ 3, 2, 0 }),
		Punch_Impact = ec({ 7, 4, 0 }, nil, { -1, -1, 0 }), -- -Light
	}),
	Metal = table.freeze({
		Slash_Light = ec({ 2, 1, 1 }),
		Punch_Impact = ec({ 4, 2, 0 }),
	}),
	Blood = table.freeze({
		Slash_Light = ec({ -2, -1, 0 }),
		Punch_Impact = ec({ 2, 1, 0 }, nil, { -1, -1, 0 }), -- -Light
		Dash = ec(nil, nil, nil, 2), -- GhostDrip 2 per ghost (D)
		Charge_Loop = ec({ -3, -2, 0 }),
	}),
} :: { [string]: { [string]: ElementCost } })

-- Recipes that are deltas of a base template take the base's element delta.
VfxLod.ELEMENT_COST_ALIAS = table.freeze({
	Punch_Impact_Finisher = "Punch_Impact_Light",
	Dash_Heavy = "Dash",
	Charge_Loop_Ult = "Charge_Loop",
} :: { [string]: string })

-- "Punch_Impact_Light__Fire" -> "Punch_Impact_Light", "Fire". No suffix -> name, nil.
function VfxLod.splitElement(templateName: string): (string, string?)
	local at = string.find(templateName, VfxLod.ELEMENT_SEP, 1, true)
	if not at then
		return templateName, nil
	end
	local element = string.sub(templateName, at + #VfxLod.ELEMENT_SEP)
	return string.sub(templateName, 1, at - 1), if element == "" then nil else element
end

-- Template name -> cost key for choose. Element variants become "<recipe>__<Element>" when the
-- element has a cost table; any other suffix is stripped, so the variant costs as its base.
function VfxLod.recipeFor(templateName: string): string
	local base, element = VfxLod.splitElement(templateName)
	local key = VfxLod.RECIPE_OF[base] or base
	if element and VfxLod.ELEMENT_COST[element] then
		return `{key}{VfxLod.ELEMENT_SEP}{element}`
	end
	return key
end

-- Dash ghost count for a cost key and tier (heavy dash has its own table).
function VfxLod.ghostsFor(recipeKey: string, tier: TierName): number
	local base = VfxLod.splitElement(recipeKey)
	local list: { [string]: number } = if base == "Dash_Heavy" then VfxLod.DASH_GHOSTS_HEAVY else VfxLod.DASH_GHOSTS
	return list[tier] or 0
end

local TIER_INDEX: { [string]: number } = { High = 1, Medium = 2, Low = 3 }
local derived: { [string]: Recipe | false } = {}

local function withDelta(base: Cost, baseKey: string, tier: TierName, d: ElementCost): Cost
	local i = TIER_INDEX[tier]
	local p = base.particles + (if d.particles then d.particles[i] else 0)
	local perGhost = d.perGhost
	if perGhost then
		local per = if tier == "High"
			then perGhost
			elseif tier == "Medium" then math.max(1, math.round(perGhost * VfxLod.DETAIL.Medium))
			else 0 -- decor pack: gone at Low
		p += per * VfxLod.ghostsFor(baseKey, tier)
	end
	local parts = base.parts + (if d.parts then d.parts[i] else 0)
	local lights = base.lights + (if d.lights then d.lights[i] else 0)
	return cost(math.max(0, p), math.max(0, parts), math.max(0, lights), base.life)
end

-- Cost row for a key from recipeFor: a base row, or a base row plus its element delta (cached).
function VfxLod.recipe(key: string): Recipe?
	local direct = VfxLod.RECIPES[key]
	if direct then
		return direct
	end
	local cached = derived[key]
	if cached ~= nil then
		return if cached then cached else nil
	end
	local baseKey, element = VfxLod.splitElement(key)
	local base = VfxLod.RECIPES[baseKey]
	local deltas = if element then VfxLod.ELEMENT_COST[element] else nil
	if not (base and deltas) then
		derived[key] = false
		return nil
	end
	local d = deltas[baseKey] or deltas[VfxLod.ELEMENT_COST_ALIAS[baseKey] or ""]
	local r: Recipe = base
	if d then
		r = table.freeze({
			maxDistance = base.maxDistance,
			High = withDelta(base.High, baseKey, "High", d),
			Medium = withDelta(base.Medium, baseKey, "Medium", d),
			Low = withDelta(base.Low, baseKey, "Low", d),
			Core = base.Core, -- Gameplay layers are identical for every element
		})
	end
	derived[key] = r
	return r
end

function VfxLod.ceiling(preset: Preset, thermalDrop: number): number
	local rank = PRESET_RANK[preset] or 1
	return math.max(1, rank - math.max(0, math.floor(thermalDrop)))
end

local function fits(s: Snapshot, c: Cost): boolean
	return s.particles + c.particles <= s.caps.particles and s.parts + c.parts <= s.caps.parts
end

local function costOf(recipe: Recipe, rank: number): Cost?
	local name = NAME_OF_RANK[rank]
	if name == "High" then
		return recipe.High
	elseif name == "Medium" then
		return recipe.Medium
	elseif name == "Low" then
		return recipe.Low
	end
	return recipe.Core
end

-- Decide once, when the effect starts. Gameplay layers (Core) are never refused by the budget.
function VfxLod.choose(req: Request, s: Snapshot): Decision
	local recipe = VfxLod.recipe(req.recipe)
	if not recipe then
		return { tier = "Skip", reason = "unknown recipe", dropLights = false, cost = nil }
	end
	if req.distance ~= req.distance or req.distance > recipe.maxDistance then
		return { tier = "Skip", reason = "beyond max distance", dropLights = false, cost = nil }
	end

	local rank = VfxLod.ceiling(req.preset, req.thermalDrop)
	local reason = "preset"
	if req.role == "Onlooker" then
		if not req.onScreen and req.distance > VfxLod.OFFSCREEN_GRACE then
			rank, reason = 0, "onlooker off screen"
		elseif req.distance > VfxLod.MID then
			rank, reason = 0, "onlooker far"
		elseif req.distance > VfxLod.NEAR then
			rank, reason = math.min(rank, 1), "onlooker mid"
		else
			rank, reason = math.max(1, rank - 1), "onlooker near"
		end
	end

	if rank >= 1 then
		local start = rank
		while rank >= 1 do
			local c = costOf(recipe, rank) :: Cost
			if fits(s, c) then
				break
			end
			rank -= 1
		end
		if rank < start then
			reason = "budget"
		end
		if rank < 1 then
			-- Even Low does not fit. Your own and your duel's effects keep Low; onlookers fall to Core.
			if req.role ~= "Onlooker" then
				rank = 1
			else
				rank = 0
			end
		end
	end

	local c = costOf(recipe, rank)
	if not c then
		return { tier = "Skip", reason = reason .. ", no gameplay layer", dropLights = false, cost = nil }
	end
	local dropLights = c.lights > 0 and s.lights + c.lights > s.caps.lights
	return { tier = NAME_OF_RANK[rank], reason = reason, dropLights = dropLights, cost = c }
end

----------------------------------------------------------------------------------------------
-- Governor: rolling estimate of what is alive on this client. Time is passed in.
----------------------------------------------------------------------------------------------
type Entry = { particles: number, parts: number, lights: number, expires: number? }
export type Governor = {
	caps: Caps,
	entries: { [number]: Entry },
	nextId: number,
	setCaps: (self: Governor, caps: Caps) -> (),
	snapshot: (self: Governor, now: number) -> Snapshot,
	admit: (self: Governor, c: Cost, now: number, lifeOverride: number?, dropLights: boolean?) -> number,
	release: (self: Governor, id: number) -> (),
}

local GovernorMethods = {}

function GovernorMethods.setCaps(self: Governor, caps: Caps)
	self.caps = caps
end

function GovernorMethods.snapshot(self: Governor, now: number): Snapshot
	local p, parts, lights = 0, 0, 0
	for id, e in self.entries do
		if e.expires and e.expires <= now then
			self.entries[id] = nil
		else
			p += e.particles
			parts += e.parts
			lights += e.lights
		end
	end
	return { particles = p, parts = parts, lights = lights, caps = self.caps }
end

function GovernorMethods.admit(self: Governor, c: Cost, now: number, lifeOverride: number?, dropLights: boolean?): number
	local id = self.nextId
	self.nextId += 1
	local life = lifeOverride or c.life
	self.entries[id] = {
		particles = c.particles,
		parts = c.parts,
		lights = if dropLights then 0 else c.lights,
		expires = if life then now + life else nil,
	}
	return id
end

function GovernorMethods.release(self: Governor, id: number)
	self.entries[id] = nil
end

function VfxLod.newGovernor(caps: Caps): Governor
	local g = {
		caps = caps,
		entries = {},
		nextId = 1,
		setCaps = GovernorMethods.setCaps,
		snapshot = GovernorMethods.snapshot,
		admit = GovernorMethods.admit,
		release = GovernorMethods.release,
	}
	return g :: Governor
end

----------------------------------------------------------------------------------------------
-- Thermal proxy: 10 s rolling median frame time. Above 1.15x target for 20 s drops one step;
-- below 0.85x target for 60 s (and 60 s after the last change) raises one step. Max drop 2.
----------------------------------------------------------------------------------------------
export type Thermal = {
	target: number,
	samples: { { t: number, ft: number } },
	drop: number,
	overSince: number?,
	underSince: number?,
	lastChange: number,
	sample: (self: Thermal, frameTime: number, now: number) -> number,
}

local function median(list: { { t: number, ft: number } }): number
	local values = table.create(#list)
	for i, s in list do
		values[i] = s.ft
	end
	table.sort(values)
	local n = #values
	if n == 0 then
		return 0
	elseif n % 2 == 1 then
		return values[(n + 1) // 2]
	end
	return (values[n // 2] + values[n // 2 + 1]) / 2
end

local function thermalSample(self: Thermal, frameTime: number, now: number): number
	table.insert(self.samples, { t = now, ft = frameTime })
	while #self.samples > 0 and self.samples[1].t < now - 10 do
		table.remove(self.samples, 1)
	end
	local m = median(self.samples)
	if m > self.target * 1.15 then
		self.underSince = nil
		self.overSince = self.overSince or now
		if now - (self.overSince :: number) >= 20 and self.drop < 2 then
			self.drop += 1
			self.overSince = now
			self.lastChange = now
		end
	elseif m < self.target * 0.85 then
		self.overSince = nil
		self.underSince = self.underSince or now
		if self.drop > 0 and now - (self.underSince :: number) >= 60 and now - self.lastChange >= 60 then
			self.drop -= 1
			self.underSince = now
			self.lastChange = now
		end
	else
		self.overSince = nil
		self.underSince = nil
	end
	return self.drop
end

function VfxLod.newThermal(targetFrameTime: number): Thermal
	local t = {
		target = targetFrameTime,
		samples = {},
		drop = 0,
		overSince = nil,
		underSince = nil,
		lastChange = -math.huge,
		sample = thermalSample,
	}
	return t :: Thermal
end

----------------------------------------------------------------------------------------------
-- Bake rules for one effect piece. Custom attributes (not Forge's):
--   Gameplay (bool)      never removed, never auto-scaled (L0 telegraph / hit confirm / outcome)
--   MinDetail (number)   removed when the tier's detail is below it (0.6 = gone at Low, 1 = High only)
--   Lod<Tier>_<Name>     explicit per-tier value; Rate/Texture/FlipbookLayout/Enabled go to the
--                        property, every other name to the Forge attribute of that name
----------------------------------------------------------------------------------------------
local PROPERTY_OVERRIDES: { [string]: boolean } = { Rate = true, Texture = true, FlipbookLayout = true, Enabled = true }
local GAMEPLAY_OVERRIDE_OK: { [string]: boolean } = {
	Fill_Transparency_Start = true,
	Fill_Transparency_End = true,
	FlipbookEnabled = true,
}

function VfxLod.piece(className: string, attrs: { [string]: any }, rate: number?, tier: TierName): PieceResult
	local result: PieceResult = { remove = false, attrs = {}, props = {} }
	if tier == "Skip" then
		result.remove = true
		return result
	end
	local gameplay = attrs.Gameplay == true
	if tier == "Core" then
		result.remove = not gameplay
		return result
	end
	local detail = VfxLod.DETAIL[tier]
	local minDetail = if type(attrs.MinDetail) == "number" then attrs.MinDetail else 0
	if not gameplay and minDetail > detail + 1e-9 then
		result.remove = true
		return result
	end
	if not gameplay and className == "ParticleEmitter" and detail < 1 then
		local count = attrs.EmitCount
		if type(count) == "number" and count > 0 then
			result.attrs.EmitCount = math.max(1, math.round(count * detail))
		end
		if rate and rate > 0 then
			result.props.Rate = math.max(1, math.round(rate * detail))
		end
	end
	local prefix = `Lod{tier}_`
	for key, value in attrs do
		if string.sub(key, 1, #prefix) == prefix then
			local name = string.sub(key, #prefix + 1)
			if not gameplay or GAMEPLAY_OVERRIDE_OK[name] then
				if PROPERTY_OVERRIDES[name] then
					result.props[name] = value
				else
					result.attrs[name] = value
				end
			end
		end
	end
	return result
end

-- Authoring checks, run in a command-bar audit or at client start.
function VfxLod.validate(className: string, attrs: { [string]: any }): { string }
	local problems = {}
	if className == "ParticleEmitter" and type(attrs.EmitCount) ~= "number" then
		table.insert(problems, "ParticleEmitter without EmitCount (skipped by Forge v2.3+)")
	end
	local gameplay = attrs.Gameplay == true
	if gameplay and type(attrs.MinDetail) == "number" and attrs.MinDetail > 0 then
		table.insert(problems, "Gameplay piece with MinDetail > 0 (gameplay layers are never stripped)")
	end
	if attrs.MinDetail ~= nil and (type(attrs.MinDetail) ~= "number" or attrs.MinDetail < 0 or attrs.MinDetail > 1) then
		table.insert(problems, "MinDetail must be a number from 0 to 1")
	end
	for key in attrs do
		local tierName, name = string.match(key, "^Lod(%a+)_(.+)$")
		if tierName then
			if tierName ~= "High" and tierName ~= "Medium" and tierName ~= "Low" then
				table.insert(problems, `unknown tier in {key}`)
			elseif gameplay and not GAMEPLAY_OVERRIDE_OK[name :: string] then
				table.insert(problems, `{key} on a Gameplay piece is ignored`)
			end
		end
	end
	return problems
end

return table.freeze(VfxLod)
```

The spec (`VfxLod.spec.luau`, run with `lune run VfxLod.spec.luau` next to the module) is kept out of the game; an excerpt of its shape:

```luau
local full = { particles = 1999, parts = 0, lights = 0, caps = VfxLod.CAPS.Quality }
local d = VfxLod.choose({ recipe = "Punch_Impact", preset = "Quality", thermalDrop = 0,
	role = "Owner", distance = 5, onScreen = true }, full)
assert(d.tier == "Low" and d.reason == "budget") -- your own heavy never vanishes
local g = VfxLod.choose({ recipe = "Guard_Break", preset = "Performance", thermalDrop = 0,
	role = "Onlooker", distance = 250, onScreen = true },
	{ particles = 5000, parts = 500, lights = 9, caps = VfxLod.CAPS.Quality })
assert(g.tier == "Core") -- outcome layers survive any load
```

## 6. Client sketch: `ForgeLod.luau` (strict, untested)

> [!warning] Untested
> Written against documented APIs only:
> - `Instance:GetAttributes`, `SetAttribute`, `HasTag`, `IsDescendantOf`
> - `Camera:WorldToViewportPoint`, `ViewportSize`, `FieldOfView`
> - `GuiService:IsTenFootInterface`, `UserInputService.TouchEnabled` / `KeyboardEnabled`
> - `UserSettings():GetService("UserGameSettings").SavedQualityLevel`
> - `Enum.ParticleFlipbookLayout`, `RunService.Heartbeat`
>
> It needs `ForgeFx` from [[Forge Recipe Book]] and has not been run in Studio. `require` through `WaitForChild` loses the module types under strict mode, so add casts if the checker complains.

```luau
--!strict
-- ForgeLod: bakes High/Medium/Low/Core copies of every Forge template once on the client,
-- then picks one per play with VfxLod and hands it to ForgeFx. Client only. UNTESTED.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local VfxLod = require(Shared:WaitForChild("VfxLod") :: ModuleScript)
local ForgeFx = require(Shared:WaitForChild("ForgeFx") :: ModuleScript)

local templates = ReplicatedStorage:WaitForChild("VFX") :: Folder

type TierName = VfxLod.TierName
type Preset = VfxLod.Preset
type Role = VfxLod.Role
type Decision = VfxLod.Decision

export type Comfort = { shake: number, speedLines: boolean }
export type LodOptions = {
	role: Role, -- "Owner" (you cast it), "Involved" (you are the target or duelist), "Onlooker"
	involved: boolean?, -- passed to ForgeFx: false strips ScreenFx (defaults to role ~= "Onlooker")
	radius: number?, -- rough world radius for the on-screen test (default 6)
	segmentEnd: Vector3?, -- beams and bolts: distance is measured to the segment at -> segmentEnd
	follow: BasePart?,
	followOffset: CFrame?,
	prepare: ((effect: Model) -> ())?,
	maxLifetime: number?,
	lifeOverride: number?, -- per-cast life for the governor (beam hold + tail)
}

local BAKED_TIERS: { TierName } = { "High", "Medium", "Low", "Core" }
local FORGE_ROOT_TAGS = { "Shockwave", "BezierParticle", "LightningBolt", "ConstantVFX" }
local FLIPBOOK_LAYOUTS: { [string]: Enum.ParticleFlipbookLayout } = {
	None = Enum.ParticleFlipbookLayout.None,
	Grid2x2 = Enum.ParticleFlipbookLayout.Grid2x2,
	Grid4x4 = Enum.ParticleFlipbookLayout.Grid4x4,
	Grid8x8 = Enum.ParticleFlipbookLayout.Grid8x8,
}

local ForgeLod = {}

local preset: Preset = "Balanced"
local thermalDrop = 0
local comfort: Comfort = { shake = 1, speedLines = true }
local flashGate: () -> boolean = function()
	return true
end
local governor = VfxLod.newGovernor(VfxLod.CAPS.Balanced)
local thermal = VfxLod.newThermal(1 / 60)

------------------------------------------------------------------------------------------
-- Preset (scripts cannot read the effective graphics level; this is our own setting)
------------------------------------------------------------------------------------------
function ForgeLod.defaultPreset(): Preset
	if GuiService:IsTenFootInterface() then
		return "Balanced" -- console
	end
	if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then
		local camera = Workspace.CurrentCamera
		local shortSide = if camera then math.min(camera.ViewportSize.X, camera.ViewportSize.Y) else 0
		return if shortSide >= 600 then "Balanced" else "Performance" -- tablet vs phone, rule of thumb
	end
	local ok, level = pcall(function()
		return UserSettings():GetService("UserGameSettings").SavedQualityLevel
	end)
	if ok and typeof(level) == "EnumItem" then
		local v = (level :: EnumItem).Value -- Automatic = 0, QualityLevel1..10 = 1..10
		if v >= 1 and v <= 4 then
			return "Performance"
		elseif v >= 5 and v <= 7 then
			return "Balanced"
		end
	end
	return "Quality" -- PC on Automatic or 8+; the thermal proxy corrects a weak PC
end

function ForgeLod.setPreset(p: Preset)
	preset = p
	governor:setCaps(VfxLod.CAPS[p])
end

function ForgeLod.getPreset(): Preset
	return preset
end

function ForgeLod.setComfort(c: Comfort)
	comfort = c
end

function ForgeLod.setFlashGate(gate: () -> boolean)
	flashGate = gate -- Comfort.requestFlash from Photosensitivity and Motion Settings
end

------------------------------------------------------------------------------------------
-- Bake: one clone per tier, edited once at load (no per-cast property writes)
------------------------------------------------------------------------------------------
local function hasLodAttribute(inst: Instance): boolean
	if inst:GetAttribute("MinDetail") ~= nil or inst:GetAttribute("Gameplay") ~= nil then
		return true
	end
	for key in inst:GetAttributes() do
		if string.sub(key, 1, 3) == "Lod" then
			return true
		end
	end
	return false
end

local function isEffectPiece(inst: Instance): boolean
	if inst:IsA("ParticleEmitter") or inst:IsA("Beam") or inst:IsA("Trail") or inst:IsA("Light") or inst:IsA("RayValue") then
		return true
	end
	if inst:IsA("Model") and inst:FindFirstChild("Start") and inst:FindFirstChild("End") then
		return true -- Mesh VFX
	end
	if inst:IsA("BasePart") and inst:GetAttribute("Enabled") == true then
		return true -- Screen Effect
	end
	if inst:IsA("Attachment") then
		for _, tag in FORGE_ROOT_TAGS do
			if inst:HasTag(tag) then
				return true
			end
		end
	end
	return hasLodAttribute(inst) -- rock template Parts, Rings folders, anything tagged by the artist
end

local function setProperty(inst: Instance, name: string, value: any)
	if inst:IsA("ParticleEmitter") then
		if name == "Rate" and type(value) == "number" then
			inst.Rate = value
		elseif name == "Texture" and type(value) == "string" then
			inst.Texture = value
		elseif name == "FlipbookLayout" and type(value) == "string" and FLIPBOOK_LAYOUTS[value] then
			inst.FlipbookLayout = FLIPBOOK_LAYOUTS[value]
		elseif name == "Enabled" and type(value) == "boolean" then
			inst.Enabled = value
		end
	elseif inst:IsA("Beam") then
		if name == "Texture" and type(value) == "string" then
			inst.Texture = value
		elseif name == "Enabled" and type(value) == "boolean" then
			inst.Enabled = value
		end
	elseif inst:IsA("Light") then
		if name == "Enabled" and type(value) == "boolean" then
			inst.Enabled = value
		end
	end
end

local function applyPiece(inst: Instance, tier: TierName)
	local rate: number? = nil
	if inst:IsA("ParticleEmitter") then
		rate = inst.Rate
	end
	local attrs = inst:GetAttributes()
	for _, problem in VfxLod.validate(inst.ClassName, attrs) do
		warn(`ForgeLod: {inst:GetFullName()}: {problem}`)
	end
	local r = VfxLod.piece(inst.ClassName, attrs, rate, tier)
	if r.remove then
		inst:Destroy()
		return
	end
	for name, value in r.attrs do
		inst:SetAttribute(name, value)
	end
	for name, value in r.props do
		setProperty(inst, name, value)
	end
end

local function hasGameplay(model: Model): boolean
	for _, d in model:GetDescendants() do
		if d:GetAttribute("Gameplay") == true then
			return true
		end
	end
	return false
end

function ForgeLod.bake()
	if not game:IsLoaded() then
		game.Loaded:Wait()
	end
	for _, template in templates:GetChildren() do
		if not template:IsA("Model") or string.find(template.Name, "@", 1, true) then
			continue
		end
		local gameplay = hasGameplay(template)
		for _, tier in BAKED_TIERS do
			local name = `{template.Name}@{tier}`
			if (tier == "Core" and not gameplay) or templates:FindFirstChild(name) then
				continue
			end
			local variant = template:Clone()
			for _, d in variant:GetDescendants() do
				if d:IsDescendantOf(variant) and isEffectPiece(d) then
					applyPiece(d, tier)
				end
			end
			variant.Name = name
			variant.Parent = templates -- created on the client, so it never replicates
		end
	end
end

------------------------------------------------------------------------------------------
-- Facts for the chooser
------------------------------------------------------------------------------------------
local function nearestPoint(a: Vector3, b: Vector3, p: Vector3): Vector3
	local ab = b - a
	local lengthSq = ab:Dot(ab)
	if lengthSq < 1e-6 then
		return a
	end
	return a + ab * math.clamp((p - a):Dot(ab) / lengthSq, 0, 1)
end

local function isOnScreen(camera: Camera, pos: Vector3, radius: number, distance: number): boolean
	local v = camera:WorldToViewportPoint(pos)
	if v.Z <= 0 then
		return distance <= radius -- behind the camera: only if it surrounds us
	end
	local size = camera.ViewportSize
	local margin = radius / v.Z * (size.Y * 0.5) / math.tan(math.rad(camera.FieldOfView) * 0.5)
	return v.X >= -margin and v.X <= size.X + margin and v.Y >= -margin and v.Y <= size.Y + margin
end

local function decide(templateName: string, at: Vector3, opts: LodOptions): Decision
	local camera = Workspace.CurrentCamera
	if not camera then
		return { tier = "Skip", reason = "no camera", dropLights = false, cost = nil }
	end
	local eye = camera.CFrame.Position
	local focus = if opts.segmentEnd then nearestPoint(at, opts.segmentEnd, eye) else at
	local distance = (focus - eye).Magnitude
	return VfxLod.choose({
		recipe = VfxLod.recipeFor(templateName),
		preset = preset,
		thermalDrop = thermalDrop,
		role = opts.role,
		distance = distance,
		onScreen = isOnScreen(camera, focus, opts.radius or 6, distance),
	}, governor:snapshot(os.clock()))
end

local function applyComfort(effect: Model, dropLights: boolean)
	for _, d in effect:GetDescendants() do
		if not d:IsDescendantOf(effect) then
			continue
		end
		if d:IsA("RayValue") and d:HasTag("CameraShake") then
			local amplitude = d:GetAttribute("Amplitude")
			if comfort.shake <= 0 then
				d:Destroy()
			elseif type(amplitude) == "number" and comfort.shake < 1 then
				d:SetAttribute("Amplitude", amplitude * comfort.shake)
			end
		elseif d:IsA("BasePart") and d:GetAttribute("Enabled") == true then
			local kind = d:GetAttribute("ComfortKind")
			if (kind == "SpeedLines" and not comfort.speedLines) or (kind == "Flash" and not flashGate()) then
				d:Destroy()
			end
		elseif dropLights and d:IsA("Light") then
			d:Destroy() -- also removes its Brightness tween
		end
	end
end

local function variantName(templateName: string, tier: TierName): string
	local name = `{templateName}@{tier}`
	return if templates:FindFirstChild(name) then name else templateName -- un-baked fallback
end

------------------------------------------------------------------------------------------
-- Public API
------------------------------------------------------------------------------------------
-- One-shot. Returns the ForgeFx handle (nil when skipped) and the decision, for logging.
function ForgeLod.play(templateName: string, at: CFrame, opts: LodOptions): (ForgeFx.Handle?, Decision)
	local decision = decide(templateName, at.Position, opts)
	local c = decision.cost
	if decision.tier == "Skip" or not c then
		return nil, decision
	end
	local userPrepare = opts.prepare
	local handle = ForgeFx.play(variantName(templateName, decision.tier), at, {
		involved = if opts.involved ~= nil then opts.involved else opts.role ~= "Onlooker",
		follow = opts.follow,
		followOffset = opts.followOffset,
		maxLifetime = opts.maxLifetime,
		prepare = function(effect: Model)
			applyComfort(effect, decision.dropLights)
			if userPrepare then
				userPrepare(effect)
			end
		end,
	})
	if handle then
		local id = governor:admit(c, os.clock(), opts.lifeOverride, decision.dropLights)
		if c.life == nil and opts.lifeOverride == nil then
			local innerStop = handle.stop
			handle.stop = function()
				governor:release(id)
				innerStop()
			end
		end
	end
	return handle, decision
end

-- Loop (Charge_Loop): decided once at start; the cost is held until stop.
function ForgeLod.startLoop(templateName: string, follow: BasePart, offset: CFrame?, role: Role): (ForgeFx.Handle?, Decision)
	local decision = decide(templateName, follow.Position, { role = role })
	local c = decision.cost
	if decision.tier == "Skip" or not c then
		return nil, decision
	end
	local handle = ForgeFx.startLoop(variantName(templateName, decision.tier), follow, offset)
	if handle then
		local id = governor:admit(c, os.clock(), nil, decision.dropLights)
		local innerStop = handle.stop
		handle.stop = function()
			governor:release(id)
			innerStop()
		end
	end
	return handle, decision
end

function ForgeLod.ghostCount(tier: TierName): number
	return VfxLod.DASH_GHOSTS[tier] or 0
end

------------------------------------------------------------------------------------------
-- Start-up
------------------------------------------------------------------------------------------
function ForgeLod.start(savedPreset: Preset?)
	ForgeLod.setPreset(savedPreset or ForgeLod.defaultPreset())
	ForgeLod.bake()
	local acc, frames = 0, 0
	RunService.Heartbeat:Connect(function(dt: number)
		acc += dt
		frames += 1
		if acc >= 0.5 then
			thermalDrop = thermal:sample(acc / frames, os.clock())
			acc, frames = 0, 0
		end
	end)
end

return ForgeLod
```

### Wiring examples

```luau
-- Start-up (client bootstrap), after the settings store has loaded the saved preset:
ForgeLod.start(SettingsStore.get("EffectsPreset")) -- nil -> device default
Comfort.Changed:Connect(function(c)
	ForgeLod.setComfort({ shake = c.shake, speedLines = c.speedLines })
end)
ForgeLod.setFlashGate(Comfort.requestFlash)

-- Receiver (VfxReceiver from VFX Forge Emitting Effects in Game), one-shots:
local function onPlayVfx(name: string, at: CFrame, involved: boolean)
	ForgeLod.play(name, at, { role = if involved then "Involved" else "Onlooker", involved = involved })
end

-- Owner's predicted slash on the Slash marker:
ForgeLod.play(if step % 2 == 1 then "Slash_Light_A" else "Slash_Light_B", root.CFrame, { role = "Owner" })

-- Dash: one decision for the whole set, ghosts by tier:
local handle, decision = ForgeLod.play("Dash_Burst", hrp.CFrame, { role = role })
for i = 1, ForgeLod.ghostCount(decision.tier) do
	-- spawn ghost i at the frame offsets in Forge Recipe - Dash Afterimage Burst (f0/3/6/9 or f0/6 or f0)
end
if decision.tier == "High" or decision.tier == "Medium" then
	-- schedule Dash_Arrive@<tier> at the dash's last frame
end
-- Heavy dash (Dash_Burst_Heavy, 2-frame intervals): ghosts from its own table, 5 / 3 / 1
-- local heavyGhosts = VfxLod.ghostsFor(VfxLod.recipeFor("Dash_Burst_Heavy"), decision.tier)

-- Beam: distance to the segment, cost held for hold + tail:
ForgeLod.play("Beam_Attack", muzzle, { role = role, segmentEnd = muzzle.Position + muzzle.LookVector * 60,
	lifeOverride = hold + 0.6, prepare = function(effect) writeHold(effect, hold) end })

-- Charge loop (held until stop):
local loop = ForgeLod.startLoop("Charge_Loop", character.HumanoidRootPart, nil, role)
```

Block, parry and guard break go through the same `ForgeLod.play`. Their `Name@Low` and `Name@Core` copies hold the same Gameplay layers, so the only thing that can change for them is the perfect-parry light. Keep sending them on the reliable path ([[Forge Recipe - Block Spark and Perfect-Parry Flash]]).

## Common mistakes
- Reading `SavedQualityLevel` as the device tier. It is `Automatic` for most players; treat it as a hint for the first-launch default only.
- Re-deciding every frame. Effects pop in and out as the camera turns; decide once at start, and sleep long loops with hysteresis.
- Culling off-screen effects for the caster. Your own effect plays even when you face away, because you turn around mid-dash.
- A governor that can refuse Gameplay layers. Core always plays; the budget comes out of decor.
- Measuring a beam's distance from its origin. A beam that ends at your feet gets culled.
- Raising the level above the player's preset when frames are good. The preset is a ceiling; the thermal proxy only removes detail, then gives it back.
- Thermal drops without hysteresis, so the level flickers between tiers every few seconds.
- Editing templates in `ReplicatedStorage.VFX` itself during the bake. Always clone first, because the server copy also feeds other clients' replication.
- Comfort settings treated as a detail level (or the reverse): a phone player who wants shake still gets it, and a PC player with reduced motion still gets High detail.

## Checklist
- [ ] Effects preset in settings (Performance / Balanced / Quality), defaulted per device, saved, `setPreset` on change
- [ ] `ForgeLod.bake()` runs once after `game.Loaded`, before the first emit; the validator prints no warnings
- [ ] Every template has Gameplay, MinDetail and `Lod*_` attributes per [[Forge Recipe LOD Table]]
- [ ] `VfxLod.spec.luau` passes in Lune in CI ([[Validating Move Data at Startup]] style)
- [x] `ForgeFx` `CULL_DISTANCE` raised (300 → 400) so distance is decided in one place
- [ ] Beams and bolts pass `segmentEnd`; loops release their cost on stop, cancel and death
- [ ] Thermal proxy logged in playtests; a 15-minute phone soak holds 30+ fps without bouncing between levels ([[Combat Load Testing Plan]], [[Profiling Combat with the MicroProfiler]])
- [ ] Studio Editor Quality Level 1, Performance preset, 8 dummies: telegraphs, hit cores, block, parry and guard break all read

## Sources
- creator-docs UserGameSettings.yaml (`GraphicsQualityLevel` and `MaxQualityEnabled` RobloxScriptSecurity, `SavedQualityLevel` readable), via [[Graphics Quality and VFX Scaling]]: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/UserGameSettings.yaml
- Roblox docs, Particle emitters (400/s, 100/s mobile; flipbooks switched off on low memory; fill rate and overdraw), read 2026-11-05: https://create.roblox.com/docs/effects/particle-emitters
- Roblox docs, Improve performance (shadows off below quality level 4; particle property churn): https://create.roblox.com/docs/performance-optimization/improve
- Roblox docs, Highlighting (255 limit, mobile cost): https://create.roblox.com/docs/effects/highlighting
- DevForum, Graphics quality lowering particle emission rates (2021-2022, unofficial `Rate × level / 10`): https://devforum.roblox.com/t/graphics-quality-lowering-particle-emission-rates/1241979
- DevForum, How to optimize VFX and retain quality at low graphics (2024, `Emit` vs quality disputed): https://devforum.roblox.com/t/how-to-optimize-vfx-and-retain-quality-at-low-graphics/2804870
- DevForum, Why do particles partially disappear (2021, reported 16,000 PC / 3,600 mobile draw limit, unofficial): https://devforum.roblox.com/t/why-do-they-partially-start-disappearing-when-i-use-a-lot-of-particle-emitter/1585054
- Vault: [[VFX Performance Budgets]] (governor, caps), [[Combat Performance Budget at 20+ Players]] (onlooker bands, thermal proxy), [[Graphics Quality and VFX Scaling]] (preset pattern, never-scaled layers), [[Photosensitivity and Motion Settings]] (FlashGate, reduced motion), [[Feel Preset Library]] (flashes off, reduced motion), [[Building an Effect Library]] (`MinDetail`, EffectPlayer), [[VFX Forge Attribute Reference]] and [[VFX Forge Performance]] (Forge names, pool, write-back, `cacheAttributes`), [[Client-side VFX Replication Pattern]] (cull on arrival), [[Cosmetic Monetisation for Combat Games]] (three-layer rule)
- LihFolk Vault V2: VFX Performance Budgets and Culling (decide at start, strangers-only off-screen cull, sleep not cull, bursts not thinned by the engine), Juice on a Budget - Mobile and Low-End (tier from setting plus measurement, hysteresis, info vs decor)
- Android Developers, ADPF best practices (scale before severe throttling, 15-minute tests), via [[Combat Performance Budget at 20+ Players]]: https://developer.android.com/games/optimize/adpf/best-practices-adpf

Related: [[Forge Recipe LOD Table]] · [[Forge Recipe Book]] · [[Anime PvP VFX MOC]] · [[VFX Forge MOC]] · [[Combat Controls Accessibility and Device Fairness]]

---
tags: [vfx, weapons, trail, slash, sparks, blood, blunt, impact, roblox, anime, luau]
source_confidence: medium (Trail and ParticleEmitter properties from the Roblox docs; maturity-label rules from the Roblox docs via LihFolk; per-class values are rule of thumb)
updated: 2026-11-05
---
# Weapon Trails and Impact VFX by Class

> [!tldr]
> - Every weapon class needs its own **trail signature** and its own **impact family**. The defender should know what hit them with their eyes closed (sound) and with the sound off (shape).
> - Trails: thin and short for daggers and katanas (**Lifetime 0.06 to 0.15 s**), wide and lingering for heavies (**0.18 to 0.3 s**), on the **head only** for spears and scythes, and usually **none** for fists. Gate every trail with `TrailStart` / `TrailEnd` markers and `Trail:Clear()` before enabling.
> - Impacts by outcome: **blade on body** = slash line plus stylised streak; **blunt on body** = white burst, shock ring and dust; **blade on guard or parry** = metal sparks; **pierce** = a narrow burst along the thrust.
> - Blood is a **maturity-label decision**: stylised, non-red, short-lived hit marks keep you at Minimal or Mild; realistic blood pushes the game to Moderate (Roblox docs, via LihFolk). Default to stylised.
> - Aim sparks along the **reflection of the swing direction** off the hit normal, not straight up, and emit from pooled emitters.

Labels: **Docs** · **Measured** · **Rule of thumb** · **Unverified**.

Revised 2026-11-05: weapon-trail markers renamed `TrailOn` / `TrailOff` → **`TrailStart` / `TrailEnd`** (Value `Blade`, or `BladeL` for an off-hand blade), the one pair in [[Markers for Hitboxes and VFX]] (inconsistency 3 in [[Styl Weapon Recipe Book]]).

## 1. Trail settings per class (rule of thumb)

Trail between `BladeBase` and `BladeTip` attachments ([[Weapon Rigging on R6]]). Properties are real `Trail` properties **[Docs]**.

| Class | Attachments | `Lifetime` | `WidthScale` | `Transparency` | Colour | `FaceCamera` | Notes |
|---|---|---|---|---|---|---|---|
| Fists | none (optional fist streak 0.5 stud wide) | 0.05 to 0.08 | 1 → 0 | 0.3 → 1 | white | true | Finisher only; rely on impact bursts |
| Daggers / dual | 1 to 1.5 studs along the blade | 0.06 to 0.10 | 1 → 0 | 0.1 → 1 | white head, faint tint | false | Two trails at once turn to noise; shorten for dual |
| Katana | full blade (3 to 4 studs) | 0.10 to 0.13 | 1 → 0.1 | 0 → 1 | crisp white, thin element edge | false | One clean line per cut |
| Sword | full blade | 0.12 to 0.15 | 1 → 0.2 | 0 → 1 | white head, element tail | false | Slightly wider and softer than a katana |
| Spear | spearhead only (1 to 1.5 studs) | 0.08 to 0.12 thrust, 0.15 sweep | 1 → 0 | 0 → 1 | white | false | Thrust = narrow streak; add a ring at the tip on hit |
| Scythe | blade head only | 0.15 to 0.25 | 1 → 0.3 | 0 → 1 | element, darker body | false | Curved crescent read |
| Greatsword / heavy | full blade (5 to 7 studs) | 0.18 to 0.30 | 1 → 0.4 | 0.1 → 1 | darker, desaturated body, white edge | false | Heavier = wider, slower to fade, less bright |

Common settings: `LightEmission` 0.8 to 1 and `LightInfluence` 0 for bright slashes. Brightness only has a visible effect once `LightInfluence` is below 1 (beginner VFX tutorial). `MinLength` about 0.05, and `TextureMode` Stretch with a soft gradient texture.

**Why these differ:** shape language. Thin, fast-fading lines read as sharp and quick. Wide, slow-fading sheets read as heavy. Trail length on screen is about swing speed × lifetime, so a fast dagger with a long lifetime draws a long sheet and stops looking fast.

### Trail window (pattern)
On `TrailStart`: `trail:Clear()` then `trail.Enabled = true`. On `TrailEnd`: `trail.Enabled = false` (existing segments fade over `Lifetime`). Code is in [[Dash and Movement Trails]]. Never leave weapon trails on through the wind-up; you get a sheet under the blade (LihFolk measured bug).

### Smears and slash cards
Use slash cards or beam crescents ([[Slash and Arc VFX]]) on finishers and criticals only. Per class: katana gets thin straight crescents, greatsword gets thick crescents with a dark smear layer, spear gets a cone streak, scythe gets a long hooked crescent, dagger flurries get 3 to 6 small cards at random roll angles.

## 2. Impact families

| Outcome | Visual stack | Sound stack | Hit-stop (60 fps) |
|---|---|---|---|
| **Blade hits body** | Thin slash line across the target, small white specks, optional stylised streak in element colour | Sharp bite transient + short flesh/cloth body | Dagger 0 to 1, sword 2 to 4, heavy 5 to 9 |
| **Blunt hits body** (fists, hammers) | White-core burst, short shock ring, dust puff; target flash | Low "thump" body, punchy transient | Fist 1 to 2, hammer 5 to 9 |
| **Pierce** (spear, rapier) | Narrow burst along the thrust direction, small exit spray, ring at the tip | Short "thock" + whip whoosh | 2 to 4 |
| **Blade on block** | Orange-white metal sparks, small and fast | Metallic clang, short ring tail | 2 to 4 for both |
| **Parry** | Big spark fan plus a flash at the clash point; brief screen pulse for the parrier only | Signature parry "ping" (Deepwoken's parry sound is a known cue) | 6 to 9 for both |
| **Heavy on block / guard break** | Large sparks, shockwave ring, cracked-guard flash | Deep clang + crack + low boom | 8 to 12 |
| **Weapon hits the ground** | Debris, dust ring, ground crack ([[Ground Debris and Craters]]) | Rock crunch | n/a |

Sekiro's deflect is the reference for the parry row: every deflect throws a bright spark fan with a sharp metal clash (observed in footage). One analyst says the game makes him feel like a master swordsman, and he credits the rapid choice between defensive answers. Sparks and sound are what make each of those choices land.

### Blood and maturity labels
From the Roblox maturity rules (via LihFolk's gore note): **Minimal** allows light, unrealistic blood; **Mild** allows unrealistic blood that can be heavy; **Moderate** is needed for light realistic blood; heavy realistic blood is **Restricted** (18+, ID-verified). Practical defaults:
- Use non-blood colours (white, the element colour, or dark ink) and stylised shapes (shards, ink splashes) that vanish in under 0.5 s.
- No persistent blood decals on floors or characters in a Minimal or Mild game.
- If you want blood, make it a setting and answer the maturity questionnaire for the **most extreme** content reachable.

## 3. Spark orientation and profile lookup (strict Luau, untested)

```lua
--!strict
-- ReplicatedStorage/VFX/WeaponImpacts.luau  (UNTESTED sketch, runs on every client)
-- Picks an impact profile by weapon class and outcome, orients sparks by reflection, emits from pools.
export type Outcome = "Hit" | "Block" | "Parry" | "GuardBreak"
export type Profile = { emitter: string, count: number, sound: string }

local PROFILES: { [string]: { [Outcome]: Profile } } = {
	Blade = {
		Hit = { emitter = "SlashSpecks", count = 6, sound = "BladeBite" },
		Block = { emitter = "MetalSparks", count = 10, sound = "BladeClang" },
		Parry = { emitter = "MetalSparksBig", count = 24, sound = "ParryPing" },
		GuardBreak = { emitter = "MetalSparksBig", count = 30, sound = "GuardBreak" },
	},
	Blunt = {
		Hit = { emitter = "ImpactDust", count = 8, sound = "BluntThump" },
		Block = { emitter = "ImpactDust", count = 6, sound = "BluntBlock" },
		Parry = { emitter = "MetalSparksBig", count = 18, sound = "ParryPing" },
		GuardBreak = { emitter = "ImpactDustBig", count = 20, sound = "GuardBreak" },
	},
	Pierce = {
		Hit = { emitter = "PierceBurst", count = 6, sound = "PierceThock" },
		Block = { emitter = "MetalSparks", count = 8, sound = "BladeClang" },
		Parry = { emitter = "MetalSparksBig", count = 20, sound = "ParryPing" },
		GuardBreak = { emitter = "MetalSparksBig", count = 26, sound = "GuardBreak" },
	},
}

local CLASS_TO_FAMILY: { [string]: string } = {
	Fist = "Blunt", Greathammer = "Blunt", Club = "Blunt",
	Dagger = "Blade", Katana = "Blade", Sword = "Blade", Greatsword = "Blade", Greataxe = "Blade", Scythe = "Blade",
	Spear = "Pierce", Rapier = "Pierce",
}

-- Direction for sparks: blend the surface normal with the reflected swing direction.
local function sparkDirection(swingDir: Vector3, normal: Vector3): Vector3
	local d = if swingDir.Magnitude > 1e-4 then swingDir.Unit else normal
	local reflect = d - 2 * d:Dot(normal) * normal
	local blended = normal + reflect
	return if blended.Magnitude > 1e-4 then blended.Unit else normal
end

-- `pool` returns a reusable anchored part holding a ParticleEmitter with the given name.
local function play(
	weaponClass: string,
	outcome: Outcome,
	point: Vector3,
	normal: Vector3,
	swingDir: Vector3,
	pool: (emitterName: string) -> BasePart?,
	playSound: (soundName: string, at: Vector3) -> ()
)
	local family = CLASS_TO_FAMILY[weaponClass] or "Blade"
	local profile = PROFILES[family][outcome]
	local holder = pool(profile.emitter)
	if holder then
		local dir = sparkDirection(swingDir, normal)
		-- Point the part's top face (+Y) along dir; emitters default to EmissionDirection Top.
		holder.CFrame = CFrame.lookAt(point, point + dir) * CFrame.Angles(-math.pi / 2, 0, 0)
		local emitter = holder:FindFirstChildOfClass("ParticleEmitter")
		if emitter then
			emitter:Emit(profile.count)
		end
	end
	playSound(profile.sound, point)
end

return { play = play, sparkDirection = sparkDirection }
```

Notes:
- The server decides the outcome (hit, block, parry) and broadcasts ids; clients render ([[Client-side VFX Replication Pattern]]).
- For hits on characters, the "normal" is usually the vector from the target's root to the attacker, flattened. For hits on the world, use the `RaycastResult.Normal` and `RaycastResult.Material` (material-aware dust: stone, wood or dirt, from LihFolk's impact table).
- Check the `CFrame.Angles` correction in Studio. It assumes the emitter's `EmissionDirection` is `Top`.

## 4. Emitter starting values (rule of thumb)

| Emitter | Lifetime | Speed | Drag | Acceleration | Size | Look |
|---|---|---|---|---|---|---|
| Metal sparks | 0.15 to 0.35 | 30 to 60 | 4 to 8 | (0, −40, 0) | 0.1 to 0.25, shrinking | Additive, `LightEmission` 1, orange to white, `SpreadAngle` 25 to 45 |
| Slash specks | 0.15 to 0.3 | 15 to 30 | 6 | none | 0.1 to 0.2 | White or element |
| Impact dust | 0.3 to 0.6 | 6 to 14 | 5 | slight up | 1 to 3 growing | Stylised smoke, `LightInfluence` 1, low brightness |
| Pierce burst | 0.1 to 0.2 | 25 to 45 | 6 | none | 0.15 to 0.3 | Narrow `SpreadAngle` 10 to 15 |

Budget: all of these are one-shot `Emit` calls on pooled emitters. Cap counts on low quality ([[VFX Performance Budgets]]).

## Common mistakes
- Same trail on every weapon, so classes blur together.
- Long trail lifetimes on fast weapons (the "fast" class looks slow).
- Sparks on flesh hits (sparks mean metal or guard), or blood on blocks.
- Sparks fired straight up regardless of the swing.
- Realistic red blood in a game labelled Minimal or Mild.
- Creating a new emitter per hit instead of pooling.
- Parry using the block effect, so the most important cue in the game doesn't stand out.

## Checklist
- [ ] Trail values per class written in data; head-only for spears and scythes.
- [ ] Trails gated by markers, cleared before enabling.
- [ ] Separate impact families: blade, blunt, pierce, block, parry, guard break.
- [ ] Parry has the biggest, most unique spark and sound.
- [ ] Sparks oriented by reflection; pooled emitters.
- [ ] Blood style matches the target maturity label.
- [ ] Hit-stop and sound scaled per class.

## Related
[[Anime PvP VFX MOC]] · [[Slash and Arc VFX]] · [[Dash and Movement Trails]] · [[Anime Impact VFX Anatomy]] · [[Color and Value for Readable VFX]] · [[Weapon Classes Overview]] · [[Weapon Rigging on R6]] · [[Combat Sound Design]] · [[Hit-Stop and Impact Frames]]

## Sources
- Roblox docs, Trails: https://create.roblox.com/docs/effects/trails
- Roblox docs, Trail class: https://create.roblox.com/docs/reference/engine/classes/Trail
- Roblox docs, ParticleEmitter: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- Roblox docs, Content maturity labels: https://create.roblox.com/docs/production/promotion/content-maturity
- "ROBLOX VFX Guide #2 - Trails & Beams" (trail setup, brightness needs LightInfluence below 1): https://www.youtube.com/watch?v=rIXyQ4RAwws
- "How Sekiro Elevates Combat // Game Analysis": https://www.youtube.com/watch?v=ExKbZMRLG50
- DevForum, "How to animate Tool Parts (Guns, Knifes etc.)": https://devforum.roblox.com/t/how-to-animate-tool-parts-guns-knifes-etc/359484
- LihFolk Vault V2: "Impact Decals and Material-Aware Hit Sparks" (reflection rule, profile table), "Gore Policy and Kid-Friendly Hit Feedback" (label rules), "VFX Timing with Animation" (trail window)

---
tags: [vfx, enchants, weapons, trails, readability, telegraph, cosmetics, status-effects, accessibility, luau, roblox]
source_confidence: medium (Deepwoken and Blox Fruits enchant visuals from their wikis via the MediaWiki API, read 2026-11-05; Trail, ParticleEmitter, PointLight and attribute APIs are standard Roblox API; the layer rules extend this vault's three-layer VFX rule; the envelope numbers are ours and rule of thumb; the client code is untested)
updated: 2026-11-05
---
# Enchant VFX Without Losing Readability

> [!tldr]
> - An enchant shows in **four places**, and each one belongs to a layer of the three-layer rule from [[Cosmetic Monetisation for Combat Games]]: the **idle glow** on the held weapon (L2 flourish: dims in combat), the **trail tint** while swinging (L1 identity: inside the envelope), the **proc moment** (L0 telegraph: one standard cue per proc category, the same for every skin), and the **status on the victim** (L0: the normal status language from [[Status Effect VFX Language]]).
> - **Enchant identity comes from texture and motion, not hue.** Hue is already used by elements, rarity and reserved states (red rim = hyperarmor, gold = parry, white flash = hit confirm). Give each enchant one pattern (embers, frost crackle, sparks, ink) in the trail texture, and keep its colour inside the element palette.
> - **The swing must look the same speed and size with any enchant.** Same `Lifetime` (±10%), same width or narrower, `LightEmission` and `Brightness` no higher than the base trail. A brighter, longer trail looks faster or longer-reaching than it is, which misleads the defender's parry timing.
> - **Anything that changes the fight must be visible.** Deepwoken has enchants that **hide the victim's health, posture and armour bars** (Harrowing) and statuses with **no visual indicator** (Parasol's Blight, Curse of Void, which can send a dead player to the Depths). Both are banned in our rules for PvP.
> - **Counter procs show their count.** If an enchant fires on the 3rd/4th/5th hit, show pips (on the attacker's weapon and on the victim's status icon) so both players can play around it ([[On-hit Procs Deterministic vs Random]]).

Revised 2026-11-05: parry colour is an open decision (yellow/gold vs amber (255,170,40) vs blue); the colour named in this note is provisional until the single decision row in the open questions is settled.

Revised 2026-11-05: weapon-trail markers renamed `TrailOn` / `TrailOff` → **`TrailStart` / `TrailEnd`** (Value `Blade`, or `BladeL` for an off-hand blade), the one pair in [[Markers for Hitboxes and VFX]] (inconsistency 3 in [[Styl Weapon Recipe Book]]).

## 1. Where an enchant appears, and which layer owns it

| Surface | When | Layer | Skinnable? | Rule |
|---|---|---|---|---|
| **Idle glow** (emitter or light on the blade) | Weapon held, not swinging | L2 flourish | Yes | Dim to 30% or off while combat-tagged ([[Combat Tagging and Combat Logging]]); off at far distance |
| **Rarity sheen** (Legendary/Mythic shimmer) | Inventory, idle, out of combat | L2 flourish | Yes | Never shown during a fight: rarity isn't power in ranked, so it mustn't look like power |
| **Trail tint and texture** | `TrailStart` to `TrailEnd` | L1 identity | Inside the envelope | Section 2 |
| **Proc cue** (burst at the hit point plus a sound) | The hit that procs | **L0 telegraph** | **No** | One standard cue per category (section 3), whatever the skin |
| **Delayed or follow-up hit warning** (bonus slash, delayed explosion) | Between proc and the follow-up hit | **L0** | **No** | Must be readable and parry-able if the hit can be parried |
| **Victim status** | While the status lasts | **L0** | No | Uses the status language and body zones ([[Persistent Body VFX on R6]], [[Combining Status Effects Without Clutter]]) |
| **Counter pips** | While a counter is building | **L0** | No | 1-N small marks; the icon row carries the number ([[Cooldown and Status Display]]) |

## 2. The trail envelope for enchants [Rule of thumb]

Start from the class trail in [[Weapon Trails and Impact VFX by Class]]. The enchant may change:

| Property | Allowed change | Why |
|---|---|---|
| `Texture` | Yes: the enchant's pattern (embers, crackle, sparks, ink) | This is where identity lives |
| `Color` (`ColorSequence`) | Yes, within the element palette ([[Element Themes]]); **no reserved hues** | Reserved hues mean game state |
| `Lifetime` | Base ±10% | A longer trail reads as a longer or slower swing |
| `WidthScale` | Same or narrower | Wider looks like more reach ([[Hitboxes vs Hurtboxes and Reach]]) |
| `LightEmission`, `Brightness` | Same or lower than the base | Brighter washes out the L0 startup flash ([[Color and Value for Readable VFX]]) |
| `Transparency` | Same or more transparent | |
| Extra emitters on the blade | At most one, rate-capped, `LightInfluence` 0 | [[VFX Performance Budgets]] |
| Timing (`TrailStart`/`TrailEnd` markers) | **Never** | The trail must never appear before the move's tell or last past recovery |

**Value test:** the trail must still read in greyscale, and the L0 startup flash must stay the brightest thing on the weapon. Check on the brightest and darkest arena ([[Arena Lighting Presets]]).

## 3. Proc cues: one per category, locked

Players need to recognise **what kind** of thing just happened, not which enchant did it.

| Proc category | Standard cue (L0) | Sound | Example enchants |
|---|---|---|---|
| Crowd control (freeze, root, slow) | Short frost-crack ring at the victim's feet, falling shards | Crisp crack | Deepwoken Chilling (bottom freeze), Kyrsan Chill |
| Damage-over-time applied | One onset burst in the status's own shape, then the normal status loop | Status onset sound | Blazing (burn), Blox Fruits Burning blessing |
| Bonus strike or explosion | A thin outline of the coming hit, then the hit | Rising whoosh, then impact | Deepwoken Umbral Knight (follow-up slash 0.25 s later), Bluster (countdown, then a **parriable** explosion), Detonation |
| Debuff mark (takes more damage, mark for teleport) | A mark above the head, in the debuff slot | Low thud | Grim (+25% damage, +50% posture damage taken), Nemesis mark, Solar mark |
| Pull or push | A tether line or a short streak in the push direction | Snap | Elastic (pink tether pulls the target in) |
| Sustain (lifesteal, temp HP) | A small particle stream from victim to attacker; the attacker's HP bar shows the temp HP | Soft chime | Vampirism, Blox Fruits Vampiric |

**Delayed hits need a readable warning.** Deepwoken's Bluster explosion can be parried and blocked, and Umbral Knight strikes 0.25 s after the hit **[Wiki]**. If the defender can parry it, the warning has to sit inside a human reaction window. Give delayed hits the same telegraph rules as moves ([[Auto-Parry Detection and Cue Design]]). A 0.25 s follow-up is too short to react to, so treat it as unparriable and give it a ruleset that says so.

## 4. What enchants may never do visually

| Banned in PvP | Example | Why |
|---|---|---|
| **Hide or distort the opponent's HUD** (bars, cooldowns, status icons) | Deepwoken Harrowing covers the victim's health, posture and armour bars with an opaque pattern for 12 s **[Wiki]** | Information is part of fairness; a paid or rare item that removes it is pay-for-information |
| **Invisible outcome-changing statuses** | Deepwoken Parasol's Blight and Curse of Void "have no visual indicator"; Void adds 40% anti-heal and sends a victim who dies under it to the Depths **[Wiki]** | The victim can't respond to what they can't see |
| **Colour-only identity** | A red enchant trail next to the red hyperarmor rim | Collides with reserved states; fails colour-blind players ([[Colour-blind Safe Combat]]) |
| **Screen effects on the victim** (tint, blur, shake) from an enchant | — | Those belong to big moments ([[Screen Effects]]); an enchant would play them every hit |
| **Bigger or brighter trails on higher rarity** | — | Rarity then looks like reach or speed |

## 5. Accessibility and settings

- **"Show enemy enchants: Standard / Full"** (default Full). Standard swaps every enemy trail to the class base and hides idle glows; proc cues and statuses stay. It's cheap once layers are separate, as in the cosmetics note.
- Proc cues pass the **colour-blind and greyscale** checks because shape and sound carry the category, not hue.
- **Low graphics** keep every L0 cue at full quality; the idle glow and extra trail emitter are the first things cut ([[Graphics Quality and VFX Scaling]]).

## 6. Client code: apply an enchant look inside the envelope (untested)

The server writes one attribute on the equipped weapon model from the saved item record (never from a client request): `EnchantFx = "Blazing"`. Every client applies the preset locally and clamps it to the base trail, so a bad preset can't break the envelope.

```lua
--!strict
-- StarterPlayerScripts/EnchantVisuals.client.luau  (UNTESTED sketch)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

type Preset = {
	texture: string, -- rbxassetid:// of the pattern texture
	color: ColorSequence,
	lightEmission: number,
	brightness: number,
	lifetimeScale: number, -- clamped to 0.9..1.1
	idleColor: Color3?,
}
local Presets = require(ReplicatedStorage.Combat.EnchantFxPresets) :: { [string]: Preset }
local Settings = require(ReplicatedStorage.Combat.ClientSettings) -- "ShowEnemyEnchants": "Full" | "Standard"

type Base = { texture: string, color: ColorSequence, lightEmission: number, brightness: number, lifetime: number }
local bases: { [Trail]: Base } = {}

local function baseOf(trail: Trail): Base
	local b = bases[trail]
	if not b then
		b = { texture = trail.Texture, color = trail.Color, lightEmission = trail.LightEmission,
			brightness = trail.Brightness, lifetime = trail.Lifetime }
		bases[trail] = b
	end
	return b
end

local function apply(weapon: Model, isEnemy: boolean)
	local trail = weapon:FindFirstChild("BladeTrail", true)
	if not trail or not trail:IsA("Trail") then return end
	local base = baseOf(trail)
	local id = weapon:GetAttribute("EnchantFx")
	local preset = if typeof(id) == "string" then Presets[id] else nil
	if not preset or (isEnemy and Settings.get("ShowEnemyEnchants") == "Standard") then
		trail.Texture, trail.Color = base.texture, base.color
		trail.LightEmission, trail.Brightness, trail.Lifetime = base.lightEmission, base.brightness, base.lifetime
		return
	end
	trail.Texture = preset.texture
	trail.Color = preset.color -- presets are checked against reserved hues at startup (see checklist)
	trail.LightEmission = math.min(preset.lightEmission, base.lightEmission)
	trail.Brightness = math.min(preset.brightness, base.brightness)
	trail.Lifetime = base.lifetime * math.clamp(preset.lifetimeScale, 0.9, 1.1)
end

local function watch(weapon: Model, isEnemy: boolean)
	apply(weapon, isEnemy)
	weapon:GetAttributeChangedSignal("EnchantFx"):Connect(function()
		apply(weapon, isEnemy)
	end)
end

return { watch = watch }
```

The idle glow follows the same pattern: a `PointLight` or one `ParticleEmitter` whose `Rate` is set when the owner's `CombatTagged` attribute changes, never per frame.

## Common mistakes

- Enchants that make the trail longer, wider or brighter. The swing then looks faster or longer than its hitbox.
- Rarity sheen during fights. It tells everyone "this weapon is stronger" in a mode where it isn't, and it adds noise.
- A unique proc cue per enchant. Twenty enchants means twenty things to learn; categories are enough.
- Enchant colours that borrow reserved hues (red rim, gold parry, white confirm).
- Delayed follow-up hits with no warning, or a "parriable" follow-up faster than human reaction.
- Info-denial or invisible statuses carried over from PvE design into PvP.
- Changing emitter properties every frame to animate the glow (costly per the docs, see [[Persistent Body VFX on R6]]).

## Checklist

- [ ] Every enchant has: trail texture, palette (validated against reserved hues), idle glow, proc category, victim status id.
- [ ] Startup validation clamps every preset to its class base: lifetime ±10%, width ≤, `LightEmission` ≤, `Brightness` ≤, at most one extra emitter.
- [ ] Proc cues come from the category table and look the same for every skin.
- [ ] Delayed or follow-up hits have a telegraph or are declared unparriable.
- [ ] Counter pips visible on the attacker's weapon and the victim's icon.
- [ ] No enchant hides HUD information or applies an invisible status in PvP.
- [ ] Idle glow and rarity sheen dim while combat-tagged.
- [ ] "Show enemy enchants: Standard" setting works and keeps L0 cues.
- [ ] Greyscale, colour-blind and low-graphics passes done on the brightest and darkest arena.

## Sources

- Deepwoken Wiki, *Enchantments* (MediaWiki API wikitext, read 2026-11-05): Harrowing, Parasol's Blight, Curse of Void, Bluster, Umbral Knight, Elastic, Grim.
- Blox Fruits Wiki, *Enchantments* (read 2026-11-05): blessings and curses "add a visual effect".
- Roblox API: `Trail` (`Texture`, `Color`, `LightEmission`, `Brightness`, `Lifetime`, `WidthScale`), `ParticleEmitter`, `PointLight`, `Instance:GetAttributeChangedSignal`.
- This vault: three-layer rule ([[Cosmetic Monetisation for Combat Games]]), trail values by class, status language and body zones.

Related: [[Weapon Enchants and Modifiers]] · [[Weapon Trails and Impact VFX by Class]] · [[Status Effect VFX Language]] · [[Deepwoken Mantra VFX Language]] · [[Anime PvP VFX MOC]]

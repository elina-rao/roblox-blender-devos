---
tags: [vfx, aura, charge, awakening, transformation, highlight, telegraph, roblox, anime]
source_confidence: medium (Highlight facts from the docs; recipes from tutorials and the vault; budgets rule of thumb)
updated: 2026-11-04
---
# Auras and Charge-ups

> [!tldr]
> - A **charge-up is a telegraph**, so it must be readable and clearly tied to the threat: converging specks, an imploding ring or vortex, a glint on the weapon or fist, a Highlight pulse, and a rising sound. It ends with a 1-frame flash right before release.
> - An **aura is a state indicator**, so it must be gentle and must never hide the body: a slow breathing glow, a few rising specks, a ground ring or decal, an optional thin outline. No flashing.
> - Auras run for many seconds, so **streams (`Rate`) have to be low**. Use 5-20 particles/s per emitter, 3-5 emitters, short lifetimes, and halve or drop them for onlookers far away.
> - Highlights: changing properties is cheap, but **adding and removing them causes rebuild spikes**. On mobile the first Highlight costs up to about 1 ms of GPU, and the limit is 255 on screen **[Docs]**. Keep one persistent Highlight per character and animate its transparency.
> - Awakening and transformation: a burst (flash, ring, crater, impact frame) followed by the looping aura and a sound swap.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Charge-up recipe

| Layer | Build | Settings |
|---|---|---|
| Converging specks | Sphere-shaped emitter on an invisible **part** (not an attachment, since Sphere misrenders on attachments **[Docs]**), `ShapeStyle = Surface`, `ShapeInOut = Inward` | `Speed` 6-12, life 0.3-0.5, `Rate` 20-40 during the charge, size 0.3 → 0, `LightEmission` 1 |
| Imploding ring | ring mesh or flat card, scale 3 → 0.2 (Quad In) looping every 0.3-0.5 s | gets faster as the charge fills |
| Core glow | soft card on the fist or weapon, `LockedToPart = true` | size grows with charge %, `Brightness` 1 → 3 |
| Weapon beam glint | Beam along the blade, width 0 → full over the charge (Twist VFX tweens width 0 → 25 and disables on release) | |
| Highlight pulse | persistent Highlight, `FillTransparency` 1 → 0.6 → 1, `Reverses = true` (Twist VFX: Circular easing, half the beam duration) | |
| Release | flash plus impact ([[Anime Impact VFX Anatomy]]) | on the Release marker |

**Scaling with charge:** drive emitter `Rate`, glow size and ring loop speed from a 0-1 charge value. Set `Rate` only at a few thresholds (25/50/75/100%), not every frame. The docs warn that frequent ParticleEmitter property changes are costly **[Docs]**.

## 2. Aura recipe (looping)

Build these on a template "aura rig" whose attachments are named after R6 limbs, then copy them onto the character by limb name on spawn. This is Develuper's rig-template approach, done on the client for each visible character.

| Layer | Settings |
|---|---|
| Body glow | soft flipbook (Loop) on the Torso attachment, `LockedToPart = true`, `Rate` 4-8, life 0.6-1, size 4-6, transparency 0.7 → 1, `LightEmission` 1, `Brightness` 0.5 |
| Rising flames or wisps | per limb, `Rate` 6-12, `Speed` 2-4 up, `Acceleration` (0, 4, 0), life 0.4-0.7, size 1 → 0 |
| Specks | `Rate` 5-10, life 1-1.5, random drift, small and bright |
| Ground ring | flat card or decal under the feet, slow rotation, transparency 0.6-0.8 |
| Outline | Highlight with `OutlineColor` element, `OutlineTransparency` 0.3, `FillTransparency` 1 (outline only) or 0.85 |
| Light | PointLight in the element colour, `Range` 8, `Brightness` 1, `Shadows = false` (optional, local player only on low quality) |
| Eyes | small glow emitter on the head, `LockedToPart`, `Rate` 10, very short life, or a Beam pair for a "glowing eye trail" |

Peak alive particles per aura ≈ sum of `Rate × Lifetime.Max`, so the table is about 8 + 6×12×0.7 (all 6 R6 limbs) + 15 ≈ **75 particles**. That is fine for one character but a lot across 8 aura users, so far onlookers get the glow and ring only **[Rule of thumb]**.

## 3. Highlight handling (Luau)

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- One persistent Highlight per character, created once and animated afterwards.
local function getCharacterHighlight(character: Model): Highlight
	local existing = character:FindFirstChild("VFXHighlight")
	if existing and existing:IsA("Highlight") then
		return existing
	end
	local h = Instance.new("Highlight")
	h.Name = "VFXHighlight"
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.FillTransparency = 1
	h.OutlineTransparency = 1
	h.Adornee = character
	h.Parent = character
	return h
end

local function pulseFill(h: Highlight, color: Color3, peak: number, duration: number)
	h.FillColor = color
	h.FillTransparency = 1
	local tween = TweenService:Create(h, TweenInfo.new(duration / 2, Enum.EasingStyle.Circular, Enum.EasingDirection.Out, 0, true), {
		FillTransparency = peak,
	})
	tween:Play()
end
```

- `DepthMode = Occluded` hides it behind walls. `AlwaysOnTop` shows it through walls, which leaks positions in PvP unless intended **[Docs]**.
- One arbiter per character decides who owns the Highlight (aura outline versus hit flash). Otherwise one effect overwrites another's values (vault lesson).
- Delete highlights you will never re-enable, because disabled ones still use a slot **[Docs]**.

## 4. Awakening / transformation sequence

1. **Anticipation (0.5-1.2 s):** the caster rises or crouches, converging specks, a ground vortex and rising sound. The caster is ideally in i-frames or armour (a combat design decision).
2. **Burst:** an impact frame ([[Impact Frames and Screen Effects]]), dome blast, crater, a big ground ring, and camera shake for nearby players ([[Camera Shake]]).
3. **Loop:** swap in the awakened aura, move-set VFX variants and a sound loop.
4. **Ending:** a small dissipation burst so the end of the state is readable.

## Common mistakes

- Auras so bright or big that opponents can't read the wearer's animations. That breaks PvP readability.
- High `Rate` streams on every limb for every player in the server.
- Creating and destroying a Highlight per hit or per pulse, which causes geometry rebuild spikes **[Docs]**.
- `AlwaysOnTop` aura highlights that act as wallhacks.
- Charge-ups with no clear release flash, so the opponent can't time a block.
- Setting emitter properties every frame from the charge value.

## Checklist

- [ ] Charge readable within about 0.2 s, ending in a release flash on a marker.
- [ ] Aura alive particles counted; onlooker tier defined.
- [ ] One persistent Highlight per character with an arbiter; Occluded by default.
- [ ] Charge scaling applied at thresholds, not per frame.
- [ ] Awakening has anticipation, burst, loop and ending.

## Sources

- Roblox docs, Highlighting (255 limit, mobile cost, rebuild spikes): https://create.roblox.com/docs/effects/highlighting
- Roblox docs, Particle emitters (shapes on attachments): https://create.roblox.com/docs/effects/particle-emitters
- Roblox docs, Improve performance (emitter property changes): https://create.roblox.com/docs/performance-optimization/improve
- Develuper, How to ACTUALLY Use VFX in Roblox (aura rig template): https://www.youtube.com/watch?v=TkNZETIu0CM
- Twist VFX, How to Make Slash VFX (Highlight pulse, charge beams): https://www.youtube.com/watch?v=zlKdwujvP2A
- LihFolk Vault V2: Highlights and Selection Effects, VFX Design Playbook (auras)

Related: [[Anime PvP VFX MOC]] · [[Element Themes]] · [[VFX Performance Budgets]] · [[VFX Forge MOC]]

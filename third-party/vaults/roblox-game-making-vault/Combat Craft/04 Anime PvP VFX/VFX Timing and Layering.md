---
tags: [vfx, timing, layering, anticipation, zoffset, animation-markers, roblox]
source_confidence: medium-high (timing theory from animation and VFX sources; Roblox sorting from the docs; frame counts are rule of thumb)
updated: 2026-11-05
---
# VFX Timing and Layering

> [!tldr]
> - Every effect has three beats: **anticipation, impact and dissipation**. In fighting games the impact peak sits in the first ~25% of the effect's life and lands exactly on the damage frame.
> - Rhythm at 60 fps: flash 1-3 frames, body 9-20 frames, secondaries 15-45 frames, tail at most 60-90 frames **[Rule of thumb]**.
> - Trigger effects from **animation markers** (`AnimationTrack:GetMarkerReachedSignal`), never from `task.wait` guesses. Hit-stop has to pause the VFX clock as well ([[Hit-Stop and Impact Frames]]).
> - Layer order on screen uses `ZOffset`: the flash in front (+2 to +5), the body around 0, the dark contrast and ground behind (-0.5 to -2). Between texture layers of one shape, differences of 0.001 are enough.
> - Each layer has one job. Delete any layer you can remove without the effect getting worse.

Labels: **[Docs]** · **[Measured]** (LihFolk reference project) · **[Rule of thumb]** · **[Unverified]**.

Revised 2026-11-05: weapon-trail markers renamed `TrailOn` / `TrailOff` → **`TrailStart` / `TrailEnd`** (Value `Blade`, or `BladeL` for an off-hand blade), the one pair in [[Markers for Hitboxes and VFX]] (inconsistency 3 in [[Styl Weapon Recipe Book]]).

## 1. The three beats

| Beat | Purpose | Roblox content | Length |
|---|---|---|---|
| **Anticipation** | warns the player and builds tension. In PvP it is the telegraph | converging specks (`ShapeInOut = Inward`), an imploding ring mesh, a charge glint, a Highlight pulse, a beam width growing 0 → full on the weapon | the wind-up of the animation; 0.1-0.6 s for skills, 0.5-1.5 s for ultimates |
| **Impact** | the payoff | flash, star, ring, streaks; impact frame and hit-stop on heavies | 1-3 frames of peak, body to about 0.3 s |
| **Dissipation** | eases the eye out and clears the screen | erosion, smoke, falling debris, a fading ground ring | 0.3-1.0 s; gone before the next beat matters |

Animation theory adds a fourth idea: **contrast between beats**. A slow build followed by a near-instant hit reads as power. VFX Apprentice's guidance is to block timing with grey shapes first and tune the curves before you add any texture. The League style guide puts the peak in the first quarter of the life.

## 2. Spacing and easing

- **Size:** pop to 70-90% on the first frame, then ease out (Quad, Quart or Exponential *Out*). A linear grow reads as floaty.
- **Transparency:** hold, then fade. Use keypoints like `0 → 0 at 0.4 → 1 at 1.0` instead of `0 → 1`.
- **Rotation:** small random start rotations (`Rotation` 0-360) and a little `RotSpeed` keep repeats from looking stamped.
- **Instant in, smooth out** also applies to screen effects: an impact-frame colour correction snaps on and tweens off over about 0.3 s (MrWonderHow).
- **Speed-ups and slow-downs inside an effect:** a smear-style slash holds for 1-2 frames, which is "felt, not seen" (Dong Chang, smear frames). Do the same with flipbooks and ring cards.

## 3. Syncing to animation

```lua
--!strict
-- Client: play a move's VFX beats from its animation markers.
type BeatMap = { [string]: (track: AnimationTrack) -> () }

local function bindBeats(track: AnimationTrack, beats: BeatMap): { RBXScriptConnection }
	local conns: { RBXScriptConnection } = {}
	for markerName, fire in beats do
		table.insert(conns, track:GetMarkerReachedSignal(markerName):Connect(function()
			fire(track)
		end))
	end
	-- Disconnect when the track ends so marker connections do not pile up.
	local stopped: RBXScriptConnection
	stopped = track.Stopped:Connect(function()
		for _, c in conns do
			c:Disconnect()
		end
		stopped:Disconnect()
	end)
	return conns
end
```

Use markers such as `Windup`, `TrailStart`, `Hit`, `TrailEnd` and `Recover`. If animation speed changes (hit-stop via `track:AdjustSpeed(0)`), markers fire late with the animation, which is what you want. VFX already in flight need their own pause. Set `ParticleEmitter.TimeScale` to 0 on live emitters during hit-stop, and back to 1 afterwards **[Docs: TimeScale 0 freezes particles]**.

## 4. Layering and draw order

| Layer role | ZOffset | LightEmission | Notes |
|---|---|---|---|
| Flash, glint | +2 to +5 | 1 | must sit in front of characters; a large ZOffset pulls it toward the camera without changing its screen size **[Docs]** |
| Hot edge, core | +0.1 to +1 | 1 | |
| Body | 0 | 0.3-1 | |
| Glow underlay | -0.05 | 1, low `Brightness`, high transparency | softens the edges |
| Dark contrast | -0.2 to -1 | 0 | non-additive |
| Ground rings, dust | +3 to +7 if they clip the floor; otherwise 0 | 0-1 | Twist VFX raised ground wind to ZOffset about 7 to stop floor clipping |

- **Within one shape,** separate texture layers by tiny steps (0.001-0.05) so the order is stable without visible depth.
- **Beams** have `ZOffset` too. Stack thin highlight beams at +0.05 steps.
- **Mesh VFX** sort by transparency and depth, and you cannot force their order. Avoid big transparent meshes intersecting each other on the camera line ([[Mesh VFX]]).

## 5. Layer economy

Write the layer table before you build ([[Anime Impact VFX Anatomy]]). For each layer, ask:
1. What job does it do: shape, value, direction, weight or residue?
2. Does it overlap another layer's job? Merge them.
3. Does it extend the effect past the next combo hit? Shorten it.

The vault's escalation rule: every added layer is paid for by cutting or shrinking another, and at most one growing environmental element (vortex, sigil, cracks) per move **[Measured, blind reviews]**.

## Common mistakes

- Wall-clock delays (`task.wait(0.35)`) instead of markers, which drift as soon as the animation is retimed or hit-stopped.
- Linear size growth and linear fades everywhere.
- A tail longer than the combo interval, so effects from hit 1 cover hit 3.
- All layers at ZOffset 0, so they flicker as particles re-sort.
- Particles keep flying during hit-stop while the characters freeze. Pause `TimeScale` or accept it consciously.

## Checklist

- [ ] Anticipation, impact and dissipation identified; the peak is in the first quarter of the life.
- [ ] Every beat fires from a named animation marker.
- [ ] Sizes ease out, and transparency holds then fades.
- [ ] ZOffset ladder set: flash front, dark back, ground not clipping.
- [ ] Tail is shorter than the time to the next hit in the combo.
- [ ] Hit-stop handling decided (TimeScale or ignore).

## Sources

- VFX Apprentice, What is timing in VFX: https://www.vfxapprentice.com/blog/the-soul-of-effects-what-is-timing-in-vfx
- League of Legends VFX style guide via VFX Apprentice: https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips
- Dong Chang, smears in Japanese animation: https://www.youtube.com/watch?v=5VgnF3QxTqM
- Twist VFX, How to Make Slash VFX: https://www.youtube.com/watch?v=zlKdwujvP2A
- MrWonderHow, Impact frames in Roblox Studio: https://www.youtube.com/watch?v=8XsfwlHTmZY
- Roblox docs, Particle emitters (ZOffset, TimeScale): https://create.roblox.com/docs/effects/particle-emitters
- LihFolk Vault V2: VFX Timing with Animation, Escalation and Grandeur Without Clutter

Related: [[Anime PvP VFX MOC]] · [[Combat Animation Timing]] · [[Hit-Stop and Impact Frames]] · [[VFX Principles for Combat]]

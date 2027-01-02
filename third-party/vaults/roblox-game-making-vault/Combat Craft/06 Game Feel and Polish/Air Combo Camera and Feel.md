---
tags: [game-feel, camera, air-combo, launcher, juggle, hit-stop, fov, shake, roblox]
source_confidence: medium-low (feel numbers rule of thumb, extended from this vault's camera, hit-stop and knockback notes; camera API from docs; camera nudge behaviour unverified)
updated: 2026-11-05
---
# Air Combo Camera and Feel

> [!tldr]
> - Air combos feel good when the rhythm is **launch (big beat) → air hits (small, even beats) → slam (biggest beat) → landing**. Hit-stop follows that ladder: launch 80-100 ms, air hits 40-60 ms, spike 90-120 ms **plus** a second ground-impact stop of 60-100 ms.
> - **Hang time is the feel.** A short float at the apex (hover grace, gravity scaled to 0.3-0.4×) is what makes a juggle read as anime rather than as a ball falling. **Rise slower than you fall**: the slam should be 2-4× faster than the launch.
> - **Camera:** with the default follow camera both players rise together, so the attacker's camera already follows. Add three things: a **soft upward pitch assist** toward the victim during the juggle, a **small FOV widen** (+4 to +6 degrees, inside the ±6° kick clamp) while airborne, and directional **kicks**: up on launch, down on slam. Never take the camera with `Scriptable` for a normal air combo.
> - The **victim's camera** stays theirs: no pitch assist, at most a small FOV change and shake. Bystanders get only distance-scaled shake.
> - Return every camera effect to zero on **every** exit: landing, escape, death, stun immunity, ragdoll.

Revised 2026-11-05: airborne FOV widen +4 to +6° (was +4 to +8°), inside the ±6° kick clamp ([[Feel Preset Library]] conflict 7).

## 1. The rhythm ladder

| Beat | Hit-stop | Camera | Sound | Notes |
|---|---|---|---|---|
| Launcher hit | 80-100 ms | Up-kick 2-4 degrees pitch, FOV +4 over 0.1 s | Heavy punch + rising whoosh | Rise starts **after** the stop ([[Knockback Feel]]) |
| Rise | — | Pitch assist eases in | Wind | Victim trail and speed lines ([[Slam and Launch VFX]]) |
| Air hits 1-4 | 40-60 ms each | Tiny shake, no kick | Lighter impacts; optionally rising pitch per hit | Even spacing ~0.3 s; the beats should feel like a drum roll |
| Spike / slam hit | 90-120 ms | Down-kick 3-6 degrees pitch | Crack | The biggest *air* hit |
| Ground impact | 60-100 ms (second stop) | Strong trauma shake within 30 studs, FOV -2 punch | Lowest thud + debris | The real payoff; effects fire on body arrival |
| Bounce / landing | 0-30 ms | Small shake | Softer thud | An echo, not a second climax |

Hit-stop runs on clients only: pause the relevant tracks with `AdjustSpeed(0)` and catch up ([[Hit-Stop and Impact Frames]]). During hit-stop the air float should also pause, which the **hover grace** in [[Launchers and Air Combo System]] gives you: set hover ≥ the hit-stop length so neither body drifts while the animation is frozen.

## 2. Hang time and asymmetry

- **Apex hang:** at 0.35× gravity a 38 studs/s launch spends about 0.34 s within 1 stud of its apex, 0.17 s either side (computed). That window is where the attacker's first air hit should land. If testers miss the first air hit, lower gravity scale before raising launch speed: higher launches take the fight off-screen.
- **Fast down:** a spike at -90 to -120 studs/s lands in about 0.1 s from 10 studs. Pair it with a held anticipation on the attacker (4-8 f wind-up) so the speed has contrast ([[Uppercut Slam and Aerial Animations on R6]]).
- **Attacker hover:** each confirmed air hit gives the attacker a brief zero-gravity moment (0.08-0.12 s). The anime-fighter tutorial calls this an air freeze grace; without it the attacker sinks under the victim and the next hit whiffs.
- **Don't freeze in mid-air for long.** Holding both players still for more than about 0.3 s reads as lag on Roblox, the same reason hitstun slows instead of freezing ([[Stun Hitstun and Knockback]]).

## 3. Camera on Roblox

The default camera module follows `Camera.CameraSubject` (the Humanoid), so the attacker's camera rises with them. What breaks:
- The victim is **above** the attacker after the launch and leaves the top of the frame, especially in shift-lock with the camera behind and below.
- The slam goes **down** out of frame and the impact is missed.

Fixes, in order of preference:
1. **Pitch assist (attacker only):** during the juggle, each render frame after the camera module updates, rotate the camera a small fraction toward the midpoint between attacker and victim (vertical only). Cap the assist rate (for example 60 degrees/s) and fade it out when the juggle ends. Bind with `RunService:BindToRenderStep` at `Enum.RenderPriority.Camera.Value + 1` so it runs after the default camera.
2. **FOV widen:** +4 to +6 degrees while airborne (all gameplay kicks sum to ±6° or less, [[Photosensitivity and Motion Settings]]) (an envelope in the single FOV owner, [[Combat Camera]]), back to base on landing.
3. **Kicks:** up on launch, down on slam, via the kick layer of [[Camera Shake]].
4. **Optional raised offset:** `Humanoid.CameraOffset` raised 1-2 studs during the juggle. Simple, but it also moves the shoulder offset if you use one, so blend it, don't overwrite it.

Not recommended: `CameraType = Scriptable` for air combos. It takes control during a movement-heavy sequence where the attacker needs to aim dashes (TSB's uppercut dash tech relies on the player rotating the camera mid-dash). [Video]

Whether the default camera module keeps a per-frame rotation you apply after it (so the nudge accumulates) or rebuilds the angle from its own state each frame depends on the module version. **[Unverified]** Test both cases: if your nudge is overwritten, apply it as an offset every frame instead.

## 4. Pitch assist sketch (UNTESTED)

```lua
--!strict
-- StarterPlayerScripts/Camera/AirPitchAssist.client.luau  (UNTESTED sketch)
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local BIND = "AirPitchAssist"
local MAX_RATE = math.rad(60)   -- radians per second
local STRENGTH = 0.25           -- fraction of the remaining pitch error per frame (before the rate cap)

local AirPitchAssist = {}

function AirPitchAssist.start(myRoot: BasePart, targetRoot: BasePart)
	RunService:UnbindFromRenderStep(BIND)
	RunService:BindToRenderStep(BIND, Enum.RenderPriority.Camera.Value + 1, function(dt: number)
		local camera = Workspace.CurrentCamera
		if not camera or not myRoot.Parent or not targetRoot.Parent then
			AirPitchAssist.stop()
			return
		end
		local cf = camera.CFrame
		local mid = (myRoot.Position + targetRoot.Position) / 2
		local toMid = mid - cf.Position
		if toMid.Magnitude < 1 then return end
		local look = cf.LookVector
		local wantPitch = math.asin(math.clamp(toMid.Unit.Y, -0.95, 0.95))
		local havePitch = math.asin(math.clamp(look.Y, -0.95, 0.95))
		local delta = math.clamp((wantPitch - havePitch) * STRENGTH, -MAX_RATE * dt, MAX_RATE * dt)
		-- Rotate around the camera's right axis: pitch only, yaw stays with the player.
		camera.CFrame = cf * CFrame.Angles(delta, 0, 0)
	end)
end

function AirPitchAssist.stop()
	RunService:UnbindFromRenderStep(BIND)
end

return AirPitchAssist
```

Start it on the attacker's client when its `AirState` payload arrives with `victim = false`, and stop it on `ended`, on death and on any stun. Rotating the camera around its own position moves the framing slightly off the character; for a shoulder camera that's fine at these small angles.

## 5. Victim and bystanders
- **Victim:** keep their camera free, no assist; the victim is airborne with no control, and a camera that also moves on its own feels like losing control twice. A small FOV widen (+3) and per-hit shake are enough. Show the evasive/ragdoll-cancel prompt clearly if you have one.
- **Bystanders:** distance-scaled shake on the slam only ([[Camera Shake]]); no FOV, no kicks.

## Common mistakes
- Launching during hit-stop, so the launcher has no weight.
- Every air hit with heavy hit-stop: the juggle drags and the float drifts during frozen animation.
- No hover grace: the attacker sinks under the victim; players blame the hitbox.
- Scriptable camera for a normal air combo, killing dash aim.
- Pitch assist applied to the victim, or left running after the juggle ends.
- Slam with one stop on the hit and nothing on the ground impact.
- Rise and fall at the same speed, so the slam has no punch.

## Checklist
- [ ] Hit-stop ladder: launch, air hits, spike, ground impact (two stops on slams).
- [ ] Hover grace ≥ air-hit hit-stop for both players.
- [ ] Gravity scale tuned before launch speed; first air hit lands near the apex.
- [ ] Attacker-only pitch assist with a rate cap; FOV widen envelope; up/down kicks.
- [ ] Victim camera free; bystanders get shake only.
- [ ] Every camera effect ends at zero on landing, escape, death, stun and ragdoll.

## Sources
- Builds on [[Combat Camera]], [[Camera Shake]], [[Hit-Stop and Impact Frames]], [[Knockback Feel]], [[Throw Feel and Wall Impacts]]
- [Roblox docs: RunService:BindToRenderStep and RenderPriority](https://create.roblox.com/docs/reference/engine/classes/RunService#BindToRenderStep) · [Camera](https://create.roblox.com/docs/reference/engine/classes/Camera) · [Humanoid.CameraOffset](https://create.roblox.com/docs/reference/engine/classes/Humanoid#CameraOffset)
- [YouTube: MrWonderHow, Anime Fighter EP6](https://www.youtube.com/watch?v=LjfSuv1UVeA) (air freeze grace, slow float arc)
- [YouTube: How to master uppercut dash in TSB](https://www.youtube.com/watch?v=KICWkiluWSg) (camera rotation during the 360-degree dash is the hard part; delay the dash until the uppercut's white circle appears)
- Sakurai on hit-stop and Nijman's "The art of screenshake", as cited in [[Game Feel MOC]]

Related: [[Launchers and Air Combo System]] · [[Ground Slams Bounces and OTG]] · [[Slam and Launch VFX]] · [[Game Feel MOC]]

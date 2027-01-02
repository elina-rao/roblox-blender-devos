---
tags: [game-feel, haptics, rumble, controller, mobile, roblox]
source_confidence: medium
updated: 2026-11-05
---
# Haptics and Rumble

> [!tldr]
> - Rumble is the touch layer of the hit stack. On gamepad it can make a hit feel heavy with no visual cost; on phones it is a short tick.
> - Roblox has two APIs: the newer **`HapticEffect`** instance (fully released Sept 2025; preset types such as `GameplayCollision`, `GameplayExplosion`, plus `Custom` waveforms) and classic **`HapticService:SetMotor`**, which the docs now mark **deprecated, superseded by `HapticEffect`** (checked 2026-11-05). Use `HapticEffect` for new work.
> - Keep pulses short (30 to 150 ms; rule of thumb), stronger for the victim than for the attacker, and scaled by hit tier, like hit-stop.
> - Always check support, always stop motors, and give players an off switch.

## APIs (Roblox docs)

**HapticService (classic, deprecated)**
- The reference page carries a deprecation notice: superseded by `HapticEffect` (multiple effect types, looping, custom waveforms). The methods still work and carry no per-method deprecation tag.
- `HapticService:IsVibrationSupported(Enum.UserInputType.Gamepad1)` and `IsMotorSupported(inputType, Enum.VibrationMotor.Large)`.
- `HapticService:SetMotor(inputType, Enum.VibrationMotor.Large | Small | LeftTrigger | RightTrigger | LeftHand | RightHand, value)` with value 0 to 1. You must set it back to 0 yourself.
- Large motor = low rumble (weight); Small motor = high buzz (sharpness).

**HapticEffect (newer)**
- An instance with `Type` (`Enum.HapticEffectType`), `Looped`, `Position`, `Radius`, and methods `Play()`, `Stop()`, `SetWaveformKeys()` / `GetWaveformKeys()`, plus an `Ended` event.
- Docs describe `GameplayCollision` as a big immediate rumble that dies down quickly, suited to a clear impact; `GameplayExplosion` is another preset. `Custom` takes `FloatCurveKey`s with time in milliseconds and value 0 to 1.
- Defaults (API dump 0.746): `Type = UIClick`, `Looped = false`, `Radius = 3`, `Position = 0,0,0`. `Ended` does not fire for looped effects or when stopped early (added Nov 2025).
- Doc samples parent the effect to `Workspace` and call `Play()`.
- **Status (checked 2026-11-05):** Studio beta (early 2025), client beta May 22 2025, **fully released for Studio and client on 2025-09-16** (beta toggle removed). The reference page has no beta tag.
- **Devices (docs):** Android and iOS phones with haptics (most iPhone, Pixel, Galaxy), PlayStation and Xbox gamepads, Quest Touch controllers. "Gamepad large left/right" is not supported on PC. The release thread listed as not yet supported: controllers on macOS 15+, VR controllers on PC, controllers connected to phones; intensity below ~0.1 may do nothing on some clients.

## Design rules (rule of thumb)

| Event | Pattern | Who feels it |
|---|---|---|
| Your M1 lands | Small motor 0.2 to 0.3 for 40 ms | Attacker |
| You get hit by an M1 | Large 0.3 for 60 ms | Victim |
| Heavy / ability hit | Large 0.6 + Small 0.4 for 100 ms, decaying | Both, victim stronger |
| Parry success | Sharp Small 0.7 for 30 ms (a "click") | Parrier |
| Guard broken | Large 0.8 for 150 ms | Victim |
| Ultimate impact | Custom waveform: spike, 80 ms hold, 300 ms decay | Both |

- Match the hit-stop: rumble starts on the contact frame and its peak sits inside the stop.
- Contrast again: if every M1 rumbles hard, the heavy hit has no headroom.
- Do not loop rumble during long ultimates; a pulse at the impact beats a 3 s buzz.

## Sketch

> [!warning] Untested sketch
> Classic motor pulse with a guaranteed reset. Uses documented `HapticService` members, which are now deprecated in favour of `HapticEffect`; prefer a `HapticEffect` with `Type = GameplayCollision` (or `Custom` keys) for new code.

```lua
--!strict
local HapticService = game:GetService("HapticService")
local UserInputService = game:GetService("UserInputService")

local enabled = true -- settings toggle
local token = 0

local function pulse(motor: Enum.VibrationMotor, strength: number, seconds: number)
	if not enabled then
		return
	end
	local pad = Enum.UserInputType.Gamepad1
	if not UserInputService.GamepadEnabled then
		return
	end
	if not (HapticService:IsVibrationSupported(pad) and HapticService:IsMotorSupported(pad, motor)) then
		return
	end
	token += 1
	local mine = token
	HapticService:SetMotor(pad, motor, math.clamp(strength, 0, 1))
	task.delay(seconds, function()
		if token == mine then -- a newer pulse owns the motor; let it reset
			HapticService:SetMotor(pad, motor, 0)
		end
	end)
end

return pulse
```

The shared token means a newer pulse on any motor stops older pulses from resetting; keep one token per motor if you drive both at once.

## Common mistakes

- Forgetting to set motors back to 0 (rumble stuck on after death or a menu opens).
- Rumbling for hits that happen to other players nearby.
- Equal rumble for attacker and victim.
- Assuming phones or every controller support it; not checking `IsMotorSupported`.
- No setting to turn it off.

## Checklist

- [ ] Support checked before use; motors always reset.
- [ ] Strength scaled by hit tier; victim stronger than attacker.
- [ ] Peak aligned with hit-stop and the impact sound.
- [ ] Parry and guard break have distinct patterns.
- [ ] Off switch in settings.

## Related

[[Combat Sound Design]] · [[Hit-Stop and Impact Frames]] · [[Camera Shake]] · [[Game Feel Principles for Combat]] · [[Game Feel MOC]]

## Sources

- Roblox docs, HapticService: https://create.roblox.com/docs/reference/engine/classes/HapticService
- Roblox docs, HapticEffect: https://create.roblox.com/docs/reference/engine/classes/HapticEffect
- Roblox docs, HapticEffectType enum: https://create.roblox.com/docs/reference/engine/enums/HapticEffectType
- DevForum, "[Studio Beta] Introducing New Haptics Effects and APIs": https://devforum.roblox.com/t/3606858
- DevForum, "[Full Release] You can now publish Haptic Effects in your experience!" (May 22 2025, updated Sept 16 2025): https://devforum.roblox.com/t/full-release-you-can-now-publish-haptic-effects-in-your-experience/3660577
- DevForum, "Introducing New Updates to the Haptics System" (Nov 13 2025, `Ended` event): https://devforum.roblox.com/t/introducing-new-updates-to-the-haptics-system/4067702
- creator-docs reference YAML (HapticEffect, HapticService deprecation), checked 2026-11-05: https://github.com/Roblox/creator-docs/tree/main/content/en-us/reference/engine/classes
- See [[API Facts Checked]]

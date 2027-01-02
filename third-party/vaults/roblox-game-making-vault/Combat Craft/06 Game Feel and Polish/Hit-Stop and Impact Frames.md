---
tags: [game-feel, hit-stop, hitlag, impact-frames, animation, luau, roblox]
source_confidence: medium
updated: 2026-11-05
---
# Hit-Stop and Impact Frames

> [!tldr]
> - **Hit-stop** (hitlag, "sleep") is a short pause of attacker and victim at the moment of contact. It tells the brain "that connected" and gives a hit time to be seen.
> - Length scales with hit strength: about 0 to 40 ms for light M1s, 60 to 150 ms for heavies, 150 ms or more (often with slow-mo) for kills and ultimate finishers (rule of thumb); a counter-hit adds about 25 ms to the move's own stop. Vlambeer used about 20 ms on every enemy hit.
> - Pause **both** bodies. Shake the victim more than the attacker, and shake visuals only, never the hurtbox (Sakurai).
> - On Roblox: slow `AnimationTrack`s with `AdjustSpeed`, then **catch up** so the body ends in sync with clock-timed VFX and the server. Never pause the server's hit timing.
> - **Impact frames** are 1 to 3 rendered frames of stylised full-screen art (inverted, black and white, speed lines) on the biggest hits. Count rendered frames, not seconds.

Revised 2026-11-05: reduced motion keeps hit-stop and drops only the camera punch (the checklist said "shortens or removes stops"), per [[Feel Preset Library]] conflict 8.

Revised 2026-11-05: added the predicted-stop rule. An attacker who predicts a hit plays at most 0.06 s of stop on their own screen. The victim and onlookers play the full ladder value from the confirmed hit ([[Client Prediction of Combat Feedback]] §1a).

Revised 2026-11-05: duration ladder aligned with `FeelPresets.luau` ([[Feel Preset Library]] conflict 2): a normal parry now sits in the 60–90 ms row (preset 80 ms, was listed with heavies at 90–150 ms), the perfect parry and guard break in the 90–150 ms row, and the counter-hit is its own row at +25 ms on the move's stop (was grouped with kills and ultimates at 150–300 ms). TL;DR "finishers" now reads "kills and ultimate finishers", since an M1 finisher is a chain ender (60–90 ms). Found by an earlier check.

## Why it works

Contact in a game lasts zero frames: the fist and the face overlap for one tick and move on. Hit-stop stretches that moment so it can be perceived. Nijman's explanation in "The art of screenshake": the pause is too short to notice consciously, but the brain uses it to register the event, so it sticks. Sakurai calls hit-stop one of the cheapest, most important effects and argues it belongs in almost every genre, including shooters, where deaths often happen too fast to understand. SugarPunch adds a second job: repeated short stops create a **rhythm** both players can follow, which is why fighting-game strings read like choreography.

## Durations

Think in frames at the frame rate players actually run. At 60 fps one frame is about 16.7 ms; at 30 fps (many phones) about 33 ms.

| Use | Duration | Frames at 60 fps | Label |
|---|---|---|---|
| Vlambeer enemy hit ("sleep") | about 20 ms | 1 | Talk (Nijman) |
| Light M1 | 0 to 40 ms | 0 to 2 | Rule of thumb |
| Medium / chain ender, normal parry | 60 to 90 ms | 4 to 5 | Rule of thumb (parry from [[Special Moment Feedback Tiers]]; [[Feel Preset Library]] picks 70 ms for the M1 finisher, 80 ms for a parry) |
| LihFolk reference live game | 50 to 89 ms (strength 0.45 to 1.3) | 3 to 5 | Measured (vault) |
| Heavy ability, crit, perfect parry, guard break | 90 to 150 ms | 5 to 9 | Rule of thumb |
| Kill, ultimate | 150 to 300 ms, often plus slow-mo | 9 to 18 | Rule of thumb |
| Counter-hit | +25 ms on top of the move's own stop (confirmed only, never predicted) | +1 to 2 | [[Feel Preset Library]] |
| Sakurai "boss stop" on a boss kill | long freeze + flash | many | Talk (Sakurai) |

Smash's hitlag grows with damage (community-documented formulas exist; treat exact constants as unverified). Below about 66 ms, a stop can show as one frame on some hits and two on others at 30 fps, which reads as inconsistency (vault, measured). Do not rely on a very short stop to communicate something important.

### Budget in flurries
Five light hits with 60 ms stops each spend 300 ms frozen; fast weapons start to feel laggy. Cap total hit-stop per short window (the vault suggests about 140 ms per 0.6 s, rule of thumb) and reserve budget for the chain ender. One hit-stop per swing even when it hits several targets.

## Sakurai's eight techniques (paraphrased) and Roblox translations

| # | Smash technique | Roblox translation |
|---|---|---|
| 1 | Victim shakes strongly, attacker slightly | Visual shake on both characters, victim amplitude about 3x attacker (rule of thumb) |
| 2 | Shake is visual only; the hurtbox stays put | Offset a joint's `C0` (R6: `HumanoidRootPart.RootJoint`) on the client, not the `HumanoidRootPart` position. Hitboxes keyed to the root part do not move. See [[Hitbox Design]] |
| 3 | Grounded fighters shake horizontally only; airborne fighters in all directions | Ground: offset on X/Z only so feet do not sink. Air: add Y |
| 4 | Amplitude starts large and decays to zero across the stop | Precompute duration; amplitude = max * (1 - t/d) |
| 5 | Strength scales with damage, plus a per-move multiplier | One `strength` per hit marker, a per-move multiplier for sweet spots and enders |
| 6 | Victim blends into the hurt pose over about 4 frames during the stop rather than snapping or freezing | Play the flinch with a short fade (`Play(0.05)`) at the start of the stop; it settles during the pause |
| 7 | Attacker's animation creeps forward at a tiny speed during the stop, so a blade seems to bite in | Use a small residual speed (for example 0.05 to 0.12) instead of 0. Toggle per move |
| 8 | Special cases: longer stop on electric hits, shorter stop in many-player modes | Element-specific multipliers; reduce stops in 3+ player brawls |

He also notes Smash scales shake amplitude with camera distance so hits read when zoomed out. On Roblox, scale victim shake by distance from the camera for onlookers.

## Who pauses, on whose screen

Hit-stop is presentation, not simulation. The server decides the hit happened; each client draws the pause.

| Approach | Feels | Risk |
|---|---|---|
| Attacker's client pauses only its own tracks | Responsive for the attacker | Victim's screen shows no weight |
| Server broadcasts the confirmed hit; every client pauses both characters locally | Best shared feel (recommended) | Late by one-way latency on observers; keep stops short so the delay is not obvious |
| Server pauses anything (anchors, waits) | Never do this | Desyncs every system that runs on the clock |

**Predicted stops** (attacker's own screen, before the server confirms) are capped at 0.06 s. That covers light M1s fully and the start of medium and heavy stops, and a rejected stop then reads as a graze. Don't top it up on confirm; see [[Client Prediction of Combat Feedback]].

Do not let hit-stop delay the server's next hitbox. Server timing runs on its own clock (see [[Combat Animation Timing]]); the client's catch-up keeps the body aligned with it.

## Roblox implementation sketch

> [!warning] Untested sketch
> Strict Luau written against documented APIs (`AnimationTrack:AdjustSpeed`, `AnimationTrack.Speed`, `Motor6D.C0`, `RunService.PreRender`). Not run in Studio. Test before use.

```lua
--!strict
-- HitStop (client). Pauses a character's playing tracks, then catches up so total
-- track time advanced equals normal playback. Shakes visuals via RootJoint.C0.
local RunService = game:GetService("RunService")

local HitStop = {}

local SLOW = 0.08 -- residual speed during the stop (Sakurai technique 7)
local active: { [Model]: boolean } = {}

local function getTracks(character: Model): { AnimationTrack }
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		return {}
	end
	return animator:GetPlayingAnimationTracks()
end

-- duration: seconds of slow phase. shakeStuds: peak visual offset. grounded: horizontal only.
function HitStop.apply(character: Model, duration: number, shakeStuds: number, grounded: boolean)
	if active[character] or duration <= 0 then
		return
	end
	active[character] = true

	local saved: { [AnimationTrack]: number } = {}
	for _, track in getTracks(character) do
		saved[track] = track.Speed
		track:AdjustSpeed(track.Speed * SLOW)
	end

	local root = character:FindFirstChild("HumanoidRootPart")
	local joint = root and root:FindFirstChild("RootJoint")
	local baseC0 = if joint and joint:IsA("Motor6D") then joint.C0 else nil
	local start = os.clock()
	local conn: RBXScriptConnection? = nil
	if joint and joint:IsA("Motor6D") and baseC0 and shakeStuds > 0 then
		conn = RunService.PreRender:Connect(function()
			local t = (os.clock() - start) / duration
			if t >= 1 then
				joint.C0 = baseC0
				return
			end
			local amp = shakeStuds * (1 - t) -- decays to zero (technique 4)
			local sign = if math.floor(t * 12) % 2 == 0 then 1 else -1 -- alternating jitter
			local y = if grounded then 0 else amp * 0.5 * -sign
			-- RootJoint.C0 is in the root's space; R6 RootJoint C0 is rotated, so tune axes in Studio.
			joint.C0 = baseC0 * CFrame.new(amp * sign, y, 0)
		end)
	end

	-- Catch-up: slow phase lasted `duration` at SLOW, so run fast for the same time.
	-- SLOW*d + FAST*d = 2d  =>  FAST = 2 - SLOW
	local FAST = 2 - SLOW
	task.delay(duration, function()
		if conn then
			conn:Disconnect()
		end
		if joint and joint:IsA("Motor6D") and baseC0 then
			joint.C0 = baseC0
		end
		for track, speed in saved do
			if track.IsPlaying then
				track:AdjustSpeed(speed * FAST)
			end
		end
		task.delay(duration, function()
			for track, speed in saved do
				if track.IsPlaying then
					track:AdjustSpeed(speed)
				end
			end
			active[character] = nil
		end)
	end)
end

return HitStop
```

Usage on every client when the server's hit-confirm event arrives: `HitStop.apply(attacker, d, 0.05, true)` and `HitStop.apply(victim, d, 0.15, grounded)`. Catch-up is borrowed from the vault's reference design; the victim C0 shake and residual speed follow Sakurai.

Known gaps to check: tracks that start during the stop are not slowed; another system adjusting speed during the stop will be overwritten; if the character respawns mid-stop, the `active` entry is cleared only after both delays.

## Impact frames

Anime impact frames are a few drawn frames where the image breaks style: inverted colours, pure black and white silhouettes, harsh speed lines, sometimes a still of the strike. Roblox battlegrounds games borrow them for ultimates and perfect-timing hits (for example JJS-style black-flash moments; see [[Jujutsu Shenanigans Combat Breakdown]]).

Ways to build one on Roblox (all client side):

| Look | Build | Notes |
|---|---|---|
| Inverted / high-contrast flash | `ColorCorrectionEffect` in `Lighting`: `Contrast` up, `Saturation` -1, then restore | Cheapest; affects the whole 3D view |
| Black silhouette on white | Black `Highlight` on both characters (`FillColor` black, `FillTransparency` 0, `DepthMode` AlwaysOnTop) while a `ColorCorrectionEffect` pushes `Brightness` up and `Saturation` to -1 so the world washes out | A full-screen white GUI `Frame` would cover the characters too, because GUIs draw over the 3D view and Highlights draw inside it. Unverified: post-processing may also lift the Highlight's black; check in Studio |
| Drawn still / speed lines | `ImageLabel` on a `ScreenGui` with a pre-made sheet | Most anime look; covers everything including the characters |

Rules:
- **Count rendered frames.** Connect to `RunService.PreRender` and remove the effect after N callbacks (1 to 3), not after `task.wait(1/30)`. On a 240 fps monitor a 1/30 s flash is 8 frames of strobe.
- Pair it with the longest hit-stop in the game and a silence or bass drop in the audio.
- Gate behind the flash toggle. Full-screen black/white alternation is a photosensitivity risk; never strobe repeatedly.

More screen-level effects: [[Screen Effects]]. VFX anatomy for the impact itself: [[Anime Impact VFX Anatomy]].

## Common mistakes

- `track:AdjustSpeed(0)` with no catch-up: after a few stops the sword arrives after its sparks and the server's next hit.
- Pausing on the server or delaying server hitboxes by the stop length.
- Moving the `HumanoidRootPart` to shake the victim, which moves the hurtbox (Sakurai's technique 2 exists to avoid this).
- Same stop on every hit; no contrast between M1s and enders.
- Hit-stop on whiffs or on blocked hits that should feel dull (use a shorter, duller stop for blocks).
- Impact frames timed in seconds, so they strobe on high refresh monitors.
- Stops stacking in multi-hit sweeps.

## Checklist

- [ ] Stop length comes from hit strength; light M1s near zero.
- [ ] Attacker and victim both pause, on every client, from the server's confirmation.
- [ ] Catch-up keeps tracks aligned with clock-timed VFX and server timing.
- [ ] Victim shake is visual only and decays to zero; horizontal on the ground.
- [ ] Flurry budget and one stop per swing.
- [ ] Impact frames counted in rendered frames, behind a flash toggle.
- [ ] Reduced motion keeps hit-stop at full length (it is timing) and drops only the camera punch.

## Related

[[Game Feel Principles for Combat]] · [[Camera Shake]] · [[Screen Effects]] · [[Slow Motion and Time Effects]] · [[Combat Sound Design]] · [[Combat Animation Timing]] · [[Anime Impact VFX Anatomy]] · [[Hitbox Design]] · [[Game Feel MOC]]

## Sources

- Masahiro Sakurai, "Stop for Big Moments!": https://www.youtube.com/watch?v=OdVkEOzdCPw
- Masahiro Sakurai, "Eight Hit Stop Techniques": https://www.youtube.com/watch?v=tycbMSjDDLg
- Coverage of the eight techniques: https://www.gonintendo.com/contents/13581-sakurai-s-latest-game-dev-video-features-8-hit-stop-techniques
- Jan Willem Nijman, "The art of screenshake": https://www.youtube.com/watch?v=AJdEqssNZ-U
- SugarPunch, "What Is Hitstop?": https://www.youtube.com/watch?v=s4HKw7Hqqd0
- Roblox docs, AnimationTrack: https://create.roblox.com/docs/reference/engine/classes/AnimationTrack
- Roblox docs, RunService: https://create.roblox.com/docs/reference/engine/classes/RunService
- Roblox docs, Highlight: https://create.roblox.com/docs/reference/engine/classes/Highlight
- LihFolk Vault V2: "Hit Reactions Stagger and Hit-Stop" (catch-up technique), "Hit-Stop and Screen Shake Tuning by Numbers"

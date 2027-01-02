---
tags: [game-feel, camera, shift-lock, lock-on, fov, roblox, pvp]
source_confidence: medium
updated: 2026-11-05
---
# Combat Camera

> [!tldr]
> - Roblox PvP fighters mostly use an **over-the-shoulder shift-lock style** camera: mouse locked to centre, character faces where the camera looks, camera offset to one side. Deepwoken, Type Soul and the battlegrounds games all play this way (observed in footage).
> - A **hard lock-on** helps on gamepad and mobile but takes away the camera-aim skill that PC PvP players value. Offer it as a soft assist or an option, not the only mode.
> - Camera feedback is layered: base follow, then FOV punches, then kicks, then trauma shake. Each layer is a separate envelope that returns to zero; one system owns the final write.
> - Ultimates often take the camera for a short cutscene. Keep them short, skippable for the victim's view where possible, and never during neutral.

Revised 2026-11-05: FOV kicks follow the comfort clamp picked in [[Feel Preset Library]] (conflict 7): dash +5 to +6° (was +5 to +10°) and the sum cap is ±6° (was 12°). A FOV change inside a taken-camera film is a shot, not a kick.

## Camera modes on Roblox

| Mode | How on Roblox | Strengths | Weaknesses |
|---|---|---|---|
| Default follow (orbit) | `CameraType.Custom`, default PlayerModule | Free, cross-platform | Character does not face aim; M1 direction unclear |
| Built-in shift-lock | Player toggles mouse lock; enable with `StarterPlayer.EnableMouseLockOption` (and `Player.DevEnableMouseLock`) | Zero code, familiar to players | PC only by default; players can toggle it off; keybind clashes with sprint on Shift |
| Custom always-on shoulder cam | `UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter`, `Humanoid.AutoRotate = false`, rotate the root to the camera's yaw each frame, `Humanoid.CameraOffset` for the shoulder offset | Consistent aim on every platform; attacks go where you look | You own edge cases (menus, mobile thumbsticks, first person) |
| Lock-on | Your own camera code aims at a target point (often midpoint of you and target) | Easy on gamepad/mobile; keeps the opponent framed | Removes aim skill; awkward in group fights |
| Cinematic (ultimates) | `CameraType.Scriptable` for a scripted path, then restore | Spectacle and clip-worthy moments | Takes control away; latency makes it hard to sync for both players |

Use real API only: `Humanoid.CameraOffset` shifts the camera subject offset; `Player.CameraMinZoomDistance` / `CameraMaxZoomDistance` clamp zoom; `Camera.FieldOfView` is vertical FOV in degrees.

## Lock-on design notes (rule of thumb)

- **Target pick**: nearest to screen centre within a cone (for example 25 to 35 degrees) and a max range, weighting angle over distance. Re-pick on a flick input.
- **Soft lock**: only nudges the character's facing toward the target while attacking; camera stays free. This is closest to what PC players expect in a Deepwoken-like game.
- **Hard lock**: camera looks at a point between you and the target, biased toward the target (for example 70/30). Break lock beyond range, behind walls for more than about 1 s, or on target death.
- **Turn-rate cap** so lock-on cannot snap 180 degrees in one frame (prevents both nausea and "aimbot" feel).
- Server must not trust lock-on for hit validation; it is presentation and aim assist only. See [[Hitbox Design]].

## Zoom and framing

- A tighter camera (closer zoom, narrower FOV) makes each hit look bigger and is good for duels; a wider camera reads crowds and projectiles. Deepwoken's footage shows a close shoulder view; battlegrounds games are usually pulled back further to see knockback travel (observed, not measured).
- Use **FOV punches** for speed and impact: +5 to +6 degrees on dash in 0.05 to 0.1 s, out over 0.2 to 0.3 s; a quick -2 to -4 degree "zoom-in" on a heavy hit landing (rule of thumb). All gameplay kicks sum to ±6° or less ([[Photosensitivity and Motion Settings]]), so the vault's measured +9 dash (0.06 s in, 0.25 s out) is clamped to +6.
- Keep the base FOV player-adjustable (70 is Roblox's default) and add effects as deltas.

## Layering and ownership

Order of composition each frame:
1. Base camera (default module or your own).
2. Framing offset (shoulder, lock-on bias).
3. FOV envelopes (dash, heavy hit, ultimate charge).
4. Directional kicks.
5. Trauma shake ([[Camera Shake]]).

Rules: one system writes `FieldOfView`; every effect is an envelope that ends at exactly zero; caps on the sum: gameplay FOV kicks ±6° (the comfort clamp; the old vault reference was 12°), 4 degrees roll. A FOV change inside a taken-camera film is a shot owned by [[Cinematic Camera for Ultimates]], not a kick. Two scripts tweening `FieldOfView` separately will fight every frame.

## Cinematic ultimate cameras

- Keep them 1 to 3 s (rule of thumb). Long cutscenes in an open arena leave both players exposed to third parties.
- The victim should still see something readable: their own character reacting, not only the attacker's pose.
- Restore the exact previous camera type, subject and FOV on every exit path (death, leave, interruption).
- Onlookers should keep their own camera; give them distance-scaled shake instead.
- Full treatment: [[Ultimate Move Staging]], [[Cinematic Camera for Ultimates]] (sequencer and restore), [[Multiplayer Cinematics and Fairness]].

## Common mistakes

- Sprint on Shift with mouse lock also on Shift, so the camera flips into shift-lock when sprinting (vault symptom).
- Lock-on that steers hits server-side (exploitable) or snaps instantly.
- FOV effects that never quite return to base after many dashes (exponential decay with no snap).
- Cinematic camera with no restore on death.
- Ignoring `UserGameSettings` sensitivity and invert in a custom camera.
- Forgetting mobile: `MouseBehavior.LockCenter` does nothing useful on touch; you need a touch-drag camera path.

## Checklist

- [ ] One camera mode chosen per platform; shoulder offset consistent.
- [ ] Attacks go where the camera looks (or toward the soft-lock target).
- [ ] FOV punches are envelopes owned by one writer, and their sum is clamped to ±6°.
- [ ] Lock-on is optional, rate-limited and presentation-only.
- [ ] Ultimate cameras are short and always restore.
- [ ] Sensitivity, invert, FOV and shake settings respected.

## Related

[[Camera Shake]] · [[Screen Effects]] · [[Hit-Stop and Impact Frames]] · [[Game Feel Principles for Combat]] · [[Mobile Targeting and Soft Lock-on]] · [[Deepwoken Combat Breakdown]] · [[The Strongest Battlegrounds Combat Breakdown]] · [[Game Feel MOC]]

## Sources

- Roblox docs, Humanoid (CameraOffset, AutoRotate): https://create.roblox.com/docs/reference/engine/classes/Humanoid
- Roblox docs, UserInputService (MouseBehavior): https://create.roblox.com/docs/reference/engine/classes/UserInputService
- Roblox docs, StarterPlayer (EnableMouseLockOption): https://create.roblox.com/docs/reference/engine/classes/StarterPlayer
- Roblox docs, Camera: https://create.roblox.com/docs/reference/engine/classes/Camera
- Squirrel Eiserloh, "Juicing Your Cameras With Math" (smoothing and framing section): https://www.youtube.com/watch?v=tu-Qe66AvtY
- Footage: Deepwoken (https://www.youtube.com/watch?v=hpSXEwRTLyA), Type Soul ranked (https://www.youtube.com/watch?v=LcAOWzENDzI), Jujutsu Shenanigans (https://www.youtube.com/watch?v=3j60dyc7Hvg)
- LihFolk Vault V2: "Camera Shake and Camera FX", "Camera Settings - FOV Shake Sensitivity and Shift-Lock", "Shift-Lock Sprint and Gamepad B for Menus"

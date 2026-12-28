---
title: VR and Flat Cameras
date: 2026-12-28
tags: [engine, camera, vr]
status: researched
---

# VR and Flat Cameras

Two special views: VR headsets, and the orthographic camera for 2D, isometric and map views.

## VR
Support it only if the game stays playable: menus on surfaces in the world, no forced camera moves, 72 frames per second on a Quest. Roblox runs all headsets through OpenXR, so testing one PC headset tells you a lot about the others.

```lua
local VRService = game:GetService("VRService")
if VRService.VREnabled then
	cutscene.skipCameraMoves = true -- fade to black instead
	hud.Parent = workspace.CurrentCamera:FindFirstChild("WristPanel") -- a SurfaceGui on a part, your own
end
```

- Never shake, roll or tween the camera in VR. Fade out and in.
- Text at least twice the size you use on a phone.
- Players can choose vignette and stepped turning. Do not override them.

## Orthographic camera
Objects keep their size at any distance: good for a dispatch map, a building planner, or a side-scroller.

```lua
local camera = workspace.CurrentCamera
camera.CameraType = Enum.CameraType.Scriptable
camera.ProjectionType = Enum.ProjectionType.Orthographic
camera.OrthographicSize = 400 -- studs from top to bottom of the screen
camera.CFrame = CFrame.lookAt(centre + Vector3.yAxis * 500, centre, -Vector3.zAxis)
```

It is a **Studio beta** (since 30 October 2026). Published games cannot use it yet, so keep a normal top-down camera as the real solution.

## Fitting the screen
`Camera.OrthographicMode` chooses which side `OrthographicSize` fixes (`Vertical`, `Horizontal`, `Diagonal`, `MaxAxis`), and `Camera.ViewStretch` stretches the other axis. Use `MaxAxis` for a map that must fit phones in both orientations. Part of the same beta; **not run here**.

## Common mistakes
- Zooming an orthographic camera by moving it. Change `OrthographicSize`.
- Placing it so close that the near plane cuts the roof off.

## How to test
VR: only with a headset. Flat camera: turn the beta on and compare a near and a far cube. **Checked 2026-12-28** only that `ProjectionType` and `VREnabled` can be read in Studio 0.751.

## References
- [VR guidelines](https://create.roblox.com/docs/en-us/production/publishing/vr-guidelines.md) — official docs · opened 2026-12-28
- [Roblox best practices list](https://create.roblox.com/docs/best-practices.json) — official docs · orthographic entry

See also: [[Cutscenes and Camera Work]] · [[Mobile Console and Responsive UI]]

Links: [[Engine Guides MOC]] · [[00 Home]]

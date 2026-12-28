---
title: Video Screens
date: 2026-12-28
tags: [engine, video, ui]
status: researched
---

# Video Screens

`VideoFrame` plays an uploaded video on a screen in the world or in the UI. `VideoPlayer` is the newer object that plugs into the audio graph.

## When to use it
A news screen, a training film in the station, a short title sequence. Not for live camera feeds from your own world: use a `ViewportFrame` or move the player's camera. Not for effects: a flipbook is far cheaper.

## Limits (checked 2026-12-28)
`.mp4` or `.mov`, at most 5 minutes, 4096×2160 and 3.75 GB. No transparency. An upload **costs 2,000 Robux**, at most 20 a day, from an ID-checked 13+ account, and needs the *Video Uploads* beta. Ask before you upload anything.

## How

```lua
-- LocalScript. Load only when the player comes near, and stop when they leave.
local screen = workspace.Station.Screen.SurfaceGui.VideoFrame
local ID = "rbxassetid://0" -- your video
while true do
	local near = (screen:FindFirstAncestorWhichIsA("BasePart").Position - camera.CFrame.Position).Magnitude < 80
	if near and screen.Video == "" then screen.Video = ID end
	if near and screen.IsLoaded and not screen.Playing then screen:Play() end
	if not near and screen.Playing then screen:Pause() end
	task.wait(0.5)
end
```

## Common mistakes
- Setting `Video` in Studio. Every player then downloads it, even if they never see it. The Creator Dashboard shows this as *Preloaded, never played*.
- Important information only in the video. Add captions or a text sign.
- Music you do not have the rights to.

## How to test
Watch **Creator Dashboard → Monitoring → Video Service** after release. **Not tested here**: an upload costs Robux.

## References
- [Video frames](https://create.roblox.com/docs/en-us/ui/video-frames.md) — official docs · opened 2026-12-28
- [Video playback](https://create.roblox.com/docs/en-us/cloud-services/video-service.md) — official docs · opened 2026-12-28

See also: [[VFX Textures and Flipbooks]]

Links: [[Engine Guides MOC]] · [[00 Home]]

---
tags: [combat, animation, markers, timing, server-authority]
source_confidence: medium
updated: 2026-11-05
---
# Hit Timing - Markers vs Timers

> [!tldr]
> - **Client:** fire feedback from the animation's marker (`AnimationTrack:GetMarkerReachedSignal("Hit")`). It lines up exactly with what the player sees.
> - **Server:** do **not** depend on marker events from animations the server doesn't play. Markers on a client-played track don't fire on the server, and server-played tracks have reported first-play delays and markers that stop firing. Use **timer-driven hit times stored in data** instead.
> - Keep the data honest: **extract marker times once** (offline, or at server start via `AnimationClipProvider:GetAnimationClipAsync` and `Keyframe:GetMarkers()`) and **test** that `MoveData.hitTime == markerTime / speed`.
> - Divide by playback speed. A 1.2× attack-speed buff must shrink the server hit time too.

Revised 2026-11-05: hit-stop length now points to the tier ladder in [[Hit-Stop and Impact Frames]] (finishers 150 ms+) instead of "0.03–0.1 s".

## Why not markers on the server

| Issue | Detail | Source |
|---|---|---|
| Client-played tracks | The owner plays its character's animations. They replicate visually to others, but the server's marker signals for that track don't fire for you to hook | DevForum replication threads |
| Server-played first-play delay | The first `Play()` of a newly loaded track on the server may fire markers late. The reported workaround is to pre-play/stop once | DevForum |
| Markers stopping | Reports of `GetMarkerReachedSignal` events intermittently not firing on long-running servers; Roblox merged a related fix, but status is unclear | DevForum (2023) |
| Network jitter | Even when it works, the server's animation clock isn't the attacker's | — |

Timers (`task.delay(hitTime - oneWayLatency, ...)`) are deterministic, testable and cancellable with an action token ([[Combat State Machine]]).

## Workflow

1. Animators place named markers: `Hit` (or `Hit1`, `Hit2` for multi-hit), `FeintEnd`, `ArmorStart`/`ArmorEnd`, `CancelOpen`. See [[Combat Animation Timing]].
2. A build step or server start reads the markers into `MoveData` (or checks them against it).
3. The client uses `GetMarkerReachedSignal` for VFX, sound, hit-stop and local prediction.
4. The server uses `MoveData` times with latency adjustment.
5. A test asserts they match. The LihFolk reference project did exactly this, so re-timing an animation without updating data fails a test instead of shipping a desync. Its ability guide uses `serverTime = marker − 0.06 s` as an explicit latency lead.

## Reading markers on the server (untested)

```lua
--!strict
-- ServerScriptService/Combat/MarkerTimes.luau  (UNTESTED sketch)
local AnimationClipProvider = game:GetService("AnimationClipProvider")

local MarkerTimes = {}

-- Returns { [markerName]: { number } } (seconds from clip start), or nil on failure.
function MarkerTimes.read(animationId: string): { [string]: { number } }?
	local ok, clip = pcall(function()
		return AnimationClipProvider:GetAnimationClipAsync(animationId)
	end)
	if not ok or not clip or not clip:IsA("KeyframeSequence") then
		return nil -- CurveAnimation clips store markers differently; handle separately if you use them
	end
	local out: { [string]: { number } } = {}
	for _, kf in (clip :: KeyframeSequence):GetKeyframes() do
		local keyframe = kf :: Keyframe
		for _, m in keyframe:GetMarkers() do
			local marker = m :: KeyframeMarker
			local list = out[marker.Name] or {}
			table.insert(list, keyframe.Time)
			out[marker.Name] = list
		end
	end
	return out
end

return MarkerTimes
```

The animation asset must be loadable by the experience (owned by you or your group). Cache the results, since each call is a web request. If your clips are `CurveAnimation`s, markers live in a `MarkerCurve`. Verify against the docs for your clip type before you rely on this.

## Speed and hit-stop
- `effectiveHitTime = hitTime / track.Speed`. Store attack-speed modifiers on the server and apply the same divisor there.
- Hit-stop (briefly setting `track:AdjustSpeed(0)` on contact) is **client-only cosmetics**. The server does not pause its timers, so keep hit-stop to the tier ladder (0–40 ms light, 60–150 ms heavy, 150 ms+ finishers) and let the client catch up ([[Hit-Stop and Impact Frames]]).

## Common mistakes
- Server code waiting on `GetMarkerReachedSignal` for a track the client played.
- Hard-coding `task.wait(0.42)` copied from the editor timeline with no test (ArTheDev's tutorial notes times by hand).
- Ignoring playback speed.
- Using deprecated `KeyframeReached` instead of `GetMarkerReachedSignal`.
- Long hit-stop on the attacker making the server hit land "before" the visual.

## Checklist
- [ ] Named markers in every attack clip.
- [ ] Marker times extracted to or verified against `MoveData`.
- [ ] Server uses timers with latency lead; client uses markers for feel.
- [ ] Speed modifiers applied on both sides.
- [ ] Test fails when an animation is re-timed.

## Sources
- [Roblox docs: AnimationTrack:GetMarkerReachedSignal](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack#GetMarkerReachedSignal)
- [Roblox docs: AnimationClipProvider:GetAnimationClipAsync](https://create.roblox.com/docs/reference/engine/classes/AnimationClipProvider#GetAnimationClipAsync)
- [Roblox docs: Keyframe:GetMarkers](https://create.roblox.com/docs/reference/engine/classes/Keyframe#GetMarkers)
- [DevForum: GetMarkerReachedSignal stops firing in servers](https://devforum.roblox.com/t/getmarkerreachedsignal-event-stops-firing-at-random-in-servers/2391459)
- [DevForum: Optimal way to handle animations that use GetMarkerReachedSignal to trigger remotes](https://devforum.roblox.com/t/what-is-the-optimal-way-to-handle-animations-that-use-getmarkerreachedsignal-to-trigger-remotes/607956)
- [DevForum: AnimationTrack replication issues](https://devforum.roblox.com/t/animationtrack-replication-issues/2028118)
- LihFolk V2: Hitboxes and Hit Detection (marker = data test), Ability Kits Architecture (`t = marker - 0.06`)

Related: [[Combat Animation Timing]] · [[M1 Combo System]] · [[Combat Systems MOC]]

---
tags: [combat-animation, roblox, markers, animation-events, hitbox, vfx, sfx]
source_confidence: high (marker API from Roblox docs); medium (naming and server timing patterns from community and the LihFolk reference project)
updated: 2026-11-05
---
# Markers for Hitboxes and VFX

> [!tldr]
> - Animation events (`KeyframeMarker`s, added in the editor's event track) fire through `AnimationTrack:GetMarkerReachedSignal(name)`, and pass the marker's **value** string to the handler (Roblox docs).
> - Use markers to let **animators own timing**: `HitStart` / `HitEnd`, `CancelOpen`, `TrailStart` / `TrailEnd`, `VFX`, `SFX`, `Step`, `IFrameStart` / `IFrameEnd`.
> - **Client markers drive feel** (VFX, sounds, local hitbox prediction, camera). **The server decides damage** from move data (frame times exported from the same markers), never from a remote's claim that a marker fired.
> - Connect marker handlers **before** `Play()`, disconnect them on `Stopped`, and listen on **one** copy of a move (full-body or upper-body) to avoid double fires.
> - Speed changes move markers in real time: at `AdjustSpeed(1.25)`, a hit at 0.30 s clip time arrives 0.24 s after play.

Revised 2026-11-05: one vocabulary decided (inconsistencies 3, 7, 8 and 9 in [[Styl Weapon Recipe Book]]). **Hit markers use the data's names**: `Hit` on single-hit moves, `Hit1` / `Hit2` … on multi-hit moves (= `hits[i].marker` in the move row, [[Weapon Movesets - Full Data]]), and the **Value is always the hit index** (`"1"`, `"2"`). A launcher is a hit like any other: its marker is the data name (`Hit` on the fist uppercut, `Hit2` on the spear crit's launch), so the old `Launch` marker is retired. Trails use only `TrailStart` / `TrailEnd` (Value `Blade` / `BladeL`). Marker vs data time is matched within ±1 frame (rule below).

Revised 2026-11-05: marker-name mapping documented: `Hit` = `HitStart` (the name [[Move Data Schema]] and the MoveDef `hits` use, so prefer `Hit` in new clips), `HitEnd` is shared, and `CanChain` = `CancelOpen` for the next M1. Pick one set per project; validators should accept either spelling until clips are migrated.

## A marker vocabulary (rule of thumb, adapt to your project)

| Marker | Value example | Consumer |
|---|---|---|
| `Hit` (alias `HitStart`; the name in [[Move Data Schema]], the move rows and the Styl notes) | `"1"` (hit index, always) | Client hitbox prediction on, swing VFX and SFX; the server uses the row's `at` |
| `Hit1`, `Hit2` … | `"1"`, `"2"` (hit index) | Multi-hit moves, one name per hit, exactly the row's `hits[i].marker` (spear crit: `Hit1` thrust, `Hit2` launching sweep). Launchers use these too; there is no `Launch` marker |
| `HitEnd` | `"1"` (hit index) | Hitbox off |
| `CancelOpen` (the Styl notes use `CanChain` for the M1-link case) | `"dash,block,m1"` | Combo controller opens the cancel window |
| `TrailStart` / `TrailEnd` | `"Blade"` (`"BladeL"` for an off-hand blade) | Enables and disables a Trail. The only trail names; `TrailOn` / `TrailOff` in older notes were renamed |
| `VFX` | `"SlashArc"` | Spawns a named effect at the right frame |
| `SFX` | `"Whoosh"` | Swing sound a few frames **before** contact; impact sound on confirmed hit |
| `Step` | `"L"` / `"R"` | Footstep dust, small camera bob |
| `IFrameStart` / `IFrameEnd` | none | Dodge invulnerability window (server uses data) |
| `Travel` | `"12"` (studs) | Root travel start (see [[Root Motion vs Velocity in Roblox]]) |

Multi-hit moves: the docs note every marker with a given name fires the signal, so one name repeated would work, but your project names each hit after the data (`Hit1`, `Hit2`) so the marker audit can match by name, and the value still carries the hit index.

## Placement rules

- **`HitStart` on the first active frame**, the one where the fist or blade is at the target with the body committed (see [[Anticipation Contact Follow-through]]). `HitEnd` 2 to 6 f later.
- **Whoosh SFX 2 to 4 f before contact** so the sound peaks with the strike. Impact sound and hit-stop play only on a **confirmed** hit, not from the marker.
- **Trails** from 1 to 2 f before the strike starts to 1 to 2 f after contact. Never on the wind-up.
- **CancelOpen** a few frames into follow-through. Designers tune feel by moving one marker, not by editing code.

## Server timing pattern

**Marker time vs data time (rule, decided 2026-11-05).** Move data `at` values stay in seconds as authored (0.18, 0.22, 0.47 s) and are the server's truth; they are **not** snapped to the 1/60 s grid. Place each clip marker on the **first 60 fps frame at or after `at`** (frame = ceil(at × 60), the hit frame every recipe uses), so the marker is 0 to 1 frame after the data time (sword `Hit` on f14 = 0.233 s for `at = 0.22`). Every check matches markers to data **within ±1 frame**: |marker time / `anim.speed` − `at`| ≤ 1/60 s. A bigger difference is a re-time: change the data row first, then move the marker to the new frame. The server never waits for a marker, so the up-to-one-frame offset only delays client VFX by ≤ 16.7 ms.


- The move row's `at` is authored first; the clip follows it within ±1 frame (rule above). If a clip is retimed, change the row and re-check.
- The server runs the move on its own clock from the validated input. The LihFolk reference project applied hits at the **marker time minus about 0.06 s** to offset latency (measured, one project). The server never needed to load the clip.
- Validate on the server: range, facing, state (not stunned), cooldown, and hit count. See [[Hitbox Design]].

## Client snippet (real API; adapt and test)

```lua
--!strict
local function playMove(animator: Animator, anim: Animation, onMarker: (string, string) -> ()): AnimationTrack
	local track = animator:LoadAnimation(anim) -- cache per clip in production
	track.Priority = Enum.AnimationPriority.Action
	local conns = {}
	for _, name in { "Hit", "Hit1", "Hit2", "HitEnd", "CanChain", "TrailStart", "TrailEnd", "VFX", "SFX" } do
		table.insert(conns, track:GetMarkerReachedSignal(name):Connect(function(value: string)
			onMarker(name, value)
		end))
	end
	track.Stopped:Once(function()
		for _, c in conns do c:Disconnect() end
	end)
	track:Play(0.04) -- short fade for combat
	return track
end
```

## Pitfalls

- **Markers near frame 0** can be missed if you connect after `Play()`.
- **Fades don't delay markers.** They fire on track time, even while the track is still fading in.
- **Hit-stop shifts later markers:** if you freeze the track with `AdjustSpeed(0)`, client markers arrive later while server timing doesn't. Use catch-up hit-stop or accept the drift (see [[Hit-Stop and Impact Frames]]).
- **Reverted or re-uploaded clips** may lose events. A DevForum report describes markers that stopped firing after a place revert. Re-check markers after re-publishing.
- **Duplicate full-body and upper-body copies** fire every marker twice.

## Common mistakes

- Damage dealt when a client says "HitStart fired". This is exploitable.
- Hard-coded `task.wait(0.3)` timings that drift from the clip after every retime.
- Impact VFX on the marker instead of on a confirmed hit, so whiffs spark.
- Trail markers missing on mirrored or duplicated links.

## Checklist

- [ ] Marker vocabulary agreed and documented
- [ ] Every attack has `Hit` (or the row's `Hit1` / `Hit2`, Value = hit index) / `HitEnd` / `CanChain`; weapons have `TrailStart` / `TrailEnd`
- [ ] Markers on ceil(at × 60); audit matches data within ±1 frame; data changed first on a retime
- [ ] Handlers connected before Play, disconnected on Stopped
- [ ] Impact effects only on confirmed hits
- [ ] Speed changes divide timing data

## Related
[[Combat Animation MOC]] · [[Hitbox Design]] · [[Hit-Stop and Impact Frames]] · [[Anime Impact VFX Anatomy]] · [[Combat Animation Timing]] · [[Animation Priorities Blending and Layering in Roblox]]

## Sources
- Roblox Creator Docs, Animation events: https://create.roblox.com/docs/animation/events
- Roblox Creator Docs, KeyframeMarker: https://create.roblox.com/docs/reference/engine/classes/KeyframeMarker
- DevForum, "AnimationTrack:GetMarkerReachedSignal() not triggering": https://devforum.roblox.com/t/animationtrackgetmarkerreachedsignal-not-triggering/3949239
- DevForum, "Revamped Animation Events": https://devforum.roblox.com/t/revamped-animation-events/226761
- LihFolk Vault V2: "Combat Animation Craft" (marker − 0.06 s server timing, double-fire pitfall, speed scaling)

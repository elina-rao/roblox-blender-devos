---
tags: [combat, animation, markers, timing, server-authority, animationclipprovider, keyframesequence, curveanimation]
source_confidence: medium (API facts from the creator-docs reference YAML, checked 5 Nov 2026; marker reliability from DevForum reports 2023-2025 with no official resolution; sketch untested)
updated: 2026-11-05
---
# Server-side Animation Markers and Clip Timing

> [!tldr]
> - **Does `GetMarkerReachedSignal` fire reliably on the server today? Not reliably enough for hit timing.** The docs say nothing about server behaviour. DevForum reports run through **October 2025**: markers fire **late on the first play** of a server-loaded track, sometimes **stop firing on long-running servers** (staff merged a fix for a related issue in Aug 2023, still unconfirmed as of the last reply in Mar 2024), and some server-started tracks never fired at all. Reports about tracks the **client** started say the server can't rely on their markers either. [Community]
> - **Can marker times be read at runtime? Yes.** `AnimationClipProvider:GetAnimationClipAsync(assetId)` has no security restriction, yields (web call, wrap it in `pcall`) and returns the clip as a `KeyframeSequence` **or** a `CurveAnimation`. KeyframeSequence: `Keyframe:GetMarkers()` → `KeyframeMarker`s, time = `Keyframe.Time`. CurveAnimation: `MarkerCurve:GetMarkers()` returns tables of time and value. [Docs]
> - `KeyframeSequenceProvider` is **deprecated** and can't return `CurveAnimation`s. Its `GetKeyframeSequenceAsync` still exists. Use `AnimationClipProvider`. [Docs]
> - **Recommendation:** extract marker times **at build time** into `MoveData`. At server start, fetch the clips once to **verify** that data (warn on mismatch, keep the data as the source of truth). Server hit timing = data timer with latency lead ([[Hit Timing - Markers vs Timers]]).

Revised 2026-11-05: the vault's marker rule: data `at` stays in raw seconds; markers sit on ceil(at × 60); audits accept ±1 frame. Multi-hit moves use the row's names (`Hit1`, `Hit2`), Value = hit index ([[Markers for Hitboxes and VFX]]; inconsistency 7 in [[Styl Weapon Recipe Book]]).
Revised 2026-11-05: `MarkerAudit.verify` now iterates each move's `hits` list and checks every `hits[i].marker` (not just `Hit`) within ±1 frame, with `TOLERANCE = 1/60 + 1e-6` as in [[Validating Move Data at Startup]], dividing by `anim.speed`; it also flags missing and surplus markers. Still an UNTESTED sketch.

Labels: **[Docs]** creator-docs reference · **[Community]** DevForum · **[LihFolk]** · **[Unverified]**.

## 1. Server markers: the evidence

| Report | Date | Status | Source |
|---|---|---|---|
| Marker fires at the **end** of the clip on the **first** server play; later plays are on time; same code fine on the client | Oct 2025 | Workaround suggested: load and `Play()`/`Stop()` a warm-up track first; not confirmed | DevForum "Animation Marker issue" |
| Server-started track's markers never fired, even after re-uploading under a new id | Aug 2024 | Unresolved (last advice: check marker names) | DevForum |
| Some markers stop firing after a server has been up for hours | 2023-Mar 2024 | Staff: fix merged for a related issue, "still monitoring"; users still reporting in 2024 | DevForum |
| Very fast clips or tightly spaced markers suspected to skip | 2024 | Speculation | Same thread |
| Server can't hook markers usefully on tracks the client played; recommended pattern is client marker → remote | 2020-2022 | Community consensus | DevForum threads |

What the docs **do** say: `GetMarkerReachedSignal(name)` fires when the named `KeyframeMarker` is reached (name of the marker, not the keyframe). Markers in a `CurveAnimation`'s `MarkerCurve` fire through the same signal. Nothing about server vs client reliability. Unlike several other AnimationTrack members, it isn't marked for simulation access (so it can't be used inside the server authority model's simulation functions). **[Docs]**

How markers fire (LihFolk, reference re-implementation that matched 319/319 events): on the first Animator step whose interval contains the marker time, so up to a frame late at 60 Hz and later on throttled rigs; all skipped markers fire together on a big step; setting `TimePosition` skips markers in the jumped span; nothing fires before the clip has loaded (`Length == 0`). **[LihFolk]**

**Conclusion.** Even if server markers worked perfectly, the server's copy of a player's animation runs on the server's clock, roughly a one-way trip behind the attacker. Data timers are deterministic, cancellable and testable. Use markers **on clients** for feel, and data **on the server** for outcomes.

### Where server markers are still OK
- **Server-owned NPCs** whose tracks the server plays: fine for cosmetic cues, with warm-up on load. Even here, schedule *damage* from data so an NPC never "forgets" to hit.
- **Debug cross-checks:** connect server markers in a dev build and log the difference between marker time and data time.

## 2. Reading marker times from the clip

| API | Returns | Notes | Source |
|---|---|---|---|
| `AnimationClipProvider:GetAnimationClipAsync(assetId)` | `AnimationClip` (`KeyframeSequence` or `CurveAnimation`) | Yields until loaded from the website; wrap in `pcall`; security None | [Docs] |
| `AnimationClipProvider:GetClipEvaluatorAsync(assetId)` | `ClipEvaluator` | Samples **poses** at any time without an Animator. Documented for poses, not markers | [Docs] |
| `KeyframeSequenceProvider:GetKeyframeSequenceAsync(assetId)` | `KeyframeSequence` | Service deprecated; no CurveAnimation support | [Docs] |
| `KeyframeSequence:GetKeyframes()` → `Keyframe:GetMarkers()` | `KeyframeMarker`s | Marker time is the parent `Keyframe.Time` (seconds) | [Docs] |
| `MarkerCurve:GetMarkers()` | Array of tables with time and value | Strings up to 64 printable chars. Which name you match on (the `MarkerCurve` instance's name or the value) depends on how the editor wrote the clip. Inspect one clip first | [Docs] + **[Unverified]** |
| `Register...` methods (both services) | Temporary ids | **Studio only**; never use for live clips | [LihFolk] |

Practical constraints:
- The animation asset must be **loadable by the experience** (owned by the experience owner or its group). **[LihFolk]**
- Each call is a web request: cache by asset id, retry with back-off, and **never block combat on it**.
- Times are at speed 1. Server hit time = `markerTime / speed - latencyLead`.

## 3. Strict Luau sketch: verify MoveData against clips at server start (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/MarkerAudit.luau  (UNTESTED sketch, not run in Studio)
local AnimationClipProvider = game:GetService("AnimationClipProvider")

export type MarkerTable = { [string]: { number } } -- name -> sorted times (s, speed 1)

local cache: { [string]: MarkerTable } = {}

local function add(out: MarkerTable, name: string, t: number)
	local list = out[name]
	if not list then
		list = {}
		out[name] = list
	end
	table.insert(list, t)
end

local function fromKeyframeSequence(ks: KeyframeSequence, out: MarkerTable)
	for _, child in ks:GetKeyframes() do
		local kf = child :: Keyframe
		for _, m in kf:GetMarkers() do
			add(out, (m :: KeyframeMarker).Name, kf.Time)
		end
	end
end

local function fromCurveAnimation(ca: CurveAnimation, out: MarkerTable)
	for _, d in ca:GetDescendants() do
		if d:IsA("MarkerCurve") then
			for _, entry in d:GetMarkers() do
				-- Docs: tables containing time and value. Field names assumed; inspect a real clip.
				local e = entry :: { [string]: any }
				local t = e.Time or e.time
				local v = e.Value or e.value
				if typeof(t) == "number" then
					add(out, if typeof(v) == "string" and v ~= "" then v else d.Name, t)
				end
			end
		end
	end
end

local MarkerAudit = {}

function MarkerAudit.read(assetId: string): MarkerTable?
	local hit = cache[assetId]
	if hit then return hit end
	for attempt = 1, 3 do
		local ok, clip = pcall(function()
			return AnimationClipProvider:GetAnimationClipAsync(assetId)
		end)
		if ok and clip then
			local out: MarkerTable = {}
			if clip:IsA("KeyframeSequence") then
				fromKeyframeSequence(clip, out)
			elseif clip:IsA("CurveAnimation") then
				fromCurveAnimation(clip, out)
			end
			for _, list in out do table.sort(list) end
			cache[assetId] = out
			return out
		end
		task.wait(2 ^ attempt)
	end
	return nil
end

-- ±1 frame at 60 fps plus float slack (Validating Move Data at Startup): data `at` is raw seconds,
-- the marker sits on ceil(at * 60), so a correct clip is 0 to 1 frame late.
MarkerAudit.TOLERANCE = 1 / 60 + 1e-6

export type AuditHit = { marker: string, at: number } -- the fields of a MoveDef hit row the audit reads
export type AuditMove = { animId: string, speed: number?, hits: { AuditHit } }

-- Checks every hits[i] against the clip marker named hits[i].marker (`Hit`, or `Hit1`, `Hit2` ...).
-- If a name repeats in the data, the k-th row with that name is matched to the k-th marker of that name.
-- Warn-only: MoveData stays authoritative whatever this reports.
function MarkerAudit.verify(moves: { [string]: AuditMove }, tolerance: number?)
	local tol = tolerance or MarkerAudit.TOLERANCE
	for moveId, move in moves do
		task.spawn(function()
			local markers = MarkerAudit.read(move.animId)
			if not markers then
				warn(`[MarkerAudit] {moveId}: clip not loadable (permissions or web error)`)
				return
			end
			local speed = move.speed or 1
			local used: { [string]: number } = {} -- marker name -> rows matched so far
			for i, hit in move.hits do
				local k = (used[hit.marker] or 0) + 1
				used[hit.marker] = k
				local times = markers[hit.marker]
				if not times then
					warn(`[MarkerAudit] {moveId}: hit {i} expects marker "{hit.marker}", clip has none`)
				elseif not times[k] then
					warn(`[MarkerAudit] {moveId}: hit {i} is "{hit.marker}" #{k}, clip has only {#times}`)
				else
					local markerAt = times[k] / speed -- clip time at speed 1 -> data time
					if math.abs(markerAt - hit.at) > tol then
						warn(`[MarkerAudit] {moveId}: hit {i} "{hit.marker}" marker {markerAt}s vs data {hit.at}s`)
					end
				end
			end
			for name, times in markers do
				local k = used[name]
				if k and #times > k then
					warn(`[MarkerAudit] {moveId}: clip has {#times} "{name}" markers, data uses {k}`)
				end
			end
		end)
	end
end

return MarkerAudit
```

Multi-hit moves: this vault names each hit after the data row (`Hit1`, `Hit2`, = `hits[i].marker`), so `verify` walks the move's `hits` list and matches each row to the marker of the same name, as `MoveBootChecks` does in [[Validating Move Data at Startup]]. Single-hit moves (`Hit`) go through the same loop. Build the input from `MoveDef`s as `{ animId = def.anim.id, speed = def.anim.speed, hits = def.hits }` (if the type checker rejects `{ HitEvent }` as `{ AuditHit }` because array types are invariant, copy the two fields per row instead of casting). The default tolerance is `TOLERANCE = 1/60 + 1e-6` (±1 frame): `at` is raw seconds and the marker sits on the first frame at or after it. Extra markers of a name the data uses are reported too (a stray `Hit2` copy, say). Keep the data authoritative even when the audit passes. A transient web failure must not change live hit timing.

## Common mistakes
- Server damage waiting on `GetMarkerReachedSignal`, especially for a track the client played.
- Using `KeyframeSequenceProvider` in new code, or `Register...` ids for live clips.
- Assuming every clip is a `KeyframeSequence`: newer editor exports can be `CurveAnimation`s.
- Calling `GetAnimationClipAsync` per swing instead of once per asset.
- Forgetting the speed divisor, or applying it on the client only.
- No warm-up on server-loaded NPC tracks, so the first attack's cue fires late.

## Checklist
- [ ] Server hit times come from `MoveData`, not server markers.
- [ ] Build step or server-start audit compares every `hits[i].marker` to `MoveData` (±1 frame) and warns on mismatch.
- [ ] Clip type handled: `KeyframeSequence` and `CurveAnimation`.
- [ ] Results cached; web failures don't affect combat.
- [ ] NPC tracks warmed up (load, play, stop) at spawn if server markers drive cosmetics.
- [ ] Studio test queued: does the server see markers for client-started tracks today?

## Sources
- Roblox docs (creator-docs reference YAML, checked 5 Nov 2026): [AnimationTrack:GetMarkerReachedSignal](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack#GetMarkerReachedSignal) · [AnimationClipProvider](https://create.roblox.com/docs/reference/engine/classes/AnimationClipProvider) · [KeyframeSequenceProvider (deprecated)](https://create.roblox.com/docs/reference/engine/classes/KeyframeSequenceProvider) · [MarkerCurve](https://create.roblox.com/docs/reference/engine/classes/MarkerCurve) · [Keyframe](https://create.roblox.com/docs/reference/engine/classes/Keyframe) · [Animation events guide](https://create.roblox.com/docs/animation/events)
- DevForum: [Animation Marker issue (Oct 2025)](https://devforum.roblox.com/t/animation-marker-issue/4021497) · [GetMarkerReachedSignal doesn't work on server started animation (Aug 2024)](https://devforum.roblox.com/t/getmarkerreachedsignal-doesnt-work-on-server-started-animation/3137565) · [GetMarkerReachedSignal stops firing at random in servers (2023-24)](https://devforum.roblox.com/t/getmarkerreachedsignal-event-stops-firing-at-random-in-servers/2391459) · [Optimal way to handle marker-driven remotes](https://devforum.roblox.com/t/what-is-the-optimal-way-to-handle-animations-that-use-getmarkerreachedsignal-to-trigger-remotes/607956)
- LihFolk Vault V2: Markers and Events; KeyframeSequence Keyframe and Pose Reference; CurveAnimation and Curve Channels; Replication and Ownership

Related: [[Hit Timing - Markers vs Timers]] · [[Markers for Hitboxes and VFX]] · [[Combat Animation Timing]] · [[Combat Systems MOC]]

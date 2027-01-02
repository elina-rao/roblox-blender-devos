---
tags: [combat-animation, stance, transition, idle, r6, silhouette, animation-priority, clip-list]
source_confidence: medium (AnimationTrack behaviour from the Roblox docs as summarised in the LihFolk vault, including a measured 0.3 s end fade; stance silhouettes from the For Honor, Nioh and Ghost of Tsushima wikis; pose angles and clip counts are rule of thumb; the client sketch is UNTESTED)
updated: 2026-11-05
---
# Animating Stances and Transitions on R6

> [!tldr]
> - Each stance needs **one idle loop, one entry transition, a carry pose, and its own heavy/crit clips**. M1s can stay shared if the stance's idle starts and ends near the shared M1 poses ([[Combat Idle and Stances]]).
> - Make stances differ by **weapon height and torso drop**, the two things that read from behind at distance on R6. Nioh's names say it: high, mid, low. A stance that differs only in wrist angle is invisible.
> - **Transitions through a hub:** with N stances, direct A→B clips cost N×(N−1) (6 for 3 stances). Going through the default stance costs 2×(N−1) (4 for 3). Use direct clips only for the switch players do most.
> - Transition length **0.2–0.3 s (12–18 f)**. It doubles as the gameplay tell, so it must be a real pose change, not a fade. Same-priority crossfade **0.1 s** into the new idle.
> - Priorities: stance idle at **Idle**, transitions and stance attacks at **Action**, transformation entries (shikai, awakening) at **Action4** ([[Animation Priorities Blending and Layering in Roblox]]). Track fades are **linear**: ease belongs in the clip.
> - Every attack clip's **first and last frame match the stance it starts and ends in**. Flow stances (Absolver-style enders) need the ender's last frame to equal the *new* stance's idle.

Labels: **[Docs]** Roblox docs via LihFolk · **[Measured]** LihFolk production notes · **[Wiki]** game wikis · **[Rule of thumb]** · **[Untested]**.

## 1. Clip list per weapon

| Clip | Per | Priority | Length (rule of thumb) | Notes |
|---|---|---|---|---|
| Stance idle loop | stance | Idle | 60–120 f | Low amplitude; same rules as the base idle |
| Enter transition (hub → stance) | stance | Action | 12–18 f | The tell. Ends exactly on the stance idle's frame 1 |
| Exit transition (stance → hub) | stance | Action | 10–15 f | Can be the entry reversed with tweaks. Don't just `AdjustSpeed(-1)`: markers fire in reverse too |
| Carry pose (one arm) | stance | Action | 1 f held | Equals the stance's M1 end pose |
| Heavy chain / held heavy | stance | Action | per move | Ghost's model: only heavies change |
| Critical / weapon art | stance | Action or Action4 | per move | Action4 only for cinematic crits |
| Walk / strafe upper body | optional per stance | Movement | shared legs | Usually the stance idle's upper body over shared legs is enough |
| Interrupted switch | weapon | Action2 | 6–10 f | Snaps back to the old stance when hit mid-switch |

With 3 stances: 3 idles, 4 hub transitions, 3 carry poses, plus heavies and crits. That's about 10 clips before attacks, per weapon. This is why [[Stance Systems Design]] caps stances at three and changes only heavies and crits.

## 2. Making stances read on R6

R6 has six rigid parts, so a stance must change the big shapes.

| Lever | High stance | Mid stance | Low stance | Why |
|---|---|---|---|---|
| Weapon tip height | Above the head (Nioh high / jodan) | Chest, pointed at the target | Near the ground, trailing | The weapon is the biggest silhouette change on R6 |
| Torso drop | 0.1–0.2 studs | 0.2–0.4 | 0.4–0.6 | Reads from behind |
| Torso pitch | 0–5° back (weight back, loaded) | 5–10° forward | 10–20° forward | Pitch sells "loaded" vs "coiled" |
| Torso yaw | 15–25° | 25–40° | 30–45° | Lead shoulder |
| Arms | Both high, elbows out (shoulder translation) | Hands together at chest | Weapon arm low and back, off arm forward | Change the arm *triangle*, not the wrist |

Angles are rule of thumb, tuned with the black-silhouette test from back, side and front ([[Posing and Silhouette on R6]]). If two stances look the same as silhouettes, add a weapon tint per stance rather than more pose. For Honor does this: its augmented stances make the weapon glow a wispy magenta [Wiki].

LihFolk's charge-stance pose targets are a good reference for a "coiled" stance: hips about 41% lower than standing, torso twist under 8°, head up, lean around 40°. A low, still, head-up pose reads as "about to explode", while a twisting or bobbing one reads as idle [Measured, LihFolk].

## 3. Transitions

**Hub vs direct:**

| Stances | Direct pairs N×(N−1) | Through the hub 2×(N−1) |
|---|---|---|
| 2 (Deepwoken 1H/2H) | 2 | 2 |
| 3 (Nioh high/mid/low) | 6 | 4 |
| 4 (Absolver, Ghost) | 12 | 6 |

Through the hub, a high→low switch plays exit-high then enter-low (about 0.45 s). That's fine for a deliberate switch. Players who chain switches mid-combo get **ender clips** instead (an M1 finisher that ends in the new stance), which costs no transition clips at all.

**Anatomy of an enter transition (16 f example):**
1. f1–3: a small anticipation in the *opposite* direction (the weapon dips before rising to high).
2. f4–11: the main move. The weapon travels on an arc, the torso drops or rises, and the off arm leads.
3. f12–14: overshoot by 3–5° and settle.
4. f15–16: exactly the new idle's first frame, so the idle loop takes over with no pop.

**Fades:** Roblox track fades are linear in weight, with no ease [Docs]. A non-looped track that ends holds its last pose while it fades out over about **0.3 s**, whatever fade you passed to `Play` [Measured, LihFolk]. So:
- The transition's last frame must equal the new idle's first frame. Then the 0.3 s fade-out blends identical poses.
- Start the new idle **before** the transition ends (on a `Settle` marker) so it is already at full weight underneath.
- For the gameplay tell, the transition must be visible to other clients. Play it on the owner's Animator, which replicates track state ([[Animation Priorities Blending and Layering in Roblox]]).

**Interrupted switch:** when the server keeps the old stance because the player was hit, stop the transition with a short fade (0.05 s) under the hit reaction and resume the **old** stance idle. Don't leave the new idle playing under the flinch, or the pose after the flinch lies about the stance.

## 4. Attack clips and stance flow

- **Start and end poses:** each attack starts from its stance's idle and ends on its stance's carry pose. LihFolk's QA rule for any action clip: last frame within **75°** of the idle on every arm joint, first frame within **90°** [Measured, LihFolk].
- **Enders that change stance** (Absolver-style flow): the last frame equals the *new* stance's idle, and the client swaps the idle track on the ender's `End` marker. The server commits the stance at the same moment ([[Stance Systems Design]]).
- **Shared M1s across stances:** possible only if every stance idle is within the 75/90° rule of the shared M1 start/end poses. If high stance holds the sword above the head, it can't share a chest-level M1 start. Either make high stance's M1s their own clips or give it a 4–6 f "lower guard" lead-in.
- **Stance heavies telegraph from the stance.** A high-stance overhead already starts high, so its windup can be shorter visually. Its readable windup must still meet the floor ([[Heavy and Critical Attacks]]). Add a coil hold rather than relying on the stance pose as the tell.

## 5. Transformations (shikai, awakening)

A transformation is a stance with a cinematic entry:
- Entry clip at **Action4**, 0.8–1.5 s, with i-frames or protection from the meter rules ([[Ultimate and Awakening Meters]]). Use stepped holds ([[Anime Holds and Limited Animation on R6]]).
- The weapon model may swap (Type Soul shikai weapons have their own M1s and crit). Swap it on a marker at a frame where the weapon is hidden by motion blur, a flash or the body, then fit the carry pose to the *new* weapon ([[Weapon Rigging on R6]]).
- Exit (timer end): a short Action clip (0.3–0.5 s) back to the base stance, with a clear visual drop (aura off), so the opponent knows the threat ended.

## 6. Client stance animator (strict Luau, UNTESTED)

Plays the idle and transition for a stance whenever the server-owned `Stance` attribute changes. Runs for every character on every client, so other players' stances are drawn the same way.

```lua
--!strict
-- StarterPlayerScripts/Combat/StanceAnimator.luau  (UNTESTED sketch, not run in Studio)
-- tracks are preloaded AnimationTracks from the client anim registry, keyed by hook id.
type StanceTracks = { idle: AnimationTrack, enter: AnimationTrack }

local StanceAnimator = {}

function StanceAnimator.bind(character: Model, tracksFor: (stanceId: string) -> StanceTracks?): RBXScriptConnection
	local currentIdle: AnimationTrack? = nil
	local shown: string? = nil

	local function apply(stanceId: string)
		if stanceId == shown then return end   -- already predicted locally or already applied
		local t = tracksFor(stanceId)
		if not t then return end
		t.idle.Priority = Enum.AnimationPriority.Idle
		t.idle.Looped = true
		t.enter.Priority = Enum.AnimationPriority.Action
		t.enter.Looped = false

		t.enter:Play(0.05)                         -- the tell; authored to end on the idle's first frame
		t.idle:Play(0.1)                           -- full weight underneath before the transition ends
		if currentIdle and currentIdle ~= t.idle then
			currentIdle:Stop(0.15)
		end
		currentIdle = t.idle
		shown = stanceId
	end

	local initial = character:GetAttribute("Stance")
	if typeof(initial) == "string" then
		apply(initial)
	end
	return character:GetAttributeChangedSignal("Stance"):Connect(function()
		local s = character:GetAttribute("Stance")
		if typeof(s) == "string" then
			apply(s)
		end
	end)
end

return StanceAnimator
```

Notes: `AnimationTrack:Play(fadeTime, weight, speed)` restarts a playing track, and `Stop(fadeTime)` fades the weight to 0 [Docs]. To predict its own switch, the owning client needs `apply` exposed (return it alongside the connection) and calls it at input time; the `shown` guard then skips the restart when the attribute arrives with the same value. If the server rejects the switch, the attribute never changes, so the client must call `apply(oldStance)` itself after a timeout. Disconnect on character removal.

## Common mistakes
- Stances that differ in wrist or elbow angle only. Unreadable on R6 at distance.
- Snapping between stance idles with a fade and no transition clip, so there's no tell.
- Transition last frame not equal to the new idle's first frame, so the 0.3 s end fade drifts visibly.
- Shared M1 clips under a stance whose idle is 90°+ away, so every first swing has a visible spin.
- Leaving the new stance idle playing after a hit cancelled the switch.
- Direct clips for every pair of 4 stances (12 clips) when a hub needs 6.
- Using `AdjustSpeed(-1)` for exit transitions without checking marker handlers.
- Transformation weapon swap on a visible frame.

## Checklist
- [ ] Per stance: idle, enter, carry, heavies, crit.
- [ ] Stances differ by weapon height and torso drop; silhouette test passed from behind.
- [ ] Transitions 12–18 f, last frame = new idle frame 1.
- [ ] Priorities: idle at Idle, transitions and attacks at Action, transformation entry at Action4.
- [ ] Attack start/end poses within 90/75° of their stance idle.
- [ ] Interrupted-switch clip returns to the old stance.
- [ ] Stance animator driven by the server attribute on every client.

## Sources
- LihFolk Vault V2: AnimationTrack Reference (Play/Stop/AdjustWeight signatures, linear fades, ~0.3 s end fade measured, Stopped vs Ended, 75°/90° first/last frame QA rule); Stance and Charge Moves (coiled pose targets, preload stance clips); Playback, Priorities and Blending
- Roblox docs, AnimationTrack: https://create.roblox.com/docs/reference/engine/classes/AnimationTrack
- Roblox docs, Enum.AnimationPriority: https://create.roblox.com/docs/reference/engine/enums/AnimationPriority
- Nioh wiki, Combat (stance changes weapon orientation; high/mid/low): https://nioh.fandom.com/wiki/Combat
- For Honor wiki, Stance (augmented stance magenta glow): https://forhonor.fandom.com/wiki/Stance
- Ghost of Tsushima wiki, Stances (only heavy chains change per stance): https://ghostoftsushima.fandom.com/wiki/Stances
- Type Soul wiki, Weapons (shikai weapons with their own M1s and crit): https://type-soul.fandom.com/wiki/Weapons

Related: [[Combat Idle and Stances]] · [[Posing and Silhouette on R6]] · [[R6 Silhouette and Readability]] · [[Two-handed Grips on R6]] · [[Stance Systems Design]] · [[Weapon Arts and Criticals]] · [[Combat Animation MOC]]

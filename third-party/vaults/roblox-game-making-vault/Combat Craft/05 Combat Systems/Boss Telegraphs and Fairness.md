---
tags: [combat, bosses, npc, telegraph, fairness, readability, audio-cues, glyphs, latency, arena, camera, hitbox, deepwoken, sekiro]
source_confidence: medium (timing minimums measured in one production Roblox game via the LihFolk notes; Birkhead's 1-1.5 s sweet spot from Game Developer; Deepwoken cue facts from the wiki; latency maths uses this vault's network notes; arena formula from LihFolk; rest rule of thumb)
updated: 2026-11-05
---
# Boss Telegraphs and Fairness

> [!tldr]
> - **A telegraph has four layers: pose, hold, sound, mark.** That means a wind-up silhouette, a held anticipation frame, a distinct sound per answer, and an answer-coded **glyph** (Deepwoken) or **kanji** (Sekiro) plus a ground marker that *is* the hit shape. Any one layer can fail (off-screen, VFX clutter, muted audio, a phone screen), so every dangerous move needs at least two.
> - **Timing floor: 0.5 s from tell to hit**, with tracking aim **locked 0.45 s before the hit** and room-wide attacks at about **3 s** [LihFolk, measured]. **Sweet spot 1 to 1.5 s** for big single-target attacks. Past about 2 s players stop reacting and start counting (Birkhead). A phase speed-up shrinks every telegraph, so check `(hit - tele) / speed >= 0.5` per phase.
> - **The player loses about one round trip plus interpolation** before their reaction counts: they see the wind-up late, and their dodge reaches the server late. At 150 ms ping that is about 0.25 s of a 0.5 s telegraph. That's why boss attacks are judged on the **defender-favoured** side: server i-frames with grace, and hit shapes slightly smaller than the visual.
> - **Telegraphs must differ from each other**, not only from idle. Birkhead's crab had two claw attacks with similar raises and similar sounds, and playtesters couldn't tell them apart. One silhouette and one sound family per answer.
> - **Fairness rules:** no damage from outside the target's view without an audio cue and an edge indicator. Hit shapes match the visuals. No tracking after the commit point. One unavoidable hit never kills from full HP. Hazards start after transitions. Boss tells render above player VFX.
> - **Arena and camera are part of the telegraph.** Deepwoken lets you zoom the camera out farther while in a boss's combat tag (wiki). Size ground markers so they can be escaped: `R <= walkSpeed × (warning − 0.25)` or give a dash [LihFolk]. Keep tall props out of camera lanes.

Labels: **[LihFolk]** LihFolk vault, measured in one production game · **[GameDev]** Game Developer article · **[Wiki]** Deepwoken Fandom wiki · **[Fextralife]** Sekiro wiki · **[Docs]** Roblox docs · **[Rule of thumb]** · **[Ours]**.

Related: [[Boss Combat Design]] · [[Boss AI Architecture on Roblox]] · [[Deepwoken Mantra VFX Language]] · [[Deepwoken Combat Audio and UI Cues]] · [[Anticipation Contact Follow-through]] · [[Ping and Parry Fairness]].

## 1. Anatomy of a boss telegraph

| Layer | What it is | Why it can fail | Deepwoken / Sekiro example |
|---|---|---|---|
| **Pose** | Wind-up silhouette, limb and side clearly shown | Huge bosses fill the screen; the camera is behind a wall | Primadon's moves are named by limb: right-foot stomp, left-arm punch [Wiki] |
| **Hold** | An anticipation hold before the release, 50 to 60% of the clip for boss telegraphs ([[Anticipation Contact Follow-through]]) | Phase speed-ups shrink it; delayed variants blur it | Duke rises slowly before Binding Tempest [Wiki] |
| **Sound** | A cue per answer type, mixed above combat noise ([[Combat Mix and Priority]]) | Muted players, other noise, cheats keyed to it | Deepwoken glyphs come with a sharp distinct sound; the Ferryman's moves are "incredibly loud" [Wiki] |
| **Mark** | Answer-coded glyph (shape = answer, colour = element) and/or a ground marker the size of the hit | Off-screen, hidden under the boss model, hidden by VFX | Deepwoken glyphs ([[Deepwoken Mantra VFX Language]]); Sekiro's red "danger" kanji above the player [Fextralife] |

Rules [Ours]:
- **Two layers minimum for anything that isn't parry/block/dodge-any.** Sound plus mark is the most robust pair, because it survives a bad camera angle.
- **The glyph shows the answer, not the danger.** Danger level lives in the size and loudness of the tell. Players learn one glyph language for PvP and PvE ([[Deepwoken Mantra VFX Language]] section 2).
- **Silence is a weak tell.** The wiki says Binding Tempest is told apart from Aero Spear by the *lack* of a sound while Duke rises and a longer cast [Wiki]. That works for veterans and fails for anyone with music up. Give both moves a sound, with different timbres.
- **A "Simple Telegraphs" setting** (glyph off, outline kept) is a good accessibility option, and Deepwoken ships one [Wiki via [[Deepwoken Mantra VFX Language]]].

## 2. Timing

### 2.1 Numbers

| Attack class | Tell to hit | Notes | Source |
|---|---|---|---|
| Any boss attack, minimum | **0.5 s** | Below about 0.35 s only memorisation works | [LihFolk, measured] |
| Gap between string links | **≥ 0.5 s** when the answer changes | Same-answer links can be faster | [LihFolk] |
| Tracking attack aim lock | **≥ 0.45 s before the hit** | After the lock, movement decides the outcome | [LihFolk, measured] |
| Big single-target attack | **1.0 to 1.5 s** | The reaction sweet spot | Birkhead [GameDev] |
| Anything longer than | **about 2 s** | Players count instead of reacting. Fine for room-wide set pieces, bad for duels | Birkhead [GameDev] |
| Room-wide attack | **about 3 s** (kept as authored, not capped) | Time to find the safe spot | [LihFolk, measured] |
| Fast projectile | Marker stays **until the projectile arrives** | Otherwise the warning disappears while the danger is in the air | [LihFolk] |
| Boss i-frames on dash | 0.40 s from dash start, against boss-class blows only | Measured from the dash start, so it's the same at every frame rate | [LihFolk, measured] |

Birkhead's crab example gives frame numbers for a 30 fps-era design: a claw smash with an 80-frame startup and a clicking sound, and a swipe with 60 frames and a chittering sound. They were still confused in play, because the poses and sounds were too alike [GameDev]. **Timing doesn't fix a look-alike.**

### 2.2 The latency budget for reading a boss

A server-owned boss is seen late. Then the player's answer reaches the server late. A worked example at 150 ms round trip [Rule of thumb, built on [[Network Feel and Latency Budgets]]]:

| Step | Cost | Running total |
|---|---|---|
| Server starts the cast; the cast message travels to the client (half RTT) | 75 ms | 75 ms |
| Client buffer or interpolation before the pose shows (undocumented, measure it) | 0 to 100 ms | ~125 ms |
| Human reaction to a visual cue | 200 to 300 ms | ~375 ms |
| Input travels to the server (half RTT) | 75 ms | ~450 ms |

A 0.5 s telegraph leaves about 50 ms of slack at 150 ms ping, and none at 250 ms. Consequences:
- **Design normal attacks at 0.7 to 1.0 s**, and treat 0.5 s as a floor for fast pokes, which players learn and pre-empt.
- **Play the client animation from the server start time, skipping ahead** by the elapsed time ([[Boss AI Architecture on Roblox]]). The release then shows at the right server time; only the first ~0.1 s of the hold is cut.
- **Judge on the defender's side.** Parry and dodge windows for boss hits start at server receive time and get ping-scaled grace ([[Ping and Parry Fairness]], [[One Combat Path for Players and NPCs]] section 4).
- **Don't lead the target with melee aim.** The server already sees the player about half a round trip behind their own view. Extrapolating their velocity on top of that punishes them for latency they can't control.

### 2.3 Speed changes break telegraphs

A telegraph is the clip's `Tele`-to-`Hit` distance divided by playback speed. A phase that raises attack speed by 30% turns a 0.6 s tell into 0.46 s, which fails the 0.5 s floor [LihFolk]. Primadon's Enrage "greatly" raises attack speed at 50% HP [Wiki]. That's fine if every tell started well above the floor.

Validate at load ([[Validating Move Data at Startup]]): for every phase, for every move in its pool, `(firstHit − tele) / (anim.speed × phase.speed) >= 0.5` and `firstHit − lock >= 0.45`. Fail the build, don't warn.

## 3. Distinct tells per answer

| Answer | Silhouette family [Ours] | Sound family [Ours] | Glyph |
|---|---|---|---|
| Any (parry, block, dodge) | Normal weapon wind-up | Normal swing whoosh | None |
| Parry or dodge (guard break) | Overhead or two-handed heavy, weapon flash | Low metallic charge | Guardbreak circle, element colour |
| Block or dodge (high posture, no parry) | Grab-like reach, body lunges | Rumble | High-posture glyph |
| Dodge only | Full-body commit, ground crack | Sharp rising whine | Dodge glyph |
| Jump | Low sweep, ground ripple | Low swoosh | Jump glyph |
| Crouch | High horizontal line | High whistle | Duck glyph |
| Don't attack (counter stance) | Glowing guard pose, held | A hum while it's active | Outline only; the boss laughs on a successful counter (Duke [Wiki]) |
| Avoid area | Boss rises or roars | A long build-up | Ground fill with safe zones |

- **One element of the tell is unique per answer.** Two moves with different answers must differ in at least two of pose, sound and glyph.
- **Variants keep their family.** Primadon's swat (the kick variant used when the target is above its waist) is listed as an incredibly hard-to-react punch [Wiki]. A variant that stays in the dodge family but has its own fast tell is fair only if it targets an exploit spot. Never use it on players who are just standing on a slope.

## 4. Fairness rules

| # | Rule | Why | How |
|---|---|---|---|
| 1 | **No unseen damage.** An attack from outside the target's view must have a sound and an edge indicator for the whole tell | Off-screen deaths feel random | The client checks `Camera:WorldToViewportPoint(origin)` (it returns the viewport point and an on-screen flag [Docs]) when it receives a cast; if the origin is off-screen, it draws a screen-edge arrow coloured by answer |
| 2 | **Hit shapes match the visuals** | "It didn't touch me" is the most common boss complaint | The ground marker and the server query read the same `shape` from [[Move Data Schema]]. Active time equals the visible swing. Hitbox ≤ visual (a grace margin of about 0.5 to 1 stud [Rule of thumb]) |
| 3 | **Commit before the hit** | Tracking to the end can't be dodged by moving | Aim lock ≥ 0.45 s before the hit; turning stops at the lock (section 2.1) |
| 4 | **One unavoidable hit never kills from full HP** | Deaths must be the player's mistake | Damage simulation per pattern-bag cycle [LihFolk] |
| 5 | **Hazards start after the transition** | A hazard during a clip the player is watching is a cheap hit | Phase clips are untouchable; hazards wait for their end [LihFolk] |
| 6 | **Boss tells render above player VFX** | In groups, player mantras bury the boss's wind-up | Lower the opacity of other players' VFX within N studs of the boss; give the boss telegraph its own layer ([[Combining Status Effects Without Clutter]], [[VFX Performance Budgets]]) |
| 7 | **The boss's own VFX never hide its animation** | The wiki notes a Shadowcast-attuned Enforcer's black particles can half-hide its animations [Wiki] | Keep boss aura VFX off the weapon arm during tells; test each element skin |
| 8 | **Same ruleset for everyone in the arena** | A group of strangers must read the fight without voice | Per-player markers: show the glyph to the targeted player, and a smaller version to others ([[Multiplayer Boss Scaling and Aggro]]) |
| 9 | **Instant-death rules are announced** | Deepwoken: the Ferryman kills outright at 0 HP, and nearly all of Chaser's moves execute [Wiki] | If you copy this, show it in the boss's intro or HP bar skin. A hidden rule reads as a bug |
| 10 | **No camera shake over a tell** | Shake hides the pose | Shake only on the hit, never during the wind-up ([[Camera Shake]]) |

### Auto-parry cheats and fairness

Readable cues are machine-readable. Deepwoken bosses get "parry-timed" by exploit configs within days ([[Deepwoken Combat Audio and UI Cues]] section 4). Fair counter-measures, which still respect human readers:
- Delayed variants as separate moves with their own tells ([[Boss Combat Design]] section 2.4). A human reads the different hold; a fixed offset keyed to the cast start fails.
- Send the cast at the wind-up start, never as a "hits at T" timestamp ahead of the visuals.
- Server statistics on parry-to-hit offsets, flagged when consistently under about 120 ms with low variance ([[Anti-Exploit for Combat]]).

## 5. Arena and camera

| Rule | Value | Source |
|---|---|---|
| Ground marker escape | `R <= walkSpeed × (warning − 0.25)`, or the move must allow a dash | [LihFolk] |
| Arena size | Edge within about 3 telegraph radii of the centre, so the fight stays on one screen | [LihFolk] |
| Camera lanes | Nothing taller than about 8 studs in the paths intro and cinematic cameras travel | [LihFolk] |
| Boss camera | Allow a wider zoom-out while in a boss's combat tag | Deepwoken does this [Wiki] |
| Sealed arena | Everyone in the area is pulled in when the barrier rises | Deepwoken changed Duke's room so the group is teleported in once the first player starts the barrier; before that, latecomers could be locked out [Wiki] |
| No damage from outside | The boss can't be hurt from outside its arena, and it resets when everyone leaves | [LihFolk] mini-boss rule |

Worked example of the escape rule: default `Humanoid.WalkSpeed` is 16 studs/s [Docs]. A 0.6 s warning gives `16 × 0.35 = 5.6` studs. A marker with a 6-stud radius centred on the player can't be walked out of, so it needs a longer warning (0.65 s or more) or must be meant as a dash check. Deepwoken's sprint is faster than walking. Use your real sprint speed in the formula, and the walk speed for players who are blocking or slowed.

Geometry exploits to sweep for (all real Deepwoken examples [Wiki]):
- **Head-under-geometry bugs.** Duke can cast Aero Spear instantly if his head is caught under the pipes at his arena's edge. Collision near the boss's height band changes its timings. Keep the arena edge clean at boss height.
- **Water or void under the arena.** Duke can drown if glitched into the water below, and the loot is then unreachable. Kill-planes should end the fight cleanly, with loot.
- **Pulls into hazards.** Deepwoken removed the Enforcer's pull in Hell Mode after too many players were pulled into the void. Pull and knockback moves need hazard-aware targeting, or none near void edges.
- **Fighting through walls.** Players cheese the Enforcer by glitching outside the trial room and hitting through walls. Do server line-of-sight checks on player hits against bosses ([[Server Validation and Lag Compensation]]).

Camera rules for big bosses [Ours + LihFolk]:
- Raise ground markers or add an edge glow so the model doesn't hide them; test on a phone with a thumb on the joystick.
- Give lock-on a **height offset** for tall bosses, so the camera frames the attacking limb and not the shins ([[Combat Camera]], [[Mobile Targeting and Soft Lock-on]]).
- Room-wide attacks get a brief camera pull-back or an FOV widen, never a cinematic that takes control during the tell ([[Multiplayer Cinematics and Fairness]]).
- Light the arena so the boss silhouette has rim contrast against the background ([[Lighting for Combat Readability]], [[Arena Lighting Presets]]).

## Common mistakes

- **Tracking until impact.** Aim follows the player to the last frame, so movement can't save them, and it's worse at high ping.
- **Look-alike telegraphs.** Two moves with different answers share a pose and a sound family.
- **Silence or "no sound" as the tell.**
- **Phase speed-ups applied to every clip** without re-checking `(hit − tele) / speed`.
- **Ground markers bigger than the escape distance** with no dash allowed.
- **Visual and hitbox from different sources**: a hand-placed part for the visual, a different box in code.
- **Off-screen adds or projectiles with no cue** (summons that hit from behind, clones that run in from outside the camera).
- **Shake, flashes or player VFX over the wind-up.**
- **Telegraph sent as a future timestamp,** which hands cheats the hit time before any human sees it.
- **Hidden instant-death rules** that read as bugs.

## Checklist

- [ ] Every move has at least two tell layers; non-default answers have sound plus mark.
- [ ] Each answer type has its own silhouette family, sound family and glyph.
- [ ] Load-time validation of the 0.5 s floor, the 0.5 s link gap and the 0.45 s lock, per phase speed.
- [ ] Client animation starts from the server cast time with skip-ahead.
- [ ] Defender-favoured judging: server i-frames with grace; hit shapes ≤ visuals.
- [ ] Off-screen origins get an edge arrow and a sound for the whole tell.
- [ ] Damage simulation: no single unavoidable hit kills from full HP.
- [ ] Boss tells layered above player VFX; boss aura never covers its weapon arm.
- [ ] Arena: escape formula met, edge within 3 marker radii, camera lanes clear, sealed, no damage from outside, kill-plane handled.
- [ ] Phone test with a thumb on the joystick; high-ping test at 250 ms.

## Sources

- [Mike Birkhead, "Opinion: Boss Design - Tips from a Combat Designer", Game Developer, Oct 2011](https://www.gamedeveloper.com/design/opinion-boss-design---tips-from-a-combat-designer): distinct telegraphs, 1 to 1.5 s sweet spot, counting past 2 s, the crab example, at least a full combo of punish.
- Deepwoken Fandom wiki through the MediaWiki API, read 2026-11-05: Duke Erisia (Binding Tempest vs Aero Spear cues, arena bugs, teleport-in fix), Primadon (limb naming, swat variant), Ferryman (loud cues, spins), Enforcer (Shadowcast particles, Hell Mode pull removal, wall cheese), Chaser (unparriable sound cue), Bosses (combat-tag camera zoom), Combat Mechanics (glyph and sound cue).
- [Sekiro wiki (Fextralife): Perilous Attacks](https://sekiroshadowsdietwice.wiki.fextralife.com/Perilous+Attacks).
- [Roblox docs: Camera.WorldToViewportPoint](https://create.roblox.com/docs/reference/engine/classes/Camera#WorldToViewportPoint), [Humanoid.WalkSpeed](https://create.roblox.com/docs/reference/engine/classes/Humanoid#WalkSpeed).
- LihFolk Vault V2: Boss Animation and Phases (minimum warnings, aim lock, dash i-frames, speed check, camera lanes), Boss Fight Design Patterns, Combat Arena and Encounter Layout (escape formula, arena size), NPC AI and Behaviour.
- Vault: [[Network Feel and Latency Budgets]], [[Ping and Parry Fairness]], [[Deepwoken Combat Audio and UI Cues]], [[Deepwoken Mantra VFX Language]].

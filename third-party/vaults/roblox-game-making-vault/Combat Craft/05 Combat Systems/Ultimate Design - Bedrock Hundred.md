---
tags: [combat, ultimate, cinematic, melee-rush, awakening-finisher, move-design, move-data, styl-animator, vfx-forge, sfx, qa, showcase]
source_confidence: rule-of-thumb (design synthesis from vault notes as revised 2026-11-05; every number is ours and a starting value; nothing built, run or playtested)
updated: 2026-11-05
---
# Ultimate Design - Bedrock Hundred

> [!tldr]
> - **What it is:** the fist brawler kit's one-use awakening finisher. A 0.55 s dash-in palm strike that the defender can block, parry or roll. **Only on a server-confirmed hit** does it start a 2.90 s shared cinematic: a hundred-fist rush, a held coil, one climax punch into an earth crater, slow-mo and a wide aftermath. Attacker and victim are both locked and protected.
> - **Numbers [Ours]:** opener 3% + climax 24% = **27% HP** before combo scaling (29.7% with the optional low-HP +10%, still ≤ 30%). On block it is **−0.50 / −0.40 s**. Whiff recovery is 0.80 s. Protection lasts the film + 0.25 s = 3.15 s. On hit the awakening ends; on a whiff the finisher is spent but the awakening keeps running.
> - **Records:** two MoveDefs (`ult_bedrock_hundred` opener, `ult_bedrock_hundred_film`), linked by `branch.onConfirm` from [[Move Data Schema v2 Proposal]]. Its schema-2 fields (cinematic record, ult gating) are now in the proposal's Ultimate fields section.
> - **Tier:** T4 Climax for attacker and victim. Onlookers keep their camera and get the 3D blast only. One large flash (the impact frame) goes through FlashGate.
> - **Top lessons:** the hit-confirm *is* the counterplay; bake the hit-stop and slow-mo into the clips so the two rigs and the camera can't drift; keep the cap below 30% even with every bonus applied.

Revised 2026-11-05: the schema-2 candidates (`cinematic`, `ult`, `HitEvent.scripted`) are now in the Ultimate fields section of [[Move Data Schema v2 Proposal]]; the climax +9° FOV is labelled a film shot, not a gameplay kick ([[Feel Preset Library]] conflict 7).

Labels: **[Ours]** our design value · **[Vault]** value taken from the linked vault note · **[Unverified]** needs a Studio check. Part of [[Ultimate Showcase]].

## 1. Role and identity
| Field | Value |
|---|---|
| Kit | Fist brawler, Earth element ([[Element Themes]]: core (255,240,210), body (150,110,70), dark (40,25,15), dust (150,140,125)) |
| Role | **Finisher / punish** (primary). Secondary: a confirm off a read (whiff punish at mid range thanks to the lunge) ([[Move Roles and Counterplay]]) |
| Ultimate kind | Cinematic ultimate, standard tier (about 3 s of taken camera) ([[Ultimate Move Staging]]) |
| Identity rule | "Earn the film": the strike is honest and readable, and the reward is the scene. The kit's 2D motif is **cracked-stone panels** (the cut-in banner and impact frame use a fractured-rock texture), not a glyph or ink |
| Fantasy | The brawler plants, bursts forward, buries the opponent under a storm of fists and hammers them through the floor |

## 2. Meter cost and gating
Climax meter per [[Designing a Combat Meter]] and the awakening spec in [[Ultimate and Awakening Meters]] **[Vault]**: 100 points; 0.8 dealt / 1.2 taken per 1% HP; catch-up ×(1 + 1.0 × deficit); parry +8, block +2, perfect dodge +4, kill fills it; caps 25 per event and 40 per 2 s; decay 5/s after 8 s quiet; becomes the timer when activated; no gain while active.

| Rule | Value |
|---|---|
| Shape | Awakening + one-use finisher (the vault default). Full bar → awakening (25 s, 0.8 s protected intro, heal 10%, posture regen −25%) → this finisher may be used **once** |
| Gate checked by the server at cast | `AwakenedUntil > now`, `FinisherUsed == false`, not stunned, grabbed, ragdolled, airborne or in `CinematicUntil`; the normal move-intent router (move id, sequence number, unit aim) ([[Remote Hardening for Combat]]) |
| On hit (film starts) | Finisher spent; **the awakening ends when the film ends** (meter → 0; TSB Serious Mode style, the optional rule in the spec). The attacker trades the remaining awakened time for the film |
| On whiff, block or parry | Finisher spent; the awakening keeps running |
| Interrupted in startup (0–0.55 s) | Finisher spent, no refund (the startup is the risk) |
| Meter during the film | Attacker gains nothing (active). The victim gains "taken" meter as normal: 27% × 1.2 = 32.4, capped to **25** by the per-event cap [Ours, computed] |
| Low-HP bonus | Optional +10% finisher damage under 25% HP ([[Ultimate and Awakening Meters]]): 27 × 1.1 = 29.7%, so it stays under the cap |

## 3. Counterplay
| Field | Value |
|---|---|
| Tell | Plant and torso coil from f2, a ground crack under the front foot, and the kit's awakened aura already on the body. Startup **0.55 s**, which is the vault's reaction starting value (floor 0.46 s at 150 ms, 0.56 s at 250 ms; [[Ping and Parry Fairness]]) |
| What beats it | **Parry** (tagged `Parryable`; base 0.20 s + ping grace), **block** (−0.50 / −0.40 s: any 0.18 s M1 punishes), **roll** through the active window (0.25–0.35 s i-frames vs 0.10 s active), **interrupt** in startup (no armor, so an M1 or a faster skill stuffs it), and **spacing** (whiff it, then punish the 0.80 s recovery; at 100 ms this can be done on reaction, [[Spacing Footsies and Whiff Punishing]]) |
| What it can't do | Hit airborne targets (no `HitsAirborne`), so it can't end an air combo. Start a film on a victim already in another cinematic (the server treats it as a whiff). Hit while the attacker is airborne |
| Confirmed hit before cinematic | Yes. The server validates the opener like any melee hit (box at hit time, target rewind ≤ 0.25 s) and only then calls `Ult.start` ([[Multiplayer Cinematics and Fairness]]). The client never starts the film on its own prediction |
| Damage cap | 27% base (≤ 30%, [[Power Budget and Kit Balancing]]), one combo-scaling step for the whole film. Landed at the end of a 35% route at the 40% scaling floor it adds about 11% |
| After the film | The victim lands knocked down ([[Knockdown Get-up and Wake-up Options]]) with **stun immunity 1.0 s** and grab immunity 1.5 s ([[Invincibility Types]]), so the film can't be chained into a free combo |
| Answer-matrix row | Parry ✓ · Block ✓ (punish) · Roll ✓ · Interrupt ✓ (startup) · Throw: not needed (no armor) · Out-space ✓ |

## 4. MoveDef records
Two records, as in the hit-confirmed branch pattern from [[Move Study - Flowing Water]]: the opener, then the film, fired automatically on confirm.

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/Moves.luau (excerpt). Schema 1 per Move Data Schema. UNTESTED design record.
-- All times in seconds from that record's cast start at anim.speed 1.
ult_bedrock_hundred = {
	id = "ult_bedrock_hundred",
	name = "Bedrock Hundred",
	schema = 1,
	anim = { id = "rbxassetid://0", speed = 1 },          -- placeholder; registry key ult_bedrock_hundred in v2
	startup = 0.55,                                       -- == hits[1].at (f33)
	recovery = { hit = 0.0, block = 0.70, whiff = 0.80 }, -- hit: the film record takes over (branch.onConfirm, sheet-only)
	cooldown = 0,                                         -- gated by the awakening (one use), sheet-only rule
	cost = { stamina = 0 },
	maxRange = 20,                                        -- 14-stud lunge + 5.5-stud box far edge, rounded up
	tags = { "Melee", "Parryable" },                      -- no HitsAirborne: can't end an air combo
	hits = {
		{
			marker = "Hit", at = 0.55,
			shape = { kind = "Box", size = { x = 5, y = 6, z = 5 }, offset = { x = 0, y = 0, z = -3 } }, -- far edge 5.5 (close tier)
			damage = 3, posture = 35, hitstun = 0.6, blockstun = 0.30,  -- block: -0.50 first / -0.40 last active frame
			knockback = { strength = 0, up = 0 },             -- the film places the victim; no push on confirm
			hooks = { vfx = "ult_bedrock_hundred_hit", sfx = "ult_bedrock_hundred_hit" },
		},
	},
	cancels = {},
	windows = {},
},

ult_bedrock_hundred_film = {
	id = "ult_bedrock_hundred_film",
	name = "Bedrock Hundred (film)",
	schema = 1,
	anim = { id = "rbxassetid://0", speed = 1 },          -- attacker film clip; victim clip ult_bedrock_hundred_film_victim
	startup = 1.40,                                       -- climax, == hits[1].at (f84 of the film)
	recovery = { hit = 1.50, block = 1.50, whiff = 1.50 },-- film always resolves as a hit; 1.40 + 1.50 = 2.90 film length
	cooldown = 0,
	cost = { stamina = 0 },
	maxRange = 0,                                         -- not aimed; the partner is fixed by the server
	tags = { "Melee", "Unblockable" },                    -- victim is locked in the Cinematic state
	hits = {
		{
			marker = "Climax", at = 1.40,
			shape = { kind = "Sphere", radius = 3, offset = { x = 0, y = 0, z = -4.5 } }, -- unused: scripted partner hit
			damage = 24, posture = 0, hitstun = 0.75, blockstun = 0,
			knockback = { strength = 45, up = 12 },           -- applied at 2.10 (end of slow-mo), not at the climax
			hooks = { vfx = "ult_bedrock_hundred_film_climax", sfx = "ult_bedrock_hundred_film_climax" },
		},
	},
	cancels = {},
	windows = {},
},
```

Frame data check **[Ours, computed]**: opener active 0.55–0.65 (sheet). On block: 0.30 − (0.10 + 0.70) = **−0.50** on the first active frame and 0.30 − 0.70 = **−0.40** on the last, under the −0.23 punish line ([[Combat Balancing Numbers]]) and the "−0.4 on block" line for finishers ([[Ultimate and Awakening Meters]]). Whiff total 1.45 s.

**Fields from [[Move Data Schema v2 Proposal]] this needs:**
- `tier = 4` on both records (TrueHyper is legal only on tier 4; the CI heavy check reads `tier`).
- `branch = { onConfirm = "ult_bedrock_hundred_film" }` on the opener.
- `movement = { kind = "Lunge", speed = 56, window = { from = 0.30, to = 0.55 }, sweep = true }`: 14 studs, swept Blockcast for the last frame of travel ([[Hitbox Design]]).
- `interruptible = "Startup"`.
- `paired = { victimAnim = "ult_bedrock_hundred_film_victim" }` on the film record.
- `scalingGroup = "ult_bedrock_hundred"` on both (one combo step for opener + film).
- `windows.armor = { from = 0, to = 2.90, kind = "TrueHyper" }` on the film. `CinematicUntil` already blocks third parties; this exists for the TrueHyper readability cue (red rim + steady white inner edge, [[Armor Types and Hyperarmor]]).

**Schema-2 fields (now in [[Move Data Schema v2 Proposal#Ultimate fields (proposed 2026-11-05)|the proposal's Ultimate fields section]]):**
- `cinematic = { length = 2.90, climax = 1.40, protectMargin = 0.25, victimSlot = {x=0,y=0,z=-4.5}, landing = {x=0,y=0,z=-22}, knockbackAt = 2.10, slowmo = { from = 1.60, to = 2.10, rate = 0.3 } }`. It replaces the separate `UltDef` table in [[Multiplayer Cinematics and Fairness]], so the damage and timing live in one MoveDef (Top 50 #7).
- `ult = { slot = "Finisher", requiresAwakened = true, usesPerAwakening = 1, endsAwakeningOnHit = true, lowHpBonus = 0.10 }`.
- `HitEvent.scripted = true`: no hitbox query; it applies to the cinematic partner only.

**Sheet-only for now:** active window 0.55–0.65; victim post-film immunities (stun 1.0 s, grab 1.5 s); camera key list; slow-mo rate.

## 5. Beat sheet
Times from the server's hit confirm (t = 0; the opener's own timeline is −0.55 to 0). Structure from [[Ultimate Move Staging]]; the standard tier is about 3 s.

| Beat | t (s) | Film frame | Animation | Camera | VFX / screen | SFX | Server |
|---|---|---|---|---|---|---|---|
| 0. Trigger | −0.55 → 0 | opener f0–f33 | Plant, coil, 14-stud lunge, palm | Player camera; FOV −4° punch on the attacker | Ground crack at the front foot, dash streak | Heavy whoosh | Validate the hit → `Ult.start`: `CinematicUntil = now + 3.15` on both, freeze the anchor, place the victim at the slot |
| 1. Cut-in | 0.00–0.50 | f0–f30 | Snap to the hero pose (stepped), fist cocked | HERO: low, close, 5° dutch, slow push-in | Banner (cracked stone, move name) slides in 0.10 s; letterbox to 11% over 0.30 s; world darkens | Impact transient, then the music cuts out | Both fighters locked (`Cinematic` state) |
| 2. Rush | 0.50–1.10 | f30–f66 | Nine alternating punches on fours with smears; the victim rocks on each | Three 0.20 s hard cuts at similar angles (a fake orbit) | Nine light earth impacts, radial speed lines, dust | Nine light hits, pitch rising, capped | Nothing (visual hits; no damage) |
| 3. Coil hold | 1.10–1.35 | f66–f81 | Pull back the final fist, a held coil with small breathing motion | ESTABLISH: wide behind the attacker, victim in frame | Darkest grade; converging dust specks | **Silence beat** f69–f81 (0.20 s) | — |
| 4. Release | 1.35–1.40 | f81–f84 | Snap to contact in 3 frames, smear on f82 | Cut on action to LOW 3/4 past the victim | Element card at the fist (not a white body flash) | Heavy whoosh peak at f82 | — |
| 5. Climax | 1.40–1.60 | f84–f96 | Contact pose **held 0.20 s** (hit-stop baked into both clips) | FOV shot +9° out over 0.10 s (a film shot owned by [[Cinematic Camera for Ultimates]], not a gameplay kick); shake starts after the hold | Impact frame (one dark frame + an eased return), crater, shockwave ring, PointLight 0 → 8 → 0 | Heavy fist hit + sub + crater crack, T4 sting | **Damage 24% at 1.40 server time**, after the victim is in place |
| 6. Slow-mo | 1.60–2.10 | f96–f126 | Victim launch pose; keys spaced for a 0.3× look (baked) | Slow drift | Debris and dust at particle `TimeScale` 0.3 | Low rumble tail, pitch −2 st | Real time |
| 7. Aftermath | 2.10–2.85 | f126–f171 | Victim flies to the landing point; attacker recovery pose | CRANE up and back, wide | Dust columns, a lingering ring, rocks settle | Debris settle, music back in | Knockback vector sent at 2.10 (the victim's client applies it, [[Stun Hitstun and Knockback]]); landing = anchor + (0, 0, −22), raycast to the floor |
| 8. Return | 2.85–2.90 (+0.45 blend) | f171–f174 | Back to stance | Blend 0.45 s into the player's camera | Letterbox out 0.30 s, grade eases out, HUD back | — | Film ends 2.90; protection expires 3.15; the awakening ends |

Rhythm: impact (rush), short pause, bigger impact (climax), longer pause (slow-mo and aftermath). One peak.

**Whiff, block and parry versions** (no film): whiff = opener only, 0.80 s recovery, the dust streak but no impact. Block = block spark + chip sound ([[Forge Recipe - Block Spark and Perfect-Parry Flash]]), the attacker staggers into the 0.70 s recovery. Parry = normal parry outcome (attacker parry stun 0.40 s). None of these take a camera.

## 6. Camera shots
Shot list per [[Cinematic Camera for Ultimates]]; the sequencer, anchor and blend come from that note. **Shared cinematic** for attacker and victim (option 1 in [[Multiplayer Cinematics and Fairness]]: right for a rare, top-tier ult); both play the same keys from the same anchor.

| t (s) | Shot | Offset idea (anchor space, attacker faces −Z) | FOV | Cut / ease |
|---|---|---|---|---|
| 0.00 | HERO | Low in front of the attacker, looking up, 5° dutch | 50 | Cut in |
| 0.48 | HERO push-in end | 1 stud closer, dutch eased to 0 | 46 | Sine InOut |
| 0.50 / 0.70 / 0.90 | Rush A / B / C | Three close angles around the pair, 25–35° apart | 55 | Hard cuts (cheaper to keep clear of walls than one orbit) |
| 1.10 | ESTABLISH | Wide behind the attacker, victim in frame | 60 | Cut |
| 1.35 | LOW 3/4 past victim | Low, behind the victim, the attacker striking toward the lens | 55 | Cut on action |
| 1.40 | Climax kick | Same shot | 64 | Quad Out |
| 1.60–2.10 | Slow drift | Small drift in | 62 | Linear |
| 2.12 | CRANE | High, back and up, shows the landing | 70 | Cut |
| 2.90 | Blend out | The player's own camera | player FOV | 0.45 s Sine Out |

- Author the real offsets by posing a Styl camera relative to a dummy at the origin and exporting the keys ([[Styl Camera Tracks and Shake]], [[Ultimate Animation Workflow]]). Raycast every eye clear of walls; keep subjects in the centre 60% for 4:3 tablets.
- **Onlookers:** own camera; a FOV punch of +3° at the climax within 60 studs; shake about 0.3× with distance falloff ([[Camera Shake]]); no letterbox, no cut-in.
- **First person or VR:** skip the shots and play grade and letterbox only.
- **Reduced motion** ("Reduced" cinematic mode): one static ESTABLISH shot for the whole film, no dutch, no shake, no FOV kicks. Timing stays identical ([[Photosensitivity and Motion Settings]]).

## 7. Multiplayer fairness and protection windows
| Item | Value |
|---|---|
| Film starts | Only on server confirm; `FireAllClients(ultId, attacker, victim, anchor, startTime)`; clients skip ahead by `GetServerTimeNow() − startTime` (camera, both tracks, sounds) |
| Protection | `CinematicUntil = confirm + 2.90 + 0.25 = 3.15 s` on **both** fighters (symmetric; hard cap 4.5 s); third-party hits are rejected first in `applyHit` |
| Victim | `Cinematic` state, no actions including evasive; root placed at anchor × (0, 0, −4.5) **before** any damage |
| Interrupts | Attacker dies or leaves → both released at once, the victim gets a small pushback, cameras restore. Victim dies (at the climax) → the attacker plays the aftermath. Victim leaves → the attacker blends out early |
| Chaining | Rejected: no cast while in a cinematic; no film on a victim already in one; the meter can't refill during the film (the attacker is active) |
| Group fights | The film still plays for the two fighters; onlookers keep full control. Three or more tagged fighters: extra slow-mo on onlookers' screens is already zero (they get none) |
| Latency | Late clients start late and catch up; the tracks re-sync once at the climax if they drift more than 0.05 s; a client arriving after 2.90 skips the film |
| Exploits | The cinematic remote is server→client only; the server state blocks actions until `CinematicUntil`, so skipping the camera changes nothing |

## 8. Styl clip plan (60 fps)
One scene with attacker, victim and camera, exported as separate clips ([[Ultimate Animation Workflow]], [[Paired Grab Animations]]). Rigs face each other with the victim root 4.5 studs ahead (−Z); **neither HumanoidRootPart moves in any clip**. Conventions from [[Styl Recipe Book]]: offsets from `Stance`, Constant (Shift+3) blocking → Auto + Apply + M → presets, overshoot off on contact keys, export **Baked, sample every 1 frame**, group as creator.

**Clip A: `ult_bedrock_hundred` (opener, attacker, 90 f, Action, all six joints)**
| Frame | Pose | Preset |
|---|---|---|
| 0 | Stance | none |
| 2 | First motion: weight drops 0.2 studs, rear foot digs in | none |
| 12 | Coil: torso yaw 35° away, striking palm back at the hip, front knee bent | Wind-up |
| 18 | Lunge launch (`MoveStart`): torso pitched 15° forward, lead foot off the floor | Snappy |
| 30 | Strike in-between: palm extended halfway, torso unwinding | Snappy |
| **33** | **Contact** (`Hit`): palm fully extended, torso yaw 20° through, rear leg extended | Hit |
| 39 | `HitEnd`: held contact (copy of 33, nudged 2°) | Hold |
| 60 | Overextended stagger (whiff), weight on the front foot | Settle |
| 87 | Back to stance (`Recovered`) | Smooth |

Markers: `Charge` f2 (ground crack, aura spike), `MoveStart` f18, `Swoosh` f28, `MoveEnd` f33, `Hit` f33 (Value `ult_bedrock_hundred`), `HitEnd` f39, `Recovered` f87 (whiff timeline; on block, code releases the lock at f81).

**Clip B: `ult_bedrock_hundred_film` (attacker, 174 f, Action4 or the top action priority used for cinematics, all six joints)**
| Frame | Pose | Preset |
|---|---|---|
| 0 | Hero pose: low stance, cocked fist at the chin, head down (stepped hold) | Hold |
| 26 | Hero pose moving hold (2–3° drift) | Hold |
| 30–64 | Nine punches on fours: alternating fists at f32, 36, … 64; each strike key is followed by a smear key one frame later | Snappy / Hit |
| 66 | Coil: final fist drawn back past the hip, torso yaw 45° away, drop 0.3 studs | Wind-up |
| 78 | Coil moving hold (breathing, 2°) | Hold |
| 81 | Release start | Snappy |
| **84** | **Climax contact**: full extension, torso through, front foot planted | Hit |
| 96 | Contact hold end (copy of 84: hit-stop baked) | Hold |
| 96–126 | Follow-through spaced for a 0.3× look (keys three times further apart than real time) | Smooth |
| 150 | Recovery pose: fist lowered, shoulders settling | Settle |
| 174 | Stance | Smooth |

**Clip C: `ult_bedrock_hundred_film_victim` (victim, 174 f, same priority, all six joints)**: f0 stagger snap; f30–f66 a head and torso rock on every punch frame (alternating 10–15° yaw, pitch back 8°); f81 brace; **f84** folded at the gut (pitch 35° forward), held to f96; f96–f126 slow launch arch (spaced for 0.3×); f126–f160 tumble pose for the flight (code moves the root); f174 knocked-down pose that hands over to the get-up clip.

**Film markers (same names in clips B and C):** `Open` f0 (banner, letterbox, grade), `Rush` f30, `RushHit` at f32, 36, 40, 44, 48, 52, 56, 60, 64 (Value 1–9), `Coil` f66, `Silence` f69, `Release` f81, `Climax` f84 (= `hits[1].marker`, data 1.40 = 84/60), `SlowStart` f96, `SlowEnd` f126 (knockback), `Recovered` f171, `End` f174. `Climax`, `Open`, `Release` and `End` come from [[Ultimate Animation Workflow]]; the rest extend the Styl marker vocabulary for cinematics only. The camera is a Styl camera in the same scene; export its keys for the sequencer rather than using the Styl module player (the module player doesn't hand the camera back on `Stop()`).

Why bake the hit-stop and slow-mo into the keys: both rigs are locked, so nothing else has to match. The tracks run at speed 1 from the server start time, and the camera, markers and server climax stay on one clock ([[Slow Motion and Time Effects]] lists `AdjustSpeed` as the other option; it drifts and needs catch-up).

## 9. VFX layers (Forge recipes)
Escalation ladder per [[Ultimate VFX Escalation]]. Templates are clones of the [[Forge Recipe Book]] recipes, re-coloured with Earth tokens (v1.4.5: duplicate, then Resize/Retime and recolour the copy; `EmitCount` on every emitter). Hook id = template name.

| Step | Hook id (template) | Built from | Layers / notes | Who sees it |
|---|---|---|---|---|
| Trigger | `ult_bedrock_hundred_charge` | [[Forge Recipe - Charge-up Aura]] `Charge_Release` | Ground crack decal + dust burst at the front foot | Everyone in range |
| Trigger | `ult_bedrock_hundred_dash` | [[Forge Recipe - Dash Afterimage Burst]] `Dash_Burst` | Earth-dust streak; ghosts in ghost ink (70,80,120) | Everyone |
| Hit (confirm) | `ult_bedrock_hundred_hit` | [[Forge Recipe - Punch Impact Light Variant]] | Warm-white flash card + earth body | Everyone |
| 1 Darken | (screen) | ColorCorrection | Brightness −0.20, Saturation −0.50 over 0.25 s | Attacker, victim; onlookers in 60 studs at 30% |
| 2 Focus | (screen) | Letterbox + speed lines | Letterbox 11%; 18 pooled radial lines, flipbook on twos | Attacker, victim |
| 3 Cut-in | (screen) | Banner | 12° strip, cracked-stone background, move name, 0.50 s | Attacker, victim |
| Rush | `ult_bedrock_hundred_film_rush` | [[Forge Recipe - Punch Impact Light Variant]] | Fired on each `RushHit` at the victim's chest; 9 particles each | Everyone in range |
| 4 Charge | `ult_bedrock_hundred_film_coil` | [[Forge Recipe - Charge-up Aura]] `Charge_Loop` (0.25 s) | Converging dust specks to the fist | Everyone in range |
| 5 Release | `ult_bedrock_hundred_film_release` | Card at the fist | Earth-core card, 2 frames. **No white body Highlight** (reserved hit confirm) | Everyone |
| 6 Impact frame | (screen) | [[Impact Frames and Screen Effects]] | One dark frame + an eased return (not W→B→W), through FlashGate | Attacker, victim |
| 7 Blast | `ult_bedrock_hundred_film_climax` | [[Forge Worked Example - Full Punch Impact]] + [[Forge Recipe - Shockwave Ring]] `Shockwave_Ground` ×2 (0.08 s apart, 2.5× radius) + [[Forge Recipe - Ground Crater with Rocks]] `Crater_Heavy` | Drawn at the **victim slot on the anchor**, the same point the server uses | Everyone in range (onlookers medium detail) |
| 8 Aftermath | `ult_bedrock_hundred_film_landing` | `Shockwave_Ground` (small) + dust | At the landing point, at 2.85 | Everyone |
| 9 Dissipation | (screen) | Grade back over 0.6 s; release `LightingLocked` ([[Arena Lighting Presets]]) | Restore exactly what was changed | Attacker, victim |

Budget **[Ours, from the recipe budgets]**: rush about 4 impacts alive × 9 = 36; coil about 20; climax (heavy punch, under 100) + shockwaves (2) + crater (7 + 27 rocks); about 200 at the peak, under the ultimate row (≤ 600 on a mid phone, [[VFX Performance Budgets]]) and the Forge ultimate guide (about 16 emitters, 250 particles, 80 parts). Low quality tier drops dust columns and half the rocks; the hit and release cards never scale ([[Graphics Quality and VFX Scaling]]). Colours avoid every reserved signal and all three parry-colour candidates (gold/yellow, amber, blue), so this ult doesn't pre-empt the open parry decision.

## 10. SFX layers
Built from [[SFX Recipe Book]] recipes; file names `mv_bedrock_hundred_<role>_<nn>`. Bank triplet: participants 2D, `@3d` for nobody else here (the victim is a participant), `@far` for onlookers. Roll-off for ultimates 20–40 / 300–600 studs. Combat bus; the T4 sting on the music/stinger lane.

| Event (marker) | Recipe base | Layers | Length |
|---|---|---|---|
| Lunge (`Swoosh` opener f28) | [[SFX Recipe - Whoosh Light and Heavy]] (heavy) + [[SFX Recipe - Dash]] scuff | Low whoosh, gravel scuff | 350 ms |
| Opener hit (`Hit`) | [[SFX Recipe - Fist Hit Light]] | Transient + body; no sub | 180 ms |
| Cut-in (`Open`) | Stinger hit | Rock-crack transient, then the music cuts | 300 ms |
| Rush (`RushHit` 1–9) | [[SFX Recipe - Fist Hit Light]] | Transient + short body; +1 semitone per hit, capped at +4 ([[Weapon Class Sound Sets]]); never the same take twice in a row | 9 × 120 ms |
| Coil (`Coil`) | [[SFX Recipe - Charge-up Loop and Release]] bed, 0.05 s only | Rising low drone, then cut | 50 ms |
| Silence (`Silence`) | — | 200 ms of near-silence (the loudest layer, [[Special Moment Feedback Tiers]]) | 200 ms |
| Release (`Release`) | Heavy whoosh | Peak at f82, 2 f before contact | 250 ms |
| Climax (`Climax`) | [[SFX Recipe - Fist Hit Heavy]] + [[SFX Recipe - Ground Slam and Crater]] | Transient + sub (fills the 0.20 s hold) + crater crack + debris tail; T4 sting after the crack | 1.6 s |
| Slow-mo | Tail of the slam pitched −2 semitones | Rumble | 0.5 s |
| Landing (`Recovered`) | Small slam variant | Thud + settle | 0.6 s |

Escalate with layers, not volume; peak −1 dBFS on baked one-shots, sub −3 to −6 dBFS; nothing early (0–30 ms late fuses). Onlooker `@far` copies drop the sub. Voice line (optional) goes in the caption lane ([[Audio and Visual Cue Redundancy]]).

## 11. Special-moment tier
| Event | Tier | Preset |
|---|---|---|
| Opener lands, film plays | **T4 Climax** (ultimate finish; the only tier that may take the camera) | Taken camera for attacker and victim, 200 ms hit-stop (baked), slow-mo, impact frame, silence then sting. Onlookers: world-space blast and 3D sound only |
| Film kills | T4 (promoted, not stacked) | The KO presentation joins the aftermath beat ([[KO and Finishing Blow Presentation]]): "K.O." callout after the crane, not during it |
| Opener blocked | T0 | Block spark and thud |
| Opener parried | T1 (normal parry preset) | Parry colour per the open decision |
| Whiff | T0 | — |

Sent through [[Combat Moment Event Bus]] as kind `ult_film` with roles Attacker / Victim / Onlooker. The bus's 3.5 s Camera/Slowmo budget doesn't apply to a film the server started; the film owns camera, FOV, grade and the callout lane for its length. Kits' own shake and FOV helpers yield.

## 12. Accessibility
| Item | Treatment |
|---|---|
| Large flashes | One: the impact frame at 1.40 (one dark frame + an eased return = one flash pair). The PointLight ramp eases over 0.3 s. Rush cuts use shots with matched luminance. Peak **1 large flash per rolling second**, under FlashGate's 2 ([[Photosensitivity and Motion Settings]]) |
| Flashes off | The impact frame becomes desaturation only (Saturation −1, no contrast swing) |
| Red | No saturated-red full-screen colour anywhere (Earth palette) |
| Reduced motion | Static shot, no dutch, no shake, no FOV kick, no speed lines; letterbox and banner fade instead of slide; slow-mo stays (it isn't camera motion) |
| Cinematic "Off" | Grade and letterbox only on the player's own camera; the victim's input is still locked for the same 2.90 s (timing identical in every mode) |
| Captions | "BEDROCK HUNDRED" banner text doubles as the caption; the optional voice line is captioned |
| Onlookers | Their flash budget counts this ult's world-space light through the same gate |

## 13. QA card
```
Move: ult_bedrock_hundred (+ _film)   Build: ___   Tester: ___   Date: ___
Sheet: startup 0.55 (f33), active 0.55–0.65, recovery hit→film / block 0.70 / whiff 0.80, blockstun 0.30,
on block −0.50 / −0.40, damage 3% + 24% (27%, 29.7% under 25% HP), film 2.90 s, climax 1.40, protection 3.15 s,
one use per awakening, awakening ends on hit, tier 4, Parryable, not HitsAirborne
| Row | Expected | 0 | 100 | 250 |
| S1 Hit | 3% on confirm, film starts on both screens, 24% at the climax, victim lands at anchor+(0,0,−22), stun immunity 1.0 s | | | |
| S2 Block | 35 posture, 0.30 blockstun; buffered 0.18 s M1 punishes on first and last active frame; no film; finisher spent, awakening continues | | | |
| S3 Parry | Attacker stunned 0.40 s; no film; finisher spent | | | |
| S4 Dodge | Roll through 0.55–0.65 takes nothing; late roll is hit and the film starts | | | |
| S5 Whiff | 0.80 s recovery; no impact VFX/SFX; no camera change; finisher spent | | | |
| S6 Trade | M1 landing on the attacker before 0.55 cancels the opener (no armor); simultaneous hits inside 0.05 s resolve by tier | | | |
| S7 Clash | Opener vs a heavy in the clash window: clash, no film, finisher spent | | | |
| S8 Interrupted | Hit at 0.30: no film, no damage, finisher spent, dash VFX cleared | | | |
| S9 Hit-stop | Opener hit-stop on confirm doesn't delay the server film start; the film's 0.20 s hold is in the clip | | | |
| S10 Wall | Wall within 22 studs behind the victim: landing raycast stops short of the wall, no clip-through; camera eyes pulled in front of walls | | | |
| S11 Airborne | Airborne victim: no hit. Airborne attacker: cast rejected | | | |
| S12 NPC | NPC victim gets the same film and damage; an NPC caster plays it on a player through the same path | | | |
| S13 Death mid-move | Attacker dies at film 1.0: both released, both cameras restored, no climax damage. Victim dies at the climax: attacker plays the aftermath | | | |
| S14 Respawn/rejoin | Victim leaves mid-film: attacker blends out; rejoin shows a normal camera; `FinisherUsed` resets with the next awakening | | | |
Extras:
- Third party hits the attacker or victim during the film: rejected (both). At 3.16 s: hits land.
- Cast on a victim already in another film: whiff, no second film.
- 250 ms client: starts 0.25 s into the film, ends with the others; tracks within 0.05 s at the climax.
- Victim meter gain from the film ≤ 25; attacker gains 0; awakening timer reads 0 after the film.
- Low-HP attacker (24%): total 29.7%, never above 30%.
- Reduced motion and cinematic Off: same 2.90 s lock, same damage time.
- FlashGate log: ≤ 1 large flash per rolling second on attacker and victim.
```
Expected values come from this sheet, written before testing ([[Combat QA Test Matrix]]); run the smoke set every build and the full card when any value changes ([[Training Dummies for Combat Testing]]).

## Common mistakes
- Starting the film on the attacker's predicted hit. A parried opener would then take two cameras.
- Applying the climax damage before the victim is pinned to the slot (the reference project saw explosions up to 19 studs from the target).
- Putting the rush hits in the data as real hits. Each would be its own scaling step, its own meter event and its own damage number.
- Using `AdjustSpeed` slow-mo on one rig and not the other, so the victim lands before the attacker finishes the punch.
- A white body Highlight on the release frame. White body flash means "hit confirmed" everywhere else in the game.
- Setting the base damage at exactly 30% and then adding the low-HP bonus.
- Letting the film chain: no stun immunity after landing, so the attacker restarts a full route on a knocked-down victim.
- Leaving the letterbox, grade or `LightingLocked` on after an interrupt.

## Checklist
- [ ] Both records pass [[Validating Move Data at Startup]] (`startup == hits[1].at`, markers at 33/60 and 84/60).
- [ ] Block numbers −0.50 / −0.40 measured on the dummy, not just computed.
- [ ] Film starts only from the server; protection 3.15 s on both; third-party hits rejected.
- [ ] Victim pinned before damage; landing raycast; post-film immunities applied.
- [ ] Clips B and C exported Baked step 1 with identical marker sets; camera keys exported.
- [ ] Forge copies re-coloured with Earth tokens; `EmitCount` everywhere; nothing reserved.
- [ ] Silence beat present; T4 sting after it; onlooker copies without sub.
- [ ] FlashGate ≤ 2/s; reduced-motion and cinematic-off paths keep the same timing.
- [ ] QA card run at 0/100/250 ms on two clients.

## Sources
- Vault notes (2026-11-05 values): [[Ultimate and Awakening Meters]], [[Designing a Combat Meter]], [[Move Data Schema]], [[Move Data Schema v2 Proposal]], [[Ultimate Move Staging]], [[Cinematic Camera for Ultimates]], [[Multiplayer Cinematics and Fairness]], [[Styl Recipe Book]], [[Forge Recipe Book]], [[Ultimate VFX Escalation]], [[SFX Recipe Book]], [[Special Moment Feedback Tiers]], [[Photosensitivity and Motion Settings]], [[Combat QA Test Matrix]], [[Top 50 Rules]]
- Patterns: [[Move Study Template]], [[Move Study - Flowing Water]] (hit-confirmed branch), [[TSB Awakenings and JJS Domains Shot Breakdown]] (film lengths)

Related: [[Ultimate Showcase]] · [[Ultimate Design - Umbral Meridian]] · [[Ultimate Design - Inkwell Sanctum]] · [[Combat Systems MOC]]

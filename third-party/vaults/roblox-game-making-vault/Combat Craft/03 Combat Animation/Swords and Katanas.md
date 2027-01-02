---
tags: [combat-animation, weapons, sword, katana, iaido, r6, deepwoken, trails]
source_confidence: medium (Deepwoken stats documented on the wiki; LihFolk timings measured in one project; frame targets rule of thumb)
updated: 2026-11-05
---
# Swords and Katanas

> [!tldr]
> - The sword is the **1x reference class**: medium speed, medium reach, medium posture, a strong critical. Deepwoken's starter Sword and the Katana share damage 18, posture 5, range 8, swing speed 1x and a 0.6 s listed attack (documented).
> - Timing (rule of thumb): first visible motion on **frame 1 to 2**, **hit frame f14** on links (data `at` 0.22 s, first 60 fps frame at or after it; the class allows 12 to 15 f) and **f18** on the finisher (0.30 s), active **3 to 4 f**, link gap **20 f** between links (minGap 0.32 s = 19.2 f, so `CanChain` sits on f20) (the next wind-up cancels the recoil) and **24 f** into the finisher, so blocked links are a clear trap or a clear gap ([[M1 Combo System]]). A measured Roblox sword set hit at 0.20 / 0.20 / 0.23 / 0.30 s with clips of 0.42 / 0.42 / 0.47 / 0.62 s.
> - The blade draws the arc, so **the tip path is the animation**. Plan it first, alternate planes across the chain, and key every 2 frames through wide strikes so Roblox interpolation doesn't cut the corner ([[Weapon Swing Arcs]]).
> - Katana flavour: **one clean line per cut**, a short still hold after contact, then a fast return. Sword flavour: more follow-through and wider arcs.
> - VFX: thin, crisp trail (white head, element tail), Lifetime **0.10 to 0.15 s**, gated by markers. Sound: a bright "shing" whoosh and a sharp bite.

Revised 2026-11-05: link gap changed from 24 to 30 f to 19 f between links and 24 f into the finisher (jitter-band finding in [[Frame Advantage and Pressure in Roblox Combat]]), and the box moved to centre 4 to 5 studs ahead (far edge 7.5 to 8.5) for the 3-stud reach tiers found by [[Spacing Footsies and Whiff Punishing]].
Revised 2026-11-05: "startup" now means the **hit frame**, at least 11 f (0.183 s), as defined in [[Weapon Classes Overview]]; links moved from 8 to 12 f to 12 to 15 f and the finisher from 12 to 18 f to 16 to 20 f, matching the measured 12 / 12 / 14 / 18 f anchor and the server hit times. The wind-up still starts moving on frame 1 to 2.

Revised 2026-11-05: chain table now uses [[Weapon Movesets - Full Data]] (links hit at 0.22 s = **f14**, finisher 0.30 s = f18, link gap **20 f** because minGap 0.32 s = 19.2 f); trail markers renamed `TrailStart` / `TrailEnd` ([[Markers for Hitboxes and VFX]]); the two-handed gap limit is **≤ 0.2 studs** at contact frames, as in [[Two-handed Grips on R6]]; the weapon joint is `WeaponGrip` (Right Arm → `BodyAttach`). See [[Styl Weapon Recipe Book]], inconsistencies 1–4 and 11.

Labels: **Documented** · **Measured** · **Rule of thumb** · **Unverified**.

## 1. Role in the class system

| Axis | Sword / katana | Compared with |
|---|---|---|
| Speed | 1x (the reference) | Dagger 1.2x, greatsword 0.8x (documented) |
| Reach | Range 8, Sweep (documented) | Spear 9 Lunge, dagger 6 to 6.5 |
| Damage | 18 base on starters | Greatsword 26, dagger 16 |
| Posture | 5 | Greathammer 10, dagger 4 |
| Special | Strong critical, 1H/2H stance swap (2H: +10 % posture) | Light weapons are locked 1H |

Top Deepwoken players describe swords as balanced: you can't be as aggressive as with light weapons or you are punished for the slower swing (community). In TSB the sword user (Blade Master) has slow, telegraphed moves and a counter, which shows the other way to sell a sword: patience and a punish.

## 2. Animation craft

### Stance and carry
Katana: two-handed at the hip or mid-guard, blade angled up and forward. Western sword: one-handed with the off-hand out for balance, or a shield. See [[Combat Idle and Stances]].

### The cut chain (60 fps, rule of thumb)

| Link | Plane | First visible motion | Hit frame (startup) | Active | Follow-through | Notes |
|---|---|---|---|---|---|---|
| M1 1 | Diagonal down (right shoulder to left hip) | f1 to 2 | 14 (0.22 s server hit) | 3 | 14 to 18 | Most readable from the back camera |
| M1 2 | Rising backhand | f1 to 2 | 14 | 3 | 14 to 18 | Wind-up = end pose of M1 1 |
| M1 3 | Horizontal | f1 to 2 | 14 | 3 | 16 to 20 | Torso yaw 40 to 60 degrees through |
| M1 4 (finisher) | Overhead or spinning cut | f1 to 3 | 18 (0.30 s server hit) | 4 | 24 to 30 | Knockback; punishable end lag |

First visible motion is the wind-up pop that confirms the input; the hit frame is where the `Hit` marker and the contact pose sit, matching the server hit time in [[Weapon Movesets - Full Data]] (`sword_m1_1`–`3` at 0.22 s, `sword_m1_4` at 0.30 s). `CanChain` sits on f20 for links 1–3 (0.32 s) and f24 into the finisher (0.40 s). Key-by-key Styl versions: [[Styl Weapon Recipe - Sword]]. Between them: the coil, then a strike of 2 to 4 frames at full speed.

Measured anchor: the LihFolk reference sword set hit at 0.20 / 0.20 / 0.23 / 0.30 s (12 / 12 / 14 / 18 f) with clip lengths of 0.42 / 0.42 / 0.47 / 0.62 s. Rebuilding the swings in phases (rest, wind-up, coil, strike, follow-through, settle, rest) made them about 1.4x longer and better, because the old ones had no settle (measured, one project).

### Katana vs sword feel
- **Katana:** compact wind-up, a very fast draw-cut, then a **still hold of 2 to 4 f** after contact (the "frozen after the cut" anime beat), then a smooth return. Keep the blade edge aligned to the cut. Iaido-style sheathed draws make a strong critical: the hand rests on the hilt for the telegraph, then the cut lands in 2 to 3 f.
- **Sword:** wider arcs, more torso, more follow-through, the off-hand counter-balancing. Feels sturdier and less precise.

### R6 specifics
- The blade is a part on the **Motor6D `WeaponGrip`** (Right Arm → the weapon's root part `BodyAttach`) so the grip angle can be keyed ([[Weapon Rigging on R6]]). A fixed Tool weld can't flick.
- Two-handed katana on R6: there are no hands or elbows, so the Left Arm only **points at** the hilt. Keep the gap **≤ 0.2 studs** on contact frames and holds and ≤ 0.5 studs on in-betweens, judged from the gameplay camera ([[Two-handed Grips on R6]]).
- **Lock the grip during attacks.** If idle sway or a clearance spring also writes the grip joint, the blade twists in the hand mid-swing (LihFolk field note).
- A **wrist can't aim a blade** on R6. Aim it with the shoulder and torso.

## 3. Hitbox and reach
- Box about **6 × 5 × 7 studs**, centred 4 to 5 studs ahead, so the far edge sits at 7.5 to 8.5 studs (the mid reach tier in [[Hitboxes vs Hurtboxes and Reach]]) ([[Hitbox Design]]).
- For blade-accurate hits, raycast between blade attachments each frame of the active window (RaycastHitbox style), with an overlap check at the start so targets the blade starts inside are not missed.
- Thrust links (a katana stab) get a narrow, deeper box (3 × 4 × 8).

## 4. VFX and sound
- **Trail:** Attachment0 at the guard, Attachment1 at the tip. Lifetime 0.10 to 0.15, `FaceCamera = false`, `WidthScale` 1 → 0.2, white head, element tail, `LightEmission` 1. Enable only between `TrailStart` and `TrailEnd` markers (Value `Blade`) and call `Trail:Clear()` before enabling ([[Dash and Movement Trails]]).
- **Slash card** on the finisher and crit only ([[Slash and Arc VFX]]).
- **On hit:** a thin slash line across the target plus small white sparks. On block or parry: a bright spark burst at the clash point ([[Weapon Trails and Impact VFX by Class]]).
- **Sound:** a bright, airy whoosh whose crack peaks on the hit marker, a sharp metallic bite, and a ringing "clang" tail on blocks. The parry gets a unique signature sound ([[Combat Sound Design]]).

## 5. Balance hooks
- The sword is your **control group**. Tune it first, then express every other class as multipliers on it, the way Deepwoken lists swing speed relative to the sword.
- A sword critical should guard-break or out-range a light weapon, but be slow enough (24 f or more) to parry on reaction.
- 1H vs 2H stances give swords build depth without new animations for every weapon (only the idle, block and M1 sets change).

## Common mistakes
- Easing into contact, so the blade slows at the target.
- Cutting with the flat: the edge isn't aligned to the arc.
- Sparse keys on a 150-degree arc, so the tip takes a shortcut.
- Trail left on during the wind-up (a sheet of trail under the blade).
- Procedural sway still writing the grip joint during attacks.
- Katana and sword sharing one chain, so the "precise vs sturdy" difference is lost.

## Checklist
- [ ] Tip path drawn per link, planes alternate.
- [ ] First visible motion on f1 to 2; hit frame f14 on links and f18 on the finisher (from the data rows), `CanChain` f20 / f20 / f24, with punishable end lag.
- [ ] Keys every 2 f through wide strikes; contact at peak speed.
- [ ] Grip joint locked during attack clips.
- [ ] Trail gated by markers and cleared before enabling.
- [ ] Hitbox about 6 × 5 × 7; thrusts narrower.
- [ ] Distinct parry, block and hit sounds.

## Related
[[Weapon Classes Overview]] · [[Weapon Swing Arcs]] · [[M1 Combo Chains]] · [[Heavy and Critical Attacks]] · [[Markers for Hitboxes and VFX]] · [[Block Parry and Dodge Animations]] · [[Weapon Rigging on R6]] · [[Weapon Trails and Impact VFX by Class]]

## Sources
- Deepwoken Wiki, Sword: https://deepwoken.fandom.com/wiki/Sword
- Deepwoken Wiki, Katana: https://deepwoken.fandom.com/wiki/Katana
- Deepwoken Wiki, Weapons (stances, swing speed reference): https://deepwoken.fandom.com/wiki/Weapons
- SpidersDW, Deepwoken weapon classes: https://www.youtube.com/watch?v=qEv_LVPkY5k
- "How to make WEAPON animations in ROBLOX STUDIO! [Moon Animator Tutorial]" (Action priority, Quint easing on the swing): https://www.youtube.com/watch?v=UURYhAVph5g
- "Every Strongest Battlegrounds Character and their Weaknesses" (Blade Master): https://www.youtube.com/watch?v=B3JeKLbSHrg
- DevForum, "(Not for beginners) Making advanced sword combat": https://devforum.roblox.com/t/not-for-beginners-making-advanced-sword-combat/1990745
- LihFolk Vault V2: "Weapon and Combat Animation" (swing phases, measured durations), "Held Weapons on Motor6D - Locking the Grip During Attacks"

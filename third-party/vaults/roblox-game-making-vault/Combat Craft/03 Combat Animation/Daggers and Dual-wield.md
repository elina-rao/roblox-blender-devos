---
tags: [combat-animation, weapons, dagger, dual-wield, twinblade, rapier, bleed, r6, deepwoken]
source_confidence: medium (Deepwoken stats and dual-wield rules documented on the wiki; frame targets rule of thumb; R6 rigging advice from the LihFolk vault)
updated: 2026-11-05
---
# Daggers and Dual-wield

> [!tldr]
> - Daggers are the **fastest, shortest, weakest-per-hit** blades. Deepwoken daggers swing at **1.2x** (the fastest in the game), range 6 to 6.5, posture 4, 0.5 s listed attack (documented). Players hold M1 and stay glued to the opponent (community).
> - Timing (rule of thumb): first visible motion on **frame 1**, **hit frame 11 f** on links (0.183 s, the floor and the server `hitTime` of 0.18 s) and **12 f** on the finisher (0.20 s), active **2 f**, link gap **15 f** between links and **23 f** into the finisher, with **0.15 s blockstun** (blocked links are a 0.10 s trap, the finisher a 0.25 s gap), often **5 to 6 links** instead of 4. Small arcs, mostly wrist-sized motion carried by the shoulder on R6.
> - Dual-wield doubles the **silhouette**, not the speed: alternate hands so every link reads as a new side. On R6 each blade needs its own Motor6D (Right Arm and Left Arm).
> - Hitbox: short (close tier, far edge **4.5 to 5.5 studs**: 5.0 on links, 5.5 on the finisher), so give daggers mobility, a lunge or a backstab bonus.
> - VFX and sound: thin, short trails (Lifetime **0.06 to 0.1 s**) or none, small sparks, quick high-pitched swishes. Keep hit-stop near zero or the speed fantasy dies.

Revised 2026-11-05: reach stated as the close tier, **4.5 to 5.5** (links 5.0, finisher 5.5), instead of "about 4 to 5"; M1 damage set to 2 / 2 / 2 / 2 / 3 (9.2 % scaled) from the string budget in [[Combat Balancing Numbers]] (conflicts 12 and 13 in [[Weapon Movesets - Full Data]]).
Revised 2026-11-05: link gap 15 to 20 f replaced with 15 f links and 23 f into the finisher plus 0.15 s blockstun, so blocked links are clearly a trap or a gap (jitter-band check from [[Frame Advantage and Pressure in Roblox Combat]]).
Revised 2026-11-05: "startup" now means the **hit frame**, at least 11 f (0.183 s), as defined in [[Weapon Classes Overview]]. The old 4 to 7 f "pose startup" was a contact frame earlier than the 0.18 s server hit; the blade still moves on frame 1, but contact and the `Hit` marker sit at 11 f (12 f on the finisher).
Revised 2026-11-05: dagger hitstun 0.41 / 0.63 → 0.41 / 0.42 / 0.45 / 0.69 s (6-hit: 0.41 / 0.42 / 0.45 / 0.49 / 0.74), from the 2026-11-05 decay rule in [[Stun Hitstun and Knockback]]: decay ×0.93 counts every landed hit, starter included, and every M1 chain stays a true combo after one starter hit; the old flat 0.41 dropped at link 3→4 after a starter.
Revised 2026-11-05: dual-wield joint names set to the vault convention: `WeaponGrip` (Right Arm → `BodyAttach`) plus the dual-wield exception `WeaponGripL` (Left Arm → `BodyAttachL`), replacing the `GripR` / `GripL` example; trail markers are `TrailStart` / `TrailEnd` with Value `Blade` or `BladeL` ([[Styl Weapon Recipe Book]], inconsistencies 3 and 4).

Labels: **Documented** · **Measured** · **Rule of thumb** · **Unverified**.

## 1. Role and variants

| Variant | Speed | Reach | Damage / posture | Identity |
|---|---|---|---|---|
| Single dagger (Deepwoken light) | 1.2x | 6 to 6.5 | 16 / 4 (Central Dirk) | Fastest strings, close pressure |
| Dual daggers / dual wield | Similar | Short | Same per hit, alternating hands | Visual flurry, no 2H posture bonus |
| Rapier (Deepwoken light) | 1.06x | 8, Lunge | 13 / 4 | Sword reach with dagger dexterity; flurry critical; riposte after a parry |
| Twinblade (Deepwoken medium) | 1x | 7 | 15 / 4, **30 % chip** | Spinning double-ended blade, pressure through block |

Documented Deepwoken rules:
- Light weapons are locked one-handed.
- **Dual wield** is treated as one-handed for posture (no +10 % 2H bonus) but, like 2H, it can't use an offhand.
- **Bleed** on some weapons adds damage ticks (about 15 % extra in under a second) and extra blood loss.
- Rapiers **riposte**: a weapon attack within 1 s of a parry adds a second hit worth 25 % of the damage.

## 2. Animation craft

### Stance
Low and forward, weight on the balls of the feet, blade reversed (ice-pick grip) or forward. Dual daggers: one blade forward, one back by the hip, so the next link can come from the other side.

### The flurry chain (60 fps, rule of thumb)

| Link | Motion | First visible motion | Hit frame (startup) | Active | Notes |
|---|---|---|---|---|---|
| 1 | Forward slash, right | f1 | 11 | 2 | Small arc (60 to 90 degrees) |
| 2 | Backhand or left-hand slash | f1 | 11 | 2 | Opposite side |
| 3 | Stab | f1 | 11 | 2 | A line, not an arc; good for silhouette change |
| 4 | Cross slash, both blades (dual) | f1 to 2 | 11 | 2 to 3 | Two trails at once |
| 5 (finisher) | Spinning cut, kick or reverse-grip drive | f1 to 3 | 12 | 3 | Knockback or bleed proc; the bigger wind-up reads in the first frames, not in a later hit |

Daggers don't get speed from an earlier hit: every class contacts at 11 f or later. They get it from the **15 f link gap**, the 1 f pop that shows the input instantly, and a strike that covers its arc in 2 frames after a short coil.

Link timing on the server (rule of thumb, [[M1 Combo System]] and [[Combat Balancing Numbers]]): hit at 0.18 s on links, 0.20 s on the finisher; next link after 15 f (0.25 s), 23 f (0.38 s) into the finisher; blockstun 0.15 s; hitstun 0.41 / 0.42 / 0.45 s on links 1–3 and 0.69 s on the hit before the finisher (6-hit chain: 0.41 / 0.42 / 0.45 / 0.49 / 0.74 s), so the string stays a true combo after one starter hit with ×0.93 decay ([[Stun Hitstun and Knockback]]).

| Blocked step | Gap on block | Verdict vs a 0.18 s M1 |
|---|---|---|
| 1→2, 2→3, 3→4 | 0.25 + 0.18 − 0.18 − 0.15 = **0.10** | Trap by 0.08: mashing loses |
| 4→finisher | 0.38 + 0.20 − 0.18 − 0.15 = **0.25** | Gap by 0.07: the defender's turn |

The 11 f hit frame and the 0.18 s server hit are the same moment: 11 f = 0.183 s, the first 60 fps frame at or after the vault's `FastestM1Startup` ([[Combat Balancing Numbers]]). A dagger hit under 11 f means lowering that constant and re-checking every chain.

### Speed without mush
- **Small arcs, crisp holds.** Daggers look fast when each cut is short and stops cleanly for 1 to 2 frames, not when everything blurs.
- **Torso still matters.** Even a dagger slash needs 15 to 30 degrees of torso yaw, or it looks like waving.
- **Alternate height and side** every link so a defender sees distinct shapes.
- **Footwork:** small steps of 0.3 to 0.8 studs per link (velocity, see [[Root Motion vs Velocity in Roblox]]). Daggers live inside the opponent's reach.

### R6 specifics
- Each blade sits on its own Motor6D ([[Weapon Rigging on R6]]): **`WeaponGrip`** (Right Arm → `BodyAttach`), the same joint every class uses, and the dual-wield exception **`WeaponGripL`** (Left Arm → `BodyAttachL`). The second root needs its own part name because poses are named after the part they move. Keep both names identical in the animation rig and the game, and key both grips on every key column ([[Styl Weapon Recipe - Dagger]]).
- Reverse grip is just a different `C1` on the grip joint. Put it in the motor's offset once; don't change it per clip.
- A twinblade is one part on the Right Arm motor, spun by the shoulder and torso. For fast spins, a marker can trigger a code-driven spin on every client (LihFolk's staff-spin pattern).

## 3. Hitbox and reach
- Box about **4 × 5 × 4.5** studs, 2.75 ahead on links (far edge 5.0); the finisher's 4.5 × 5 × 5 box sits 3 ahead (far edge 5.5). Both stay inside the close tier, 4.5 to 5.5 ([[Hitboxes vs Hurtboxes and Reach]], [[Hitbox Design]]).
- Damage per link **2 / 2 / 2 / 2, finisher 3** (11 raw, 9.2 % HP after ×0.92 scaling, inside the 8–12 % string target in [[Combat Balancing Numbers]]). Daggers lose HP-per-second to fists (6.9 vs 8.4 % HP per second of string) and win on chip (10 %) and trap links instead.
- One sample per link is enough because active windows are 2 f.
- Optional **backstab** rule: a dot-product check on the target's look vector for bonus damage. Telegraph it with a different sound.

## 4. VFX and sound
- **Trails:** very thin (attachments 1 to 1.5 studs apart), Lifetime 0.06 to 0.1, switched by `TrailStart` / `TrailEnd` (Value `Blade` or `BladeL` for the left blade), or skip trails and use tiny slash cards. With dual blades, two long trails turn into noise ([[Weapon Trails and Impact VFX by Class]]).
- **Impact:** small white sparks and a thin slash line; bleed procs get their own small burst (stylised, see the gore note in the VFX note).
- **Sound:** quick, high-pitched swishes (60 to 120 ms) from a bag of 4 to 5 takes with ±5 % pitch, so a fast string doesn't phase. Light, sharp bites ([[Combat Sound Design]]).
- **Hit-stop:** 0 to 1 f per link; cap total hit-stop per second or a fast string feels laggy ([[Hit-Stop and Impact Frames]]).

## 5. Balance hooks
- Short reach is the cost. Never give daggers sword-length hitboxes.
- Low posture means daggers are **hard to parry but easy to block** (Deepwoken community). Give them chip damage or bleed so blocking isn't a full answer.
- Fast strings are the most latency-sensitive. Test at 150 ms and raise hitstun slightly if chains drop.
- Watch hits per second against damage per hit. Five links at 0.3 s each can out-damage a greatsword if numbers drift (the 2026-11-05 budget: dagger string 9.2 %, greatsword 13.6 %).

## Common mistakes
- Arcs as big as a sword's, which makes daggers look like small swords.
- No holds, so the flurry reads as one blur.
- Two long trails on dual daggers.
- Identical left and right links (mirrored without re-posing).
- Per-hit hit-stop at sword values.
- Both blades on one Motor6D, so the off-hand blade can't move independently.

## Checklist
- [ ] First visible motion on f1; hit frame 11 f on links, 12 f on the finisher (matching the server `hitTime`); 5 to 6 links allowed.
- [ ] Link gaps 15 f / 23 f into the finisher with 0.15 s blockstun (trap, then gap).
- [ ] Arcs 60 to 90 degrees with 1 to 2 f holds.
- [ ] Each blade on its own named Motor6D.
- [ ] Hitbox about 4 deep; mobility or lunge compensates.
- [ ] Thin, short trails or cards; sound bags with pitch variance.
- [ ] Hit-stop near zero; total hit-stop capped.
- [ ] Bleed, chip or backstab gives the class a reason beyond speed.

## Related
[[Weapon Classes Overview]] · [[M1 Combo Chains]] · [[Weapon Swing Arcs]] · [[Status Effects]] · [[Dodge Dash and I-frames]] · [[Weapon Rigging on R6]]

## Sources
- Deepwoken Wiki, Daggers: https://deepwoken.fandom.com/wiki/Dagger
- Deepwoken Wiki, Rapiers (riposte rule): https://deepwoken.fandom.com/wiki/Rapier
- Deepwoken Wiki, Weapons (dual wield stance, bleed): https://deepwoken.fandom.com/wiki/Weapons
- Deepwoken Wiki infoboxes: [Central Dirk](https://deepwoken.fandom.com/wiki/Central_Dirk), [Champion's Dagger](https://deepwoken.fandom.com/wiki/Champion%27s_Dagger), [Apprentice Rapier](https://deepwoken.fandom.com/wiki/Apprentice_Rapier), [Iron Twinblade](https://deepwoken.fandom.com/wiki/Iron_Twinblade)
- SpidersDW, Deepwoken weapon classes (dagger fastest, hold M1, range nerf): https://www.youtube.com/watch?v=qEv_LVPkY5k
- DevForum, "How to animate Tool Parts (Guns, Knifes etc.)": https://devforum.roblox.com/t/how-to-animate-tool-parts-guns-knifes-etc/359484
- LihFolk Vault V2: "Weapon and Combat Animation" (marker-driven weapon tricks), "Custom Rigs - Weapons and Props"

---
tags: [combat-animation, weapons, greatsword, greataxe, greathammer, heavy, hyperarmor, posture, r6, deepwoken]
source_confidence: medium (Deepwoken heavy rules documented on the wiki; weight craft from animation tutorials; frame targets rule of thumb)
updated: 2026-11-05
---
# Greatswords and Heavy Weapons

> [!tldr]
> - Heavies are the **slow, long, guard-breaking** class. Deepwoken heavies swing at **0.8 to 0.85x**, list a 0.9 s attack plus **0.1 s extra endlag**, and deal roughly double the sword's posture (greatsword 9, great maul 10, vs sword 5). They take **−15 % aerial damage** and gain **hyperarmor** on the next light attack after a parry (documented).
> - Timing (rule of thumb): startup **14 to 22 f**, active **4 to 6 f**, link gap **39 f** with **0.35 s blockstun** (every blocked link leaves a clear 0.30 s gap, 0.40 s before the finisher), finisher or crit **24 to 45 f** startup with a long, punishable recovery.
> - Weight = **delay + effort**. The body moves first and the weapon lags behind it; the blade drags, embeds or bounces at the end. Show the cost of stopping the mass.
> - Hitbox: wide and deep (about **7 × 6 × 8 studs**). Longer active windows need 2 to 3 samples.
> - VFX and sound: wide, heavier trail (Lifetime **0.18 to 0.3 s**), ground dust and debris on slams, longer hit-stop (**5 to 9 f**), low-pitched whoosh and a deep body layer.

Revised 2026-11-05: M1 damage 7 / 7 / 7 / 10 → **3.5 / 3.5 / 3.5 / 5** (13.6 % scaled, inside the greatsword's own 11–14 % string target, [[Combat Balancing Numbers]]); M1 posture 18 kept as the heavy-class top of the blocked-M1 band, now written into [[Block Parry and Posture]] (conflicts 13 and 15 in [[Weapon Movesets - Full Data]]).
Revised 2026-11-05: link gap 38 to 50 f replaced with 39 f and 0.35 s blockstun, so every blocked link is clearly a gap (jitter-band check from [[Frame Advantage and Pressure in Roblox Combat]]).
Revised 2026-11-05: punish rule now states the vault margin (≤ −0.23 s on the last active frame) from [[Combat Balancing Numbers]] instead of "more than the fastest M1 startup".
Revised 2026-11-05: greatsword hitstun 0.82 / 0.98 → 0.82 / 0.88 / 1.07 s. Link 3's 0.98 failed decay even on a raw string (0.98 × 0.93² = 0.848 < 0.85, conflict 1 in [[Weapon Movesets - Full Data]]); the new values follow the 2026-11-05 decay rule in [[Stun Hitstun and Knockback]]: decay ×0.93 counts every landed hit, starter included, and every M1 chain stays a true combo after one starter hit.
Revised 2026-11-05: the 0.3–0.6 stud hip drop is for **full-body** clips only (heavy, critical, running and aerial). Upper-body M1 clips leave the hips unkeyed, so a RootJoint drop sinks the feet: cap M1 drops at **0.15 studs below the stance** ([[Styl Weapon Recipe - Greatsword]], inconsistency 12 in [[Styl Weapon Recipe Book]]).

Labels: **Documented** · **Measured** · **Rule of thumb** · **Unverified**.

## 1. The heavy family

| Type (Deepwoken) | Damage type | Character | Distinguishing rule |
|---|---|---|---|
| Greatsword | Slash | Wide cleaving arcs, the "big sword" fantasy | Darksteel Greatsword: 26 dmg, posture 9, range 9, 0.8x (documented) |
| Greataxe | Slash | Long haft, reach on the head | Battleaxe: 20 dmg, posture 6, range 8, 0.83x (documented) |
| Greathammer | Blunt | Highest posture damage in the game | Great Maul: 25 dmg, posture 10, range 9, 0.85x (documented) |
| Greatcannon | Mixed | Heavy firearm | Not researched here |

Shared heavy rules (documented): locked two-handed until 40 HVY, −15 % aerial damage, hyperarmor on the next light after a parry, 0.1 s extra endlag on M1s.

Community play notes (patch-dependent): heavies have big range and very strong uppercuts. Greathammers are played aggressively with feints and mantra-feints to break guards. Heavies were considered weak as a class at the time of the video, and players leaned on their strongest critical attacks.

In battlegrounds games the heavy role shows up as a character instead: TSB's bat user has the **slowest M1 swing rate** in the game, and JJS's axe user Mei Mei is a bruiser who hits extremely hard but is punishable on block (community).

## 2. Animation craft: selling weight

### The weight formula
A heavy-weight animation tutorial breaks weight into two parts:
1. **How heavy the object is**, shown by the **delay** before it gets moving and the resistance while it moves.
2. **How strong the character is**, shown by **how quickly** they overcome that delay.
Strong characters still have to show the effort first; skipping the effort makes a boulder look like foam. The force travels **from the core outwards**: back, then shoulders, then arms.

### Heavy swing phases (60 fps, rule of thumb)

| Phase | Frames | What happens |
|---|---|---|
| Lift / load | 8 to 14 | Hips drop 0.3 to 0.6 studs on full-body clips (upper-body M1s: at most 0.15 below the stance), torso coils 45 to 90 degrees, weapon goes over the shoulder or low behind |
| Moving hold | 4 to 8 | Tiny drift; the telegraph pose players read |
| Strike | 3 to 6 | Body leads by 1 to 2 f; the weapon accelerates into contact (ease in or linear) |
| Impact / embed | 2 to 6 | Blade bites the ground or stops dead; add hit-stop on top at runtime |
| Recovery | 20 to 35 | Drag the weapon back up; this is the punish window |

M1 chain timing on the server (rule of thumb, [[M1 Combo System]] and [[Combat Balancing Numbers]]): 4 hits, hit at 0.30 s on links and 0.40 s on the finisher, next link after 39 f (0.65 s), blockstun 0.35 s, hitstun 0.82 / 0.88 / 1.07 s (link 3 is the hit before the finisher), so the chain stays a true combo after one starter hit with ×0.93 decay ([[Stun Hitstun and Knockback]]). Damage **3.5 / 3.5 / 3.5, finisher 5** (15.5 raw, 13.6 % HP after ×0.92 scaling): the greatsword has its own string target of 11–14 % in [[Combat Balancing Numbers]] because its string takes 2.35 s (fists 1.24 s) and every blocked link gives a turn, so it still deals the least HP per second of string (5.8 %). Posture 18 per blocked link (finisher 25) is the heavy-class top of the blocked-M1 band in [[Block Parry and Posture]].

| Blocked step | Gap on block | Verdict vs a 0.18 s M1 |
|---|---|---|
| 1→2, 2→3 | 0.65 + 0.30 − 0.30 − 0.35 = **0.30** | Gap by 0.12 |
| 3→finisher | 0.65 + 0.40 − 0.30 − 0.35 = **0.40** | Gap by 0.22 |

Every blocked greatsword link is a turn for the defender, if they are in range: the greatsword lives in the mid tier (7.5 to 8.5 studs), outside fists and daggers. Hyperarmor on a link (after a parry) is what lets it swing through that turn.

### Weight cues that work on R6
- **Body before weapon.** Torso and hips arrive at the strike pose 1 to 2 frames before the arm does. The weapon lags because it is heavy.
- **Drop the hips.** RootJoint down 0.3 to 0.6 studs on the load and the impact of **full-body** clips (heavy, crit), which key the legs too. On **upper-body M1 clips** cap the drop at **0.15 studs below the stance**: the hips are unkeyed there, so a deeper RootJoint drop pushes the feet into the floor ([[Styl Recipe Book]], deep crouches). Sell M1 weight with torso pitch and the coil instead.
- **Follow-through you can't cancel.** The weapon carries 30 to 90 degrees past contact and the character has to fight it to a stop.
- **Embed or bounce.** A greatsword that hits the floor stays for 2 to 6 f; a hammer bounces slightly. Both sell mass.
- **Long pommels need room.** Keep the hands further from the body in clips and make overhead or drive poses one-handed with the off hand out, or the pommel stabs the hip (LihFolk QA findings).
- **Carry pose:** blade on the shoulder or dragged behind. A dragged blade can spawn sparks and scrape sound while running.

### Hyperarmor and crits
- Hyperarmor (the attacker isn't flinched by hits) must be **visible**: a body flash, a tint or a "grit" pose. Otherwise the defender thinks their hit didn't register.
- Heavy crits need a **readable silhouette change in the first 6 to 8 f** and a 24 to 45 f startup ([[Heavy and Critical Attacks]]).

## 3. Hitbox and reach
- Box about **7 × 6 × 8 studs**, centred about 4 studs ahead ([[Hitbox Design]]).
- Sample it 2 to 3 times across a 4 to 6 f active window; dedupe hits per swing.
- Overhead slams: a box plus a small radius (2 to 4 studs) at the impact point for the shockwave.
- Wide sweeps can cover 180 degrees in front, but **never behind** unless it's a telegraphed spin.

## 4. VFX and sound
- **Trail:** wider attachment spacing (the whole blade), Lifetime 0.18 to 0.3, `WidthScale` 1 → 0.4, a darker body colour so it reads as heavy rather than sharp ([[Weapon Trails and Impact VFX by Class]]).
- **Impact:** dust ring, ground cracks or debris on slams ([[Ground Debris and Craters]], [[Shockwaves and Rings]]), a short camera shake for the attacker ([[Camera Shake]]).
- **Hit-stop:** 5 to 9 f on M1 hits, longer on crits ([[Hit-Stop and Impact Frames]]).
- **Sound:** a slow, low whoosh that starts during the load (it's part of the telegraph), a deep body layer pitched down, debris or ground rumble tails. Block sounds should be heavier than a sword clang.

## 5. Balance hooks
- Heavies must be **minus on block** by at least the fastest M1 startup plus 0.05 s (≤ −0.23 s), checked on the **last** active frame, unless the move guard-breaks ([[Combat Balancing Numbers]]).
- Blocked greatsword M1 links are **gaps, never traps** (0.30 / 0.40 s against a 0.18 s M1). A trap would need about 0.53 s of blockstun, which turns block into a lockdown.
- Posture is the heavy's real damage. A heavy that does high HP damage **and** breaks guards **and** has hyperarmor on every swing has no counterplay.
- Deepwoken's parry rule is elegant here: the more posture an attack would deal, the more posture the attacker takes back if it gets parried (community guide). It turns heavy offence into a risk.
- Aerial penalty (−15 %) keeps heavies grounded and stops them out-doing light weapons in air combos.

## Common mistakes
- Simply slowing down a sword animation. Slow is not heavy; delay plus effort plus momentum is heavy.
- Arm-led swings with the torso static.
- Weapon stops dead with no drag, embed or bounce.
- Invisible hyperarmor.
- Heavy M1s that are safe on block, so nobody bothers to parry.
- Huge hitboxes that also hit behind the character.

## Checklist
- [ ] Startup 14 to 22 f on M1s, 24 to 45 f on crits; telegraph pose readable.
- [ ] Hips drop on load and impact (0.3–0.6 on full-body clips, ≤ 0.15 below the stance on upper-body M1s); body leads the weapon.
- [ ] Follow-through, embed or bounce present.
- [ ] Hitbox 7 × 6 × 8, sampled 2 to 3 times, frontal only.
- [ ] Hyperarmor visibly marked.
- [ ] Minus on block (automated check), aerial penalty set.
- [ ] Low whoosh starts during the load; heavier block sound.

## Related
[[Weapon Classes Overview]] · [[Heavy and Critical Attacks]] · [[Weapon Swing Arcs]] · [[Anticipation Contact Follow-through]] · [[Block Parry and Posture]] · [[Knockback Feel]] · [[Combat Balancing Numbers]]

## Sources
- Deepwoken Wiki, Greatswords: https://deepwoken.fandom.com/wiki/Greatswords
- Deepwoken Wiki, Greathammers: https://deepwoken.fandom.com/wiki/Greathammers
- Deepwoken Wiki, Greataxes: https://deepwoken.fandom.com/wiki/Greataxes
- Deepwoken Wiki infoboxes: [Darksteel Greatsword](https://deepwoken.fandom.com/wiki/Darksteel_Greatsword), [Battleaxe](https://deepwoken.fandom.com/wiki/Battleaxe), [Great Maul](https://deepwoken.fandom.com/wiki/Great_Maul)
- Deepwoken Wiki, Weapons (stances, endlag): https://deepwoken.fandom.com/wiki/Weapons
- SpidersDW, Deepwoken weapon classes: https://www.youtube.com/watch?v=qEv_LVPkY5k
- "Animating HEAVY Weight (Objects, Punches, Throwing)": https://www.youtube.com/watch?v=ZYKAMCZq2UI
- "Greatsword Animation [ROBLOX]" (short showcase, no commentary): https://www.youtube.com/watch?v=bV3NEMOHI6Y
- itemlevel, Deepwoken heavy weapon guide: https://itemlevel.net/deepwoken-heavy-weapon-guide-combos-instant-uppercut/
- LihFolk Vault V2: "Weapon and Combat Animation" (long pommel QA rules)

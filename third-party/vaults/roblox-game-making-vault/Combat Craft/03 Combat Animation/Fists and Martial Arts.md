---
tags: [combat-animation, weapons, fists, martial-arts, kicks, grabs, r6, deepwoken, tsb]
source_confidence: medium (structure from battlegrounds and Deepwoken community sources; frame numbers rule of thumb anchored to existing vault tables)
updated: 2026-11-05
---
# Fists and Martial Arts

> [!tldr]
> - Fists are the **fast, short, hard-to-read** class. There is no blade to show the arc, so the punch is read from the torso and the shoulder alone. Deepwoken players call fist animations hard to read for exactly this reason, and fists have almost no endlag.
> - Timing (rule of thumb, 60 fps): first visible motion on **frame 1 to 2** (a pose pop), **hit frame 11 to 13 f** (0.18 to 0.22 s, the server `hitTime`), active **2 to 3 f**, link gap **18 f** between links and **21 f** into the finisher (minGap 0.34 s = 20.4 f, rounded up to the first frame at or after it; blocked links are then a clear trap or a clear gap; [[M1 Combo System]]). Finisher: a kick, an uppercut or a two-hand hammer with its hit frame at **16 to 20 f** (18 f = the 0.30 s server finisher hit).
> - Weight comes from the **whole body**: hips turn before the shoulder, the shoulder before the fist. Use kicks to change the silhouette, since R6 arms are short and punches look alike.
> - Hitbox: about **4.5 × 5 × 5 studs**, 3 studs ahead. Short reach is the weakness, so give fists a gap-closer or a fast dash-M1.
> - VFX and sound: no trail on most punches, a **white impact burst plus a short shock ring**, a dull "thump" body layer. Save smears for the finisher.

Revised 2026-11-05: link gap changed from 18 to 22 f to 18 f between links and 20 f into the finisher, matching [[M1 Combo System]], because blocked gaps near the 0.18 s M1 are decided by jitter ([[Frame Advantage and Pressure in Roblox Combat]]).
Revised 2026-11-05: "startup" now means the **hit frame**, at least 11 f (0.183 s), as defined in [[Weapon Classes Overview]]; the old 5 to 8 f M1 and 10 to 16 f finisher values were contact frames earlier than the server hit times. The punch still **moves** on frame 1 to 2; only the contact moved.
Revised 2026-11-05: the finisher gap is written **21 f**: minGap stays 0.34 s, and frame columns now always round up to the first 60 fps frame at or after the data time (0.34 × 60 = 20.4), the rule used for the sword's 0.32 s = 20 f ([[Weapon Movesets - Full Data]], [[Styl Weapon Recipe Book]] inconsistency 1).

Labels: **Documented** · **Measured** · **Rule of thumb** · **Unverified**.

## 1. What makes fists different

| Axis | Fists vs the sword baseline | Why |
|---|---|---|
| Speed | Fastest class, tied with daggers at the 11 f hit-frame floor (Deepwoken cestus swings at 1.11x, documented) | Less mass to move |
| Reach | Shortest (Deepwoken cestus range 6 vs sword 8, documented) | The arm is the weapon |
| Damage | Lower per hit (cestus 13.5 vs sword 18, documented) | Paid back in hits per second |
| Posture | Similar to a sword in Deepwoken (5) | Blunt hits still push guards |
| Readability | Lowest: no blade, no trail | The defender reads the body, not the weapon |
| Endlag | Almost none (community guide) | Lets hitstun combos flow |

Deepwoken treats fists as **several martial-arts styles** in one class. Each style changes the M1 animations and the critical (for example a leg-sweep critical that ragdolls, or a two-kick critical). Swapping style has an 8 s cooldown (documented). That is a cheap way to get variety: one weapon class, several animation sets.

## 2. Animation craft on R6

### Stance
Fists up near the head line, lead hand forward, torso yawed 15 to 35 degrees to present the lead shoulder. See [[Combat Idle and Stances]] for the full stance table.

### The punch chain (60 fps, rule of thumb)

| Link | Motion | First visible motion | Hit frame (startup) | Active | Notes |
|---|---|---|---|---|---|
| M1 1 | Lead jab | f1 | 11 | 2 | Pop a 1 f anticipation pose so input feels instant, then a coil that holds until the strike |
| M1 2 | Rear cross | f1 to 2 | 11 to 12 | 2 to 3 | Torso yaw 40 to 60 degrees through |
| M1 3 | Hook or body shot | f1 to 2 | 12 to 13 | 2 to 3 | Change height to change the silhouette |
| M1 4 (finisher) | Spin kick, knee or two-hand hammer | f1 to 3 | 16 to 20 (18 = 0.30 s server hit) | 3 to 5 | Knockback or ragdoll; end lag 30 to 45 f |

"First visible motion" is the anticipation pop that shows the input was accepted (Sakurai's pose-skip idea in [[Combat Animation Timing]]). The **hit frame** is where the `Hit` marker sits and must match the server `hitTime` in [[M1 Combo System]]. Fill the frames between them with the coil and a fast strike: the strike itself (pose A to pose B) is still only 2 to 3 frames.

### Weight without a weapon
- **Drive from the core.** Weight is the delay before a mass gets moving plus the effort to move it. For a punch the "mass" is the body: plant, turn the hips, then the shoulder, then the arm (a heavy-weight animation tutorial makes the same point with throws).
- **Few frames between wind-up and contact.** Power reads as a short gap between the coiled pose and the contact pose. Two or three frames is enough for a jab; the rest of the 11 f before contact is the pop and the coil, not a slow swing.
- **Overshoot the contact.** The fist passes 0.5 to 1 stud beyond the target point and the torso keeps rotating 10 to 20 degrees after it.
- **Kicks for silhouette.** R6 legs are single blocks with no knee, so kicks are leg swings driven by the hip joint plus a big torso lean back. Lean the torso 20 to 35 degrees away from the kick.

### R6 limits
- No elbows or wrists. A hook is a shoulder rotation plus torso yaw. Hide the straight arm with speed and a short hold on contact.
- Punches mirror badly: re-pose the second link so the lead foot and eye line make sense.

## 3. Hitbox and reach
- Box about **4.5 × 5 × 5** studs centred 3 studs ahead ([[Hitbox Design]]). Generous depth hides latency.
- Kicks get a slightly longer box (5 to 6 deep) as their reward for a slower startup.
- Grabs (Hero Hunter style in TSB) use a small box at hand height and a short active window (2 to 4 f), and they beat block.

## 4. VFX and sound
- **No blade trail.** If you want a streak, use a very short, thin trail on the fist (Lifetime 0.05 to 0.08) for finishers only.
- **Impact:** white-core burst, short shock ring, and dust for blunt hits ([[Weapon Trails and Impact VFX by Class]], [[Anime Impact VFX Anatomy]]).
- **Sound:** short whoosh (80 to 150 ms), a sharp transient, a dull low "thump" body. Kicks get a deeper body than jabs ([[Combat Sound Design]]).
- **Hit-stop:** 0 to 2 f on M1s, 4 to 6 f on the finisher ([[Hit-Stop and Impact Frames]]).

## 5. Balance hooks
- Fast fists must not also have long reach. Give them a gap-closer with a cooldown instead.
- Low endlag makes fists great at extending combos. Cap combos with hitstun decay ([[Combo Scaling Resets and Air Combos]]).
- If fists read too poorly at high ping, add a tiny wind-up pose or a faint fist trail. Readability is a balance lever.

## Common mistakes
- Arm-only punches with a static torso.
- All four links at the same height and plane, so they look like one loop.
- A long trail on every jab, which hides the fist and costs draw calls.
- Giving fists both the fastest startup and a sword-length hitbox.
- Kicks that keep the torso upright (they look weightless).

## Checklist
- [ ] First visible motion on f1 to 2; hit frame 11 to 13 f on M1s (matching the server `hitTime`); finisher hit at 16 to 20 f, visibly bigger and slower.
- [ ] Hips lead, shoulder follows, fist last; overshoot on contact.
- [ ] At least one kick or two-hand strike per chain for silhouette change.
- [ ] Hitbox about 4.5 × 5 × 5, kick slightly longer.
- [ ] Impact burst and thump sound; trails only on the finisher.
- [ ] Chain tested at 150 ms ping.

## Related
[[Weapon Classes Overview]] · [[M1 Combo Chains]] · [[Combat Animation Timing]] · [[Anticipation Contact Follow-through]] · [[Posing and Silhouette on R6]] · [[Hit Reactions and Stun]] · [[The Strongest Battlegrounds Combat Breakdown]]

## Sources
- Deepwoken Wiki, Fists (styles, style swap cooldown): https://deepwoken.fandom.com/wiki/Fists
- Deepwoken Wiki, Iron Cestus (stats): https://deepwoken.fandom.com/wiki/Iron_Cestus
- SpidersDW, Deepwoken weapon classes (fists hard to read, no endlag): https://www.youtube.com/watch?v=qEv_LVPkY5k
- "Every Strongest Battlegrounds Character and their Weaknesses" (fist and martial-arts characters): https://www.youtube.com/watch?v=B3JeKLbSHrg
- "Animating HEAVY Weight (Objects, Punches, Throwing)": https://www.youtube.com/watch?v=ZYKAMCZq2UI
- MonkeyDev, "How to make PUNCH animations in Roblox Studio (Moon Animator)": https://www.youtube.com/watch?v=WZyvOpIiaYE

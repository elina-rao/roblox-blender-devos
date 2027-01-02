---
tags: [combat-animation, weapon, swing, arcs, sword, katana, r6, trails]
source_confidence: medium (arc and smear practice well established; speeds measured in one reference project)
updated: 2026-11-05
---
# Weapon Swing Arcs

> [!tldr]
> - A swing is an **arc traced by the blade tip**, not a pose change. Plan the tip's path first, then pose the body to drive it.
> - On R6 the blade is driven by **RootJoint yaw + shoulder rotation + the grip angle**. The torso supplies the big arc; the shoulder supplies the snap.
> - **Strike frames are few and fast** (2 to 4 f at 60 fps). Sample them densely (key every 1 to 2 frames) or Roblox's joint interpolation can cut the corner of a wide arc.
> - **Trails and smear meshes** draw the arc for everyone else. Gate them with markers to the strike frames only.
> - Heavier weapons: longer wind-up, more torso, more follow-through, the blade dragging or embedding at the end.

Revised 2026-11-05: trail marker convention spelled out (`TrailStart` / `TrailEnd`, Value `Blade` or `BladeL`, `Trail:Clear()` first), the one pair used across the vault (inconsistency 3 in [[Styl Weapon Recipe Book]]).

## Planning the arc

1. **Pick the plane:** horizontal, diagonal down (most readable from behind), rising, vertical overhead, or thrust (a line, not an arc).
2. **Draw the tip path** from the wind-up pose to past the target (overshoot 30 to 90 degrees beyond contact for cuts).
3. **Contact point** in the middle of the arc, where tip speed peaks.
4. **Alternate planes** across the chain: diagonal down, then rising back-hand, then horizontal, then overhead finisher.

New Frame Plus on Link's jab: the twist runs from the planted foot through the hips and shoulders before the sword arm whips, and a bright smear makes the arc clear on the strike frame.

## Driving the arc on R6

| Lever | Share of the arc (rule of thumb) | Notes |
|---|---|---|
| RootJoint yaw | 40 to 60 % | Wind-up yaw 30 to 60 degrees away, strike 30 to 60 degrees through |
| Shoulder rotation | 30 to 50 % | Starts 1 to 2 f after the torso (overlap), stops after it |
| Grip angle (weapon Motor6D or tool grip) | 10 to 20 % | Wrist-like snap; angle the edge into the cut |
| Root travel (step) | Extra reach | 0.5 to 2 studs via velocity |

**Weapon rigging:** animate the weapon as its own part connected by a Motor6D to the arm (a standard DevForum approach for animating tool parts), so the blade angle is keyable. A fixed tool grip can't "flick".

## Speeds and sampling

- The LihFolk reference project cites blade speeds at impact of **1,000 to 2,000 degrees/s** (measured) and caps sustained arm speed outside cuts at 2,200 to 2,600 degrees/s.
- It sampled strike segments every **0.035 to 0.045 s** (about every 2 to 3 frames at 60 fps) instead of 0.1 s so the arc survived interpolation.
- Practical rule: on wide arcs (over 120 degrees), place a key at least every 2 frames through the strike. Roblox interpolates each joint's rotation independently, and sparse keys make the tip travel on a flatter, shorter path than you drew.

## Weight classes (rule of thumb, 60 fps)

| Class | Wind-up | Strike | Follow-through | Feel |
|---|---|---|---|---|
| Dagger or fist weapon | 4 to 8 | 2 | 10 to 14 | Snappy, small arcs |
| Katana or sword | 6 to 12 | 2 to 3 | 14 to 20 | Clean wide arcs, quick re-sheathe or carry |
| Spear | 8 to 14 | 2 to 4 (thrust) | 14 to 22 | Lines and sweeps; root travel matters |
| Greatsword or hammer | 14 to 24 | 3 to 5 | 22 to 35 | Body leads; the blade drags and embeds |

## Trails and smears

- `Trail` between two attachments on the blade (base and tip). Enable it only from `TrailStart` to `TrailEnd` markers (Value `Blade`, `BladeL` for an off-hand blade; call `Trail:Clear()` before enabling). These are the project's only trail marker names; older notes said `TrailOn` / `TrailOff` (renamed 2026-11-05, [[Markers for Hitboxes and VFX]]). Lifetime 0.1 to 0.2 s for M1s, longer for heavies.
- **Smear mesh:** a curved slash mesh spawned along the arc for 2 to 4 frames. It reads even for bystanders whose replication skipped the wind-up.
- Restraint: smears stay fresh when used sparingly (a common animation guidance point). Save the big ones for finishers and crits.
- Anime look: DBFZ uses speed lines and Guilty Gear uses solid stretched shapes for smears (New Frame Plus). Pick one language for your game. See [[Anime Impact VFX Anatomy]].

## Common mistakes

- Arm-only swings with a static torso.
- Easing into contact, so the blade slows at the target and looks like it bounces off air.
- Sparse keys on a wide arc, so the tip cuts the corner.
- Trails always on, so idle sways leave streaks and the strike stops reading.
- Blade edge not aligned to the cut direction (cutting with the flat).
- Weapon hidden behind the torso at contact from the player's camera.

## Checklist

- [ ] Tip path drawn; contact at peak speed
- [ ] Torso leads, shoulder follows by 1 to 2 f, grip snaps last
- [ ] Keys every 2 frames or fewer through wide strikes
- [ ] Trail or smear gated to strike frames with markers
- [ ] Planes alternate across the chain
- [ ] Edge alignment and visibility checked from the back camera

## Related
[[Combat Animation MOC]] · [[M1 Combo Chains]] · [[Markers for Hitboxes and VFX]] · [[Posing and Silhouette on R6]] · [[Anime Impact VFX Anatomy]] · [[Hitbox Design]]

## Sources
- New Frame Plus, Smash Bros Link breakdown (twist chain, smear, follow-through): https://www.youtube.com/watch?v=3kTYazhO3fs
- New Frame Plus, Guilty Gear Xrd and DBFZ (smear styles): https://www.youtube.com/watch?v=kZsboyfs-L4
- DevForum, "How to animate Tool Parts (Guns, Knives etc.)": https://devforum.roblox.com/t/how-to-animate-tool-parts-guns-knifes-etc/359484/1
- CG Wire, "How Smear Frames Enhance Animation": https://blog.cg-wire.com/smear-frames/
- LihFolk Vault V2: "Combat Animation Craft" (blade speeds, sampling interval, trail markers), "Weapon Swing Design"

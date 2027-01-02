---
tags: [combat-animation, posing, silhouette, r6, line-of-action]
source_confidence: medium (posing principles well established; degree values are rule of thumb from community practice and the LihFolk reference project)
updated: 2026-11-04
---
# Posing and Silhouette on R6

> [!tldr]
> - On R6 the **RootJoint is your spine, hips and knees at once.** Most of a combat pose's power is torso yaw, pitch, roll and drop, not arm angle.
> - Rough angles (rule of thumb): wind-up torso yaw **20 to 40 degrees away** from the strike; strike yaw **30 to 60 degrees through**; forward pitch **10 to 25 degrees** on strikes; torso drop **0.2 to 0.6 studs** for a fighting stance.
> - **Detach joints** (translate shoulders and hips) to fake elbow extension, knee bend and reach. It is accepted practice on R6 as long as it reads in motion.
> - Test every key pose as a **black silhouette** from the back, side and front. If you can't tell wind-up from strike as a shape, the pose fails.
> - The **Neck counter-rotates** to keep the eyes on the target. A head locked to the torso makes twist read as the whole body spinning.

## The six levers

| Joint | Primary job in combat | Typical range (rule of thumb) |
|---|---|---|
| RootJoint (HRP → Torso) | Twist (yaw), lean (pitch), tilt (roll), drop and shift | Yaw ±60, pitch −10 to +30, roll ±15, drop 0.2 to 0.6 studs, shift sideways ±0.3 |
| Neck | Eye line, aggression, recoil | Counter the torso yaw by 50 to 100 % so the face stays on target |
| Right / Left Shoulder | Arcs, reach, guard | Full rotation; translate 0.3 to 0.8 studs for detached reach |
| Right / Left Hip | Stance width, kicks, fake knees | Splay 10 to 30 degrees for stance; kicks rotate 70 to 120 |

The LihFolk reference project used about **24 degrees of root yaw** for flat sword cuts (measured, one project). Treat that as a moderate baseline. Anime styles push further.

## Building a strong pose

1. **Line of action first.** Draw one curve from the planted foot through the torso to the striking hand. In the wind-up it bends away from the target; in the strike it straightens toward or past it. A sharp change of line of action between two keys is what makes a swing read as powerful (New Frame Plus on Smash Link's jab).
2. **Weight on a foot.** With no knees, weight is shown by torso shift over one hip, hip splay, and the torso dropping on the "loaded" side.
3. **Counter-motion.** The non-striking arm pulls back as the striking arm goes out (the 3rd Strike analysis notes Ryu's arm thrusting to add counterweight and torque). On R6 this is the cheapest way to add torque.
4. **Open versus closed.** Wind-ups are compact (arm near the body, torso turned away). Strikes are open (arm extended, chest facing the target or past it).
5. **Asymmetry.** Never mirror both arms or both legs in a key pose. Twins (symmetrical limbs) look stiff.

## Silhouette tests

- Turn the rig black (or use a flat dark material) against a light sky and view from the **back** (player camera), **side** and **front**.
- Shrink the viewport to thumbnail size: battlegrounds players see you at 30 to 60 studs.
- Check that **wind-up and strike silhouettes are different shapes**. A move whose wind-up looks like the stance is untellable.
- Check the **weapon reads**: blade not hidden behind the torso at the key frames, especially at contact.

## Detaching joints responsibly

R6 animators routinely move limbs off their sockets to fake bends.
- **Punch reach:** translate the shoulder forward along the arm axis for 2 to 4 frames around contact, then return.
- **Fake knees:** treat the hip joint as the knee (a DevForum tip). Rotate the leg back and drop the torso to suggest a bent knee.
- **Limits:** keep gaps hidden by the torso from the main camera angle, and keep detachment to fast frames. A held pose with a visibly floating arm reads as broken.

## Anime posing notes

- Anime fighters hold strong poses and snap between them. Arc System Works treated each 3D pose like a drawing, with stepped keys and holds (see [[Anime Holds and Limited Animation on R6]]).
- Foreshortening matters: aim the strike toward the camera on cinematic crits so the fist or blade fills the frame.
- Exaggerate the extremes. Smash's later versions of Link's combo push the same poses much further than the N64 originals, and the result reads better.

## Common mistakes

- Arm-only posing with a static torso, so the punch looks like a robot arm.
- A head locked to torso yaw, so the eyes leave the target at every wind-up.
- Symmetrical stances (both feet splayed equally, both arms identical).
- Poses that only work from the side view.
- Detached limbs left visible in holds.

## Checklist

- [ ] Line of action drawn for wind-up and strike, and it changes direction
- [ ] RootJoint yaw, pitch and drop used in every key
- [ ] Neck counter-rotates to keep the eye line
- [ ] Off-arm counter-motion present
- [ ] Silhouette test passed from back, side, front and at thumbnail size
- [ ] Joint detachment only on fast frames

## Related
[[Combat Animation MOC]] · [[Combat Animation Principles for R6]] · [[Combat Idle and Stances]] · [[Weapon Swing Arcs]] · [[Styl Animator MOC]]

## Sources
- DevForum, "Advice for positioning R6 limbs while animating" (hip as knee, exaggeration, detaching limbs): https://devforum.roblox.com/t/advice-for-positoning-r6-limbs-while-animating/1533251
- DevForum, "How could I improve on the impact of these anims?" (torso lag, shoulder disconnection on R6): https://devforum.roblox.com/t/how-could-i-improve-on-the-impact-of-these-anims/1741255
- New Frame Plus, Smash Bros Link breakdown (line of action change, exaggeration across versions): https://www.youtube.com/watch?v=3kTYazhO3fs
- "Analysis: Street Fighter 3rd Strike's Amazing Animation" (hips lead, counterweight arm, torque): https://www.youtube.com/watch?v=jm_amA_-Ad4
- New Frame Plus, Guilty Gear Xrd and DBFZ (pose-as-drawing): https://www.youtube.com/watch?v=kZsboyfs-L4
- LihFolk Vault V2: "Combat Animation Craft" (24 degree root yaw reference), "Posing and Silhouettes"

---
tags: [combat-animation, idle, stance, locomotion, run, r6]
source_confidence: medium (principles well established; numbers rule of thumb)
updated: 2026-11-04
---
# Combat Idle and Stances

> [!tldr]
> - The combat idle is the **origin pose of every move**. Sakurai calls it the base all actions come from and says to make it solid first and keep it fixed. Every attack starts from it and returns to it.
> - A good R6 stance: torso **dropped 0.2 to 0.5 studs**, **yawed 15 to 35 degrees** to present the lead shoulder, slight forward pitch, hips splayed, hands up in a guard that matches the weapon class.
> - Idle loop **60 to 120 f** (1 to 2 s), low amplitude breathing/bounce (torso bob 0.03 to 0.1 studs, 1 to 3 degrees). Fighting-game idles bounce faster: 30 to 60 f.
> - **Each weapon class gets its own stance + carry pose**, and its M1 end poses match that stance.
> - Combat locomotion (run, sprint, strafe) at Movement priority must look like the same person: same guard, same lean language.

## Anatomy of a stance (R6)

| Element | Fist / brawler | Katana / sword | Greatsword / heavy | Spear |
|---|---|---|---|---|
| Torso drop | 0.3 to 0.5 | 0.2 to 0.4 | 0.3 to 0.6 | 0.2 to 0.4 |
| Torso yaw (lead shoulder) | 20 to 35 degrees | 25 to 45 | 15 to 30 | 30 to 50 |
| Torso pitch | 5 to 12 forward | 5 to 10 | 0 to 8 (weight back) | 5 to 10 |
| Arms | Both fists up near the head line, lead hand forward | Weapon held two-handed or ready at the hip | Weapon on the shoulder or dragged | Shaft angled forward, both hands |
| Legs | Splayed 15 to 25 degrees, staggered | Staggered | Wide | Long stagger |
| Head | Counter-rotated so the face is on the camera's forward | same | same | same |

All values are rule of thumb. Tune by silhouette (see [[Posing and Silhouette on R6]]).

## The idle loop

- **Breathing and bounce:** torso bob plus a small Neck counter. Arms overlap by 2 to 6 frames behind the torso.
- **Period:** relaxed combat idle 60 to 120 f; "bouncy" fighter idle 30 to 60 f (Street Fighter-style rhythm).
- **Loop cleanly:** first and last keys identical; ease InOut on the extremes. Check there's no pop at the loop point.
- **Subtlety versus style:** DBFZ holds poses with minimal motion to match the anime source, while Guilty Gear shows chest breathing (New Frame Plus). Decide on your game's register and apply it everywhere.
- **No big gestures in the idle:** it has to blend into any attack within 2 to 3 frames.

## The carry layer

- A one-arm (weapon arm) clip at Action keeps the weapon held while the legs run.
- **The carry pose equals the M1 end pose.** Otherwise the forearm visibly turns at every hand-off (LihFolk reference project).
- Fade the carry out when swinging, blocking or dashing, and back in over the last ~0.2 s of the swing.

## Combat locomotion

| Clip | Priority | Notes |
|---|---|---|
| Combat walk / strafe | Movement | Guard up, torso yaw kept, smaller steps |
| Run | Movement | Lean 10 to 20 degrees forward; the arms can stay in a guard (upper-body attack copies will cover them) |
| Sprint (double-tap W in TSB) | Movement | Anime run: lean 25 to 40 degrees, arms trailed back. Readable at a distance |
| Air / fall | Movement | A combat air pose so air M1s start from a known pose |
| Land | Action (short) | 6 to 12 f, a small torso drop |

Run cycles on R6: 16 to 24 f per cycle for a sprint (rule of thumb). Legs only rotate at the hips, so sell speed with torso lean, arm swing amplitude and root bob.

## Common mistakes

- A combat stance so wide or twisted that attacks need huge transitions.
- An idle with large gestures that pop when an attack interrupts.
- Different torso yaw in idle versus attack start poses, so every attack begins with a spin.
- Default Roblox run under a combat stance, with two personalities in one body.
- A carry pose that differs from the swing end pose.

## Checklist

- [ ] Stance pose defined per weapon class, used as the first and last pose of attacks
- [ ] Idle loop seamless, low amplitude, 30 to 120 f
- [ ] Carry layer equals the swing end pose
- [ ] Walk, run, sprint and air share the stance's guard language
- [ ] Silhouette reads as "ready to fight" from behind at distance

## Related
[[Combat Animation MOC]] · [[Posing and Silhouette on R6]] · [[Animation Priorities Blending and Layering in Roblox]] · [[M1 Combo Chains]] · [[Styl Animator MOC]]

## Sources
- Masahiro Sakurai, attack-motion breakdown (idle as the origin pose; build it solid first): https://www.youtube.com/watch?v=LewXWM7HDd8
- New Frame Plus, Smash Bros Link breakdown (good idle: silhouette from any direction, enough motion to stay alive): https://www.youtube.com/watch?v=3kTYazhO3fs
- New Frame Plus, Guilty Gear Xrd and DBFZ (idle fidelity differences): https://www.youtube.com/watch?v=kZsboyfs-L4
- TSB controls (double-tap W run) via LihFolk Vault V2: "Case Study - The Strongest Battlegrounds"
- LihFolk Vault V2: "Combat Animation Craft" (carry layer), "Idle Breathing and Secondary Motion"

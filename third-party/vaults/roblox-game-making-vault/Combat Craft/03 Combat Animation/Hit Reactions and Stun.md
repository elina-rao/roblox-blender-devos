---
tags: [combat-animation, hit-reaction, stun, flinch, knockback, r6]
source_confidence: medium (ladder and skip rules from a measured reference project; durations rule of thumb)
updated: 2026-11-04
---
# Hit Reactions and Stun

> [!tldr]
> - The victim's reaction sells the attacker's power as much as the attack does. Class Creatives: a player sees a move as more powerful the more stunned and vulnerable the reaction makes them look.
> - Build a **reaction ladder**: flash → flinch → heavy flinch → stun loop → knockback or launch → ragdoll. A lower reaction never interrupts a higher one.
> - Flinches are **short (12 to 24 f), snapped in (0 to 3 f fade), directional** (front, left, right, and back if the camera often sees it). Alternate left and right flinches on alternating M1s.
> - **M1 stun** in PvP must outlast the attacker's link gap. The stun loop is a held, slightly breathing "dazed" pose.
> - The first 1 to 2 frames of the reaction are the **impact frame**: the most extreme pose (head snapped back, torso bent), held under hit-stop, then the settle.

## The reaction ladder (PvP version)

| Level | Clip | Length | Priority | Victim control |
|---|---|---|---|---|
| Hit flash | Highlight or white flash, no clip | 0.1 s | n/a | Full |
| Flinch (blocked hit) | Block-hit recoil | 8 to 15 f | Action2 | Mostly |
| Flinch (M1 hit) | Directional flinch | 12 to 24 f | Action2 | None during M1 stun |
| M1 stun loop | Dazed loop | Lasts the stun (0.5 to 0.8 s) | Action3 | None |
| Heavy hit / guard break | Big recoil | 30 to 60 f | Action3 | None |
| Knockback / launch | Air tumble pose | Until landing or ragdoll | Action3 | None |
| Ragdoll | Physics | 1 to 2 s | Physics | None (see [[Ragdoll and Get-up]]) |

**Skip rules:** don't play a flinch while a stun, knockback or ragdoll is active; extend the state instead. The LihFolk reference project adopted these rules after flinches visibly twitched "helpless" bodies.

## Animating a flinch on R6

1. **Impact frame (f0 to f2):** snap to the extreme. Head snaps opposite the hit (Neck 20 to 40 degrees), torso pitches or rolls away (RootJoint 15 to 30 degrees), arms fly loose. No fade: an instant snap is the impact.
2. **Hold under hit-stop:** the runtime freeze holds this pose 3 to 9 f (see [[Hit-Stop and Impact Frames]]).
3. **Recoil overshoot (f3 to f8):** the body continues a little further, the arms lag.
4. **Settle (f8 to f20):** come back toward the stun pose, not all the way to idle if a stun follows.
5. **Small slide** (0.5 to 2 studs) via velocity on the victim's root for M1s; bigger for finishers.

### Direction
- Choose the clip from the attacker's position in the victim's local space (dot products of the victim's LookVector and RightVector with the vector to the attacker).
- Name clips by **where the hit came from** (`Hit_FromLeft`) **or** by **which way the body goes**. Write the convention down. Mirrored naming is half of all directional-flinch bugs (LihFolk).
- PvP M1 chains alternate sides, so alternate `FromLeft` and `FromRight`. Even a 2-clip set looks varied.

## Stun

- **Stun loop pose:** slouched torso (pitch forward 10 to 20 degrees), arms low and loose, head tilted, slight sway. Loop length 30 to 60 f, with low amplitude so it reads as dazed and not idle.
- **Length is gameplay:** `M1 stun > link gap + margin` (see [[Combat Animation Timing]]). Add **hitstun decay** or a **combo cap** of about 3 to 4 s to prevent infinites (LihFolk battlegrounds playbook).
- **Stun versus flinch layering:** higher priority wins per joint, so a flinch at Action2 will **not** show over a stun loop at Action3. Re-hits during stun need their flinch at or above the stun loop's priority. Two workable setups: (a) stun loop at Action2 and in-stun flinches at Action3 for their 12 to 24 f, or (b) stop the stun loop, play the flinch, restart the loop. Pick one and record it in the ladder in [[Animation Priorities Blending and Layering in Roblox]].
- **Air stun:** a separate air-hit pose (legs trailing, body horizontal-ish) for juggles after uptilts.

## Knockback and launch

- **Launch:** strong snap pose (arched back, limbs trailing), then an air tumble loop, or straight to ragdoll.
- **Wall or ground bounce:** a short impact pose on contact with hit-stop, then ragdoll. Limit to one of each per combo (LihFolk playbook).
- 3rd Strike lesson: the enemy staggering across two frames, a momentary freeze, a shake, then flying far sells the hit. Distance travelled is part of the reaction.

## Common mistakes

- Fading **into** flinches (0.1 s or more). The impact is lost; snap instead.
- One flinch clip for everything. Use at least left and right plus a heavy variant.
- Flinch overriding a stun, launch or ragdoll, causing visible twitches.
- Stun that ends visually before it ends mechanically, or the reverse. Players feel "I couldn't move" without seeing why.
- Victim slides with no pose change, so it looks like being pushed by a wall.

## Checklist

- [ ] Ladder and skip rules written down
- [ ] Directional flinches with a documented naming convention
- [ ] Impact pose on frame 0, snapped, holdable under hit-stop
- [ ] Stun loop reads as dazed; its length equals the gameplay stun
- [ ] Combo cap or hitstun decay exists
- [ ] Knockback, launch, wall and ground impacts have poses

## Related
[[Combat Animation MOC]] · [[Ragdoll and Get-up]] · [[Hit-Stop and Impact Frames]] · [[Block Parry and Dodge Animations]] · [[M1 Combo Chains]] · [[Hitbox Design]]

## Sources
- Class Creatives, "How Game of the Year Attack Animations are Created" (hit reactions convey attack power; roughing reactions with a cube): https://www.youtube.com/watch?v=82Jt_lSp7Bc
- "Analysis: Street Fighter 3rd Strike's Amazing Animation" (stagger, freeze, shake, flight distance): https://www.youtube.com/watch?v=jm_amA_-Ad4
- KOF XIII hitstun / blockstun reference: https://srk.shib.live/w/The_King_of_Fighters_XIII/Character_States/Hitstun_Blockstun_state
- Dreamcancel, Hitstun and Blockstun miniguide: https://dreamcancel.com/?p=2146
- LihFolk Vault V2: "Hit Reactions Stagger and Hit-Stop" (ladder, skip rules, naming bug), "Genre Playbook - Battlegrounds and Arena Fighters" (combo caps, bounce limits)

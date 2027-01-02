---
tags: [vfx, combat, principles, readability, anime, pvp, roblox]
source_confidence: medium-high (game-VFX style guides and Roblox docs; numbers mostly rule of thumb)
updated: 2026-11-04
---
# VFX Principles for Combat

> [!tldr]
> - In PvP, VFX are **information first and spectacle second**. Each effect answers three questions: what hit, where, and how hard. If an effect hides the next attacker's wind-up, it is a bug.
> - Decide in this order: **shape, then timing, then value, then colour, then detail.** If an effect reads as a grey silhouette at phone size, it will read in game.
> - Effects scale with importance. An M1 gets 2 or 3 layers, a skill 4 to 6, an ultimate the full stack. Write the ladder down ([[Building an Effect Library]]).
> - The peak comes early and the dissipation is short. Lingering particles cost overdraw and readability ([[VFX Timing and Layering]]).
> - Everything renders on the clients and the server only validates ([[Client-side VFX Replication Pattern]]).

Labels used: **[Docs]** Roblox documentation · **[Measured]** measured in the LihFolk reference project (via the LihFolk vault) · **[Rule of thumb]** · **[Unverified]**.

## 1. What combat VFX are for

Deepwoken, The Strongest Battlegrounds (TSB), Jujutsu Shenanigans (JJS) and Type Soul all have loud effects, but each effect does a gameplay job:

| Job | Example | What it must do |
|---|---|---|
| **Telegraph** | a charge glint, a red flash on an unblockable, a wind-up aura | appear *before* the threat lands, be the easiest thing on screen to spot |
| **Confirm** | a punch impact, a slash crescent, a block spark | land on the contact frame, tell hit, block and parry apart |
| **Weight** | a shockwave, a crater, hit-stop, an impact frame | scale with damage and knockback |
| **Identity** | element colour, character signature shapes | let players tell who is fighting at a glance |
| **State** | an aura, stun specks, a ragdoll trail | stay readable for the whole state without covering the body |

**Rule of thumb:** the telegraph and the confirm are gameplay, so they never get culled, only simplified. Weight, identity and state are decor, and they degrade first under load ([[VFX Performance Budgets]]).

## 2. Shape language

- **A directional hit needs a directional shape.** Slashes are crescents across the front, punches are cones and streaks along the punch axis, and sparks fly along the swing rather than radially. The vault's blind reviews found radial sparks on a directional hit read as random **[Measured]**.
- **Sharp means aggressive, round means soft.** Spiky stars, shards and zigzags read as damage. Round puffs and rings read as wind, healing or area. A block spark should look harder and smaller than a hit spark.
- **Frontal rule:** arcs stay within about ±100° of the attacker's LookVector. A full 360° ring around the caster reads as an aura and seems to hit behind the back **[Measured]** ([[Slash and Arc VFX]]).
- **Mix hard and soft edges.** A hard bright core with a soft glow and a broken, eroding tail looks hand-made. Noisy photographic textures look cheap at phone size (League of Legends VFX style guide).

## 3. Readability rules

1. **Silhouettes beat details.** Squint at the screen, or set ColorCorrection Saturation to -1 in Studio, and check the effect still reads.
2. **One focal point per beat.** If the flash, the shockwave and a crater all peak on the same frame, none of them reads. Stagger them by 1 to 3 frames ([[Anime Impact VFX Anatomy]]).
3. **Never cover the opponent's body for long.** A full-body flash lasts 1 to 3 frames, and anything larger than the character is mostly transparent after about 0.15 s **[Rule of thumb]**.
4. **Ground effects stay on the ground.** Craters, dust and rings anchor the hit without blocking the view.
5. **Effects scale with the camera, not the world.** Check them at the real gameplay camera distance (Deepwoken over the shoulder, TSB third person, about 10 to 15 studs).

## 4. Importance ladder

| Tier | Layers | Example |
|---|---|---|
| M1 hit 1-3 | flash, small spark burst, tiny dust | 2-3 emitters, under 40 particles **[Rule of thumb]** |
| M1 finisher / heavy | adds a shockwave ring, a small crater or debris, a 1-frame white flash on the victim | 4-6 pieces |
| Skill | adds a body shape (slash cards, beam arc, mesh burst), ground ring, element secondary | 6-12 pieces |
| Ultimate | adds an impact frame, a screen effect, a big crater, a lingering residue | the full stack within budget ([[VFX Performance Budgets]]) |

The vault's reference project audited 373 moves against its ladder and found 170 below tier, so a written ladder turns "feels underwhelming" into a checklist item **[Measured]**.

## 5. Feel comes from the whole package

VFX alone never sells a hit. The same contact frame also needs hit-stop ([[Hit-Stop and Impact Frames]]), camera shake ([[Camera Shake]]), sound, and animation that commits to the strike ([[Combat Animation Timing]]). Build all of them against the same marker.

## Common mistakes

- Starting from textures and particle settings before deciding the shape and timing.
- Ultimate-tier effects on M1s. Players stop noticing them, and the screen fills in a 4-player brawl.
- Radial sparks and full rings on directional attacks.
- Effects tuned in an empty baseplate at high graphics, never checked in a crowded fight on a phone.
- A telegraph that is fancier but less visible than the decor around it.
- Pure white, additive bodies that turn into a white blob ([[Color and Value for Readable VFX]]).

## Checklist

- [ ] Each effect has a stated job (telegraph, confirm, weight, identity or state).
- [ ] The shape matches the direction of the attack, and arcs stay frontal.
- [ ] It reads in greyscale at gameplay distance on a phone-size window.
- [ ] Peaks are staggered, with one focal point per beat.
- [ ] Its tier matches the move's importance on the written ladder.
- [ ] Gameplay layers are flagged so they are never culled.

## Sources

- League of Legends VFX style guide (PDF): https://nexus.leagueoflegends.com/wp-content/uploads/2017/10/VFX_Styleguide_final_public_hidpjqwx7lqyx0pjj3ss.pdf
- VFX Apprentice, 10 League of Legends VFX design tips: https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips
- VFX Apprentice, What is timing in VFX: https://www.vfxapprentice.com/blog/the-soul-of-effects-what-is-timing-in-vfx
- Roblox docs, Particle emitters: https://create.roblox.com/docs/effects/particle-emitters
- LihFolk Vault V2: VFX Design Playbook, VFX Readability and Value - Lessons from Blind Reviews, Teardown - Jujutsu Shenanigans

Related: [[Anime PvP VFX MOC]] · [[VFX Forge MOC]] · [[Anime Impact VFX Anatomy]] · [[VFX Refinement Checklist]]

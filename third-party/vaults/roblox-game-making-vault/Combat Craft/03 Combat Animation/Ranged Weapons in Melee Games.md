---
tags: [combat-animation, weapons, ranged, guns, bows, greatcannon, balance, deepwoken, mordhau, for-honor, elden-ring, gpo, blox-fruits, r6]
source_confidence: medium (Deepwoken, Mordhau, GPO and Blox Fruits stats from community wikis via the MediaWiki API, patch-dependent; For Honor tuning from official patch notes via search excerpts; Elden Ring from Fextralife; animation advice is rule of thumb)
updated: 2026-11-05
---
# Ranged Weapons in Melee Games

> [!tldr]
> - Melee-first games keep ranged weapons honest with **five levers**: cooldown-gated shots, damage falloff, ammo plus a vulnerable reload, a melee penalty for the shooter, and a readable windup. Deepwoken uses all five.
> - **Deepwoken guns are melee weapons that sometimes shoot.** Pistols are Light (range 10, posture 1 on the Silversix); rifles are Medium with a 5-hit melee/shot/melee/shot/flourish string; bows are Medium (Hunting Bow range 12, Lunge). Real projectiles come mostly from criticals (pistol 1.2x / 3 s, rifle 1.35x / 3 s, bow 1.25x / 7 s), and gun crits lose damage with distance (Documented).
> - **The greatcannon** is a Heavy two-hander (range 8 to 8.5, posture 9 to 10.3, 0.81 to 0.82x speed, 0.9 s attack, 0.1 s endlag). Its critical is a close-range **unparryable shockwave with daze** followed by an aimable explosive ball with burn, on a 7 s cooldown (Documented). Close range is still where it wins.
> - **Mordhau** punishes archers in melee: getting hit in melee **drops the bow**, the longbow takes 1.1 s to draw and its aim drifts if held, and the crossbow forces you to stand still for a 2.3 s reload (Documented, Mordhau wiki).
> - Animate guns and bows as **melee weapons first** on R6: the pistol whip, rifle butt and bow bash are the M1s; the shot is a heavy-style move with a clear windup (aim pose hold of 8 to 15 f, rule of thumb).

Labels: **Documented** (game wiki or patch notes) · **Rule of thumb** · **Unverified** · **Derived** (my arithmetic). Frames at 60 fps.

## 1. How each reference game handles ranged weapons

### Deepwoken (Documented, community wiki, read 2026-11-05)

| Weapon | Class | Key stats | How it shoots | Gates |
|---|---|---|---|---|
| Single pistol | Light, 1H-locked | Silversix: 10 damage, range 10, posture 1, 1.17x | Loaded M1s become shots (+15 % damage, +10 % chip); real projectiles need Bullets in inventory, 1 per M1. Crit: empowered shot 1.2x, 3 s, falloff | 4 or 6 rounds; reload **0.5 s per round**, "slows the player greatly", cancellable with feint; unloaded M1s are pistol whips with **more posture damage** |
| Dual pistols | Light | Off-hand copies the main pistol's stats (except chip); +10 % swing speed | Alternating blast shots then a flourish; projectile crit | No reload at all |
| Off-hand pistol | Off-hand | Base damage −20 %; copies main weapon's scaling and swing speed | M2 arm-extend shot; a real bullet only with the Hip Shooter talent (main weapon must be medium or heavy) | 5 s cooldown; windup too long to fit in an M1 string unless a talent allows it |
| Rifle | Medium, 2H-locked | Summer Rifle: 17 blunt, range 8, posture 4, 1x | 5-hit string: melee, shot, melee, shot, flourish. Crit: projectile 1.35x, 3 s, falloff | 2H-locked (no off-hand); the projectile is the crit, on a 3 s cooldown |
| Bow | Medium | Hunting Bow: 14 slash, range **12**, Lunge, posture 4, 1x | Crit: draw back, then a ranged shot, 1.25x, **7 s** | Long cooldown |
| Greatcannon | Heavy, 2H-locked until 40 HVY | The Barrel: 25.5 blunt, posture 10.3, range 8, 0.82x, 15 % chip; Summer Hullwrecker: 24.5, posture 9, range 8.5, 0.81x | Melee M1s; crit = shockwave (0.75x, unparryable, daze) then aimable explosive ball (1x, burn, falloff), **7 s** | Only Heavy class **without** the −15 % aerial penalty; weapon talents change the crit (The Barrel doubles projectile and explosion size; Hullwrecker resets the crit cooldown when the ball lands) |

Other documented details worth copying:
- Gun hitboxes are thin, so players **jump over shots**. Range is the highest of any weapon, but hard to use.
- Bullet types are an economy layer: each casing swaps damage for an effect (gold slows but deals −10 %, Umbrite adds wither and +10 % damage but −25 % fire rate). Status on hit, paid for with damage.
- Shields and parrying daggers slow pistol reload by 20 %: the defensive off-hand costs offence.

Read: Deepwoken never lets a gun out-range melee **for free**. The gun's M1s are still melee-range strings with slightly longer reach; the long-range shot is a crit on a cooldown that loses damage with distance.

### Mordhau (Documented, Mordhau Fandom wiki infoboxes)

| Weapon | Draw | Reload | Projectile speed | Head / torso damage (no armour) | Penalty |
|---|---|---|---|---|---|
| Longbow | 1,100 ms | 1,100 ms | 8,100 cm/s (81 m/s), gravity 0.5 | 100 / 70 | Aim shakes and drifts if held too long, then cancels; dropped if hit in melee; highest point cost (33) |
| Crossbow | 300 ms | 2,300 ms | 8,350 cm/s, gravity 0.5 | 110 / 60 | Must stand still and look at the ground to reload; dropped if hit in melee; lowest ammo (12) |

- **All shields passively block small projectiles** (arrows, throwables) that touch the shield model. Ranged has a hard counter that costs a gear slot.
- Mordhau's melee also gives a **chase speed boost** when running at an enemy you look at, so archers can't kite forever.

### For Honor (Documented, official patch notes via search excerpts)
- The Pirate's post-block or post-whiff **Pistol Blast** reach was cut from 3 m to 2.5 m because players could backstep with a heavy into Pistol Blast and still catch opponents. A later patch cut reach again and the developers said those tactics had "very little counterplay". Lesson: a gun bolted onto a melee kit becomes the problem when it **covers the melee whiff**.
- For Honor's "ranged" tools are short and situational; there is no ranged class.

### Elden Ring (Fextralife)
- Bows need **two hands** and give **no guard**. Pressing a bow button while one-handing switches grip instead of firing. A defensive cost built into the controls.
- Torches and shields compete for the off-hand slot with nothing ranged. Ranged spells and bows are the PvE answer; PvP bows are mostly a harassment tool (Unverified, community consensus).

### Roblox anime games
| Game | How guns work | Lesson |
|---|---|---|
| Grand Piece Online | Every gun plays an **aiming animation before firing** and needs a manual reload (R). Pistol and rifle reload about 1.25 s, bazooka 4 to 5 s. The wiki says guns are the **weakest** combat option and the developers would rather rework than buff them. Shotgun: highest burst, 1 s stun if all pellets hit, useless a few studs away | Aim windups plus reloads with no compensating strength make a dead class. Give ranged a **job** (shotgun = close burst) |
| Blox Fruits | Auto-reload; the two skills per gun ignore reload but have cooldowns. Explosive guns (Cannon, Bazooka) trade slower projectiles for AoE and more range | Skills on cooldowns carry the class, M1 shots are filler |

## 2. Balance against melee

| Lever | Rule of thumb for your game | Source pattern |
|---|---|---|
| Damage | Ranged shot ≤ an M1's damage at range; full crit damage only inside about 20 studs, falling to 40 to 50 % at max range | Deepwoken crit falloff |
| Cooldown | Real projectiles every **3 s** (light) to **7 s** (heavy, bow) | Deepwoken crit cooldowns |
| Reload | 0.4 to 0.6 s per round, movement slowed to 40 to 50 %, cancellable into block (feint key) | Deepwoken pistol |
| Posture | Shots deal low posture (1 to 4); melee hits with the gun deal more | Deepwoken: pistol posture 1, pistol whip deals more |
| Parry | Shots are parryable or dodgeable like any hit; a parry negates, it doesn't reflect (keep reflects for specific talents) | Our [[Block Parry and Posture]] order |
| I-frames | Dodge i-frames beat shots; no tracking projectiles on basic attacks | [[Dodge Dash and I-frames]] |
| Close-range penalty | Shooting has 8 to 15 f of aim windup in which a melee hit **interrupts and cancels the shot**; optionally drop or holster the gun on hit (Mordhau) | Mordhau bows |
| Defender counter | Shields (or a block) negate frontal shots fully; shield users pay with slower reloads | Mordhau shields, Deepwoken reload penalty |
| Melee whiff cover | No shot can be cancelled into from a whiffed melee move | For Honor Pirate nerfs |

Use the class table rule from [[Weapon Classes Overview]]: a ranged weapon gets **reach** as its strength, so it must pay in **speed and up-close safety**. Run the punish test: every shot must be minus on block or whiff by more than the fastest light M1 startup.

## 3. Animating ranged weapons on R6

### Rig
- Rig guns, bows and cannons like any weapon: `BodyAttach` + Motor6D from **Right Arm** ([[Weapon Rigging on R6]]). Add attachments `Muzzle` (gun, cannon) or `ArrowNock` and `BowTip` (bow) for VFX and projectile origin.
- **Bows are left-handed** in most rigs: the bow hangs from the **Left Arm** (its own Motor6D name, e.g. `BowGrip`), the right arm draws. Animate the string as a separate part on a Motor6D from the bow root so the draw can pull it back.
- Greatcannons and rifles are two-handed: see [[Two-handed Grips on R6]].

### Shot as a move
| Phase | Pistol shot | Rifle shot | Bow crit | Greatcannon crit |
|---|---|---|---|---|
| Windup (f) | 6 to 10: arm snaps up to the eye line, hold 2 to 3 f | 10 to 14: stock to shoulder, torso squares up | 18 to 30: full draw, hold on the anchor 6 to 10 f | 24 to 36: brace, lower stance, hold; the shockwave fires first |
| Fire | 1 to 2 f recoil kick: arm up 15 to 25°, torso back | 2 to 3 f: whole torso rocks back, front foot slides | Release: string snaps, bow arm stays still for 3 to 4 f | Huge kick: root slides back 1 to 2 studs ([[Root Motion vs Velocity in Roblox]]) |
| Recovery (f) | 8 to 12 | 14 to 20 | 14 to 20 | 30 to 45 (the punish window) |
| Marker | `Fire` at the release frame | `Fire` | `Fire` | `Shockwave`, then `Fire` |

(Rule of thumb. Fire the projectile on the server from data timing, not the client marker; see [[Hit Timing - Markers vs Timers]].)

- **Aim pose hold = the telegraph.** The defender needs the barrel or arrow pointed at them for long enough to react: at least 8 f for light shots, 18 f or more for heavy shots ([[Combat Animation Timing]]). Pair it with a sound cue (cock, draw creak) for players not looking.
- **Aiming at the mouse:** rotate the whole character (HumanoidRootPart facing) toward the aim point, and add small torso pitch through an upper-body layer. Don't write the shoulder joint procedurally while a clip keys the gun (one writer per joint).
- **Melee M1s:** pistol whip (short hook with the grip), rifle butt-stroke (thrust with the stock), bow bash (a backhand with the limb). Use them to sell that the weapon is a melee weapon first.
- **Reload:** a big readable loop (pistol: open, insert, close per round; cannon: shoulder slam). Players should see a reload from across the arena; it is the opening.

### VFX and sound
- Muzzle flash on `Muzzle` for 2 to 3 frames, a smoke puff, a thin tracer **matching the hitbox width** (thin shot = thin tracer). Greatcannon: ring shockwave in front on `Shockwave`, ball with a trail and an explosion ([[Beam Attacks and Explosions]], [[Shockwaves and Rings]]).
- Sound: a mechanical "ready" cue at windup start is the most important layer for fairness ([[Weapon Class Sound Sets]]).

## Common mistakes
- Making the gun out-range melee with full damage and no cooldown. The fight becomes backpedalling.
- A gun or bow with no melee moves, so it's useless in the range where most of the game happens.
- Shots that can be cancelled into from a whiffed or blocked melee move (For Honor's Pirate Pistol Blast).
- Aim windups and reloads with **no** compensating strength (GPO's guns became the weakest option).
- Tracer and hitbox widths that disagree, so dodgers and shooters both feel cheated.
- Bow attached to the right arm with the string drawn by nothing.
- Creating the projectile from the client's animation marker on the server; markers aren't reliable server-side ([[Server-side Animation Markers and Clip Timing]]).

## Checklist
- [ ] Each ranged weapon has melee M1s and a shot move with windup, fire and recovery in data.
- [ ] Real projectiles gated by cooldown (3 to 7 s) or ammo plus a vulnerable reload.
- [ ] Damage falloff with distance; low posture on shots.
- [ ] Melee hits interrupt the aim windup; shield/block negates frontal shots.
- [ ] No cancel from melee whiff into a shot.
- [ ] Aim hold ≥ 8 f (light) / 18 f (heavy) plus an audio ready-cue.
- [ ] `Muzzle` / `ArrowNock` attachments; tracer width = hitbox width.
- [ ] Systems side done per [[Projectiles in Melee PvP]].

## Related
[[Combat Animation MOC]] · [[Projectiles in Melee PvP]] · [[Weapon Classes Overview]] · [[Shields and Off-hand Weapons]] · [[Two-handed Grips on R6]] · [[Weapon Rigging on R6]] · [[Greatswords and Heavy Weapons]] · [[Heavy and Critical Attacks]] · [[Deepwoken Mechanics Reference]] · [[Grand Piece Online Combat Breakdown]] · [[Blox Fruits PvP Breakdown]]

## Sources
- Deepwoken Wiki via MediaWiki API (2026-11-05): [Guns](https://deepwoken.fandom.com/wiki/Guns), [Pistols](https://deepwoken.fandom.com/wiki/Pistols), [Silversix](https://deepwoken.fandom.com/wiki/Silversix), [Summer Rifle](https://deepwoken.fandom.com/wiki/Summer_Rifle), [Hunting Bow](https://deepwoken.fandom.com/wiki/Hunting_Bow), [Greatcannons](https://deepwoken.fandom.com/wiki/Greatcannons), [The Barrel](https://deepwoken.fandom.com/wiki/The_Barrel), [Summer Hullwrecker](https://deepwoken.fandom.com/wiki/Summer_Hullwrecker), [Bullets](https://deepwoken.fandom.com/wiki/Bullets), Template:DefaultCrit
- Mordhau Wiki via MediaWiki API: [Longbow](https://mordhau.fandom.com/wiki/Longbow), [Crossbow](https://mordhau.fandom.com/wiki/Crossbow), [Heater Shield](https://mordhau.fandom.com/wiki/Heater_Shield), [Combat](https://mordhau.fandom.com/wiki/Combat)
- For Honor patch notes: [2.36.0 (June 2022)](https://www.ubisoft.com/en-us/game/for-honor/news-updates/1OBhqnANLD7C5Itm7ObLld/patch-notes-2360-for-honor) (Pirate Pistol Blast reach), read via search excerpts
- Fextralife Elden Ring Wiki: [Bows](https://eldenring.wiki.fextralife.com/Bows), [Torches](https://eldenring.wiki.fextralife.com/Torches)
- [Grand Piece Online Wiki: Guns](https://grand-piece-online.fandom.com/wiki/Guns); [Blox Fruits Wiki: Guns](https://blox-fruits.fandom.com/wiki/Guns)
- LihFolk Vault V2: "Projectiles and Ballistics", "Gun Feel - Recoil, Spread, Bloom and Headshot Multipliers" (titles found, recoil craft not copied)

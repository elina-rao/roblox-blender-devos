---
tags: [combat-animation, weapons, shield, off-hand, parrying-dagger, torch, block, guard-break, posture, deepwoken, mordhau, elden-ring, for-honor, r6, luau]
source_confidence: medium (Deepwoken, Mordhau and For Honor numbers from community wikis via the MediaWiki API; Elden Ring from Fextralife; block angles and animation values are rule of thumb; Luau untested)
updated: 2026-11-05
---
# Shields and Off-hand Weapons

> [!tldr]
> - An off-hand is a **trade, not a bonus**. Deepwoken shields add **max posture** (+4 to +5 on common shields) but cut posture recovered from parrying by **40 %**. The parrying dagger does the reverse: **+20 % posture restoration** from parries, no block bonus. Shield and dagger also slow pistol reloads by 20 % (Documented, community wiki).
> - Shields are the **hard counter to small projectiles** in Mordhau: any arrow or throwable that touches the shield model is blocked (Documented). That gives ranged weapons a counter that costs a slot.
> - Shield knobs worth copying: **block angle** (wider than a weapon block), **stability** (posture or stamina taken per blocked hit), **parry ability by shield size** (Elden Ring: small and medium shields parry, greatshields don't), a **guard counter** after a block, and a **bash** that answers turtling.
> - Guard break needs its own counter: For Honor's guard break is 400 ms (300 ms after a feint), the victim gets a **300 ms counter window**, and a landed break gives **800 ms** for a follow-up (Documented, For Honor wiki).
> - On R6 the off-hand lives on a **Left Arm Motor6D**. Main-hand clips must stop keying the Left Arm, or have shield variants, or they will drag the shield around.

Labels: **Documented** (game wiki) · **Rule of thumb** · **Unverified**. Frames at 60 fps unless stated.

## 1. Off-hands in the reference games

### Deepwoken (Documented, community wiki, 2026-11-05)

| Off-hand | Effect | Cost | Notes |
|---|---|---|---|
| Shield (Targe 4, Kite 4.5, Old World Greatshield 5 max-posture bonus) | +max posture while one-handing | −40 % posture recovered from parrying; the Shieldbreaker talent ignores the bonus | Weight stars raise the bonus. A support mantra (Rally) needs a shield: absorbs allies' posture damage for a while |
| Parrying Dagger | +20 % posture restoration from parries | No block bonus | In tester waves it **widened the parry window** and became meta; the developers widened the base window for everyone and reworked the dagger instead |
| Off-hand pistol | M2 shot, 5 s cooldown | −20 % base damage; real bullet needs a talent | See [[Ranged Weapons in Melee Games]] |
| Any off-hand | Requires the one-handed stance | Two-handed stance gives +10 % posture damage instead ([[Weapon Classes Overview]]) | Heavy weapons are 2H-locked until 40 HVY, so no off-hand |

Design read: Deepwoken's shields are passive stat sticks (bigger posture bar). They don't change how you block. That is easy to balance, but a shield is more fun when it also changes **what you can block and how** (angle, projectiles, bash).

### Mordhau (Documented, Mordhau wiki)
- Shields have their own **parry window** (Heater Shield: 333 ms), parry drain negation, and **turn caps** while blocking (375 x, 262.5 y), so you can't spin to block everything.
- **Held block mode** on some shields: hold to keep the shield up. During your own riposte, attacks that hit the shield model are blocked for free, which makes shields strong in 1vX.
- All shields passively block small projectiles touching the model; mounted ballista bolts go through.
- Heavier shields are more expensive in loadout points.

### Elden Ring (Fextralife)
- **Guard Boost** reduces the stamina lost per blocked hit (30 Guard Boost turns a 100-stamina hit into 70). Per-type **damage negation** decides how much HP gets through.
- If a block empties your stamina, you are **guard broken**: a short stun, open to critical hits.
- Small shields: light, weak guard, mainly for **parrying**. Medium: balanced. Greatshields: best negation and stability, most likely to **stagger attackers**, and **cannot parry**.
- **Guard counter:** press heavy right after a block for a fast counter.
- **Parrying Dagger** (Parry skill, 30 fps): startup 4 f, active 4 f, recovery 17 f (wiki notes a 15 f figure elsewhere). For the shield parry windows see [[Parry Systems Across Games - Numbers]].
- **Torches:** usable in either hand; in the off-hand the character **raises it to light the area**. Most deal fire damage; some build status (frost, sleep, madness). Torches **can't block** from the off-hand (one exception) and can't be powerstanced.

### For Honor guard break and bashes (Documented, For Honor wiki)
- Guard break: 400 ms (300 ms right after a feint), 15 stamina, +11 more on a miss.
- Counter guard break: a 300 ms window starting when the break lands. If the attacker does nothing, the victim auto-counters with frame advantage.
- Landed break: 800 ms for a follow-up (throw, or any light, plus heavies under 800 ms). Thrown into a wall: stunned, but immune to another guard break during it.
- Attacks are immune to guard breaks except a short part of startup (about 100 ms on fast attacks, more on heavy openers) and recovery. **Bashes knock throwers back.**

## 2. Shield design for your game (rule of thumb)

| Knob | Weapon block | Small shield (buckler) | Medium shield | Greatshield |
|---|---|---|---|---|
| Block half-angle (server facing check) | 60° | 75° | 90° | 100° |
| Posture taken per blocked hit (stability) | 1.0x | 0.85x | 0.7x | 0.55x |
| Max posture bonus | 0 | +5 | +10 | +15 |
| Parry window | base | base +0.03 s | base | **none** (block only) |
| Parry posture reward | base | base | −40 % | n/a |
| Frontal projectile block | no (or chip) | yes | yes | yes, plus 0 chip |
| Walk speed while blocking | 55 % | 60 % | 50 % | 40 % |
| Bash | no | fast jab (posture) | bash (posture, short stun) | bash (guard break on block) |

Answer table (what beats the shield user):
- **Guard-break moves** (heavy crits insta-break blockers, as Deepwoken's greatweapon crit does). Telegraph them.
- **Flanking**, since the angle is still finite. Keep the facing check on the **victim's** server CFrame ([[Block Parry and Posture]]).
- **Chip and posture pressure**: shields reduce but never cancel posture damage.
- **Throws and grabs** ignore blocks ([[Grab System Architecture]]).
- A **Shieldbreaker-style perk** that ignores the posture bonus (Deepwoken), so shields don't dominate.

### Shield bash
- A short-range move (reach 4 to 5 studs, startup 10 to 14 f) that deals posture, not HP. On a blocking target it deals 2 to 3x posture or breaks guard (greatshield).
- It must **lose to M1s** (startup slower than the fastest M1) and to dodges, so it isn't a free answer.
- Bash during the enemy's guard-break follow-up knocks them away (For Honor), giving shields a defensive tool against grabs.

### Parrying dagger and torch roles
- **Parrying dagger:** improve the reward for parries (posture back, or a slightly faster riposte), **not** the window. Deepwoken tried the window, it was meta, and they reverted it. If you widen anything, widen it by 1 to 2 frames at most.
- **Torch:** a utility off-hand for PvE and dark areas: light radius, fire status on its own attack (a slow, readable swing), maybe bonus vs beasts. No block. In PvP it should be a choice for maps, not a stat upgrade.

## 3. Server side: off-hand modifiers in `Guard.resolve` (strict Luau, untested)

```lua
--!strict
-- ReplicatedStorage/Combat/OffhandData.luau   (UNTESTED sketch; values are rule of thumb)
export type Offhand = {
	blockHalfAngle: number,     -- degrees, used by the facing check
	postureTakenMult: number,   -- stability
	maxPostureBonus: number,
	canParry: boolean,
	parryPostureMult: number,   -- posture restored on parry (1 = base)
	blocksProjectiles: boolean,
}

local NONE: Offhand = { blockHalfAngle = 60, postureTakenMult = 1, maxPostureBonus = 0,
	canParry = true, parryPostureMult = 1, blocksProjectiles = false }

local OFFHANDS: { [string]: Offhand } = {
	Buckler = { blockHalfAngle = 75, postureTakenMult = 0.85, maxPostureBonus = 5,
		canParry = true, parryPostureMult = 1, blocksProjectiles = true },
	KiteShield = { blockHalfAngle = 90, postureTakenMult = 0.7, maxPostureBonus = 10,
		canParry = true, parryPostureMult = 0.6, blocksProjectiles = true },
	Greatshield = { blockHalfAngle = 100, postureTakenMult = 0.55, maxPostureBonus = 15,
		canParry = false, parryPostureMult = 0, blocksProjectiles = true },
	ParryingDagger = { blockHalfAngle = 60, postureTakenMult = 1, maxPostureBonus = 0,
		canParry = true, parryPostureMult = 1.2, blocksProjectiles = false },
}

local OffhandData = {}

-- The server sets the "Offhand" attribute on equip after checking the inventory.
function OffhandData.of(char: Model): Offhand
	local name = char:GetAttribute("Offhand")
	return if typeof(name) == "string" and OFFHANDS[name] then OFFHANDS[name] else NONE
end

return OffhandData
```

How the existing resolver uses it ([[Block Parry and Posture]]):
- `frontal = isFrontal(victimRoot, attackerPos, off.blockHalfAngle)`.
- Parry branch only if `off.canParry`; restore `10 * off.parryPostureMult` posture.
- Block branch: `posture += move.postureDmg * off.postureTakenMult`; break at `postureMax + off.maxPostureBonus`.
- Projectile hits: if `move.isProjectile and frontal and blocking and off.blocksProjectiles`, return `"Blocked"` with 0 chip.
- A Shieldbreaker-style perk on the attacker skips `maxPostureBonus`.

## 4. Animating off-hands on R6

### Rig
- Second Motor6D under **Left Arm**: `Part0 = Left Arm`, `Part1 = ShieldAttach` (or `OffhandAttach`). Use a **different name** from the main grip ([[Weapon Rigging on R6]]). Same names in the animation rig and the game.
- Shield attach point: on the outer face of the Left Arm, roughly mid-forearm (R6 arm is 1×2×1, so about 0.5 to 0.7 studs below the shoulder pivot, offset outward 0.5). Strap side faces the arm; the face points away from the body.
- Parts massless, no collide, `CanQuery = false` (unless you want shield-shaped blocking, see below).

### Layering rule (the important one)
- Main-hand clips for one-handed weapons usually key the Left Arm for balance. With an off-hand equipped, those keys override the shield pose. Options:
  1. **Strip Left Arm keys** from main-hand M1s and play a looping **Left Arm-only off-hand pose** underneath at Movement priority ([[Animation Priorities Blending and Layering in Roblox]]). Cheapest.
  2. Author **shield variants** of each M1 (best looking, most work).
  3. Hybrid: strip keys from M1s, author variants only for crits and block.
- The block clip for shield users is its own clip (Action priority) that keys **both** arms: shield forward covering the torso silhouette, weapon cocked back ready to counter.

### Poses and timings (rule of thumb)
| Clip | Key idea | Timing |
|---|---|---|
| Shield block raise | Left Arm rotates up and across the chest; shield face covers Torso and Head from the front view | 3 to 5 f to full guard; it's a held state |
| Blocked hit reaction | Shield pushed into the body 0.2 to 0.3 studs, torso leans back 5 to 10°; root slides 0.5 to 1 stud | 6 to 10 f, then back to hold |
| Guard broken | Shield arm flung outward and down, chest open, head back | Hold for the break stun (about 1 s) |
| Shield bash | Step in, shoulder leads, shield shoves forward from the torso, not the arm alone | Startup 10 to 14 f, active 3 f, recovery 16 to 20 f |
| Parrying dagger parry | Off-hand flicks outward across the body, blade angled to catch; reads differently from the main-hand parry | Active pose by frame 2 to 3 |
| Torch hold | Left Arm raised, torch above shoulder height so the light isn't blocked by the body | Loop with slight bob |
| Pistol off-hand shot | Left Arm extends straight at the target, 2 f recoil kick | Windup 8 to 12 f |

### Optional: shield-shaped blocking
Instead of an angle check, test whether the hit came through the shield: cast from the attacker's weapon or hitbox centre to the victim's torso and see whether it hits the shield part (needs the shield part `CanQuery = true` and in a collision group that hitbox queries can see). Mordhau blocks small projectiles by touching the shield model. For melee on Roblox, the **angle check is more reliable** under latency; keep model tests for projectiles only (Rule of thumb).

## Common mistakes
- Shields as pure stat sticks with no visible change to how blocking works.
- Shield users who block from every side (360° blocks), or turn instantly to face every hit. Use the angle check, and optionally cap turn speed while blocking (Mordhau turn caps).
- Off-hands that widen the parry window (Deepwoken removed exactly this).
- Greatshields that also parry, so there is no trade.
- Guard break with no counter window or follow-up limit.
- Main-hand clips still keying the Left Arm, so the shield swings with every M1.
- Using the same Motor6D name for main and off-hand grips.
- Shield parts left with `CanQuery = true` by accident, so your own hitboxes hit your shield.

## Checklist
- [ ] Each off-hand has a strength and a cost in data (angle, stability, posture bonus, parry, projectile block).
- [ ] Facing check uses the off-hand's angle on the victim's server CFrame.
- [ ] Guard-break moves, flanks, chip, grabs and a shield-ignoring perk counter shields.
- [ ] Bash loses to M1s and dodges; guard break has a counter window.
- [ ] Left Arm Motor6D with a unique name in rig and game.
- [ ] Main-hand clips stripped of Left Arm keys, or shield variants authored.
- [ ] Block, blocked-hit, guard-broken and bash clips for each shield size.

## Related
[[Combat Animation MOC]] · [[Block Parry and Posture]] · [[Block Parry and Dodge Animations]] · [[Parry Systems Across Games - Numbers]] · [[Deepwoken Parry Feint and Posture Numbers]] · [[Feint and Mix-up Design Across Games]] · [[Ranged Weapons in Melee Games]] · [[Weapon Rigging on R6]] · [[Daggers and Dual-wield]] · [[Animation Priorities Blending and Layering in Roblox]]

## Sources
- Deepwoken Wiki via MediaWiki API (2026-11-05): [Shields](https://deepwoken.fandom.com/wiki/Shields), [Targe](https://deepwoken.fandom.com/wiki/Targe), [Kite Shield](https://deepwoken.fandom.com/wiki/Kite_Shield), [Old World Greatshield](https://deepwoken.fandom.com/wiki/Old_World_Greatshield), [Parrying Dagger](https://deepwoken.fandom.com/wiki/Parrying_Dagger), [Pistols](https://deepwoken.fandom.com/wiki/Pistols), [Weapons](https://deepwoken.fandom.com/wiki/Weapons), Template:DefaultCrit (greatweapon crit guard break)
- Mordhau Wiki via MediaWiki API: [Heater Shield](https://mordhau.fandom.com/wiki/Heater_Shield), [Combat](https://mordhau.fandom.com/wiki/Combat)
- Fextralife Elden Ring Wiki: [Shields](https://eldenring.wiki.fextralife.com/Shields), [Parrying Dagger](https://eldenring.wiki.fextralife.com/Parrying+Dagger), [Torches](https://eldenring.wiki.fextralife.com/Torches)
- For Honor Wiki via MediaWiki API: [Guard Break](https://forhonor.fandom.com/wiki/Guard_Break)
- LihFolk Vault V2: "Custom Rigs - Weapons and Props" via [[Weapon Rigging on R6]] (Motor6D naming)

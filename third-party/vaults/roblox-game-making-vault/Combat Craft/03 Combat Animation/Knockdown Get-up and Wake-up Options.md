---
tags: [combat-animation, knockdown, get-up, wake-up, okizeme, stagger, i-frames, r6, design]
source_confidence: medium-low (fighting-game and Souls terms from community glossaries and wikis; thresholds and timings are our rule of thumb; threshold code untested)
updated: 2026-11-05
---
# Knockdown Get-up and Wake-up Options

> [!tldr]
> - Build **five reaction states** with explicit thresholds: **flinch** (short, can act soon), **stagger** (long, helpless, standing), **knockdown** (on the floor, keyed, deterministic), **ragdoll** (physics, the combo-ender), and **knocked/downed** (0 HP in a Deepwoken-style game). The question for each hit is which state it puts the victim in, and the hit tier alone doesn't decide that: posture, airborne state, hyperarmor and combo length do too.
> - Souls games separate **poise** (passive stagger resistance) from **hyperarmor** (active resistance during certain attack frames). Elden Ring's **stance break** turns a filled hidden meter into a stun with a critical-hit opening. Map these to Roblox as a posture meter that becomes a guard break or stagger, and a per-move hyperarmor flag.
> - **Prefer keyed knockdowns to ragdoll** for most PvP hits. A keyed clip is the same length on every client, needs no network-ownership dance, and makes the get-up timing exact. Save ragdoll for launches and finishers ([[Ragdoll and Get-up]]).
> - Give the downed player a **menu of wake-up options**, not just "stand up": normal rise, quick rise (a tech on soft landings), a roll or back rise, and a delayed rise. Street Fighter 6 gives every knockdown a normal rise and a back rise. Wake-up choice is how fighting games keep pressure on a downed player (okizeme) fair.
> - **Get-up i-frames** cover the whole rise plus 0.15 to 0.3 s, and end with a visible cue. Rise timing must be **fixed per option**, so attackers can learn it and defenders can vary it.

## 1. Thresholds: which reaction a hit causes

| State | Trigger (rule of thumb) | Victim | Length | Animation |
|---|---|---|---|---|
| None (flash only) | Hit during hyperarmor, or damage under the chip threshold | Keeps acting | n/a | Flash + [[Procedural Flinch Layer]] |
| Flinch | Light or Medium hit | Stunned, standing | M1 stun 0.5 to 0.8 s | Directional clip ([[Directional Hit Reactions on R6]]) |
| Stagger | Heavy hit, counter-hit, or posture break | Helpless, standing, may stumble back | 0.8 to 1.5 s | Big recoil then dazed loop. Guard break is its own clip ([[Block Parry and Posture]]) |
| Soft knockdown | Combo cap reached, air hit that isn't a slam, sweep | Down, **can tech** on landing | 0.2 to 0.35 s on the floor | Fall clip, lying pose, fast rise |
| Hard knockdown | Slam, finisher, heavy sweep | Down, **no tech**, wake-up options only | 0.8 to 1.2 s down | Fall clip or ragdoll, then get-up |
| Ragdoll | Launch, ultimate, big knockback | Physics | 1 to 2 s cap | [[Ragdoll and Get-up]] |
| Knocked (downed) | HP reaches 0 in a knock-gate game | Down until carry, grip or timer | 15 to 25 s | [[Carry Grip and Execute]] |

Fighting-game equivalents, for vocabulary:
- **Stagger:** extended hitstun with a few steps back (Fightpedia, Stun).
- **Crumple:** a slow collapse in place that stays comboable until the body lands. SFIV's Focus Attack is the usual example. On R6 it is a 30 to 45 f knees-buckle clip that ends in a hard knockdown, a good reward for a fully charged heavy.
- **Counter-hit upgrades:** in Virtua Fighter and others, a counter-hit turns a normal reaction into a crumple, stagger or float. A cheap way to make reads feel special: on a counter-hit, raise the tier by one.

Souls equivalents:
- **Poise versus hyperarmor:** poise is passive stagger resistance from gear and stats. Hyperarmor is active resistance during specific frames of an attack (some weapon arts get it only on the stomp frame). Players frequently confuse the two; a game that shows neither loses trust.
- **Stance break (Elden Ring):** a hidden meter fills with poise damage. When it breaks, the enemy is briefly stunned, and a critical hit (riposte) is available at a specific spot, marked by sparkles in some cases. Ordinary enemies may just play a stance-break animation that interrupts their attack.
- Roblox translation: posture fills from blocked hits and heavies ([[Block Parry and Posture]]). Posture break → **Stagger** with a visible cue → a short window where a critical or grip-style finisher is allowed.

### Threshold function (server, strict Luau, UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/ReactionRules.luau  (UNTESTED sketch, values are rule of thumb)
export type Tier = "Light" | "Medium" | "Heavy" | "Launch"
export type Reaction = "None" | "Flinch" | "Stagger" | "SoftKnockdown" | "HardKnockdown" | "Ragdoll"

export type HitContext = {
	tier: Tier,
	damage: number,
	postureBroken: boolean,  -- this hit filled the posture bar
	counterHit: boolean,     -- the victim was in startup or active frames
	airborne: boolean,
	hyperArmor: boolean,     -- the victim's current move frames have hyperarmor
	comboSeconds: number,    -- time since the combo started on this victim
	isSlam: boolean,
	isFinisher: boolean,
}

local COMBO_CAP = 3.5      -- s; past this, end the combo with a soft knockdown
local CHIP_THRESHOLD = 2   -- damage below this never interrupts

local RANK: { [Tier]: number } = { Light = 1, Medium = 2, Heavy = 3, Launch = 4 }
local BY_RANK: { Tier } = { "Light", "Medium", "Heavy", "Launch" }

local function decide(h: HitContext): Reaction
	if h.isFinisher then return "Ragdoll" end
	if h.hyperArmor and h.tier ~= "Launch" and not h.postureBroken then return "None" end
	if h.damage < CHIP_THRESHOLD and h.tier == "Light" then return "None" end

	local tier = h.tier
	if h.counterHit then tier = BY_RANK[math.min(RANK[tier] + 1, 4)] end

	if tier == "Launch" then return "Ragdoll" end
	if h.isSlam then return "HardKnockdown" end
	if h.postureBroken then return "Stagger" end
	if h.comboSeconds >= COMBO_CAP then return "SoftKnockdown" end
	if h.airborne then
		return if tier == "Heavy" then "HardKnockdown" else "Flinch" -- the air-hit clip; juggle rules apply
	end
	if tier == "Heavy" then return "Stagger" end
	return "Flinch"
end

return { decide = decide }
```

The juggle limits, bounces and OTG rules live in [[Ground Slams Bounces and OTG]] and [[Combo Scaling Resets and Air Combos]]. This function only picks the body state.

## 2. Keyed knockdown versus ragdoll

| | Keyed knockdown clip | Ragdoll |
|---|---|---|
| Looks | Authored, readable, consistent | Physical, varied, clip-worthy |
| Network | Plays like any clip | Needs owner-side state changes ([[Ragdoll on R6]]) |
| Get-up | Starts from a known pose (face-up or face-down by design) | Must detect orientation and blend from an arbitrary pose |
| Timing | Exact, so wake-up options are fair | Varies with terrain |
| Cost | Cheap | Physics on every client |
| Use for | Sweeps, slams, soft knockdowns, crumples | Launches, ultimates, finishers |

**Hybrid:** a keyed fall into a keyed lying pose, with ragdoll only for the airborne part. Or a ragdoll with a **fixed lying timer**, so the rise always starts at the same server time whatever the body did.

### Animating the knockdown on R6
1. **Impact snap** (f0 to f3): same rule as flinches; hold under hit-stop ([[Hit-Stop and Impact Frames]]).
2. **Fall** (8 to 20 f): the RootJoint rotates the whole body down. Lower the body visually with RootJoint translation inside the clip (clips can't move the HumanoidRootPart; [[Root Motion vs Velocity in Roblox]]).
3. **Bounce** (optional, 4 to 8 f): a small rebound on landing sells the weight. Fighting games bounce harder knockdowns.
4. **Lying loop**: a held pose, slight breathing. Two lying poses: face-up (knocked backwards) and face-down (knocked forwards or a slam from above). The get-up clip pair must start from exactly these poses.

## 3. Wake-up options

| Option | Input (suggested) | Timing (rule of thumb) | I-frames | Counterplay for the attacker |
|---|---|---|---|---|
| Normal rise | None | Fixed: down 0.8 to 1.2 s, rise 0.35 to 0.5 s | Whole rise + 0.15 to 0.3 s | Meaty attack timed to the end of the i-frames |
| Quick rise (tech) | Dodge within 0.15 to 0.25 s of landing, **soft knockdowns only** | Rise immediately | Rise + 0.15 s | Less time to set up |
| Back or side roll | Direction + dodge while down | Roll 0.4 to 0.5 s, 4 to 6 studs | Whole roll | Must guess the direction or chase |
| Delayed rise | Hold block while down | +0.3 to 0.5 s, once per knockdown | Same as normal | Breaks timing-based setups |
| Rise attack | Attack while rising | Slow startup, unsafe on block, costs posture or a resource | None during the attack | Block it and punish |
| Stay down | n/a | Don't allow it in PvP | n/a | Stalling exploit |

Grounding:
- SF6 gives every knockdown a **normal rise** (on the spot, after a set time) and a **back rise**. A Steam reply describes the input for both as pressed just before landing, in the same window (community).
- Fighting-game guides list the general menu: wake-up attack, roll, normal stand, delayed wake-up, wake-up counter. A **wake-up option select** in SF6 is to delay a throw tech slightly while blocking on rise.
- **Okizeme** (oki) is the attacker's offence against a rising opponent. It is only fair if the defender has options and the timings are fixed. That is also why the TSB community can time dashes to the exact rise frame ([[Ragdoll and Get-up]]).
- Deepwoken-style games don't have a wake-up mixup at 0 HP: knocked bodies stay down until carried, gripped or the timer ends ([[Carry Grip and Execute]]).

**For an R6 PvP game:** ship normal rise, a directional roll and a delayed rise. Add quick rise only on soft knockdowns. Skip the rise attack unless the game has a resource to charge for it.

### Get-up i-frames
- **Server-time deadline** like dash i-frames: `IFrameUntil = riseStart + riseLength + 0.2` ([[Dodge Dash and I-frames]]).
- **Visible cue:** a brief white `Highlight` pulse or flicker during i-frames, gone the frame they end. Without one, attackers think hits are being eaten.
- **Grab and status immunity** during the rise too, or a grab immediately re-downs the victim ([[Grab Escapes Techs and Edge Cases]]).
- **Buffer** the defender's first action during the last 0.1 s of the rise so blocking on wake-up is reliable ([[Input Buffering Cancels and Feints]]).
- **No acting during i-frames** other than block or dodge. If the riser can attack with i-frames still active, wake-up attacks become invincible reversals.

### Get-up clips
- One per lying pose and option: `GetUp_FaceUp`, `GetUp_FaceDown`, `Roll_Back`, `Roll_Left`, `Roll_Right`, plus `Tech_Quick`. That's 6 clips for a full set, or 2 for a minimum set.
- 18 to 30 f for a normal rise. End on the **combat stance**, not the idle ([[Combat Idle and Stances]]).
- Anime flair: a kip-up for quick rise (RootJoint spin plus a small HRP hop in code).

## Common mistakes

- Every Heavy is a ragdoll. The arena turns into physics soup and wake-up timing becomes random.
- Get-up length that varies with how the ragdoll landed, so okizeme is luck.
- I-frames with no visual cue, or i-frames that outlast the rise and let the riser attack while invincible.
- Quick rise allowed on slams. Slams are the payoff for a juggle; the escape is earlier.
- A delayed rise with no cap: the player stays down forever.
- One get-up clip for face-up and face-down.
- Treating hyperarmor and poise as the same thing, so players can't tell why a hit didn't stagger.

## Checklist

- [ ] Reaction states and thresholds written in one rules module on the server.
- [ ] Counter-hit upgrades a tier. Posture break → stagger with a cue.
- [ ] Keyed knockdowns for most hits. Ragdoll for launches and finishers only.
- [ ] Face-up and face-down lying poses and matching get-ups.
- [ ] Normal rise, roll, delayed rise. Quick rise on soft knockdowns only.
- [ ] Fixed rise timings. Server i-frames with a visible cue. Grab immunity on rise.
- [ ] Knocked (0 HP) handled by the carry and grip flow, not by get-up.

## Related
[[Combat Animation MOC]] · [[Ragdoll and Get-up]] · [[Directional Hit Reactions on R6]] · [[Death and Execution Animations]] · [[Ground Slams Bounces and OTG]] · [[Stun Hitstun and Knockback]] · [[Combat State Machine]] · [[Dodge Dash and I-frames]]

## Sources
- GameSkinny, SF6 beginner guide (normal rise and back rise): https://www.gameskinny.com/?p=91760
- Steam community, SF6 wake-up thread (quick rise and back roll input timing; community): https://steamcommunity.com/app/1364780/discussions/0/3815158655063637780
- Mobalytics, SF6 terms (wake-up option select): https://mobalytics.gg/blog/street-fighter-6/terms/
- Dustloop forums, "Okizeme for dummies": https://www.forums.dustloop.com/forums/topic/11713-okizeme-for-dummies/
- Fightpedia, Stun (stagger, crumple, SFIV Focus Attack): https://fightpedia.fandom.com/wiki/Stun
- Virtua Fighter wiki, hit effects (crumple variants by hit location; counter-hit upgrades): https://virtuafighter.com/wiki/hit-effects/
- SFV frame data key (knockdown advantage for normal, quick and back rise): https://srk.shib.live/w/Template:FrameDataKey-SFV
- Elden Ring wiki, Stance and Poise: https://eldenring.wiki.gg/wiki/Stance and https://eldenring.wiki.gg/wiki/Poise
- Windows Central, Elden Ring melee guide (stance break → riposte): https://www.windowscentral.com/elden-ring-melee-combat-guide
- Steam community, Dark Souls III (poise versus hyperarmor; community): https://steamcommunity.com/app/374320/discussions/0/4328514571296816531
- LihFolk Vault V2: "Procedural Death Knockdown and Hit Reactions" (topple, skip rules), "Ragdolls and Physics-Based Animation", "Genre Playbook - Battlegrounds and Arena Fighters"

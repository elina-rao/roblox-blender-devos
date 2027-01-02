---
tags: [vfx, status-effects, debuffs, buffs, readability, pvp, burn, freeze, bleed, poison, shock, stun, silence, shield, roblox, r6]
source_confidence: medium (Deepwoken visuals from the wiki; readability rules from Riot's clarity article and the vault's style-guide notes; every per-status recipe here is rule of thumb, not yet built or playtested)
updated: 2026-11-05
---
# Status Effect VFX Language

> [!tldr]
> - Every status needs a **one-glance signature** that still reads in greyscale and at 40 studs: a **shape** (flames, mist, drips, bubbles, arcs, stars, shards, seal ring), a **body location** (feet, limbs, torso, head, neck), and a **motion direction** (rises, falls, jitters, orbits, sinks). Colour comes last and confirms the read.
> - Use **direction to split colour collisions**. Fire rises and is additive; blood falls and is matte. Poison bubbles pop upward from the torso; wind streaks sweep sideways. Regen pulses once per tick; poison streams.
> - **Onset and expiry are louder than the loop.** Give each status a short burst plus a one-shot sound when it lands, a quiet loop while it lasts, and a distinct "it ended" cue (puff, shatter, fade). Make an early cleanse (rolling out a burn, breaking ice) **louder** than a timeout.
> - **Show stacks by spreading over the body or speeding up**, not by adding layers. One burn stack covers the legs, two reach the torso, three reach the arms. The UI icon carries the exact number.
> - **Reserved signals stay reserved.** Red rim = hyperarmor, pale-gold orbiting stars = stun/daze, white flash = hit confirm. No element status may borrow them ([[Deepwoken Mantra VFX Language]] section 3).
> - Body VFX and UI icon are **one pair**: same shape, same colour, same stack number ([[Cooldown and Status Display]] section 4).

Revised 2026-11-05: Shield changed from pale gold (255,230,150), identical to the reserved stun stars (255,230,140), to a silver-white (235,240,255) outline, as found by [[Colour-blind Safe Combat]].
Revised 2026-11-05: element colour tokens propagated from [[Forge Elemental Variants]]. **Burn follows the fire element** to ember (255,95,20) with no (230,60,10) red end; **Bleed stays** (170,10,25); **Shock follows lightning** to periwinkle (150,160,255). Reasons and distances in §2.1. Yellow lightning is banned, so the yellow note is rewritten.

Labels: **[Docs]** Roblox documentation · **[Wiki]** Deepwoken wiki · **[Rule of thumb]** · **[Unverified]**.

## 1. Readability rules (why the table looks the way it does)

1. **Visual weight follows gameplay weight.** Riot's clarity article says hard or long crowd control must draw more attention than ordinary spells, and that noise must stay low in team fights. So the visuals run from loudest to quietest: hard CC (freeze, stun) > damage over time > movement and stat debuffs > buffs.
2. **Never hide the body.** In a Deepwoken-style game the opponent reads your *animation* to parry. Status VFX sit **on the silhouette edge or just outside it**: feet, the limb surfaces, above the head. They never cover the torso face-on with an opaque wash. Riot's skin rules point the same way: an always-on glow can be mistaken for an active ability, so persistent states stay subtle.
3. **One signature per status, never shared.** The Deepwoken wiki shows Shock as lightning particles and Electrified as swirling lightning on the torso. Players confuse them, so two statuses must differ in shape or location, not just intensity.
4. **Colour from [[Element Themes]], value from [[Color and Value for Readable VFX]].** Each status inherits its element's body hue and dark tone. Exception: Bleed keeps (170,10,25) so it never matches the blood element's attack colour (§2.1). Persistent layers run at **low brightness and high transparency** because they stay on screen for seconds.
5. **Everything is a pair:** body VFX + UI icon + sound. The icon uses the same silhouette as the body effect (flame icon ↔ flame particles), so a player who learns one learns the other.

## 2. Status table

All RGB, rate and timing values are **[Rule of thumb]** starting points for an R6 character at roughly 20-40 studs.

| Status | Shape and location | Colour (from Element Themes) | Motion | Loop sound | Onset cue | Expiry / cleanse cue | Stacks / intensity | UI icon |
|---|---|---|---|---|---|---|---|---|
| **Burn** | Flame flipbook licks on the legs, embers from the shins, thin dark-red smoke wisps | Body **ember (255,95,20)**, one colour (no red end), oxblood smoke (90,15,5); additive flames, matte smoke; see §2.1 | Rises (`Acceleration` +Y 6-10), flickers | Low crackle, very quiet for onlookers | 0.15 s ignite puff at the hit limb + whoomp | **Rolled out**: big grey-white steam puff + sharp hiss. **Timed out**: flames shrink over 0.3 s | Coverage: 1 = legs, 2 = + torso, 3 = + arms; `Rate` steps ×1, ×1.6, ×2.2 | Flame, angular border |
| **Chill** (slow from ice) | Cyan mist at the feet and forearms, a few frost specks | (150,220,255) body, navy dark (20,50,90); non-additive mist | Mist **sinks and pools**, specks fall slowly | Faint icy wind, optional | Frost-crack sparkle + crystal tinkle | Mist thins over 0.4 s, no sound | Frost creeps up the legs per stack; slowing the animation (`AnimationTrack:AdjustSpeed`) to match the slow sells it | Snowflake |
| **Freeze** (hard CC) | Ice shell around the whole body (mesh), plus a pale-blue Highlight fill | Shell (200,240,255) non-additive, white glints | **Pops in at full opacity in 1-2 frames**, no fade-in (ice that fades reads as mist) | None (silence sells "frozen") | Hard crack + flash on the shell | **Broken by a hit or mash**: shard burst + glass shatter, the loudest cue in the set. **Timeout**: cracks spread, then shatter | Mash progress = crack decals spreading over the shell | Ice cube, CC border |
| **Bleed** | Matte drips from the **struck limb**, small spurt on each tick | (170,10,25) body (kept; blood **attacks** use (130,0,20)), (50,0,5) dark; **non-additive**, no glow; see §2.1 | **Falls** (`Acceleration` −30 to −40), droplets hit the floor | None, wet tick on each damage tick | Spurt + wet slice at the wound | Drips stop; last drop falls | Drip rate per stack (×1, ×1.5, ×2); gore-off mode swaps to dark-red crystals ([[Weapon Trails and Impact VFX by Class]], maturity) | Droplet |
| **Poison** | Bubbles rising off the torso and shoulders that **pop**, thin sickly vapour | Acid yellow-green (170,220,40) with a deep purple dark (50,10,60); keep it away from regen's mint and wind's teal | Rises slowly, pops (size 0 → 0.3 → 0.4, transparency → 1) | Soft bubbling, quiet | Gurgle + green splash | Last bubbles pop, no new ones | Bubble rate and size by stack; healing-cut variant adds a purple tint | Skull-drop or flask |
| **Shock** (brief stun, about 1 s) | 2-3 **Beam arcs** jumping between random limbs, crackle flipbook on the torso | **Periwinkle (150,160,255)** with a white core (255,255,255), the lightning token; never yellow; see §2.1 | **Jitters**: re-randomised every 0.05-0.15 s, each arc lives ≤ 0.15 s | Electric buzz while it lasts | Sharp zap + 1-frame white flash | Arcs stop; small spark pop | n/a (short) | Bolt, CC border |
| **Paralysis** (long root or stun) | Fewer, slower arcs on the legs, limbs twitch (small animation) | Same as shock, dimmer | Slow jitter (every 0.3 s) | Low hum | Zap | Fizzle | Duration ring on the icon | Bolt with a lock |
| **Slow** (generic, non-ice) | Heavy grey-violet streaks **dragging down** from the shins, faint ground ring | Desaturated (120,110,150), no glow | Sinks, drags behind movement | None | Heavy thud | Streaks stop | Strength = streak length | Boot with a down arrow |
| **Stun / daze** (reserved) | 3 small stars or sparks **orbiting above the head** (radius 0.9, about 4 rad/s) | Pale gold (255,230,140); reserved | Orbits | Optional tweety ring, very quiet | Bonk + star pop | Stars fly off | Hard stun = 3 fast stars; daze = 2 slow, paler stars | Stars, CC border |
| **Weaken** (damage dealt down) | Dark wisps **dripping off the hands and weapon**; weapon trail dimmed | Murky violet-grey (90,70,110), non-additive | Sinks from the hands | None | Descending "deflate" whoosh | Wisps fade | Wisp rate by strength | Sword with a down arrow |
| **Armour break** (more posture/damage taken) | Broken **plate shards** slowly orbiting the torso, cracked-glint flickers | Metal grey (170,175,185) with orange crack glints (255,150,60) | Shards drift and wobble around the torso | None | Metallic crack + shard burst | Shards fall to the floor and fade | Shard count by severity | Cracked shield |
| **Silence** (no skills, M1 OK) | A thin **seal ring rotating around the neck** (like Deepwoken's Suffocate crosses), small glyphs on it | Desaturated violet (140,110,190) | Slow rotation | **None**, the silence is the cue | Muffled "thup" (high-pass cut) | Ring snaps and fades | n/a | Crossed-out mouth; on the owner's HUD a grid over skill icons (Dota 2 does this) |
| **Haste** (buff) | Forward-swept wind streaks at the feet; Trails on the foot attachments while moving | Pale teal (190,255,230), additive, low brightness | Streaks backward from the feet | None | Whoosh | Streaks shorten | Streak length by strength | Winged boot, round border |
| **Shield** (buff) | Outline-only Highlight or ForceField shell; ripples on hit; break burst | Silver-white (235,240,255), outline only; never gold, which belongs to stun | Slow breathing rim | None | Shield-up chime + ring | **Broken**: shell bursts outward + glass-metal crack. **Timeout**: quiet 0.25 s fade | Shell opacity = remaining shield | Shield, round border |
| **Regen** (buff) | **One pulse per heal tick**: a feet ring and 3 rising motes; nothing between ticks | Mint green (120,240,160) with white | Rises once per tick | None | Soft chime | Last pulse | Pulse size by heal amount | Plus sign, round border |

### 2.1 Burn, Bleed and Shock colours (decided 2026-11-05)

The element attacks moved to new tokens ([[Forge Elemental Variants]] §2). A status either follows its element or keeps its own colour. **[Computed]** with the method in [[Colour-blind Safe Combat]] (Oklab, Machado 2009 full severity; N / protan / deutan / tritan). The parry colour is still open (amber (255,170,40), gold or blue (100,190,255), [[Decisions Digest#Combat rules]] C1), so every candidate is checked.

| Status | Choice | Against the reserved signals and parry candidates | Why |
|---|---|---|---|
| **Burn** | **follows fire: ember (255,95,20)**, single colour, oxblood smoke | amber 0.16 / 0.17 / 0.11 / 0.17 (was **0.07** / 0.07 / **0.05** / 0.07 at (255,140,30)); gold ≥ 0.20; hyperarmor rim (255,40,40) **0.08 / 0.09 / 0.05 / 0.04** | The old Burn sat on the amber candidate, and its (230,60,10) red end was already **0.05 / 0.02 / 0.03 / 0.01** from the rim, so the old ramp touched both. Ember is clear of amber for normal vision, gold and Poison (deutan 0.07 → 0.13), and it is no closer to the rim than the old ramp's end. The rim separation is carried by shape and motion: flames rise from the legs and never form an outline; the rim is a pulsing silhouette Highlight that Burn never claims ([[Persistent Body VFX on R6]]). Burn = fire attack (0.00) is the same element on purpose; the attack is at the contact point, Burn on the legs |
| **Bleed** | **stays (170,10,25)** | rim 0.18 / 0.15 / 0.18 / 0.14 (dL 0.17, passes in greyscale); amber ≥ 0.29; ember Burn 0.23 / 0.23 / 0.23 / 0.16; Burn smoke 0.18 / 0.12 / 0.17 / 0.20 | Moving Bleed to the blood token (130,0,20) would make the blood attack and Bleed identical (0.00) and undo the reason blood moved. Kept apart, blood attack vs Bleed is 0.09 / 0.07 / 0.09 / 0.10, carried by location (one spatter at the contact point vs drips from the struck limb on a tick) |
| **Shock** | **follows lightning: periwinkle (150,160,255)**, white core | blue candidate 0.09 / 0.07 / **0.04** / 0.08; stun ≥ 0.22; Shield ≥ 0.23; Chill (150,220,255) 0.16 / 0.16 / 0.15 / 0.13 (was 0.07 at (120,200,255)) | (120,200,255) was 0.03 from the blue candidate. The proposed (170,225,255) in [[Colour-blind Safe Combat]] §4 is 0.03 from the ice body (the Shatter colour). Periwinkle splits Chill and Shock further than the proposal did. Shock is arcs between limbs; a parry is a one-shot star and ring at the weapons |

Not changed here, flagged for C1: the **Armour break** crack glints (255,150,60) are 0.05 from amber, and the metal-grey shards (170,175,185) are 0.04 from block steel (tolerable: shards orbit the torso, block sparks are at the weapon). Chill (150,220,255) is 0.10 from the blue candidate; the proposed Chill (110,190,255) would be **0.01**.

### Choices this table forces you to make

- **Yellow is contested.** Deepwoken uses yellow for Thundercall *and* for daze stars. This vault bans yellow for lightning (0.05 from stun gold): lightning and Shock are periwinkle, so pale-gold stars stay a reserved CC signal. Never use stars for an element.
- **Red is contested.** Burn embers, bleed, Bloodrend and hyperarmor are all red. Keep hyperarmor as a **pulsing rim Highlight**, bleed matte and falling, and burn additive and rising. The blood element's attacks use a darker matte (130,0,20) so they don't read as Bleed.
- **Green is contested.** Poison, regen and wind (Galebreathe) are all green in reference games. Split by hue (acid yellow-green, mint, pale teal) *and* by motion (pop, pulse, streak).
- **Invisible buffs?** Deepwoken gives speed boosts and mobility buffs no visual at all **[Wiki]**. That hides information from the opponent, which suits a stealthy game but hurts readable PvP. Decide per buff: anything that changes the fight's timing (haste, hyperarmor, shield) should be visible to the opponent.

## 3. Onset, loop and expiry timing

| Phase | Length | Content | Rule |
|---|---|---|---|
| Onset | 0.1-0.25 s | `Emit` burst at the hit limb + one-shot sound + the icon's 0.1 s pop on the HUD | Fires only on **new** application, never on refresh |
| Loop | Status duration | Low-rate stream (3-12 particles/s per emitter) | Readable at a glance, never flashing |
| Warning | Last 1 s | Stream rate halves and the icon blinks (or fades with reduced motion) | Optional; good for freeze and shields |
| Expiry | 0.2-0.4 s | Small fade or dissipation burst | Quiet |
| Cleanse | 0.2-0.4 s | Bigger burst + distinct sound (steam hiss, shatter, seal snap) | Louder than expiry; it is a skill outcome the opponent must notice |

## 4. Sound loops

- **One-shots carry the information; loops carry the mood.** Onset and cleanse sounds should be in the combat priority tiers ([[Combat Mix and Priority]]); loops sit in the lowest tier.
- Play loops **at full volume only for your own character**. Other players' loops are quiet 3D sounds with a short roll-off (about 30-40 studs), and only the **top-priority** status on each character gets a loop at all. Four characters each burning, bleeding and shocked would otherwise be twelve loops.
- Some statuses are cued by **the absence of sound**: freeze and silence. That only works if the onset cue is strong.
- Sound vs Audio API trade-offs are in [[Combat Audio in Roblox - Sound vs Audio API]].

## Common mistakes

- Colour as the only difference between statuses (green poison vs green regen vs green wind).
- An opaque fill tint or big glow on the torso that hides the animation the opponent needs to parry.
- Onset bursts that replay every time a status is refreshed, so a 5-hit burn combo strobes.
- No cleanse cue, so the attacker can't see the burn was rolled out.
- Ice that fades in, fire that falls, blood that glows.
- Borrowing reserved signals: red rims for a fire buff, stars for an element.
- A sound loop per status per character.
- Body VFX and UI icon that don't match in shape or stack count.

## Checklist

- [ ] Every status has a unique shape + location + motion; passes the greyscale test at 40 studs.
- [ ] Colours come from [[Element Themes]] (current tokens in [[Forge Elemental Variants]] §2); contested hues (yellow, red, green) resolved and written down (§2.1).
- [ ] Reserved signals (hyperarmor rim, stun stars, hit flash) used by nothing else.
- [ ] Onset burst + one-shot sound on new application only; distinct cleanse cue louder than expiry.
- [ ] Stacks shown by coverage or rate steps, matched by the icon's number.
- [ ] Loops: own character full volume, others quiet, top-priority status only.
- [ ] Each status pairs with an icon of the same silhouette ([[Cooldown and Status Display]]).
- [ ] Build and budget rules followed ([[Persistent Body VFX on R6]], [[Combining Status Effects Without Clutter]]).

## Sources

- Deepwoken Wiki, Status Effects (MediaWiki API, read 2026-11-05): burn fire particles and burn sub-type recolours, hyperarmor red highlight, daze yellow stars, bleed blood pouring, chill cyan smoke, frozen ice block, shock lightning particles, electrified swirling torso lightning, winded green spirals, poison green spirals, suffocate crosses around the neck, speed boosts with no visual: https://deepwoken.fandom.com/wiki/Status_Effects
- Riot Games, Clarity in League (dev blog): https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/
- VFX Apprentice, 10 League of Legends VFX design tips (primary vs secondary layers, keep effects short, healing green and frost blue): https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips
- Liquipedia Dota 2, Silence (grid over ability icons on the HUD) and Stun (whirling effect above the head): https://liquipedia.net/dota2/Silence · https://liquipedia.net/dota2/Stun
- Roblox docs, AnimationTrack (AdjustSpeed): https://create.roblox.com/docs/reference/engine/classes/AnimationTrack
- LihFolk Vault V2: Auras, Shields and Status Effects (status table, one Highlight owner, intensity value), Highlights and Selection Effects

Related: [[Status Effects in Reference Games]] · [[Persistent Body VFX on R6]] · [[Combining Status Effects Without Clutter]] · [[Status Effects]] · [[Stun Hitstun and Knockback]] · [[Auras and Charge-ups]] · [[Anime PvP VFX MOC]]

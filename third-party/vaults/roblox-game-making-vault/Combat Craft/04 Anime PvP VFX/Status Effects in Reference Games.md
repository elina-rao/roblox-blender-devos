---
tags: [vfx, status-effects, reference, deepwoken, elden-ring, souls, league-of-legends, dota2, genshin-impact, readability, ui]
source_confidence: medium (Deepwoken from the wiki's own wording; League from Riot's clarity article; Dota from Liquipedia; Elden Ring and Genshin from wikis and community research; no footage reviewed in this pass)
updated: 2026-11-05
---
# Status Effects in Reference Games

> [!tldr]
> - **Deepwoken**: each status has one body signature, usually a particle type on the character (fire for Burn, cyan smoke for Chill, an ice block for Frozen, lightning for Shock, blood for Bleed, yellow stars for Daze) plus a few **highlights reserved for states** (red = hyperarmor). Stack-based statuses use **objects stuck in the body** (Ironsing rods, Frostdraw crystals), so the count is visible. Some buffs deliberately have **no visual**.
> - **Elden Ring / Souls**: statuses **build up** on a meter that fills from hits and drains when the hits stop. The player sees their own build-up bars next to a status icon; the payoff is a **proc burst** (blood spray, frost burst) on the victim. Icon border shape separates temporary from permanent effects.
> - **League of Legends**: visual weight follows gameplay weight, so hard or long CC must stand out and everything else stays quiet. Silhouette is sacred; skins must be at least as clear as the base, and always-on glows are discouraged because they look like an active ability.
> - **Dota 2**: stun = a whirling effect **above the head** plus a stunned animation. Silence = a **grid over the victim's ability icons** on their HUD. The body shows *that* you're disabled; the HUD shows *what* you can't do.
> - **Genshin Impact**: the applied element is an **icon above the enemy's head** that fades as the aura decays and is consumed by a reaction. It's a clean model for "this target is primed for a combo".

Labels: **[Wiki]** · **[Official]** developer-published · **[Community]** fan research or guide · **[Unverified]**.

## 1. Deepwoken (the closest reference)

### Status signatures (Wiki wording, paraphrased)

| Status | What it does (short) | Body signature |
|---|---|---|
| Burning | DoT, ticks about 2.4×/s, disables passive regen; **rolling, sliding or water extinguishes it**, then 2 s burn immunity | Fire particles from the character. Sub-types recolour it: white, blue (Azure), purple (Cursed), black, hot pink, green |
| Chill | Slowed | Cyan smoke |
| Frozen | Encased, can't defend; mash or Vent to escape; a non-Frostdraw hit shatters it | Encased in an ice block |
| Crystal | Stacks; at the 6th application or a guard break, all crystals detonate | A pink crystal stacked on you per application |
| Shock | 1 s stun that **breaks hyperarmor**, brief slow | Lightning particles |
| Electrified | Less damage dealt | Swirling lightning on the torso |
| Winded | Slower swings | Green spirals |
| Suffocate | No casting (a silence) | 4 crosses rotating around the neck |
| Bleed | Extra damage in three ticks | Blood pouring out |
| Daze / True Daze | Fewer dodge frames, no sprint | Yellow stars around the character (true daze looks identical) |
| Hyperarmor / True Hyperarmor | Uninterruptible attacks | Red highlight (true hyperarmor looks identical) |
| Metal Rods | Rods stay in the body; the Ironsinger pulls with them | Rods stuck in the target |
| Blood Poison | Thresholds at 20-70% unlock effects | A dark red overlay on the **blood bar** (UI, not the body) |
| Wither | Lowers max health | A dark blue section on the **health bar** |
| Anti-Heal | Cuts healing | Purple smoke |
| Paralysis | Ragdolled and can't move | "ZZZ" marks from the head |
| Speed Boost / Mobility Buff | Faster | **No visual indicator** |
| Respite (out-of-combat heal) | Heals while standing still | White rings rising over the character |

### Lessons

1. **Particle type per status, element colour per source.** Burn stays "fire particles" whatever the recolour, so the shape keeps the read even when the colour changes.
2. **Stacks you can count are physical objects.** Rods and crystals sit on the body, one per stack. That's better than a number for a resource the *attacker* spends.
3. **Some debuffs belong on bars, not bodies.** Wither and Blood Poison change a bar segment instead of adding body VFX, which keeps the character clean. Use this for statuses that change *numbers* rather than *actions*.
4. **Identical visuals for variants hide information.** True hyperarmor and true daze look like the normal versions, and Shock vs Electrified gets confused. Fine for mind games, bad for a game that wants fair reads. Choose deliberately.
5. **Cleansing by movement is readable** because the action (roll, slide) is visible. Pair it with a clear extinguish cue ([[Status Effect VFX Language]] section 3).

## 2. Elden Ring and Souls build-up

- **Build-up model:** hits add to a hidden meter on the target; when it fills, the status **procs**, then the meter resets. Meters drain when build-up stops **[Community]**. The player's own build-up shows as small bars by the status area, so you can see poison or frost coming and back off **[Community; vanilla enemy build-up is not shown, which is why a mod adds enemy bars]**.
- **Proc as the cue:** the big visual moment is the proc (Hemorrhage spray, Frostbite burst), not the build-up. Most of the damage of Hemorrhage and Madness lands at the proc **[Wiki, Fextralife]**.
- **Frostbite** lasts 30 s, cuts damage negation and stamina recovery, and can be ended early with fire **[Wiki, Fextralife]**.
- **Icon borders:** square border = permanent or permanently sourced, diamond = temporary, no border = contextual **[Wiki, Fextralife]**. That's a shape code for duration, the same idea as this vault's round-buff/angular-debuff borders.

**For a Roblox PvP game:** build-up suits **bleed and frost** (a proc moment is very readable). Show it on the **attacker's lock-on target bar** as a thin coloured fill under the health bar, and on the victim's own HUD. Don't put a build-up meter on every overhead bar ([[Combining Status Effects Without Clutter]] section 2).

## 3. League of Legends

- **Weight matches impact.** Hard or long-duration CC has to stand out (Riot's example: Taric's stun is bright, has an audio wind-up and a clear hitbox). Attention should be proportional to damage, CC strength and dodgeability. Team fights must stay low-noise **[Official]**.
- **Silhouette first.** Each champion keeps one defining feature that never changes, even in skins. Skin abilities must be at least as clear as the base kit **[Official]**.
- **No permanent glow transformations** outside empowered states, because they can be mistaken for an active ability **[Official]**. For us: a persistent buff glow must be weaker than an active move's VFX.
- **Primary vs secondary layers**: gameplay-critical parts are high-value, high-opacity and sharp; flavour layers are low-value and soft. Lingering effects hide target silhouettes and cost overdraw **[Official style guide, via VFX Apprentice]**.
- Riot once asked players how loss-of-control should show; suggestions included per-CC-type screen flashes, per-CC sounds and a timer bar under health **[Community, 2013 red post]**. Treat it as an idea list, not shipped design.

## 4. Dota 2

- **Stun**: a special stunned animation and a whirling effect above the head **[Liquipedia]**. Above-the-head is the universal "can't act" zone; keep it free for hard CC.
- **Silence**: the silenced player's ability icons get a **grid overlay** on their HUD **[Liquipedia]**. Mute (items) got its own overhead effect in a later patch. *What* you can't do lives on your own HUD; *that* you're disabled lives on your body.
- **Hex** is a full model swap, the most readable disable possible, because it changes the silhouette.
- Valve's character art guide puts the lightest values on the upper body and head and the darkest at the feet, and keeps strong saturation to small accents **[Official, via Steam support]**. Status VFX at the feet (burn, slow) therefore sit in the darker zone and contrast well; status VFX at the head (stun) sit in the lightest zone and need a darker outline to read.

## 5. Genshin Impact

- Applying an element leaves a **decaying aura** on the target, shown as the **element's icon above the enemy's head** (near the health bar). A second compatible element consumes it in a reaction **[Community]**.
- The icon appears a frame or two late and **pulses, then fades** as the aura expires, so the exact end is hard to read **[Community, KQM]**.
- Aura durations scale with the strength of the application (a stronger application lasts longer) **[Community, KQM]**.
- **For a Roblox anime fighter:** if your elements combo (for example ice then lightning = shatter), a small **overhead element pip** on the target is a cheap, legible "primed" marker that costs no particles. Keep it on the overhead bar, which already exists ([[Combat HUD Design]]).

## 6. What to copy, summarised

| Problem | Best reference | Copy this |
|---|---|---|
| Which status is on that player? | Deepwoken | One particle type per status, element-coloured |
| How many stacks? | Deepwoken (rods, crystals) | Physical tokens on the body for attacker-spent stacks; icon number for the rest |
| When will it proc? | Elden Ring | A build-up fill on the target bar and your own HUD, plus a big proc burst |
| How loud should it be? | League | Visual weight = gameplay weight; hard CC loudest |
| What can't I do? | Dota 2 | Grid or lock over the affected buttons on the victim's HUD |
| Is the target primed? | Genshin | Overhead element pip that fades with the aura |

## Common mistakes

- Copying Deepwoken's identical-looking variants (true hyperarmor, true daze) without deciding that hidden information is what you want.
- A build-up meter on every overhead bar for every status.
- Persistent buff glows as bright as an active move.
- Using above-the-head space for anything but hard CC.
- Element pips that don't fade as the aura expires.

## Checklist

- [ ] Decided per status: body VFX, bar change, overhead pip, or HUD-only.
- [ ] Build-up statuses (if any) have a visible fill and a proc burst.
- [ ] Hard CC uses the head zone; nothing else does.
- [ ] Buff glows weaker than active moves.
- [ ] Variant statuses look different unless hiding them is a deliberate mind game.

## Sources

- Deepwoken Wiki, Status Effects (MediaWiki API, read 2026-11-05): https://deepwoken.fandom.com/wiki/Status_Effects
- Riot Games, Clarity in League: https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/
- VFX Apprentice, 10 League of Legends VFX design tips: https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips
- Surrender at 20, Future Feature Discussion: Loss of Control Indicators (2013): https://www.surrenderat20.net/2013/01/future-feature-discussion-loss-of.html
- Liquipedia Dota 2: Stun https://liquipedia.net/dota2/Stun · Silence https://liquipedia.net/dota2/Silence · Hex https://liquipedia.net/dota2/Hex
- Valve, Dota 2 Character Art Guide (Steam support): https://help.steampowered.com/faqs/view/0688-7692-4D5A-1935
- Elden Ring Wiki (Fextralife), Status Effects (icon borders, Frostbite 30 s): https://eldenring.wiki.fextralife.com/Status+Effects
- Elden Ring wiki.gg, Status Effects (build-up meter): https://eldenring.wiki.gg/wiki/Status_Effects
- Nexus Mods, Elden Ring status bars mod (enemy build-up bars added by a mod): https://nexusmods.com/eldenring/mods/6968
- KQM Theorycrafting Library, Enemy Elemental Gauge (overhead icon delay, fade, durations): https://library.keqingmains.com/evidence/combat-mechanics/enemy-mechanics/enemy-elemental-gauge
- Fextralife Genshin wiki, Elements (decaying aura): https://genshinimpact.wiki.fextralife.com/Elements

Related: [[Status Effect VFX Language]] · [[Deepwoken Mantra VFX Language]] · [[Deepwoken Combat Breakdown]] · [[Cooldown and Status Display]] · [[Reference Game Comparison]] · [[Anime PvP VFX MOC]]

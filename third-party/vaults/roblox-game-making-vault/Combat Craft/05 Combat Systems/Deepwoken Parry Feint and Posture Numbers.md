---
tags: [combat, deepwoken, parry, feint, posture, guard-break, block, frame-data, reference]
source_confidence: medium (pass 3: official patch notes mirrored on the wiki's Version History pages 2021-2026, wiki pages rev. Oct-Nov 2026, and my own 60 fps frame counts; the base parry window is still only an inference)
updated: 2026-11-05
---
# Deepwoken Parry Feint and Posture Numbers

> [!tldr]
> - **Parry** (tap or hold F): the parry starts on the key press. Cooldown **1.2 s** (cut from 1.5 s in the 16 Feb 2026 patch). A **successful parry resets the cooldown** and gives **auto-parry**: **0.45 s since the 21 Mar 2026 patch** (it was 0.3 s; the Combat Mechanics wiki page still says 0.3). If you miss, keep holding F and you block.
> - **The base parry active window is still not published.** Pass 3 found one indirect clue: since March 2024, base dodge frames against M1s and criticals have been set equal to the base parry window. Patch-note arithmetic on Safety Dance then puts that window near **0.2 s** (my inference, low confidence). High ping adds up to **+0.1 s** of parry frames (Feb 2024 patch). The "0.5 s" from the fan Q&A is wrong or long out of date.
> - **Parry stun** (the attacker's lockout) scales with the swing-speed difference: **0.2–0.4 s, 0.3 s between equal weapons** (Oct 2024). The **Nov 2025 patch raised M1 parry stun by about a third**, so roughly **0.4 s** between equal weapons now (derived). My frame count of an M1-only parry trade (2024 footage) gave **27–35 frames (0.45–0.58 s) from one parry spark to the next**.
> - **Guard break** happens when a blocked hit would push posture past max. Stun is **1.05 s** (two wiki pages agree) and posture resets. Two-handed stance deals **+10% posture damage**. Posture-damage multipliers soft-cap at **1.5x** and hard-cap at **1.75x**. Incoming posture damage can't be reduced below **0.5x**.
> - **Base hitstun is about 0.9 s.** A hit stops the victim's M1 for a little longer than it stops their roll. A parry stuns the attacker, which gives the parrier the next swing (the "parry trade").
> - **Feints** (M2 during windup): **the wiki is right, the endlag is tiny.** Patch notes give it as 0.25 s → 0.2 s (Nov 2023), then scaled by swing speed (none at 0.6x or slower), a 0.3 s maximum (Oct 2024), then **halved in Feb 2026, so about 0.15 s at most now**. The "2 s" in SpidersDW's video matches the **feint cooldown**, not the endlag. Mantra feints cost the Ether, don't start the mantra cooldown, and skip the M1 feint endlag.
> - **Posture regen rate is still unpublished.** What is known: base posture went from 19 to 20 in Feb 2026, Battle Tendency gives +20% regen, and a parried attacker takes back 75% of the move's posture damage (posture guide).

Labels: **Patch** = official patch notes as mirrored on the wiki's Version History pages (copied from the game's Discord update posts) · **Wiki** = Deepwoken Fandom wiki through the MediaWiki API, revision dates checked 5 Nov 2026 · **Measured (pass 3)** = my own frame count, method in [[Frame-Stepping Method for Combat Footage]] · **Measured** = a community video that frame-counted something · **Guide** = a player guide's claim · **Derived** = my arithmetic from the sources named · **Unknown**.

## 0. Numbers table (pass 3)

| Value | Number | Source | Confidence |
|---|---|---|---|
| Parry cooldown | 1.2 s (1.5 s before 16 Feb 2026) | Patch 16 Feb 2026; Wiki Combat Mechanics | High |
| Parry cooldown after whiffing in hitstun or shaky block | 1 s (Mar 2024 value, from 1.5 s; not re-stated after the 2026 cut) | Patch 29 Mar 2024 | Low (dated) |
| Auto-parry after a success | **0.45 s** (0.3 s before 21 Mar 2026) | Patch 21 Mar 2026. The wiki Combat Mechanics page is stale | Medium-high |
| Base parry active window | **About 0.2 s (inferred)**. Not stated anywhere | Derived: Patch 22 Mar 2024 sets base dodge frames vs M1s and crits equal to the parry window, and a 5% Safety Dance multiplier was "about 0.011 s", so the window is about 0.22 s. The same notes also say +10%, which would give 0.11 s | **Low** |
| Ping compensation on parry | Up to +0.1 s of extra parry frames at high ping (averaged, spikes ignored) | Patch 23 Feb 2024 | Medium (not re-confirmed since) |
| Parry stun (attacker lockout) | 0.2–0.4 s by swing-speed difference, 0.3 s at equal speed (Oct 2024); M1 parry stun +~33% (Nov 2025), so about 0.27–0.53 s and 0.4 s at equal speed now | Patch 4, 11 and 18 Oct 2024; Patch 15 Nov 2025; 2025-26 range derived | Medium (2024 numbers) / Low (derived current) |
| Parry-trade cycle, spark to next spark (M1s only) | 27–35 frames = 0.45–0.58 s. n = 5 intervals in 2 trades, alternating about 28 then 35 frames | **Measured (pass 3)**: SpidersDW "Parry Trade" video (Apr 2024 upload, 60 fps CFR, 720p), yellow-spark detector plus manual check of each onset, ±1 frame (±17 ms) per onset | Medium for 2024; it has shifted since then because parry stun went up in Nov 2025 |
| Parry spark VFX length | About 5–6 frames bright (0.08–0.1 s) | Measured (pass 3), same clip | Medium |
| Auto-parry catching a multi-hit | 3 sparks inside about 0.27 s against one mantra, consistent with a ≥0.27 s auto-parry (0.3 s at the time) | Measured (pass 3): SpidersDW feint-tips video (Jun 2024), 30 fps sheet | Low |
| M1 feint endlag | About 0.15 s at most now (derived: 0.3 s max from Oct 2024, halved Feb 2026). None at 0.6x swing speed or slower (Dec 2023 rule) | Patch 24 Nov 2023, 19 Dec 2023, 8 Mar 2024, 11 Oct 2024, 16 Feb 2026 | Medium |
| M1 feint cooldown | Not stated as a number. Landing an M1 lowers it to 1 s if it's higher (Mar 2024), so the base is above 1 s. SpidersDW's "2 s" fits | Patch 8 Mar 2024; Guide (SpidersDW, Nov 2023) | Low-medium |
| Mantra (spell) feint cooldown | 2 s when introduced (Mar 2022) | Patch 20 Mar 2022 | Low (dated) |
| Guard-break stun | 1.05 s (Unbreakable: about 0.7 s) | Wiki Combat Mechanics and Talents; Guide (posture guide, 2025) | High |
| Posture returned to a parried attacker | 75% of the move's posture damage, never below 50% after modifiers | Guide (posture guide); matches the wiki's 0.5x floor | Medium |
| Shield penalty on parry posture restore | 40% less posture restored (was 80% before Dec 2023) | Patch 1 Dec 2023; Guide | Medium |
| Base posture | 20 (19 before 16 Feb 2026) | Patch 16 Feb 2026 | Medium-high |
| Passive posture regen rate | **Unknown**. Battle Tendency +20%, Warrior's Pendant Earrings +20% (35% in some cases). Off while sprinting or blocking, and paused by Shock or Paused Posture | Wiki Talents; Guide | Unknown (rate) |

**Why the parry-trade cycle is not the parry stun.** The spark-to-spark time is how long the parrier needs to start and land their return swing after the parry (recovery plus M1 windup plus travel). The attacker's parry stun only has to be longer than that gap minus their own parry startup. The alternating 28/35 pattern fits two weapons with different swing speeds, which matches the patch rule that parry stun depends on the swing-speed difference.

## 1. Parry

| Rule | Value | Label |
|---|---|---|
| Input | F. Tap and hold behave the same, because the parry happens at the start of the press | Wiki |
| Cooldown | 1.2 s (1.5 s until Feb 2026) | Wiki (Combat Mechanics) + Patch |
| Reset on success | Yes, you can parry again right away | Wiki |
| Auto-parry after a success | 0.45 s since Mar 2026 (the wiki page still says 0.3 s). You can attack during it, but that's risky. Feinting, casting a mantra or spitting clears it | Patch (21 Mar 2026, 8 Mar 2024, 22 Mar 2024, 24 Jan 2025) |
| Base active window | **Not published.** Inferred at about 0.2 s (see table 0). The fan Q&A's 0.5 s and the Minecraft mod's 10 ticks are not Deepwoken values | Derived (low) |
| Modifiers | Training Wheels set talent: +20% parry frames. Defensive Stance (rapier): more frames at low HP. Careful Stance (Apprentice Rapier): more auto-parry | Wiki (Talents, Beginner's Brace) |
| Directional? | Parry works **from any direction**, behind included. Block is front-only unless an attack has the 360° block property | Wiki |
| What it cancels | Every attack except some monster attacks, and that attack's damage. Physical mantras are interrupted even when their animation keeps playing. Many projectiles still need a roll | Wiki |
| Reward to defender | Lowers your posture. Speed boost of 12.5% for 0.5 s (Fast Blade: 27.5% for 1.5 s) | Wiki (Talents) |
| Penalty to attacker | Parry stun: a short delay before they can attack, plus slower movement. Posture damage to the attacker | Wiki + Guide (SpidersDW) |
| Parry-stun exceptions | Aerials and uppercuts are reportedly not limited by parry stun, so they can beat the parry trade | Guide (SpidersDW, "Top 5 PvP Mechanics") |
| Heavy weapons | "Return swing": the first M1 after a successful parry gets hyperarmor | Wiki (Weapons) |
| Parry telegraph cue | Distinct stance and a quiet "whoosh" sound right after the F press | Wiki |
| Success cue | A large yellow spark where the weapons clash | Wiki (Terminology) |

**Parry trade.** Parry stun is long enough that the parrier always swings first. Fights between equal players therefore alternate: swing, get parried, parry, swing. Builds aren't equal in these trades. Ping, FPS, swing speed (a 0.98 dagger against a 0.6 heavy) and mantras decide who has the edge. Players on a weak build should feint or mix up instead of trading (SpidersDW, "Parry Trade" video).

**Turn priority** (wtfnickhax beginner guide): blocking or parrying gives you the right to the next swing. With equal weapons, if both players swing, the defender's swing wins. A light weapon can still follow up before a heavy recovers, even after the heavy blocked it.

## 2. Block, shaky block and posture

| Rule | Value | Label |
|---|---|---|
| Block | Hold F once the parry stance ends. Hits fill posture instead of costing HP (plus chip damage per weapon) | Wiki |
| Guard break trigger | The blocked hit that would push posture past max breaks the guard | Wiki |
| Guard-break stun | **1.05 s** (Rending Impact's knockdown adds about 0.15 s) | Wiki (Combat Mechanics + Talents) |
| Posture after a break | Resets (Aegis of Tenacity removes the reset and cuts posture damage taken by 75%) | Wiki (Terminology, Talents) |
| Instant guard break | Attacks with the "Guardbreak" glyph break a block at any posture. Examples: greatsword and club criticals, level-5 elemental mantras | Wiki (Telegraphs) |
| Two-handed stance | +10% posture damage on M1s and criticals | Wiki (Combat Mechanics + Weapons) |
| Posture-damage multiplier cap | Soft cap 1.5x (anything above it counts half), hard cap 1.75x | Wiki |
| Posture-damage resistance floor | You always take at least 0.5x | Wiki |
| Quality stars | +4% weight (posture damage and max posture) per star, one of three possible rolls | Wiki (Weapons) |
| Max flat posture | 70, as of 21 Feb 2025 | Wiki trivia (dated) |
| Regen | Passive when you're not sprinting or blocking. Also from parries, a face-to-face taunt (spit) and talents. **No rate published.** One guide calls passive regen "extremely slow" | Wiki + Guide (wtfnickhax) |
| Shaky block | A parry press right after being hit gives a block-disabling hitstun: arms shake, you cover your head, and the posture bar gets a red highlight. Its length scales with swing speed, capped at −20% at 1.2x | Wiki |
| Hit while blocking? | If you are hit, your block is disabled and you can only parry (or Vent) | Wiki |
| Block movement | The blocker can act slightly before the attacker, but by less than after a parry | Wiki |

**Weapon weight drives posture.** Blocked M1s deal posture damage by **weapon weight**, not by damage. Light weapons are hard to parry and easy to block. Heavy weapons are easy to parry, but they wreck blocks (Terminology example).

## 3. Hitstun and stun

| Rule | Value | Label |
|---|---|---|
| Base hitstun | about 0.9 s (implied by the Shock note: Shock's 1 s stun "adds only 0.1 s") | Wiki (Status Effects) |
| What a hit does | Slows the victim, disables rolling, cancels their attack, and **removes the hitbox of any mantra they are casting** even though its animation and VFX keep playing | Wiki |
| M1 lockout | After being hit you can't M1 for a little longer than you can't roll, so you can't mash through combos | Wiki |
| Shock (Thundercall) | 1 s stun that breaks hyperarmor (it doesn't stop parrying), 25% slow, posture regen off for 1 s | Wiki |
| Hyperarmor | Uninterruptible except by Vent and Shock; shown as a red highlight on the character. True hyperarmor ignores both and looks identical | Wiki |

## 4. Feints and cancels

| Rule | Value | Label |
|---|---|---|
| M1 feint | M2 while the weapon is drawn back. Holding M2 feints as early as possible | Wiki |
| M1 feint endlag | **Resolved (pass 3).** About 0.15 s at most now, and none for swing speeds of 0.6x or slower. Patch history: 0.25 → 0.2 s (Nov 2023), swing-speed scaling (Dec 2023), 0.3 s max (Oct 2024), halved (Feb 2026). SpidersDW's "2 second end lag" (Nov 2023, when endlag was 0.2 s) must mean the feint *cooldown*, which has its own HUD icon | Patch + Derived |
| Feinting a running attack or uppercut | Only by casting a mantra just before the strike | Wiki |
| Flourish | Can only be feinted with a mantra. Endlag can be skipped by casting a mantra | Wiki |
| Criticals | Most can't be feinted | Wiki |
| Mantra feint | M2 during the mantra windup. **Ether isn't refunded.** The mantra **doesn't go on cooldown** | Wiki (Combat Mechanics + Mantras) |
| Mantra-cancelling an M1 | Casting a mantra during M1 windup cancels the M1 and **skips the M1 feint endlag** | Wiki + Guide |
| Double feint | M1, cancel it into a mantra, feint the mantra. Baits the parry, then the roll | Wiki + Guide |
| Airswing | Deliberately whiffing a fast, low-endlag M1 works as a feint without spending the feint cooldown | Wiki (Terminology) |
| Movestack | Inputting a move just after another queues it; the character **flashes white** before the queued move | Wiki (Terminology) |
| Auto-parry masking | Some crits and mantras give auto-parry when they're parried, so the opponent can attack while their animation is hidden. Good players parry blind during it, and guard-break mantras punish that habit | Guide (SpidersDW) |

## 5. What to copy for an R6 anime PvP game

```lua
--!strict
-- ReplicatedStorage/Combat/GuardTuning.luau  (UNTESTED; Deepwoken-like starting values)
-- Base parryWindow is a design choice. Deepwoken's own value is only inferred (~0.2 s, low confidence).
return {
	parryWindow = 0.20,        -- our choice; matches the pass-3 inference. Measure on 150 ms ping before you widen it
	parryGrace = 0.06,         -- server receive-time grace (see Block Parry and Posture); DW grants up to +0.1 s at high ping
	parryCooldown = 1.2,       -- Patch Feb 2026 / Wiki
	parryResetsOnSuccess = true,
	autoParryAfterSuccess = 0.45, -- Patch Mar 2026 (was 0.3)
	parryStunAttacker = 0.40,  -- DW equal-speed M1 value, derived; scale by swing-speed difference (0.27-0.53)
	guardBreakStun = 1.05,     -- Wiki
	hitstunBase = 0.9,         -- Wiki (implied)
	twoHandPostureMult = 1.10, -- Wiki
	postureMultSoftCap = 1.5,  -- Wiki: excess counts half
	postureMultHardCap = 1.75, -- Wiki
	postureTakenFloor = 0.5,   -- Wiki
	feintEndlagMax = 0.15,     -- Patch-derived (0.3 halved, Feb 2026); 0 at swing speed <= 0.6x
	feintCooldown = 2.0,       -- guide claim; base is > 1 s per patch notes; tune
	feintCooldownAfterHit = 1.0, -- Patch Mar 2024: landing an M1 lowers it to 1 s
	mantraFeintRefundsEther = false, -- Wiki
	mantraFeintStartsCooldown = false, -- Wiki
}
```

Clamp the posture multiplier like this: `m = if m > 1.5 then 1.5 + (m - 1.5) * 0.5 else m; m = math.min(m, 1.75)`.

## Disagreements and open points

| Point | Side A | Side B |
|---|---|---|
| Base parry window | Unknown on the wiki and in all patch notes | Fan Q&A and a fan mod: 0.5 s. Pass 3 inference from patch notes: about 0.2 s (low). Still open |
| M1 feint endlag | Wiki: very slight. **Patch notes agree: 0.2-0.3 s, halved to about 0.15 s in 2026** | SpidersDW: about 2 s, which is the feint cooldown. **Resolved in pass 3** |
| Auto-parry length | Wiki Combat Mechanics: 0.3 s | Patch 21 Mar 2026: 0.45 s. **Patch wins; the wiki page wasn't updated** |
| Posture regen speed | Wiki: passive regen exists | wtfnickhax: "extremely slow". No number in any patch note either |
| Lightspeed Reflexes | Pass-1 note: auto-parry frames after a feint | Current wiki: a 60% speed boost for 5 s when you parry after feinting. **Wiki wins; the pass-1 claim is corrected** |
| Uppercut windup "0.9" | Wiki says "windup speed of 0.9" regardless of weapon | It doesn't say whether that's seconds or a swing-speed multiplier |

## Common mistakes
- Copying "0.3 s parry window". That number was Deepwoken's post-success auto-parry (now 0.45 s), not the window.
- Trusting a wiki overview page over the Version History pages. The overview still says 0.3 s auto-parry eight months after the patch changed it.
- Reading a parry-trade cycle (spark to spark) as the parry stun. The cycle also includes the return swing's windup.
- A parry with no cooldown reset on success. Deepwoken's reset is what makes multi-hit strings parryable and the parry trade possible.
- Blocks that work from behind. Deepwoken blocks are front-only, while parries are omnidirectional.
- Letting a hit keep a casting mantra's hitbox alive. Deepwoken removes the hitbox but keeps the VFX.
- Feints that cost nothing. Deepwoken has a feint cooldown icon, and mantra feints still spend Ether.
- No hyperarmor exceptions. Some answer (Vent, Shock) has to break armour.

## Checklist
- [ ] Parry cooldown with reset on success, and post-success auto-parry.
- [ ] Parry omnidirectional and block frontal (or a deliberate choice otherwise).
- [ ] Guard-break stun of about 1 s with posture reset; instant-break moves flagged and glyph-telegraphed.
- [ ] Posture damage driven by weapon weight, with multiplier caps.
- [ ] Hitstun cancels the victim's mantra hitbox.
- [ ] Feint cooldown, mantra-feint Ether cost, mantra-cancel of M1 windup.
- [ ] Parry-stun exceptions (aerials, uppercuts) decided on purpose.
- [ ] Parry stun scaled by swing-speed difference, and longer than the defender's return-swing gap.
- [ ] Feint endlag short (about 0.15 s) and the feint cooldown doing the real limiting.
- [ ] Every value measured in two-client tests at 50, 150 and 250 ms.

## Sources
- **Official patch notes** as mirrored on the wiki's Version History pages (read through `api.php?action=parse` on 5 Nov 2026): [Version History/2026](https://deepwoken.fandom.com/wiki/Version_History/2026) (16 Feb, 21 Mar 2026) · [2025](https://deepwoken.fandom.com/wiki/Version_History/2025) (15 Nov 2025) · [2024](https://deepwoken.fandom.com/wiki/Version_History/2024) (23 Feb, 8, 22, 29 Mar, 4, 11, 18 Oct, 23 Dec 2024) · [2023](https://deepwoken.fandom.com/wiki/Version_History/2023) (24 Nov, 1, 19, 22 Dec 2023) · [2022-2021](https://deepwoken.fandom.com/wiki/Version_History/2022-2021) (20 Mar 2022)
- Frame counts (pass 3): SpidersDW [Top 3 Tips to MASTER the Parry Trade](https://www.youtube.com/watch?v=Fsc2AeipoJY) (uploaded 8 Apr 2024; 3:01-3:07) · SpidersDW [Top 3 Tips to Master FEINTING](https://www.youtube.com/watch?v=dRDYEj9Wt1A) (12 Jun 2024; 0:33) · method in [[Frame-Stepping Method for Combat Footage]]
- miggys, [The COMPLETE Posture Guide](https://www.youtube.com/watch?v=grTY5Wd0kVA) (75% posture back when parried, shield −40%, Unbreakable 0.7 s, Tenacity about −75% by the creator's test)
- Deepwoken Wiki (Fandom, read through the MediaWiki API on 5 Nov 2026): [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (rev. 11 Oct 2026) · [Talents](https://deepwoken.fandom.com/wiki/Talents) (rev. 5 Nov 2026) · [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects) · [Weapons](https://deepwoken.fandom.com/wiki/Weapons) · [Terminology](https://deepwoken.fandom.com/wiki/Terminology_(game)) · [Mantras](https://deepwoken.fandom.com/wiki/Mantras) · [Beginner's Brace](https://deepwoken.fandom.com/wiki/Beginner%27s_Brace)
- YouTube, SpidersDW: [Top 5 PvP Mechanics](https://www.youtube.com/watch?v=ijaYMFGxQVY) (feint endlag, parry stun, masking) · [Parry Trade tips](https://www.youtube.com/watch?v=Fsc2AeipoJY) · [240 vs 60 FPS](https://www.youtube.com/watch?v=7KouRKzjTj0) (reaction time 270 → 190 ms; light weapons and guard breaks are the hardest reactions)
- YouTube, wtfnickhax: [Beginners Combat Guide](https://www.youtube.com/watch?v=J8wrS-1WUFw) (turn priority, posture regen, HUD)
- YouTube, Frznmt: [Feinting Masterclass](https://www.youtube.com/watch?v=vsyeUJs7nTU)
- [Deepwoken Wiki discussion: Parry frames](https://deepwoken.fandom.com/f/p/4400000000000533285) (old fan Q&A)
- [Block, Parry, Dodge mod (Modpack Index)](https://www.modpackindex.com/mod/60239/block-parry-dodge) (fan mod, analogy only)
- [BetaHub: Parried attacks still apply damage and posture](https://app.betahub.io/projects/pr-8346521607/issues/298) (bug report, Nov 2025)

Related: [[Frame-Stepping Method for Combat Footage]] · [[Deepwoken Mechanics Reference]] · [[Block Parry and Posture]] · [[Input Buffering Cancels and Feints]] · [[Stun Hitstun and Knockback]] · [[Deepwoken Dodge Roll and Tempo]] · [[Deepwoken Combat Audio and UI Cues]] · [[Combat Systems MOC]]

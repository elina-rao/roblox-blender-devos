---
tags: [combat, ultimate, awakening, install, meter, super, design, roblox, server-authority]
source_confidence: medium (TSB/JJS rules from Fandom wikis and one secondary guide; SF6/Tekken/For Honor/Overwatch from SuperCombo, Wavu, For Honor and Overwatch wikis read 2026-11-05; our values are rule of thumb; server sketch untested)
updated: 2026-11-05
---
# Ultimate and Awakening Meters

> [!tldr]
> - Three shapes of "ultimate": **install/awakening** (a timed moveset swap: TSB, JJS ~60 s, SF6 install supers), **single big move** (Overwatch, Tekken Rage Art, SF6 SA3), and **awakening with one-use moves inside** (TSB Saitama's Serious Mode, Garou's The Final Hunt once per awakening). The third is the best fit for an anime game: a climax state plus one clip-worthy finisher.
> - **Activation is the vulnerable moment.** JJS protects it (invulnerable intro + heal); Overwatch doesn't (spent at activation, never refunded if interrupted). Protect the intro only if it can't be used as an escape: no activation while stunned, grabbed or in a cinematic; intro i-frames ≤1 s.
> - **The bar becomes the timer** (TSB since Sept 2023, SF6 install supers, Tekken Heat). No gain while active (Overwatch). The meter refills only after the awakening ends.
> - Awakened players must stay **answerable**: TSB lets Blade Master and Hero Hunter counter every awakened move except The Final Hunt; Revenge keeps guard-break vulnerability; Rage Arts are −18 on block; Tekken Heat Burst and SF6 Drive Reversal can't KO. Cap ult damage at ≤30% HP at our pace **after every bonus**, so a base of ≤27.3% leaves room for the +10% low-HP bonus ([[Power Budget and Kit Balancing]]).
> - **Our default**: awakening 25 s, 0.8 s protected intro (the only awakening protection), heal 10% HP, two awakened skill swaps + one one-use finisher (≤30% HP after bonuses, hit-confirmed cinematic ≤3.0 s), meter from [[Designing a Combat Meter]].

Revised 2026-11-05: the activation gate now checks `GrabbedBy ~= nil`; it read a `Grabbed` attribute that nothing writes ([[Grab System Architecture]], [[Combat Network Protocol]] §9).

Canonical name: the activation check reads `GrabbedBy` (written by the grab system, [[Grab System Architecture]]); the activation remote is `Intent` verb Ult; see [[Combat Network Protocol]].

Revised 2026-11-05 (found by [[Ultimate Showcase]]): (1) the ≤30% HP cap applies **after** the optional low-HP bonus, so base finisher damage is ≤27.3% (27.3 × 1.1 ≈ 30). (2) Awakening protection is one value: 0.8 s intro i-frames; [[Multiplayer Cinematics and Fairness]] no longer gives a 2–3 s range. (3) Finisher films are ≤3.0 s, a hard cap for every taken-camera film in this game, with protection ≤3.25 s; the ~4 s "top tier" in [[Ultimate Move Staging]] was a TSB reference, not our budget. (4) "≥ −0.4 s on block" reworded to "−0.40 s or worse on block (≤ −0.40 s, punishable)".

Labels: **[Wiki]** Fandom/other wikis · **[FG]** SuperCombo, Wavu · **[Guide]** · **[Vault]** · **[Ours]**.

## 1. Shapes

| Shape | What you get | Games | Strength | Risk |
|---|---|---|---|---|
| **Install / awakening** | New moveset or buffed moves for a duration | JJS (~60 s, heals on activation) **[Wiki]**; TSB Garou Rampage 40 s **[Vault: [[Kit Structures in TSB JJS and Deepwoken]]]**; SF6 install Level 2 supers turn the meter into a timer **[FG]**; For Honor Revenge 7.5 s **[Wiki]** | A whole phase of the fight changes; great for spectacle | Long installs in duels = one player is "the boss" for a minute |
| **Single big move** | One attack | Overwatch (100% consumed on activation) **[Wiki]**; Tekken Rage Art (once, removes Rage) **[FG]**; SF6 SA1–3 **[FG]** | Clear decision: when to throw it | Whiff = meter wasted; needs a hit-confirm or it's a coin flip |
| **Awakening + one-use moves** | Timed state plus finishers you can use once each | TSB The Strongest Hero: Serious Mode ends when a move is used; four one-use moves **[Vault]**; Garou: The Final Hunt once per awakening **[Vault]** | State for pressure, a finisher for the climax | Every one-use move needs a counter |
| **Super Awakening** | A second, stronger awakening reached by landing a move during the first | JJS Ten Shadows and Perfection **[Wiki]** | Escalation, rewards skill inside the awakening | Snowballs hard; only for FFA servers |

## 2. Rules that recur

| Rule | Who | Our call [Ours] |
|---|---|---|
| Meter fills from damage dealt only | JJS awakening (~286 damage) **[Wiki]** | No: mixed dealt/taken with catch-up ([[Designing a Combat Meter]]) |
| Character-specific fill speed | TSB Saitama fills twice as fast (wiki; a guide gives 200 vs 350 points); Brutal Demon gets ~50% of damage taken as meter (guide) | Yes, as a kit identity lever, but within ±25% |
| Kept on death | TSB (guide); JJS loses it only when switching characters **[Wiki]** | Battlegrounds mode yes; ranked duel resets per round |
| Heals on activation | JJS complete characters; Vessel heals 45 HP **[Wiki/Vault]** | 10% HP, never a full heal |
| Invulnerable intro | JJS ("a short sequence where they become invulnerable") **[Wiki]** | 0.8 s, can't activate while stunned/grabbed/in a cinematic |
| No refund if interrupted | Overwatch **[Wiki]** | Not needed if the intro is protected |
| No gain while active; ult damage builds nothing | Overwatch **[Wiki]**; SF6 supers build no Super meter **[FG]** | Yes |
| Switching character keeps a little | Overwatch keeps ≤15% of the new cost **[Wiki]**; JJS loses all **[Wiki]** | Lose all (we have fixed kits) |
| Low-HP version of the super | SF6 Critical Art under 25% HP **[FG]**; Tekken Rage Art damage scales with HP left **[FG]** | Optional: +10% finisher damage under 25% HP; no extra properties. The 30% cap includes it: base ≤27.3% |
| Some specials cost awakening meter | JJS Vessel's throwable punch costs 3% awakening **[Vault]** | No: keep the climax meter for the climax |

## 3. What keeps an awakened player answerable

| Answer | Example | Apply to us |
|---|---|---|
| Counters still work | TSB: every awakened move except The Final Hunt can be countered by Blade Master and Hero Hunter's counters **[Wiki]** | Awakened skills keep their counterable tags ([[Counter Stances and Reversals]]) |
| Guard break still works | For Honor Revenge: super armor but guard-break vulnerable **[Wiki]** | Armor on awakened moves never blocks grabs ([[Armor Types and Hyperarmor]]) |
| Punishable on block | Rage Art −18 **[FG]** | The finisher is −0.40 s or worse on block (≤ −0.40 s, punishable) |
| Can't KO | Heat Burst, Drive Reversal **[FG]** | Activation shockwave deals 0 damage |
| Trade-offs inside the awakening | JJS Vessel's M1s get 3× range but are blockable from all sides; uptilt/downslam disabled **[Vault]**; Saitama gets no HP regen in Serious Mode **[Vault]** | Every awakening loses something |
| Timer you can see | TSB, Tekken Heat, SF6 installs | Bar drains as the timer on the HUD and a matching aura on the body |

## 4. Our awakening spec [Ours]

| Field | Value |
|---|---|
| Meter | 100, from [[Designing a Combat Meter]] (0.8 dealt / 1.2 taken per %HP, catch-up 1.0, parry +8) |
| Activation | Key press when not stunned, grabbed, ragdolled or in `CinematicUntil`; 0.8 s intro with i-frames (the only awakening protection), camera kept (no taken camera; staging in [[Ultimate Move Staging]]) |
| Heal | 10% max HP at the end of the intro |
| Duration | 25 s (a quarter of TSB's 40 s Rampage; our duels are 20–30 s) |
| Kit change | Two skills swapped for awakened versions; M1s unchanged |
| Finisher | One use per awakening; hit-confirmed cinematic ≤3.0 s (hard cap; film protection ≤3.25 s, [[Multiplayer Cinematics and Fairness]]); ≤30% HP **after** the low-HP bonus (base ≤27.3%); −0.40 s or worse on block; ending the awakening early is optional (TSB Serious Mode style). Gating fields proposed as the `ult` record in [[Move Data Schema v2 Proposal]] |
| Gives up | Posture regen −25% while awakened |
| Ends | Timer, death, or using the finisher if the kit says so |
| Visibility | Aura + sound for everyone; enemies see the meter on the nameplate at ≥75% ([[Cooldown and Status Display]]) |

## 5. Server flow (UNTESTED sketch)

```lua
--!strict
-- Inside the activation remote handler, after the rate limiter. (UNTESTED)
local Workspace = game:GetService("Workspace")

local INTRO, DURATION, HEAL = 0.8, 25, 0.10

local function tryAwaken(plr: Player, char: Model, meterState, cfg, Meter): boolean
	local t = Workspace:GetServerTimeNow()
	local function until_(name: string): number
		return (char:GetAttribute(name) :: number?) or 0
	end
	if t < until_("StunUntil") or t < until_("CinematicUntil") or char:GetAttribute("GrabbedBy") ~= nil then
		return false
	end
	if not Meter.activate(meterState, cfg, t) then
		return false
	end
	char:SetAttribute("IFrameUntil", math.max(until_("IFrameUntil"), t + INTRO))
	char:SetAttribute("ActionLockUntil", t + INTRO)
	char:SetAttribute("AwakenedUntil", t + DURATION)
	char:SetAttribute("MeterActiveUntil", meterState.activeUntil)
	task.delay(INTRO, function()
		local hum = char:FindFirstChildOfClass("Humanoid")
		if hum and hum.Health > 0 then
			hum.Health = math.min(hum.MaxHealth, hum.Health + hum.MaxHealth * HEAL)
		end
		-- Kit service swaps skill ids for the awakened set here and swaps back at AwakenedUntil.
	end)
	return true
end
```

`cfg.activeDuration` must equal `DURATION` so the meter timer and `AwakenedUntil` end together. The kit service owns the moveset swap; the meter only says "you may".

## Common mistakes
- An ultimate that's a guaranteed kill once the bar is full: the bar becomes a countdown and the fight is decided by who filled it.
- Activation usable as an escape from stun or a grab (i-frame intro = free burst). Bursts are a separate system ([[Combo Breakers and Bursts]]).
- Minute-long awakenings in a duel game.
- Awakened moves that drop their counterable/blockable tags.
- The meter keeps filling during the awakening, so the next one is ready when it ends.
- No visible state: opponents can't tell who is awakened or how long is left.
- Taken-camera cinematics on activation in open world ([[Multiplayer Cinematics and Fairness]]).

## Checklist
- [ ] Shape chosen (install, single move, awakening + one-use finisher).
- [ ] Activation blocked in stun, grab, ragdoll and cinematics; intro i-frames ≤1 s.
- [ ] Meter becomes the timer; no gain while active; ult damage builds no meter.
- [ ] Each awakening gives something up and keeps counterplay tags.
- [ ] Finisher hit-confirmed, film ≤3.0 s, ≤30% HP after the low-HP bonus (base ≤27.3%), ≤ −0.40 s on block.
- [ ] Aura, sound and HUD timer visible to all.

## Sources
- [JJS Wiki: Controls & Mechanics, Combat tab "Awakenings"](https://jujutsu-shenanigans.fandom.com/wiki/Controls_%26_Mechanics) (fills only from damage dealt, ~286 damage, lost on character switch, heal + invulnerable sequence, ~1 minute, Super Awakenings) · [JJS Wiki: Vessel](https://jujutsu-shenanigans.fandom.com/wiki/Vessel)
- [TSB Wiki: Hero Hunter](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) (awakened moves counterable except The Final Hunt) · [TSB Wiki: The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero) (ultimate bar charges twice as fast) · [RBLXGUIDE: TSB Awakening guide](https://rblxguide.com/games/the-strongest-battlegrounds/updates/awakening-guide) (via search summary; 350/200 points, kept on death, timer since Sept 2023)
- [SuperCombo: SF6 Gauges](https://wiki.supercombo.gg/w/Street_Fighter_6/Gauges) (install supers, Critical Art, no Super gain from supers) · [Wavu: Rage](https://wavu.wiki/t/Rage) · [Wavu: Heat](https://wavu.wiki/t/Heat)
- [For Honor Wiki: Revenge](https://forhonor.fandom.com/wiki/Revenge) · [Overwatch Wiki: Ultimate ability](https://overwatch.fandom.com/wiki/Ultimate_ability)
- LihFolk Vault V2: Case Study - The Strongest Battlegrounds (earned, not timed, ultimates); Genre Playbook - Battlegrounds and Arena Fighters (awakening transforms the move set for 30–60 s)

Related: [[Meter Systems Across Games]] · [[Designing a Combat Meter]] · [[Ultimate Move Staging]] · [[Cinematic Camera for Ultimates]] · [[TSB Awakenings and JJS Domains Shot Breakdown]] · [[Meters in TSB JJS and Deepwoken]] · [[Combat Systems MOC]]

---
tags: [combat, burst, combo-breaker, evasive, ragdoll-cancel, escape, meter, team-fights, design, luau]
source_confidence: medium (JJS evasive meter and anti-team burst from the JJS wiki's Mechanics tab; TSB from character pages, thin; GGST, Tekken 8 and SF6 from Dustloop, Wavu and SuperCombo, read via MediaWiki/Cargo APIs on 2026-11-05; Deepwoken Vent from the vault's existing note; meter maths computed; Luau sketch untested)
updated: 2026-11-05
---
# Combo Breakers and Bursts

> [!tldr]
> - A **burst** (combo breaker, evasive, ragdoll cancel, Vent) is an escape you can use **while you're being hit**. It turns "I lost to a combo" into "I spent my escape too early". Every battlegrounds game has one; it is the main anti-infinite rule (TSB combo guides start with "make sure they have no evasive").
> - Three decisions define it: **what pays for it** (cooldown, a meter filled by damage, once per round), **when it works** (only while ragdolled like TSB/JJS, any hitstun like GGST Blue Burst, blockstun like SF6 Drive Reversal, or at a resource threshold like Deepwoken Vent), and **what it does** (i-frame escape, damaging shockwave, or pushback).
> - **It must be baitable.** GGST's Blue Burst is baited by cancelling and blocking, then punishing its recovery; Deepwoken's Vent stuns you if it's parried, blocked or rolled; TSB Destructive Cyborg's Burst Out can be blocked and death-countered. A burst with no fail state is a free reset.
> - **JJS is the best Roblox model:** a meter that fills from damage taken (~77 at >50 HP) or dealt (~200), faster below 50 HP, refilled by kills; one second of i-frames; **"No Evasive" tags** on specific moves; and an **anti-team burst** when 2+ attackers hit you within 1.75 s.
> - **Server:** the burst is a validated intent. The server checks meter, state (ragdolled or in hitstun), `NoBurstUntil` (cinematics, grabs, tagged moves), then grants `IFrameUntil`, clears stun, empties the meter and pushes the player through their own client ([[Stun Hitstun and Knockback]]).

Canonical name: the burst remote is `Intent` verb Burst; see [[Combat Network Protocol]].

Labels: **[Wiki]** Fandom wikis via MediaWiki API, 2026-11-05 · **[FG]** Dustloop, Wavu, SuperCombo · **[Vault]** existing notes · **[Computed]** · **[Rule of thumb]**.

## 1. Bursts across games

| Game · mechanic | Cost / gauge | Usable when | Effect | Fail state / bait | Lockouts | Conf. |
|---|---|---|---|---|---|---|
| **TSB Evasive** (ragdoll cancel) | Unpublished meter or cooldown | Q while ragdolled | Get up out of the ragdoll; avoids fall damage from Normal Punch | Baited by delaying the follow-up; some moves forbid it ("inescapable" Savage Tornado, no Evasive during Brutal Demon's rolling move) | Per-move tags | L–M [Wiki] |
| **TSB Burst Out** (Cyborg passive) | Same as evasive | Ragdoll cancel on the ground | Small explosion, 9–14% damage, stuns nearby; in the air it's a normal cancel | Can be blocked, and triggers Death Counter / Death Blow | — | M [Wiki] |
| **JJS Ragdoll Cancel / Evasive** | Meter: full after ~77 damage taken or 200 dealt above 50 HP; 62.5 taken or 100 dealt at ≤50 HP; downslam or wake-up uptilt adds 20%; kill or anti-team burst fills it | Side dash while ragdolled | Quickstep + get up, about **1 s of i-frames**, gust VFX | Baiting it out with a safe move (Nue) is core strategy; wasting it on a dash away is the classic mistake | **"No Evasive"** tag on many moves; "true" ragdoll can't be cancelled | M–H [Wiki] |
| **JJS anti-team burst** | Free | Hit by **2+ enemies within 1.75 s** (white outline + torso orb) | Side dash: heal 10, full evasive refresh; chains if hit again within 1.75 s. Interrupted by a third party: a weaker heal-only burst | Using it into a multi-hit grab used to chain several bursts (now limited to some moves) | — | H [Wiki] |
| **Deepwoken Vent** | 40+ Tempo; each Vent doubles the next one's cost (decays) | Any time with Tempo, including in combos | Push enemies away, 5 damage, cancels attacks, clears knockdown | Stunned if it misses or is parried or blocked; can be rolled | No Vent while block-broken; 8 s after block break with Collapsed Lung | M [Vault: [[Deepwoken Dodge Roll and Tempo]]] |
| **GPO evasive** | Cooldown | Left Ctrl in stun | Breaks stun | — | — | M [Vault: [[Grand Piece Online Combat Breakdown]]] |
| **GGST Blue Psych Burst** | **Full Burst Gauge** (15000 units) | In hitstun or blockstun, air OK | Screen-wide shockwave, resets combo scaling (R.I.S.C.) | **Baited** by jump- or Roman-cancelling, blocking it, then punishing; fully vulnerable while falling and landing | Disabled while thrown, hit by a hitgrab, an Overdrive, Counter Blitz, or in wall stick | H [FG] |
| **GGST Gold Psych Burst** | Full gauge | Neutral (or 5 f before wake-up) | Invincible until landing; on hit grants Positive Bonus; −2 on block | Blocked = small disadvantage | Can't be comboed into | H [FG] |
| **GGST Deflect Shield** | 50% Burst | Guarding, blockstun or Guard Crush | Deflects all blockable attacks for 29 f, pushes the attacker far away, no chip | Throws | — | H [FG] |
| **GGST Counter Blitz** | 50% Burst | During a counter-hit slowdown | Lunge, hard knockdown, **locks out the opponent's Burst** | — | — | H [FG] |
| **Tekken 8 Heat Burst** | Once per round; uses 300 of the 900-frame Heat timer | Neutral and some stances | 16 f startup, power crush (armor) frames 7–16, +1 on block, 92 f total; damage is recoverable only and **can't KO** | Lows and throws beat the armor; Reversal Break moves beat power crush | — | H [FG] |
| **SF6 Drive Reversal** | 2 Drive bars | From blockstun (20 f) or on wake-up (18 f) | Fully invincible startup and active frames, armor break, recoverable damage only, **can't win a round**, −6 on block; 4 f screen freeze from blockstun | Fast moves recover in time to block it, then punish | Not usable against Drive Impact's block stagger unless parried | H [FG] |

Burst refill in GGST [FG, Computed]: 80 units/s above 50% HP (full in ~187 s), 160/s at ≤50% (~94 s), 200/s at ≤25% (~75 s), plus gain from damage taken; Positive Bonus adds 720/s; a wall stick adds 2500. **Losing players refill faster**, exactly like JJS's faster meter below 50 HP.

## 2. Patterns worth stealing

| Pattern | Who | Why it works |
|---|---|---|
| **Meter from damage, faster when losing** | JJS, GGST | Comeback without randomness; a stomp still has to deal with one escape per ~77 HP |
| **Burst is an action with recovery, not a teleport** | GGST Blue, Deepwoken Vent, SF6 Drive Reversal | Attackers can *read* it and punish. That makes "bait the burst" a skill on offense |
| **Burst can't kill / does recoverable damage** | Tekken Heat Burst, SF6 Drive Reversal | Escapes stay escapes; no "burst to win" |
| **Moves that forbid bursting** | JJS "No Evasive", TSB "inescapable", GGST throws/supers/wall stick | Gives the attacker guaranteed short combos, so long routes need the burst spent first |
| **Lockout as a reward** | GGST Counter Blitz, TSB Death Blow | A rare, earned way to deny the escape |
| **Anti-team burst** | JJS | Fixes the battlegrounds "third party" problem without a separate system ([[Team Fights and Outnumbered Combat]]) |
| **Cost escalation on repeat use** | Deepwoken Tempo Fatigue | Stops chaining Vents in a long fight |

## 3. Design for your game

A Deepwoken-style duel game wants **fewer, longer neutral phases** than TSB. So the burst should be rarer than TSB's evasive but always available in a long combo.

| Decision | Choice [Rule of thumb] | Why |
|---|---|---|
| Gauge | Meter 0–100: +1.0 per 1% HP taken, +0.4 per 1% dealt; ×1.25 taken and ×2 dealt below 50% HP; kill fills it | JJS shape scaled to 100 HP; full after ~a third of your HP taken |
| Usable when | In hitstun or ragdoll (not blockstun; block already has parry) | One clear rule; teach it in onboarding |
| Effect | 0.15 s burst pose with i-frames from the first frame, 1.0 s i-frames total, small radial push (no damage), get-up | JJS's 1 s; no damage keeps it an escape |
| Fail state | 0.5 s recovery after the i-frames; attacker who blocked or backed off can punish | Baitable like GGST Blue Burst |
| Lockouts | `NoBurstUntil` during grab holds' pre-hold, cinematics, and moves tagged `noBurst` (max ~1.2 s of guaranteed follow-up) | Short true combos stay guaranteed; long routes don't |
| Anti-team | 2+ distinct attackers within 1.75 s → burst available for free, heals 5% | JJS rule as-is |
| Combo interaction | Burst resets combo scaling and hitstun decay for the *next* combo only ([[Combo Scaling Resets and Air Combos]]) | — |
| HUD | Meter next to HP for you; a visible "burst ready" glint on enemies | Reads need information ([[Health and Posture Bars - Implementation]]) |

> [!note] Burst vs counter vs parry
> Keep them separate. **Parry** is in neutral and on the timing of a hit. **Counter** is a kit skill you commit to before being hit ([[Counter Stances and Reversals]]). **Burst** is the one thing you can do *inside* a combo. If the burst also works from neutral (like GGST Gold Burst), it becomes a fourth defensive option and the attacker's read gets too wide.

## 4. Server sketch (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/Burst.luau  (UNTESTED sketch)
local Workspace = game:GetService("Workspace")

local CFG = {
	max = 100,
	gainTakenPerPct = 1.0,
	gainDealtPerPct = 0.4,
	lowHpTakenMult = 1.25,
	lowHpDealtMult = 2.0,
	iframes = 1.0,
	recovery = 0.5,
	teamWindow = 1.75,
	teamHealPct = 0.05,
}

type Rec = { meter: number, recentHits: { { attacker: Model, t: number } }, teamBurstUntil: number }
local recs: { [Model]: Rec } = {}

local Burst = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function rec(char: Model): Rec
	local r = recs[char]
	if not r then
		r = { meter = 0, recentHits = {}, teamBurstUntil = 0 }
		recs[char] = r
	end
	return r
end

local function hpFrac(char: Model): number
	local hum = char:FindFirstChildOfClass("Humanoid")
	if not hum or hum.MaxHealth <= 0 then
		return 1
	end
	return hum.Health / hum.MaxHealth
end

local function add(char: Model, amount: number)
	local r = rec(char)
	r.meter = math.clamp(r.meter + amount, 0, CFG.max)
	char:SetAttribute("BurstMeter", r.meter)
end

-- Call from applyHit after damage is final. pct = damage as % of victim max HP.
function Burst.onDamage(attacker: Model, victim: Model, pct: number)
	local low = hpFrac(victim) <= 0.5
	add(victim, pct * CFG.gainTakenPerPct * (if low then CFG.lowHpTakenMult else 1))
	add(attacker, pct * CFG.gainDealtPerPct * (if hpFrac(attacker) <= 0.5 then CFG.lowHpDealtMult else 1))

	-- Anti-team: two distinct attackers inside the window.
	local r, t = rec(victim), now()
	local kept: { { attacker: Model, t: number } } = {}
	for _, h in r.recentHits do
		if t - h.t <= CFG.teamWindow and h.attacker ~= attacker then
			table.insert(kept, h)
		end
	end
	table.insert(kept, { attacker = attacker, t = t })
	r.recentHits = kept
	if #kept >= 2 then
		r.teamBurstUntil = t + CFG.teamWindow
		victim:SetAttribute("TeamBurstUntil", r.teamBurstUntil)
	end
end

function Burst.onKill(killer: Model)
	add(killer, CFG.max)
end

-- Remote handler calls this after its rate limit. Returns true if the burst fired.
function Burst.try(char: Model): boolean
	local r, t = rec(char), now()
	if t < ((char:GetAttribute("NoBurstUntil") :: number?) or 0) then
		return false
	end
	if t < ((char:GetAttribute("CinematicUntil") :: number?) or 0) then
		return false
	end
	local stunned = t < ((char:GetAttribute("StunUntil") :: number?) or 0)
	local ragdolled = char:GetAttribute("Ragdolled") == true
	if not (stunned or ragdolled) then
		return false
	end
	local team = t < r.teamBurstUntil
	if not team and r.meter < CFG.max then
		return false
	end
	if team then
		r.teamBurstUntil = 0
		char:SetAttribute("TeamBurstUntil", 0)
		local hum = char:FindFirstChildOfClass("Humanoid")
		if hum then
			hum.Health = math.min(hum.MaxHealth, hum.Health + hum.MaxHealth * CFG.teamHealPct)
		end
	else
		r.meter = 0
		char:SetAttribute("BurstMeter", 0)
	end
	char:SetAttribute("StunUntil", t) -- ends stun now
	char:SetAttribute("IFrameUntil", math.max((char:GetAttribute("IFrameUntil") :: number?) or 0, t + CFG.iframes))
	char:SetAttribute("ActionLockUntil", t + CFG.iframes + CFG.recovery)
	-- Caller: end the ragdoll on the owner, fire the push to each affected owner,
	-- and broadcast the burst VFX. Grab sessions call release() first.
	return true
end

function Burst.clear(char: Model)
	recs[char] = nil
end

return Burst
```

Notes: `Ragdolled` is whatever attribute your ragdoll service writes ([[Ragdoll on R6]]). The grab system must set `NoBurstUntil` for its pre-hold (or decide bursts escape holds, as TSB-style evasives do after launches; see [[Grab Escapes Techs and Edge Cases]]).

## Common mistakes

- No burst at all: veterans lock new players in combos (the LihFolk TSB case study calls this out).
- A burst with no fail state or recovery: it becomes a free reset and offense loses its read.
- A burst usable from neutral and in combos: a fourth defensive verb that overlaps parry and dodge.
- A burst meter that fills from time alone: a stomped player gets nothing earlier than a winning one. Fill from damage, faster when losing.
- "No burst" tags on too many moves, or with long guaranteed follow-ups: the burst stops mattering.
- Trusting the client's "I'm ragdolled" or meter value. Both live on the server.
- Bursting out of a cinematic: cinematics already lock both players for a capped time ([[Multiplayer Cinematics and Fairness]]).
- Forgetting third parties: a 2v1 needs the anti-team rule or the solo player just dies.

## Checklist

- [ ] Gauge rule, usable-when rule, effect and fail state written down and taught in onboarding.
- [ ] Meter on the server, replicated as an attribute; HUD shows yours and hints enemies'.
- [ ] `noBurst` move tag in move data, with a cap on guaranteed follow-up length ([[Move Data Schema]]).
- [ ] Anti-team burst with a 1.75 s window and distinct-attacker check.
- [ ] Burst resets scaling for the next combo only.
- [ ] Bait test: attacker blocks or backs off on a predicted burst and gets a punish at 150 ms.

## Sources

- JJS Wiki (MediaWiki API, 2026-11-05): [Controls & Mechanics: Ragdoll Cancel, anti-team Burst, Counters](https://jujutsu-shenanigans.fandom.com/wiki/Controls_%26_Mechanics) · [Tips & Techs](https://jujutsu-shenanigans.fandom.com/wiki/Tips_%26_Techs) · [Ten Shadows](https://jujutsu-shenanigans.fandom.com/wiki/Ten_Shadows) · [Switcher](https://jujutsu-shenanigans.fandom.com/wiki/Switcher)
- TSB Wiki (MediaWiki API, 2026-11-05): [Destructive Cyborg (Burst Out)](https://the-strongest-battlegrounds.fandom.com/wiki/Destructive_Cyborg) · [Brutal Demon](https://the-strongest-battlegrounds.fandom.com/wiki/Brutal_Demon) · [The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero) · [Wild Psychic](https://the-strongest-battlegrounds.fandom.com/wiki/Wild_Psychic)
- [Dustloop: GGST Mechanics (Psych Burst, Burst Gauge, Deflect Shield, Counter Blitz)](https://www.dustloop.com/w/GGST/Mechanics) · [Dustloop Glossary (Burst, Reversal)](https://www.dustloop.com/w/Glossary)
- [Wavu Wiki: Heat](https://wavu.wiki/t/Heat) · [Wavu Wiki: Attack (Power Crush, Reversal Break)](https://wavu.wiki/t/Attack)
- [SuperCombo: SF6 Gauges (Drive Reversal)](https://wiki.supercombo.gg/w/Street_Fighter_6/Gauges) · [SuperCombo: SF6 Game Data](https://wiki.supercombo.gg/w/Street_Fighter_6/Game_Data)
- Vault: [[Deepwoken Dodge Roll and Tempo]] (Vent), [[Movement in Deepwoken TSB and JJS]], [[The Strongest Battlegrounds Combat Breakdown]]
- LihFolk Vault V2: Genre Playbook - Battlegrounds and Arena Fighters (combo breaker on a long cooldown or meter); Case Study - The Strongest Battlegrounds (evasive)

Related: [[Counter Stances and Reversals]] · [[Counters in TSB JJS and Deepwoken]] · [[Combo Scaling Resets and Air Combos]] · [[Team Fights and Outnumbered Combat]] · [[Crowd Control Diminishing Returns]] · [[Combat Systems MOC]]

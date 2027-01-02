---
tags: [game-feel, audio, voice, barks, battle-cries, callouts, priority, mixing, pvp, roblox, luau]
source_confidence: medium (bark frequency practice from game-audio writing and Valve's GDC 2012 dynamic dialogue talk; Overwatch ally/enemy ult lines from secondary reports; Roblox audio facts from the docs and existing vault notes; all numbers are rule of thumb; the Luau scheduler is untested)
updated: 2026-11-05
---
# Combat Voice Lines and Barks

> [!tldr]
> - Voice in a fighting game falls into eight jobs: **efforts** (grunts on swings and hits), **pain**, **death**, **move callouts** (anime attack names), **ultimate cries**, **clash grunts** (parry, guard break), **low-HP lines** and **taunts**. Each one needs its own priority, cooldown and chance. One global "voice cooldown" won't work.
> - **Don't voice every hit.** Efforts play on about 1 in 3 light hits but always on enders and heavies. Pain has a 2 s cooldown per victim and never plays on chip or blocked hits. Ultimate cries and death lines always play. Low HP plays once per life. Every number here is a rule of thumb, so tune it in a 15-minute fatigue test.
> - **One mouth per character.** A speaker says one line at a time. A higher-priority line cuts a lower one, and a lower or equal one is dropped (not queued, because a late grunt sounds wrong).
> - **Cap what each listener hears.** At most 3 voices at once, and at most 1 of them from a fight you're not in. In team fights you hear yourself, your opponent and only the loudest moment from anyone else.
> - **Voice sits under defensive cues.** Parry ring and telegraphs duck the voice bus. Voice ducks music. An ult cry is a telegraph, so it's consistent across voice packs and is never quieter for enemies than for allies.

Labels: **[Docs]** Roblox creator docs · **[Talk]** GDC talk or slides · **[Reported]** press or secondary write-up · **[Rule of thumb]** · **[Untested]**.

## 1. When combat games use voice

| Job | Example | Who hears it | Gameplay information? | Frequency (rule of thumb) |
|---|---|---|---|---|
| **Effort** | "Hah!", exhale on a swing or a landed hit | Attacker 2D, nearby 3D | No (the whoosh carries it) | ~35% of light hits; 100% on enders, heavies and throws |
| **Pain** | Short hurt grunt | Victim 2D, attacker 3D | Weak (confirms the hit) | Per victim: cooldown 2 s, 50% chance, never on blocked or chip hits |
| **Death / KO** | One line, then silence | Everyone in range | Yes (fight over) | Always, once |
| **Move callout** | Anime attack name on a special | Attacker and opponent | **Yes**, it's a telegraph | Every cast, but only for moves with a cooldown of about 6 s or more |
| **Ultimate cry** | Long shout at the wind-up, sometimes a second line at the release | Everyone in range | **Yes**, strong telegraph | Always |
| **Clash grunt** | Strain on a parry or a guard break | Both fighters | Weak (the clang carries it) | 60%, cooldown 2 s per speaker |
| **Low HP** | Breathless line or heavy breath | **Self only** by default | Self-information only | Once per life, on crossing the threshold ([[Low HP and Clutch Feedback]]) |
| **Taunt** | Emote line, player-triggered | Nearby | No | Emote cooldown 8 s, never during combat state |

Notes on the reference genre:
- Anime fighters voice specials and supers heavily: the callout **is** the move's identity. Character voices sell the fantasy more than any other layer.
- A Deepwoken-style game can stay sparse: grounded efforts and pain, no callouts on M1s, callouts only on mantras or ultimates. Sparse voice makes the parry ring easier to hear ([[Deepwoken Combat Audio and UI Cues]]). Whether Deepwoken itself uses player voice lines isn't verified here.
- **Overwatch** records different ultimate lines for allies and enemies, and secondary reports say enemy versions are mixed louder **[Reported]**. Blizzard's GDC 2016 audio talk was about letting players "play by sound" (enemy footsteps louder than allied ones) **[Reported]**. The lesson: voice lines that warn you of danger are mixed **for the listener**, not for the speaker.
- **Valve's dynamic dialogue** (Left 4 Dead) picks the most specific line that matches the current world state and falls back to generic ones. It's built to be interruptible, so characters break off when attacked **[Talk, Ruskin GDC 2012]**. For PvP combat we need far less: category + cooldown + priority. But "most specific wins, generic falls back" is a good rule for character-to-character lines (rival-specific taunts).

## 2. Frequency rules

1. **Gate on new information.** A line plays when the state changes: first hit of a string, ender, guard break, crossing low HP. It doesn't play on every repetition of the same state. Bark-timing guides put it this way: trigger on state shifts, gate by novelty and proximity **[Reported, PulseGeek]**.
2. **Cooldown per speaker per category**, plus a short **any-line gap** (0.3 to 1 s) so one character never talks continuously.
3. **Chance after cooldown.** Roll the chance only once the cooldown has passed, and don't start the cooldown on a failed roll. Otherwise a character can go silent for a long stretch.
4. **No repeats.** Keep 3 to 5 takes per category and never play the same take twice in a row. Efforts need the most takes (6 or more), because players hear them most.
5. **Drop, don't queue.** A voice line belongs to a moment. If it can't play within about 100 ms, skip it.
6. **Escalate like SFX.** Light-hit efforts are short and breathy. Enders are louder and longer. Ultimate cries are the only lines that may run past 1 s ([[Combat Sound Design]]).
7. **Silence is a tool.** Before an ultimate impact, kill all efforts for 100 to 300 ms, so the cry and then the impact land alone ([[Ultimate Move Staging]]).

## 3. Priority and team fights

| Priority | Category | Steals from |
|---|---|---|
| 6 | Death | Everything |
| 5 | Ultimate cry | 4 and below |
| 4 | Callout, clash grunt | 3 and below |
| 3 | Low HP | 2 and below |
| 2 | Pain | 1 |
| 1 | Effort, taunt | nothing |

Relevance raises effective priority: **Self > Opponent > Other**. "Opponent" means the same promoted player as in [[Combat Mix and Priority]] (lock-on target, or whoever traded damage with you recently).

**Team-fight rules (rule of thumb)**
- Listener cap: 3 concurrent voices, at most 1 from "Other" speakers.
- "Other" speakers may only play death, ultimate cries and nothing else. A 4v4 with every effort audible sounds like a crowd and hides the parry rings.
- Twenty players hit by one AoE: one pain line (the nearest victim), not twenty.

## 4. Mixing and implementation

- **Own Voice bus**, between Combat and Music: `Voice → [Voice fader] → Master`. A sidechain from the Defensive bus ducks Voice by 4 to 6 dB, so parry rings and telegraphs stay on top. Voice ducks music by 2 to 3 dB, but only for callouts and ult cries. Wiring pattern: [[Combat Mix and Priority]] §3.
- **Space:** your own lines are 2D (the camera sits behind you). Other speakers are 3D on a head attachment, full volume to about 10 studs, silent by about 100 ([[Combat Audio in Roblox - Sound vs Audio API]]). Ult cries get a wider radius (about 200 studs) because they're telegraphs.
- **Triggers:** efforts and callouts come from animation markers on the client, the same as whooshes ([[Server-side Animation Markers and Clip Timing]]). Pain, death and clash come from the server's outcome events, so they're never predicted. Ult cries come from the cast event every nearby client already receives ([[Replicating VFX and Sounds]]). Don't add new remotes for voice.
- **Voice packs as cosmetics:** a pack may change the **timbre**, never the **timing, loudness or duration** of a telegraph line. Level every pack against the default, give every pack an ult cry within ±1 dB, and add a "default voices for enemies" option. Fairness rules: [[Cosmetic Monetisation for Combat Games]].
- **Player settings:** Voice volume slider. A "Voice lines: All / Mine and opponent / Off" choice. Callouts can be shown as text in the cut-in banner or captions ([[Audio and Visual Cue Redundancy]]). Never rely on a voice line alone to warn about an ult.
- **Store video:** Roblox's video thumbnails ban spoken audio (voice-over, narration, voice chat, sung lyrics) **[Docs]**. Strip voice lines from that edit to be safe ([[Combat Trailer and Clip Editing]]).

## 5. Bark scheduler (strict Luau, UNTESTED)

A client module. Combat code calls `request` from markers and outcome events. Playback goes through a function you pass in, for example a wrapper over the pooled `CombatAudio` player with a `Voice` bus. Not run or type-checked.

```lua
--!strict
-- ReplicatedStorage/Client/BarkScheduler.luau  (UNTESTED sketch)
-- Per-speaker mouth (one line at a time, priority interrupts), per-category cooldowns,
-- chance rolled after cooldown, no-repeat takes, listener cap with relevance-aware stealing.

export type Category = "Effort" | "Pain" | "Clash" | "Callout" | "UltCry" | "LowHP" | "Death" | "Taunt"
export type Relevance = "Self" | "Opponent" | "Other"
export type Mode = "All" | "MineAndOpponent" | "Off"
export type VoicePack = { [Category]: { string } } -- "rbxassetid://..." per category
export type StopFn = () -> ()
-- Plays one line and returns a stop function and the clip length in seconds, or nil on failure.
export type PlayFn = (speaker: Model, assetId: string, relevance: Relevance) -> (StopFn?, number)

type Rule = {
	priority: number,
	chance: number,
	cooldown: number, -- per speaker, per category
	gap: number, -- quiet time after any line from this speaker
	others: boolean, -- may "Other" speakers be heard at all
}

type Active = {
	speaker: Model,
	score: number,
	endsAt: number,
	stop: StopFn,
}

type SpeakerState = {
	active: Active?,
	lastAny: number,
	lastByCategory: { [Category]: number },
	lastTake: { [Category]: number },
}

-- Rule of thumb starting values; tune in the fatigue test.
local RULES: { [Category]: Rule } = {
	Death = { priority = 6, chance = 1, cooldown = 0, gap = 0, others = true },
	UltCry = { priority = 5, chance = 1, cooldown = 0, gap = 0, others = true },
	Callout = { priority = 4, chance = 1, cooldown = 0, gap = 0.3, others = false },
	Clash = { priority = 4, chance = 0.6, cooldown = 2, gap = 0.3, others = false },
	LowHP = { priority = 3, chance = 1, cooldown = 30, gap = 0.5, others = false },
	Pain = { priority = 2, chance = 0.5, cooldown = 2, gap = 0.6, others = false },
	Effort = { priority = 1, chance = 0.35, cooldown = 0.8, gap = 0.5, others = false },
	Taunt = { priority = 1, chance = 1, cooldown = 8, gap = 1, others = false },
}

local RELEVANCE_RANK: { [Relevance]: number } = { Self = 3, Opponent = 2, Other = 1 }
local MAX_AUDIBLE = 3
local MAX_OTHERS = 1

local rng = Random.new()
local states: { [Model]: SpeakerState } = {}
local live: { Active } = {}
local liveRelevance: { [Active]: Relevance } = {}
local mode: Mode = "All"
local play: PlayFn? = nil
local requestsSincePrune = 0

local BarkScheduler = {}

function BarkScheduler.init(playFn: PlayFn)
	play = playFn
end

function BarkScheduler.setMode(m: Mode)
	mode = m
end

local function now(): number
	return os.clock()
end

local function stateFor(speaker: Model): SpeakerState
	local s = states[speaker]
	if not s then
		s = { active = nil, lastAny = -math.huge, lastByCategory = {}, lastTake = {} }
		states[speaker] = s
	end
	return s
end

local function removeActive(a: Active)
	local i = table.find(live, a)
	if i then
		table.remove(live, i)
	end
	liveRelevance[a] = nil
	local s = states[a.speaker]
	if s and s.active == a then
		s.active = nil
	end
end

local function pruneLive(t: number)
	for i = #live, 1, -1 do
		local a = live[i]
		if a.endsAt <= t or a.speaker.Parent == nil then
			removeActive(a)
		end
	end
	requestsSincePrune += 1
	if requestsSincePrune >= 50 then
		requestsSincePrune = 0
		for speaker in states do
			if speaker.Parent == nil then
				states[speaker] = nil
			end
		end
	end
end

local function pickTake(s: SpeakerState, category: Category, takes: { string }): string
	local n = #takes
	if n == 1 then
		return takes[1]
	end
	local last = s.lastTake[category] or 0
	local i = rng:NextInteger(1, n - 1)
	if i >= last then
		i += 1 -- skip the previous take
	end
	s.lastTake[category] = i
	return takes[i]
end

-- Make room under the listener cap. Returns false if nothing lower can be stolen.
local function makeRoom(score: number, relevance: Relevance): boolean
	local others = 0
	for _, a in live do
		if liveRelevance[a] == "Other" then
			others += 1
		end
	end
	local needSlot = #live >= MAX_AUDIBLE
	local needOther = relevance == "Other" and others >= MAX_OTHERS
	if not needSlot and not needOther then
		return true
	end
	local victim: Active? = nil
	for _, a in live do
		local eligible = a.score < score and (not needOther or liveRelevance[a] == "Other")
		if eligible and (victim == nil or a.score < victim.score) then
			victim = a
		end
	end
	if victim == nil then
		return false
	end
	victim.stop()
	removeActive(victim)
	return true
end

-- Ask for a line. Returns true if it started.
function BarkScheduler.request(speaker: Model, pack: VoicePack, category: Category, relevance: Relevance): boolean
	local playFn = play
	if playFn == nil or mode == "Off" then
		return false
	end
	if mode == "MineAndOpponent" and relevance == "Other" then
		return false
	end
	local rule = RULES[category]
	local takes = pack[category]
	if rule == nil or takes == nil or #takes == 0 then
		return false
	end
	if relevance == "Other" and not rule.others then
		return false
	end

	local t = now()
	pruneLive(t)
	local s = stateFor(speaker)

	local last = s.lastByCategory[category]
	if last ~= nil and t - last < rule.cooldown then
		return false
	end

	local current = s.active
	if current ~= nil then
		if current.score >= rule.priority * 10 then
			return false -- the mouth is busy with an equal or higher line: drop, don't queue
		end
	elseif t - s.lastAny < rule.gap then
		return false
	end

	if rng:NextNumber() > rule.chance then
		return false -- no cooldown on a failed roll
	end

	local score = rule.priority * 10 + RELEVANCE_RANK[relevance]
	if current ~= nil then
		current.stop()
		removeActive(current)
	end
	if not makeRoom(score, relevance) then
		return false
	end

	local id = pickTake(s, category, takes)
	local stop, length = playFn(speaker, id, relevance)
	if stop == nil then
		return false
	end

	local a: Active = { speaker = speaker, score = score, endsAt = t + math.max(length, 0.05), stop = stop }
	table.insert(live, a)
	liveRelevance[a] = relevance
	s.active = a
	s.lastAny = t
	s.lastByCategory[category] = t
	return true
end

-- Silence everything (e.g. the 100-300 ms hush before an ultimate impact).
function BarkScheduler.hush()
	for i = #live, 1, -1 do
		local a = live[i]
		a.stop()
		removeActive(a)
	end
end

return BarkScheduler
```

Usage notes:
- The busy check compares the new line's `priority * 10` to the current line's score, so a same-priority line from the same speaker is dropped and a higher one interrupts.
- The scheduler doesn't decide who is "Opponent". Pass the relevance from the same promotion logic the mix uses.
- `hush()` is meant for the [[Combat Moment Event Bus]] climax presets. Call it from the bus's SFX or Music handler, not from move scripts.
- The low-HP threshold logic (hysteresis, once per life) stays in [[Low HP and Clutch Feedback]]. That code calls `request(..., "LowHP", "Self")`, and the 30 s cooldown is only a backstop.

## Common mistakes

- A voice line on every M1. After a minute it's the most irritating sound in the game.
- One global voice cooldown, so a pain grunt blocks the ultimate cry that was the actual warning.
- Queued lines that play half a second late, after the hit they belonged to.
- Voice on the same bus as combat SFX, so the parry ring gets masked by a shout.
- Cosmetic voice packs with a quieter or shorter ult cry (a paid stealth advantage).
- Death screams from every player in a 20-player fight.
- Ult cries as the only warning: deaf players and players with sound off lose the information.
- Leaving voice lines in the store video, which can get it rejected and burns one of only 3 monthly uploads.

## Checklist

- [ ] Every voice category has priority, chance, cooldown, gap and an "others may hear" flag.
- [ ] 3 to 5 takes per category (6+ for efforts), no repeats in a row.
- [ ] One line per speaker. Higher priority interrupts, lower or equal is dropped.
- [ ] Listener cap of 3 voices, 1 from other fights. Only death and ult cries from other fights.
- [ ] Voice bus ducked by the Defensive bus. Music ducked only by callouts and ult cries.
- [ ] Ult cry levelled identically across voice packs. Visual twin in the cut-in banner.
- [ ] Voice slider and an All / Mine and opponent / Off setting.
- [ ] 15-minute fatigue test in a 4v4 passed.

## Related

[[Voice Sourcing Rights and AI Voices]] · [[Combat Mix and Priority]] · [[Combat Sound Design]] · [[Combat Audio in Roblox - Sound vs Audio API]] · [[Special Moment Feedback Tiers]] · [[KO and Finishing Blow Presentation]] · [[Game Feel MOC]]

## Sources

- Elan Ruskin, "AI-driven Dynamic Dialog through Fuzzy Pattern Matching", GDC 2012 (slides): https://cdn.fastly.steamstatic.com/apps/valve/2012/GDC2012_Ruskin_Elan_DynamicDialog.pdf · summary: https://emshort.blog/2012/03/16/gdc-2012-talk-on-dynamic-dialogue/
- PulseGeek, "Dialogue barks timing and cooldown best practices" (read via search summary): https://pulsegeek.com/articles/dialogue-barks-timing-and-cooldown-best-practices/
- Overwatch GDC 2016 audio talk coverage: https://pcgamer.com/how-overwatch-uses-sound-to-pinpoint-threats-you-cant-see · https://gamedeveloper.com/audio/video-how-i-overwatch-i-was-designed-so-people-could-play-by-sound- · ally/enemy ult lines (secondary): https://gameskinny.com/?p=40294
- Roblox docs, experience thumbnails (video rules): https://create.roblox.com/docs/production/publishing/thumbnails
- LihFolk Vault V2: "Combat Sound Design and Feedback", "Captions and Audio Accessibility", "AI Audio - Voice Music and SFX"

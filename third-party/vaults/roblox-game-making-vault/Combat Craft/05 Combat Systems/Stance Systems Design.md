---
tags: [combat, stance, moveset, weapon-arts, mind-games, state-machine, move-data, design, luau]
source_confidence: medium (For Honor, Ghost of Tsushima, Nioh, Deepwoken, Type Soul, Elden Ring and Absolver facts from their wikis read 2026-11-05 through the MediaWiki API or Fextralife, plus a PlayStation Blog dev post; Absolver deck facts from search-result snippets of guides, not the wiki; all numbers for your game are rule of thumb; the Luau sketch is UNTESTED)
updated: 2026-11-05
---
# Stance Systems Design

> [!tldr]
> - A **stance** is a named mode that changes **which moves your inputs map to**, plus at most two or three **modifiers** (speed, damage, posture, defence). It is a lookup key, not a new character. Ghost of Tsushima shows the minimum: only the **heavy chain and held heavy** change per stance, and lights stay the same.
> - Five things a stance can change: **moveset** (Nioh, Absolver, Ghost), **numbers** (Nioh high/mid/low damage vs Ki cost; Deepwoken 2H **+10% posture**), **defence** (For Honor's Highlander loses block and parry in Attack Form but gains unblockables), **mobility** (Nioh: high stance one roll at 21 Ki, low stance unlimited side-steps at 7 Ki), **weapon form** (Deepwoken Ignition Deepcrusher's 1H/2H forms have different stats; Type Soul shikai weapons).
> - **Switching cost** is the whole design. A free, instant switch turns a stance into a free choice before every exchange. Charge it in **time** (0.2–0.3 s transition with a visible pose), **cooldown** (Deepwoken fist styles: **8 s**), **resource** (For Honor: 12 stamina to cancel Attack Form) or **exposure** (no parry while in the aggressive stance).
> - **Mind games without rock-paper-scissors chores:** a stance should change *how* you threaten, not *beat* a specific opposing stance. Keep any stance's edge on one axis under ~15% and pay for it on another axis. Make it **visible to both players**, and let **universal tools** (parry, dodge, grab, feint) answer every stance.
> - **Server:** the current stance is part of the combat state (`Stance` attribute, written by the server only). The client sends a **slot** ("Heavy"), never a move id. The server resolves `moveset[weapon][stance][slot] -> moveId` and applies the stance modifiers. Sketch below (strict Luau, untested).

Canonical name: stance switches are `Intent` verb Stance and attacks send a slot via `Intent` verb Attack; see [[Combat Network Protocol]].

Labels: **[Wiki]** game wikis via MediaWiki API or Fextralife, 2026-11-05 · **[Dev]** developer post · **[Snippet]** search-result summary only · **[Rule of thumb]** our recommendation · **[Untested]**.

## 1. What a stance changes (across games)

| Axis | Example | Source |
|---|---|---|
| Moveset (heavies only) | Ghost: Stone/Water/Wind/Moon each have their own heavy chain (△△△) and held heavy, which can be delayed up to **2.5 s**. The light chain and other tools are the same in every stance | [Wiki] |
| Moveset (all attacks) | Nioh: weapon orientation changes and each of the 7 weapon types has its own fast and heavy sequences **per stance**. Skills are stance-gated ("High stance only", "Mid and Low stance only") | [Wiki] |
| Moveset (graph) | Absolver: 4 stances set by your **orientation** to the enemy. Each stance holds a sequence of up to 3 attacks plus 1 alternate attack, and **every attack ends in a stance** (the same one or another), so a deck is a graph you walk through | [Snippet] |
| Numbers | Nioh high = more damage, heavy Ki use; low = fast, short range, cheap. Deepwoken 2H = **+10% posture damage on M1s and criticals**. Deepwoken says stance does **not** change swing speed (except two named weapons) | [Wiki] |
| Defence | For Honor Highlander Attack Form: unblockable attacks and unique guard breaks, but **no block or parry**. Shaolin's Qi Stance has a similar trade. Full Block stances (Conqueror, Black Prior, Warlord) block every direction with counter-attacks but limit offence | [Wiki] |
| Mobility | Nioh: high stance can roll only once (21 Ki), mid twice (14 Ki), low can side-dodge without limit (7 Ki each). Mid is the only stance that regains Ki while blocking on the move | [Wiki] |
| Equipment | Deepwoken 1H allows an offhand (shield, pistol, side dagger); 2H puts the shield on your back. Heavy weapons are locked to 2H until **40 HVY** | [Wiki] |
| Weapon form | Deepwoken Ignition Deepcrusher: stance swap changes it between club (2H) and sword (1H) with different stats. Type Soul: some shikai are their **own weapon** (Shinso, Weight, Confusion, Shirayuki) with their own M1s and crit | [Wiki] |
| Targeting | Ghost: each stance's heavies deal extra **stagger** to one enemy type (swordsman, shieldman, spearman, brute). Wind can even auto-parry spear attacks during its attacks after an upgrade | [Wiki], [Dev] |

Three families come out of this:
1. **Plan stances** (Nioh, Deepwoken 1H/2H): pick a risk profile for the next stretch of the fight. Slow to change, low mind-game value, high build value.
2. **Flow stances** (Absolver, Nioh's Ki-pulse stance change, For Honor augmented stances entered mid-chain): stance changes *inside* a string and opens new branches. High skill expression, high animation cost.
3. **Answer stances** (Ghost vs enemy types, For Honor guard direction): the right stance is set by what the opponent is. Great for PvE readability, but in PvP it collapses into a matching chore.

For Honor's guard (left/right/top) is a separate system. There's no block button: you hold your guard on the side the attack comes from, and an indicator flashes red on the attacking side. Parry = matching guard + heavy input **300 to 100 ms** before the hit lands. Feints happen up to **400 ms** before landing [Wiki]. That is a reading game built on attack direction. See [[Stances in For Honor Nioh Ghost and Deepwoken]] for why we don't copy it whole.

## 2. Switching cost

| Cost type | Example | Effect on play |
|---|---|---|
| Transition time | Ghost slows time while you pick a stance (single-player only) [Wiki] | In PvP this becomes a **0.2–0.3 s pose change** during which you can't attack. It acts as the tell |
| Cooldown | Deepwoken fist style swap, **8 s** [Wiki] | Stops per-exchange swapping. Turns the style into a plan |
| Resource | For Honor Highlander: free to enter, **12 stamina** to cancel [Wiki] | Swapping becomes a spending decision |
| Exposure | Highlander Attack Form: can't block or parry [Wiki] | The opponent gets a reason to attack you *because* you are in the strong stance |
| Commitment by flow | Absolver: the attack you throw decides the stance you end in [Snippet] | No separate button cost. The cost is predictability, since a known ender tells the opponent your next stance |
| Gate | Deepwoken heavy weapons locked to 2H until 40 HVY [Wiki] | Swapping is a build reward, not a base verb |

**Our defaults (rule of thumb):**
- Manual switch from Idle or Recovery: **0.25 s** `Switching` state (no attack, block allowed after 0.1 s), then a **2 s** cooldown.
- **Free switch on enders:** M1 finishers and some skills carry an `endStance`. Ending a string in a new stance costs nothing, which rewards planning (Absolver's flow, Nioh's Ki-pulse switch).
- Being hit during `Switching` cancels it and **keeps the old stance**. That way the transition is a real risk.
- Never charge more than two costs at once (for example, time + cooldown). Three costs make players stop switching.

## 3. Mind games without rock-paper-scissors chores

The trap: stance A beats B, B beats C, C beats A. Each exchange becomes "guess, then switch to match". It feels random at Roblox ping and dull after the third fight. Ghost avoids it in PvE because enemy *types* are fixed and obvious (a shieldman is always a shieldman). Our PvP opponents are not fixed.

Rules (rule of thumb, our design):
1. **Stances change your threat, not your matchup.** Each stance should ask the defender a different *question* (a long thrust, an unblockable overhead, fast chip), answered with universal tools (parry, dodge, block, grab). No stance gives bonuses against an opposing stance.
2. **Edge on one axis, cost on another.** No stance is more than ~15% better on any axis (damage, speed, posture, range). Every stance pays visibly: speed, reach, a lost defensive option or mobility (the Nioh pattern).
3. **Information is symmetric.** The opponent can always see your stance from your pose, a weapon tint and a HUD icon. Hidden stances turn into guessing. Visible stances turn into reading, which is what [[Feint and Mix-up Design Across Games]] wants.
4. **The mix-up lives in the switch, not the stance.** The interesting moment is when a stance changes mid-string, because the next hit's property changes (a For Honor augmented stance entered from a chain; an Absolver ender). Give that switch a tell of at least ~0.25 s, the same as a feint ([[Input Buffering Cancels and Feints]]).
5. **One default stance is complete.** A player who never switches should still have every slot filled and every answer. Stances add options; they don't patch holes.
6. **At most three stances per weapon, and only heavy, crit and 1–2 skills change.** Shared M1 *timing* keeps combos and true-combo rules intact ([[M1 Combo System]]). Ghost changing only heavies is the model.
7. **Directional guard only on slow moves.** If stance or direction matching is a defence, the direction has to be readable at least ~0.35–0.4 s before the hit **after** latency ([[Ping and Parry Fairness]]). That rules it out for M1s on Roblox. Use it on heavies and criticals only (like Sekiro's sweep-means-jump).

Quick test: if top players always sit in one stance, its edge is too big. If they switch before *every* exchange, switching is too cheap or a matchup bonus has crept in. Track time-in-stance and switch rate per match ([[Build Meta Management and Telemetry]]).

## 4. Readability

| Layer | Rule | Note |
|---|---|---|
| Pose | Each stance has a different **weapon height** and torso drop. Nioh literally names stances high, mid and low. Black-silhouette test from behind at 30+ studs | [[Posing and Silhouette on R6]], [[Animating Stances and Transitions on R6]] |
| Weapon tint | A subtle trail or glow colour per stance. For Honor augmented stances make the weapon glow a wispy magenta | [Wiki] |
| HUD | Your stance icon near the cooldowns. Nioh shows it bottom right. Opponent's stance on their overhead bar if the fight is 1v1 | [[Combat HUDs Compared]] |
| Sound | One short cue on switch (sheath click, grip shift). Not on every frame of the stance | |
| Transition | A real 0.2–0.3 s clip, never a snap. The transition is the readable event | |

## 5. Transformations as stances

Type Soul's shikai (summoned with J, three moves on Z/X/C, sometimes its own weapon) and bankai (release moves on T/G, **30-minute cooldown** after activation per the wiki), Deepwoken's Blightsurger Sovereign State (a meter-filled state that **changes your critical** for 12.5 s) and JJS Mahito's blade/fist/club modes all fit the same model: a stance with an **entry condition** (meter, cooldown, story unlock) and a **timer**. Use one data path for them: a `shikai` or `awakened` stance key in the moveset table, entered through the meter rules in [[Ultimate and Awakening Meters]]. Then transformations get stance validation, readability and the server lookup for free.

## 6. Server implementation (strict Luau, UNTESTED)

The stance is a field of the combat state, like `state` in [[Combat State Machine]]. The moveset table lives with the move data ([[Move Data Schema]]) as pure data, validated at startup ([[Validating Move Data at Startup]]).

Changes to the state machine:
- Add the `"Switching"` state (allowed: `Block` after its first 0.1 s; nothing else).
- Add the `"Stance"` action kind, allowed from `Idle` and `Recovery`.
- `interrupt()` during `Switching` simply never commits the new stance, because the commit happens only when the switch completes.

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/Stances.luau  (UNTESTED sketch, pure data)
-- Slot -> move id per stance. Only the slots a stance overrides are listed; the rest fall back to the default stance.

export type Slot = "M1" | "Heavy" | "Critical" | "Uppercut" | "Running" | "Skill1" | "Skill2"
export type Mods = { speed: number, damage: number, posture: number, postureTaken: number }

export type StanceDef = {
	id: string,
	name: string,
	moves: { [Slot]: string },          -- overrides; ids must exist in Moves (validated)
	mods: Mods,                         -- multipliers, 1 = neutral
	canParry: boolean,                  -- For Honor Attack Form style trade
	switchIn: number,                   -- seconds of Switching when entering this stance
	poseHook: string,                   -- client anim registry id for the idle loop
}

export type WeaponStances = {
	weapon: string,
	default: string,
	switchCooldown: number,
	stances: { [string]: StanceDef },
	endStance: { [string]: string },    -- move id -> stance it leaves you in (free switch on enders)
}

local NEUTRAL: Mods = { speed = 1, damage = 1, posture = 1, postureTaken = 1 }

local Stances: { [string]: WeaponStances } = {
	katana = {
		weapon = "katana",
		default = "mid",
		switchCooldown = 2,
		stances = {
			mid = { id = "mid", name = "Seigan", moves = {}, mods = NEUTRAL, canParry = true,
				switchIn = 0.25, poseHook = "katana_mid_idle" },
			high = { id = "high", name = "Jodan", moves = { Heavy = "katana_high_heavy", Critical = "katana_high_crit" },
				mods = { speed = 0.9, damage = 1.12, posture = 1.1, postureTaken = 1.15 },
				canParry = true, switchIn = 0.3, poseHook = "katana_high_idle" },
			low = { id = "low", name = "Gedan", moves = { Heavy = "katana_low_heavy", Critical = "katana_low_crit" },
				mods = { speed = 1.1, damage = 0.9, posture = 0.9, postureTaken = 1 },
				canParry = true, switchIn = 0.2, poseHook = "katana_low_idle" },
		},
		endStance = { katana_m1_finisher_high = "high" },
	},
}

return Stances
```

```lua
--!strict
-- ServerScriptService/Combat/StanceService.luau  (UNTESTED sketch, not run in Studio)
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Stances = require(ReplicatedStorage.Combat.MoveData.Stances)
local CombatState = require(script.Parent.CombatState)

type Slot = Stances.Slot

local StanceService = {}

-- Server-only bookkeeping (never read from client attributes).
local current: { [Model]: string } = {}
local readyAt: { [Model]: number } = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function weaponOf(character: Model): Stances.WeaponStances?
	local id = character:GetAttribute("Weapon") -- written by the server's equip code
	return if typeof(id) == "string" then Stances[id] else nil
end

function StanceService.get(character: Model): string?
	local w = weaponOf(character)
	if not w then return nil end
	return current[character] or w.default
end

local function commit(character: Model, stanceId: string)
	current[character] = stanceId
	character:SetAttribute("Stance", stanceId) -- replicated, read-only for clients
end

-- Called from the router after rate limiting and type checks ([[Remote Hardening for Combat]]).
function StanceService.request(character: Model, to: unknown): boolean
	if typeof(to) ~= "string" then return false end
	local w = weaponOf(character)
	local cs = CombatState.get(character)
	if not w or not cs then return false end
	local def = w.stances[to]
	if not def or to == StanceService.get(character) then return false end
	if now() < (readyAt[character] or 0) then return false end
	if not cs:canDo("Stance") then return false end

	local token = cs.actionToken
	cs:set("Switching", def.switchIn)
	readyAt[character] = now() + w.switchCooldown
	task.delay(def.switchIn, function()
		-- A hit during the switch bumped the token: keep the old stance.
		if cs.actionToken == token and character.Parent then
			commit(character, to)
		end
	end)
	return true
end

-- Free switch when a move with an endStance completes (call from the move runner at recovery end).
function StanceService.onMoveFinished(character: Model, moveId: string)
	local w = weaponOf(character)
	if not w then return end
	local to = w.endStance[moveId]
	if to and w.stances[to] then
		commit(character, to)
	end
end

-- The only way a slot becomes a move id. The client never sends move ids.
function StanceService.resolve(character: Model, slot: Slot): (string?, Stances.StanceDef?)
	local w = weaponOf(character)
	if not w then return nil, nil end
	local fallback = w.stances[w.default]
	local s = w.stances[current[character] or w.default] or fallback
	local id = s.moves[slot] or fallback.moves[slot] or (w.weapon .. "_" .. string.lower(slot))
	return id, s
end

function StanceService.cleanup(character: Model)
	current[character] = nil
	readyAt[character] = nil
end

return StanceService
```

How the move runner uses it: `local moveId, stance = StanceService.resolve(char, slot)`, then look up `registry.current[moveId]` once, and multiply damage, posture and playback speed by `stance.mods` at cast time ([[Ability Framework]]). `canParry = false` is checked in the parry handler ([[Block Parry and Posture]]). Notes on the sketch:
- `task.delay` plus the action-token check follows the state machine's pattern. The stance is committed only if nothing interrupted the switch.
- The fallback id `katana_heavy` is a naming convention. The startup validator must check that every resolved id exists for every weapon × stance × slot, so a typo fails at boot, not mid-fight.
- Clients predict their own switch (play the transition at once) and snap back if the `Stance` attribute doesn't change ([[Client Prediction of Combat Feedback]]).
- Call `cleanup` on character removal, as with the state registry.

## Common mistakes
- Stances that each beat one other stance. Fights turn into guessing which stance the opponent will pick.
- Free, instant switching. Every exchange starts with a swap, and the stance stops being a decision.
- Changing M1 timing per stance, which breaks true-combo checks and doubles balance work.
- Trusting a client-sent move id or stance. The server resolves the slot from its own stance.
- Stances with no visible difference beyond a HUD icon, so the opponent can't read them.
- Hits during the switch that still commit the new stance, which makes switching risk-free.
- Separate code paths for transformations (shikai, awakening) instead of a stance key with an entry rule.
- More than three stances per weapon. Animation cost multiplies (see [[Animating Stances and Transitions on R6]]) and players learn none of them well.

## Checklist
- [ ] Every stance has an identity line: what it threatens, what it pays.
- [ ] No axis edge over ~15%; every edge has a visible cost.
- [ ] Switching costs at most two of: time, cooldown, resource, exposure.
- [ ] Default stance is complete on its own.
- [ ] Stance shown by pose, tint and HUD, and readable from behind.
- [ ] Server owns the `Stance` attribute; clients send slots only.
- [ ] Validator covers every weapon × stance × slot.
- [ ] Hit during `Switching` keeps the old stance.
- [ ] Time-in-stance and switch rate logged per match.

## Sources
- For Honor wiki, Art of Battle (guard mode, parry 300–100 ms, feint 400 ms, dodge i-frames): https://forhonor.fandom.com/wiki/Art_of_Battle
- For Honor wiki, Stance (step back, full block, augmented, anticipation; Highlander Attack Form 12 stamina cancel): https://forhonor.fandom.com/wiki/Stance
- For Honor wiki, Feint (hard and soft feints, white flash on feint): https://forhonor.fandom.com/wiki/Feint
- Ghost of Tsushima wiki, Stances (heavy chain changes only, held heavy up to 2.5 s, stance vs enemy type): https://ghostoftsushima.fandom.com/wiki/Stances
- PlayStation Blog, "Ghost of Tsushima: Mastering the Katana" (stances counter enemy subsets, design intent): https://blog.playstation.com/2020/06/23/ghost-of-tsushima-mastering-the-katana/
- Nioh wiki, Combat (high/mid/low stance trade-offs, Ki costs per dodge): https://nioh.fandom.com/wiki/Combat · Spear skills (stance-gated skills, Fluidity): https://nioh.fandom.com/wiki/Stance
- Deepwoken wiki, Weapons (stances, 2H +10% posture, swing speed unchanged, Ignition Deepcrusher forms): https://deepwoken.fandom.com/wiki/Weapons · Fists (style swap 8 s): https://deepwoken.fandom.com/wiki/Fists · Talents (Sovereign State): https://deepwoken.fandom.com/wiki/Talents
- Type Soul wiki, Shikai, Bankai, Weapons: https://type-soul.fandom.com/wiki/Shikai · https://type-soul.fandom.com/wiki/Bankai · https://type-soul.fandom.com/wiki/Weapons
- Absolver wiki, Combat Deck (four stances, start/end restrictions): https://absolver.fandom.com/wiki/Combat_Deck · search-result summaries of Absolver guides (3 attacks + 1 alternate per stance, moves ending in other stances; PCGamesN, GameSkinny, Twinfinite)
- LihFolk Vault V2: Stance and Charge Moves (one strong stance move beats a stance tax on many moves; cooldown at press)

Related: [[Weapon Arts and Criticals]] · [[Animating Stances and Transitions on R6]] · [[Stances in For Honor Nioh Ghost and Deepwoken]] · [[Combat Idle and Stances]] · [[Weapon Classes Overview]] · [[Ability Kit Design Principles]] · [[Counter Stances and Reversals]] · [[Combat Systems MOC]]

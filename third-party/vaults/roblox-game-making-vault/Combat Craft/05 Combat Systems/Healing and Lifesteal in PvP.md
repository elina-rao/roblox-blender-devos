---
tags: [combat, healing, lifesteal, consumables, potions, regen, pvp, deepwoken, souls, league, overwatch, luau, server-authority]
source_confidence: medium (Deepwoken potion, food, campfire, combat-tag, anti-heal and Bloodrend rules from the Deepwoken Fandom wiki via api.php, 2026-11-05; League life steal/vamp rules from the League Fandom wiki; Overwatch regen and healing rules from the Overwatch Fandom wiki; Estus and Crimson Tears from the Dark Souls Fandom wiki and Fextralife; Roblox default Health script from the LihFolk vault (Roblox docs label); all our numbers are rule of thumb, not playtested; Luau sketch is UNTESTED)
updated: 2026-11-05
---
# Healing and Lifesteal in PvP

> [!tldr]
> - Every heal is a **bet the opponent can see and punish**. Souls games make the Estus drink "a full on animation" where the world doesn't pause (Fextralife DS3). Deepwoken potions take **2.35 s** to drink, **3.55 s** for health potions in combat, block sprint and roll, are **wasted if you take damage**, and start a **20 s Potion Sickness** cooldown (wiki).
> - Healing is weakest **where it matters most**. Deepwoken cuts instant-health potions to **25% strength in combat** (−75%), slows natural and campfire regen while tagged, and in PvP only **knocking players** heals you (wiki). Copy the shape: big recovery between fights, small and risky recovery inside them.
> - **Lifesteal** heals a % of **post-mitigation** damage (League). League cuts it hard on the wrong targets: vamp is **33% effective on area damage** and omnivamp **20% effective against minions and monsters**. Use the same multipliers or lifesteal turns AoE and NPC farming into free health.
> - Roblox adds **1% MaxHealth per second regen to every player by default** (the `Health` script, LihFolk / Roblox docs). Replace it first, or every duel lasts a third longer (computed in [[Anti-heal and Recovery Pacing]]).
> - Server rule: **one `applyHeal` function** (like one `applyHit`). It owns cast, interrupt, anti-heal, the hitstun block and a **per-window cap**, and it's the only writer of health gains. Sketch below (strict Luau, untested).

Canonical name: `HealRequest` is `Intent` verb Heal; see [[Combat Network Protocol]].

Labels: **[Wiki]** fan wiki, read 2026-11-05 · **[Docs]** · **[LihFolk]** LihFolk vault · **[Computed]** our arithmetic · **[Ours]** rule of thumb.

Pacing, anti-heal counters, revives and support healers are in the companion note [[Anti-heal and Recovery Pacing]].

## 1. The five kinds of healing

| Kind | Example | Where it fits in your game | Main risk |
|---|---|---|---|
| **Consumable with a cast** | Estus, Crimson Tears, Deepwoken potions | Open world: carried, limited, punishable | Drinking behind a wall resets the fight |
| **Ability heal** | Bloodrend's 6 s AoE channel that heals from damage dealt; Ana's grenade | One slot in a support or blood kit | Out-heals a combo in team fights |
| **Lifesteal / drain** | League life steal, omnivamp; Deepwoken spit taunt (~2% HP) | Blood element, a few talents | Snowballs: the player who's winning heals more |
| **Regeneration** | Roblox default 1%/s; Overwatch 10 HP + 5%/s after 6 s without damage | Between fights only | Stalling and kiting to regen |
| **Reward heal** | Deepwoken "health pack" on knocking a player | Open world, team fights | Third-parties farm the knocks |

## 2. What reference games do [Wiki]

### Deepwoken

| System | Rule | Source |
|---|---|---|
| Potion drink | M1 to drink; **2.35 s**; no sprint or roll; **cancelled and wasted if you take damage** | Wiki: Potions |
| In-combat drink | Health gain and health regen potions take **1.2 s longer** in combat (**3.55 s**) | Wiki: Potions |
| Potion Sickness | 20 s cooldown; drinking during it makes you throw up with no effect | Wiki: Potions |
| In-combat strength | Instant health: −25% out of combat, **−75% in combat**. Regen potions give +60% per ingredient in combat instead of +85% | Wiki: Potions |
| Potion talent | Potion Quaffer: 30% faster drink, less slowdown, in-combat penalty −75% → −50% | Wiki: Potions |
| Thrown potions | About 2 s to throw; negatives at full strength, positives −80%; blocking halves everything | Wiki: Potions |
| Visible state | One potion effect at a time (15 s); affected characters show a particle effect coloured by type | Wiki: Potions |
| Natural regen | Faster at a campfire; slower in combat; off if hunger < 12.5% | Wiki: Combat Mechanics |
| Campfire | Restores health, blood, armor and sanity; placed fires can be destroyed by attacking them; the PvP tag reduces campfire healing | Wiki: Campfire Pit, Combat Tag |
| Food | "Heal" food buff: **+30% health regeneration**; other buffs are +5% damage or speed | Wiki: Food |
| PvP tag | Healed only by **knocking players** (not NPCs or monsters) | Wiki: Combat Tag |
| Health pack | Slang for the health gained from knocking a player or killing a monster | Wiki: Terminology |
| Spit taunt | Face-to-face taunt: blurs the target's vision, heals you ~2% and restores posture; big startup and endlag | Wiki: Combat Mechanics |
| Blood bar | Max blood = half max HP; lost with damage; refilled at campfires from food and water | Wiki: Combat Mechanics |

**Bloodrend (sustain element) [Wiki].** Mantras steal blood and stack **Blood Poisoning** on the target: at 40% the enemy gets **25% less healing**, at 50% they deal **12.5% less damage**, at 70% the caster gains 15 temporary health per mantra hit. A 6 s channel heals the caster from total damage dealt and more per enemy hit. The rare talent Hemorrhaging Blow turns the opponent's non-passive healing into **damage, 1:1, for 8 s** after a mantra block break. The wiki's verdict: strong in long single-target fights, weak in groups because poison decays, beaten by staying close. That's the design: sustain that **ramps**, carries its own anti-heal, and has a clear counter ([[Elemental Mechanics Design]]).

### Souls

| Rule | Value | Source |
|---|---|---|
| Estus (DS3) | 3 charges at start (+1 Ashen), up to 15 split with FP flasks; +0 heals 250 HP, +10 heals 600 HP; refilled at bonfires | Wiki: Estus Flask (Dark Souls III) |
| Drinking | A full animation; the world doesn't pause and you can be hit during it | Fextralife DS3 Estus Flask |
| PvP refills | Invader deaths refill the host's Estus; killing an enemy phantom grants 1–2 charges | Wiki (DS3) |
| Crimson Tears (Elden Ring) | 4 default, 14 max; +12 heals 810 HP | Fextralife |
| PvP flask limit | Invaders and helper phantoms get **half the flask charges** (max 7) | Fextralife |

Takeaway: Souls PvP doesn't make heals weaker; it makes them **fewer and slower than a punish**. Halving charges for the invader is the cheapest PvP heal nerf in the genre.

### League and Overwatch

| Rule | Value | Source |
|---|---|---|
| Life steal | Heal = % of **post-mitigation** basic damage; additive; 0% base | Wiki: Life steal |
| Omnivamp | % of all post-mitigation damage; **20% effective** vs minions and monsters | Wiki: Vamp |
| Physical / spell vamp | **33% effective** on area damage (and pets) | Wiki: Vamp |
| Shields | Not reduced by Grievous Wounds | Wiki: Grievous Wounds |
| OW passive regen | **10 HP + 5% max HP per second** after **6 s without damage** (3 s for supports) | Overwatch Wiki: Healing |
| OW health packs | Small 75 HP (10 s respawn), large 250 HP (15 s) | Overwatch Wiki: Healing |
| OW "save" | Credited when healing (≥ 50) keeps an ally alive past damage that would have killed them 2 s earlier | Overwatch Wiki: Healing |

## 3. Our rules [Ours]

| Rule | Value | Why |
|---|---|---|
| Replace Roblox's `Health` script | A script named `Health` in `StarterCharacterScripts` (empty or ours) | Default 1%/s regen is always on [LihFolk] |
| Out-of-combat regen | 0 while tagged; **4–6%/s after 6 s** without damage and untagged | Fights stay decisive; the walk back to the next fight is short |
| Consumable heal | 20–25% max HP, **1.2–1.5 s cast**, slowed to ×0.4, no dash, **interrupted by any hit ≥ 2% HP or any stun**, consumed on start (wasted on interrupt) | Long enough that a dash + M1 (≥ 11 f hit frame) punishes it from mid range |
| In-combat strength | ×0.5 while PvP-tagged (Deepwoken uses ×0.25) | Heals stay a comeback tool, not a reset |
| Charges | 3 per life in the open world; **0 in ranked duels**; 1 in 3v3 | Souls PvP halves charges for invaders; duels need clean TTK |
| Cooldown | 20 s, starts at cast start; an interrupted heal keeps the cooldown | Deepwoken's Potion Sickness; makes the punish count |
| Lifesteal | 8–15% of post-mitigation damage, only on the blood element and 1–2 talents; **×0.33 on area hits**, **×0.2 vs NPCs**; none from blocked chip | League's multipliers; stops AoE and mob farming |
| Knock reward | 10–15% max HP to the knocker in PvP, ignores anti-heal, counts toward the cap | Deepwoken's health pack; rewards finishing fights |
| Hitstun | No healing while stunned (HoT ticks are lost, not queued) | Same rule as [[Team Fights and Outnumbered Combat]] |
| Window cap | **≤ 15% max HP healed per 10 s** from all in-combat sources (10% in duels) | A full route is 25–35% HP ([[Power Budget and Kit Balancing]]); a heal can undo at most half of one |
| Readability | Heal start plays a pose, a sound and a mint-green cue visible to everyone in range | The opponent must be able to see the bet (section 5) |

**Why the cast must be punishable [Computed from vault numbers].** The M1 hit frame is at least 11 f (0.183 s) at 60 fps ([[Weapon Classes Overview]]). A dash into an M1 is roughly 0.3 s + 0.183 s ≈ **0.5 s**. A 1.2 s cast leaves about 0.7 s of slack for reaction and ping (our latency budgets are in [[Network Feel and Latency Budgets]]). Below about 0.8 s, mid-range heals become unpunishable for anyone on 150+ ms.

## 4. Lifesteal design notes

- **Snowball check.** In a mirror duel, 20% lifesteal on one side is worth the same as **25% more HP** for that side (computed in [[Anti-heal and Recovery Pacing]]). Price it in the power budget as an HP bonus, not a free passive.
- **Post-mitigation only.** Heal from damage after block, armor and scaling, so lifesteal can't be farmed from blocked hits or a training dummy with fake HP.
- **Area and NPC multipliers** (League 0.33 and 0.2) stop a blood user from healing to full by hitting a crowd or a mob pack in the middle of a PvP fight.
- **Temporary health instead of healing** (Bloodrend's 15 temp HP) is a good blood-kit tool: it decays, it's visible, and it can't push the real bar up between combos.
- **Cost.** Blood never heals for free ([[Elemental Mechanics Design]]): casts cost HP or blood bar, so lifesteal returns spent health rather than adding to the pool.

## 5. Readability: heals you can punish

| Cue | Rule | Reference |
|---|---|---|
| Pose | A distinct drink or channel pose (arm up, head back), readable at R6 silhouette distance | [[R6 Silhouette and Readability]] |
| VFX | Regen language from the vault: **one mint-green pulse per tick**, a feet ring and rising motes, nothing between ticks | [[Status Effect VFX Language]] |
| Cast start | A sound and particle on start that everyone in about 40 studs sees; the cast bar is only for the caster | Deepwoken potion particles are visible to all |
| Interrupt | A loud "glass break" cue so both players learn the punish worked | [[Audio and Visual Cue Redundancy]] |
| Health bar | Heals fill with a short rise tween; never show a "recoverable" segment unless a mechanic heals it | [[Health and Posture Bars - Implementation]] |
| Anti-heal | Purple mist and a cracked-plus icon on the target (Deepwoken: purple mist) | [[Anti-heal and Recovery Pacing]] |

## 6. Server sketch (strict Luau, UNTESTED: not run, not type-checked)

One service owns every health gain. Casts are server timers with an **action token** ([[Combat State Machine]]), so any hit or stun cancels them. Anti-heal, the hitstun block and the window cap live in `applyHeal`, so lifesteal, regen, ally heals and potions all obey them. The request remote follows [[Remote Hardening for Combat]].

```lua
--!strict
-- ServerScriptService/Combat/HealService.luau  (UNTESTED sketch: not run, not type-checked)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

export type HealKind = "Consumable" | "Ability" | "Lifesteal" | "Regen" | "Ally" | "KnockReward" | "Revive"

export type HealDef = {
	id: string,
	kind: HealKind,          -- only "Consumable" and "Ability" can be requested by clients
	fraction: number,        -- of MaxHealth, before modifiers
	castTime: number,        -- seconds out of combat
	inCombatCastTime: number,
	inCombatMult: number,    -- strength while PvP-tagged (Deepwoken instant potions: 0.25)
	cooldown: number,
	wasteOnInterrupt: boolean,
	moveMult: number,        -- WalkSpeed multiplier while casting
}

type Entry = { t: number, amount: number }
type State = {
	casting: HealDef?,
	token: number,
	readyAt: { [string]: number },
	window: { Entry },
	antiHeal: number,        -- 0..1, strongest active wins (no stacking, like Grievous Wounds)
	antiHealUntil: number,
	lastDamagedAt: number,
	lastRequestAt: number,
}

-- Tunables [Ours]
local WINDOW = 10                 -- seconds
local WINDOW_CAP = 0.15           -- fraction of MaxHealth per window
local INTERRUPT_MIN = 0.02        -- fraction of MaxHealth that cancels a cast
local REGEN_DELAY = 6
local REGEN_RATE = 0.05           -- fraction per second, out of combat only
local REGEN_TICK = 0.25
local LIFESTEAL_AREA_MULT = 0.33  -- League vamp on area damage
local LIFESTEAL_NPC_MULT = 0.2    -- League omnivamp vs minions/monsters
local REQUEST_GAP = 0.2

local CAP_EXEMPT: { [HealKind]: boolean } = { Revive = true, Regen = true }
local ANTIHEAL_EXEMPT: { [HealKind]: boolean } = { Revive = true, KnockReward = true }
local STUN_EXEMPT: { [HealKind]: boolean } = { Revive = true, KnockReward = true }

local DEFS: { [string]: HealDef } = {
	Flask = { id = "Flask", kind = "Consumable", fraction = 0.22, castTime = 1.0, inCombatCastTime = 1.3,
		inCombatMult = 0.5, cooldown = 20, wasteOnInterrupt = true, moveMult = 0.4 },
}

local HealService = {}
local states: { [Player]: State } = {}

-- Supplied by the game (combat state machine, combat tag, inventory, VFX replication).
HealService.getHumanoid = function(_p: Player): Humanoid? return nil end
HealService.isTagged = function(_p: Player): boolean return false end
HealService.isStunned = function(_p: Player): boolean return false end
HealService.isKnocked = function(_p: Player): boolean return false end
HealService.canAct = function(_p: Player): boolean return false end -- idle/neutral only
HealService.consume = function(_p: Player, _id: string): boolean return false end
HealService.refund = function(_p: Player, _id: string) end
HealService.setMoveMult = function(_p: Player, _key: string, _mult: number?) end
HealService.broadcastCue = function(_p: Player, _id: string, _phase: string) end -- to clients in range
HealService.onHealed = function(_target: Player, _amount: number, _kind: HealKind, _source: Player?) end

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function stateOf(player: Player): State
	local s = states[player]
	if not s then
		s = { casting = nil, token = 0, readyAt = {}, window = {}, antiHeal = 0, antiHealUntil = 0,
			lastDamagedAt = -math.huge, lastRequestAt = -math.huge }
		states[player] = s
	end
	return s
end

local function windowSum(s: State, t: number): number
	local keep: { Entry } = {}
	local sum = 0
	for _, e in s.window do
		if t - e.t < WINDOW then
			table.insert(keep, e)
			sum += e.amount
		end
	end
	s.window = keep
	return sum
end

-- The ONLY function that raises health. Returns HP actually healed.
function HealService.applyHeal(target: Player, fraction: number, kind: HealKind, source: Player?): number
	local hum = HealService.getHumanoid(target)
	if not hum or hum.Health <= 0 or hum.MaxHealth <= 0 then return 0 end
	if fraction ~= fraction or fraction <= 0 then return 0 end -- NaN / negative guard
	if kind ~= "Revive" and HealService.isKnocked(target) then return 0 end
	if not STUN_EXEMPT[kind] and HealService.isStunned(target) then return 0 end -- ticks lost, not queued

	local s = stateOf(target)
	local t = now()
	local amount = fraction * hum.MaxHealth
	if not ANTIHEAL_EXEMPT[kind] and t < s.antiHealUntil then
		amount *= 1 - s.antiHeal
	end
	if not CAP_EXEMPT[kind] then
		local room = WINDOW_CAP * hum.MaxHealth - windowSum(s, t)
		amount = math.min(amount, math.max(0, room))
	end
	amount = math.min(amount, hum.MaxHealth - hum.Health)
	if amount <= 0 then return 0 end

	hum.Health += amount -- if the game keeps its own fight-health attribute, write that instead
	if not CAP_EXEMPT[kind] then
		table.insert(s.window, { t = t, amount = amount })
	end
	HealService.onHealed(target, amount, kind, source) -- assist ledger, OW-style "save" check, telemetry
	return amount
end

-- Strongest wins; equal potency refreshes; weaker is ignored while a stronger one runs.
function HealService.applyAntiHeal(target: Player, potency: number, duration: number)
	if potency ~= potency or duration ~= duration then return end
	local s = stateOf(target)
	local t = now()
	potency = math.clamp(potency, 0, 1)
	local active = t < s.antiHealUntil
	if active and potency < s.antiHeal then return end
	if active and potency == s.antiHeal then
		s.antiHealUntil = math.max(s.antiHealUntil, t + duration)
	else
		s.antiHeal = potency
		s.antiHealUntil = t + duration
	end
	target:SetAttribute("AntiHeal", s.antiHeal)
	target:SetAttribute("AntiHealUntil", s.antiHealUntil) -- client draws mist + icon
end

local function endCast(player: Player, s: State, phase: string)
	local def = s.casting
	if not def then return end
	s.casting = nil
	s.token += 1
	HealService.setMoveMult(player, "HealCast", nil)
	player:SetAttribute("HealCastEnd", 0)
	HealService.broadcastCue(player, def.id, phase)
	if phase == "Interrupted" and not def.wasteOnInterrupt then
		HealService.refund(player, def.id)
	end
end

-- Call from applyHit after damage lands (both PvP and PvE), and from the stun system.
function HealService.onDamaged(victim: Player, amount: number)
	local s = states[victim]
	if not s then return end
	s.lastDamagedAt = now()
	local hum = HealService.getHumanoid(victim)
	if s.casting and hum and amount >= INTERRUPT_MIN * hum.MaxHealth then
		endCast(victim, s, "Interrupted")
	end
end

function HealService.onStunned(victim: Player)
	local s = states[victim]
	if s and s.casting then
		endCast(victim, s, "Interrupted")
	end
end

-- Call from applyHit for the attacker, with damage AFTER block/armor/scaling.
function HealService.onDamageDealt(attacker: Player, postMitigation: number, rate: number,
	isArea: boolean, victimIsPlayer: boolean)
	if rate <= 0 or postMitigation <= 0 then return end
	local hum = HealService.getHumanoid(attacker)
	if not hum or hum.MaxHealth <= 0 then return end
	local eff = rate * (if isArea then LIFESTEAL_AREA_MULT else 1) * (if victimIsPlayer then 1 else LIFESTEAL_NPC_MULT)
	HealService.applyHeal(attacker, postMitigation * eff / hum.MaxHealth, "Lifesteal", attacker)
end

local function onRequest(player: Player, defId: unknown)
	if typeof(defId) ~= "string" or #defId > 32 then return end
	local def = DEFS[defId]
	if not def or (def.kind ~= "Consumable" and def.kind ~= "Ability") then return end
	local s = stateOf(player)
	local t = now()
	if t - s.lastRequestAt < REQUEST_GAP then return end
	s.lastRequestAt = t
	if s.casting or t < (s.readyAt[def.id] or 0) then return end
	if not HealService.canAct(player) then return end
	if def.kind == "Consumable" and not HealService.consume(player, def.id) then return end

	local tagged = HealService.isTagged(player)
	local cast = if tagged then def.inCombatCastTime else def.castTime
	s.casting = def
	s.token += 1
	local token = s.token
	s.readyAt[def.id] = t + def.cooldown -- interrupted casts keep the cooldown
	HealService.setMoveMult(player, "HealCast", def.moveMult)
	player:SetAttribute("HealCastEnd", t + cast)
	HealService.broadcastCue(player, def.id, "Start") -- the tell everyone nearby sees

	task.delay(cast, function()
		if states[player] ~= s or s.token ~= token or s.casting ~= def then return end
		s.casting = nil
		s.token += 1
		HealService.setMoveMult(player, "HealCast", nil)
		player:SetAttribute("HealCastEnd", 0)
		local mult = if HealService.isTagged(player) then def.inCombatMult else 1
		local healed = HealService.applyHeal(player, def.fraction * mult, def.kind, player)
		HealService.broadcastCue(player, def.id, if healed > 0 then "Complete" else "Fizzled")
	end)
end

local remotes = ReplicatedStorage:WaitForChild("Remotes")
local healRequest = remotes:WaitForChild("HealRequest") :: RemoteEvent
healRequest.OnServerEvent:Connect(onRequest)

-- One regen loop for everyone, out of combat only. Anti-heal still applies.
local acc = 0
RunService.Heartbeat:Connect(function(dt: number)
	acc += dt
	if acc < REGEN_TICK then return end
	local step = acc
	acc = 0
	local t = now()
	for player, s in states do
		if t - s.lastDamagedAt >= REGEN_DELAY and not HealService.isTagged(player) then
			HealService.applyHeal(player, REGEN_RATE * step, "Regen", nil)
		end
	end
end)

local function reset(player: Player)
	local s = states[player]
	if s then
		s.token += 1 -- kills any pending cast completion
	end
	states[player] = nil
end

Players.PlayerAdded:Connect(function(player: Player)
	player.CharacterAdded:Connect(function()
		reset(player)
		stateOf(player)
	end)
end)
Players.PlayerRemoving:Connect(reset)

return HealService
```

Notes on the sketch:
- Wire `onDamaged`, `onStunned` and `onDamageDealt` into `applyHit` ([[Combat Architecture Overview]]). DoT should call `onDamaged` too, or a burn can't interrupt a drink.
- Revives go through the knock state machine in [[Carry Grip and Execute]]: clear `Knocked`, then `applyHeal(target, f, "Revive")`.
- Cooldown and charge values belong in move data ([[Move Data Schema]]); the defaults here are placeholders.
- The client reads `HealCastEnd` for its own cast bar and `AntiHealUntil` for icons ([[Cooldown and Status Display]]). The VFX cue goes through the normal replication path ([[Replicating VFX and Sounds]]).
- Test on a dummy: heal interrupted by a 2% hit, heal under 40% anti-heal, three heals in 10 s hitting the cap, lifesteal on an area hit ([[Training Dummies for Combat Testing]]).

## Common mistakes
- Leaving Roblox's default `Health` script in: every character regenerates 1% per second, in combat too.
- Instant heals with no cast or a cast shorter than a dash + M1. Heals become unpunishable and fights reset.
- Heal completion fired by an animation marker or a client remote. The server times it with a token.
- Several scripts writing `Humanoid.Health` upwards (potion, regen, lifesteal, support). Caps and anti-heal get skipped.
- Lifesteal on pre-mitigation damage, on blocked chip, or at full value on area and NPC hits.
- Healing during hitstun, so a support erases a combo while it's still landing.
- Interrupted heals that refund both the item and the cooldown. Spamming the cast costs nothing.
- Heal start invisible to the opponent (no sound, no pose, VFX only on the caster's screen).
- Same heal numbers in the open world and in ranked duels.

## Checklist
- [ ] Default `Health` script replaced.
- [ ] One `applyHeal` function; nothing else raises health.
- [ ] Casts are server timers with an action token; any hit ≥ 2% HP or any stun cancels them.
- [ ] Cast ≥ 1.2 s for 20%+ heals; slowed, no dash, no sprint.
- [ ] In-combat multiplier and charges set per mode (0 charges in ranked duels).
- [ ] Lifesteal post-mitigation with area ×0.33 and NPC ×0.2.
- [ ] No heals during hitstun; ≤ 15% max HP per 10 s window in combat.
- [ ] Heal start, completion and interrupt cues visible and audible to opponents.
- [ ] Heals logged for assists and telemetry (healing per fight, interrupted vs completed).

## Sources
- [Deepwoken Wiki: Potions](https://deepwoken.fandom.com/wiki/Potions) (2.35 s drink, +1.2 s in combat, wasted on damage, 20 s Potion Sickness, −75% in-combat instant health, thrown −80%, Potion Quaffer; api.php, 2026-11-05)
- [Deepwoken Wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (regen rules, blood bar, spit taunt, anti-heal status)
- [Deepwoken Wiki: Combat Tag](https://deepwoken.fandom.com/wiki/Combat_Tag) (slower regen and campfire healing; PvP heals only from knocking players)
- [Deepwoken Wiki: Food](https://deepwoken.fandom.com/wiki/Food) (Heal buff +30% regen) · [Campfire Pit](https://deepwoken.fandom.com/wiki/Campfire_Pit) · [Terminology (game)](https://deepwoken.fandom.com/wiki/Terminology_(game)) (health pack)
- [Deepwoken Wiki: Bloodrend](https://deepwoken.fandom.com/wiki/Bloodrend) and [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects) (Blood Poisoning thresholds, Hemorrhaging Blow, healing channel)
- [Dark Souls Wiki: Estus Flask (Dark Souls III)](https://darksouls.fandom.com/wiki/Estus_Flask_(Dark_Souls_III)) (charges, 250–600 HP, PvP refills)
- [Fextralife: DS3 Estus Flask](https://darksouls3.wiki.fextralife.com/Estus+Flask) (full animation, world doesn't pause) · [Fextralife: Flask of Crimson Tears](https://eldenring.wiki.fextralife.com/Flask+of+Crimson+Tears) (charges halved for phantoms, max 7; 250–810 HP)
- [League Wiki: Life steal](https://leagueoflegends.fandom.com/wiki/Life_steal) and [Vamp](https://leagueoflegends.fandom.com/wiki/Vamp) (post-mitigation, area 33%, minions/monsters 20%)
- [Overwatch Wiki: Healing](https://overwatch.fandom.com/wiki/Healing) and [Global Passive Abilities](https://overwatch.fandom.com/wiki/Global_Passive_Abilities) (10 HP + 5%/s after 6 s, health packs, saves)
- LihFolk Vault V2: Characters and Humanoids (default `Health` script 1%/s, one damage function, server-only Health writes); Downed, Revive and Bleed-Out States; Status Effects Buffs and Stacking Rules

Related: [[Anti-heal and Recovery Pacing]] · [[Combat Tagging and Combat Logging]] · [[Team Fights and Outnumbered Combat]] · [[Power Budget and Kit Balancing]] · [[Status Effects]] · [[Carry Grip and Execute]] · [[Low HP and Clutch Feedback]] · [[Elemental Mechanics Design]] · [[Combat Systems MOC]]

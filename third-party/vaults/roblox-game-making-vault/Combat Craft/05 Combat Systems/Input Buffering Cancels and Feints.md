---
tags: [combat, input, buffering, cancel, feint, deepwoken]
source_confidence: medium
updated: 2026-11-05
---
# Input Buffering Cancels and Feints

> [!tldr]
> - **Buffer** an action pressed slightly too early (0.10–0.20 s) and fire it on the first legal frame. Keep **one** buffered action, the latest one, so mashing doesn't queue a string.
> - **Cancels** are explicit rules in move data: which phase (startup, active, recovery), which target action (feint, dash, skill, next M1), and whether it needs a hit ("hit-confirm").
> - A **feint** cancels an attack's **startup** before the hit frame. It baits parries and dodges. It needs a cooldown, and it must be impossible after the hit frame.
> - The server re-checks every cancel. The client predicts it and plays the cancel animation at once.
> - The client action token and the server action token both increment on a cancel, so a feinted swing's pending hit never resolves.

Revised 2026-11-05: feint window changed from "50–80% of startup" plus 0.05 s grace to the vault lockout (until hit − 0.25 s, no grace) and the cooldown to 1.5 s, per [[Choosing Parry and Feint Values for Roblox]] and [[Top 50 Rules]]; the heavy example now uses recovery 0.55 from [[Combat Balancing Numbers]].

## Input buffer (client, untested)

```lua
--!strict
-- StarterPlayerScripts/Combat/InputBuffer.luau  (UNTESTED sketch)
local BUFFER_TIME = 0.15

export type Buffer = { action: string?, at: number }

local InputBuffer = {}
InputBuffer.__index = InputBuffer

function InputBuffer.new()
	return setmetatable({ action = nil :: string?, at = 0 }, InputBuffer)
end

function InputBuffer:push(action: string)
	self.action = action -- latest wins
	self.at = os.clock()
end

-- Call every frame (or on state change) with a predicate "can I do X now?"
function InputBuffer:consume(canDo: (string) -> boolean): string?
	local a = self.action
	if not a then return nil end
	if os.clock() - self.at > BUFFER_TIME then
		self.action = nil
		return nil
	end
	if canDo(a) then
		self.action = nil
		return a
	end
	return nil
end

return InputBuffer
```

Per-action buffer windows: M1 0.15 s, dash 0.10 s, parry **0 s**. Buffering parry makes the timing mushy and breaks feint reads, so most parry-centric games don't buffer it. Block (hold) is a level, not an event, so it re-applies whenever it's legal.

Use the Input Action System (`InputContext` / `InputAction` / `InputBinding`) or `UserInputService` / `ContextActionService`. Always ignore `gameProcessedEvent == true` so typing in chat doesn't swing.

## Cancel rules (data)

```lua
-- in MoveData
Heavy = {
	startup = 0.45, active = 0.10, recovery = 0.55, -- heavy row in Combat Balancing Numbers
	cancels = {
		{ into = "Feint", phase = "Startup", before = 0.20 }, -- hit time (0.45) minus the 0.25 s feint lockout
		{ into = "Dash", phase = "Recovery", onHitOnly = false, cost = 25 },
		{ into = "Skill", phase = "Recovery", onHitOnly = true },
	},
	feintCooldown = 1.5,
}
```

The server validates the cancel with its own clock: `elapsed = now - moveStartedAt`. The feint is legal only if `elapsed < before`, with no extra grace: the 0.25 s lockout before the hit already includes the latency margin, so a grace would let feints in after the defender committed ([[Choosing Parry and Feint Values for Roblox]]). After the hit time the hit has already resolved on the server.

## Feints

| Design choice | Options | Notes |
|---|---|---|
| Input | M2 during M1/heavy startup (Deepwoken: M1+M2) | Same button as block in some games, so make it context-sensitive |
| Window | From startup until hit − 0.25 s on the server clock; moves under 0.35 s startup aren't feint-able ([[Choosing Parry and Feint Values for Roblox]]) | Too late and it's a reactionless mixup |
| Cooldown | 1.5 s (range 1.0–2.0) plus 0.15 s endlag, or "once per string" | Without one, feint spam beats any defence |
| Cost | Free / stamina / ether (mantra feints) | Deepwoken mantra feints cost ether and reset the mantra cooldown (wiki) |
| What it beats | Early parries (the parry cooldown is now active), early rolls | That's why parry needs a whiff penalty ([[Block Parry and Posture]]) |
| Counter | Hold block, roll then parry, or react late | The defender must have an answer |

**Feint → parry (Deepwoken tech):** cancel your own M1 with a feint and immediately parry the opponent's counter. The talent "Lightspeed Reflexes" automates this with auto-parry frames after a feint (community guide). To support it, give feint recovery 0 s into parry.

**Mantra cancel and double feint:** cancel an M1 into a mantra, then feint the mantra. This baits a parry or dodge twice (community video). Each cancel layer needs its own cooldown. A January 2026 Deepwoken bug report describes a zero-endlag feint exploit through mantra cancels, which shows what happens when cancel chains lack endlag.

## Server feint check (untested)

```lua
--!strict
local Workspace = game:GetService("Workspace")

type Active = { moveId: string, startedAt: number, feintBefore: number?, token: number }

local FEINT_GRACE = 0 -- the hit − 0.25 s lockout already covers latency
local feintReadyAt: { [Model]: number } = {}

local function tryFeint(char: Model, active: Active?, feintCd: number, bumpToken: () -> ()): boolean
	if not active or not active.feintBefore then return false end
	local now = Workspace:GetServerTimeNow()
	if now < (feintReadyAt[char] or 0) then return false end
	if now - active.startedAt > active.feintBefore + FEINT_GRACE then return false end
	bumpToken() -- the pending hit for this swing is now dead
	feintReadyAt[char] = now + feintCd
	char:SetAttribute("CombatState", "Idle")
	return true
end
```

## Priority and trades
When two attacks resolve in the same server step:
- **Trade:** both hit. Simple, and the Deepwoken "M1 trading" situation.
- **Priority:** the move with higher `priority` wins (heavy > M1, armored > not), and the loser is interrupted.
- **First-resolved wins:** whichever hit the server processes first interrupts the other via the action token. This is the default with `task.delay` scheduling. It is effectively random at equal timing, so make it explicit if it matters.

## Common mistakes
- A queue of every click, so the player keeps swinging after letting go.
- Buffered parry.
- Feint allowed after the server hit time, so damage applies and the animation cancels. Players see a "ghost hit".
- No feint cooldown.
- Cancels hard-coded in each move's script instead of in data.
- Client-only cancel: the server keeps the hit scheduled.

## Checklist
- [ ] One-slot buffer, per-action windows, parry unbuffered.
- [ ] Cancel rules in data (phase, target, onHitOnly, cost).
- [ ] Feint window ends before the hit time; feint cooldown; token bump on the server.
- [ ] Trade/priority rule decided and documented.
- [ ] `gameProcessedEvent` respected.

## Sources
- LihFolk V2: Combat Combo Systems (0.1–0.2 s one-press buffer)
- [Deepwoken Wiki: Controls](https://deepwoken.fandom.com/wiki/Controls) (feint, mantra feint)
- [Deepwoken Wiki: Terminology](https://deepwoken.fandom.com/wiki/Terminology_(game))
- [itemlevel: Deepwoken heavy weapon guide](https://itemlevel.net/deepwoken-heavy-weapon-guide-combos-instant-uppercut/) (feint into parry, Lightspeed Reflexes)
- [YouTube: SpidersDW - Top 3 Tips to Master Feinting](https://www.youtube.com/watch?v=dRDYEj9Wt1A) (found, not watched)
- [YouTube: Frznmt - Feinting Masterclass](https://www.youtube.com/watch?v=vsyeUJs7nTU)
- [recapio digest: Top 5 PvP Mechanics (Deepwoken)](https://recapio.com/digest/top-5-pvp-mechanics-you-need-to-learn-deepwoken-by-spidersdw)
- [BetaHub: Zero Endlag Feint Exploit report](https://app.betahub.io/projects/pr-8346521607/issues/4654)
- [Roblox docs: Input Action System](https://create.roblox.com/docs/input/input-action-system)
- [Critical Points: Understanding Framedata (cancels)](https://critpoints.net/2016/11/29/understanding-framedata-combos-traps-and-turns/)

Related: [[Cross-Device Combat Input Architecture]] · [[Combat State Machine]] · [[M1 Combo System]] · [[Combat Animation Timing]] · [[Combat Systems MOC]]

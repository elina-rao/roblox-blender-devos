---
tags: [roblox, combat, ai]
---
# Enemies and Bosses

## One brain, many rows
Write one enemy script. Each enemy is a row: health, speed, moves, senses, one weakness. Bosses use the same script with more rows and stages.

## The basic loop
Idle, notice, approach, wind up, strike, recover, repeat. The **recover** step is the player's turn. Without it there is no fight, only dodging.

## Taking turns
When five enemies attack at once, the player can't read any of them. Give each player a small number of attack slots and make the rest circle.

```luau
-- logic-test: turns
local Turns = {}
Turns.__index = Turns

function Turns.new(limit: number)
	return setmetatable({ limit = limit, held = {} }, Turns)
end

-- Slots run out on their own, so an enemy that dies mid-swing can't jam the queue.
function Turns:ask(target, enemy, now: number, seconds: number): boolean
	local slots = self.held[target] or {}
	self.held[target] = slots
	local count = 0
	for who, untilTime in slots do
		if untilTime <= now then
			slots[who] = nil
		elseif who ~= enemy then
			count += 1
		end
	end
	if count >= self.limit then
		return false
	end
	slots[enemy] = now + seconds
	return true
end

function Turns:give(target, enemy)
	local slots = self.held[target]
	if slots then
		slots[enemy] = nil
	end
end

function Turns:forget(target)
	self.held[target] = nil
end

return Turns
```

## Make each kind different
- Give each one a **sense**: hears running, sees light, follows blood.
- Give each one a **bad habit**: gets stuck after a slam, always swings twice, panics alone.
- Humans should fight like people: block, back off, run, give up. Monsters shouldn't.
- Never use the same attack twice in a row unless it's a deliberate combo.
- A leader who shouts orders is fun to fight. If the leader falls, the group loses its shape.

## Boss stages
- Each stage changes **one** thing the player has to do.
- Show the change: a crack, a new stance, a new sound.
- Speeding a boss up also shortens its warnings. Check the shortest wind-up is still readable.
- Fight it with your own camera. A big boss can fill the screen when you stand close.

## Moving around
- Go straight to a target that is close and in plain sight. Use pathfinding for the rest.
- Notice being stuck: if it has barely moved for a second, jump, then find a new path, then give up and go home.
- Set a leash distance and heal it when it returns.
- Check it can actually reach home. If it can't, it may jump on the spot forever.
- Don't re-think every frame. A few times a second is enough, and spread enemies across frames.

## Clean up
- Reset the encounter when everyone leaves or dies.
- Remove warning shapes, summoned helpers and sounds when a boss dies mid-attack.
- Give rewards to everyone who took part.

Next: [[09 NPCs and Interactions]] · [[11 Attack Animation]]

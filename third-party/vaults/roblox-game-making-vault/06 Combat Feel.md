---
tags: [roblox, combat]
---
# Combat Feel

Feel is mostly **time**: how soon the game answers a click, how long the pose holds, how long the hit stops.

## Answer the click at once
- Start the player's own swing or dodge **on their client immediately**. Don't wait for the server.
- Play the swing sound right at the start.
- When the blade reaches a target that is clearly in range, play the spark, sound and hit-stop **locally at that moment**. When the server confirms, skip the effects you already showed.
- Damage numbers, health and knockback wait for the server.

Hit feedback that arrives a round trip late is usually what players mean by "laggy", even when the swing itself was instant.

## Don't lose clicks
Players click early. Store the last press for a short time and use it as soon as the current move allows. The store time has to cover the **longest** move, or early clicks vanish on slow weapons only.

```luau
-- logic-test: buffer
local Buffer = {}
Buffer.__index = Buffer

function Buffer.new()
	return setmetatable({}, Buffer)
end

-- hold: how many seconds this press stays valid
function Buffer:press(action: string, now: number, hold: number)
	self.action, self.untilTime = action, now + hold
end

-- Call when the character is free again. Returns the action once.
function Buffer:take(now: number): string?
	local action = self.action
	self.action = nil
	if action and now <= self.untilTime then
		return action
	end
	return nil
end

return Buffer
```

## Let players out of a mistake
Allow block and dodge to cut the end of a swing short. Whatever the rule is, use **the same rule on client and server**. If they disagree, inputs disappear for no visible reason.

## Weight, in order of value
1. A clear wind-up pose
2. A very fast cut
3. Hit-stop: freeze both fighters for a few hundredths of a second
4. The target reacting in the direction of the hit
5. Sound with a sharp start and some low end
6. A small camera kick
7. Particles

People often start at 7. Particles on a floaty swing are still a floaty swing. See [[11 Attack Animation]].

## Starting numbers
Guesses to tune from, not rules.

| Thing | Start with |
|---|---|
| Light attack, click to hit | 0.2 to 0.35 s |
| Heavy attack, click to hit | 0.5 to 0.8 s |
| The cut itself | under 0.1 s |
| Hit-stop, light | 0.04 to 0.08 s |
| Hit-stop, heavy or parry | 0.1 to 0.15 s |
| Ordinary enemy wind-up | 0.5 s or more |
| Trail life | 0.1 to 0.2 s |

## Reading danger
- Keep **one colour** for "this will hurt you" and use it for nothing else.
- Test a flash on the character it will appear on. A white flash on a pale enemy is invisible.
- Flash only the attacks that need a warning. If every light swing glints, none of them mean anything.
- Warning shapes on the ground must match the real hit area.

## Defence
- Parry timing should be the same for every weapon, so it's learnt once.
- A good parry needs its own sound and look. It is the best moment in the fight.
- When a window closes, check what happened in it before playing "you missed". Otherwise a perfect parry can end with the failed animation.

## When someone says "it feels worse"
Compare it with the last version side by side. One common cause: half a change shipped, such as a new standing pose with old swings, so the body pops between two styles. Change stance, swings and recovery together.

Next: [[07 Combat on the Server]] · [[11 Attack Animation]] · [[15 Visual Effects]]

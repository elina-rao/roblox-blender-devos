---
tags: [roblox, combat, code]
---
# Combat on the Server

The client makes it feel good. The server makes it true.

## Who owns what
| Client | Server |
|---|---|
| Starting your own animation | Whether you were allowed to swing |
| Local sparks and sound | Who was hit and for how much |
| Camera | Cooldowns, stamina, stun |
| Drawing other fighters | Health, death, rewards |

## Give every attack three times
**Wind-up**, **active**, **recovery**. Store them in one data table that both sides read. If you shorten the damage timing, shorten the animation too, or the swing lands after its own damage.

## Checking a hit
At the active moment, on the server:
1. Is the attacker still alive, and not stunned since they started?
2. Look for characters in a box in front of them.
3. For each one: alive, a valid target, not already hit by this swing, not behind a wall?
4. Did they block, parry or dodge?
5. Apply damage once.

```luau
-- syntax-check
local Workspace = game:GetService("Workspace")

local function targetsInFront(attacker: Model, size: Vector3, reach: number): { Model }
	local root = attacker:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return {}
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { attacker }

	local found, seen = {}, {}
	local box = root.CFrame * CFrame.new(0, 0, -reach / 2)
	for _, part in Workspace:GetPartBoundsInBox(box, size, params) do
		local model = part:FindFirstAncestorOfClass("Model")
		local humanoid = model and model:FindFirstChildOfClass("Humanoid")
		if model and humanoid and humanoid.Health > 0 and not seen[model] then
			seen[model] = true
			table.insert(found, model)
		end
	end
	return found
end
```

Accessories can sit inside their own Model, so if hits go missing, walk further up the parents.

Use one function that answers "who can this attacker hit?" for **every** attack and skill. If each skill loops over its own enemy list, half of them won't work on players when you add PvP.

## Being fair about ping
The server sees a dodge or parry late. Help a little:
- Estimate ping on the server with `player:GetNetworkPing()`.
- Widen the parry or dodge window by that much, with a **small cap**, around a tenth of a second.
- Never accept a time stamp sent by the client. They'll send a perfect one every time.
- For hits on a player, you can hold the result for a moment to see whether their parry was already on its way.

```luau
-- logic-test: guard
local Guard = {}

-- pressedAt: when the server heard the parry. hitAt: when the blow lands.
-- ping: seconds, measured by the server.
function Guard.judge(pressedAt: number?, hitAt: number, window: number, ping: number, cap: number): boolean
	if not pressedAt then
		return false
	end
	local help = math.clamp(ping, 0, cap)
	local early = hitAt - pressedAt -- negative when the press arrived after the hit
	return early <= window and early >= -help
end

return Guard
```

This accepts a press that arrives slightly after the hit. It only works if the server waits that long before settling the damage.

## Player against player
- **Stop the pile-on.** Extra attackers on one person should do less stagger, and a player who was just locked down needs a short immunity shared by every kind of stun.
- **Combat tag.** Leaving mid-fight shouldn't save you.
- **Falling rewards** for beating the same person repeatedly.
- **Safe areas** that can't be used to hit out of.
- One damage formula in one place. Two scripts that both "refund" armour will overwrite each other.

## Facing bugs
A lunge that does no damage often used the direction from **before** the turn. Read the facing at the moment of the hit.

Next: [[08 Enemies and Bosses]] · [[04 Server Authority and Remotes]]

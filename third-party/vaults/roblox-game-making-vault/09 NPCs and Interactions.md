---
tags: [roblox, npc]
---
# NPCs and Interactions

## Standing on the ground
NPCs sinking into the floor is very common. Check these in order:
1. **You placed the head, not the middle.** `Model:PivotTo` moves the model's pivot. If the pivot is on the head, everything lands too low. Know where the pivot is.
2. **The height ray hit the wrong thing**, such as a roof, a tree or an invisible wall. Use a filter.
3. **The path runs under a hill.** Sample the ground along the route, not only at the ends.
4. **The ground is a thin shell** and they fell through. Add thickness, plus a slow check that lifts anyone below the ground.

For a normal character, root height above ground is `Humanoid.HipHeight + root.Size.Y / 2`. On R6, HipHeight is usually 0 and the legs add their own length, so measure it once on your rig.

## Prompts
ProximityPrompts are the quickest way to do "press E". What to watch for:
- **Walls.** A chest can be opened from outside the house. Check that the player is in the same room, or that nothing solid is between them.
- **Crowded rooms.** A bed next to a chest: the wrong prompt keeps winning. Show only the best one, judged by distance and where the player is looking.
- **Key clashes.** If E is also an ability, one of them will annoy people.
- **Reach.** Test standing where a player really stands. The prompt can stop working a little before the distance you typed.
- **Screens.** Hide prompts while a menu, cutscene or minigame is open.

Always check again on the server:

```luau
-- syntax-check
local REACH = 10

local function closeEnough(player: Player, part: BasePart): boolean
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	return root ~= nil and (root.Position - part.Position).Magnitude <= REACH
end

local function onTriggered(prompt: ProximityPrompt, player: Player)
	local part = prompt.Parent
	if part and part:IsA("BasePart") and closeEnough(player, part) then
		-- open it, once, on the server
	end
end
```

## Doors, seats, chests
- Tag the part, put its settings in attributes, and let one script run every door. Set the attributes **before** adding the tag, because the script reacts to the tag.
- Listen for tagged things that appear later as well as those there at the start.
- The server holds open or closed. Each client can draw the smooth swing.
- Seats: test that players can stand up without landing inside the table.
- Limit how often a chest gives something, per player.

## Talking
- Short lines. One idea each.
- Speech bubbles for ordinary people, and something different for special voices.
- Never leave the player locked in a conversation if the NPC dies or walks off.
- Any text a player typed must go through Roblox's text filter before others see it.

## Making a place feel lived in
A daily routine with three stops beats a long speech. People reacting to being bumped, hit or watched does more than extra houses. Decide what happens when a player attacks a shopkeeper **before** a player tries it.

Next: [[13 World Building]] · [[10 Animation in Code]]

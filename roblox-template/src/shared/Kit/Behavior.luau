--!strict
-- A small behavior tree. Build one tree per NPC (nodes remember where they were) and tick it a few times a second.
local Behavior = {}

export type Status = "success" | "failure" | "running"
export type Node<T> = { tick: (T, number) -> Status, stop: (T) -> () }

local function nothing() end

-- run returns a status. stop is called when something more important takes over while the action is running.
function Behavior.action<T>(run: (T, number) -> Status, stop: ((T) -> ())?): Node<T>
	return { tick = run, stop = stop or nothing }
end

function Behavior.condition<T>(test: (T) -> boolean): Node<T>
	return {
		tick = function(npc: T): Status
			return if test(npc) then "success" else "failure"
		end,
		stop = nothing,
	}
end

-- Runs the children in order until one fails. Goes on with the running child on the next tick.
function Behavior.sequence<T>(children: { Node<T> }): Node<T>
	local at = 1
	return {
		tick = function(npc: T, dt: number): Status
			while at <= #children do
				local status = children[at].tick(npc, dt)
				if status == "running" then
					return "running"
				elseif status == "failure" then
					at = 1
					return "failure"
				end
				at += 1
			end
			at = 1
			return "success"
		end,
		stop = function(npc: T)
			if at <= #children then
				children[at].stop(npc)
			end
			at = 1
		end,
	}
end

-- Tries the children from the top on every tick, so a more important child can interrupt a running one.
function Behavior.choose<T>(children: { Node<T> }): Node<T>
	local running: number? = nil
	return {
		tick = function(npc: T, dt: number): Status
			for i, child in children do
				local status = child.tick(npc, dt)
				if status ~= "failure" then
					local before = running
					if before and before ~= i then
						children[before].stop(npc)
					end
					running = if status == "running" then i else nil
					return status
				elseif running == i then
					running = nil
				end
			end
			return "failure"
		end,
		stop = function(npc: T)
			local before = running
			if before then
				children[before].stop(npc)
				running = nil
			end
		end,
	}
end

-- Fails for `seconds` after the child has finished.
function Behavior.cooldown<T>(seconds: number, child: Node<T>): Node<T>
	local left = 0
	return {
		tick = function(npc: T, dt: number): Status
			left = math.max(left - dt, 0)
			if left > 0 then
				return "failure"
			end
			local status = child.tick(npc, dt)
			if status ~= "running" then
				left = seconds
			end
			return status
		end,
		stop = child.stop,
	}
end

return Behavior

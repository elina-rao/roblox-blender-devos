--!strict
-- Lives inside an Actor and does one share of the work in parallel.
local actor = script:GetActor() :: Actor
local height = require(game:GetService("ServerScriptService").Heights) -- require before going parallel

-- Slow way: every result is its own write to the shared table.
actor:BindToMessageParallel(
	"Each",
	function(results: SharedTable, _, first: number, last: number, side: number, steps)
		for i = first, last do
			results[i] = height(i % side, math.floor(i / side), steps)
		end
		SharedTable.increment(results, "done", 1)
	end
)

-- Fast way: fill a buffer, then write it once.
actor:BindToMessageParallel(
	"Packed",
	function(results: SharedTable, id, first: number, last: number, side: number, steps)
		local data = buffer.create((last - first + 1) * 8)
		for i = first, last do
			buffer.writef64(data, (i - first) * 8, height(i % side, math.floor(i / side), steps))
		end
		results[id] = buffer.tostring(data)
		SharedTable.increment(results, "done", 1)
	end
)
actor:SetAttribute("Ready", true)

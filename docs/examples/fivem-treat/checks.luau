
-- as player `from`, ask to treat `target`; returns how many patients were treated
local function ask(from, target)
	source = from
	local before = #sent
	events['rescue:treat'](target)
	return #sent - before
end

assert(ask(1, 2) == 1 and sent[1] == 'rescue:treated>2', "a medic next to the patient")
assert(ask(1, 2) == 0, "not twice within three seconds")
clock = 3000
assert(ask(1, 2) == 1, "again after three seconds")
for _, junk in { "2", 2.5, 0, -1, 0 / 0, math.huge, 99, 1, {}, false } do
	clock += 5000
	assert(ask(1, junk) == 0, `refuses {junk}`)
end
clock += 5000
assert(ask(1, nil) == 0, "refuses nothing")
assert(ask(1, 4) == 0, "too far away")
assert(ask(2, 1) == 0, "not on duty")
assert(ask(3, 2) == 1, "another medic has their own pause")
for _ = 1, 10 do
	assert(ask(3, 2) == 0, "quick repeats do nothing")
end
source = 3
events.playerDropped()
assert(ask(3, 2) == 1, "the pause is forgotten when a player leaves")
print("fivem-treat: all tests passed")

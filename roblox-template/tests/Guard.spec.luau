-- Run: luau tests/Guard.spec.luau   (from roblox-template/)
local Guard = require("../src/shared/Guard")

local failures = 0
local function expect(cond: boolean, label: string)
	print((if cond then "PASS " else "FAIL ") .. label)
	if not cond then
		failures += 1
	end
end

expect(Guard.isString("Police", 32), "accepts short string")
expect(not Guard.isString("", 32), "rejects empty string")
expect(not Guard.isString(string.rep("a", 33), 32), "rejects long string")
expect(not Guard.isString(5, 32), "rejects number as string")

expect(Guard.isNumberInRange(5, 0, 10), "accepts in-range number")
expect(not Guard.isNumberInRange(0 / 0, 0, 10), "rejects NaN")
expect(not Guard.isNumberInRange(math.huge, 0, 10), "rejects inf")
expect(not Guard.isNumberInRange("5", 0, 10), "rejects numeric string")

local jobs = { Police = true }
expect(Guard.isOneOf("Police", jobs), "accepts allowed id")
expect(not Guard.isOneOf("Admin", jobs), "rejects unknown id")
expect(not Guard.isOneOf({}, jobs), "rejects table")

local rl = Guard.newRateLimiter(5)
expect(rl:allow("p1", 0), "first call allowed")
expect(not rl:allow("p1", 4.9), "call inside interval blocked")
expect(rl:allow("p2", 4.9), "other key independent")
expect(rl:allow("p1", 5), "call after interval allowed")
rl:forget("p1")
expect(rl:allow("p1", 5.1), "forget resets key")

print(`{failures} failure(s)`)
if failures > 0 then
	error("tests failed")
end

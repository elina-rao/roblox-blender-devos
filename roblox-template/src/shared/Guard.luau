--!strict
-- Pure validation helpers for RemoteEvent handlers. No Roblox APIs, so tests run in the luau CLI.
-- Every server handler must check type, range/allowlist, rate and permission before acting.

local Guard = {}

function Guard.isString(value: unknown, maxLen: number): boolean
	return type(value) == "string" and #value > 0 and #value <= maxLen
end

function Guard.isNumberInRange(value: unknown, min: number, max: number): boolean
	-- value ~= value rejects NaN, which passes every < and > comparison check
	return type(value) == "number" and value == value and value >= min and value <= max
end

function Guard.isOneOf(value: unknown, allowed: { [string]: boolean }): boolean
	return type(value) == "string" and allowed[value] == true
end

export type RateLimiter = {
	allow: (self: RateLimiter, key: any, now: number) -> boolean,
	forget: (self: RateLimiter, key: any) -> (),
}

-- Allows one call per `interval` seconds per key (usually the Player). Call forget on PlayerRemoving.
function Guard.newRateLimiter(interval: number): RateLimiter
	local last: { [any]: number } = {}
	local limiter = {}

	function limiter.allow(_self: RateLimiter, key: any, now: number): boolean
		local previous = last[key]
		if previous and now - previous < interval then
			return false
		end
		last[key] = now
		return true
	end

	function limiter.forget(_self: RateLimiter, key: any)
		last[key] = nil
	end

	return (limiter :: any) :: RateLimiter
end

return Guard

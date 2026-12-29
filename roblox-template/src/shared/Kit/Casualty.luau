--!strict
-- A patient as numbers. Game balance, not medical advice. The server ticks it; clients only see symptoms.

export type Patient = {
	airway: boolean, -- open?
	bleeding: number, -- 0 none to 3 severe
	blood: number, -- 0 to 100
	temperature: number, -- core, degrees C
	pulse: boolean,
	stable: boolean,
	compressions: number, -- seconds of CPR in the current attempt
}
export type Environment = { inWater: boolean, waterTemperature: number, suit: boolean }
export type Action = "openAirway" | "bandage" | "blanket" | "cpr" | "defibrillate"

local Casualty = {}

function Casualty.new(bleeding: number, temperature: number?): Patient
	return {
		airway = true,
		bleeding = bleeding,
		blood = 100,
		temperature = temperature or 37,
		pulse = true,
		stable = bleeding == 0,
		compressions = 0,
	}
end

function Casualty.isConscious(p: Patient): boolean
	return p.pulse and p.airway and p.blood > 45 and p.temperature > 30
end

-- What a rescuer can see and hear. Send this, never the raw numbers.
function Casualty.symptoms(p: Patient): { string }
	local list = {}
	if not p.pulse then
		table.insert(list, "no pulse")
	end
	if not p.airway then
		table.insert(list, "blocked airway")
	end
	if p.bleeding > 0 then
		table.insert(list, if p.bleeding >= 2 then "heavy bleeding" else "bleeding")
	end
	if p.temperature < 32 then
		table.insert(list, "very cold, no shivering")
	elseif p.temperature < 35 then
		table.insert(list, "cold, shivering")
	end
	if not Casualty.isConscious(p) then
		table.insert(list, "does not respond")
	end
	return list
end

function Casualty.tick(p: Patient, dt: number, env: Environment)
	p.blood = math.max(0, p.blood - p.bleeding * 0.35 * dt)
	if env.inWater then
		-- Sped up so that a rescue in cold water is urgent within a few minutes of play.
		local loss = math.max(0, 37 - env.waterTemperature) * 0.0011 * (if env.suit then 0.2 else 1)
		p.temperature = math.max(env.waterTemperature, p.temperature - loss * dt)
	elseif p.stable and p.temperature < 37 then
		p.temperature = math.min(37, p.temperature + 0.01 * dt)
	end
	if p.blood <= 15 or p.temperature <= 27 then
		p.pulse = false
	end
	if p.blood < 45 and p.pulse and p.bleeding >= 2 then
		p.airway = false
	end
	p.stable = p.pulse and p.airway and p.bleeding == 0
end

-- Returns true when the action helped. seconds is server-measured time, never a number from the client.
function Casualty.treat(p: Patient, action: Action, seconds: number): boolean
	local helped = false
	if action == "openAirway" then
		helped = not p.airway
		p.airway = true
	elseif action == "bandage" and p.bleeding > 0 and seconds >= 3 then
		p.bleeding = 0
		helped = true
	elseif action == "blanket" then
		helped = p.temperature < 36
		p.temperature = math.min(37, p.temperature + 0.05 * seconds)
	elseif action == "cpr" and not p.pulse then
		p.compressions += seconds
		helped = true
	elseif action == "defibrillate" and not p.pulse and p.airway then
		if p.compressions >= 20 and p.bleeding == 0 then
			p.pulse = true
			p.blood = math.max(p.blood, 30)
			p.temperature = math.max(p.temperature, 28)
			helped = true
		end
		p.compressions = 0
	end
	p.stable = p.pulse and p.airway and p.bleeding == 0
	return helped
end

return Casualty

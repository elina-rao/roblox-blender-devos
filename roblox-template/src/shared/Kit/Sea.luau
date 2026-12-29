--!strict
-- Waves as a pure function of place and time. Server and clients get the same sea without any network traffic.
-- Pass workspace:GetServerTimeNow() as t. Distances are studs (1 stud = 0.28 m).

export type Wave = { dirX: number, dirZ: number, k: number, omega: number, amplitude: number }
export type State = { waves: { Wave }, height: number }

local STUD = 0.28
local GRAVITY = 9.81
-- Probable wave height in metres for Beaufort force 0 to 12, open sea.
local HEIGHT = { 0, 0.1, 0.2, 0.6, 1, 2, 3, 4, 5.5, 7, 9, 11.5, 14 }
-- Share of the height, length factor, angle off the wind. Three waves are enough to stop the sea looking tiled.
local PARTS = { { 0.6, 1, 0 }, { 0.27, 0.57, 0.45 }, { 0.13, 0.31, -0.7 } }

local Sea = {}

-- force: 0 to 12, may be a fraction. windAngle: radians, direction the waves travel. shelter: 1 open sea, 0.2 harbour.
function Sea.state(force: number, windAngle: number, shelter: number?): State
	local f = math.clamp(force, 0, 12)
	local low = math.floor(f)
	local from = HEIGHT[low + 1]
	local to = HEIGHT[math.min(low + 2, 13)]
	local metres = (from + (to - from) * (f - low)) * (shelter or 1)
	local length = math.max(8, metres * 18) -- steeper than about 1:7 would break
	local waves: { Wave } = {}
	for _, part in PARTS do
		local k = 2 * math.pi / (length * part[2])
		local angle = windAngle + part[3]
		table.insert(waves, {
			dirX = math.cos(angle),
			dirZ = math.sin(angle),
			k = k * STUD,
			omega = math.sqrt(GRAVITY * k), -- deep water: long waves travel faster
			amplitude = metres * part[1] / 2 / STUD,
		})
	end
	return { waves = waves, height = metres / STUD }
end

-- Surface height above the calm level, in studs.
function Sea.heightAt(state: State, x: number, z: number, t: number): number
	local y = 0
	for _, w in state.waves do
		y += w.amplitude * math.sin(w.k * (w.dirX * x + w.dirZ * z) - w.omega * t)
	end
	return y
end

-- Upward normal (not unit length). Use it to tilt foam, buoys and swimmers.
function Sea.slopeAt(state: State, x: number, z: number, t: number): (number, number)
	local dx, dz = 0, 0
	for _, w in state.waves do
		local c = w.amplitude * w.k * math.cos(w.k * (w.dirX * x + w.dirZ * z) - w.omega * t)
		dx += c * w.dirX
		dz += c * w.dirZ
	end
	return dx, dz
end

return Sea

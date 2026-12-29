--!strict
--# selene: allow(incorrect_standard_library_use)
-- (Selene 0.x does not know buffer.readbits and buffer.writebits yet.)
-- Packs many rows of numbers into one buffer, with only as many bits per field as you ask for.
-- For state that goes out often (NPCs, vehicles, map blips). Both sides need the same layout.
local Pack = {}

export type Field = { name: string, bits: number, min: number, max: number }
export type Row = { [string]: number }

local function rowBits(layout: { Field }): number
	local bits = 0
	for _, field in layout do
		assert(field.bits >= 1 and field.bits <= 32 and field.max > field.min, field.name)
		bits += field.bits
	end
	return bits
end

-- The largest rounding error of a field.
function Pack.precision(field: Field): number
	return (field.max - field.min) / (2 ^ field.bits - 1) / 2
end

function Pack.encode(layout: { Field }, rows: { Row }): buffer
	local data = buffer.create(math.ceil(rowBits(layout) * #rows / 8))
	local at = 0
	for _, row in rows do
		for _, field in layout do
			local value = row[field.name]
			assert(value == value, field.name .. " is not a number")
			local steps = 2 ^ field.bits - 1
			local part = (math.clamp(value, field.min, field.max) - field.min) / (field.max - field.min)
			buffer.writebits(data, at, field.bits, math.round(part * steps))
			at += field.bits
		end
	end
	return data
end

-- Returns nil for data that cannot be `count` rows, so a bad message never errors.
function Pack.decode(layout: { Field }, data: any, count: number): { Row }?
	if type(data) ~= "buffer" or count % 1 ~= 0 or count < 0 then
		return nil
	end
	if buffer.len(data) ~= math.ceil(rowBits(layout) * count / 8) then
		return nil
	end
	local rows: { Row } = {}
	local at = 0
	for i = 1, count do
		local row: Row = {}
		for _, field in layout do
			local steps = 2 ^ field.bits - 1
			row[field.name] = field.min
				+ buffer.readbits(data, at, field.bits) / steps * (field.max - field.min)
			at += field.bits
		end
		rows[i] = row
	end
	return rows
end

return Pack

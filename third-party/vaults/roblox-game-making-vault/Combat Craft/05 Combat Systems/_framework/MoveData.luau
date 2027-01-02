--!strict
-- MoveData.luau  ->  ReplicatedStorage/Shared/Combat/MoveData.luau
-- SAMPLE data: the fist M1 chain from M1 Combo System and one heavy from Combat Balancing Numbers.
-- In the real project this file is GENERATED from the sheet (Spreadsheet to Luau Move Data Pipeline);
-- hand-edit only until the exporter exists. Raw tables: MoveRegistry validates, then deep-freezes.
-- Animation ids are placeholders.
local Types = require("./Types")

local function box(w: number, h: number, d: number, ahead: number): Types.HitShape
	return { kind = "Box", size = { x = w, y = h, z = d }, offset = { x = 0, y = 0, z = -ahead } }
end

-- Fist M1 step. hitTime 0.18 links / 0.30 finisher, blockstun 0.20 links / 0.30 finisher.
-- Hitstun 0.45 / 0.48 / 0.71 (Revised 2026-11-05): each link stays a true combo after ONE starter hit with
-- x0.93 decay per hit already in the combo (0.419 / 0.415 / 0.571 vs 0.40 / 0.40 / 0.56 needed).
-- Damage 2.5 / 2.5 / 3 / 4 = 12 raw, 10.4 after x0.92 scaling (inside the 8-12 % string target).
-- Posture 10 links / 15 finisher; box 4.5 x 5 x 5, 3 ahead links / 5 x 5 x 6, 2.5 ahead finisher (both far edge 5.5).
-- Revised 2026-11-05: finisher posture and box aligned to Weapon Movesets - Full Data (were 10 and the link box).
local function m1(n: number, at: number, hitstun: number, damage: number, kb: number, rec: { hit: number, block: number, whiff: number }, blockstun: number, posture: number?, shape: Types.HitShape?): Types.MoveDef
	return {
		id = `fist_m1_{n}`,
		name = `Fist M1 {n}`,
		schema = 1,
		anim = { id = `rbxassetid://100010{n}`, speed = 1 },
		startup = at,
		recovery = rec,
		cooldown = 0, -- M1 pacing comes from the chain's minGap bank, not a cooldown
		cost = { stamina = 0 },
		maxRange = 8,
		tags = { "Melee", "Parryable" },
		hits = {
			{
				marker = "Hit",
				at = at,
				shape = shape or box(4.5, 5, 5, 3), -- close reach tier: far edge 5.5 studs
				damage = damage,
				posture = posture or 10,
				hitstun = hitstun,
				blockstun = blockstun,
				knockback = { strength = kb, up = 0 },
				hooks = { vfx = `fist_m1_{n}_hit`, sfx = `fist_m1_{n}_hit` }, -- hook ids = <move id>_<beat>; the SFX registry maps them to the bank fist_hit_light
			},
		},
		cancels = {},
		windows = {},
	}
end

local moves: { [string]: Types.MoveDef } = {
	fist_m1_1 = m1(1, 0.18, 0.45, 2.5, 3, { hit = 0.20, block = 0.20, whiff = 0.30 }, 0.20),
	fist_m1_2 = m1(2, 0.18, 0.48, 2.5, 3, { hit = 0.20, block = 0.20, whiff = 0.30 }, 0.20),
	fist_m1_3 = m1(3, 0.18, 0.71, 3, 3, { hit = 0.20, block = 0.20, whiff = 0.30 }, 0.20),
	fist_m1_4 = m1(4, 0.30, 0.60, 4, 22, { hit = 0.35, block = 0.45, whiff = 0.55 }, 0.30, 15, box(5, 5, 6, 2.5)), -- finisher: -0.15 on block, exempt (pushback); far edge 5.5

	fist_heavy = {
		id = "fist_heavy",
		name = "Fist Heavy",
		schema = 1,
		anim = { id = "rbxassetid://1000110", speed = 1 },
		startup = 0.55, -- hit f33 (Styl Recipe - Heavy); >= 0.46 s: parryable on reaction at 150 ms
		recovery = { hit = 0.45, block = 0.55, whiff = 0.65 }, -- on block: 0.25 - 0.55 = -0.30
		cooldown = 2.5,
		cost = { stamina = 0 },
		maxRange = 8,
		tags = { "Melee", "Parryable", "Feintable" },
		hits = {
			{
				marker = "Hit",
				at = 0.55,
				shape = box(5, 6, 5, 3), -- close reach tier: far edge 5.5 studs (was 7 x 6 x 8, 4 ahead = 8.0, mid tier)
				damage = 12,
				posture = 30,
				hitstun = 0.80,
				blockstun = 0.25,
				knockback = { strength = 12, up = 0 },
				hooks = { vfx = "fist_heavy_hit", sfx = "fist_heavy_hit" }, -- hook id; the SFX registry maps it to the bank fist_hit_heavy
			},
		},
		cancels = {},
		windows = { feint = { from = 0, to = 0.30 } }, -- closes 0.25 s before the hit (feint lockout)
		tier = 2,
	},
}

local chains: { [string]: Types.ChainDef } = {
	fist_m1 = {
		id = "fist_m1",
		steps = { "fist_m1_1", "fist_m1_2", "fist_m1_3", "fist_m1_4" },
		minGap = { 0.30, 0.30, 0.34 },
		resetAfter = 1.2,
		finisherCooldown = 1.0,
	},
}

local set: Types.MoveSet = { moves = moves, chains = chains }
return set

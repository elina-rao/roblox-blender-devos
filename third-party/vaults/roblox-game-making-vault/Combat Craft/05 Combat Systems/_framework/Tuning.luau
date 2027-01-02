--!strict
-- Tuning.luau  ->  ReplicatedStorage/Shared/Combat/Tuning.luau
-- System-wide numbers (not per move). Values are the vault's 2026-11-05 consistency-pass values.
-- Each line names the note that owns the number; change it there first, then here.
-- Public on purpose (frame data is fine to expose). Anti-cheat thresholds go in ServerStorage instead.

local FRAME = 1 / 60

local Tuning = {
	FRAME = FRAME,

	-- Move data rules (Combat Balancing Numbers, Top 50 Rules 16-19, 36)
	-- 11 f at 60 fps = 0.1833 s. The validator checks the hit FRAME: the first 60 fps frame at or after
	-- startup / speed, so the vault's 0.18 s fist and dagger hits land on f11 and pass (Top 50 Rules 36,
	-- Weapon Movesets - Full Data). Decided 2026-11-05; was 0.18 compared to the raw time.
	MIN_HIT_FRAME = 11 * FRAME,
	FASTEST_DEFENDER_M1 = 0.18, -- fist / dagger M1 hit time used by the trap-or-gap rule
	PUNISH_LIMIT = -0.23, -- tier >= 2: blockstun - recovery.block <= -(0.18 + 0.05)
	TRUE_COMBO_MARGIN = 0.10, -- hitstun >= gap to next hit + 0.1 s
	JITTER_BAND = 0.06, -- blocked gaps within +-0.06 s of FASTEST_DEFENDER_M1 are forbidden

	-- Parry and feint (Choosing Parry and Feint Values for Roblox, Ping and Parry Fairness)
	PARRY_WINDOW = 0.20,
	PARRY_GRACE_BASE = 0.05, -- grace = base + half the smoothed RTT ...
	PARRY_GRACE_MAX = 0.10, -- ... capped, so the window is 0.25-0.30 s in total
	PARRY_WHIFF_COOLDOWN = 1.0, -- from the press; refunded on success
	AUTO_PARRY_AFTER_SUCCESS = 0.35,
	PARRY_ATTACKER_STUN = 0.40,
	PARRY_POSTURE_REFUND = 10, -- defender posture back on a parry (Block Parry and Posture sketch; rule of thumb)
	FEINT_LOCKOUT = 0.25, -- feints close this long before the server hit
	FEINT_ENDLAG = 0.15,
	FEINT_COOLDOWN = 1.5,

	-- Block and posture (Block Parry and Posture)
	BLOCK_HALF_ANGLE = 105, -- degrees, 90-120 range
	POSTURE_MAX = 100,
	POSTURE_REGEN_DELAY = 1.2,
	POSTURE_REGEN_RATE = 15, -- per second, paused while blocking
	GUARD_BREAK_STUN = 1.0, -- "about 1 s" (Deepwoken measures 1.05)

	-- Counter-hits, clashes, combo scaling (Clashes Trades and Attack Priority, Combo Scaling Resets and Air Combos)
	CLASH_WINDOW = 0.05,
	CLASH_REBOUND = 0.30, -- equal freeze for both sides after a clash (0.25-0.35 s)
	HIT_HOLDBACK = 0.05, -- server resolves a hit this long after its time, so a mirror hit inside the
	-- clash window is in the same batch (open decision: 0 = faster confirms, no clash ladder)
	COUNTER_HITSTUN_BONUS = 0.05,
	PUNISH_HITSTUN_BONUS = 0.10,
	COMBO_SCALE = 0.92, -- per hit already in the combo
	COMBO_FLOOR = 0.40,
	COMBO_RESET = 1.2, -- combo ends after this long without a hit (ComboTracker DROP_AFTER, M1 chain resetAfter)
	-- Hitstun decay (Combo Scaling Resets and Air Combos, Stun Hitstun and Knockback). Every landed hit in the
	-- victim's combo counts, starters and skills included: hitstun x max(FLOOR, DECAY ^ hitsAlreadyInCombo).
	HITSTUN_DECAY = 0.93,
	HITSTUN_FLOOR = 0.50,
	-- Design rule: every M1 chain stays a true combo after this many starter hits before M1 1.
	-- MoveRegistry.validate checks chains with it (override per call for stricter checks).
	CHAIN_STARTER_HITS = 1,

	-- M1 chain (M1 Combo System, Input Buffering Cancels and Feints)
	INPUT_BUFFER = 0.15, -- client: one buffered press, the latest
	M1_BANK = 0.25, -- server: an early press up to this much is pushed back, not refused

	-- Latency (Server Validation and Lag Compensation, Ping and Parry Fairness, Client Prediction of Combat Feedback)
	ATTACKER_LEAD_CAP = 0.06,
	REWIND_CAP = 0.25,
	HISTORY_SECONDS = 1.0,
	ECHO_WINDOW = 0.35,
	VFX_MAX_AGE = 0.30,
	COOLDOWN_TOLERANCE = 0.95,

	-- Dodge (Dodge Dash and I-frames); M1 milestone values
	ROLL_IFRAMES = 0.30, -- 0.25-0.35 s
	ROLL_DURATION = 0.40, -- rule of thumb: i-frames plus a short tail
	DASH_COOLDOWN = 2.0, -- 1.5-3 s
}

return table.freeze(Tuning)

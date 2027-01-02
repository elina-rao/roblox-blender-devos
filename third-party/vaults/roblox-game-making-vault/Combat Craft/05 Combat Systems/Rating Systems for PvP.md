---
tags: [combat, ranked, rating, elo, glicko-2, trueskill, openskill, matchmaking, luau, roblox, pvp]
source_confidence: high for formulas (Glickman's Glicko-2 paper reproduced in Lune; TrueSkill/OpenSkill library docs), medium for design advice (rules of thumb, Riot dev posts)
updated: 2026-11-05
---
# Rating Systems for PvP

> [!tldr]
> - A rating is a **guess of skill with an error bar**. Elo keeps only the guess. Glicko-2 adds the error bar (RD) and a volatility. TrueSkill and OpenSkill add teams and free-for-all.
> - **Pick:** 1v1 duels → **Glicko-2** (or Elo if you want it dead simple). 2v2/3v3 with fixed teams or solo queue into teams → **OpenSkill** (MIT licence, a Luau port exists) or Glicko-2 with the composite-opponent trick. Don't use the TrueSkill brand commercially: its docs say Microsoft allows it only for Xbox Live games or non-commercial projects.
> - Keep **two numbers**: a hidden **MMR** (the rating maths, used for matchmaking) and a visible **rank** (tiers and points players see). Valorant and League both do this. Rank converges towards MMR, which hides the noise.
> - New players start with **high uncertainty**, so their first ~10 games move them a lot. That *is* placement. Glicko-2's RD does it for free. Elo needs a large K for the first ~20 games.
> - Use a **conservative display value** (`rating − 2×RD` for Glicko-2, `μ − 3σ` for TrueSkill/OpenSkill) for leaderboards and tiers, so one lucky streak can't top the board.
> - **Tested here:** the Luau `Rating` module below reproduces Glickman's worked example (1464.05 / 151.52 / 0.05999) and passes 13 checks in **Lune 0.10.5**. The ranked service code that calls it is untested.

Labels: **Paper/Docs** = primary source · **Measured** = ran in Lune this pass · **Rule of thumb** = convention, tune it · **Unverified**.

## Which system for which mode

| System | Tracks | Fits | Weak at | Notes |
|---|---|---|---|---|
| **Elo** | rating `R` | 1v1, tiny games, prototypes | New players (no uncertainty), inactive players, teams | Zero-sum with equal K. Most "Elo" in Roblox games is Elo or ad-hoc points |
| **Glicko (1)** | `r`, RD | 1v1 | No volatility term | Superseded by Glicko-2 |
| **Glicko-2** | `r`, RD, volatility σ | **1v1 duels** (our ranked 1v1) | Teams need a workaround; meant for rating periods | Paper recommends rating periods with about 10–15 games per player on average (Paper) |
| **TrueSkill** | μ, σ per player | Teams, FFA, uneven teams, partial play | Licensing: the brand is restricted. Heavier maths | Defaults μ 25, σ 25/3, β 25/6, τ 25/300, draw 0.1 (trueskill.org docs) |
| **OpenSkill (Weng-Lin)** | μ, σ | Teams, FFA, asymmetric teams | Less battle-tested in esports than TrueSkill | MIT licence; the project claims TrueSkill-level accuracy and higher speed (its own benchmark claim). Default μ 25, σ ≈ 8.33. Models: Plackett-Luce, Bradley-Terry, Thurstone-Mosteller (Docs) |

For a Deepwoken-style game whose core is **1v1 reads**, Glicko-2 on 1v1 is the best fit. If you add 2v2 or 3v3, give each mode its **own rating** (Type Soul and TSB both separate 1v1 from team queues, see [[Ranked in Roblox Combat Games]]) and use OpenSkill for team modes.

## Elo

Expected score of A against B, and the update (score 1 / 0.5 / 0):

```
E_A = 1 / (1 + 10^((R_B − R_A) / 400))
R_A' = R_A + K × (S_A − E_A)
```

- 400 points of gap ≈ 10:1 odds (E = 0.909). Equal ratings → 0.5.
- **K** sets speed. Rule of thumb: 40 for the first 20 games, 20 after, 10 at the top (chess-federation style). One K for everyone turns into "Elo hell" for new players and lets veterans swing wildly.
- Elo is **zero-sum** only if both sides use the same K. A provisional K on one side inflates or deflates the pool. Watch the pool average.
- Elo has no idea who is new or who came back after 3 months. That is why it needs placements and decay rules bolted on, and why Glicko exists.

## Glicko-2 (Glickman)

Each player has rating `r` (default 1500), deviation `RD` (default 350) and volatility `σ` (default 0.06). The system constant `τ` is 0.3–1.2: smaller means volatility changes slowly (Paper). Convert to the internal scale with `μ = (r − 1500)/173.7178`, `φ = RD/173.7178`.

For one rating period with opponents `j`:

```
g(φ)  = 1 / sqrt(1 + 3φ²/π²)
E_j   = 1 / (1 + exp(−g(φ_j)(μ − μ_j)))
v     = 1 / Σ g(φ_j)² E_j (1 − E_j)           -- estimated variance
Δ     = v × Σ g(φ_j)(s_j − E_j)               -- estimated improvement
σ'    = solve f(x) = 0 by the Illinois method, x = ln(σ'²)
        f(x) = eˣ(Δ² − φ² − v − eˣ) / (2(φ² + v + eˣ)²) − (x − ln σ²)/τ²
φ*    = sqrt(φ² + σ'²)
φ'    = 1 / sqrt(1/φ*² + 1/v)
μ'    = μ + φ'² Σ g(φ_j)(s_j − E_j)
No games this period: φ' = sqrt(φ² + σ²)  (RD grows, rating unchanged)
```

What that buys you:
- **Uncertain opponents count less** (`g(φ_j)` shrinks the effect of beating a player with high RD). Beating a fresh account means little.
- **Your own uncertainty sets your speed** (`φ'²` multiplies the update). New players and returners move fast, settled players move slowly. That's placement and return-from-break handled by one rule.
- **Volatility** spots players whose results are erratic (a smurf climbing, a shared account) and keeps them fast-moving.

### Rating periods on Roblox

The paper batches games into periods. Ranked games on Roblox come one at a time. Two workable options:

| Option | How | Trade-off |
|---|---|---|
| **One game = one period** (what most game implementations do) | Call the update after every match with one result | Slightly off-spec; RD drops faster than the paper intends. Fine in practice with τ around 0.5 (Rule of thumb) |
| **Daily period + live estimate** | Store results, run the true update once a day (Open Cloud job or the first server after midnight UTC). Show a provisional `r` meanwhile | On-spec, but complex. The daily job must be idempotent |

For idle time, apply `φ' = sqrt(φ² + σ²)` once per **idle period** (for example per idle week) when the player next queues, capped at 350. That's built-in "rust": a returner moves fast again for a few games. Visible-rank decay is a separate design choice, see [[Seasons Tiers and Leaderboards]].

## TrueSkill and OpenSkill (teams)

Both model each player as a normal distribution `N(μ, σ²)`. A team's performance is the sum of its players' performances. After a match, every player's μ moves by how surprising the result was, and every σ shrinks. Key ideas to copy even if you don't use the library:

- **Conservative skill** `μ − kσ` (TrueSkill's leaderboard value uses k = 3, the default `μ/σ` ratio). It starts at 0 and climbs as σ shrinks: a built-in placement.
- **Partial play**: a player who joined late or left early gets a weight below 1 (TrueSkill and OpenSkill both support weights; Docs).
- **β** is the skill gap that gives about a 76% win chance (trueskill.org). Use it to read your own game: if top players beat mid players far more often than the model predicts, your game has a high skill ceiling and β should be larger relative to σ.
- **OpenSkill in Luau** exists: the open-source MatchmakingService module on the DevForum (steven4547466) ships an OpenSkill implementation for skill-based queues (GitHub README). Read and test it before trusting it.

### Glicko-2 for 2v2 and 3v3 without a team library (rule of thumb)

**Composite opponent**: treat the enemy team as one opponent whose rating is the team's mean rating and whose RD is the root-mean-square of their RDs. Update each player against that composite with the team's result. It is simple and roughly right. It ignores individual contribution, which is honest for a game where kills are shared.

## Hidden MMR vs visible rank

| | Hidden MMR | Visible rank |
|---|---|---|
| What | The rating maths (Glicko-2 r and RD) | Tier + points (e.g. "Gold II, 63 RP") |
| Used for | Matchmaking, fairness | Motivation, rewards, bragging |
| Moves | By the formula | By points per game, nudged towards MMR |
| Resets | Rarely (soft reset of RD at most) | Every season |

Riot's Valorant explanation: when your rank sits below your MMR, wins pay more and losses cost less until the two converge, and vice versa (Ask VALORANT, Riot). Copy this: **points per game = base ± convergence term** (for example `base 20 + clamp((MMR − rankMMR)/25, −8, 8)`, Rule of thumb). It lets you keep friendly, predictable visible gains while matchmaking stays accurate.

**Never show the hidden number** and the visible one side by side, or players optimise for whichever is easier to game.

## Implementation (Luau, ran in Lune)

Pure maths, no Roblox APIs, so it runs in Studio and in Lune. Place it at `ReplicatedStorage/Shared/Rating.luau` or server-only if you don't want clients to see it.

```lua
--!strict
-- Rating.luau: pure Elo and Glicko-2 maths. No Roblox APIs, so it runs in Lune and in Studio.
-- MEASURED: reproduces Glickman's worked example in Lune 0.10.5 (see tests below).

local Rating = {}

------------------------------------------------------------------ Elo

function Rating.eloExpected(ra: number, rb: number): number
	return 1 / (1 + 10 ^ ((rb - ra) / 400))
end

-- score: 1 win, 0.5 draw, 0 loss. Returns A's new rating.
function Rating.eloUpdate(ra: number, rb: number, score: number, k: number): number
	return ra + k * (score - Rating.eloExpected(ra, rb))
end

-- Typical K schedule: large while provisional, smaller once settled.
function Rating.eloK(gamesPlayed: number, rating: number): number
	if gamesPlayed < 20 then
		return 40
	elseif rating >= 2400 then
		return 10
	end
	return 20
end

------------------------------------------------------------------ Glicko-2

export type Glicko = { rating: number, rd: number, vol: number }
export type GameResult = { opp: Glicko, score: number } -- score 1 / 0.5 / 0

local SCALE = 173.7178
local EPS = 0.000001

Rating.DEFAULT = table.freeze({ rating = 1500, rd = 350, vol = 0.06 })

local function g(phi: number): number
	return 1 / math.sqrt(1 + 3 * phi * phi / (math.pi * math.pi))
end

local function expected(mu: number, muJ: number, phiJ: number): number
	return 1 / (1 + math.exp(-g(phiJ) * (mu - muJ)))
end

-- Win probability for display or matchmaking (uses both players' RD).
function Rating.glickoWinChance(a: Glicko, b: Glicko): number
	local muA, muB = (a.rating - 1500) / SCALE, (b.rating - 1500) / SCALE
	local phi = math.sqrt((a.rd / SCALE) ^ 2 + (b.rd / SCALE) ^ 2)
	return expected(muA, muB, phi)
end

-- One rating period. games may be empty (inactive player: RD grows).
-- tau: system constant, 0.3..1.2 (smaller = volatility changes slowly).
function Rating.glickoUpdate(p: Glicko, games: { GameResult }, tau: number, maxRd: number?): Glicko
	local mu = (p.rating - 1500) / SCALE
	local phi = p.rd / SCALE
	local sigma = p.vol
	local cap = (maxRd or 350) / SCALE

	if #games == 0 then
		local newPhi = math.min(math.sqrt(phi * phi + sigma * sigma), cap)
		return { rating = p.rating, rd = newPhi * SCALE, vol = sigma }
	end

	-- Steps 3-4: estimated variance v and improvement delta.
	local vInv = 0
	local sum = 0
	for _, game in games do
		local muJ = (game.opp.rating - 1500) / SCALE
		local phiJ = game.opp.rd / SCALE
		local gj = g(phiJ)
		local e = expected(mu, muJ, phiJ)
		vInv += gj * gj * e * (1 - e)
		sum += gj * (game.score - e)
	end
	local v = 1 / vInv
	local delta = v * sum

	-- Step 5: new volatility (Illinois algorithm).
	local a = math.log(sigma * sigma)
	local function f(x: number): number
		local ex = math.exp(x)
		local num = ex * (delta * delta - phi * phi - v - ex)
		local den = 2 * (phi * phi + v + ex) ^ 2
		return num / den - (x - a) / (tau * tau)
	end
	local A = a
	local B: number
	if delta * delta > phi * phi + v then
		B = math.log(delta * delta - phi * phi - v)
	else
		local k = 1
		while f(a - k * tau) < 0 do
			k += 1
		end
		B = a - k * tau
	end
	local fA, fB = f(A), f(B)
	local guard = 0
	while math.abs(B - A) > EPS and guard < 100 do
		guard += 1
		local C = A + (A - B) * fA / (fB - fA)
		local fC = f(C)
		if fC * fB <= 0 then
			A, fA = B, fB
		else
			fA /= 2
		end
		B, fB = C, fC
	end
	local newSigma = math.exp(A / 2)

	-- Steps 6-7: new RD and rating.
	local phiStar = math.sqrt(phi * phi + newSigma * newSigma)
	local newPhi = 1 / math.sqrt(1 / (phiStar * phiStar) + 1 / v)
	local newMu = mu + newPhi * newPhi * sum
	return {
		rating = newMu * SCALE + 1500,
		rd = math.min(newPhi, cap) * SCALE,
		vol = newSigma,
	}
end

-- Conservative value for leaderboards and rank tiers: punishes uncertainty.
function Rating.displayRating(p: Glicko): number
	return p.rating - 2 * p.rd
end

return Rating
```

### What was tested (Lune 0.10.5, 2026-11-05)

| Check | Result |
|---|---|
| Glickman's example: 1500/200/0.06, τ 0.5; beats 1400/30, loses to 1550/100 and 1700/300 | **1464.05 / 151.52 / 0.05999** (paper: 1464.06 / 151.52 / 0.05999; the paper rounds intermediate values) |
| Idle period: rating unchanged, RD = 173.7178 × sqrt(φ² + σ²) | Pass; RD 200 → 200.27 |
| RD cap at 350 | Pass |
| Two new players, one game: equal and opposite moves | Pass; winner 1500 → **1662.3** (RD 290) |
| Elo: equal → 0.5; +400 → 10/11; K 32 win at equal → +16; zero-sum with equal K | Pass |

The new-vs-new number is worth knowing: **one early win moves a fresh player ~160 points**. That's the placement speed. If it feels too swingy, start RD at 250–300 instead of 350, or clamp the first-game change.

### Using it (untested sketch)

```lua
-- On the match server, after a 1v1 ends (both profiles loaded):
local tau = 0.5
local a, b = profileA.Data.Ranked1v1 :: Rating.Glicko, profileB.Data.Ranked1v1 :: Rating.Glicko
local newA = Rating.glickoUpdate(a, { { opp = b, score = 1 } }, tau)
local newB = Rating.glickoUpdate(b, { { opp = a, score = 0 } }, tau)
-- Apply through the idempotent result path in [[Cross-Server Matchmaking on Roblox]].
```

Always compute **both** updates from the **pre-match** values (`a` and `b` above). Updating A first and then feeding the new A into B's update is a classic bug.

## Common mistakes

- **One K (or one rating) for every mode.** 1v1 skill and 3v3 skill differ. Separate ratings per queue.
- **Updating sequentially** (new A used for B's update). Compute both from pre-match values.
- **Showing raw `r` on the leaderboard.** A 3–0 new account tops it. Use `r − 2RD` (or `μ − 3σ`).
- **Rating stored as a client-visible attribute and trusted back** from a remote. The server reads its own profile.
- **Elo with no provisional phase.** New players need 20+ games to reach their level and stomp or get stomped meanwhile.
- **Inflating the pool** with win bonuses, streak bonuses or "losses don't count" on the MMR itself. Put generosity in the *visible* rank points, never in the MMR (Type Soul's May 2026 change to how wins and losses affect Elo is a visible-points decision, see [[Ranked in Roblox Combat Games]]).
- **Using the TrueSkill name in a commercial Roblox game.** Use OpenSkill or Glicko-2.
- **Exposing per-match MMR change** in the UI. Players reverse-engineer it and dodge or snipe. Show visible points only.

## Checklist

- [ ] One rating per ranked queue (1v1, 2v2, 3v3).
- [ ] Glicko-2 for 1v1 (τ ≈ 0.5); OpenSkill or composite-opponent Glicko-2 for teams.
- [ ] Both updates computed from pre-match values.
- [ ] RD grows during inactivity (capped at 350).
- [ ] Leaderboards and tiers use the conservative value.
- [ ] Hidden MMR and visible rank points are separate; rank converges towards MMR.
- [ ] Rating module tested in Lune against the paper example before shipping changes.
- [ ] Pool average and rating distribution logged per season.

## Related

[[Cross-Server Matchmaking on Roblox]] · [[Ranked Integrity - Smurfs Leavers Boosting]] · [[Seasons Tiers and Leaderboards]] · [[Ranked in Roblox Combat Games]] · [[Power Budget and Kit Balancing]] · [[Combat Systems MOC]]

## Sources

- Mark Glickman, "Example of the Glicko-2 system" (the paper with the algorithm, constants and worked example): http://www.glicko.net/glicko/glicko2.pdf. The PDF couldn't be text-extracted this pass, so the formulas were checked by reproducing its worked example in Lune.
- TrueSkill Python package docs (defaults, team and partial-play support, brand restriction): https://trueskill.org/
- OpenSkill docs and README (Weng-Lin models, MIT licence, defaults, claims): https://openskill.me/en/stable/ · https://github.com/vivekjoshy/openskill.py · Weng and Lin, "A Bayesian Approximation Method for Online Ranking", JMLR 12 (2011)
- Riot, "Ask VALORANT – Rank Rating Edition" (MMR vs rank, convergence): https://playvalorant.com/en-us/news/dev/ask-valorant-rank-rating-edition/
- steven4547466, MatchmakingService (open-source Roblox module with OpenSkill in Luau): https://github.com/steven4547466/MatchmakingService · DevForum thread: https://devforum.roblox.com/t/v203-matchmakingservice/1483736
- LihFolk Vault V2: Matchmaking Queues with MemoryStore (party rating rule, skill windows)

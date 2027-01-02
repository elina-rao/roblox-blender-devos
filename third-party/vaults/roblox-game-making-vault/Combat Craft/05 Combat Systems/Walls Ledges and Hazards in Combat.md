---
tags: [combat, level-design, wall-splat, wall-combo, ledge, climb, ring-out, hazard, kill-floor, collectionservice, server-authority, luau, roblox]
source_confidence: medium-low (fighting-game wall and floor rules from the Tekken Fandom wiki and Dustloop's GGST page; For Honor, Mordhau, Soulcalibur and Deepwoken from their Fandom wikis via api.php on 2026-11-05; Smash criteria from SmashWiki; Roblox API checked against the creator docs; tagging scheme and Luau are this vault's design, untested)
updated: 2026-11-05
---
# Walls Ledges and Hazards in Combat

> [!tldr]
> - **Every surface needs a combat role**, stored as data: `SplatWall` (counts for wall splats), `NoSplat` (thin decor such as fences and glass), `Breakable` ([[Destructible Environments Architecture]]), `Climbable`, `NoParkour` (boundaries), `Hazard` and `RingOut` volumes. If the map doesn't say, the hit pipeline has to guess, and players see random splats off lamp posts.
> - **Walls are a limited extender.** Allow one wall splat per combo and disable climb and wall-jump during wall stun. Fighting games add a reset on top. Tekken 8 allows one Wall Bound per combo and none after a floor break. Guilty Gear Strive's wall **breaks** after enough corner damage and puts both players mid-screen.
> - **Ring-outs and lethal hazards suit casual and team modes, not ranked 1v1.** For Honor's duel and brawl hazards turned into camping by ledges, and its dedicated arenas (The Ring, The Pit) have no hazards at all. Soulcalibur ring-outs end the round. Smash players ban walk-offs and random or strong hazards.
> - **Hazards must be telegraphed, consistent and reached only by committed moves.** Mordhau's Camp warns of trebuchet barrages with a war-horn. Our rule: only throws and heavy enders push into hazards, and a hazard deals damage plus posture, never a straight kill in ranked.
> - **The server decides falls, hazards and kill credit.** Use a fall line about 30 studs under the arena floor, not `FallenPartsDestroyHeight` (default -500, which means a long wait), and give the kill to the last attacker inside a short window.

Labels: **[Wiki]** · **[Docs]** · **[Ours]** (this vault's design) · **[Rule of thumb]**.

## 1. Surface roles

| Role | How to mark it | Who reads it | Notes |
|---|---|---|---|
| Splat wall | Tag `SplatWall` on the part or its model | Server wall prediction ([[Throw Feel and Wall Impacts]]) | Must be near-vertical (`math.abs(normal.Y) < 0.5`) and at least about 8 studs tall, or the victim flies over it |
| No splat | Tag `NoSplat` | Same Blockcast: skip and keep casting | Fences, glass, banners, thin poles, props under 4 studs |
| Breakable | Tag `Breakable` + `BreakId`, `BreakPower`, `RegenTime` | `DestructionService.tryBreak` | Hero walls only ([[Destructible Environments Architecture]]) |
| Climbable | Tag `Climbable` (or treat all non-`NoParkour` walls as climbable) | Client movement probes, server re-probe | Interior features only. Never on a boundary |
| No parkour | Attribute `NoParkour = true` | Movement probes ([[Slide Wall-run and Climb on Roblox]]) | All outer walls and invisible barriers |
| Hazard | Tag `Hazard` + `HazardKind`, `Damage`, `Posture`, `Interval` | Server hazard loop (section 6) | Fire, spikes, crushers, poison |
| Ring-out | A `RingOut` volume, or the fall line | Server hazard loop | Void edges, pits, water |

Store tags in the map file, and validate them at server start: count `SplatWall` parts, and warn about any `Climbable` part that is also `NoParkour`. That is the same idea as [[Validating Move Data at Startup]].

## 2. Walls: splats, combos and limits

What the games do:

| Game | Wall rule | Lesson |
|---|---|---|
| TSB | Wall combo: four M1s into a tree or trash can, then front dash **[Wiki]** | Props work as walls in an open map |
| Tekken | **Wall Break** (since Tekken 6) leaves the victim open after the wall shatters, and several can happen in one combo. Tekken 8 **Hard Wall Break** needs two hits or a Heat Smash. **Wall Bound** sends a splatted victim behind the attacker for extra combo, adds 5 damage, is limited to **one per combo** and is unavailable after a floor break. **Floor Break** drops both players a level and no longer adds damage since Tekken 7 **[Wiki]** | Walls are a once-per-combo resource with explicit exclusions |
| Guilty Gear Strive | The wall has **3,000** health, and hits deal about 300–700 wall damage (throws 1,000). Damage is capped at 50% until the victim is near the wall. At 3,000 the victim sticks and any hit breaks the wall: 50 damage, **both players reset mid-screen**, the attacker gets Positive Bonus, and the victim gets back 1/6 of Burst **[Dustloop]** | The corner is strong but **ends**. The reset plus the burst refund work as a comeback valve |
| For Honor | Wall splats come from throws into walls in normal maps; ledges and spikes are environmental kills ([[Maps in TSB JJS Deepwoken and For Honor]]) | Position is part of the duel |

Our rules **[Ours]**:
1. **One wall splat per combo**, keyed by the victim ([[Combo Scaling Resets and Air Combos]]). A second wall contact in the same combo is a plain stop: no stun, no bonus.
2. **Wall stun disables climb, wall-jump and air dash** for its duration. Otherwise the victim's best answer to wall pressure is to climb the wall.
3. **Corner relief.** After about 6 s of continuous pressure within 8 studs of a splat wall, the defender's next block or parry gives a short push-out (Strive-style reset, simpler). Tune or drop it after playtests.
4. **Knock-through only on hero walls** (`Breakable`). The knockback continues at reduced speed and counts as the one wall interaction ([[Destructible Environments Architecture]]).
5. **Splat walls are tall and flat.** Use 14 studs on arena boundaries ([[PvP Arena Design for Melee]]). Avoid bumpy rock faces: a lumpy normal makes the splat direction look random.

Extending the server prediction from [[Throw Feel and Wall Impacts]] to skip `NoSplat` surfaces (UNTESTED):

```lua
--!strict
-- Server. Cast along the knockback path; skip NoSplat decor and keep going.
local Workspace = game:GetService("Workspace")

local function findSplatWall(root: BasePart, flatDir: Vector3, distance: number, ignore: { Instance }): RaycastResult?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local skip = table.clone(ignore)
	local origin = root.CFrame
	local remaining = distance
	for _ = 1, 4 do -- at most 4 skipped decor pieces
		params.FilterDescendantsInstances = skip
		local hit = Workspace:Blockcast(origin, Vector3.new(2, 4, 1), flatDir * remaining, params)
		if not hit then
			return nil
		end
		local inst = hit.Instance
		local tagged = inst:HasTag("SplatWall") or (inst.Parent ~= nil and inst.Parent:HasTag("SplatWall"))
		if tagged and math.abs(hit.Normal.Y) < 0.5 then
			return hit
		end
		if not inst:HasTag("NoSplat") then
			return nil -- solid but not a splat surface: plain stop, no bonus
		end
		table.insert(skip, inst)
		origin = origin + flatDir * hit.Distance
		remaining -= hit.Distance
		if remaining <= 0 then
			return nil
		end
	end
	return nil
end
```

`Blockcast` misses parts that the box starts inside **[Docs]**, so advance the origin only to the hit distance and exclude the skipped part rather than stepping past it.

## 3. Ledges, rooftops and climbing

| Height above the floor | What it is in our verb set | Combat use |
|---|---|---|
| Under 2 studs | Step | Nothing |
| 3–5 studs | Awkward block | **Avoid in fight zones**: blocks dashes and knockback without being a feature |
| 7–9 studs | One climb (climb height 9) or a jump to a ledge hold | Drop attacks, short escape. Mirror it |
| 12–20 studs | Wall-jump chain (cap 2) | Escape and projectile perch. Needs an anti-run answer ([[Combat Movement Tech]]) |
| Over 20 studs | Out of the fight | Open world only |

- **A ledge is also an edge.** Anything players can stand on above 7 studs either has a lip (at least 1.5 studs, which stops a skidding body without blocking the view) or is a deliberate ring-out.
- **Drop attacks need a landing rule.** An attack from a ledge should land in normal recovery, not gain free frame advantage from height.
- **Climb resets are confirmed on the server.** Wall-jump counts reset on a server-confirmed landing, so ledges cannot be used to farm resets ([[Slide Wall-run and Climb on Roblox]]).
- **Deepwoken Chime's Echoes of Bloodshed** is called the worst Chime map because players fall out during matches **[Wiki]**. Edges that eat players by accident make a ranked arena feel broken.

## 4. Ring-outs

| Choice | Feels like | Use |
|---|---|---|
| **No ring-out** (walls everywhere) | Pure combat skill | Ranked duels and team ranked |
| **Ring-out = round loss** | Soulcalibur: a ringed-out player loses all remaining HP and the round **[Wiki]** | Event and party modes; a clear win condition |
| **Ring-out = damage + reset** | Fall, take a chunk of damage (for example 20% max HP), respawn on the last safe ground with 1 s of protection | Casual open servers. Mistakes cost without ending the match |
| **Ring-out = kill credit to the pusher** | Battlegrounds-style; the last attacker within 6 s gets the kill | Any mode with ring-outs |

Smash communities ban stages for **permanent walk-off blast lines** (they make camping at the edge too strong), **blast lines too close**, **caves of life** (spots where players survive far too long) and **random layouts or hazards** **[SmashWiki]**. These are useful filters for our own ring-out arenas: no permanent walk-off edges on all sides, no spot where a body can't be pushed out, and nothing random.

**Fall line, not the engine kill height.** `Workspace.FallenPartsDestroyHeight` destroys parts that fall below it (default -500) **[Docs]**. Waiting for a body to fall 500 studs delays the ring-out by several seconds. Instead, the server treats a root more than about 30 studs below the arena floor (or inside a `RingOut` volume) as rung out, at once.

## 5. Hazards

What happened in the reference games:

| Game | Hazard | What happened |
|---|---|---|
| For Honor (duel and brawl on normal maps) | Ledges, spikes, fire, crushers, molten metal **[Wiki]** | In the beta, players camped near hazards for whole matches to throw opponents off, and 2v2 teams stun-locked one player into them. The writer argued that it bypassed the core fighting system **[Inverse]**. Dedicated arenas (The Ring, The Pit) are described as having no traps or hazards, for a fair 1v1 **[Wiki]** |
| Mordhau | Camp: trebuchet barrages that ignite the ground, warned by a war-horn. Arena: two spiked pillars, entrances blocked to force quick combat **[Wiki]** | Hazards as a telegraphed, map-wide event, or small fixed pillars |
| JJS | A subway control panel calls a speeding train that heavily damages everyone on the rails **[Wiki]** | Player-triggered hazard: fun chaos in a casual server |
| Deepwoken Chime | 2v2 Unearthed Colosseum is built above spikes along its sides **[Wiki]** | Hazards appear in team arenas, not 1v1 |

Hazard rules **[Ours]**:
- **Telegraph it.** A sound and a visual a second or more ahead for timed hazards. Fixed hazards get a distinct, non-element colour and stay readable with shadows off ([[Lighting for Combat Readability]]).
- **Only committed moves push into hazards**: throws and heavy enders, which the victim could have teched, blocked or escaped ([[Grab Escapes Techs and Edge Cases]]). Light hits and chip knockback never do.
- **Damage plus posture, not a kill**, in ranked. In casual modes a hazard can kill, but credit goes to the pusher.
- **Not random.** Timed hazards run on a fixed, visible cycle.
- **No hazard next to a spawn**, and none in the anti-stall ring's final circle.
- **Respect friendly-fire rules** for player-triggered hazards ([[Friendly Fire and AoE Rules]]).

## 6. Server hazard and ring-out loop (UNTESTED sketch)

```lua
--!strict
-- ServerScriptService/Arena/HazardService.luau  (UNTESTED sketch)
-- Ticks at 10 Hz. Applies Hazard damage and detects ring-outs. Damage and credit go through
-- injected callbacks so the combat pipeline stays the single place that changes HP.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

export type Deps = {
	floorY: number,                              -- arena floor height
	fallDepth: number,                           -- e.g. 30 studs below the floor
	isAlive: (Player) -> boolean,
	applyEnvironment: (victim: Player, kind: string, damage: number, posture: number, credit: Player?) -> (),
	ringOut: (victim: Player, credit: Player?) -> (),
	lastAttacker: (victim: Player, window: number) -> Player?, -- from combat tagging
}

local TICK = 0.1
local CREDIT_WINDOW = 6

local HazardService = {}

function HazardService.start(deps: Deps): RBXScriptConnection
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Include
	local nextHit: { [Player]: { [BasePart]: number } } = {}
	local accum = 0

	local function refreshFilter()
		local list: { Instance } = {}
		for _, inst in CollectionService:GetTagged("Hazard") do
			table.insert(list, inst)
		end
		for _, inst in CollectionService:GetTagged("RingOut") do
			table.insert(list, inst)
		end
		overlap.FilterDescendantsInstances = list
	end
	refreshFilter()
	CollectionService:GetInstanceAddedSignal("Hazard"):Connect(refreshFilter)
	CollectionService:GetInstanceRemovedSignal("Hazard"):Connect(refreshFilter)

	Players.PlayerRemoving:Connect(function(p)
		nextHit[p] = nil
	end)

	return RunService.Heartbeat:Connect(function(dt)
		accum += dt
		if accum < TICK then
			return
		end
		accum = 0
		local now = Workspace:GetServerTimeNow()
		for _, player in Players:GetPlayers() do
			local char = player.Character
			local root = char and char:FindFirstChild("HumanoidRootPart")
			if not (root and root:IsA("BasePart") and deps.isAlive(player)) then
				continue
			end
			local credit = deps.lastAttacker(player, CREDIT_WINDOW)

			if root.Position.Y < deps.floorY - deps.fallDepth then
				deps.ringOut(player, credit)
				continue
			end

			local touching = Workspace:GetPartBoundsInBox(root.CFrame, Vector3.new(2, 5, 1), overlap)
			local timers = nextHit[player] or {}
			nextHit[player] = timers
			for _, part in touching do
				if part:HasTag("RingOut") then
					deps.ringOut(player, credit)
					break
				end
				local due = timers[part] or 0
				if now >= due then
					local kind = part:GetAttribute("HazardKind") :: string? or "Generic"
					local damage = part:GetAttribute("Damage") :: number? or 5
					local posture = part:GetAttribute("Posture") :: number? or 0
					local interval = part:GetAttribute("Interval") :: number? or 0.5
					timers[part] = now + interval
					deps.applyEnvironment(player, kind, damage, posture, credit)
				end
			end
		end
	end)
end

return HazardService
```

Notes:
- The box is about the R6 body (2 × 5 × 1). Hazard volumes should be simple parts with `CanCollide = false` and `CanQuery = true`, so they register in the overlap and are walkable. Tag them on the part itself: `GetPartBoundsInBox` returns parts, and the `HasTag` check reads the part.
- Ring-out runs before hazards, so a body that falls through fire into the void counts once.
- `lastAttacker` comes from [[Combat Tagging and Combat Logging]]. Environmental kills also count as combat for logging rules.
- The loop is cheap: 20 players × 10 Hz = 200 small queries per second, filtered to a handful of hazard parts.

## Common mistakes
- No surface data, so the wall cast splats victims off fences, lamp posts and banners.
- Unlimited wall splats, or wall-jump allowed during wall stun.
- Lethal ledges and spikes in ranked 1v1: matches become fights to the nearest edge (For Honor's beta).
- Random or untelegraphed hazards, or hazards next to spawns.
- Relying on `FallenPartsDestroyHeight` for ring-outs: a several-second fall before the round ends.
- Ring-out kills with no credit, so pushing someone off a roof does not count and players feel robbed.
- Climbable boundary walls, so players leave the arena ([[Slide Wall-run and Climb on Roblox]]).
- 3–5 stud blocks in fight zones that stop dashes and knockback for no reason.

## Checklist
- [ ] Every combat-relevant surface tagged; startup validation counts and checks tags.
- [ ] Wall cast skips `NoSplat`, requires `SplatWall`, and checks the normal.
- [ ] One splat per combo; climb and wall-jump off during wall stun; corner relief decided.
- [ ] Ledges above 7 studs have lips or are deliberate ring-outs.
- [ ] Ring-out policy chosen per mode; fall line and `RingOut` volumes on the server.
- [ ] Hazards telegraphed, fixed-cycle, pushed into only by committed moves, absent from ranked 1v1.
- [ ] Kill credit window wired to combat tagging.

## Sources
- [Tekken Wiki: Wall Break](https://tekken.fandom.com/wiki/Wall_Break) · [Wall Bound](https://tekken.fandom.com/wiki/Wall_Bound) · [Floor Break](https://tekken.fandom.com/wiki/Floor_Break) · [Strategic Space](https://tekken.fandom.com/wiki/Strategic_Space) (via api.php, 2026-11-05)
- [Dustloop: GGST Damage, The Wall](https://www.dustloop.com/w/GGST/Damage) (3,000 wall health, 50% cap away from the wall, wall break reset and Positive Bonus; via the wiki API)
- [Soulcalibur Wiki: Ring Out](https://soulcalibur.fandom.com/wiki/Ring_Out)
- [For Honor Wiki: The Ring](https://forhonor.fandom.com/wiki/The_Ring) · [The Pit](https://forhonor.fandom.com/wiki/The_Pit) · [Forge](https://forhonor.fandom.com/wiki/Forge) · [Duel](https://forhonor.fandom.com/wiki/Duel)
- [Inverse: For Honor closed beta environment hazards](https://www.inverse.com/article/27133-for-honor-closed-beta-environment-hazards)
- [Mordhau Wiki: Camp](https://mordhau.fandom.com/wiki/Camp) · [Arena](https://mordhau.fandom.com/wiki/Arena)
- [JJS Wiki: Map](https://jujutsu-shenanigans.fandom.com/wiki/Map) (subway train) · [Deepwoken Wiki: The Unearthed Colosseum](https://deepwoken.fandom.com/wiki/The_Unearthed_Colosseum) · [Echoes of Bloodshed](https://deepwoken.fandom.com/wiki/Echoes_of_Bloodshed) · [TSB Wiki: Wall Combo](https://strongest-battlegrounds-roblox.fandom.com/wiki/Wall_Combo)
- [SmashWiki: Stage legality](https://www.ssbwiki.com/Stage_legality) (walk-offs, caves of life, hazards, randomness, size)
- [Roblox docs: WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot) (Blockcast, GetPartBoundsInBox) · [Workspace.FallenPartsDestroyHeight](https://create.roblox.com/docs/reference/engine/classes/Workspace#FallenPartsDestroyHeight) · [CollectionService](https://create.roblox.com/docs/reference/engine/classes/CollectionService)
- LihFolk Vault V2: Combat Arena and Encounter Layout (edges, lips, fall catch, seals)

Related: [[Combat Systems MOC]] · [[PvP Arena Design for Melee]] · [[Ground Slams Bounces and OTG]] · [[Stun Hitstun and Knockback]] · [[Detecting Clients That Ignore Knockback]]

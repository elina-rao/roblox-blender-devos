---
tags: [combat-animation, hit-reaction, directional, flinch, stagger, r6, luau, selection]
source_confidence: medium (selection maths is standard vector algebra; priority rules from Roblox docs; clip counts are rule of thumb informed by Sakurai and genre practice; selector code untested)
updated: 2026-11-05
---
# Directional Hit Reactions on R6

> [!tldr]
> - Choose a reaction on **two axes**: **direction** (Front, Back, Left, Right, from where the hit came) and **strength** (Light, Medium, Heavy, Launch). Strength matters more than direction. Sakurai's rule is that a damage pose must differ clearly from the standby pose and grow with the size of the attack, so a player can read "hit, and how hard" from across the screen.
> - **Direction maths:** flatten the vector from victim to attacker, then dot it with the victim root's `LookVector` and `RightVector`. Whichever absolute value is larger picks the axis and its sign picks the side. That gives four 90° quadrants centred on front, back, left and right.
> - **A working PvP set is 12 to 20 clips.** Light gets 4 directions × 2 variants, Medium gets 4, Heavy gets Front and Back, Launch gets Front and Back, plus block-hit and air-hit. A minimum viable set is 5 or 6 clips. Smash gives every fighter at least 12 hit animations in light, moderate and heavy tiers (Gameranx, on Sakurai's video).
> - **Roblox has no additive track mode.** Tracks resolve per joint by priority and blend by weight. You get "additive-looking" reactions from **partial-body clips** (light flinches that key only the RootJoint, Neck and arms) or from a **procedural layer** on `Motor6D.Transform` ([[Procedural Flinch Layer]]). Heavy, Launch and knockdown reactions are always full body.
> - **Snap in, never fade in.** Use a fade of 0 to 0.03 s, then hold the impact pose under hit-stop. A lower tier never interrupts a higher one ([[Hit Reactions and Stun]] skip rules).

## 1. The two axes

| Tier | Gameplay meaning | Clip length (60 fps) | Directions | Body coverage | Priority |
|---|---|---|---|---|---|
| Light | M1 hit, chip | 12 to 24 f | Front, Back, Left, Right | Partial (RootJoint, Neck, arms) or full | Action2 |
| Medium | Chain ender, counter-hit | 24 to 36 f | Front, Back, Left, Right | Full | Action2 |
| Heavy | Critical, guard break, stagger | 36 to 60 f | Front, Back (sides fold in) | Full | Action3 |
| Launch | Knock-up or knockback into air or ragdoll | 6 to 15 f snap, then air loop or ragdoll | Front, Back | Full | Action3 |
| Block hit | Hit on guard | 8 to 15 f | Front only (guard faces the attacker) | Arms and RootJoint | Action2 |
| Air hit | Juggle re-hit | 12 to 18 f | Front, Back | Full | Action3 |

The lengths match the ladder in [[Hit Reactions and Stun]]. Stun duration is gameplay and lives in [[Stun Hitstun and Knockback]]. A clip shorter than the stun ends on the stun pose, and the stun loop takes over.

**Why heavy tiers drop the side directions:** a big hit is mostly about distance travelled and the body bending around the impact, and the camera mostly sees it from behind the attacker. Side heavies add 2 clips per tier for little readability gain. Fold Left and Right into the nearer of Front or Back.

### Name by origin, write it down
Name clips by **where the hit came from**: `Light_FromLeft_1`. Hit from the left, the head snaps to the right. The LihFolk note "Procedural Death Knockdown and Hit Reactions" and [[Hit Reactions and Stun]] both flag the mixed convention ("left" meaning the recoil in one clip and the origin in another) as the most common directional bug.

## 2. How many clips (rule of thumb)

| Set | Clips | Contents | Use |
|---|---|---|---|
| Minimum viable | 5 or 6 | Light FromLeft, Light FromRight, Heavy Front, Heavy Back, Launch, (block hit) | Prototype, NPC mobs |
| PvP standard | 12 to 16 | Light 4 dir × 2 variants, Medium Front and Back, Heavy Front and Back, Launch Front and Back, block hit, air hit | Player characters |
| Full | 20 to 30 | Standard plus Medium sides, Light variant 3, crouch or low hits, crumple, wall-hit pose, finisher-only reactions | A signature character, bosses |

- Sakurai's numbers for Smash: Captain Falcon has 9 damage poses for different hit parameters, and every fighter has at least 12 hit animations split into light, moderate and heavy, plus knockback variants. Smash can't share reactions across bodies because body types and held items differ. On R6 every player has the same six joints, so **one reaction set serves every player**. That is R6's biggest saving. Weapon-holding arms are the exception: if a weapon is welded to the Right Arm, check that flinches don't swing it through the torso ([[Weapon Rigging on R6]]).
- A commercial combat-animation guide (MoCap Online) estimates 20 to 40 reaction clips before variants for a 3D action game with full directional coverage. That is the upper end, not the Roblox starting point.
- Fighting games split by **height** as well as strength (high, low, crouching, air). The SFV glossary sorts attacks by height (high, low, overhead), and reactions follow the same split. In a Roblox PvP game without crouching, height collapses to **ground versus air**.

## 3. Variants and repetition

- **Two variants per Light direction** is enough. PvP M1 chains already alternate sides, so the chain pattern gives variety for free ([[M1 Combo Chains]]).
- **Never repeat the same variant twice in a row:** pick randomly among the others. Pure random repeats about half the time with two clips.
- **Variants share the impact frame family:** same frame-0 extreme, same length, different settle (one stumbles a half step, one shakes the head). Gameplay timing must not depend on which variant played.
- **Procedural noise is the cheapest variant.** A small spring kick on the Neck and RootJoint over the clip makes every hit slightly different ([[Procedural Flinch Layer]]).

## 4. Direction maths

```
offset = attacker.Position - victimRoot.Position, flattened (Y = 0), normalised
f = offset · victimLook   (+1 = attacker in front, -1 = behind)
r = offset · victimRight  (+1 = attacker on the victim's right)
|f| >= |r|  → Front if f >= 0 else Back
otherwise   → FromRight if r >= 0 else FromLeft
```

Notes:
- **Flatten both vectors.** Height differences (attacker in the air) otherwise shrink both dots, and the result can flip on small jumps.
- **Use the right origin.** For melee, use the attacker root. For projectiles, use the projectile's position minus its velocity (where it came from), not the shooter, who may have moved. For a slash with a strong side-to-side arc, the swing direction can beat position: a right-to-left slash from the front should snap the head left. Put a `sideOverride` field in the move data.
- **Dot product sign alone is ambiguous.** A single LookVector dot can't tell left from right. A DevForum dash thread makes the same point and adds the RightVector dot. The "which side of the enemy am I" thread reaches the same answer two ways: dot products, or converting the attacker position into the victim's object space and taking the dominant axis.
- **Degenerate cases:** attacker on top of the victim (offset length near 0) → default Front. Victim lying down (look vector near vertical) → don't pick a standing reaction at all; that state belongs to knockdown rules ([[Knockdown Get-up and Wake-up Options]]).

## 5. Who decides, who plays

- The **server** already validates the hit ([[Server Validation and Lag Compensation]]). It computes tier and direction with the same maths and sends a compact reaction (`tier`, `dir`, `variantSeed`) with the hit event. Clients never choose their own reaction tier.
- The **victim's owning client** plays the clip on its own Animator, which replicates to others, or every client plays it locally from the event (lower latency for onlookers). Pick one path per project; [[Stun Hitstun and Knockback]] has the hit-apply flow.
- Send a seed so every client picks the same variant. Otherwise onlookers see a different stumble from the victim.

## 6. Additive versus full body on Roblox

Engines like Unreal have true additive layers: a delta from a reference pose added on top of whatever plays. Practitioner posts describe layering a short hit pose over a running lower body with a mask, and a Game Developer article describes additive shakes on enemies whose attacks can't be cancelled.

The Roblox `AnimationTrack` API has no additive blend mode. What it has:

| Need | Roblox tool | Caveat |
|---|---|---|
| Flinch while legs keep running | Partial clip: key RootJoint (low amplitude), Neck, shoulders; leave hips unkeyed | The RootJoint tilts the whole body, legs included ([[Procedural Flinch Layer]] explains the counter-rotation) |
| Flinch over an uncancellable attack (hyperarmor) | Procedural layer on `Motor6D.Transform` after the Animator writes | Cosmetic only. Must be written every frame in `PreSimulation` |
| Interrupting reaction | Full-body clip at Action2 or Action3, attack track stopped | Standard PvP case: the hit cancels the victim's attack |
| Two reactions at once | Don't. Pick the higher tier | Same-priority tracks average into mush |

**Priority rule (Roblox docs):** Action4 overrides Action3, which overrides Action2, which overrides Action. Evaluation is per joint, so a partial Light flinch at Action2 shows only on the joints it keys and leaves the legs to the Action or Movement track below. Set `track.Priority` in code after loading ([[Animation Priorities Blending and Layering in Roblox]]).

## 7. Selector (strict Luau, UNTESTED)

```lua
--!strict
-- ReplicatedStorage/Combat/HitReactionSelector.luau
-- UNTESTED sketch. Picks and plays a directional reaction on one character.
-- Server sends tier + attacker position (or precomputed dir) + seed; client calls play().

local HitReactionSelector = {}

export type Dir = "Front" | "Back" | "FromLeft" | "FromRight"
export type Tier = "Light" | "Medium" | "Heavy" | "Launch"
export type IdTable = { [Tier]: { [Dir]: { string } } } -- animation ids; missing dirs fold

export type Reactor = {
	clips: { [Tier]: { [Dir]: { AnimationTrack } } },
	last: { [string]: number }, -- last variant index per "Tier_Dir"
	current: AnimationTrack?,
	currentRank: number,
}

local TIER_RANK: { [Tier]: number } = { Light = 1, Medium = 2, Heavy = 3, Launch = 4 }
local TIER_PRIORITY: { [Tier]: Enum.AnimationPriority } = {
	Light = Enum.AnimationPriority.Action2,
	Medium = Enum.AnimationPriority.Action2,
	Heavy = Enum.AnimationPriority.Action3,
	Launch = Enum.AnimationPriority.Action3,
}

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

-- Returns the 4-way direction plus the raw front dot (used for folding).
function HitReactionSelector.direction(victimRoot: BasePart, fromPos: Vector3): (Dir, number)
	local cf = victimRoot.CFrame
	local offset = flat(fromPos - cf.Position)
	local look = flat(cf.LookVector)
	local right = flat(cf.RightVector)
	if offset.Magnitude < 0.05 or look.Magnitude < 0.2 then
		return "Front", 1
	end
	offset = offset.Unit
	local f = offset:Dot(look.Unit)
	local r = offset:Dot(right.Unit)
	if math.abs(f) >= math.abs(r) then
		return (if f >= 0 then "Front" else "Back"), f
	end
	return (if r >= 0 then "FromRight" else "FromLeft"), f
end

function HitReactionSelector.new(animator: Animator, ids: IdTable): Reactor
	local clips = {} :: { [Tier]: { [Dir]: { AnimationTrack } } }
	for tier, byDir in ids do
		clips[tier] = {}
		for dir, list in byDir do
			local tracks = {}
			for _, id in list do
				local anim = Instance.new("Animation")
				anim.AnimationId = id
				local track = animator:LoadAnimation(anim)
				track.Priority = TIER_PRIORITY[tier] -- set in code, never trust the asset
				track.Looped = false
				table.insert(tracks, track)
			end
			clips[tier][dir] = tracks
		end
	end
	return { clips = clips, last = {}, current = nil, currentRank = 0 }
end

-- Heavy/Launch usually have only Front and Back: fold sides into the nearer one.
local function resolveDir(byDir: { [Dir]: { AnimationTrack } }, dir: Dir, f: number): Dir?
	if byDir[dir] and #byDir[dir] > 0 then return dir end
	local folded: Dir = if f >= 0 then "Front" else "Back"
	if byDir[folded] and #byDir[folded] > 0 then return folded end
	if byDir.Front and #byDir.Front > 0 then return "Front" end
	return nil
end

-- Deterministic variant pick that never repeats the previous one.
local function pickVariant(r: Reactor, key: string, n: number, seed: number): number
	if n <= 1 then return 1 end
	local rng = Random.new(seed)
	local prev = r.last[key]
	local i: number
	if prev == nil then
		i = rng:NextInteger(1, n)
	else
		i = rng:NextInteger(1, n - 1)
		if i >= prev then i += 1 end
	end
	r.last[key] = i
	return i
end

-- blockedByState: pass true while the state machine says Stun/Ragdoll/Knocked owns the body.
function HitReactionSelector.play(
	r: Reactor, tier: Tier, victimRoot: BasePart, fromPos: Vector3, seed: number, blockedByState: boolean
): (AnimationTrack?, Dir?)
	if blockedByState and TIER_RANK[tier] < TIER_RANK.Heavy then
		return nil, nil -- skip rule: light/medium flinches don't twitch a helpless body
	end
	local cur = r.current
	if cur and cur.IsPlaying and TIER_RANK[tier] < r.currentRank then
		return nil, nil -- a lower tier never interrupts a higher one
	end
	local byDir = r.clips[tier]
	if not byDir then return nil, nil end
	local rawDir, f = HitReactionSelector.direction(victimRoot, fromPos)
	local dir = resolveDir(byDir, rawDir, f)
	if not dir then return nil, nil end
	local list = byDir[dir]
	local track = list[pickVariant(r, tier .. "_" .. dir, #list, seed)]

	if cur and cur.IsPlaying then cur:Stop(0.03) end
	if track.IsPlaying then track:Stop(0) end -- restart cleanly on a re-hit (verify in Studio)
	track:Play(0, 1, 1) -- fade 0: the snap is the impact
	r.current = track
	r.currentRank = TIER_RANK[tier]
	return track, dir
end

return HitReactionSelector
```

Things to verify in Studio before trusting it: `Stop(0)` then `Play` in the same frame restarts from frame 0 on a re-hit; the folded direction reads correctly from the camera's usual angle; the variant seed gives the same pick on every client (each client's `last` table must see the same hit sequence, so late joiners can differ for one hit; that's harmless).

## Common mistakes

- Reaction strength that doesn't scale with the hit. A crit that plays the M1 flinch reads as a weak crit (Sakurai).
- Mixed naming (`HitLeft` meaning recoil direction in one clip, origin in another).
- Dotting only the LookVector, then guessing left or right.
- Not flattening the vectors: aerial attackers flip reactions between Front and Back.
- Fading into reactions (0.1 s default fade). The energy transfer disappears. A Game Developer article on hit effects gives the same rule: zero cross-fade into hit animations.
- Side heavies authored for every tier, while the core Light set has one variant per side.
- Variant choice made separately on each client, so onlookers and the victim see different stumbles.
- Light partial clips that key the hips, so a flinch freezes the legs mid-run.

## Checklist

- [ ] Tier table (Light, Medium, Heavy, Launch, block, air) with lengths and priorities in one module.
- [ ] Naming convention by origin written down and used in asset names.
- [ ] Direction maths flattens both vectors and handles the degenerate cases.
- [ ] Sides fold for Heavy and Launch.
- [ ] Two Light variants per direction, no immediate repeats, shared seed.
- [ ] Reactions snap in (fade 0 to 0.03 s) and respect the skip rules.
- [ ] Server decides tier and direction. Clients only play.

## Related
[[Combat Animation MOC]] · [[Hit Reactions and Stun]] · [[Procedural Flinch Layer]] · [[Knockdown Get-up and Wake-up Options]] · [[Death and Execution Animations]] · [[Animation Priorities Blending and Layering in Roblox]] · [[Hit-Stop and Impact Frames]] · [[Stun Hitstun and Knockback]]

## Sources
- Roblox Creator Docs, AnimationPriority enum (override order Action4 > Action3 > Action2 > Action > Movement > Idle > Core; read via creator-docs YAML, Nov 2026): https://create.roblox.com/docs/reference/engine/enums/AnimationPriority
- Roblox Creator Docs, AnimationTrack: https://create.roblox.com/docs/reference/engine/classes/AnimationTrack
- DevForum, "How to detect which side of the enemy I am" (dot products against LookVector and RightVector; object-space dominant axis): https://devforum.roblox.com/t/how-to-detect-which-side-of-the-enemy-i-am/2723715
- DevForum, "Trouble with a LinearVelocity dash system" (a LookVector dot alone can't pick a side): https://devforum.roblox.com/t/trouble-with-a-linearvelocity-dash-system/3677046
- DevForum, "The Ultimate Guide to Vector3:Cross() and Vector3:Dot()": https://devforum.roblox.com/t/the-ultimate-guide-to-vector3cross-and-vector3dot/953984
- Gameranx on Sakurai's damage-animation video (9 variants across light, moderate and heavy; at least 12 per fighter; body types prevent sharing): https://gameranx.com/updates/id/474375/article/masahiro-sakurai-reveals-insane-details-put-into-hit-animations-for-smash-bros/
- GoNintendo and Event Hubs on the same video (damage pose distinct from standby, reaction scales with attack size, readable from far away): https://gonintendo.com/contents/25030-masahiro-sakurai-latest-video-talks-about-damage-animation and https://eventhubs.com/news/2023/aug/30/ssbu-beat-look-cool-sakurai
- Game Developer, "The role of animations in hit effects" (zero cross-fade into hits, additive shakes on uncancellable enemies, state-specific hits): https://gamedeveloper.com/programming/the-role-of-animations-in-hit-effects
- Swearsoft devlog, "Direction based hit reaction" (8 directional hit poses on an upper-body masked layer): https://swearsoft.itch.io/jackmclantern/devlog/76709/direction-based-hit-reaction
- MoCap Online, combat animation guide (20 to 40 reaction clips before variants): https://mocaponline.com/blogs/mocap-news/combat-animation-game-dev-guide
- SFV glossary (attack heights): https://srk.shib.live/w/Street_Fighter_V/Glossary
- Game Anim blog, "Anatomy of a Hit Reaction" (Mike Jungbluth, Agents of Mayhem; teaser only, full talk not read): https://www.gameanim.com/2017/03/27/anatomy-hit-reaction/
- LihFolk Vault V2: "Procedural Death Knockdown and Hit Reactions" (hit-side function, naming bug, skip rules), "Hit Reactions Stagger and Hit-Stop", "Dot and Cross Products in Gameplay"

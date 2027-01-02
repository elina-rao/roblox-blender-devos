---
tags: [vfx, status-effects, r6, attachments, particles, highlight, beam, client, attributes, luau, roblox]
source_confidence: medium (API behaviour from the Roblox docs and the vault's fact-check; build rules from the LihFolk vault; the Luau applier is an untested sketch)
updated: 2026-11-05
---
# Persistent Body VFX on R6

> [!tldr]
> - Build each status as a **template folder** in `ReplicatedStorage.StatusVFX.<Id>` whose children are **Attachments named after R6 limbs** (`Torso`, `Head`, `Left Arm`, `Right Arm`, `Left Leg`, `Right Leg`, `HumanoidRootPart`). The client clones each Attachment onto the matching limb. Emitters, Beams and Trails ride the Attachment for free: no welds, no mass.
> - The **server only writes attributes** (`Statuses` = `"Burn:2,Chill:1"`, from [[Status Effects]]). Every client renders from them, so late joiners see the same state ([[Client-side VFX Replication Pattern]]).
> - **One Highlight per character**, created once and animated; the **highest-priority claimant wins** (freeze fill > hyperarmor rim > shield rim). Adding and removing Highlights causes rebuild spikes; disabled ones still use a slot **[Docs]**.
> - **Show at most 3 statuses on the body**, chosen by priority. The rest live on the UI icon row. Far characters show only hard CC.
> - Stacks change **emitter `Rate` at stack changes only**, never per frame (the docs warn that frequent emitter property changes are costly).
> - Onset and expiry bursts are emitters tagged with a `Burst` attribute and fired with `Emit`; the loop layers are plain enabled emitters.

Revised 2026-11-05: Shield rim changed from pale gold (255,230,150) to silver-white (235,240,255) in the table and the look data, because gold collided with the stun stars; found by [[Colour-blind Safe Combat]].
Revised 2026-11-05: element colours follow the audited tokens in [[Forge Elemental Variants]] §2. Burn particles are ember (255,95,20) with no red end, Shock arcs are periwinkle (150,160,255), Bleed stays (170,10,25) ([[Status Effect VFX Language]] §2.1). The element-aura Highlight row now names which elements may claim an outline: lightning, shadow and metal only.

Labels: **[Docs]** · **[Measured]** LihFolk reference project · **[Rule of thumb]** · **[Unverified]**.

## 1. Where to attach on R6

| Zone | Limb part | Attachment offset (rule of thumb) | Use for |
|---|---|---|---|
| Feet | `Left Leg` / `Right Leg` | (0, -1, 0) (bottom of the 2-stud leg) | Burn embers, chill mist, slow streaks, haste trails |
| Shins and thighs | Legs | (0, -0.3, 0) | Burn stack 1, frost creep stack 1 |
| Torso surface | `Torso` | (0, 0, 0) with an emitter `Shape` of Box sized to the torso | Poison bubbles, burn stack 2, crackle |
| Hands and weapon | `Left Arm` / `Right Arm` | (0, -1, 0) | Weaken wisps, burn stack 3 |
| Neck | `Torso` | (0, 1, 0) | Silence seal ring |
| Above the head | `Head` | (0, 1.6, 0) | Stun or daze stars (hard CC only) |
| Ground | `HumanoidRootPart` | (0, -3, 0) on R6 | Rings, slow decals |

- Particles emit from the Attachment's position. With `Shape` other than the default, the emitter's shape is sized by the parent; the docs warn that some shapes (Sphere) **don't render correctly on Attachments**, so use a part for those **[Docs, see [[Auras and Charge-ups]]]**.
- `LockedToPart = true` keeps particles glued to the limb (good for flames hugging a leg). `false` leaves a trail behind a moving character (good for drips and embers). Choose per layer.
- R6 limbs already carry Roblox's own attachments (shoulder, grip, foot and similar). Don't depend on their exact names in code; clone your own named Attachments **[Unverified names, check in Studio]**.
- **Beam arcs (shock):** a Beam needs `Attachment0` and `Attachment1`. Put both ends on different limbs and re-pick the far end every 0.05-0.15 s for jitter. `Segments`, `CurveSize0/1` and `Width0/1` shape it; `FaceCamera = true` keeps a flat texture readable from any angle **[Docs]**.
- **Ice shell (freeze):** a non-collidable mesh welded to the root (`CanCollide`, `CanQuery`, `CanTouch` false, `Massless` true), parented to a client-side folder in Workspace, *not* to the character, so it never shows up in hitbox queries or character scans.

## 2. The one-Highlight rule

| Claimant | Priority | Look |
|---|---|---|
| Hit flash (one frame) | 100 | White fill 0.3, handled by the hit system |
| Freeze | 90 | Pale-blue fill 0.55, white outline |
| Hyperarmor (reserved red) | 80 | Red outline, fill 1 (outline only), pulsing |
| Shield | 50 | Silver-white (235,240,255) outline 0.3, fill 1 |
| Element aura | 10 | Element outline, fill 1: lightning periwinkle (150,160,255), shadow rim (190,60,255) or metal gunmetal (95,100,115) only. Fire, ice, wind and blood auras use particles and never claim the Highlight (see below) |
| Burn, bleed, poison and others | none | Particles only; they never claim the Highlight |

- **Which element auras may outline the body** **[Computed]**, minimum Oklab distance over normal, protan, deutan and tritan: lightning periwinkle vs Shield 0.23, vs the hyperarmor rim (255,40,40) 0.27, vs the Freeze fill 0.18. Shadow rim vs rim 0.19, vs Shield 0.35. Gunmetal vs rim 0.11 (protan), carried by lightness (dark, steady vs bright, pulsing), vs Shield 0.45. **No outline** for fire (0.04 tritan from the rim, and an outline is the rim's shape), ice (0.08 from Shield, 0.05 from the Freeze fill), wind (0.03 from Shield) and blood (never a body rim, [[Forge Elemental Variants]]).
- Body particle colours come from [[Status Effect VFX Language]]: Burn ember (255,95,20) single colour and oxblood smoke, Bleed (170,10,25), Shock periwinkle arcs with a white core. Don't author a Burn ramp ending in (230,60,10): it is 0.01 (tritan) from the hyperarmor rim.
- `DepthMode = Occluded` for every status look. `AlwaysOnTop` shows the character through walls, which is a wallhack in PvP **[Docs]**.
- In real code route all of these through the shared arbiter described in [[Auras and Charge-ups]] section 3 (LihFolk's "Highlights and Selection Effects" has a full arbiter). The sketch below has a tiny local version so it reads on its own.
- The 255-on-screen limit is rarely the problem. The mobile cost is: the first Highlight costs up to about 1 ms of GPU on mobile and grows with screen area **[Docs]**. Fills are the expensive-looking part; prefer outline-only for buffs.

## 3. Stacking and priority on the body

1. Sort active statuses by priority: hard CC (freeze 90, stun 85, shock 80) > DoT (burn 60, bleed 55, poison 50) > control (silence 45, slow 40, chill 40, armour break 35, weaken 30) > buffs (shield 25, haste 20, regen 15).
2. Show the **top 3** as body VFX. The rest go to icons only. When a higher one expires, the next one is **promoted silently** (no onset burst, because it isn't new).
3. Distance tiers, checked every 0.5 s with hysteresis: near (< 136 studs) top 3; far (> 160 studs) only priority ≥ 80. Numbers follow LihFolk's 160/136 sleep rule **[Rule of thumb]**.
4. Stacks scale loop emitters by a per-status table (for example burn ×1, ×1.6, ×2.2). Body coverage stacking (legs → torso → arms) is done by giving the template's Attachments a `MinStacks` attribute.

## 4. Client applier (strict Luau, untested)

> [!warning] Untested sketch
> Not run in Studio. Assumes the server writes `Statuses` (`"Id:stacks,..."`) on each combatant model, as in [[Status Effects]], and tags combatants (players' characters and NPCs) with the CollectionService tag `Combatant`. Templates live in `ReplicatedStorage.StatusVFX.<Id>`; template Attachments are named after limbs and may carry a `MinStacks` number attribute; emitters may carry `Burst` = `"Onset"` or `"Expiry"` and `EmitCount`; Beams may carry `BeamTo` = a limb name; a `Sound` named `Loop` is the loop; one `BasePart` named `Shell` is welded to the root.

```lua
--!strict
-- StarterPlayerScripts/StatusVFXApplier.client.luau  (UNTESTED sketch)
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

type HighlightLook = { fill: Color3, fillT: number, outline: Color3, outlineT: number }
type StatusDef = { priority: number, look: HighlightLook?, rateScale: { number } }

local DEFS: { [string]: StatusDef } = {
	Frozen = { priority = 90, rateScale = { 1 }, look = {
		fill = Color3.fromRGB(190, 235, 255), fillT = 0.55, outline = Color3.new(1, 1, 1), outlineT = 0 } },
	Stun = { priority = 85, rateScale = { 1 } },
	Shock = { priority = 80, rateScale = { 1 } },
	Burn = { priority = 60, rateScale = { 1, 1.6, 2.2 } },
	Bleed = { priority = 55, rateScale = { 1, 1.5, 2 } },
	Poison = { priority = 50, rateScale = { 1, 1.4, 1.8 } },
	Silence = { priority = 45, rateScale = { 1 } },
	Chill = { priority = 40, rateScale = { 1, 1.3, 1.6 } },
	Slow = { priority = 40, rateScale = { 1 } },
	ArmorBreak = { priority = 35, rateScale = { 1 } },
	Weaken = { priority = 30, rateScale = { 1 } },
	Shield = { priority = 25, rateScale = { 1 }, look = {
		fill = Color3.new(1, 1, 1), fillT = 1, outline = Color3.fromRGB(235, 240, 255), outlineT = 0.3 } }, -- silver-white; gold is stun's
	Haste = { priority = 20, rateScale = { 1 } },
	Regen = { priority = 15, rateScale = { 1 } },
}

local TEMPLATES = ReplicatedStorage:WaitForChild("StatusVFX") :: Folder
local MAX_BODY = 3
local NEAR, FAR = 136, 160
local FAR_MIN_PRIORITY = 80
local OWN_LOOP_VOLUME, OTHER_LOOP_VOLUME = 0.5, 0.15

local shellFolder = Instance.new("Folder")
shellFolder.Name = "ClientStatusShells"
shellFolder.Parent = Workspace

type Rate = { emitter: ParticleEmitter, base: number }
type Gated = { attachment: Attachment, minStacks: number }
type Live = {
	instances: { Instance },
	loops: { Rate },
	gated: { Gated },
	expiry: { ParticleEmitter },
	sound: Sound?,
	stacks: number,
}
type CharState = {
	model: Model,
	wanted: { [string]: number }, -- id -> stacks (everything active)
	live: { [string]: Live },     -- id -> instances (only what is shown)
	highlight: Highlight?,
	lookId: string?,
	far: boolean,
	conns: { RBXScriptConnection },
}

local states: { [Model]: CharState } = {}

local function parse(value: unknown): { [string]: number }
	local out: { [string]: number } = {}
	if typeof(value) ~= "string" then
		return out
	end
	for id, n in string.gmatch(value, "([%w_]+):(%d+)") do
		if DEFS[id] then
			out[id] = math.max(1, tonumber(n) or 1)
		end
	end
	return out
end

local function emitBursts(root: Instance, kind: string)
	for _, d in root:GetDescendants() do
		if d:IsA("ParticleEmitter") and d:GetAttribute("Burst") == kind then
			local count = d:GetAttribute("EmitCount")
			d:Emit(if typeof(count) == "number" then count else 10)
		end
	end
end

local function applyStacks(live: Live, def: StatusDef, stacks: number)
	live.stacks = stacks
	local scale = def.rateScale[math.min(stacks, #def.rateScale)]
	for _, r in live.loops do
		r.emitter.Rate = r.base * scale -- written only when stacks change
	end
	for _, g in live.gated do
		for _, d in g.attachment:GetDescendants() do
			if d:IsA("ParticleEmitter") and d:GetAttribute("Burst") == nil then
				d.Enabled = stacks >= g.minStacks
			end
		end
	end
end

local function build(state: CharState, id: string, stacks: number, isNew: boolean): Live?
	local template = TEMPLATES:FindFirstChild(id)
	if not template then
		return nil
	end
	local root = state.model:FindFirstChild("HumanoidRootPart")
	local live: Live = { instances = {}, loops = {}, gated = {}, expiry = {}, sound = nil, stacks = stacks }
	for _, child in template:GetChildren() do
		if child:IsA("Attachment") then
			local limb = state.model:FindFirstChild(child.Name)
			if limb and limb:IsA("BasePart") then
				local att = child:Clone()
				att.Name = "SE_" .. id
				for _, d in att:GetDescendants() do
					if d:IsA("ParticleEmitter") then
						local burst = d:GetAttribute("Burst")
						if burst == nil then
							table.insert(live.loops, { emitter = d, base = d.Rate })
						else
							d.Enabled = false
							if burst == "Expiry" then
								table.insert(live.expiry, d)
							end
						end
					elseif d:IsA("Beam") then
						local to = d:GetAttribute("BeamTo")
						local target = if typeof(to) == "string" then state.model:FindFirstChild(to) else nil
						if target and target:IsA("BasePart") then
							local far = Instance.new("Attachment")
							far.Name = "SE_" .. id .. "_BeamEnd"
							far.Parent = target
							table.insert(live.instances, far)
							d.Attachment0 = att
							d.Attachment1 = far
						else
							d.Enabled = false
						end
					end
				end
				att.Parent = limb
				table.insert(live.instances, att)
				local minStacks = child:GetAttribute("MinStacks")
				if typeof(minStacks) == "number" and minStacks > 1 then
					table.insert(live.gated, { attachment = att, minStacks = minStacks })
				end
				if isNew then
					emitBursts(att, "Onset")
				end
			end
		elseif child:IsA("Sound") and child.Name == "Loop" and root then
			local s = child:Clone()
			s.Looped = true
			s.Parent = root
			table.insert(live.instances, s)
			live.sound = s
		elseif child:IsA("BasePart") and child.Name == "Shell" and root and root:IsA("BasePart") then
			local p = child:Clone()
			p.Anchored = false
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.Massless = true
			p.CFrame = root.CFrame
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = root
			weld.Part1 = p
			weld.Parent = p
			p.Parent = shellFolder
			table.insert(live.instances, p)
		end
	end
	applyStacks(live, DEFS[id], stacks)
	return live
end

local function teardown(live: Live, expired: boolean)
	if expired and #live.expiry > 0 then
		for _, r in live.loops do
			r.emitter.Enabled = false
		end
		for _, e in live.expiry do
			local count = e:GetAttribute("EmitCount")
			e:Emit(if typeof(count) == "number" then count else 10)
		end
		if live.sound then
			live.sound:Stop()
		end
		task.delay(1, function() -- let the expiry burst and loop particles finish
			for _, inst in live.instances do
				inst:Destroy()
			end
		end)
	else
		for _, inst in live.instances do
			inst:Destroy()
		end
	end
end

local function setHighlight(state: CharState, id: string?)
	if state.lookId == id then
		return
	end
	state.lookId = id
	local look = if id then DEFS[id].look else nil
	local h = state.highlight
	if not h then
		if not look then
			return
		end
		local created = Instance.new("Highlight")
		created.Name = "StatusHighlight"
		created.DepthMode = Enum.HighlightDepthMode.Occluded
		created.FillTransparency = 1
		created.OutlineTransparency = 1
		created.Adornee = state.model
		created.Parent = state.model
		state.highlight = created
		h = created
	end
	assert(h)
	local goal: { [string]: any } = if look
		then { FillColor = look.fill, FillTransparency = look.fillT, OutlineColor = look.outline, OutlineTransparency = look.outlineT }
		else { FillTransparency = 1, OutlineTransparency = 1 } -- hidden Highlights cost nothing to draw
	TweenService:Create(h, TweenInfo.new(0.08), goal):Play()
end

local function reconcile(state: CharState, previous: { [string]: number })
	-- Rank everything active by priority.
	local ranked: { string } = {}
	for id in state.wanted do
		table.insert(ranked, id)
	end
	table.sort(ranked, function(a, b)
		return DEFS[a].priority > DEFS[b].priority
	end)

	-- Choose what is shown on the body.
	local show: { [string]: boolean } = {}
	local shown = 0
	for _, id in ranked do
		if shown >= MAX_BODY then
			break
		end
		if not state.far or DEFS[id].priority >= FAR_MIN_PRIORITY then
			show[id] = true
			shown += 1
		end
	end

	-- Remove what is no longer shown (expiry burst only if the status really ended).
	for id, live in state.live do
		if not show[id] then
			teardown(live, state.wanted[id] == nil)
			state.live[id] = nil
		end
	end

	-- Add or update what is shown (onset burst only for a genuinely new status).
	for id in show do
		local stacks = state.wanted[id]
		local live = state.live[id]
		if not live then
			state.live[id] = build(state, id, stacks, previous[id] == nil)
		elseif live.stacks ~= stacks then
			applyStacks(live, DEFS[id], stacks)
		end
	end

	-- One sound loop per character: the top shown status that has one.
	local isOwn = state.model == (Players.LocalPlayer and Players.LocalPlayer.Character)
	local loopGiven = false
	for _, id in ranked do
		local live = state.live[id]
		local s = live and live.sound
		if s then
			if not loopGiven then
				s.Volume = if isOwn then OWN_LOOP_VOLUME else OTHER_LOOP_VOLUME
				if not s.IsPlaying then
					s:Play()
				end
				loopGiven = true
			elseif s.IsPlaying then
				s:Stop()
			end
		end
	end

	-- Highlight: highest-priority active status with a look, shown or not.
	local lookId: string? = nil
	for _, id in ranked do
		if DEFS[id].look then
			lookId = id
			break
		end
	end
	setHighlight(state, lookId)
end

local function refresh(state: CharState)
	local previous = state.wanted
	state.wanted = parse(state.model:GetAttribute("Statuses"))
	reconcile(state, previous)
end

local function untrack(model: Model)
	local state = states[model]
	if not state then
		return
	end
	states[model] = nil
	for _, c in state.conns do
		c:Disconnect()
	end
	for _, live in state.live do
		teardown(live, false)
	end
	if state.highlight then
		state.highlight:Destroy()
	end
end

local function track(inst: Instance)
	if not inst:IsA("Model") or states[inst] then
		return
	end
	local state: CharState = { model = inst, wanted = {}, live = {}, highlight = nil, lookId = nil, far = false, conns = {} }
	states[inst] = state
	table.insert(state.conns, inst:GetAttributeChangedSignal("Statuses"):Connect(function()
		refresh(state)
	end))
	table.insert(state.conns, inst.Destroying:Connect(function()
		untrack(inst)
	end))
	refresh(state)
end

for _, inst in CollectionService:GetTagged("Combatant") do
	track(inst)
end
CollectionService:GetInstanceAddedSignal("Combatant"):Connect(track)
CollectionService:GetInstanceRemovedSignal("Combatant"):Connect(function(inst)
	if inst:IsA("Model") then
		untrack(inst)
	end
end)

-- Distance tiers at 2 Hz with hysteresis; reconcile only when a tier changes.
task.spawn(function()
	while true do
		task.wait(0.5)
		local camera = Workspace.CurrentCamera
		if camera then
			local eye = camera.CFrame.Position
			for model, state in states do
				local root = model:FindFirstChild("HumanoidRootPart")
				if root and root:IsA("BasePart") then
					local d = (root.Position - eye).Magnitude
					local far = if state.far then d > NEAR else d > FAR
					if far ~= state.far then
						state.far = far
						reconcile(state, state.wanted)
					end
				end
			end
		end
	end
end)
```

Notes on the sketch:
- Beam jitter for shock (re-picking the far limb every 0.05-0.15 s) is not in the sketch. Drive it from one shared loop over the live shock Beams, not one loop per character.
- Passing `state.wanted` as `previous` in the distance loop means promotions caused by distance never fire onset bursts.
- Server-side, remove the `Combatant` tag (or let the model be destroyed) on death, and clear `Statuses` on respawn, so the client tears everything down ([[Status Effects]] checklist).
- The Shell weld is local-only. On another player's character it only moves with what the client sees; on your own character `Massless` keeps it from changing your physics.
- For many combatants, swap the per-status `TweenService` call for the shared arbiter and pool template clones ([[Building an Effect Library]]).

## Common mistakes

- Welding glowing Neon parts to limbs instead of using Attachments (mass, physics, cleanup pain).
- Parenting effect parts into the character model, where hitbox queries and `GetDescendants` scans pick them up.
- Creating a fresh Highlight per status or per flash; leaving disabled Highlights behind.
- Setting `Rate` every frame from remaining duration.
- Firing onset bursts on refresh or on promotion from hidden to shown.
- Forgetting cleanup on death and respawn, so a burn keeps playing on the new body (or on a destroyed one).
- Using Sphere-shaped emitters on Attachments.
- `AlwaysOnTop` status Highlights that reveal positions through walls.

## Checklist

- [ ] Templates are folders of limb-named Attachments; no welded Neon parts.
- [ ] Server writes only `Statuses` (and `SE_<id>` expiry for icons); clients render.
- [ ] One `StatusHighlight` (or the shared arbiter) per character; `Occluded`; priorities written down.
- [ ] Top 3 statuses on the body; far characters show only hard CC; hysteresis on distance.
- [ ] Stack changes are the only time `Rate` or `Enabled` is written.
- [ ] Onset only for new statuses; expiry burst only when a status really ends.
- [ ] One loop sound per character; own character louder.
- [ ] Tested: 8 dummies with 3 statuses each, respawn mid-burn, late join mid-freeze.

## Sources

- Roblox docs, ParticleEmitter (Rate, LockedToPart, Shape, Emit; shapes on Attachments): https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter · https://create.roblox.com/docs/effects/particle-emitters
- Roblox docs, Attachment: https://create.roblox.com/docs/reference/engine/classes/Attachment
- Roblox docs, Beam (Attachment0/1, Segments, CurveSize, FaceCamera): https://create.roblox.com/docs/reference/engine/classes/Beam
- Roblox docs, Highlighting (255 limit, disabled still uses a slot, rebuild spikes, mobile cost): https://create.roblox.com/docs/effects/highlighting
- Roblox docs, Improve performance (frequent ParticleEmitter property changes): https://create.roblox.com/docs/performance-optimization/improve
- Roblox docs, CollectionService and Attributes: https://create.roblox.com/docs/reference/engine/classes/CollectionService · https://create.roblox.com/docs/scripting/attributes
- LihFolk Vault V2: Auras, Shields and Status Effects (attachments not welds, 160/136 sleep, one Highlight owner, attributes for states), Highlights and Selection Effects (arbiter, disabled-Highlight bug)
- Fact-check reference: [[API Facts Checked]]

Related: [[Status Effect VFX Language]] · [[Combining Status Effects Without Clutter]] · [[Auras and Charge-ups]] · [[Client-side VFX Replication Pattern]] · [[Status Effects]] · [[Anime PvP VFX MOC]]

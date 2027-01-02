---
tags: [combat, avatar, humanoiddescription, accessories, hurtbox, fairness, r6, startercharacter, avatar-settings, roblox-api, luau, anti-exploit]
source_confidence: medium (HumanoidDescription, Humanoid, Accessory and Avatar Settings facts from Roblox docs and creator-docs YAML read 2026-11-05; accessory handle defaults and layered-on-R6 behaviour from DevForum reports; envelope numbers rule of thumb; Luau untested)
updated: 2026-11-05
---
# Avatar Filtering for Fair Combat

> [!tldr]
> - Our setup (StarterCharacter R6 plus a server script that applies a HumanoidDescription) is the right base: **one server owner for appearance**, built from the player's real avatar and **filtered before it is applied**.
> - Filter in the **description**, not after the fact: force blocky body parts (kills headless and thin-leg packages), keep only Hair, Hat, Face and Neck accessories with per-type caps, drop layered items, optionally clamp body colour value. Then apply with **`ApplyDescriptionResetAsync`**.
> - After the apply, **sanitise every accessory part**: `CanQuery = false`, `CanTouch = false`, `CanCollide = false`, `Massless = true`; strip emitters, lights, sounds and Neon; remove any accessory whose handle leaves the honesty envelope.
> - Belt and braces in combat code: hit queries use an **Include list of body parts or hurtbox parts**, never "everything in the character", so a forgotten accessory can't become a hurtbox ([[Hitbox Design]]).
> - Avatar Settings can do some of this engine-side (accessory limits, accessory VFX/sound/emissive toggles), but those settings are **invisible to scripts**. Use them as a backup and write them down.

Labels: **[Docs]** · **[Reported]** DevForum · **[Rule of thumb]** · **[Unverified]**.

Why this matters is in [[R6 Silhouette and Readability]]. Who does what in the reference games is in [[Avatars in Roblox Combat Games]].

## 1. The API you need (all real, checked 2026-11-05)

| Member | What it does **[Docs]** | Use here |
|---|---|---|
| `Players:GetHumanoidDescriptionFromUserIdAsync(userId)` | The user's current avatar as a description (the non-Async name is the older, deprecated form) | Source of the player's look |
| `HumanoidDescription:GetAccessories(includeRigid)` | List of entries with `AccessoryType`, `AssetId`, `IsLayered`, `Order`, `Puffiness` | Read all accessories |
| `HumanoidDescription:SetAccessories(list, includeRigid)` | With `true`, the list replaces **all** accessories; entries without `Order` are rigid | Write back the filtered list |
| `Head`, `Torso`, `LeftArm`, `RightArm`, `LeftLeg`, `RightLeg` | Body part asset ids; 0 means default | Set to 0 for blocky R6 |
| `HeadColor` … `RightLegColor` | `Color3`, written into `BodyColors` on apply | Keep or clamp |
| `Shirt`, `Pants`, `GraphicTShirt`, `Face` | Classic clothing and face ids | Keep (R6's real outfit layer) |
| `UseAvatarSettings` | When true, applying also applies the experience's Avatar Settings | Optional engine-side limits (untested on R6) |
| `Humanoid:ApplyDescriptionResetAsync(desc)` | Yields; always makes the character match, even after other edits | The only apply we use |
| `Humanoid:ApplyDescriptionAsync(desc)` | Yields; diffs against a cached copy and can go wrong if anything else touched the character | Avoid once we've hand-edited accessories |
| `Humanoid:GetAppliedDescription()` | Copy of the cached description | Debugging; later edits |
| `Humanoid:GetAccessories()` | Every Accessory under the character, attached or not | Post-apply sanitising |
| `Accessory.AccessoryType` | Category; `Unknown` unless equipped by spawning or `ApplyDescriptionAsync` | Late-add guard |
| `BasePart.CanQuery / CanTouch / CanCollide / Massless` | Spatial query, Touched, physics collision, mass contribution | Accessory sanitising |

The docs do not say that applying a description is server-only. Do it on the server anyway: that is where the result replicates and where it is authoritative **[Rule of thumb, as LihFolk notes]**.

## 2. Policy table (what we keep)

| Slot | Keep? | Cap | Reason |
|---|---|---|---|
| Body parts (packages) | No, forced to 0 | — | Headless, thin legs and odd meshes hide hittable parts |
| Body colours | Yes | Value clamped to 0.12 to 0.95 (optional) | Identity; clamp stops pure black vanishing on dark floors |
| Face | Yes | — | Identity up close only |
| Shirt, Pants, T-shirt | Yes | — | R6's outfit layer |
| Hair | Yes | 2, inside the envelope | Anime identity lives on the head-top |
| Hat | Yes | 1, inside the envelope | Identity; tall hats removed by the envelope |
| Face accessory | Yes | 1 | Small |
| Neck | Yes | 1 | Small |
| Shoulder, Back, Front, Waist | No | — | Cover arms, mimic weapons, double the width |
| Layered (any type) | No | — | Generally don't render on R6 **[Reported]**; drop for predictability |
| Emitters, lights, sounds, Neon inside kept accessories | Stripped | — | Fake telegraphs and status colours |
| Specific asset ids | Banned list | — | Weapon-shaped hats, items that mimic our status VFX |

## 3. Accessory hitbox issues

- **Queries see accessories unless told not to.** A box query that climbs from the touched part to the Humanoid model (our pattern in [[Hitbox Design]]) turns a hit on a hat into a hit on the player. A tall hat adds a stud or more of hurtbox above the head. DevForum threads on guns report hats blocking headshots for the same reason **[Reported]**.
- **The usual fix** is `CanQuery = false` on the handle (and its descendants). Exclude lists alone were reported not to work for some developers, often because accessories load after the list was built **[Reported]**.
- **Touch.** A part named `Handle` inside an accessory gets a `TouchTransmitter`, which can let it be picked up or fire `Touched` on other things. Set `CanTouch = false` **[Reported]**.
- **Physics.** Equipped accessory handles are commonly reported as massless, but set `Massless = true` and `CanCollide = false` explicitly so a heavy hat can't affect knockback or ragdolls ([[Ragdoll on R6]]) **[Reported]**.
- **Handle class.** Many handles load as `MeshPart`, where `Size` is the visual size. Older ones are a `Part` with a `SpecialMesh`, where `Part.Size` is not the rendered size. Print `Handle.ClassName` on a sample of real avatars before trusting envelope checks **[Unverified]**.
- **Include, don't exclude.** Hit queries should use `OverlapParams.FilterType = Enum.RaycastFilterType.Include` with the list of R6 body parts (or dedicated hurtbox parts), rebuilt when characters spawn. Then sanitising becomes defence in depth, not the only line.

## 4. Engine-side backup: Avatar Settings

From the Avatar Settings docs (File menu in Studio) **[Docs]**:
- **Avatar type:** R6, R15, or both. Set R6 to match the StarterCharacter.
- **Accessory Scale → Custom Limit:** a **Limit Method** (scale to fit, or remove) and **Limit Bounds** as padding beyond the body's bounding box: 0% means strictly inside, 100% allows up to three times the body size.
- **Custom Accessories:** override a category with an id; a blank id removes all player accessories in that category.
- **Accessory Behaviors:** toggles for accessory VFX, sound and emissives.
- **Collision:** Default (OuterBox), Single Collider (one fixed box; hit and touch detection can use avatar parts or the collider), Legacy (InnerBox).
- **Warning:** these settings change game defaults that are "not visible outside of the settings interface or accessible with scripts". Keep a written copy in the project notes.

With a StarterCharacter, it is unclear which of these apply to our rig. `UseAvatarSettings = true` on the description is the documented way to apply them when we apply a description, but nobody has confirmed the accessory limits on an R6 StarterCharacter **[Unverified]**. Use them as a backup, not as the filter.

## 5. Server filter (strict Luau, untested)

```lua
--!strict
-- ServerScriptService/Avatar/AvatarFilter.server.luau   (UNTESTED sketch)
-- One owner for appearance: fetch the player's avatar, filter the description,
-- apply it with the reset variant, then sanitise and envelope-check accessories.
local Players = game:GetService("Players")

-- Per-type caps. Types not listed are dropped.
local CAPS: { [Enum.AccessoryType]: number } = {
	[Enum.AccessoryType.Hair] = 2,
	[Enum.AccessoryType.Hat] = 1,
	[Enum.AccessoryType.Face] = 1,
	[Enum.AccessoryType.Neck] = 1,
}

-- Asset ids we never allow (weapon-shaped hats, items that mimic status VFX).
local BANNED: { [number]: boolean } = {}

-- Honesty envelope relative to HumanoidRootPart (R6: feet at -3, head top at +2, arms at +-2).
local BODY_CENTRE = CFrame.new(0, -0.5, 0)
local BODY_HALF = Vector3.new(2, 2.5, 0.5)
local PAD = Vector3.new(0.75, 1.5, 1.0) -- rule of thumb; tune with the lineup test

local MIN_VALUE, MAX_VALUE = 0.12, 0.95 -- body colour value clamp (optional)

local EFFECT_CLASSES = { "ParticleEmitter", "Fire", "Smoke", "Sparkles", "Light", "Sound", "Beam", "Trail", "Highlight" }

local descCache: { [number]: HumanoidDescription } = {}

local function fetchDescription(userId: number): HumanoidDescription
	local cached = descCache[userId]
	if cached then
		return cached:Clone()
	end
	local ok, result = pcall(function()
		return Players:GetHumanoidDescriptionFromUserIdAsync(userId)
	end)
	if ok and result then
		descCache[userId] = result
		return result:Clone()
	end
	-- Studio test players (negative ids) and web failures fall back to a plain look.
	return Instance.new("HumanoidDescription")
end

local function clampValue(c: Color3): Color3
	local h, s, v = c:ToHSV()
	return Color3.fromHSV(h, s, math.clamp(v, MIN_VALUE, MAX_VALUE))
end

local function filterDescription(desc: HumanoidDescription)
	-- Blocky R6 body: removes packages, headless heads and thin-leg bundles.
	desc.Head, desc.Torso = 0, 0
	desc.LeftArm, desc.RightArm, desc.LeftLeg, desc.RightLeg = 0, 0, 0, 0

	desc.HeadColor = clampValue(desc.HeadColor)
	desc.TorsoColor = clampValue(desc.TorsoColor)
	desc.LeftArmColor = clampValue(desc.LeftArmColor)
	desc.RightArmColor = clampValue(desc.RightArmColor)
	desc.LeftLegColor = clampValue(desc.LeftLegColor)
	desc.RightLegColor = clampValue(desc.RightLegColor)

	local counts: { [Enum.AccessoryType]: number } = {}
	local kept = {}
	for _, entry in desc:GetAccessories(true) do
		local accType = entry.AccessoryType :: Enum.AccessoryType
		local cap = CAPS[accType]
		if cap and not entry.IsLayered and not BANNED[entry.AssetId :: number] then
			local n = (counts[accType] or 0) + 1
			if n <= cap then
				counts[accType] = n
				table.insert(kept, entry)
			end
		end
	end
	desc:SetAccessories(kept, true) -- true: this list replaces rigid AND layered items
end

local function sanitiseAccessory(acc: Accessory)
	for _, d in acc:GetDescendants() do
		if d:IsA("BasePart") then
			d.CanQuery = false
			d.CanTouch = false
			d.CanCollide = false
			d.Massless = true
			if d.Material == Enum.Material.Neon then
				d.Material = Enum.Material.SmoothPlastic
			end
		else
			for _, className in EFFECT_CLASSES do
				if d:IsA(className) then
					d:Destroy()
					break
				end
			end
		end
	end
end

local function insideEnvelope(root: BasePart, part: BasePart): boolean
	local box = root.CFrame * BODY_CENTRE
	local limit = BODY_HALF + PAD
	local half = part.Size / 2 -- visual size only for MeshPart handles; see section 3
	for _, sx in { -1, 1 } do
		for _, sy in { -1, 1 } do
			for _, sz in { -1, 1 } do
				local corner = part.CFrame * Vector3.new(half.X * sx, half.Y * sy, half.Z * sz)
				local p = box:PointToObjectSpace(corner)
				if math.abs(p.X) > limit.X or math.abs(p.Y) > limit.Y or math.abs(p.Z) > limit.Z then
					return false
				end
			end
		end
	end
	return true
end

local function applyLook(player: Player, character: Model)
	character:WaitForChild("Humanoid", 10)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not (humanoid and root and root:IsA("BasePart")) then
		return
	end

	local desc = fetchDescription(player.UserId)
	filterDescription(desc)

	local ok, err = pcall(function()
		humanoid:ApplyDescriptionResetAsync(desc)
	end)
	-- The apply yields: the character may have died or been replaced meanwhile.
	if not ok then
		warn(`[AvatarFilter] apply failed for {player.UserId}: {err}`)
		return
	end
	if player.Character ~= character or humanoid.Health <= 0 then
		return
	end

	for _, acc in humanoid:GetAccessories() do
		sanitiseAccessory(acc)
		local handle = acc:FindFirstChild("Handle")
		if handle and handle:IsA("BasePart") and not insideEnvelope(root, handle) then
			acc:Destroy() -- the cached description is now stale; we only ever use the Reset apply
		end
	end
	character:SetAttribute("AvatarFiltered", true)
end

local function guardLateAccessories(character: Model)
	-- Anything parented later (re-applies, game armour) is sanitised; game items opt out by attribute.
	character.ChildAdded:Connect(function(child)
		if child:IsA("Accessory") and not child:GetAttribute("GameItem") then
			task.defer(function()
				if child.Parent then
					sanitiseAccessory(child)
				end
			end)
		end
	end)
end

local function onCharacter(player: Player, character: Model)
	guardLateAccessories(character)
	task.spawn(applyLook, player, character)
end

local function onPlayer(player: Player)
	player.CharacterAdded:Connect(function(character)
		onCharacter(player, character)
	end)
	if player.Character then
		onCharacter(player, player.Character)
	end
end

Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	onPlayer(player)
end
Players.PlayerRemoving:Connect(function(player)
	descCache[player.UserId] = nil
end)
```

Wiring notes:
- **Spawn flash.** Between spawn and the end of the apply, the player shows the plain StarterCharacter. Hide it behind the spawn shield or a short fade ([[First Match and New-Player Protection]]). `Player:LoadCharacterWithHumanoidDescriptionAsync` with `CharacterAutoLoads = false` avoids the flash, but how it interacts with a StarterCharacter is untested.
- **Combat gate.** Don't let a character enter combat until `AvatarFiltered` is true, or the first second of a fight runs on an unfiltered avatar.
- **Game items.** Our own capes, clan armbands and armour set `GameItem = true` and come from data, so the guard skips them ([[Character Customisation for Combat Games]]).
- **Envelope check at rest.** It runs right after spawn, before stances move the head. If idle animations already play, add 0.2 studs of slack.
- **Hit queries.** Build the Include list from the six R6 body parts (plus any `HurtExtend` part from [[Hitboxes vs Hurtboxes and Reach]]) when a character spawns.
- **Cache.** Avatars change rarely; the per-session cache saves a web call on every respawn. Players who change their avatar mid-session see it next session.
- **Cost.** `GetHumanoidDescriptionFromUserIdAsync` and the apply are web-backed and yield. Don't call them on every respawn without the cache, and never in a loop.

## 6. Exploit notes

- Accessories a client adds locally don't replicate, so they can't change server hits. Hits are judged on the server's view of body parts ([[Server Validation and Lag Compensation]]).
- A client can still make its **own** view of enemies unfair (for example hiding their hats, or making them bigger). That is cosmetic to everyone else; don't chase it.
- What matters is that **no server-side cosmetic is queryable** and that **hit queries ignore non-body parts**. Then even a missed sanitise can't change outcomes ([[Anti-Exploit for Combat]]).

## Common mistakes

- Filtering after the apply only, so packages and layered items load and then get torn off (slow, and leaves the description cache wrong).
- `SetAccessories(list, false)` when you meant to replace everything, so rigid hats survive.
- Starting from `Instance.new("HumanoidDescription")` for real players, so they lose their face, colours and clothes.
- Mixing hand edits with `ApplyDescriptionAsync` (the diff version), so removed items come back.
- Accessory handles left `CanQuery = true`, so hats are hurtboxes.
- Building an exclude list before accessories finished loading.
- Applying on the client, or from several systems at once.
- No alive and same-character check after the yielding apply.
- Trusting Avatar Settings alone and not writing them down.

## Checklist

- [ ] One server script owns appearance; everything else is additive with `GameItem`.
- [ ] Description filtered before the apply: blocky parts, capped Hair/Hat/Face/Neck, no layered, banned ids.
- [ ] `ApplyDescriptionResetAsync` wrapped in `pcall`, followed by alive and same-character checks.
- [ ] Every accessory part: `CanQuery`, `CanTouch`, `CanCollide` false, `Massless` true; effects and Neon stripped.
- [ ] Envelope check removes oversized accessories; `Handle.ClassName` sampled on real avatars.
- [ ] Hit queries use an Include list of body and hurtbox parts.
- [ ] Combat blocked until `AvatarFiltered`; spawn flash hidden.
- [ ] Avatar Settings (R6, accessory limits, behaviours) set and written down.
- [ ] Worst-case avatar test passed on two clients.

## Related

[[Combat Systems MOC]] · [[R6 Silhouette and Readability]] · [[Hitbox Design]] · [[Hitboxes vs Hurtboxes and Reach]] · [[Server Validation and Lag Compensation]] · [[Anti-Exploit for Combat]] · [[Character Customisation for Combat Games]] · [[Avatars in Roblox Combat Games]] · [[Cosmetic Monetisation for Combat Games]] · [[Ragdoll on R6]]

## Sources

- creator-docs HumanoidDescription.yaml (GetAccessories/SetAccessories entry fields and the includeRigid rule, accessory string properties, colour properties, UseAvatarSettings), read 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/HumanoidDescription.yaml
- creator-docs Humanoid.yaml (ApplyDescriptionAsync, ApplyDescriptionResetAsync, deprecated ApplyDescription, GetAppliedDescription, GetAccessories, RemoveAccessories, AddAccessory, AutomaticScalingEnabled), read 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/Humanoid.yaml
- creator-docs Accessory.yaml (AccessoryType default Unknown unless equipped by spawning or ApplyDescriptionAsync; works with R6 and R15): https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/Accessory.yaml
- Roblox docs, Avatar Settings (presets, accessory limit method and bounds, behaviours, collision, script-invisibility warning): https://create.roblox.com/docs/studio/avatar-settings
- Roblox docs, Character appearance (R6 ignores scale; layered on non-R15 needs a Weld): https://create.roblox.com/docs/characters/appearance
- Roblox docs, enums AvatarSettingsAccessoryMode and AvatarSettingsClothingMode: https://create.roblox.com/docs/reference/engine/enums/AvatarSettingsAccessoryMode
- DevForum, "Introducing Avatar Settings" (July 2025; single collider, hit detection option, developer concerns): https://devforum.roblox.com/t/introducing-avatar-settings-more-control-for-developers-better-expression-for-players/3828640
- DevForum, "Hats block headshots (Even with IgnoreList)": https://devforum.roblox.com/t/hats-block-headshots-even-with-ignorelist/304186
- DevForum, "Ignoring accessories in a raycast" (CanQuery false on handles; timing): https://devforum.roblox.com/t/ignoring-accessories-in-a-raycast/2655627
- DevForum, "How can I disable TouchInterests?" (Handle creates a TouchTransmitter; CanTouch false): https://devforum.roblox.com/t/how-can-i-disable-touchinterests/1553465
- DevForum, "HDAccessories" (community script setting CanCollide/CanQuery/CanTouch false and Massless true on R6 accessory handles): https://devforum.roblox.com/t/hdaccessories-fixes-low-quality-texture/3866385
- LihFolk Vault V2: HumanoidDescription and Outfit Systems (reset vs diff, one owner, timing hazards); Avatar Body Types and Scale in Gameplay (Avatar Settings table, filtering accessories from raycasts)

---
tags: [combat, pipeline, assets, registry, asset-ids, contentprovider, preloadasync, open-cloud, luau, strict, permissions]
source_confidence: medium (ContentProvider signatures and AssetFetchStatus values checked against the Roblox API reference on 2026-11-05; permission and Open Cloud facts from the Roblox docs via the LihFolk vault; registry, audit and CI grep are ours, written for this note, NOT run or type-checked in Studio or Lune)
updated: 2026-11-05
---
# Asset Registry and Preloading

> [!tldr]
> - **No `rbxassetid://` in game code.** Every clip, sound, texture and mesh id sits in one data module, `AssetIds`, keyed by the names from [[Combat Asset Naming and Folder Structure]]. Code asks for `AssetRegistry.animation("sable_gale_step")`. A CI grep fails the build if an id appears anywhere else.
> - Each entry records **id, owner and source file**. The owner field lets you audit "everything is owned by the group" before a release, which is what decides whether a clip plays live.
> - **`AssetAudit.run`** cross-checks move data against the registry, the VFX templates and the audio banks: every clip key, hook id and bank exists, and no entry is still a placeholder (`rbxassetid://0`). Run it in CI and at server start next to the `MoveValidator`.
> - **Preload per kit, on the client, when the kit is chosen**: `ContentProvider:PreloadAsync(instances, callback)` yields, and the callback gets `(contentId, Enum.AssetFetchStatus)` per asset. Don't preload everything; fresh uploads can fail for 20 to 60 s while moderation runs.
> - For bulk uploads use the **Open Cloud Assets API** with `creationContext.creator.groupId` set to the owning group, and write the id map **after each upload**, not at the end.

Labels: **[Docs]** · **[LihFolk]** · **[Ours]** · **[Untested]** · **[Unverified]**.

## 1. Why a registry

| Problem | Without a registry | With one |
|---|---|---|
| Re-upload (new texture, re-mixed sound, re-published clip) | Every image, audio and animation upload is a new id, so you hunt the old id through scripts and templates **[LihFolk, citing Docs]** | Change one line |
| Group transfer or permission audit | Ids scattered; you can't list what the game uses | One list with an `owner` column |
| Moderated or deleted asset | Silent failure somewhere | The audit and the live load check name the key |
| Placeholder left in a release | Ships as `rbxassetid://0` | Audit fails the build |
| Same clip used by two moves | Two copies of the id drift apart | One key |

Ids in move data are fine when the data is generated from a sheet, but a key is better: the [[Move Data Schema]] stores `anim.id = "rbxassetid://..."`. This note suggests storing a **registry key** in the `anim` column instead (by convention, the move id) and letting the exporter check it against an `assets.csv` tab. That changes the schema, so the audit below accepts both forms during the move-over. **[Ours]**

VFX templates still hold their texture ids inside emitter properties, because they are authored in Studio. Cover them with the template cost/audit script ([[Building an Effect Library]]) and the texture list in [[Uploading and Testing VFX Textures in Roblox]], and keep those ids in the registry's `tex` table as the record of what exists.

## 2. The data module [Ours, Untested]

```lua
--!strict
-- ReplicatedStorage/Combat/Shared/Assets/AssetIds.luau
-- Pure data (no Roblox types), so it runs under Lune in CI and can be generated from assets.csv.
-- Placeholders are "rbxassetid://0" and fail AssetAudit.

export type Entry = {
	id: string,          -- "rbxassetid://<digits>"
	owner: string,       -- "group:<groupId>" for everything that ships; anything else is flagged
	source: string?,     -- path of the source file (Styl project, .wav, .psd)
	note: string?,
}

export type Table = {
	anim: { [string]: Entry },
	sfx: { [string]: Entry },
	tex: { [string]: Entry },
	mesh: { [string]: Entry },
}

local AssetIds: Table = {
	anim = {
		sable_gale_step = { id = "rbxassetid://0", owner = "group:0", source = "anim/sable/gale_step.styl" },
		fist_m1_1 = { id = "rbxassetid://0", owner = "group:0" },
	},
	sfx = {
		fist_hit_light_01 = { id = "rbxassetid://0", owner = "group:0", source = "sfx/fist/hit_light_01.wav" },
	},
	tex = {
		slash_crescent01_512 = { id = "rbxassetid://0", owner = "group:0", source = "tex/slash/crescent01.psd" },
	},
	mesh = {},
}

return AssetIds
```

(All ids above are placeholders. Replace `group:0` with your group id.)

## 3. Runtime registry with preloading [Ours, Untested]

```lua
--!strict
-- ReplicatedStorage/Combat/Shared/Assets/AssetRegistry.luau
-- Lookups by key, cached Animation objects, and per-kit preloading on the client.
local ContentProvider = game:GetService("ContentProvider")
local RunService = game:GetService("RunService")

local AssetIds = require("./AssetIds")

local PLACEHOLDER = "rbxassetid://0"

local AssetRegistry = {}

local warned: { [string]: boolean } = {}
local animCache: { [string]: Animation } = {}

local function lookup(kindTable: { [string]: AssetIds.Entry }, kind: string, key: string): string?
	local entry = kindTable[key]
	if entry == nil or entry.id == PLACEHOLDER then
		local tag = `{kind}:{key}`
		if not warned[tag] then
			warned[tag] = true -- warn once per key, not once per hit
			warn(`AssetRegistry: no published id for {tag}`)
		end
		return nil
	end
	return entry.id
end

function AssetRegistry.animId(key: string): string?
	return lookup(AssetIds.anim, "anim", key)
end

function AssetRegistry.sfxId(key: string): string?
	return lookup(AssetIds.sfx, "sfx", key)
end

function AssetRegistry.texId(key: string): string?
	return lookup(AssetIds.tex, "tex", key)
end

-- One Animation object per key, reused for every LoadAnimation call.
function AssetRegistry.animation(key: string): Animation?
	local cached = animCache[key]
	if cached then
		return cached
	end
	local id = AssetRegistry.animId(key)
	if id == nil then
		return nil
	end
	local anim = Instance.new("Animation")
	anim.Name = key
	anim.AnimationId = id
	animCache[key] = anim
	return anim
end

-- Client only. Yields until every listed asset resolves. Returns "kind:key Status" for each failure.
-- Call it in task.spawn when the player picks a kit, never on the hit path.
function AssetRegistry.preloadKit(animKeys: { string }, texKeys: { string }): { string }
	assert(RunService:IsClient(), "preloadKit is client-side (the docs' samples are client-side)")
	local list: { Instance } = {}
	local temp: { Instance } = {}
	local keyById: { [string]: string } = {}

	for _, key in animKeys do
		local anim = AssetRegistry.animation(key)
		if anim then
			table.insert(list, anim)
			keyById[anim.AnimationId] = `anim:{key}`
		end
	end
	for _, key in texKeys do
		local id = AssetRegistry.texId(key)
		if id then
			local decal = Instance.new("Decal") -- a carrier so PreloadAsync has an Instance to fetch
			decal.Texture = id
			table.insert(list, decal)
			table.insert(temp, decal)
			keyById[id] = `tex:{key}`
		end
	end

	local failed: { string } = {}
	local ok, err = pcall(function()
		ContentProvider:PreloadAsync(list, function(contentId: string, status: Enum.AssetFetchStatus)
			if status ~= Enum.AssetFetchStatus.Success then
				-- contentId may not match our string byte for byte; fall back to the raw id.
				table.insert(failed, `{keyById[contentId] or contentId} {status.Name}`)
			end
		end)
	end)
	if not ok then
		warn(`AssetRegistry.preloadKit: PreloadAsync errored: {err}`)
	end
	for _, inst in temp do
		inst:Destroy()
	end
	return failed
end

return AssetRegistry
```

Notes:
- **API facts [Docs, checked 2026-11-05]:** `ContentProvider:PreloadAsync(contentIdList: {any}, callbackFunction: function?)` yields. The docs' examples pass Instances (Sound, Decal) and use a callback with `(contentId, assetFetchStatus)`. `Enum.AssetFetchStatus` has `Success`, `Failure`, `None`, `Loading` and `TimedOut`. `GetAssetFetchStatus(contentId)` and `GetAssetFetchStatusChangedSignal(contentId)` let you watch a single id. `Preload` is deprecated.
- **Instances, not raw strings.** The reference page doesn't say whether raw id strings are accepted in the list, so the sketch wraps textures in a temporary `Decal` **[Unverified for strings]**.
- **Audio:** the vault's audio player warms a pooled `AudioPlayer` per file and polls `IsReady`, because `PreloadAsync` support for `AudioPlayer` isn't documented ([[Combat Audio in Roblox - Sound vs Audio API]]). Call that from the same kit-selection hook.
- **Animations:** preloading fetches the clip; also `Animator:LoadAnimation` the kit's tracks once on spawn and reuse them. A clip that wasn't loaded made one game's stance-then-strike ability fire about 5 s late on first use **[LihFolk]**.
- **What to preload:** the HUD and the chosen kit. Preloading a whole Workspace or every kit blocks on assets the player won't see for minutes **[LihFolk]**. In a match place, preload all kits in the match (at most the players' picks), not the whole library.
- `track.Length` staying 0 is the live-server sign of a clip that is blocked by permissions. Nothing errors for players ([[Asset Ownership Backups and Creator Store Hygiene]]).

## 4. The audit: data, registry, templates and banks agree [Ours, Untested]

```lua
--!strict
-- ReplicatedStorage/Combat/Shared/Assets/AssetAudit.luau
-- Pure: pass in the names of VFX templates and audio banks, so it also runs under Lune.
local AssetIds = require("./AssetIds")
local MoveTypes = require("../MoveData/MoveTypes")

local AssetAudit = {}

local PLACEHOLDER = "rbxassetid://0"

-- expectedOwner: e.g. "group:12345". Returns a list of problems (empty = pass).
function AssetAudit.run(
	moves: { [string]: MoveTypes.MoveDef },
	ids: AssetIds.Table,
	vfxTemplates: { [string]: boolean },
	sfxBanks: { [string]: boolean },
	expectedOwner: string
): { string }
	local problems: { string } = {}
	local function bad(msg: string)
		table.insert(problems, msg)
	end

	for moveId, def in moves do
		-- anim.id is either a registry key (new) or a raw rbxassetid (old schema).
		local animRef = def.anim.id
		if string.match(animRef, "^rbxassetid://") then
			bad(`{moveId}: anim.id is a raw asset id; move it into AssetIds.anim`)
		elseif ids.anim[animRef] == nil then
			bad(`{moveId}: clip key "{animRef}" not in AssetIds.anim`)
		end
		for _, hit in def.hits do
			if hit.hooks.vfx ~= "" and not vfxTemplates[hit.hooks.vfx] then
				bad(`{moveId}/{hit.marker}: VFX template "{hit.hooks.vfx}" missing`)
			end
			if hit.hooks.sfx ~= "" and not sfxBanks[hit.hooks.sfx] then
				bad(`{moveId}/{hit.marker}: SFX bank "{hit.hooks.sfx}" missing`)
			end
		end
	end

	local kinds: { [string]: { [string]: AssetIds.Entry } } = {
		anim = ids.anim, sfx = ids.sfx, tex = ids.tex, mesh = ids.mesh,
	}
	for kind, entries in kinds do
		for key, entry in entries do
			if entry.id == PLACEHOLDER then
				bad(`{kind}:{key} is still a placeholder`)
			elseif not string.match(entry.id, "^rbxassetid://%d+$") then
				bad(`{kind}:{key} has a malformed id "{entry.id}"`)
			end
			if entry.owner ~= expectedOwner then
				bad(`{kind}:{key} owner is {entry.owner}, expected {expectedOwner}`)
			end
		end
	end

	table.sort(problems)
	return problems
end

return AssetAudit
```

In Roblox, build `vfxTemplates` from `ReplicatedStorage.Combat.VFX.Moves:GetChildren()` (plus `ServerStorage.Combat.TestKits` in test places) and `sfxBanks` from your bank table. Under Lune in CI, pass a names list exported from the place, or skip the template check there and run it at server start. The `owner` field is what you *wrote down*. Prove it with the live load check in a test server ([[Asset Ownership Backups and Creator Store Hygiene]]) and the `GetProductInfoAsync` type check in [[Validating Move Data at Startup]].

## 5. CI grep for stray ids [Ours, Untested]

```bash
# Fail if any asset id appears in code outside the registry data module.
if grep -rnE 'rbxassetid://[0-9]+|rbxasset://|"[0-9]{8,}"' src \
     --include='*.luau' --include='*.lua' \
     | grep -v 'Assets/AssetIds.luau'; then
  echo "Hard-coded asset ids found (move them into AssetIds)"; exit 1
fi
```

The bare-number pattern catches `Animation.AnimationId = "12345678901"` style ids. Tune it if it catches real numbers.

## 6. Bulk uploads with Open Cloud [LihFolk, citing Docs]

- **Create:** `POST https://apis.roblox.com/assets/v1/assets`, multipart form with a `request` JSON field (`assetType`, `displayName`, `description`, `creationContext.creator` with `groupId` or `userId`) and a `fileContent` field. It returns an operation path; poll `GET .../assets/v1/operations/{operationId}` until `done`, then read `assetId` and the moderation state. The Assets endpoints are marked **Beta**.
- **Auth:** API key in `x-api-key`, or OAuth with `asset:read`/`asset:write`. Create the key for the **group** creator, keep it in a secret store, restrict by IP, one key per purpose. Never commit or print it.
- **Types:** Audio (mp3, ogg, wav, flac), Decal/images (png, jpeg, bmp, tga), Model (fbx, gltf, glb, rbxm, rbxmx), Animation (rbxm, rbxmx; files edited outside Studio may not upload or work). Most types can't be updated in place, so a re-upload means a new id and a registry edit.
- **Write the id map after every successful upload** (append to the CSV or JSON as you go), skip files whose hash is already mapped, and back off on HTTP 429 and 5xx. A crash otherwise loses the run's ids and the re-run uploads duplicates.
- **Quota conflict:** the LihFolk Open Cloud note lists 100 audio uploads a month (ID-verified) for the API, while [[Combat Audio in Roblox - Sound vs Audio API]] lists 2,000 per 30 days (ID-verified) for audio uploads in general. Check the current upload page before planning a big sound batch **[Disputed]**.

## Common mistakes

- `"rbxassetid://..."` literals in controllers, EffectPlayer branches and Tool scripts. One re-upload and you're grepping the whole codebase.
- Preloading on the first hit instead of when the kit is chosen, so the first use of every move is silent or late.
- Calling `PreloadAsync` on everything at join, blocking the loading screen on assets no one sees.
- A registry entry with no owner column, so a personal upload slips into a group game unnoticed.
- Leaving `rbxassetid://0` placeholders and finding out from players.
- Writing the Open Cloud id map only at the end of the run.

## Checklist

- [ ] `AssetIds` is the only file with asset ids (CI grep passes).
- [ ] Every entry has `owner = "group:<id>"` and a `source` path.
- [ ] `AssetAudit.run` passes in CI and at server start; placeholders fail it.
- [ ] Kit clips and textures preloaded on kit selection (client), audio pool warmed.
- [ ] Animator tracks loaded once per character and reused.
- [ ] Open Cloud key is group-scoped, secret, IP-restricted; id map written per upload.

## Sources

- Roblox API reference, ContentProvider (PreloadAsync, GetAssetFetchStatus, GetAssetFetchStatusChangedSignal, Preload deprecated): https://create.roblox.com/docs/reference/engine/classes/ContentProvider
- Roblox API reference, AssetFetchStatus enum: https://create.roblox.com/docs/reference/engine/enums/AssetFetchStatus
- Roblox docs, Assets and asset privacy: https://create.roblox.com/docs/projects/assets/privacy
- LihFolk Vault V2: Asset Upload Automation with Open Cloud; Animation Asset Permissions and Groups; AnimationTrack Reference; Loading Screen Skip and First-Session Goals
- Vault notes: [[Validating Move Data at Startup]], [[Uploading and Testing VFX Textures in Roblox]], [[Combat Audio in Roblox - Sound vs Audio API]]

Related: [[Combat Asset Naming and Folder Structure]] · [[Roblox Packages for Combat Content]] · [[New Move Production Workflow]] · [[Combat Systems MOC]]

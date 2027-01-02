---
tags: [combat, monetisation, processreceipt, developer-products, idempotency, datastore, cosmetics, battle-pass, remotes, security, luau, roblox]
source_confidence: medium-high for the API contract (MarketplaceService reference read from the creator-docs repository on 2026-11-05; LihFolk V2 receipt notes checked against docs in Oct 2026); the code is ours, strict Luau, untested
updated: 2026-11-05
---
# Purchases and Receipts for Combat Cosmetics

> [!tldr]
> - **One server script owns `MarketplaceService.ProcessReceipt`.** The docs say to set it once, in a single server script. A second assignment silently replaces the first. `BindReceiptHandler` (filtered per product ID) is the alternative; unmatched receipts fall through to `ProcessReceipt`.
> - **Idempotent, durable, atomic:** store processed `PurchaseId`s **inside the player's own profile**, the same document the grant changes. Grant and mark with no yield between them, save, and only then return `PurchaseGranted`. Any doubt (player not in this server, profile not loaded, unknown product, failed save) returns `NotProcessedYet`.
> - Per the docs, `NotProcessedYet` is retried only when the player starts another developer-product purchase on the same server or **rejoins any server**. Unprocessed receipts wait; don't rely on a refund timer.
> - **Refuse at prompt time, never at receipt time.** Owned cosmetics, an ended season or a restricted player are checked in the server's prompt remote. Once a receipt arrives, it is paid: grant it or compensate.
> - Cosmetic-specific rules: a duplicate cosmetic receipt grants compensation Shards; season premium is granted **even after the season ended**; Shards spending and equipping are separate server-validated remotes; equip is blocked while combat-tagged.
> - The code below is **strict Luau, untested**. Test it with Studio test purchases and forced save failures before shipping.

Labels: **[Docs]** · **[LihFolk]** · **[Ours]**.

## 1. The contract (docs, 2026-11-05)

| Fact | Detail |
|---|---|
| Callback | `ProcessReceipt(receiptInfo) -> Enum.ProductPurchaseDecision` |
| `receiptInfo` | `PurchaseId`, `PlayerId`, `ProductId`, `PlaceIdWherePurchased`, `CurrencySpent`, `CurrencyType` (always Robux), `ProductPurchaseChannel` |
| `PurchaseGranted` | Tells Roblox the sale succeeded. Return it only after the grant is saved |
| `NotProcessedYet` | Called again only when the user starts another developer-product purchase on the same server or rejoins any server |
| Owner | Set the callback once, in a single server script |
| Alternative | `BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, handler, {productIds})` returns an `RBXScriptConnection`; the handler returns `Enum.ReceiptDecision.Processed` or `NotProcessedYet`. One filtered handler per product, at most one catch-all; a duplicate registration throws **[LihFolk]** |
| Prompt events | `PromptProductPurchaseFinished` is for UI only and does not confirm a purchase **[LihFolk, Docs]** |
| Passes | Permanent perks (emote slots) can be game passes: check with `UserOwnsGamePassAsync` on the server and handle `PromptGamePassPurchaseFinished` for the in-session unlock |
| Prices | Read with `GetProductInfoAsync`. Regional and Plus prices differ from your default **[LihFolk]** |

## 2. Product design for a cosmetic shop [Ours]

| Product key | Kind | Grant | Duplicate-receipt rule |
|---|---|---|---|
| `Shards_500` … `Shards_6000` | Currency | `+N Shards` | Always grant (repeatable) |
| `Skin_<id>` | Direct cosmetic | `Owned[id] = true` | Already owned → compensate with its Shard value |
| `Bundle_<id>` | Fixed bundle | Several cosmetics | Grant missing items, compensate owned ones |
| `Season_<id>_Premium` | Battle pass | `Seasons[id].Premium = true` | Already premium → compensate. Season ended → **still grant** (claims stay open via lazy finalisation) |

Product **keys** are stable forever; IDs can change. Retired products keep their grant code, so pending receipts still resolve **[LihFolk]**.

## 3. ReceiptService (server, strict Luau, untested)

Assumes a session-locked profile module (ProfileStore-style) with `GetProfileAsync(player, timeout): Profile?` and `SaveNowAsync(player): boolean`, as in LihFolk's "Developer Products and ProcessReceipt".

```lua
--!strict
-- ServerScriptService/Shop/ReceiptService.server.luau
-- The ONLY script in the place that assigns MarketplaceService.ProcessReceipt. UNTESTED SKETCH.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")

local PlayerData = require(ServerScriptService.Data.PlayerData)
local Catalog = require(ServerScriptService.Shop.Catalog)

type SeasonState = { Premium: boolean, Claimed: { [string]: boolean } }
type ProfileData = {
	Shards: number,
	Owned: { [string]: boolean }, -- cosmetic id -> owned
	Seasons: { [string]: SeasonState },
	Receipts: { [string]: number }, -- PurchaseId -> os.time()
	ReceiptOrder: { string },
	PurchaseLog: { { Key: string, Robux: number, At: number } },
}
export type ProductSpec = {
	Id: number,
	Kind: "Shards" | "Cosmetic" | "Bundle" | "SeasonPremium",
	Amount: number?, -- Shards granted
	Items: { string }?, -- cosmetic ids
	SeasonId: string?,
	CompensateShards: number, -- paid out if the buyer already owns the content
}

local MAX_RECEIPTS = 200
local PROFILE_WAIT = 15

-- Pure, non-yielding grant. Returns false only if the spec is malformed.
local function grant(data: ProfileData, spec: ProductSpec): boolean
	if spec.Kind == "Shards" then
		local amount = spec.Amount
		if amount == nil or amount <= 0 then
			return false
		end
		data.Shards += amount
		return true
	elseif spec.Kind == "Cosmetic" or spec.Kind == "Bundle" then
		local items = spec.Items
		if items == nil or #items == 0 then
			return false
		end
		local owned = 0
		for _, id in items do
			if data.Owned[id] then
				owned += 1
			else
				data.Owned[id] = true
			end
		end
		if owned == #items then
			data.Shards += spec.CompensateShards -- duplicate buy: never "nothing"
		end
		return true
	elseif spec.Kind == "SeasonPremium" then
		local seasonId = spec.SeasonId
		if seasonId == nil then
			return false
		end
		local season = data.Seasons[seasonId]
		if season == nil then
			season = { Premium = false, Claimed = {} }
			data.Seasons[seasonId] = season
		end
		if season.Premium then
			data.Shards += spec.CompensateShards
		else
			season.Premium = true -- granted even if the season has ended
		end
		return true
	end
	return false
end

local keyById: { [number]: string } = {}
for key, spec in Catalog :: { [string]: ProductSpec } do
	if spec.Id ~= 0 then
		assert(keyById[spec.Id] == nil, `[Receipts] duplicate product id {spec.Id}`)
		keyById[spec.Id] = key
	end
end

local inFlight: { [string]: true } = {}

local function processReceipt(receiptInfo: { [string]: any }): Enum.ProductPurchaseDecision
	local purchaseId = tostring(receiptInfo.PurchaseId)
	local key = keyById[receiptInfo.ProductId :: number]
	if key == nil then
		warn(`[Receipts] unknown product {receiptInfo.ProductId} ({purchaseId})`)
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local spec = (Catalog :: { [string]: ProductSpec })[key]

	local player = Players:GetPlayerByUserId(receiptInfo.PlayerId)
	if player == nil or inFlight[purchaseId] then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	inFlight[purchaseId] = true

	local decision = Enum.ProductPurchaseDecision.NotProcessedYet
	local ok, err = pcall(function()
		local profile = PlayerData.GetProfileAsync(player, PROFILE_WAIT)
		if profile == nil then
			return
		end
		local data = profile.Data :: ProfileData

		if data.Receipts[purchaseId] == nil then
			-- Grant and mark in the SAME document with no yield in between.
			if not grant(data, spec) then
				warn(`[Receipts] malformed spec {key}`)
				return
			end
			data.Receipts[purchaseId] = os.time()
			table.insert(data.ReceiptOrder, purchaseId)
			table.insert(data.PurchaseLog, { Key = key, Robux = receiptInfo.CurrencySpent or 0, At = os.time() })
			while #data.ReceiptOrder > MAX_RECEIPTS do
				local oldest = table.remove(data.ReceiptOrder, 1)
				if oldest then
					data.Receipts[oldest] = nil
				end
			end
		end
		-- New or already-marked: acknowledge only once the document is durably saved.
		if PlayerData.SaveNowAsync(player) then
			decision = Enum.ProductPurchaseDecision.PurchaseGranted
		end
	end)
	inFlight[purchaseId] = nil
	if not ok then
		warn(`[Receipts] {purchaseId}: {err}`)
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	return decision
end

MarketplaceService.ProcessReceipt = processReceipt
```

Why it is shaped like this:
- The marker lives in the profile, so a crash can't save one without the other. A separate "receipts" DataStore plus a later autosave can lose purchases **[LihFolk]**.
- `inFlight` stops a concurrent re-delivery inside one server; the session lock covers other servers.
- A receipt whose marker already exists still waits for a successful save before it is acknowledged (the earlier grant may still be only in memory).
- A duplicate grants compensation, so a player is never charged for nothing.
- Analytics (`AnalyticsService:LogEconomyEvent`) go **after** the decision, wrapped in `pcall`, and never affect it.

## 4. The prompt remote and Shards spending (server, untested)

```lua
--!strict
-- ServerScriptService/Shop/ShopService.server.luau. UNTESTED SKETCH.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local PlayerData = require(ServerScriptService.Data.PlayerData)
local Catalog = require(ServerScriptService.Shop.Catalog)
local ShardPrices = require(ServerScriptService.Shop.ShardPrices) -- { [cosmeticId]: number }
local Seasons = require(ServerScriptService.Shop.Seasons) -- Seasons.isActive(id): boolean

local Remotes = ReplicatedStorage.Remotes
local RequestPrompt = Remotes.RequestPrompt :: RemoteEvent
local BuyWithShards = Remotes.BuyWithShards :: RemoteEvent

local last: { [Player]: number } = {}
local function throttled(player: Player, gap: number): boolean
	local now = os.clock()
	if (last[player] or 0) > now - gap then
		return true
	end
	last[player] = now
	return false
end
Players.PlayerRemoving:Connect(function(p)
	last[p] = nil
end)

RequestPrompt.OnServerEvent:Connect(function(player: Player, key: unknown)
	if typeof(key) ~= "string" or #key > 64 or throttled(player, 1) then
		return
	end
	local spec = Catalog[key]
	if spec == nil or spec.Id == 0 then
		return
	end
	local profile = PlayerData.GetLoaded(player) -- non-yielding; nil until loaded
	if profile == nil then
		return
	end
	local data = profile.Data
	-- Refuse HERE, never in ProcessReceipt.
	if spec.Kind == "Cosmetic" and spec.Items and data.Owned[spec.Items[1]] then
		return
	end
	if spec.Kind == "SeasonPremium" then
		local sid = spec.SeasonId :: string
		if not Seasons.isActive(sid) or (data.Seasons[sid] and data.Seasons[sid].Premium) then
			return
		end
	end
	MarketplaceService:PromptProductPurchase(player, spec.Id)
end)

-- Shards -> cosmetic: an in-profile transaction, no receipt involved.
BuyWithShards.OnServerEvent:Connect(function(player: Player, cosmeticId: unknown)
	if typeof(cosmeticId) ~= "string" or #cosmeticId > 64 or throttled(player, 0.5) then
		return
	end
	local price = ShardPrices[cosmeticId]
	local profile = PlayerData.GetLoaded(player)
	if price == nil or profile == nil then
		return
	end
	local data = profile.Data
	if data.Owned[cosmeticId] or data.Shards < price then
		return
	end
	-- Check, deduct and add with no yield in between.
	data.Shards -= price
	data.Owned[cosmeticId] = true
end)
```

The equip remote follows the same pattern: type and length check, rate limit, `data.Owned[id]`, slot valid for that item, **not combat-tagged** ([[Combat Tagging and Combat Logging]]), then `player:SetAttribute("Cos_WeaponSkin", id)` and save the loadout. Clients render from the attribute ([[Cosmetic Monetisation for Combat Games]]). Attributes a client sets locally never replicate, so a spoofed skin shows only on the cheater's screen.

## 5. If you ever add random items
Route every random product through one server `PolicyGate` that **fails closed** (a missing key or an error counts as restricted). Refuse the prompt for restricted players, and keep a non-random equivalent. If a restricted player's receipt somehow arrives, grant the fixed equivalent, never the roll. The displayed odds and the server roll must come from one table **[LihFolk: Regional Compliance; Paid Random Items and Odds Disclosure in Practice]**.

## 6. Tests (Studio test purchases don't charge)
1. Buy, make `SaveNowAsync` return false, rejoin: granted exactly once.
2. Two quick buys of the same Shards pack: two grants, two markers.
3. Buy, leave instantly: granted on the next join.
4. Buy an owned skin through a forced prompt: compensation Shards, no error.
5. Season premium receipt after `Seasons.isActive` turns false: still granted.
6. Grep the codebase: exactly one `ProcessReceipt =`.
7. Fire `RequestPrompt` with junk (numbers, 10 KB strings, unknown keys) and `BuyWithShards` 50×/s: nothing breaks, rate limit holds ([[Anti-Exploit for Combat]]).

## Common mistakes
(From LihFolk's "Common mistakes" for receipts and compliance, applied to cosmetics.)
- Granting in `PromptProductPurchaseFinished` or from any client signal.
- Returning `PurchaseGranted` before the save succeeds.
- Receipt marker in a different DataStore from the grant.
- Two scripts assigning `ProcessReceipt`, or two `BindReceiptHandler` registrations for one product.
- Yielding inside a grant (DataStore calls, `task.wait`).
- Refusing at receipt time (ended season, owned skin), which leaves paid receipts that never clear.
- Hard-coded prices instead of `GetProductInfoAsync`.
- No purchase log, so support can't answer "I bought it and got nothing".
- Client-only `PolicyService` gating; failing open when the policy call errors.
- Equipping cosmetics mid-fight, or trusting a client-sent "equipped" list.

## Checklist
(LihFolk's receipt checklist, adapted.)
- [ ] Exactly one `ProcessReceipt` assignment (or filtered `BindReceiptHandler`s, at most one catch-all).
- [ ] Player missing, profile missing, unknown product or failed save → `NotProcessedYet`.
- [ ] Grant and `PurchaseId` marker in the same saved document; repeated receipts grant nothing new.
- [ ] Every catalogue entry has a valid spec; duplicate IDs assert at startup.
- [ ] `PurchaseGranted` only after a successful save.
- [ ] Owned and season rules enforced at prompt time; duplicates compensated.
- [ ] Retired products keep their grant code; product keys never reused.
- [ ] Purchase log kept; a data-wipe plan re-grants purchases from the log.
- [ ] Shards purchases and equips validated server-side and rate-limited; equip blocked in combat.
- [ ] Economy events logged after the grant, inside `pcall`.

## Sources
- Roblox creator docs, [MarketplaceService](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) (ProcessReceipt decisions and retry trigger, receiptInfo fields, single-script rule, BindReceiptHandler signature and filter, subscription and pass methods, GetUsersPriceLevelsAsync), read from the creator-docs YAML on 2026-11-05.
- Roblox creator docs, [Paid random items](https://create.roblox.com/docs/production/monetization/paid-random-items).
- LihFolk Vault V2: Developer Products and ProcessReceipt (full Common mistakes and Checklist followed); Regional Compliance - Paid Random Items and Country Rules; Paid Random Items and Odds Disclosure in Practice; Battle Pass and Season Design (boundary receipts, retroactive premium); Subscriptions and Premium Payouts.

Related: [[Cosmetic Monetisation for Combat Games]] · [[Monetisation in Roblox Combat Games]] · [[Anti-Exploit for Combat]] · [[Seasons Tiers and Leaderboards]] · [[Combat Systems MOC]]

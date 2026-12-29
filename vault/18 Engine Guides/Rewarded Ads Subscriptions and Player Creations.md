---
title: Rewarded Ads Subscriptions and Player Creations
date: 2026-12-28
tags: [engine, monetization]
status: researched
---

# Rewarded Ads Subscriptions and Player Creations

Three newer ways to earn: rewarded video ads, subscriptions, and items or avatars that players create in the game. Always pay for *comfort and looks*, never for saving a life faster.

## Rewarded video ads
A player chooses to watch 6 to 30 seconds and gets a reward. Your game must be public with at least 2,000 unique visitors a month, and you must be 13+ and ID-checked. The reward must be a **developer product**, never Robux.

```lua
-- Server. Show the button only when the client saw PlayerIsAvailable from GetAdAvailabilityNowAsync.
local reward = AdService:CreateAdRewardFromDevProductId(PRODUCT_ID)
local ok, result = pcall(function()
	return AdService:ShowRewardedVideoAdAsync(player, reward)
end)
if not ok or result ~= Enum.ShowAdResult.ShowCompleted then
	tell(player, "No video right now.")
end
```

Grant in `ProcessReceipt`, like any product. Do not also grant here, or the player gets it twice. Keep the player safe while the ad plays.

## Subscriptions
For monthly value that renews: a club uniform, a bigger garage. Check on join and when it changes; never save "is subscriber" as a fact.

```lua
local ok, status = pcall(MarketplaceService.GetUserSubscriptionStatusAsync, MarketplaceService, player, SUBSCRIPTION_ID)
local member = ok and status.IsSubscribed
```

## Player creations
`AvatarCreationService` lets players make and buy avatar items in your game. It needs an avatar creation token, bought in the Creator Dashboard. This spends money: plan it as its own project.

## Paid random items
Before you show or sell one, check `ArePaidRandomItemsRestricted` with `PolicyService`, and print the chance of every outcome.

## Common mistakes
- An ad button that is always visible and often fails.
- Treating a failed status check as "not a member" and taking items away. Keep the last known state until you know.

## How to test
Ads do not play in Studio: on 2026-12-28 the availability call returned `InternalError` in an unpublished place, so handle that answer. Test purchases in Studio cost nothing. **The code above was not run.**

## References
- [Rewarded video ads](https://create.roblox.com/docs/en-us/production/promotion/rewarded-video-ads.md) — official docs · opened 2026-12-28
- [Avatar creation token](https://create.roblox.com/docs/en-us/production/monetization/avatar-creation-token.md) — official docs · opened 2026-12-28

See also: [[Monetization Patterns]] · [[Shop and Monetization UI]]

Links: [[Engine Guides MOC]] · [[00 Home]]

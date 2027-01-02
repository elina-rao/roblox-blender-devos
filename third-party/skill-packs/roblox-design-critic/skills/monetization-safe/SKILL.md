---
name: monetization-safe
description: Use when designing or reviewing Roblox Robux products, passes and shops. Keeps purchases free of dark patterns, shows odds wherever random appears, and uses PolicyService fallbacks for restricted players.
license: MIT
---
# Monetization safe

Use for Robux products and passes. Keep a single locked product list for the project, and change it only with the owner's sign-off.

## Steps
1. Know what each product is: a pass (lasting perk), a developer product (consumable) or a seasonal product. Free trials give a small perk only. Promo codes give items or cosmetics, never premium currency.
2. Random rewards: if a pack is random, it is random only on the free track; paid tiers give a fixed bundle. Restricted-region fallback via PolicyService (`ArePaidRandomItemsRestricted`); show odds that add to 100%.
3. Paid eggs or loot are cosmetic only, with a PolicyService check; odds on the purchase screen.
4. Skips (timer skips, tier skips) stay optional; never gate the core verbs (plant, water, harvest, sell).
5. Shop screen only for Robux calls to action; no Robux icons in empty slots. One receipt handler, dedupe by PurchaseId.
6. Never spend real money testing purchases; use test purchases in a copy place.

## Inputs
- Product catalog draft

## Outputs
- Safe layout mockup
- Compliance checklist

## Self-check
- [ ] No fake urgency, no pressure copy aimed at kids.
- [ ] Odds shown wherever random appears; PolicyService checked.
- [ ] Core loop playable without paying.
- [ ] Receipt handling deduped.

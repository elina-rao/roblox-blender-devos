---
name: hud-ui-build
description: Use when building Roblox UI or HUD mockups and in-game screens. One screen per mockup, layouts at desktop, landscape phone and portrait phone sizes, 48 px tap targets, proof from a real in-game shot.
license: MIT
---
# HUD and UI build

Build one Roblox UI screen at a time. Pick the look from research and approved refs, then prove it in Studio.

## Steps
1. One screen per mockup (never stack shop, collection and settings). Name the surface type first, then choose styles.
2. Layouts at 1920x1080 (desktop), 667x375 (landscape phone) and 390x844 (portrait phone). Min tap target 48 px. Respect safe insets and the topbar offset.
3. Prove it with a real in-game Studio shot, not a mock or demo harness. Outside critic only; no self-scored 10s.
4. Batch fixes per [`fix-batch-then-shoot`](https://github.com/arcade-kitten/no-fake-done), if installed: apply all critic fixes in one batch, then re-grade once.

## Inputs
- Screen list, reference boards

## Outputs
- Mockups + real in-game captures + an index

## Example
- Collection screen: grid, silhouettes for undiscovered items, rarity colors, completion %.

## Self-check
- [ ] One screen per mockup.
- [ ] All three sizes laid out; tap targets 48 px or more.
- [ ] Real in-game capture attached; graded by an outside critic.

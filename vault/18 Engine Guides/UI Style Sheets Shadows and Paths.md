---
title: UI Style Sheets Shadows and Paths
date: 2026-12-28
tags: [engine, ui, styling]
status: verified
---

# UI Style Sheets Shadows and Paths

Three newer UI tools: style sheets (one place for colours and sizes), `UIShadow` (real soft shadows) and `Path2D` (curves and lines).

## Style sheets
Use them when more than a couple of screens share a look, or when you want themes such as day, night and high contrast. Tokens are attributes on one sheet; rules use them with `$`.

```lua
local tokens, sheet = Instance.new("StyleSheet"), Instance.new("StyleSheet")
tokens:SetAttribute("Alert", Color3.fromRGB(255, 140, 0))
local derive = Instance.new("StyleDerive")
derive.StyleSheet, derive.Parent = tokens, sheet
local rule = Instance.new("StyleRule")
rule.Selector = "TextLabel.Alert" -- a TextLabel with the tag "Alert"
rule:SetProperty("TextColor3", "$Alert")
rule.Parent = sheet
local link = Instance.new("StyleLink")
link.StyleSheet, link.Parent = sheet, screenGui
```

Change the token once and every label follows. A wrong selector does not error: read `rule.SelectorError`.

## UIShadow
Parent it to a frame. `BlurRadius` is a `UDim`; `Offset` and `Spread` are `UDim2`. Since December 2026 it also has `Inset` for inner shadows and follows a child `UIGradient`. One soft shadow under a panel reads better than an outline on everything.

## Path2D
For a route line, a heart-rate curve or a radar sweep. Add control points with `SetControlPoints`. It draws in a `ScreenGui`, not in the world.

## Common mistakes
- Setting a property by hand on an instance that also has a rule. The hand-set value wins, and the theme seems broken.
- Shadows on 50 list rows. Put one on the list.
- Theme sets with different token names.

## How to test
**Tested 2026-12-28**: the rule accepted the token with no selector error, and a `UIShadow` with blur and offset was created. The full theme swap and `Path2D` drawing were not checked by eye.

## References
- [UI styling](https://create.roblox.com/docs/en-us/ui/styling.md) — official docs · opened 2026-12-28
- [Week of 14 December 2026](https://create.roblox.com/docs/en-us/updates/2026-12-14.md) — official release notes · UIShadow changes

See also: [[UI Design Principles for Roblox]] · [[UI MOC]]

Links: [[Engine Guides MOC]] · [[00 Home]]

---
tags: [game-feel, ui, mobile, touch, hud, safe-area, thumb-zone, roblox, pvp]
source_confidence: medium-low
updated: 2026-11-05
---
# Mobile Combat Button Layout

> [!tldr]
> - Most Roblox sessions are on mobile (Roblox docs). For a battlegrounds-style game the touch cluster *is* the game for most players. Design it first, not as a port.
> - Left thumb: movement only. Right thumb: one **big M1** near where it rests, with Block and Dash next to it and Skills 1–4 in an arc above and to the left. The Ultimate sits apart so it can't be pressed by accident. Keep buttons out of the left thumbstick zone (DevForum).
> - Size buttons relative to Roblox's jump button, which is 70 px on small screens and 120 px on large ones, switching at a 500 px short side (DevForum reading of the default scripts). The smallest tap target is about 44–48 px (platform guidelines, rule of thumb).
> - Put the cluster in a `ScreenGui` with `ScreenInsets = CoreUISafeInsets` (Roblox's recommended setting for interactive UI). Store custom positions as **scale inside that safe area**, never pixels.
> - Cut buttons by design: auto-run, Feint folded into Block, and stick direction for dash direction. Ship a layout editor (drag, resize, opacity, left-handed mirror).

## Thumb zones (landscape)

```
+--------------------------------------------------------------+
| [Roblox top bar]                 (objective / combat tag)     |
|                                                               |
|                                              [Lock]   (ULT)   |
|      camera drag area (both halves             [S4]           |
|      where no button sits)                [S3]     [S2]       |
|                                              [S1]             |
|                                       [Dash]                  |
|   ( move stick )                         [Block]  ( M1 )      |
|   left thumb zone                                  [Jump]     |
+--------------------------------------------------------------+
```

- **Left thumb zone** (bottom-left third): Roblox's dynamic thumbstick. Put no combat buttons here, because a misplaced tap stops movement (DevForum guidance).
- **Right resting point**: where the thumb lands on its own, near the bottom-right corner, slightly in from the edge. M1 goes here because it is the most-pressed verb. Microsoft's touch guidance for streamed games likewise puts the biggest button for the most-used action in the inner right area (secondary source, rule of thumb).
- **Arc**: other buttons follow the arc the thumb sweeps around its pivot. Reach gets worse up and left, so put the most frequent verbs closest: Block and Dash, then Skills 1–4, with the Ultimate last.
- **Jump**: keep Roblox's jump in its default spot or replace it with your own in the same spot. Players' muscle memory comes from every other Roblox game.

## Sizes (rule of thumb, sized against the jump button)

| Button | Size vs jump | Small phone (jump 70) | Tablet (jump 120) | Notes |
|---|---|---|---|---|
| M1 | 1.2–1.3× | ~85–90 | ~145–155 | Biggest; holding repeats the chain |
| Block | 1.0× | 70 | 120 | Hold = guard, tap = parry, press during own startup = feint |
| Dash | 1.0× | 70 | 120 | Direction from the move stick |
| Skill 1–4 | 0.75–0.85× | ~55–60 | ~90–100 | Cooldown sweep and number on the button |
| Ultimate | 0.9× | ~63 | ~108 | Charge ring; separated by a gap of at least half a button |
| Lock-on, run toggle | 0.6× | ~44 (floor) | ~72 | Low frequency |

- **Floor**: nothing smaller than about 44 px even at the smallest user scale (Apple HIG 44 pt and Material 48 dp, applied as a rule of thumb; the LihFolk UI kit uses 44 px taps and 8 px gaps).
- **Gaps** of at least 8 px between hit areas. A tap that lands between two buttons should do nothing rather than the wrong verb.
- **Invisible hit pads**: a small visual can have a larger transparent hit area (LihFolk reference project: 48 px pads on small buttons). Hit pads must not overlap.
- **Jump reference sizes**: the DevForum reading of the default touch scripts gives jump 70×70 at offset (-95, -90) from the bottom-right when the screen's short side is 500 px or less, and 120×120 at (-170, -210) otherwise. These are Roblox internals and can change, so recompute when you upgrade the player scripts.

## Safe areas

| ScreenGui | `ScreenInsets` | Why |
|---|---|---|
| TouchCombat (the cluster) | `CoreUISafeInsets` | Clear of notches, rounded corners and Roblox's top bar. Docs recommend it for interactive UI |
| Full-screen hit flashes, vignettes, letterbox | `None` | Must reach the physical edge; noninteractive only |
| Custom top-row buttons beside Roblox's menu | `TopbarSafeInsets` | Flexes with the top bar's content |

- A `ScreenGui` with insets is a smaller virtual screen. `UDim2.fromScale(1, 1)` fills the safe area, not the display.
- `IgnoreGuiInset = true` now means `DeviceSafeInsets` (still respects the notch), not true fullscreen (LihFolk "Safe Areas and Insets").
- Landscape flips left and right. A notch can be on either side, so test both orientations.

## Button behaviour

- **Fire on press.** Bind through IAS `InputBinding.UIButton` (the press drives `Pressed`) or handle `InputBegan`. Don't use `Activated` for combat ([[Cross-Device Combat Input Architecture]]).
- **Hold M1** repeats the chain at the server cadence, so tapping speed doesn't decide fights.
- **Touches that begin elsewhere must not trigger a button.** A thumb dragging the camera across Block must not start blocking. Only respond to touches that began on the button (LihFolk layout editor note).
- **Camera drag** stays available in the empty right-hand area. Leave a band between the cluster and the screen centre.
- **Cooldowns on the button itself**: a radial sweep plus the remaining seconds for anything over 3 s. A ready pulse, kept short, respects `GuiService.ReducedMotionEnabled`. Same language as the PC hotbar ([[Deepwoken Combat Audio and UI Cues]]).
- **State on the button**: Block glows while held, and is greyed out when posture is broken. Unavailable skills dim but stay in place, because moving buttons ruin muscle memory.
- **Haptics**: `GuiButton.PressHapticEffect` exists on buttons (engine dump). Use a light tick for parry success only, not on every press ([[Haptics and Rumble]]).

## Run, shift-lock and camera on touch

- **Run**: auto-run when the stick is pushed past about 90% for a moment, or a small toggle near the top of the stick zone. Guides recommend JJS's "Auto Run" setting for mobile players. Never require holding a run button with the left thumb.
- **Shift-lock equivalent**: `MouseBehavior.LockCenter` does nothing useful on touch ([[Combat Camera]]). Offer a lock toggle (guides report JJS has a lock icon on the left side) that sets `Humanoid.AutoRotate = false` and turns the root to camera yaw each frame. Also offer **soft facing on attack** ([[Mobile Targeting and Soft Lock-on]]), which removes most of the need for shift-lock on touch.
- **Dash direction**: stick direction plus Dash. Swipe-to-dash (one JJS guide mentions it) conflicts with camera drags and is hard to discover. Make it optional at most.

## Layout editor (ship it)

From the LihFolk "Mobile Button Layout Editor" pattern:
1. Settings > Controls > Edit touch layout. The Combat context is disabled while editing.
2. Drag and resize (0.75–1.5×) and an opacity slider (0.3–1). No overlaps, and nothing outside the safe area or inside the stick zone.
3. Save each button's centre as a scale position inside the safe-area container, per account, in a touch-only bucket. The server validates names and clamps numbers.
4. After loading on a different aspect ratio, run an overlap check and nudge or reset buttons, telling the player once.
5. Presets: Default, Left-handed (mirror `x` to `1 - x`), Compact (skills in a straight row above M1).

## Common mistakes

- Porting the PC hotbar: ten small buttons in a row across the bottom, under the thumbs and over the stick zone.
- A separate Feint button, a separate Parry button and a run button. Each extra button costs accuracy on every other button.
- Ult button next to M1, so it fires during a mash.
- Pixel offsets tuned on one phone. Buttons overlap on a 4:3 tablet and sit under the notch on a 20:9 phone.
- Combat buttons fired on `Activated` (release).
- Buttons that steal camera drags, or start a block when the thumb slides across them.
- Cooldown shown only on a PC-style hotbar the touch player can't see.

## Checklist

- [ ] Cluster in a `CoreUISafeInsets` gui; nothing in the left stick zone.
- [ ] M1 largest at the resting point; Block and Dash adjacent; skills in an arc; Ult isolated.
- [ ] Sizes relative to the jump preset; 44 px floor; 8 px gaps; hit pads don't overlap.
- [ ] Press-fired; hold M1 repeats; touches must begin on the button.
- [ ] Cooldown sweep and state on every button.
- [ ] Auto-run, lock toggle and soft facing available.
- [ ] Layout editor with scale positions, opacity, left-handed preset and an overlap check.
- [ ] Tested on a small phone, a large phone and a tablet, in both landscape orientations.

## Sources

- [Roblox docs: Mobile input](https://create.roblox.com/docs/input/mobile) (most sessions are mobile, PreferredInput, orientation, haptics)
- [Roblox docs: ScreenGui](https://create.roblox.com/docs/reference/engine/classes/ScreenGui) and [ScreenInsets enum](https://create.roblox.com/docs/reference/engine/enums/ScreenInsets)
- [DevForum: The correct way to design mobile buttons](https://devforum.roblox.com/t/the-correct-way-to-design-mobile-buttons/2494558) (thumbstick zone vs jump zone, jump presets 70/120 px at a 500 px threshold; community post)
- [games.gg: JJS beginner's guide](https://games.gg/roblox/guides/jujutsu-shenanigans-beginners-guide/) (swipe to dash, dedicated touch buttons) and [TechWiser: JJS controls](https://techwiser.com/jujutsu-shenanigans-controls-guide/) (mobile lock icon)
- Microsoft Touch Adaptation Kit guidance via a secondary summary (largest button for the most-used action in the inner right wheel). Primary page not reached (404); treat as a rule of thumb.
- Apple Human Interface Guidelines (44 pt minimum hit target) and Material Design (48 dp touch target): general platform guidance, applied as a rule of thumb.
- LihFolk Vault V2: "Mobile Button Layout Editor", "Safe Areas and Insets", "Input - UserInputService and ContextActionService" (reference project's combat cluster and 48 px pads), "AI Pitfalls - UI and Input" (44 px taps, 8 px gaps)

Related: [[Cross-Device Combat Input Architecture]] · [[Mobile Targeting and Soft Lock-on]] · [[Mobile Controls in TSB JJS Deepwoken and Blox Fruits]] · [[Combat Controls Accessibility and Device Fairness]] · [[Combat Camera]] · [[Game Feel MOC]]

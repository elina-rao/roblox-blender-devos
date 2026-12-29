---
title: React-Lua and Fusion
date: 2026-12-29
tags: [coding, ui]
status: verified
---

# React-Lua and Fusion

Two libraries where you describe the UI from the data, and they keep the screen up to date. Both work. Neither is needed for a small game.

Tested 2026-12-29 in a Studio playtest: the same shop button in React-Lua 17.2.1 and Fusion 0.3.0. Ten of ten checks passed, and both reacted to a real mouse click.

## Which one
| | Plain Instances | React-Lua | Fusion |
|---|---|---|---|
| Best for | A few fixed screens built in Studio | Large UI, several people, web React experience | Small to medium UI, lots of animation |
| Packages it brings | 0 | 17 | 1 |
| Springs and tweens | `TweenService` | Add a library | Built in |
| Latest release | – | 17.2.1, December 2024 | 0.3, August 2024 (marked beta) |
| Licence | – | MIT | MIT |

Our advice: build the screens in Studio first ([[UI Implementation in Luau]]). Take a library when the same data shows in many places and they drift apart. Use one library, not both.

## The same button in both
`roblox-template/examples/ui/`: `ShopReact.luau`, `ShopFusion.luau` and a test that runs both.

```bash
cd roblox-template/examples/ui
wally install
rojo build -o ui.rbxl
```

Open the file and press Play. The Output shows `UI PASS` lines.

## What we learned
- **Set font and border yourself.** React-Lua keeps the engine's old defaults (Arial, a dark border). Fusion brings its own. The same button looked different until both were set.
- **Clean up.** React: disconnect in the function that `useEffect` returns, and `root:unmount()`. Fusion: put connections in the scope and call `scope:doCleanup()`.
- **Read once more after connecting.** The value may have changed between the first read and the connection.
- Greying out a button is only for show. The server still checks the price. See [[Security and Anti-Exploit]].

## Not tested
Large screens, performance against each other, phones, gamepad.

## References
- [React-Lua](https://github.com/jsdotlua/react-lua) — source, MIT · opened 2026-12-29
- [Fusion](https://github.com/dphfox/Fusion) — source, MIT · opened 2026-12-29

See also: [[UI Tools Plugins and Kits]] · [[UI Style Sheets Shadows and Paths]] · [[Open Source Libraries]]

Links: [[Coding MOC]] · [[00 Home]]

---
title: Reading the MicroProfiler
date: 2026-12-29
tags: [coding, performance]
status: researched
---

# Reading the MicroProfiler

The MicroProfiler shows what every frame spent its time on. Use it before you change anything for speed.

Written from the official docs. **We have not recorded a profile for this note.**

## Step by step
1. Play the game and press `Ctrl+F6` (Mac: `⌘F6`). Each bar at the top is one frame. A tall bar is a slow frame.
2. Press `Ctrl+P` (`⌘P`) on a tall bar to pause.
3. Look at the shape first:

| You see | It means |
|---|---|
| All bars equally tall | Something costly runs every frame |
| Single tall bars | Something runs now and then: spawning, loading, saving |
| Mostly orange bars | Scripts, physics or animation take longest |
| Mostly blue bars | Drawing takes longest: fewer parts, lights and effects |

4. Click the tall bar and follow the widest block downwards until you see a name you know.
5. If it is your script, label the parts and look again:

```luau
debug.profilebegin("NPC decisions")
updateNpcs(dt)
debug.profileend()
```

6. Change one thing. Measure again on the same spot with the same number of players.

## Targets
1,000 divided by the frame rate is the time you have. 60 frames a second is 16.7 ms, 30 is 33.3 ms. An even 30 feels better than a jumpy 60.

## Server and phone
- Server: Developer Console (`F9`) → MicroProfiler → Server, at most 60 frames per recording.
- Phone: turn it on in the in-game settings and open the address it shows in a browser on the same network.
- A fast computer hides problems. Test on the weakest phone you support.

## Common mistakes
- A `profilebegin` without its `profileend`, for example after an early `return`.
- A wait between the two. The label must close in the same frame.
- Tuning Luau while the blue bars say it is the drawing.

## References
- [MicroProfiler](https://create.roblox.com/docs/en-us/performance-optimization/microprofiler.md) — official docs · opened 2026-12-29
- [Walkthrough](https://create.roblox.com/docs/en-us/performance-optimization/microprofiler/use-microprofiler.md) — official docs · opened 2026-12-29

See also: [[Code Performance and Optimization]] · [[Performance Audit Checklist]] · [[Parallel Luau With Actors]]

Links: [[Coding MOC]] · [[00 Home]]

---
title: Performance Audit Checklist
date: 2026-12-13
tags: [performance, checklist, optimization]
status: untested
---

# Performance Audit Checklist

Measure first, then fix. Record numbers in a *Test Report* note.

1. **Frame time:** MicroProfiler on target devices; note the heaviest labels.
2. **Memory:** Developer Console memory tab; look for growth over time ([[Memory Budgets and Leaks]]).
3. **Network:** remote traffic per second ([[Network Bandwidth Budgets and Measuring Them]]).
4. **Rendering:** parts, triangles, unique materials ([[Art Budgets - Triangles Draw Calls Memory]]).
5. **Scripts:** per-frame loops, event connections never disconnected, large table copies.
6. **Effects:** particle counts and lights ([[VFX Performance Budgets and Culling]]).
7. **Mobile:** run the checklist in [[Mobile and Low-End Optimization]].

The LihFolk skill `roblox-performance-audit` gives a measured-fix method.

Links: [[Engineering Practice MOC]] · [[00 Home]]

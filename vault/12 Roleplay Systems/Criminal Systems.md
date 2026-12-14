---
title: Criminal Systems
date: 2026-12-13
tags: [roleplay, crime, design]
status: untested
---

# Criminal Systems

Crime in RP exists to create stories for police and civilians, not to be a separate grind. Original design guidance; untested.

## Design principles

1. **Consequence first.** Every crime activity must have a way to be detected, investigated and punished through [[Police Systems]].
2. **Short, interruptible activities.** Robberies, car theft and smuggling should take a few minutes and be stoppable.
3. **Cooldowns and caps.** Per-player and per-server limits prevent the same robbery being repeated every minute.
4. **No real-world harm content.** Keep activities stylised and within Roblox's rules; check the current community standards before shipping.

## Activity template

| Field | Example question |
|---|---|
| Trigger | How does it start (interaction, item, location)? |
| Detection | Alarm, witness report, camera, dispatch call? |
| Risk | What can the player lose? |
| Reward | Money or items, and where is the sink? |
| Cooldown | Per player and per location |
| Counterplay | How can police or civilians stop it? |

## Engineering

- Rewards, items and cooldowns are server-owned; validate every step in sequence so steps cannot be skipped (the patterns in [[Skill - Roblox Secure Remotes]] apply).
- Illegal items are normal inventory items flagged as contraband ([[Tools and Inventory Systems]]).
- Wanted state and chases: [[Police Chases and Wanted Levels]].
- Test for duplication of rewards with [[Testing Your Own Remotes - Fuzzing and Abuse Tests]].

Links: [[Roleplay Systems MOC]] · [[00 Home]]

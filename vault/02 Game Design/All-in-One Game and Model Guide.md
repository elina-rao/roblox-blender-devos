---
title: All-in-One Game and Model Guide
date: 2027-01-02
tags: [game-design, genres, 3d, models, ads, ai-workflow]
status: researched
---

# All-in-One Game and Model Guide

One start page for any Roblox game and the models it needs. Pick the game type, open the notes it names, then use the build, model and ad lessons below. Full genre detail is in [[Genre Playbooks]].

## Pick the game, get the notes

| Game type | Start with | Models and look |
|---|---|---|
| Brainrot, steal or collect | [[Steal and Collect Tycoon Formula]], [[Steal and Base Systems]] | [[Voxel and Brainrot Model Style]] |
| Simulator, pets, eggs | [[Pet Egg and Gacha Systems]], [[Retention and Progression Systems]] | [[Characters Pets and Creatures]] |
| Roleplay and city life | [[Roleplay Systems MOC]], [[Jobs Businesses and Housing]] | [[Environment Building MOC]], [[Studs Scale and Proportions]] |
| Combat, RPG, battlegrounds | [[Combat Systems]], [[Combat and Ability Animations]] | [[Modeling for Roblox]], [[Combat and Ability VFX]] |
| Horror, rounds, escape | [[Round-Based and Horror Systems]] | [[Horror Environment and Prop Board]], [[Lighting and Atmosphere]] |
| Obby, tower defense, shooter, dress-up, other | The matching section of [[Genre Playbooks]] | [[When to Use Which Fidelity]] |

Every game also needs [[Core Gameplay Loops]], [[Onboarding and First Session]] and [[What Every Roblox Game Needs]].

## Evidence

The lessons below are **CREATOR CLAIM** unless marked otherwise: one developer's experience each, read from video transcripts on 2027-01-02. The videos were not watched, and nothing here was tested in our own games. ForgeGUI sponsored the CallMeDogey, MonarchDev and Developer Dank videos, so treat their praise of that tool as advertising.

## Build with AI

- Give the goal first and ask for a plan in steps. Read and change the plan before any code ([MonarchDev](https://www.youtube.com/watch?v=33IUv27neNo)).
- Build one mechanic at a time and play test each one, instead of one giant prompt ([Developer Dank](https://www.youtube.com/watch?v=Mftq7v8nAcs)). He rebuilt an existing game from screenshots. Use references for how a mechanic works, and keep your own art, names and layout.
- Ask where players get stuck, in three places, before adding anything to sell. Then add one product, not ten ([Bear Builds](https://www.youtube.com/watch?v=0bexm3WvLAA)).
- Do not add every suggested feature. Too many popups and reward wheels make players leave (MonarchDev).
- Let other people play it. You are biased about your own game (MonarchDev).

## Models

1. Start from one clear reference image ([kel](https://www.youtube.com/watch?v=gNSS5lu4Lj0)). An exploded view that shows the separate parts helps with weapons and props ([30dev](https://www.youtube.com/watch?v=svsk8vzmqJI)).
2. Model in Blender, not from Studio parts, when the piece needs detail (kel, 30dev). Simple blockouts can stay as Parts: see [[When to Use Which Fidelity]].
3. Have the AI compare its render with the reference and fix the differences. Set a limit, such as four rounds, because it uses a lot of tokens (30dev).
4. For a detailed look on a light mesh, bake the high-poly textures onto a low-poly version (30dev). Stay under the 20,000 triangle limit per mesh: [[Modeling for Roblox]].
5. Animate on a rig that matches the game's avatar, R15 or R6, then check it in Studio. Expect to fix sliding feet and stretched waists (30dev).

His sword took about an hour and a half to model and about the same again to animate. Save that effort for hero items.

## Ads and first players

| Lesson | Source |
|---|---|
| Test thumbnails first: Plays objective, lifetime budget, $10 over two days | [CallMeDogey](https://www.youtube.com/watch?v=59tHOudTZdw) |
| Aim for at least 2% CTR. Kid-focused games can reach 4 to 5% | CallMeDogey |
| Main ad: daily budget for at least 7 days | CallMeDogey |
| Give a game 8 to 12 days of ads before calling it a flop | Bear Builds |
| $54 of ads brought over 13,000 visits to one game | Bear Builds |

**Judge retention by traffic source.** In one CallMeDogey game, 3% of ad players came back the next day against 11% from the home page. Weak numbers while most players come from ads do not prove that the game is bad. Compare ad players with ad players.

Settings and maths: [[Sponsored Ads and Campaign Math]]. Testing method: [[Thumbnails Icons and Titles]].

## What sells

- A 3 Robux speed boost sold 127,000 times in a game where a boss chases you. A 999 Robux item sold 403 times and earned about the same (Bear Builds).
- The same developer's calm delivery game sold its cheapest item 173 times. Copying a product does not copy the pressure that sold it.
- INFERENCE: calm games such as roleplay need other reasons to buy, for example homes, vehicles and looks. Test one item first.
- Events earn money while the game is busy. They did not stop players from leaving (Bear Builds).
- Check what happens if a player leaves right after paying. The purchase must still arrive.

Prices, odds and rules: [[Monetization Patterns]].

## References

- [How To Advertise Your Roblox Games](https://www.youtube.com/watch?v=59tHOudTZdw) — CallMeDogey, video transcript
- [I Build Roblox Games With Claude. They Made $15,000](https://www.youtube.com/watch?v=0bexm3WvLAA) — Bear Builds, video transcript
- [DON'T Make a Roblox Game With Claude Until You Watch This](https://www.youtube.com/watch?v=33IUv27neNo) — MonarchDev, video transcript
- [I Remade Steal An Egg with AI](https://www.youtube.com/watch?v=Mftq7v8nAcs) — Developer Dank, video transcript
- [How to Create GOOD Roblox Models Using AI](https://www.youtube.com/watch?v=gNSS5lu4Lj0) — kel, video transcript
- [Make INSANE 3D ROBLOX Assets with Claude](https://www.youtube.com/watch?v=svsk8vzmqJI) — 30dev, video transcript

Links: [[Game Design MOC]] · [[3D Assets MOC]] · [[00 Home]]

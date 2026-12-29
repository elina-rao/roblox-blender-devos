---
title: Roblox Coverage Map
date: 2026-12-28
tags: [dashboard, coverage]
status: researched
---

# Roblox Coverage Map

Every Roblox feature area found in the official Creator Docs, and the note that covers it. 81 areas, all with a note as of 2026-12-28.

**COVERED** means a note exists with when to use it, how, and mistakes or tests. It does **not** mean the code was run: each note's `status` says that. The official docs have about 1,000 pages; this map is by area, not by page or class.

## Before this work (2026-12-28)

| State | Areas |
|---|---|
| MISSING | physics sleep and timestepping, avatar backgrounds |
| WEAK | thirteen stub notes (tower defense, libraries, fishing, architecture, rounds, bases, trading, performance, combat, random rewards, three VFX notes); Script Sync and syncback, makeup and Avatar Setup, licensed IP, OAuth and webhooks |

All were filled.

## Studio and workflow

| Area | Status | Read |
|---|---|---|
| Studio windows, settings, shortcuts | COVERED | [[Studio Settings and Shortcuts]] |
| Testing modes, debugger, logs | COVERED | [[Testing Modes - Play Run and Multi-Client]], [[Debugger Breakpoints and Logging]] |
| Files on disk: Script Sync, Rojo | COVERED | [[Script Sync and Rojo Syncback]], [[External Tooling - Rojo Wally Selene StyLua]] |
| Team Create and permissions | COVERED | [[Team Create and Collaboration]], [[Team Create Permissions and Workflows]] |
| Version history, rollback | COVERED | [[Version History and Backups]] |
| Packages and shared assets | COVERED | [[Packages and Asset Reuse]], [[Packages and Shared Assets Across Places]] |
| Importer, FBX and GLB | COVERED | [[3D Importer Settings Reference]], [[Exporting FBX vs GLB]] |
| Places, universes, settings | COVERED | [[Places Universes and Experience Settings]] |
| Plugins | COVERED | [[Studio Tooling Architecture]] |
| Assistant, AI tools, MCP | COVERED | [[Studio Assistant and AI Tools]], [[Setting Up MCP Clients]] |

## Luau and architecture

| Area | Status | Read |
|---|---|---|
| Luau language and types | COVERED | [[Advanced Types - Generics and Type Functions]], [[Luau Engineering Standards]] |
| Events, attributes, tags | COVERED | [[Events Signals and Connections]], [[Instances Attributes and Tags]] |
| Project structure | COVERED | [[Project Architecture and Frameworks]], [[Project Structure and Bootstrapping]] |
| Libraries and licences | COVERED | [[Open Source Libraries]] |
| Performance, Parallel Luau | COVERED | [[Code Performance and Optimization]], [[Luau Performance and Native Codegen]] |

## Networking, security, data

| Area | Status | Read |
|---|---|---|
| Remotes and replication | COVERED | [[Networking and Remotes]] |
| Server Authority and prediction | COVERED | [[Server Authority and Prediction]] |
| Anti-exploit | COVERED | [[Security and Anti-Exploit]], [[Server Authority and Validation]] |
| DataStores and profiles | COVERED | [[Data Saving and Player Profiles]], [[DataStore Fundamentals]] |
| MemoryStore and cross-server | COVERED | [[MemoryStore Service]], [[Cross-Server Messaging]] |
| Deletion requests, service limits | COVERED | [[Player Data Rights and Service Limits]] |
| Open Cloud, OAuth, webhooks, HTTP | COVERED | [[Open Cloud Apps and Webhooks]], [[Open Cloud APIs]], [[HttpService and External APIs]] |
| Teleports, reserved servers, matchmaking | COVERED | [[Matchmaking Parties and Match Servers]], [[Reserved and Private Servers in Practice]] |

## World building

| Area | Status | Read |
|---|---|---|
| Parts, meshes, solid modeling | COVERED | [[Parts Unions and MeshParts]], [[Modeling for Roblox]] |
| Materials and PBR | COVERED | [[SurfaceAppearance PBR Workflow]], [[Materials MaterialVariants and SurfaceAppearance]] |
| Terrain | COVERED | [[Terrain Tools and Terrain API]], [[Custom Terrain Materials]] |
| Procedural and generated models | COVERED | [[Procedural Models]], [[Generated Models in the Game]] |
| Lighting, sky, atmosphere | COVERED | [[Lighting Technologies and Settings]], [[Atmosphere Sky Clouds and Post-Processing]] |
| Water, weather, wind | COVERED | [[Weather System Architecture - State Machine, Transitions and Replication]], [[Wind Weather and Vehicle Constraints]] |
| Streaming and level of detail | COVERED | [[StreamingEnabled]], [[Level of Detail for Vehicles Boats and Buildings]] |
| Scale and level design | COVERED | [[Studs Scale and Proportions]], [[Environment Building MOC]] |

## Physics, vehicles, movement

| Area | Status | Read |
|---|---|---|
| Constraints and movers | COVERED | [[Mover Constraints and Physics Controllers]], [[Cars with Constraints - Suspension Steering and Drive]] |
| Sleep and timestepping | COVERED | [[Physics Sleep and Adaptive Timestepping]] |
| Boats, towing, helicopters | COVERED | [[Boats Towing and Helicopters]], [[Boats Buoyancy and Water]] |
| Seats and crews | COVERED | [[Multi-Seat Vehicles - Driver, Passenger and Gunner Roles]] |
| 2D physics | COVERED | [[2D Collision Physics and Platformer Movement]] |
| Character controllers | COVERED | [[Character Controller Library and Custom Movement]] |
| Pathfinding and NPCs | COVERED | [[Pathfinding]], [[NPC Crossings with Pathfinding Links]] |

## Input, camera, UI, access

| Area | Status | Read |
|---|---|---|
| Input Action System, gamepad, touch | COVERED | [[Input - UserInputService and ContextActionService]], [[Mobile Console and Responsive UI]] |
| Cameras, cutscenes | COVERED | [[Cameras and Cutscenes]], [[Cutscenes and Camera Work]] |
| VR and orthographic camera | COVERED | [[VR and Flat Cameras]] |
| UI layout, styling, animation | COVERED | [[UI Implementation in Luau]], [[UI Style Sheets Shadows and Paths]] |
| Text chat | COVERED | [[Text Chat Customization with TextChatService]] |
| Player-written text and filtering | COVERED | [[Player-Written Text on Signs and Names]] |
| Accessibility | COVERED | [[Accessibility]], [[Motion Sensitivity and Camera Comfort]] |
| Localisation | COVERED | [[Localization]], [[Localization Pipeline]] |
| Video screens, drag detectors | COVERED | [[Video Screens]], [[Drag Detectors Levers and Valves]] |

## Audio, animation, effects

| Area | Status | Read |
|---|---|---|
| Audio API and mixing | COVERED | [[The Audio API - Players Emitters Wires and Effects]], [[Spatial Audio and Mixing]] |
| Voice chat and radio | COVERED | [[Voice Chat and Safety Features]], [[Radio and Voice Channels]] |
| Animation and graphs | COVERED | [[Animation Implementation in Luau]], [[Animation Graphs]] |
| Character joints, ragdolls, IK | COVERED | [[Character Joints After the Avatar Joint Upgrade]], [[Ragdolls and Physics-Based Animation]] |
| Particles, beams, highlights | COVERED | [[VFX Fundamentals]], [[Combat and Ability VFX]], [[Reward and Rarity VFX]] |

## Avatars

| Area | Status | Read |
|---|---|---|
| Accessories and layered clothing | COVERED | [[UGC Avatar Items and Accessories]], [[Layered Clothing Creation Workflow]] |
| Heads and faces | COVERED | [[Dynamic Heads]], [[Facial Animation and Dynamic Heads]] |
| Makeup, backgrounds, Avatar Setup | COVERED | [[Makeup Avatar Backgrounds and Avatar Setup]] |
| Emotes and animation packs | COVERED | [[Bundles Animation Packs and Emotes for Sale]] |
| Marketplace rules and fees | COVERED | [[UGC Pricing Limiteds and Marketplace Rules]] |

## Game systems

| Area | Status | Read |
|---|---|---|
| Combat and hit detection | COVERED | [[Combat Systems]], [[Hitboxes and Hit Detection]] |
| Rounds, horror, teams | COVERED | [[Round-Based and Horror Systems]], [[Arena Rounds with Teams and Spectating End to End]] |
| Tower defense | COVERED | [[Tower Defense Systems]] |
| Bases, stealing, idle income | COVERED | [[Steal and Base Systems]] |
| Trading | COVERED | [[Trading Systems]], [[Trading Systems Without Duplication]] |
| Random rewards and pets | COVERED | [[Pet Egg and Gacha Systems]], [[Paid Random Items]] |
| Fishing minigames | COVERED | [[Fishing Systems]] |
| Inventory and tools | COVERED | [[Tools and Inventory Systems]] |
| Quests and badges | COVERED | [[Quest Chain System End to End]], [[Badges and Achievement Design]] |
| Police, fire, EMS, dispatch, sea rescue | COVERED | [[Roleplay Systems MOC]], [[MDT and Dispatch]], [[Sea Rescue Service]], [[Search and Rescue at Sea]] |

## Business and running the game

| Area | Status | Read |
|---|---|---|
| Passes, products, receipts | COVERED | [[Game Passes]], [[Developer Products and ProcessReceipt]] |
| Subscriptions, ads, player creations | COVERED | [[Rewarded Ads Subscriptions and Player Creations]], [[Subscriptions and Premium Payouts]] |
| Creator Rewards (replaced the affiliate programme) | COVERED | [[Creator Rewards]] |
| Commerce (physical goods) | COVERED | [[Commerce and Physical Goods]] |
| Pricing and economy | COVERED | [[Pricing and Store Design]], [[Economies and Currencies]] |
| Discovery, thumbnails | COVERED | [[Roblox Discovery Algorithm and Metrics]], [[Thumbnails Icons and Titles]] |
| Ads and marketing | COVERED | [[Sponsored Ads and Campaign Math]] |
| Analytics and experiments | COVERED | [[Analytics and Funnels]], [[A-B Testing and Experiments on Roblox]] |
| Live config and updates | COVERED | [[Global State and Live Config]], [[Live Ops and Update Cadence]] |
| Invites, private servers, notifications | COVERED | [[Friend Invites Referrals and Experience Invites]], [[Experience Notifications and Return Prompts]] |
| Policy, age ratings, moderation | COVERED | [[Roblox Policies Ratings and Compliance]], [[Logging Bans and Appeals]] |
| Licensed IP and copyright | COVERED | [[Licensed IP Copyright and Takedowns]] |

## Outside Roblox

| Area | Status | Read |
|---|---|---|
| Blender for Roblox | COVERED | [[Modeling in Blender for Roblox]], [[Blender 5 Changes for Roblox Work]] |
| FiveM | COVERED | [[FiveM MOC]] |

## Left out on purpose
Roblox's school lesson plans, education programmes, creator events, and the "coming from Unity or Unreal" pages are not how-to areas for this vault. See the [official docs](https://create.roblox.com/docs).

## Keep it current
Run `python3 -I scripts/check_updates.py` from the repository (see the README). Add a row when a new area appears.

Links: [[System Documentation]] · [[00 Home]]

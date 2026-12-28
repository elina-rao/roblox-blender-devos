---
title: Engine Guides MOC
date: 2026-12-28
tags: [moc]
status: researched
cssclasses: [filhao-moc]
---

# Engine Guides MOC

What the Roblox engine can do now and the older notes miss. Each guide says when, how, common mistakes and how to test, and states what was really tested. Newer than the imported LihFolk notes where they disagree.

| Guide | Status | In short |
|---|---|---|
| [[Player Arrival and Presence]] | verified | Start a player's game when their device is really ready, not when `PlayerAdded` fires. |
| [[Character Joints After the Avatar Joint Upgrade]] | verified | R15 characters now use `AnimationConstraint` and `BallSocketConstraint` joints instead of `Motor6D`. |
| [[Character Controller Library and Custom Movement]] | researched | The Character Controller Library (CCL) moves characters with Luau "abilities" on top of `ControllerManager`. |
| [[Animation Graphs]] | researched | An animation graph is one asset that blends, layers and switches clips. |
| [[Procedural Models]] | verified | A `ProceduralModel` builds itself from a `ModuleScript`. |
| [[Custom Terrain Materials]] | verified | Terrain now has 62 editable material slots, so one place can have wet harbour rock, mountain rock and lichen rock at the same time. |
| [[Level of Detail for Vehicles Boats and Buildings]] | researched | Decide how each object looks near, far and very far, before you model it. |
| [[Boats Towing and Helicopters]] | verified | Four small modules give a rescue game its hardest physics: a shared sea, a boat that floats and steers on it, a tow line that can break, and a helicopter with a winch. |
| [[Drag Detectors Levers and Valves]] | verified | `DragDetector` lets a player grab and move a 3D object with mouse, touch, gamepad or VR, without input code. |
| [[Server Authority and Prediction]] | researched | With server authority the server runs the real game, and each client predicts its own input so it still feels instant. |
| [[Player-Written Text on Signs and Names]] | verified | Boat names, shop signs, MDT notes and character names are player text outside chat. |
| [[Radio and Voice Channels]] | verified | A push-to-talk radio: voice goes only to people on the same channel, with a narrow radio sound, at any distance. |
| [[Video Screens]] | researched | `VideoFrame` plays an uploaded video on a screen in the world or in the UI. |
| [[NPC Crossings with Pathfinding Links]] | verified | A `PathfindingLink` tells NPCs that two points are connected even though they cannot walk between them: a ferry, a ladder, a door that needs opening. |
| [[UI Style Sheets Shadows and Paths]] | verified | Three newer UI tools: style sheets (one place for colours and sizes), `UIShadow` (real soft shadows) and `Path2D` (curves and lines). |
| [[VR and Flat Cameras]] | researched | Two special views: VR headsets, and the orthographic camera for 2D, isometric and map views. |
| [[Matchmaking Parties and Match Servers]] | researched | Three separate things: *matchmaking* picks which public server a player lands in, *parties* keep friends together, and *reserved servers* hold a private match. |
| [[Rewarded Ads Subscriptions and Player Creations]] | researched | Three newer ways to earn: rewarded video ads, subscriptions, and items or avatars that players create in the game. |
| [[Player Data Rights and Service Limits]] | researched | Two things to settle before the first save: keys that let Roblox delete a player's data on request, and what happens when you pass the free limits. |
| [[Wind Weather and Vehicle Constraints]] | researched | One wind value should move everything: grass, clouds, smoke, flags, waves and boats. |
| [[Generated Models in the Game]] | researched | `GenerationService:GenerateModelAsync` makes a textured model from a text prompt, in Studio or while players play. |
| [[Blender 5 Changes for Roblox Work]] | researched | What changed in Blender 5 that breaks scripts or changes an export to Roblox. |
| [[Script Sync and Rojo Syncback]] | researched | Get Studio code onto disk, safely. |
| [[Physics Sleep and Adaptive Timestepping]] | researched | Why slow things freeze, and how to make physics cheaper. |
| [[Makeup Avatar Backgrounds and Avatar Setup]] | researched | Specs and steps for three avatar tools. |
| [[Licensed IP Copyright and Takedowns]] | researched | What you may use, and how to license it. |
| [[Open Cloud Apps and Webhooks]] | researched | API keys, OAuth and signed webhooks. |

Links: [[00 Home]]

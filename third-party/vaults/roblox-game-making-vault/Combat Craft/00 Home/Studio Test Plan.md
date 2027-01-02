---
tags: [home, qa, testing, studio, network-simulator, multi-client, load-test, plugins, api-facts, roadmap, planning]
source_confidence: rule-of-thumb (a test plan assembled from the vault's UNTESTED and "needs a Studio test" claims; each claim keeps the label of the note it comes from; the session order, procedures and pass criteria marked [Ours] are our design and have not been run)
updated: 2026-11-05
---
# Studio Test Plan

> [!tldr]
> - **One ordered plan for every claim in the vault that needs Roblox Studio.** It has 88 tests in 6 sessions, plus a one-time setup (Session 0). Each session matches a roadmap milestone in [[Build Roadmap - From Zero to First Playable Combat]], so you test a claim just before you build on it.
> - **Session 1 (M0–M1, one client, about 3 h):** API facts: MeshPart tinting and alpha, Bloom threshold above 1, flipbook OneShot timing, Highlight limit, UIGradient fills, PreloadAsync with AudioPlayer, animation markers on the server, avatar loading, Input Action System.
> - **Session 2 (M2–M4, one player and a dummy):** the Luau sketches under `--!strict`, hit-stop, camera shake, Forge and SFX recipes, flinch, ragdoll and NPC knockback.
> - **Session 3 (M5, two clients at 0/100/250 ms):** parry fairness, knockback ownership, grabs and `SetNetworkOwner`, paired playback, juggles, DI, cinematic camera respawn, interpolation delay. **Session 4 (M7):** 8-client load test, synthetic brawl, phone soak. **Session 5 (plugins, before M6):** Styl Curve export, group-upload ID detection, Forge Screen Effect bug, rocks on Terrain, Forge shake vs a custom camera. **Session 6 (M8, published place):** receipts, arena teleports, ranked queue.
> - **Every test gives:** the claim it settles (linked), setup, procedure, what to measure, pass/fail, and the notes to update. Write the expected result **before** you run it ([[Combat QA Test Matrix]]). Log every run in the results table at the end.
> - **Pure Luau modules that already pass Lune specs are not re-tested here** (list in section 2). Their Roblox wiring is.

Labels: **[Docs]** Roblox creator docs as cited in the linked note · **[Vault]** value from the linked note · **[Ours]** procedure or pass line set by this plan · **[Unverified]** not confirmed anywhere yet.

Related: [[Combat QA Test Matrix]] · [[Reproducing Combat Desyncs]] · [[Combat Load Testing Plan]] · [[Automated Combat Tests]] · [[API Facts Checked]]

See also: [[Running Tests with Studio MCP]] (which of the 88 tests Claude can run through the Studio MCP server, which are partly automatable, which stay human-only, and a script for Session 1).

## 1. How to use this plan

1. Run the sessions in order. Session 5 (plugins) can run any time after M0, but finish it before M6 kit production.
2. Before each test, copy its row into the results log (section 10) and write the expected value.
3. Run the test, fill in the measured value, and mark pass or fail. **A failed test is still a result:** it settles the claim the other way.
4. Update the notes listed under **Update**. Change the label from Unverified or UNTESTED to "Measured in Studio (date, build)". If a note says "test in Studio", replace that line with the result. Tick the matching line in the open questions ("Needs Studio testing or new footage").
5. A sketch counts as tested only when it ran without errors, gave the expected behaviour, and passed Script Analysis under `--!strict`. Fix it in the note when you change it.

## 2. Already covered by Lune (not re-tested here)

These pure modules ran and passed their specs under Lune 0.10.5 on 2026-11-05. They need no Studio logic test. Session 2 test S2-01 still runs them **under `--!strict` in Studio**, because no pass ran a type checker.

- Combat core in `_framework/` (StateCore, Priority, Resolve, HitQueue, M1Chain, CombatCore; 34/34) ([[Starter Combat Framework]]); resolver, state core and stuck-state fuzzer (12/12) ([[Automated Combat Tests]])
- Armor resolver ([[Armor Types and Hyperarmor]]), clash and trade resolver ([[Clashes Trades and Attack Priority]]), invincibility contact rows ([[Invincibility Types]])
- `KnockbackDI` and tech module, 40 checks ([[Directional Influence and Knockback Escapes]], [[Techs Breakfalls and Ragdoll Cancels]])
- Meter module, 27 checks ([[Designing a Combat Meter]]); elemental reaction resolver, 58 checks ([[Elemental Reactions as Data]])
- Move data types, validator and exporter output ([[Move Data Schema]], [[Validating Move Data at Startup]], [[Spreadsheet to Luau Move Data Pipeline]]); override function ([[Live Tuning and Balance Configs]]); feel preset module ([[Feel Preset Library]])
- Kit rows, routes and budgets for Wren, Oriel and Torva ([[Kit Showcase]]); weapon moveset data ([[Weapon Movesets - Full Data]])
- `VfxLod` chooser, 126 checks ([[VFX Detail Levels - Selection Logic]])
- `BotBrain`, 28 checks ([[PvP Practice Bots]]); `ArenaRules`, 45 checks ([[1v1 Arena Mode Spec]]); `Pairing`, 13 checks ([[Cross-Server Matchmaking on Roblox]]); Elo and Glicko-2, 13 checks ([[Rating Systems for PvP]]); season tiers, 16 checks ([[Seasons Tiers and Leaderboards]])
- `RaceData`, `RaceStats`, `RaceHooks`, 39 checks ([[Race Data and Passives - Server Implementation]]); `RerollOdds` ([[Rerolls Gacha and Policy for Race Systems]]); `StatPolicy` ([[Normalised PvP Modes]]); soft caps ([[Stat Soft Caps and Diminishing Returns]]); opening-race model ([[Progression vs Skill in PvP]]); build meta flags ([[Build Meta Management and Telemetry]])
- `ProcEngine` (23 assertions) and `EnchantRules` ([[On-hit Procs Deterministic vs Random]], [[Weapon Enchants and Modifiers]])
- `CombatRing` and `ReportSanitize` ([[In-game Bug Reports with Combat Logs]]); seeded generator ([[Reproducing Combat Desyncs]])

## 3. Session 0: one-time setup (about 1 h)

**Test place.** A copy of the game place with its own data stores (never the live save), R6 avatars, a flat Baseplate **and** a Terrain patch, a training room with walls ([[Training Dummies for Combat Testing]]), and the Starter Combat Framework once M2 exists. Turn on the build label and a mark key ([[Combat QA Test Matrix]]).

**Network Simulator** (per [[Reproducing Combat Desyncs]], **[Docs, Beta]**):
1. File → Beta Features → turn on *New Device Simulator*, then restart Studio.
2. Test menu → turn on Device Simulator. A **Network** pill appears above the viewport.
3. Open it. Set **Inbound** and **Outbound** separately: latency and jitter (0–1000 ms) and packet loss (0–0.50 %, meaning half of one percent at most).
4. A preset is only staged until you press **Apply**. Press **Save** to keep a custom preset across places. Applied values are lost when Studio fully restarts, so re-apply after a restart.
5. Save these four profiles **[Vault]**:

| Profile | Inbound (latency / jitter / loss) | Outbound | Use |
|---|---|---|---|
| `CC-0` | 0 / 0 / 0 | 0 / 0 / 0 | Logic baseline. The default "Ideal Fiber" preset still adds 8 ms each way, so it is not zero |
| `CC-100` | 50 ms / 5 ms / 0 | 50 ms / 5 ms / 0 | Typical player (ping is round trip, so the directions add) |
| `CC-250` | 125 ms / 20 ms / 0.1 % | 125 ms / 20 ms / 0.1 % | Worst supported player: rewind cap, parry grace |
| `CC-Jitter` | 60 ms / 60 ms / 0.3 % | 60 ms / 60 ms / 0.3 % | Out-of-order bugs (unreliable cosmetics overtaking reliable outcomes) |

6. Scripted option: the same values are `NetworkSettings.InboundNetworkMinDelayMs`, `InboundNetworkJitterMs`, `InboundNetworkLossPercent` and the `Outbound…` versions (Plugin security). A plugin can set them before `StudioTestService:ExecuteMultiplayerTestAsync`. Setting them from the command bar is **[Unverified]**; if it errors, use the pill.
7. The simulator only affects Studio playtests. In Team Test its values **add** to the real network. The legacy `NetworkSettings.IncomingReplicationLag` (seconds) delays all incoming messages uniformly with no jitter or loss; use it only for a quick one-number check.
8. **Two clients on one PC share the same profile [Ours].** For asymmetric pings (high-ping attacker vs low-ping defender), use Team Test with a remote tester, or a phone on mobile data plus the simulator on your PC.

**Logging.** Install the trace module from [[Reproducing Combat Desyncs]]: every action gets `(slot, seq)`, every row is stamped with `Workspace:GetServerTimeNow()` on both sides. Test S2-01 checks the module itself. Read server rows in F9 → Log → Server.

**Hardware for Sessions 4–5.** A mid-range Android phone, a low-end phone, a gamepad, and a second account for Session 6.

## 4. Session 1: API facts (M0–M1, single client)

Run in **Play** (one client plus its server) or in Edit with the command bar. No combat code needed. About 3 hours.

#### S1-01 MeshPart `Color` on a textured MeshPart
- **Settles:** whether `MeshPart.Color` tints a `TextureID` or only shows through transparent pixels ([[Mesh VFX Sorting and Transparency Issues]], [[Animating Mesh VFX in Roblox]], [[API Facts Checked]] row 5a, which says no, from a DevForum thread).
- **Setup:** one MeshPart with a white-to-grey `TextureID` that has a transparent band; one SpecialMesh part with the same texture; one MeshPart with a SurfaceAppearance (AlphaMode TintMask).
- **Do:** set `Color` to pure red on each. Then set SpecialMesh `VertexColor` to (1, 0, 0) and to (2, 2, 2).
- **Measure:** screenshot each; note whether white areas turn red, and what shows through the transparent band.
- **Pass / fail:** the claim "Color doesn't tint the texture" passes if the MeshPart's white areas stay white. Record whether `VertexColor` multiplies (the vault says it does, measured).
- **Update:** [[Mesh VFX]], [[Mesh VFX Sorting and Transparency Issues]], [[Animating Mesh VFX in Roblox]] (remove the Unverified tag on the tint row), [[API Facts Checked]].

#### S1-02 Soft alpha on `TextureID` and SurfaceAppearance `AlphaMode`
- **Settles:** plain `TextureID` alpha "is respected only above about 0.01" part Transparency, and SurfaceAppearance Transparency mode switches to soft blending at **≥ 0.02** ([[API Facts Checked]] row 5d, [[Mesh VFX Sorting and Transparency Issues]]).
- **Setup:** a soft-edged smoke texture on (a) a MeshPart `TextureID`, (b) a SurfaceAppearance in Transparency mode. Put a bright part behind both.
- **Do:** step part Transparency through 0, 0.005, 0.01, 0.02, 0.05.
- **Measure:** the first value at which edges blend instead of clipping, for each.
- **Pass / fail:** pass if (a) blends at ≤ 0.01 and (b) at 0.02 with hard clipping at 0. Otherwise record the real thresholds.
- **Update:** [[Mesh VFX Sorting and Transparency Issues]], [[Mesh VFX]], [[API Facts Checked]].

#### S1-03 UVs outside 0–1, and UV direction
- **Settles:** behaviour of MeshPart UVs outside 0–1 (**[Unverified]** in [[UV Layout for Fading and Scrolling VFX]]); the "reversed U" bug check with a gradient-plus-arrow texture.
- **Setup:** export two cylinders from Blender: one with UVs inside 0–1, one scaled ×2 on U. Use the gradient-plus-arrow test texture ([[Blender Mesh VFX - Setup and Export to Roblox]]).
- **Do:** import both and apply the texture.
- **Measure:** does the ×2 mesh tile, clamp or stretch? Which way does the arrow point relative to the mesh's travel?
- **Pass / fail:** no pass line; record the behaviour. If it tiles, the "bake the repeats into the image" rule becomes optional.
- **Update:** [[UV Layout for Fading and Scrolling VFX]], [[Scrolling Textures for Beams and Meshes]].

#### S1-04 Neon with `TextureID`, and SpecialMesh.Scale vs MeshPart.Size cost
- **Settles:** "a `TextureID` overrides Material changes" (vault measured, [[Blender Mesh VFX - Setup and Export to Roblox]]); whether animating `SpecialMesh.Scale` costs less than `MeshPart.Size` ([[Animating Mesh VFX in Roblox]]).
- **Setup:** one MeshPart with a texture, Material Neon; 200 ring meshes as SpecialMesh parts and 200 as MeshParts.
- **Do:** compare Neon textured vs untextured. Then tween all 200 of each kind every frame for 30 s, one kind at a time, with the MicroProfiler open (Ctrl+Alt+F6) ([[Profiling Combat with the MicroProfiler]]).
- **Measure:** does Neon glow with a texture? Average frame ms for each 200-part run.
- **Pass / fail:** record. Pick the cheaper scale channel as the vault default if the difference is above 10 % **[Ours]**.
- **Update:** [[Animating Mesh VFX in Roblox]], [[Mesh VFX]], [[VFX Performance Budgets]].

#### S1-05 ForceField material and transparency
- **Settles:** nothing is documented about Transparency on ForceField material; a Neon layer reportedly disappears behind a ForceField shell ([[Mesh VFX]], [[Mesh VFX Sorting and Transparency Issues]], [[API Facts Checked]] row 6).
- **Setup:** a sphere MeshPart with ForceField material and a wide-value-range `TextureID`; a Neon sphere inside it; a second ForceField part sharing the same texture.
- **Do:** step Transparency 0 → 0.5 → 0.9 on one shell; try −0.5 (the shadow trick).
- **Measure:** whether the look changes, whether the shared-texture part changes too, whether the inner Neon shows.
- **Pass / fail:** record. If the Neon disappears, keep the rule "ForceField outermost".
- **Update:** [[Mesh VFX]], [[Mesh VFX Sorting and Transparency Issues]], [[Scrolling Textures for Beams and Meshes]], [[API Facts Checked]].

#### S1-06 Negative `LightEmission`
- **Settles:** negative values are accepted and give an "ink" look (community, undocumented) ([[Color and Value for Readable VFX]], [[API Facts Checked]] row 3d).
- **Do:** emitters with `LightEmission` 1, 0, −0.1, −1 over a bright floor and a dark floor.
- **Measure:** screenshot; does −0.1 darken what's behind it? Does Studio clamp the value (read it back)?
- **Pass / fail:** pass if −0.1 is kept and darkens. Record the read-back value.
- **Update:** [[Color and Value for Readable VFX]], [[API Facts Checked]].

#### S1-07 Flipbook OneShot timing and sheet size
- **Settles:** in OneShot mode `FlipbookFramerate` is ignored and frame time = `Lifetime ÷ frames` **[Docs]**; the flipbook size conflict (docs "exact multiple of the layout" vs engine warning "1024 by 1024") ([[Textures and Flipbooks]], [[VFX Forge Flipbooks]], [[API Facts Checked]] rows 3a and 3c).
- **Setup:** an 8×8 numbered sheet (frame number painted on each cell) at 1024 and at 2048; a 6×6 Custom sheet at 1020.
- **Do:** OneShot with Lifetime 0.5 and FlipbookFramerate 5, then 60. Record at 60 fps (OBS) and frame-step.
- **Measure:** frames shown per particle life; whether the 2048 and 1020 sheets play or raise `FlipbookIncompatible`.
- **Pass / fail:** pass if both framerates give all 64 frames over 0.5 s. Record which sheet sizes are accepted.
- **Update:** [[Textures and Flipbooks]], [[VFX Forge Flipbooks]], [[Flipbook Sheet Production]], [[API Facts Checked]].

#### S1-08 2048 uploads for particles, beams and trails
- **Settles:** does a 2048 image used on a ParticleEmitter, Beam or Trail render at 2048 or at 1024? (4K rendering since Jan 2026 lists meshes, decals and SurfaceAppearance, not particles; [[Textures and Flipbooks]], [[Uploading and Testing VFX Textures in Roblox]], [[API Facts Checked]] row 9.)
- **Setup:** upload a 2048 test chart with 1-pixel lines.
- **Do:** apply it to a large particle, a Beam and a Decal; zoom the camera close.
- **Measure:** whether the 1-pixel lines survive on each (alias or blur = downscaled).
- **Pass / fail:** record. Keep 1024 as the VFX cap unless particles clearly show 2048 detail.
- **Update:** [[Textures and Flipbooks]], [[Uploading and Testing VFX Textures in Roblox]], [[Painting VFX Textures - Workflow]].

#### S1-09 Which image axis runs along a Beam
- **Settles:** beam texture orientation, and the tip "`TextureMode` Stretch, `TextureLength` 1, `TextureSpeed` 0 makes one frame fill the beam" (rule of thumb, untested; [[VFX Forge Flipbooks]], [[Scrolling Textures for Beams and Meshes]]).
- **Do:** a Beam between two attachments with an arrow texture pointing right. Try Stretch / Wrap / Static, `TextureLength` 1 and 4.
- **Measure:** which way the arrow points relative to Attachment0 → Attachment1; how many repeats appear.
- **Pass / fail:** pass for the tip if Stretch plus length 1 shows exactly one arrow.
- **Update:** [[Scrolling Textures for Beams and Meshes]], [[VFX Forge Flipbooks]], [[Painting VFX Textures - Workflow]].

#### S1-10 Bloom `Threshold` above 1
- **Settles:** the lighting presets assume Threshold caps at 1; if higher values work, raise Day to about 1.5 ([[Arena Lighting Presets]], [[Post-processing and VFX Interaction]]).
- **Do:** BloomEffect Intensity 1, Size 24. Set Threshold 0.8, 1.0, 1.5, 2.0 (type the value; check it is kept on read-back). Put a white Neon part, a `LightEmission` 1 particle and a plain white part in view.
- **Measure:** which objects bloom at each value.
- **Pass / fail:** "works above 1" passes if 1.5 blooms Neon and additive particles but not the plain white part.
- **Update:** [[Arena Lighting Presets]] (Day preset), [[Post-processing and VFX Interaction]], [[Lighting for Combat Readability]].

#### S1-11 Atmosphere haze on particles and beams
- **Settles:** whether particles and beams are hazed like parts ([[Post-processing and VFX Interaction]], **[Unverified]**).
- **Do:** Atmosphere Density 0.5. An emitter, a Beam and a part side by side at 150 studs, then at 50 and 300.
- **Measure:** screenshots; does the emitter fade like the part?
- **Pass / fail:** record. If particles aren't hazed, far VFX read brighter than the world; note it in the lighting presets.
- **Update:** [[Post-processing and VFX Interaction]], [[Arena Lighting Presets]].

#### S1-12 `ExposureCompensation` on unlit VFX
- **Settles:** "probably brightens unlit VFX too" ([[Post-processing and VFX Interaction]], **[Unverified]**).
- **Do:** Lighting `ExposureCompensation` −1, 0, +1 with a `LightEmission` 1 particle and a Neon part in view.
- **Measure:** screenshot the same pixel area; compare brightness (any image viewer's colour picker).
- **Pass / fail:** claim passes if the particle brightens with +1.
- **Update:** [[Post-processing and VFX Interaction]].

#### S1-13 `BlurEffect.Size` maximum
- **Settles:** the docs give no range; the community wiki says the visual cap is 56 ([[Screen Effects]], [[API Facts Checked]] row 2b).
- **Do:** set Size 24, 56, 80, 120; screenshot a text-covered wall.
- **Measure:** the value after which the image stops changing.
- **Pass / fail:** pass for "56" if 56 and 120 look the same.
- **Update:** [[Screen Effects]], [[Photosensitivity and Motion Settings]], [[API Facts Checked]].

#### S1-14 Highlight limit and Highlight under a ColorCorrection grade
- **Settles:** 255 simultaneous Highlights per client, extras silently ignored, disabled ones still take a slot **[Docs]** ([[API Facts Checked]] row 2a); whether a desaturating ColorCorrection mutes Highlight outlines ([[Ultimate Design - Inkwell Sanctum]], **[Unverified]**; also used by the black-silhouette impact frame in [[Hit-Stop and Impact Frames]]).
- **Do:** spawn 260 parts, each with a Highlight (script). Count visible outlines. Disable 10 and add 10 more. Then add a ColorCorrectionEffect with Saturation −1 and look at a red Highlight.
- **Measure:** visible highlight count; whether the red outline stays red under the grade.
- **Pass / fail:** pass if exactly 255 render and disabled ones block new ones. Record the colour result.
- **Update:** [[API Facts Checked]], [[Ultimate Design - Inkwell Sanctum]], [[Hit-Stop and Impact Frames]].

#### S1-15 UIGradient fills for bars and cooldowns
- **Settles:** a bar fill made by moving a UIGradient `Offset` with a hard Transparency step (and `TileMode`), and the cost of a radial or conical `Type` sweep for 10+ icons ([[Cooldown and Status Display]], [[Health and Posture Bars - Implementation]]).
- **Do:** a frame with a UIGradient, Transparency keys 0 → 0 at 0.5, 1 → 1 after; animate `Offset.X` from −0.5 to 0.5. Then 20 cooldown icons with a conical gradient whose Transparency sequence is rewritten every frame.
- **Measure:** visual correctness at the edges (no wrap or bleed); frame ms with 20 icons in the MicroProfiler.
- **Pass / fail:** fill passes if the edge is clean at 0 % and 100 %. Conical passes if 20 icons add < 0.3 ms per frame **[Ours]**.
- **Update:** [[Cooldown and Status Display]], [[Health and Posture Bars - Implementation]].

#### S1-16 `PreloadAsync` with AudioPlayer, and raw id strings
- **Settles:** a DevForum report says `ContentProvider:PreloadAsync` silently does nothing for `AudioPlayer` ([[API Facts Checked]] row 8, [[Combat Audio in Roblox - Sound vs Audio API]]); whether raw id strings are accepted in the list ([[Asset Registry and Preloading]], **[Unverified for strings]**).
- **Do:** in a fresh client, create an AudioPlayer with `AutoLoad = false`, call `PreloadAsync({player})` with the callback, then read `IsReady`. Repeat with `AutoLoad = true`. Separately call `PreloadAsync({"rbxassetid://<texture id>"})`.
- **Measure:** callback statuses (`Enum.AssetFetchStatus`), `IsReady` after preload, time to first sound.
- **Pass / fail:** claim passes if `IsReady` stays false after preload with `AutoLoad = false`. Record whether strings error or load.
- **Update:** [[Asset Registry and Preloading]], [[Combat Audio in Roblox - Sound vs Audio API]], [[API Facts Checked]].

#### S1-17 Marker behaviour on the client
- **Settles:** setting `TimePosition` skips markers in the jumped span; nothing fires before the clip loads (`Length == 0`); `MarkerCurve:GetMarkers()` table fields ([[Server-side Animation Markers and Clip Timing]], [[Stealing from Anime - Technique to Roblox Map]], [[Boss AI Architecture on Roblox]]).
- **Do:** a clip with markers at 0.2, 0.4, 0.6 s. Load and play at once; log `Length` each frame until non-zero. Play and set `TimePosition = 0.5`. Print `GetMarkers()` for a Curve clip (see S5-01) with `table` dump.
- **Measure:** which markers fired after the seek; how many frames `Length` stayed 0; the field names.
- **Pass / fail:** seek claim passes if 0.4 doesn't fire. Write the real field names into the note.
- **Update:** [[Server-side Animation Markers and Clip Timing]], [[Stealing from Anime - Technique to Roblox Map]], [[Boss AI Architecture on Roblox]], [[Hit Timing - Markers vs Timers]].

#### S1-18 Markers on the server
- **Settles:** (a) the first server play fires markers late, at clip end, and a warm-up Play/Stop fixes it (DevForum, unconfirmed); (b) whether the server sees `GetMarkerReachedSignal` for tracks the **client** started ([[Server-side Animation Markers and Clip Timing]], which queues this test).
- **Do:** (a) on a server-owned NPC, load a track and play it; log server time at each marker vs expected. Restart, warm up with Play/Stop first, repeat. (b) Client plays a track on its own character; a server script finds the replicated track through `Animator.AnimationPlayed` and connects the marker signal.
- **Measure:** marker delay in ms per play (first, second, tenth); whether (b) fires at all, and its delay vs the client.
- **Pass / fail:** (a) passes if only the first unwarmed play is late. (b) record yes/no. Either way, damage stays on data timers.
- **Update:** [[Server-side Animation Markers and Clip Timing]], [[Hit Timing - Markers vs Timers]], [[Exploit Case Studies in Roblox Combat]].

#### S1-19 `Animator.EvaluationThrottled` and `Humanoid.MoveDirection` on the server
- **Settles:** whether `EvaluationThrottled` exists (LihFolk says it does; [[Procedural Flinch Layer]]); whether `MoveDirection` (docs: ReadOnly, NotReplicated) holds a value on the server for player characters ([[Directional Influence and Knockback Escapes]], **[Unverified]**).
- **Do:** print `animator.EvaluationThrottled` on the client. While walking, print `humanoid.MoveDirection` on the server every 0.5 s.
- **Measure:** property present or error; server value while walking.
- **Pass / fail:** record. If the server reads zero, keep DI input on the remote, as the note already does.
- **Update:** [[Procedural Flinch Layer]], [[Directional Influence and Knockback Escapes]].

#### S1-20 Attribute names, and editing scripts during a playtest
- **Settles:** attribute names limited to letters, digits and underscores, 100 characters, no `RBX` prefix (**[Unverified]**); whether a script edit made during a playtest reaches the running server ([[Live Tuning and Balance Configs]]).
- **Do:** `SetAttribute` with names `a.b`, `a b`, `RBXtest`, 101 characters, `move_m1_1_damage`. During Play, edit a ModuleScript value and re-`require` it from the command bar on the server.
- **Measure:** which names error; whether the new value is seen.
- **Pass / fail:** record the exact rules and the edit behaviour.
- **Update:** [[Live Tuning and Balance Configs]].

#### S1-21 Particles inside a ViewportFrame
- **Settles:** particles reportedly don't render in a ViewportFrame or WorldModel (**[Unverified]**; [[Replay Systems on Roblox]], [[Spectating and Kill Cams]]).
- **Do:** a ViewportFrame with a WorldModel containing a part with an emitter and a Beam.
- **Measure:** what renders.
- **Pass / fail:** claim passes if the emitter doesn't render. Keep replays in a workspace folder if so.
- **Update:** [[Replay Systems on Roblox]], [[Spectating and Kill Cams]].

#### S1-22 Avatars on an R6 combat game
- **Settles:** accessory `Handle` class on real avatars (MeshPart vs Part + SpecialMesh); query defaults; Avatar Settings with an R6 StarterCharacter; `LoadCharacterWithHumanoidDescriptionAsync`; layered clothing on R6; `UseAvatarSettings` on R6 ([[Avatar Filtering for Fair Combat]]).
- **Do:** in Play with your account and 5 HumanoidDescriptions from friends' avatars (by UserId), print each Handle's `ClassName`, `CanQuery`, `CanTouch`, `Size`. Load one character through `LoadCharacterWithHumanoidDescriptionAsync`. Apply a layered jacket to an R6 rig. Toggle Avatar Settings limits with an R6 StarterCharacter.
- **Measure:** class counts; query defaults; whether layered clothing renders or is dropped; whether Avatar Settings change the R6 StarterCharacter.
- **Pass / fail:** record. Pass for the filter if every handle is non-queryable after it runs.
- **Update:** [[Avatar Filtering for Fair Combat]], [[Character Customisation for Combat Games]].

#### S1-23 Input Action System details
- **Settles:** `InputBinding:Fire(state)` works only with `Type = Scriptable`; `PressedThreshold` 0.5 / `ReleasedThreshold` 0.2 defaults; undocumented `Deadzone` (NumberRange, default 0.1–1); what happens when a held touch slides off a button ([[Cross-Device Combat Input Architecture]], [[API Facts Checked]] row 7).
- **Do:** an InputContext with a Block action bound to a key, a gamepad trigger, a touch button and a Scriptable binding. Call `Fire` on the key binding and the Scriptable one. Squeeze the trigger slowly and log state changes. On a phone, hold the touch button and slide off.
- **Measure:** which `Fire` calls work; trigger values at press and release; whether a slide-off releases.
- **Pass / fail:** pass if thresholds match 0.5/0.2 and `Fire` errors or does nothing on non-Scriptable bindings. Record slide-off.
- **Update:** [[Cross-Device Combat Input Architecture]], [[Mobile Combat Button Layout]], [[Gamepad Combat Mapping]], [[API Facts Checked]].

## 5. Session 2: single-player combat feel (M2–M4, one client plus dummies)

Network Simulator on `CC-0`. Run each sketch from the note it lives in. About two evenings.

#### S2-01 Every adopted sketch passes `--!strict` and boots
- **Settles:** "strict Luau, not type-checked" on every Roblox module (the Combat Systems sketches item in the open questions; [[Starter Combat Framework]] sections 2.2, 2.3 and 7; the trace module in [[Reproducing Combat Desyncs]]).
- **Setup:** Rojo or Script Sync the framework tree, plus the Lune-tested pure modules (section 2).
- **Do:** open Script Analysis; fix every error. Start Play; read the boot order printed by `CombatBoot` and `CombatClient`.
- **Measure:** error and warning counts per module before and after; boot time.
- **Pass / fail:** zero type errors, boot completes, no warnings from the trace module.
- **Update:** [[Starter Combat Framework]] (mark modules "type-checked in Studio"), every note whose sketch you fixed.

#### S2-02 Move data boot checks and marker audit
- **Settles:** `MoveBootChecks` and `MarkerAudit` catch bad data at server start ([[Validating Move Data at Startup]], [[Server-side Animation Markers and Clip Timing]]).
- **Do:** inject a missing animation id, a hit time beyond the clip `Length`, and a marker 3 frames away from the data hit time.
- **Measure:** which errors are reported and how long the checks take.
- **Pass / fail:** all three caught; boot under 2 s with 40 moves **[Ours]**.
- **Update:** [[Validating Move Data at Startup]], [[Server-side Animation Markers and Clip Timing]].

#### S2-03 Jest-Lua in Studio
- **Settles:** the Jest-Lua spec and the `FFlagEnableLoadModule` flag requirement ([[Validating Move Data at Startup]], [[Automated Combat Tests]]).
- **Do:** set the flag in `ClientAppSettings.json`, run `MoveData.spec.luau` with `runCLI`.
- **Measure:** pass count; any API differences from the note.
- **Pass / fail:** specs pass in Studio. Don't load the VFX Forge module in tests until its author answers the licence question ([[VFX Forge Licensing]]).
- **Update:** [[Validating Move Data at Startup]], [[Automated Combat Tests]].

#### S2-04 M1 chain client
- **Settles:** the client in [[Styl Worked Example - 3-Hit R6 M1 Chain]] loads each track once, plays the chain and hears every marker.
- **Do:** 50 chains in a row against a dummy; print `#animator:GetPlayingAnimationTracks()` after each.
- **Measure:** track count (must not grow); markers heard per chain; any skipped hit.
- **Pass / fail:** 150/150 markers, playing-track count stable.
- **Update:** [[Styl Worked Example - 3-Hit R6 M1 Chain]], [[Styl Workflow - M1 Combo]].

#### S2-05 Dummy frame readout vs the move sheet
- **Settles:** M1, heavy and roll values on the sheet are what the build does ([[Training Dummies for Combat Testing]], [[Combat Balancing Numbers]], [[Dodge Dash and I-frames]]).
- **Do:** with the dummy readout on, run each M1 link, the heavy on block, and a meaty attack into a rolling dummy, 10 times each.
- **Measure:** on-hit and on-block advantage, hitstun and link gaps (server-computed); i-frame start and end.
- **Pass / fail:** every value within **0.05 s** of the sheet (1 frame is below network jitter); heavy −0.30 / −0.40 on block **[Vault]**.
- **Update:** [[Combat Balancing Numbers]], [[M1 Combo System]], [[Dodge Dash and I-frames]], the move sheets.

#### S2-06 Hit-stop sketch
- **Settles:** the strict sketch in [[Hit-Stop and Impact Frames]] (AdjustSpeed, Motor6D.C0, RenderStepped) works with shift-lock, respawn mid-stop, and tracks that start during a stop.
- **Do:** hit a dummy with light and heavy hits; toggle shift-lock; die during a heavy stop; start a new track during a stop. Record at 60 fps.
- **Measure:** stop length in frames on the recording; whether the new track is slowed; whether speed is restored after respawn.
- **Pass / fail:** stop length within one frame of the preset (reference 50–89 ms) and speed always restored. Note frame inconsistency below 66 ms at 30 fps.
- **Update:** [[Hit-Stop and Impact Frames]], [[Feel Preset Library]].

#### S2-07 Trauma camera shake
- **Settles:** the shake sketch in [[Camera Shake]] (undo at `Camera - 1`) with the default camera, shift-lock and first person, and on the R6 RootJoint axes.
- **Do:** fire 100 heavy shakes in a row; repeat with shift-lock and in first person.
- **Measure:** camera drift (compare camera CFrame relative to the head before and after); amplitude in degrees.
- **Pass / fail:** zero drift after 100 shakes; first person comfortable at half amplitude.
- **Update:** [[Camera Shake]], [[Combat Camera]], [[Feel Preset Library]].

#### S2-08 Default camera vs a rotation applied after it
- **Settles:** whether the default camera module keeps a rotation you apply after it (so it accumulates) or rebuilds it each frame ([[Air Combo Camera and Feel]], **[Unverified]**).
- **Do:** bind a step after the camera that adds 0.5° pitch per frame for 60 frames, then stops.
- **Measure:** total pitch after 60 frames, and after release.
- **Pass / fail:** record which case applies; use the matching pitch-assist variant.
- **Update:** [[Air Combo Camera and Feel]], [[Combat Camera]].

#### S2-09 Forge recipes through `ForgeFx`
- **Settles:** the shared `ForgeFx` module and all recipe client code (clone, pivot, parent, emit, destroy) in [[Forge Recipe Book]] and [[Forge Worked Example - Full Punch Impact]].
- **Do:** play each recipe 100 times at a dummy (punch impact, light slash, shockwave, crater, guard break, block spark and perfect parry, dash afterimage, charge aura, beam, lightning). Watch `Stats.InstanceCount`.
- **Measure:** visual match to the recipe; instance count after 30 s idle; any Sound playing twice (Forge 2.2.0+ plays every Sound in the tree; [[VFX Forge Gotchas and Version Differences]]).
- **Pass / fail:** instance count returns to the baseline; no doubled sound; each recipe looks as described.
- **Update:** [[Forge Recipe Book]], each recipe note, [[Forge Worked Example - Full Punch Impact]].

#### S2-10 Mesh VFX player and texture scroll
- **Settles:** the one-clock mesh player and the ground-disc texture scroll in [[Animating Mesh VFX in Roblox]], and the slam helper in [[Slam and Launch VFX]].
- **Do:** play 20 overlapping mesh bursts; scroll a disc for 60 s.
- **Measure:** frame ms; whether layers stay in sync; leftovers after the burst.
- **Pass / fail:** in sync, no leftovers.
- **Update:** [[Animating Mesh VFX in Roblox]], [[Slam and Launch VFX]].

#### S2-11 SFX audition, voice cap and ducking
- **Settles:** "nothing auditioned" for every SFX recipe ([[SFX Recipe Book]]); the Audio API player's voice cap and priority ([[Combat Audio in Roblox - Sound vs Audio API]]); sidechain ducking ([[Combat Mix and Priority]]).
- **Do:** pair each SFX recipe with its Forge effect; run the blind, crowd and phone listens from [[Combat Mix and Priority]]. Fire 40 hits in 1 s to hit the voice cap. Fire a heavy during music and dialogue.
- **Measure:** live voices (never above the cap); which voices are culled; duck depth in dB from the fader values.
- **Pass / fail:** cap holds, the highest priority always plays, duck matches the note.
- **Update:** [[SFX Recipe Book]], each SFX recipe note, [[Combat Audio in Roblox - Sound vs Audio API]], [[Combat Mix and Priority]].

#### S2-12 Adaptive music stems
- **Settles:** starting all stems on the same mixer time keeps them in sync ([[Adaptive Combat Music]]).
- **Do:** start 4 stems, switch intensity every 20 s for 5 min.
- **Measure:** audible flamming or phase drift; whether a re-entered stem lands on the beat.
- **Pass / fail:** no audible drift after 5 min.
- **Update:** [[Adaptive Combat Music]].

#### S2-13 Directional hit reactions
- **Settles:** the selector in [[Directional Hit Reactions on R6]] picks front, back, left and right, light and heavy, with correct priorities.
- **Do:** hit a dummy from 8 directions with light and heavy.
- **Measure:** clip chosen vs expected (16 cases); priority conflicts with the stun pose.
- **Pass / fail:** 16/16.
- **Update:** [[Directional Hit Reactions on R6]].

#### S2-14 Procedural flinch on `Motor6D.Transform`
- **Settles:** the flinch layer in [[Procedural Flinch Layer]]; whether Transform writes work with Server Authority / `UseFixedSimulation`; what tracks do after `Humanoid` dies.
- **Do:** hit a dummy while it plays an idle; repeat with `UseFixedSimulation` on; kill the dummy mid-flinch.
- **Measure:** visible flinch on/off; leftover offsets on the corpse.
- **Pass / fail:** flinch visible in normal mode; record the fixed-sim and death results.
- **Update:** [[Procedural Flinch Layer]], [[Ragdoll Bugs and Fixes]].

#### S2-15 Stance animator and movement lean
- **Settles:** the 0.3 s end fade (measured in LihFolk) and the stance animator in [[Animating Stances and Transitions on R6]]; the lean layer in [[Animating Movement Tech on R6]].
- **Do:** switch stances 20 times; sprint and turn hard.
- **Measure:** fade length on a 60 fps recording; pops between stances; lean angle.
- **Pass / fail:** no pops; fade within one frame of the value used.
- **Update:** [[Animating Stances and Transitions on R6]], [[Animating Movement Tech on R6]].

#### S2-16 Weapon rig, sheath swap and two-handed grip
- **Settles:** the runtime weapon attach in [[Weapon Rigging on R6]]; swapping the grip Motor6D `Part0` to the Torso for sheathing (the open sheath item in the open questions); `IKControl` on a single R6 arm segment (**[Unverified]** in [[Two-handed Grips on R6]]).
- **Do:** equip, sheath (Part0 → Torso with a stored C0), draw, 20 times, while animations play. Then put an IKControl on the Left Arm aimed at a handle attachment.
- **Measure:** weapon pops or drifts; whether IK moves the arm usefully.
- **Pass / fail:** no drift after 20 cycles. Record IK.
- **Update:** [[Weapon Rigging on R6]], [[Two-handed Grips on R6]].

#### S2-17 Secondary motion and capes
- **Settles:** the spring chain in [[Procedural Secondary Motion on R6]]; a skinned cape on an R6 avatar (**[Unverified]** in [[Capes Hair and Sheaths - Setup Options]]).
- **Do:** 8 characters with spring capes; one skinned MeshPart cape welded to an R6 Torso.
- **Measure:** client ms per character; whether the skinned cape deforms.
- **Pass / fail:** within the cost budget in the note; record the skinned result (repeat on a phone in S4-05).
- **Update:** [[Procedural Secondary Motion on R6]], [[Capes Hair and Sheaths - Setup Options]].

#### S2-18 Ragdoll on a dummy
- **Settles:** the builder and joint limits in [[R6 Ragdoll Joint Limits and Setup]]; the head sinking into floors; "PlatformStand together with Physics makes limbs phase" ([[Ragdoll Bugs and Fixes]], one DevForum thread).
- **Do:** ragdoll and recover a dummy 20 times on parts and on Terrain; try once with PlatformStand also on.
- **Measure:** limb angles inside the cones; head through the floor; phasing.
- **Pass / fail:** no joint past its limit, no floor clipping, clean recovery.
- **Update:** [[R6 Ragdoll Joint Limits and Setup]], [[Ragdoll Bugs and Fixes]], [[Ragdoll on R6]].

#### S2-19 NPC knockback and juggles
- **Settles:** NPC airborne with `PlatformStand` plus an upright `AlignOrientation`; `FallingDown`/`Ragdoll` disabled at spawn; causes of NPC knockback jitter ([[NPC Knockback Juggles and Ragdoll]]).
- **Do:** launch a server-owned NPC 20 times; juggle it 4 hits; check its owner after each ragdoll.
- **Measure:** stand-ups in mid-air; tip-overs; `GetNetworkOwner()` after ragdoll (must stay nil).
- **Pass / fail:** 0 mid-air stand-ups, owner always the server.
- **Update:** [[NPC Knockback Juggles and Ragdoll]], [[One Combat Path for Players and NPCs]].

#### S2-20 Debug overlays
- **Settles:** the hitbox drawer in [[Combat Debug Overlays]] draws client-side only and matches the query shape.
- **Do:** enable overlays; swing; check the server's Workspace for overlay parts.
- **Measure:** drawn box vs query CFrame and size; parts on the server (must be none).
- **Pass / fail:** exact match, nothing on the server.
- **Update:** [[Combat Debug Overlays]], [[Developer-only Combat Tools and Permissions]].

#### S2-21 Live tuning dev panel
- **Settles:** the attribute dev panel and registry swap in [[Live Tuning and Balance Configs]].
- **Do:** change a move's damage through the panel during Play; hit a dummy.
- **Measure:** time from change to effect; whether the client's copy updates.
- **Pass / fail:** next hit uses the new value; validator rejects an illegal value.
- **Update:** [[Live Tuning and Balance Configs]].

#### S2-22 Persistent body VFX, status display and damage numbers
- **Settles:** the status applier in [[Persistent Body VFX on R6]], merged damage numbers in [[Damage Numbers and Hit Indicators]], the cooldown controller in [[Cooldown and Status Display]].
- **Do:** stack 4 statuses on a dummy; fire 10 hits in 1 s; run 4 cooldowns.
- **Measure:** attachments cleaned up; numbers merged; cooldown error vs server time.
- **Pass / fail:** no leftovers; cooldown display within 0.05 s of the server.
- **Update:** the three notes.

## 6. Session 3: two clients under latency (M5)

Test tab → Clients and Servers → **2 clients** (Server & Clients). Run each test at `CC-0`, `CC-100` and `CC-250` unless it says otherwise; add `CC-Jitter` where marked. Count results "x out of 10". About three evenings.

#### S3-01 Character interpolation delay
- **Settles:** the `INTERP = 0.1` guess (about 100 ms or more on top of latency; [[Network Feel and Latency Budgets]], [[Server Validation and Lag Compensation]], [[Ping and Parry Fairness]]).
- **Do:** the "cheap test" in [[Network Feel and Latency Budgets]]: server writes server time to an attribute every Heartbeat and moves a dummy at constant speed; the client computes `lag = (expectedPos − renderedPos).Magnitude / speed − GetNetworkPing() / 2`. Repeat with a second player character instead of the dummy, at 20, 80 and 200 studs.
- **Measure:** median and 95th percentile per profile and distance.
- **Pass / fail:** no pass line; the median becomes `INTERP`.
- **Update:** [[Network Feel and Latency Budgets]], [[Server Validation and Lag Compensation]], [[Ping and Parry Fairness]], [[Choosing Parry and Feint Values for Roblox]] (recompute the budget table), [[NPC Knockback Juggles and Ragdoll]] (NPC interpolation).

#### S3-02 Client marker signals on replicated tracks
- **Settles:** whether an onlooker client's `GetMarkerReachedSignal` fires on another player's replicated track (**[Unverified]** in [[Combat Network Protocol]]); if yes, `SwingStart` can be dropped (−264 B/s).
- **Do:** client A plays a marked clip; client B finds it via `AnimationPlayed` and listens.
- **Measure:** fired yes/no; delay vs A's marker (server time).
- **Pass / fail:** record. Fires in 10/10 = drop `SwingStart`.
- **Update:** [[Combat Network Protocol]], [[Replicating VFX and Sounds]].

#### S3-03 Parry window and grace
- **Settles:** parry opens at server receive time and runs `window + grace`, grace ≈ 0.05 s + half the smoothed defender ping, capped at **0.1 s** total; the reaction budget `R_max = hitTime − L + grace − d − I` ([[Ping and Parry Fairness]], [[Choosing Parry and Feint Values for Roblox]], [[Block Parry and Posture]]).
- **Do:** a test heavy with a fixed startup. A human on client B parries 20 times per profile, reacting to the windup; the server logs receive time, window, grace and outcome.
- **Measure:** parry success rate per profile; grace applied (≤ 0.1 s); defender's spare time per try.
- **Pass / fail:** grace never above 0.1 s; success at `CC-250` within 15 points of `CC-0` **[Ours]**. If not, raise startup or grace and re-run.
- **Update:** [[Ping and Parry Fairness]], [[Choosing Parry and Feint Values for Roblox]], [[Deepwoken Parry Feint and Posture Numbers]] (its "measured in two-client tests" checklist line).

#### S3-04 Attacker latency lead
- **Settles:** an attacker's lead must be capped at 0.06–0.1 s so a high-ping attacker is not faster on the defender's screen ([[Ping and Parry Fairness]]).
- **Setup:** asymmetric pings need Team Test with a remote tester, or a phone on mobile data (Session 0, point 8).
- **Do:** attacker at high ping, defender at low ping; 20 parry tries; then swap.
- **Measure:** startup as seen on the defender's screen (60 fps recording plus `fx` log rows).
- **Pass / fail:** visible startup never shorter than the sheet minus the cap.
- **Update:** [[Ping and Parry Fairness]].

#### S3-05 Trades and clashes with two humans
- **Settles:** rows S6 and S7 of [[Combat QA Test Matrix]]; the resolver in [[Clashes Trades and Attack Priority]] gives the same result on both screens.
- **Do:** both players M1 on a count of three, 10 times per profile; then two heavies inside the clash window.
- **Measure:** outcome on each client and in the server log.
- **Pass / fail:** both clients show the server's outcome in 10/10; the result doesn't depend on remote arrival order.
- **Update:** [[Clashes Trades and Attack Priority]], [[Combat QA Test Matrix]].

#### S3-06 Knockback ownership and the compliance monitor
- **Settles:** the victim's client applies server-sent knockback ([[Stun Hitstun and Knockback]]); the monitor in [[Detecting Clients That Ignore Knockback]] flags a client that ignores it and doesn't flag honest players at 250 ms and under jitter.
- **Do:** 30 knockbacks per profile including `CC-Jitter`. Then add a debug flag on client B that skips knockback; 10 more.
- **Measure:** false positives (honest runs); detections (cheat runs); position error at landing.
- **Pass / fail:** 0 false positives, 10/10 detections **[Ours]**; tune thresholds from the logs if not.
- **Update:** [[Detecting Clients That Ignore Knockback]], [[Stun Hitstun and Knockback]], [[Knockback Feel]].

#### S3-07 Grabs: `SetNetworkOwner` on a welded player
- **Settles:** whether a server `SetNetworkOwner` on a grabbed (welded) player character sticks, or reverts "within a frame or two" as DevForum posters report; whether server `PlatformStand` reaches the victim's client ([[Grab System Architecture]]).
- **Do:** run `GrabService` 10 times per profile. On the server, log `victimRoot:GetNetworkOwner()` every Heartbeat for 3 s; on the victim's client, log `PlatformStand` and the Humanoid state.
- **Measure:** owner over time; whether the victim's client sees PlatformStand without setting it locally; victim body jitter.
- **Pass / fail:** record. If ownership reverts, switch to the anchor path in the note.
- **Update:** [[Grab System Architecture]], [[Carry Grip and Execute]].

#### S3-08 Grab edge cases
- **Settles:** leave mid-grab, death mid-grab, tech window at latency ([[Grab Escapes Techs and Edge Cases]]; the StudioTestService scenarios in [[Automated Combat Tests]]).
- **Do:** victim leaves mid-grab; attacker leaves; attacker dies; victim techs at the edge of the window at `CC-250`.
- **Measure:** welds left; time until the remaining fighter is free; tech success near the window edge.
- **Pass / fail:** no welds left, free within 0.5 s **[Vault]**.
- **Update:** [[Grab Escapes Techs and Edge Cases]], [[Grab System Architecture]].

#### S3-09 Paired attacker and victim playback
- **Settles:** playing attacker and victim tracks on both clients without the replicated attacker track doubling ([[Ultimate Animation Workflow]], [[Multiplayer Cinematics and Fairness]]; two items in the open questions).
- **Do:** a grab-throw with paired tracks, 10 times; also watch from a third client if you can.
- **Measure:** on each client, `GetPlayingAnimationTracks()` for both characters during the pair; visible double motion.
- **Pass / fail:** exactly one copy of each track per character on every client; alignment error under 0.5 stud.
- **Update:** [[Ultimate Animation Workflow]], [[Multiplayer Cinematics and Fairness]], [[Throw Feel and Wall Impacts]].

#### S3-10 Cinematic camera and ultimate film
- **Settles:** the sequencer in [[Cinematic Camera for Ultimates]] and the ult server sketch in [[Multiplayer Cinematics and Fairness]]: respawn mid-film, shift-lock, first person, two clients at 200 ms.
- **Setup:** custom profile 100 ms inbound + 100 ms outbound.
- **Do:** fire the ult with the victim in shift-lock; again in first person; reset the caster mid-film; reset the victim mid-film.
- **Measure:** camera returns to `Custom` on the **new** Humanoid; intro protection window vs the note; letterbox removed.
- **Pass / fail:** camera always restored; no stuck Scriptable camera; protection matches the server time window.
- **Update:** [[Cinematic Camera for Ultimates]], [[Multiplayer Cinematics and Fairness]], [[Ultimate Move Staging]].

#### S3-11 Air combos, float and gravity
- **Settles:** float and juggle tuning at 100 and 250 ms; per-client `Workspace.Gravity` as a juggle tool (**[Unverified as a per-player feature]**); bigger air hitboxes needed vs players ([[Launchers and Air Combo System]], [[Air Combo Camera and Feel]]).
- **Do:** launcher into 3 air hits, 10 times per profile, against a player (not a dummy). Then set `Workspace.Gravity` on client B only and watch from A.
- **Measure:** air hits landed per route; victim height on each screen; what A sees of B under local gravity.
- **Pass / fail:** route lands 9/10 at `CC-100`, 7/10 at `CC-250` **[Ours]**; widen air boxes otherwise.
- **Update:** [[Launchers and Air Combo System]], [[Air Combo Camera and Feel]], [[Combo Scaling Resets and Air Combos]].

#### S3-12 DI and techs at latency
- **Settles:** the `DIService` wiring and the tech service ([[Directional Influence and Knockback Escapes]], [[Techs Breakfalls and Ragdoll Cancels]]); the pure maths already passed in Lune.
- **Do:** 10 enders per profile with the victim holding a direction; 10 tech attempts at the window edge.
- **Measure:** DI angle applied vs input; tech success vs the window.
- **Pass / fail:** DI applied in 10/10 when input arrives before resolve; tech results match the server log.
- **Update:** [[Directional Influence and Knockback Escapes]], [[Techs Breakfalls and Ragdoll Cancels]].

#### S3-13 Ragdoll ownership on player characters
- **Settles:** the ragdoll network-ownership test plan ([[Ragdoll on R6]], [[Ragdoll Bugs and Fixes]]).
- **Do:** ragdoll player B 10 times per profile; watch from A.
- **Measure:** owner of B's root during and after; limbs snapping or rubber-banding on A's screen; recovery position agreement.
- **Pass / fail:** owner returns to B; recovery positions agree within 1 stud.
- **Update:** [[Ragdoll on R6]], [[Ragdoll Bugs and Fixes]], [[R6 Ragdoll Joint Limits and Setup]].

#### S3-14 Rewind cap and limb mismatch
- **Settles:** position history with rewind and the claim check ([[Server Validation and Lag Compensation]]); whether the server's view of a player's limbs matches the client's animation for weapon-relative casts ([[Hitboxes vs Hurtboxes and Reach]], **[Unverified]**).
- **Do:** client B dashes across A's swing 20 times per profile. Log the rewind seconds used. On the server, compare B's Right Arm CFrame to what B's client reports at the same server time.
- **Measure:** rewind clamped at the cap; arm position error in studs.
- **Pass / fail:** rewind never above the cap; record the limb error. Above 1 stud = keep root-relative boxes.
- **Update:** [[Server Validation and Lag Compensation]], [[Hitboxes vs Hurtboxes and Reach]], [[Hitbox Design]].

#### S3-15 Misprediction rate
- **Settles:** the attacker-side prediction in [[Client Prediction of Combat Feedback]]; the roadmap M3 test "log the misprediction rate in a two-client session".
- **Do:** 100 M1s against a moving player per profile.
- **Measure:** predicted hits the server rejected, and the reverse.
- **Pass / fail:** under 5 % at `CC-100` **[Ours]**; record `CC-250`.
- **Update:** [[Client Prediction of Combat Feedback]], [[Build Roadmap - From Zero to First Playable Combat]] (M3 numbers).

#### S3-16 Order of cosmetics vs outcomes, and payload size
- **Settles:** unreliable cosmetic hints overtaking reliable outcomes (run under `CC-Jitter`); payloads over 1,000 bytes are dropped **[Docs]** ([[Replicating VFX and Sounds]], [[Combat Moment Event Bus]], [[Combat Network Protocol]]).
- **Do:** 50 hits under `CC-Jitter`; log `fx` rows. Send one 1,100-byte unreliable payload.
- **Measure:** hints played before their outcome; Output message for the large payload.
- **Pass / fail:** no outcome-dependent effect (parry flash, KO) plays before its outcome; the oversize payload is dropped with a warning.
- **Update:** [[Replicating VFX and Sounds]], [[Combat Moment Event Bus]], [[Combat Network Protocol]].

#### S3-17 Hit-stop and buffered input at ping
- **Settles:** row S9 (client hit-stop delays the next input while the server timer runs on, so combos drop at ping; [[Hit-Stop and Impact Frames]], [[Input Buffering Cancels and Feints]]); the server feint check.
- **Do:** a 4-hit M1 string 10 times per profile; feint at the edge of the feint window.
- **Measure:** strings that drop; feint accepted vs rejected against the server log.
- **Pass / fail:** 10/10 strings stay true at `CC-250` (input banking works); feints match the window.
- **Update:** [[Hit-Stop and Impact Frames]], [[Input Buffering Cancels and Feints]], [[M1 Combo System]].

#### S3-18 Animation spoofing is visible to the server
- **Settles:** the server can see tracks a client plays on its own character through `Animator.AnimationPlayed` ([[Exploit Case Studies in Roblox Combat]]).
- **Do:** client B plays an animation not in the game's list from a LocalScript.
- **Measure:** whether the server's `AnimationPlayed` fires with that id.
- **Pass / fail:** fires in 10/10.
- **Update:** [[Exploit Case Studies in Roblox Combat]], [[Anti-Exploit for Combat]].

#### S3-19 Training dummy vs a real player
- **Settles:** "dummies lie about PvP" ([[Training Dummies for Combat Testing]]); boss defender-side hit timing **[Ours, untested]** ([[Boss AI Architecture on Roblox]]) once a boss exists.
- **Do:** run the same 5 routes on a dummy and on a player at `CC-250`. If a boss exists, dodge its tells 20 times at `CC-0` and `CC-250`.
- **Measure:** route success per target; boss hits that land after a dodge on the dodger's screen.
- **Pass / fail:** record the gap; boss: no hit lands after a dodge that looked clean on the dodger's screen in 20/20.
- **Update:** [[Training Dummies for Combat Testing]], [[Boss AI Architecture on Roblox]].

#### S3-20 QA smoke set for every move (the M5 gate)
- **Settles:** the M5 definition of done ([[Combat QA Test Matrix]], [[Build Roadmap - From Zero to First Playable Combat]]).
- **Do:** for each move, rows S1–S5 and S8 at `CC-0` and `CC-250` on KBM; S1 and S3 on touch and gamepad. Fill a test card per move.
- **Measure:** pass/fail per cell; a report code for every fail ([[In-game Bug Reports with Combat Logs]]).
- **Pass / fail:** every smoke cell passes; failing cells have a repro rate ("8/10 at 250 ms") before and after the fix ([[Reproducing Combat Desyncs]]).
- **Update:** the move's test card next to its sheet ([[Move Sheet Template]]); [[Combat Bug Taxonomy and Triage]] for new bug kinds.

#### S3-21 Team Test over real internet
- **Settles:** what the simulator can't show: real interpolation at distance, bursty loss ([[Reproducing Combat Desyncs]]).
- **Do:** repeat S3-03, S3-06 and S3-11 with a remote tester in Team Test.
- **Measure:** the same figures as those tests, plus each tester's `GetNetworkPing()`.
- **Pass / fail:** results within the `CC-100` / `CC-250` bands for the matching ping.
- **Update:** the same notes as S3-03, S3-06 and S3-11.

## 7. Session 4: load and phones (M7)

Thresholds are from [[Combat Load Testing Plan]] and [[Combat Performance Budget at 20+ Players]]. Write them in the results log **before** testing.

#### S4-01 Synthetic brawl (thresholds A)
- **Settles:** `BrawlBots` (24 NPC fighters through `CombatService.tryStartMove`) and the server budget ([[Combat Load Testing Plan]], [[One Combat Path for Players and NPCs]]).
- **Do:** run 24 bots for 10 min in Studio, then in a published test place. Sample every 30 s as in the plan's section 3.
- **Measure:** heartbeat Hz, `Combat.*` ms per frame, hit queries per frame and parts per query, memory.
- **Pass / fail:** heartbeat ≥ 58, `Combat.*` ≤ 3 ms average and ≤ 6 ms peak, ≤ 4 queries per frame and ≤ 50 parts per query, no `stepWorldThrottled` **[Vault]**.
- **Update:** [[Combat Load Testing Plan]], [[Combat Performance Budget at 20+ Players]].

#### S4-02 Hit query cost
- **Settles:** the open "measure hitbox query cost" item (the Combat Load Testing Plan line in the open questions); box vs sweep cost in [[Hitbox Design]].
- **Do:** wrap the resolver phases with MicroProfiler labels ([[Profiling Combat with the MicroProfiler]]); run S4-01; then double the bot count.
- **Measure:** µs per query, per box and per sweep; scaling from 24 to 48 bots.
- **Pass / fail:** within the budget row in [[Combat Performance Budget at 20+ Players]].
- **Update:** [[Combat Performance Budget at 20+ Players]], [[Hitbox Design]], [[Profiling Combat with the MicroProfiler]].

#### S4-03 Eight clients (thresholds B)
- **Settles:** combat traffic per client and client-side culling ([[Combat Load Testing Plan]] stage 2, [[Combat Network Protocol]]).
- **Do:** Server & Clients with 8 clients plus the synthetic brawl, at `CC-100` and `CC-250`. Toggle one system at a time for the per-system A/B on `Stats.DataSendKbps`.
- **Measure:** S→C kbps per client; per-remote estimate (top 5); hints beyond 150 studs.
- **Pass / fail:** ≤ 10 kbps per client in a brawl; no unreliable remote over 900 bytes; no hints beyond 150 studs **[Vault]**. Client frame times on one PC are worse than real; use them only for relative cost.
- **Update:** [[Combat Network Protocol]], [[Combat Load Testing Plan]].

#### S4-04 Scripted multi-client scenarios
- **Settles:** the `StudioTestService` flow, which the notes treat as **[Unverified]** until run ([[Automated Combat Tests]], [[Reproducing Combat Desyncs]]).
- **Do:** a plugin calls `ExecuteMultiplayerTestAsync(4, args)` with the profile set through `NetworkSettings`; the server runs the five scenarios (stun interrupt, trade, late joiner, leave mid-grab, death mid-move) and calls `EndTest`.
- **Measure:** whether the flow works as documented; scenario results.
- **Pass / fail:** all five pass at `CC-250`, repeatable.
- **Update:** [[Automated Combat Tests]], [[Reproducing Combat Desyncs]].

#### S4-05 VFX budget on a mid-range Android phone
- **Settles:** the VFX budget numbers (the phone-profiling item in the open questions; [[VFX Performance Budgets]]); the `ForgeLod` client sketch and LOD recipes ([[VFX Detail Levels - Selection Logic]], [[Forge Recipe LOD Table]], [[Graphics Quality and VFX Scaling]]).
- **Do:** published test place; play each Forge recipe at High, then let the governor pick; then a 6-player ult storm. Enable the debug overlay.
- **Measure:** frame time average and worst; governor tier; particle estimate; 100/s mobile emitter cap behaviour **[Docs]**.
- **Pass / fail:** steady ≥ 30 fps with the governor on; each recipe's LOD level looks as the table says.
- **Update:** [[VFX Performance Budgets]], [[VFX Detail Levels - Selection Logic]], [[Forge Recipe LOD Table]], [[Capes Hair and Sheaths - Setup Options]] (skinned cape from S2-17).

#### S4-06 Bars, BillboardGuis and Highlights on a low-end phone
- **Settles:** BillboardGui cost with 25 characters ([[Health and Posture Bars - Implementation]], DevForum measurements); Highlight cost on mobile (first on-screen Highlight up to about 1 ms GPU, [[API Facts Checked]] row 2a).
- **Do:** 25 characters with health and posture bars; then add Highlights one by one up to 10.
- **Measure:** frame ms with 0 and 25 bars; ms added by the first and the tenth Highlight.
- **Pass / fail:** bars cost ≤ 2 ms in total **[Ours]**; record the Highlight figures.
- **Update:** [[Health and Posture Bars - Implementation]], [[Combat HUD Design]], [[API Facts Checked]].

#### S4-07 Audio voice dropouts
- **Settles:** the engine's audible cap is unknown; DevForum reports dropouts around 50–65 playing sounds ([[Combat Performance Budget at 20+ Players]], [[Combat Audio in Roblox - Sound vs Audio API]]).
- **Do:** with the voice cap off, play 10, 30, 50, 70, 90 overlapping sounds on PC and phone.
- **Measure:** where sounds start dropping.
- **Pass / fail:** record; set the game's voice cap below it with margin.
- **Update:** [[Combat Performance Budget at 20+ Players]], [[Combat Audio in Roblox - Sound vs Audio API]], [[Combat Mix and Priority]].

#### S4-08 15-minute phone soak (thresholds C)
- **Settles:** phones hold 30+ fps under thermal load ([[Combat Load Testing Plan]] stage 3).
- **Do:** a 15-minute brawl with 8+ players, at least 2 on mid phones.
- **Measure:** fps at minute 2 and minute 15; device temperature by feel and OS warning.
- **Pass / fail:** steady ≥ 30 fps; drop ≤ 20 % from minute 2 to minute 15 **[Vault]**.
- **Update:** [[Combat Load Testing Plan]], [[Combat Performance Budget at 20+ Players]].

#### S4-09 Published server soak with churn
- **Settles:** no leaks over hours ([[Combat Load Testing Plan]] stage 4).
- **Do:** published private server, 3–6 h, testers rejoining every 20–40 min, synthetic fighters filling gaps.
- **Measure:** memory, Luau heap and instance count at hour 1 and hour 4 in the same game state; heartbeat cost.
- **Pass / fail:** hour 4 within 10 % of hour 1; heartbeat not climbing with flat memory **[Vault]**.
- **Update:** [[Combat Load Testing Plan]].

#### S4-10 45-minute human playtest
- **Settles:** the full stage-3 script ([[Combat Load Testing Plan]] section 6): free brawl, ult storm, split fights, rejoin wave, survey.
- **Do:** run the script with 20+ testers, at least 5 on phones; record a server MicroProfiler dump during the brawl and the ult storm.
- **Measure:** the thresholds above plus survey answers ("any hit feel late?").
- **Pass / fail:** thresholds A–C hold; fewer than 1 in 5 testers report late hits **[Ours]**.
- **Update:** [[Combat Load Testing Plan]], [[Combat Performance Budget at 20+ Players]], [[Feel Refinement Process]].

## 8. Session 5: plugin checks (any time after M0, before M6)

#### S5-01 Styl Curve export: publish and play
- **Settles:** Curve export (CurveAnimation with Vector3Curve, EulerRotationCurve and MarkerCurve) publishes and plays in the game (**[Unverified]** in [[Styl Exporting and Publishing]]; [[Roblox Animation Editor for Combat]]).
- **Do:** export the jab as Curve and as KeyframeSequence; publish both; play both on an R6 character in Play and in a live server.
- **Measure:** pose difference at 5 sample times; markers firing from the MarkerCurve; file size.
- **Pass / fail:** both play, markers fire, poses match within a visible tolerance.
- **Update:** [[Styl Exporting and Publishing]], [[Roblox Animation Editor for Combat]], [[Styl Limitations and Gotchas]].

#### S5-02 Styl publish-ID detection for group uploads
- **Settles:** Styl lists only **your user's** animations, so group uploads are probably not detected (**[Unverified]**; [[Styl Exporting and Publishing]], [[Styl Worked Example - 3-Hit R6 M1 Chain]]).
- **Do:** publish one clip to your user and one to the game's group.
- **Measure:** whether Styl fills in the ID for each within its 200 s polling window.
- **Pass / fail:** record; if group uploads fail, keep the manual-ID step.
- **Update:** [[Styl Exporting and Publishing]], [[Styl Worked Example - 3-Hit R6 M1 Chain]].

#### S5-03 Styl camera `Origin` and camera restore
- **Settles:** how to place a character-relative shot with the module player's `Origin` (**[Unverified]** in [[Styl Camera Tracks and Shake]]); the player doesn't give the camera back on `Stop()` ([[Ultimate Animation Workflow]]).
- **Do:** author a cutscene with the dummy at a known spot; play it with `Origin` = the character's root CFrame at 3 positions and 2 facings. Call `Stop()` without `RestoreCamera()`.
- **Measure:** shot framing vs the authored one; camera type after `Stop()`.
- **Pass / fail:** framing matches at every position; record the stop behaviour.
- **Update:** [[Styl Camera Tracks and Shake]], [[Ultimate Animation Workflow]], [[Cinematic Camera for Ultimates]].

#### S5-04 Forge Screen Effect inside a Model (1.4.5)
- **Settles:** Screen Effects inside a Model are skipped in 1.4.5 unless the Model has explicit `SpinRotation = (0,0,0)`, `Scale_Start = 1` and `Scale_End = 1` attributes; fixed in v2 ([[VFX Forge Gotchas and Version Differences]], [[VFX Forge Shockwaves Shake and Screen Effects]]).
- **Do:** a Model with a Screen Effect part; emit without and with the three attributes; repeat in v2 if installed.
- **Measure:** whether the overlay shows.
- **Pass / fail:** claim passes if it shows only with the attributes in 1.4.5.
- **Update:** [[VFX Forge Gotchas and Version Differences]], [[VFX Forge Shockwaves Shake and Screen Effects]], [[VFX Forge v2 Upgrade Guide]].

#### S5-05 Forge rocks on Terrain
- **Settles:** in Exclude mode the runtime always adds Terrain to the ray filter, so ring rocks never land on Terrain; what Include mode does ([[Forge Recipe - Ground Crater with Rocks]], [[VFX Forge Shockwaves Shake and Screen Effects]]).
- **Do:** emit the crater recipe on Terrain and on a part, in Exclude mode and in Include mode with Terrain tagged or listed.
- **Measure:** rocks spawned; their colour and material.
- **Pass / fail:** record. If Include lands rocks on Terrain, document the setup; if not, keep the recipe's Terrain fallback.
- **Update:** [[Forge Recipe - Ground Crater with Rocks]], [[VFX Forge Shockwaves Shake and Screen Effects]], [[Ground Debris and Craters]].

#### S5-06 Forge camera shake vs a custom combat camera
- **Settles:** Forge sums shakes at `RenderPriority.Last + 1` and resets the camera on Heartbeat; a custom camera that sets CFrame may fight it ([[VFX Forge Shockwaves Shake and Screen Effects]], [[Camera Shake]]).
- **Do:** run the game's combat camera; emit a Forge shake 20 times; then run the vault's own trauma shake at the same time.
- **Measure:** drift; double shake; jitter after the shake ends.
- **Pass / fail:** no drift or jitter. If it fights, route Forge shakes into your camera's offset and note it.
- **Update:** [[VFX Forge Shockwaves Shake and Screen Effects]], [[Camera Shake]], [[Combat Camera]].

#### S5-07 Forge v2 extras and the `enable` gotcha
- **Settles:** the [v2] parts of the beam and lightning recipes (beam flipbook, `Speed_Texture_*`, `EmitOnFinish` inside a Beam), read from source but never run ([[Forge Recipe - Beam Attack]], [[Forge Recipe - Lightning Strike]], [[VFX Forge v2 Upgrade Guide]]); `vfx.enable(model)` setting `Enabled = true` on BaseParts turns them into Screen Effects ([[VFX Forge Gotchas and Version Differences]]).
- **Do:** in a v2 build, play both recipes; then call `enable` on a model containing a BasePart and emit it.
- **Measure:** each v2 feature works; whether the BasePart becomes a Screen Effect.
- **Pass / fail:** record per feature.
- **Update:** [[Forge Recipe - Beam Attack]], [[Forge Recipe - Lightning Strike]], [[VFX Forge v2 Upgrade Guide]], [[VFX Forge Gotchas and Version Differences]].

## 9. Session 6: live-service checks (M8, published test place, two accounts)

#### S6-01 Test purchases with forced save failures
- **Settles:** the ReceiptService and ShopService sketches; idempotent `ProcessReceipt` ([[Purchases and Receipts for Combat Cosmetics]]; roadmap M8 test).
- **Do:** Studio test purchases (they don't charge). Force the save to fail once, then succeed; buy twice quickly; leave mid-purchase.
- **Measure:** `NotProcessedYet` on failure; exactly one grant per receipt; grant after rejoin.
- **Pass / fail:** no lost and no doubled grants in every case.
- **Update:** [[Purchases and Receipts for Combat Cosmetics]], [[Cosmetic Monetisation for Combat Games]].

#### S6-02 Arena teleports and reserved servers
- **Settles:** the `ArenaMatch` server sketch (needs a two-account live test); whether `PrivateServerId` equals the GUID you passed (**[Unverified]**) ([[1v1 Arena Mode Spec]], [[Custom Servers and Tournament Mode]]).
- **Do:** two accounts queue, teleport to a reserved server, play a match, one leaves mid-round.
- **Measure:** server-kind check result; `PrivateServerId` vs the reserved code; round flow; forfeit handling.
- **Pass / fail:** both arrive, the match ends correctly on leave, a third account can't join.
- **Update:** [[1v1 Arena Mode Spec]], [[Custom Servers and Tournament Mode]].

#### S6-03 Ranked queue across two servers
- **Settles:** the MemoryStore and Teleport service code ([[Cross-Server Matchmaking on Roblox]], "run two-server tests before use").
- **Do:** two accounts in two different public servers join the queue.
- **Measure:** time to match; record TTL; result write idempotency after a forced retry.
- **Pass / fail:** matched and teleported; one rating write per match.
- **Update:** [[Cross-Server Matchmaking on Roblox]], [[Rating Systems for PvP]].

#### S6-04 Experience configs return type
- **Settles:** whether `ConfigService` `GetValue` returns a string or a decoded table for a JSON config (**[Unverified]**; [[Live Tuning and Balance Configs]]).
- **Do:** publish a JSON config; read it on the server; `typeof` the result.
- **Measure:** type; refresh delay after an edit.
- **Pass / fail:** record; remove the branch the sketch doesn't need.
- **Update:** [[Live Tuning and Balance Configs]], [[Public Test Servers and Balance Rollouts]].

#### S6-05 In-game bug reports end to end
- **Settles:** the report service and client button, rate limits and Secrets ([[In-game Bug Reports with Combat Logs]]).
- **Do:** file a report from the published place; spam the button 10 times.
- **Measure:** report arrives with the combat ring attached; rate limit triggers; no personal data in the payload.
- **Pass / fail:** one report delivered, spam blocked, sanitized.
- **Update:** [[In-game Bug Reports with Combat Logs]].

### Not Studio tests (footage or reading)
These items in the open questions need 60 fps footage or reading, not Studio, so they are not in this plan: Deepwoken parry window, posture regen and roll/feint cooldowns ([[Deepwoken Parry Feint and Posture Numbers]], [[Deepwoken Dodge Roll and Tempo]]); TSB awakening invulnerability ([[Multiplayer Cinematics and Fairness]]); M1 startup and link gaps from frame-stepped TSB/JJS/Deepwoken footage ([[Combat Balancing Numbers]]); grab durations ([[Grab System Architecture]]); TSB and JJS mobile controls ([[Mobile Combat Button Layout]]); texture-pack contents and licence pages ([[Free VFX Texture Sources and Licences]]); audio upload quota ([[Combat Audio in Roblox - Sound vs Audio API]]).

## 10. Recording results

Keep one results log per session, as a note next to the test place's changelog or in a spreadsheet. Fill **Expected** before running. Use slots, never names or UserIds.

| Test | Date | Build | Profile | Device | Expected | Measured value | Result | Repro / report code | Notes | Notes updated |
|---|---|---|---|---|---|---|---|---|---|---|
| S1-10 | 2026-11-__ | 0.1.0 | CC-0 | PC | Threshold 1.5 blooms Neon only |  | Pass / Fail / Partial |  |  |  |
| S3-03 | 2026-11-__ | 0.5.2 | CC-250 | PC ×2 | Grace ≤ 0.1 s; success within 15 pts of CC-0 |  |  |  |  |  |
| S4-08 | 2026-11-__ | 0.7.0 | real | Mid Android | ≥ 30 fps, drop ≤ 20 % |  |  |  |  |  |

Rules:
- **Measured value** is a number with a unit, or a short phrase for yes/no facts ("strings rejected: a.b, a b"). "Felt fine" is not a value.
- **Result:** Pass, Fail or Partial. Partial means some sub-claims passed; list which in Notes.
- **Latency tests:** give the count ("7/10") and the profile. Before and after a fix, keep both rows.
- **Notes updated:** list the note titles you changed. A test is closed only when this column is filled.
- When a value changes a number in another note, say so in that note's "Revised" line with the date and test id (for example "Revised 2026-11-20: INTERP = 0.13 s, measured in S3-01").

Session summary (one per session):

| Session | Date | Tests run | Pass | Fail | Partial | Blockers for the next milestone |
|---|---|---|---|---|---|---|
| 1 |  | /23 |  |  |  |  |
| 2 |  | /22 |  |  |  |  |
| 3 |  | /21 |  |  |  |  |
| 4 |  | /10 |  |  |  |  |
| 5 |  | /7 |  |  |  |  |
| 6 |  | /5 |  |  |  |  |

## Common mistakes
- Testing only at 0 ms, or using the "Ideal Fiber" preset as "no lag" (it adds 8 ms each way).
- Forgetting that applied Network Simulator values reset after a full Studio restart, so a "250 ms" run was really at 0.
- Writing the expected value after seeing the result.
- Counting a sketch as tested because it ran once, without `--!strict` Script Analysis or the stated pass line.
- Running latency tests against dummies only. Dummies skip client knockback, ownership and ping.
- Reading client frame times from 8 clients on one PC as real device performance.
- Testing VFX and audio cost only on a PC, or only in the Device Simulator (it uses your PC's hardware).
- Running a Session 3 test before the Session 1 facts it depends on (markers, interpolation), then tuning on a wrong assumption.
- Leaving a result in the log but not in the note that made the claim. The vault keeps saying "untested".
- Editing the live place or the live data stores for a test.

## Checklist
- [ ] Session 0 done: test place with its own data stores, four Network Simulator profiles saved, trace module installed, build label and mark key on.
- [ ] Results log created with Expected filled in before each test.
- [ ] Session 1 (23 tests) before M2 code relies on markers, MeshPart tinting or preloading.
- [ ] Session 2 (22 tests) before the M4 sign-off.
- [ ] Session 3 (21 tests) at 0/100/250 ms, plus `CC-Jitter` where marked; this is the M5 gate.
- [ ] Session 4 (10 tests) with real phones and a published soak before M7 sign-off.
- [ ] Session 5 (7 tests) before M6 kit production.
- [ ] Session 6 (5 tests) on a published place with two accounts before M8.
- [ ] Every closed test has its notes updated and its the open questions line ticked.

## Sources and links
- Claims and procedures: each test links the note that made the claim; numbers keep that note's label.
- Network Simulator, StudioTestService and testing-mode facts: [[Reproducing Combat Desyncs]] and [[Combat QA Test Matrix]] (Roblox docs, checked 2026-11-05).
- Load thresholds and the playtest script: [[Combat Load Testing Plan]], [[Combat Performance Budget at 20+ Players]].
- Automated and scripted tests: [[Automated Combat Tests]], [[Validating Move Data at Startup]].
- API facts already checked on the web: [[API Facts Checked]].
- Milestone order: [[Build Roadmap - From Zero to First Playable Combat]]. Open items: the open questions ("Needs Studio testing or new footage"). Rules: [[Top 50 Rules]].

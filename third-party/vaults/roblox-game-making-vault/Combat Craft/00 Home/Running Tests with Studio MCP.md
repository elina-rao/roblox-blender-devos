---
tags: [home, qa, testing, studio, mcp, ai-agents, automation, claude, playtest, planning]
source_confidence: rule-of-thumb (tool list and descriptions from the Roblox Studio MCP docs page, checked 2026-11-05; gotchas from LihFolk Vault V2 "Roblox Studio MCP Server" (Measured in its reference project) and from this user's own past sessions; the per-test classification, snippet outlines and the Session 1 script are our design [Ours] and have NOT been run)
updated: 2026-11-05
---
# Running Tests with Studio MCP

> [!tldr]
> - **Claude can run part of the [[Studio Test Plan]] for you through the Roblox Studio MCP server.** It builds the test scene with `execute_luau`, starts a one-client Play with `start_stop_play`, drives the character with `user_keyboard_input` / `user_mouse_input` (Client context only), measures in the Server and Client contexts, and reads tagged lines back with `get_console_output`.
> - **Split of the 88 tests [Ours]:** **19 fully automatable** (Claude sets up, runs, measures and gives the verdict), **59 partly automatable** (Claude sets up and measures; you look, listen, play, or press a Studio button), **10 human-only** (phones, real internet, published servers, two accounts, plugin publishing). Session 1: 4 / 19 / 0. Session 2: 11 / 11 / 0. Session 3: 0 / 19 / 2. Session 4: 1 / 4 / 5. Session 5: 3 / 3 / 1. Session 6: 0 / 3 / 2.
> - **What MCP can't do:** start a multi-client "Server & Clients" test (the docs list no parameters for `start_stop_play`), set Network Simulator profiles reliably (use the Network pill; Claude then checks the ping), run Script Analysis, record 60 fps video, use real phones or gamepads, publish, teleport, or judge how something looks, sounds or feels.
> - **Safe practice:** a copy of the place with its own data stores, a saved `.rbxl` backup before each session, edits only in Edit mode, `.Source` set directly and read back (`multi_edit` can silently not apply), short calls (under about 1.5 s), no publishing, no agent undo, every test object in one `MCPTest` folder that is deleted at the end.
> - **Every result says how it was checked:** "measured in Server context", "screenshot, you confirmed", or "not run". A Claude verdict on a visual test is never a pass by itself.

Related: [[Studio Test Plan]] · [[Starter Combat Framework]] · [[Combat QA Test Matrix]] · [[Automated Combat Tests]] · [[Reproducing Combat Desyncs]] · [[API Facts Checked]]

Labels: **[Docs]** Roblox Studio MCP docs page (create.roblox.com/docs/studio/mcp) or the Network Simulator page, checked 2026-11-05 · **[LihFolk]** LihFolk Vault V2 note, Measured in its reference project · **[Past sessions]** quirks this user hit in earlier sessions · **[Ours]** a choice made here · **[Unverified]** not confirmed.

## 1. The tools and the quirks that matter for testing

| Tool | Use in the test plan | Quirk |
|---|---|---|
| `list_roblox_studios` | First call of every session; pick the window by **place id** | The `studio_id` changes on every Studio restart [LihFolk] |
| `get_studio_state` | Before every edit and after every `start_stop_play` | Shows play state and which datamodels (Edit, Server, Client) exist [Docs] |
| `execute_luau` | Build scenes (Edit), measure (Server / Client during Play) | Runs on Studio's main thread: keep each call under about 1.5 s [LihFolk]. Edit calls fail during Play [Past sessions, LihFolk]. Changes made in Server or Client contexts are thrown away when Play stops |
| `start_stop_play` | Start and stop a one-client Play | The docs list no parameters, so it cannot pick "Server & Clients" or a client count [Docs]. It also ends anyone else's test |
| `get_console_output` | Read results | Print every result with a tag such as `[MCP S1-16]` so the lines are easy to find [Ours] |
| `user_keyboard_input`, `user_mouse_input` | M1 chains, walking, shift-lock, clicking dev panels | **Client context only** [Past sessions]. Keys and mouse only: no gamepad triggers, no touch [Docs list] |
| `character_navigation` | Walk the character to a spot | Play only [LihFolk] |
| `screen_capture` | Visual tests (Session 1) | Black or stale image if Studio is not the front window; AlwaysOnTop BillboardGuis are not drawn; a camera-position capture can leave the camera Scriptable [LihFolk] |
| `script_read`, `script_grep`, `search_game_tree`, `inspect_instance` | Find the module under test, confirm an edit landed | Filter `search_game_tree` by path and depth |
| `multi_edit` | Avoid for test edits | May silently not apply [Past sessions]. Set `.Source` from `execute_luau` in Edit and read it back instead |

Other quirks from past sessions: **HttpService calls to localhost are blocked**, so the "serve big files from a local HTTP server" trick in the LihFolk note does not work here. Large sources go in through Rojo or by pasting into the command bar. If the project uses Rojo (the [[Starter Combat Framework]] does), the files on disk own the code: Claude edits files, Rojo syncs, and MCP only runs and measures.

### Long tests inside the 1.5 s budget
Most tests take longer than one call (50 chains, 30 s samples, 3 s ownership logs). Pattern [Ours, Unverified that a spawned thread keeps running after the call returns; test once at the start of Session 1]:

```lua
-- Server or Client context during Play: start the work, return at once.
task.spawn(function()
	-- ... the test, logging rows with print("[MCP S1-18] ...") ...
	print("[MCP S1-18] DONE")
end)
return "started"
```

Then poll `get_console_output` for the `DONE` line. If the thread dies with the call, fall back to budgeted chunks that return a resume index (LihFolk "Roblox Studio MCP Server", section 5.3).

## 2. What MCP can't do (and the workaround)

| Can't | Why | Workaround |
|---|---|---|
| Start several real clients | `start_stop_play` has no client-count option [Docs] | You start **Test → Clients and Servers → Server & Clients** by hand. Whether `execute_luau` can then reach client 1 and client 2 separately is **[Unverified]**: check it once at the start of Session 3. Fallback: a LocalScript test harness in each client that reacts to server attributes, with the server logging results (the StudioTestService pattern in [[Automated Combat Tests]]) |
| Set Network Simulator profiles | The NetworkSettings reference lists the delay properties as read-only, while the Network Simulator page says each control maps to a NetworkSettings property for plugins [Docs, conflicting]; the security level `execute_luau` runs at is unknown | You press the **Network** pill and **Apply** (Session 0 in [[Studio Test Plan]]). Claude then measures `Players.LocalPlayer:GetNetworkPing()` in the Client context and refuses to run the test if the ping doesn't match the profile. This also catches the "profile reset after restart" mistake |
| Run Script Analysis (`--!strict` type errors) | Not a tool [Docs list] | Run `luau-lsp` or `luau-analyze` on the Rojo files on disk (not installed yet, per [[Starter Combat Framework]] section 8), or you read the Script Analysis panel |
| MicroProfiler dumps, 60 fps recordings, frame stepping | UI and external tools | Claude times code with `os.clock()` and `debug.profilebegin` labels; you record with OBS or save the dump ([[Profiling Combat with the MicroProfiler]]) |
| Judge looks, sound or feel | Screenshots are unreliable; no audio | Claude captures and describes; you confirm |
| Phones, gamepads, touch | No device link; input tools are keyboard and mouse | You play on the device; Claude reads server logs if the device joins a Team Test |
| Publish, teleport, Team Test, live servers, two accounts | Not tools, and publishing is off limits here anyway | Human-only (Session 6, S4-09) |
| Import files, upload images | No importer; `upload_image` needs an HTTP URL and localhost is blocked | You import meshes and upload textures, animations and sounds; you give Claude the ids |
| Use plugin UIs (Styl Animator, VFX Forge editor), Game Settings, Creator Hub | UI only | You click; Claude checks the result |
| Edit while Play runs | The Edit datamodel is unavailable during Play | Stop Play first. This also means Claude can't do S1-20's "edit a script during the playtest" the way you would |
| Restart Studio or change FFlags | Outside Studio's datamodel | You restart; Claude calls `list_roblox_studios` again for the new id |

## 3. Safe practice

1. **Work on the test place from Session 0, never the game place.** It has its own data stores. A place in the same experience shares data stores with the live game. If you only have a local `.rbxl` copy, keep "Enable Studio Access to API Services" off so nothing writes real data.
2. **Back up before each session:** File → Save to File As a dated `.rbxl` (for example `CC-test-2026-11-06-pre-S1.rbxl`) and check Version History has a recent point.
3. **Never publish.** Claude has no publish tool and must not look for one. Session 6 runs on a published *test* experience that you publish.
4. **Edit mode for edits, Play for measuring.** `get_studio_state` before every edit. Wrap Edit changes in `ChangeHistoryService` recording so you can undo them as one step. Claude never calls undo itself.
5. **One folder for test objects:** `Workspace.MCPTest` and `ServerStorage.MCPTest`. Delete both at the end and confirm with `search_game_tree`.
6. **Set `.Source` and read it back.** Keep the original source (or the Rojo file) so it can be restored; compile with `loadstring` before saving.
7. **One Studio, one driver.** Don't type in Studio while Claude is in Play; `start_stop_play` ends your test too.
8. **Purchases:** in S6-01 you click the test purchase prompts, not Claude.
9. **Assets:** Claude doesn't insert Creator Store assets for tests. Use your own uploads.
10. **Stop on a denied call.** If the permission system blocks a call, Claude reports it instead of finding a way around it.

## 4. Classification by session

**A** = fully automatable · **P** = partly automatable (Claude sets up and measures, you play, look or click) · **H** = human-only. Test ids and pass lines are in [[Studio Test Plan]]; this section only says who does what.

### Session 1: API facts (single client) — A 4 · P 19 · H 0

Most Session 1 facts are visual. Claude builds each scene in Edit, sets and **reads back** each value (read-back is numeric, so that half is automated), takes screenshots in Play with Studio in front, and you confirm what the picture shows.

| Test | Class | Claude does | You do |
|---|---|---|---|
| S1-01 MeshPart tint | P | Build the three parts, set `Color` and `VertexColor` (1,0,0) and (2,2,2), read back, capture | Upload the test texture; confirm white stays white |
| S1-02 Soft alpha | P | Step Transparency 0 → 0.05 on both setups, capture each | Upload the smoke texture; name the first blending value |
| S1-03 UVs outside 0–1 | P | Apply the texture, capture from a fixed camera | Export from Blender and import both cylinders |
| S1-04 Neon + scale cost | P | Spawn 200 + 200 rings, tween each kind 30 s in a spawned thread, log average frame ms from `RenderStepped` deltas | Confirm whether textured Neon glows |
| S1-05 ForceField | P | Step Transparency 0 / 0.5 / 0.9 / −0.5, read back, capture | Judge the shell and the inner Neon |
| S1-06 Negative LightEmission | P | Set 1 / 0 / −0.1 / −1, **read back (numeric verdict on clamping)**, capture over both floors | Judge the darkening |
| S1-07 Flipbook OneShot | P | Apply sheets, set Lifetime and framerates, read `get_console_output` for `FlipbookIncompatible` | Upload sheets; record at 60 fps and count frames |
| S1-08 2048 on particles | P | Apply the chart to a particle, a Beam and a Decal; capture close up | Upload; judge the 1-pixel lines |
| S1-09 Beam axis | P | Build the beam, cycle `TextureMode` and `TextureLength`, capture | Count arrows and direction |
| S1-10 Bloom above 1 | P | Set Threshold 0.8 / 1 / 1.5 / 2, **read back**, capture | Say which objects bloom |
| S1-11 Atmosphere haze | P | Place emitter, beam and part at 50 / 150 / 300 studs, capture | Compare fading |
| S1-12 Exposure on unlit VFX | P | Set −1 / 0 / +1, capture the same framing | Compare brightness with a colour picker |
| S1-13 Blur maximum | P | Set 24 / 56 / 80 / 120, capture | Say where it stops changing |
| S1-14 Highlight limit | P | Spawn 260 Highlights, disable 10, add 10, add ColorCorrection; capture | Count outlines (no API reports how many render) |
| S1-15 UIGradient fills | P | Build the bar and 20 conical icons, animate, log frame ms | Check the edges at 0 % and 100 % |
| S1-16 PreloadAsync + AudioPlayer | **A** | Snippet below | Give a sound and a texture id |
| S1-17 Markers on the client | **A** | Snippet below | Give a marked clip id (and the Curve clip from S5-01 for `GetMarkers`) |
| S1-18 Markers on the server | **A** | Snippet below | Give the clip id; an R6 NPC rig in the place |
| S1-19 EvaluationThrottled, MoveDirection | **A** | Snippet below | — |
| S1-20 Attribute names, live edits | P | Run the five `SetAttribute` names in Edit and log which error (automated) | Edit the module value in the script editor during Play; Claude then re-requires it in the Server context |
| S1-21 Particles in a ViewportFrame | P | Build the ViewportFrame + WorldModel with emitter and Beam, capture | Confirm what renders |
| S1-22 Avatars on R6 | P | Print each handle's `ClassName`, `CanQuery`, `CanTouch`, `Size` for your avatar and 5 descriptions; run the filter; count non-queryable handles (automated) | Toggle Avatar Settings in Game Settings; judge layered clothing |
| S1-23 Input Action System | P | Build the context; call `Fire` on the key and Scriptable bindings and log states (automated) | Squeeze a real gamepad trigger; slide off a touch button on a phone |

### Session 2: single-player feel (one client and dummies) — A 11 · P 11 · H 0

| Test | Class | Claude does | You do |
|---|---|---|---|
| S2-01 `--!strict` and boot | P | Compile every module with `loadstring`; start Play; read the `CombatBoot` and `CombatClient` boot lines and the boot time | Read the Script Analysis panel (or install luau-lsp) |
| S2-02 Boot checks and marker audit | **A** | Snippet below | — |
| S2-03 Jest-Lua in Studio | P | Run `runCLI` from the Edit context and read the pass count | Set `FFlagEnableLoadModule` in `ClientAppSettings.json` and restart Studio. Keep VFX Forge out of the tests ([[VFX Forge Licensing]]) |
| S2-04 M1 chain client | **A** | Snippet below | — |
| S2-05 Dummy readout vs sheet | **A** | Drive each link, the heavy on block and the meaty-into-roll 10 times with input; read the server readout rows; compare with the sheet within 0.05 s | — |
| S2-06 Hit-stop | P | Log `AnimationTrack.Speed` per frame in Client context to measure stop length; toggle shift-lock with a key; kill the character mid-stop in Server context; check speed restored | Record at 60 fps; judge the feel |
| S2-07 Camera shake | P | Fire 100 shakes; log camera CFrame relative to the head before and after (drift is numeric); repeat in shift-lock and first person | Say if first person is comfortable at half amplitude |
| S2-08 Default camera vs added rotation | **A** | Snippet below | — |
| S2-09 Forge recipes | P | Play each recipe 100 times; log `Stats.InstanceCount` before and after 30 s; count playing Sounds per hit (doubled sound check) | Judge each recipe against its description |
| S2-10 Mesh VFX player | **A** | Play 20 overlapping bursts; log each layer's progress value per frame (sync), frame ms, and leftover descendants after 5 s | — |
| S2-11 SFX, voice cap, ducking | P | Fire 40 hits in 1 s; count live voices against the cap; log fader values for duck depth | The blind, crowd and phone listens |
| S2-12 Music stems | P | Log each stem's `TimePosition` drift for 5 min | Listen for flamming |
| S2-13 Directional reactions | **A** | Place the attacker at 8 angles around the dummy with `PivotTo`, hit light and heavy, log the chosen clip; 16/16 | — |
| S2-14 Procedural flinch | P | Log `Motor6D.Transform` during hits and on the corpse (numeric) | Turn on `UseFixedSimulation` if the property can't be set from script; confirm the flinch is visible |
| S2-15 Stances and lean | P | Log track `WeightCurrent` to measure the fade length; log lean angle | Watch for pops on a recording |
| S2-16 Weapon rig and sheath | P | 20 equip / sheath / draw cycles; log the weapon's offset from the hand and Torso (drift) | Judge whether the IK arm is useful |
| S2-17 Capes | P | Spawn 8 spring capes; log client ms per character | Judge whether the skinned cape deforms |
| S2-18 Ragdoll on a dummy | **A** | 20 ragdolls on parts and Terrain; log each joint's angle against its limit and head height against the floor | — |
| S2-19 NPC knockback | **A** | Launch the NPC 20 times, juggle 4 hits; log Humanoid state and `GetNetworkOwner()` each Heartbeat | — |
| S2-20 Debug overlays | **A** | Compare the overlay part's CFrame and Size with the logged query; search the server Workspace for overlay parts (must be 0) | — |
| S2-21 Live tuning panel | **A** | Change the damage through the panel (mouse input) or its attribute; hit; read the next hit's damage; try an illegal value | — |
| S2-22 Body VFX, numbers, cooldowns | **A** | Stack 4 statuses, 10 hits in 1 s, 4 cooldowns; count leftover attachments; read merged numbers in PlayerGui; compare displayed cooldown with the server deadline | — |

### Session 3: two clients under latency — A 0 · P 19 · H 2

Nothing here is fully automatable: every test needs **Server & Clients** started by you and a Network Simulator profile applied by you (section 2). Once both are running, Claude logs the server side, checks each client's ping against the profile, and fills in the counts. Where a test says "a human parries" or "both players M1", you (and a second person, or you on both windows) play.

| Test | Class | Note |
|---|---|---|
| S3-01 Interpolation delay | P | Scripted dummy; Claude computes median and 95th percentile per profile |
| S3-02 Onlooker marker signals | P | Scripted on both clients if `execute_luau` can reach each one; otherwise through the harness |
| S3-03 Parry window and grace | P | You parry 20 times per profile; Claude reads receive time, grace (≤ 0.1 s) and outcome from the server log |
| S3-04 Attacker latency lead | **H** | Needs asymmetric pings: a remote tester or a phone on mobile data |
| S3-05 Trades and clashes | P | Two players press together; Claude compares each client's outcome with the server log |
| S3-06 Knockback compliance | P | Scripted knockbacks and the cheat flag; Claude counts false positives and detections |
| S3-07 Grab ownership | P | Claude logs `GetNetworkOwner()` every Heartbeat for 3 s and the victim's `PlatformStand` |
| S3-08 Grab edge cases | P | Leaving needs a client to leave (you close a window, or `StudioTestService:LeaveTest()` in the harness) |
| S3-09 Paired playback | P | Claude counts `GetPlayingAnimationTracks()` per character on each client |
| S3-10 Cinematic camera | P | Claude reads `CameraType` and the camera subject after resets; you set shift-lock and first person |
| S3-11 Air combos and gravity | P | Route counts from the server log; you judge what client A sees of B under local gravity |
| S3-12 DI and techs | P | DI angle applied vs input from the log; you hold the direction |
| S3-13 Ragdoll ownership | P | Owner and recovery positions logged; you watch for snapping |
| S3-14 Rewind cap and limb error | P | Rewind seconds and arm error logged; you dash across the swing |
| S3-15 Misprediction rate | P | Predicted vs confirmed hits counted from both logs |
| S3-16 Cosmetics order, payload size | P | Order counted from `fx` rows; the 1,100-byte payload is scripted |
| S3-17 Hit-stop and buffered input | P | String drops and feint verdicts from the server log |
| S3-18 Animation spoofing visible | P | Scripted; only multi-client start is manual |
| S3-19 Dummy vs player | P | You play the routes and the boss dodges |
| S3-20 QA smoke set (M5 gate) | P | Claude runs the KBM cells it can drive and fills the test cards; touch and gamepad cells are yours |
| S3-21 Team Test over real internet | **H** | Remote tester over the real network |

### Session 4: load and phones — A 1 · P 4 · H 5

| Test | Class | Note |
|---|---|---|
| S4-01 Synthetic brawl | P | The Studio run is automatable (24 bots, server samples every 30 s, see snippet outline below); the published test place run is yours |
| S4-02 Hit query cost | **A** | Snippet below |
| S4-03 Eight clients | P | You start 8 clients and the profile; Claude reads `Stats.DataSendKbps` and per-remote estimates. Client frame times on one PC are relative only |
| S4-04 Scripted multi-client (StudioTestService) | P | `ExecuteMultiplayerTestAsync` is a plugin call; whether `execute_luau` may call it is **[Unverified]**. Claude writes the server scenarios; you run the plugin button |
| S4-05 VFX on a mid Android phone | **H** | Real phone, published place |
| S4-06 Bars and Highlights on a low-end phone | **H** | Real phone |
| S4-07 Audio voice dropouts | P | Claude plays 10 / 30 / 50 / 70 / 90 sounds on PC; you listen (and repeat on the phone) |
| S4-08 15-minute phone soak | **H** | Real phones, 8+ players |
| S4-09 Published server soak | **H** | Live private server, hours, testers rejoining |
| S4-10 45-minute human playtest | **H** | 20+ testers |

### Session 5: plugin checks — A 3 · P 3 · H 1

| Test | Class | Note |
|---|---|---|
| S5-01 Styl Curve export | P | You export and publish both clips in Styl; Claude plays both in Play, samples poses at 5 times, and logs MarkerCurve markers |
| S5-02 Styl group-upload ID detection | **H** | Styl UI and publishing to the group |
| S5-03 Styl camera `Origin` | P | You author the cutscene; Claude plays it at 3 positions and 2 facings and logs the camera CFrame and `CameraType` after `Stop()` |
| S5-04 Forge Screen Effect in a Model | **A** | Build the Model, emit with and without the three attributes, look for the overlay instance under the camera or PlayerGui within 0.2 s **[Unverified where Forge parents it; fallback: screenshot]** |
| S5-05 Forge rocks on Terrain | **A** | Emit the crater on Terrain and on a part in Exclude and Include modes; count rocks and log their Material and Color |
| S5-06 Forge shake vs custom camera | **A** | Run the combat camera, emit 20 shakes, log camera CFrame offset after each and frame-to-frame deltas after the shake ends |
| S5-07 Forge v2 extras | P | Claude checks the BasePart → Screen Effect conversion numerically; you judge the beam flipbook and texture speed |

### Session 6: live services — A 0 · P 3 · H 2

| Test | Class | Note |
|---|---|---|
| S6-01 Test purchases | P | Claude injects the forced save failure and calls the receipt handler twice with the same receipt in Server context (idempotency, one grant); **you click the test purchase prompts** and the rejoin |
| S6-02 Arena teleports | **H** | Teleports and reserved servers need the published place and two accounts |
| S6-03 Ranked queue | **H** | Two public servers, two accounts |
| S6-04 Config return type | P | You publish the JSON config in the Creator Hub; Claude reads it in the Server context and logs `typeof` |
| S6-05 Bug reports | P | Claude checks the rate limit and the sanitizer in Studio; delivery from the published place is yours |

## 5. Snippet outlines for the fully automatable tests

These are outlines, not tested code [Ours, UNTESTED]. Every one runs in the context named, inside the test place, and prints rows tagged `[MCP <test id>]`. Claude reads them back with `get_console_output`. Replace `<ID>` values with your uploads; check member names against the API reference before running (for example `AudioPlayer.AssetId`).

**S1-16 PreloadAsync with AudioPlayer** (Client context, Play)
```lua
local CP = game:GetService("ContentProvider")
task.spawn(function()
	for _, auto in { false, true } do
		local ap = Instance.new("AudioPlayer")
		ap.AutoLoad = auto
		ap.AssetId = "rbxassetid://<SFX_ID>" -- check the property name in the reference
		ap.Parent = workspace
		local statuses, t0 = {}, os.clock()
		CP:PreloadAsync({ ap }, function(_, status) table.insert(statuses, tostring(status)) end)
		print(`[MCP S1-16] AutoLoad={auto} IsReady={ap.IsReady} statuses={table.concat(statuses, ",")} t={os.clock() - t0}`)
		ap:Destroy()
	end
	local ok, err = pcall(function() CP:PreloadAsync({ "rbxassetid://<TEXTURE_ID>" }) end)
	print(`[MCP S1-16] string id ok={ok} err={err}`)
end)
return "started"
```
Read back: `IsReady` for each `AutoLoad`, the status list, whether the string id errors. Verdict: claim passes if `IsReady=false` after preload with `AutoLoad=false`.

**S1-17 Markers on the client** (Client context, Play)
Load the clip on the local character's Animator; on `RenderStepped`, print `Length` each frame until it is non-zero (frame count). Connect `GetMarkerReachedSignal` for the three marker names; play, then set `TimePosition = 0.5` right after the 0.2 marker; print which markers fired. For the Curve clip, print every key and value from `MarkerCurve:GetMarkers()`. Read back: frames at `Length == 0`, markers fired after the seek, the field names.

**S1-18 Markers on the server** (Server context, then Client context; one Play per variant)
(a) Server: load the clip on an NPC's Animator, record `t0 = workspace:GetServerTimeNow()` at `Play()`, print `(now − t0) − expected` at each marker for plays 1, 2 and 10. `start_stop_play` twice to restart, then repeat with a warm-up `Play(); Stop()` first. (b) Server: connect `Animator.AnimationPlayed` on the player's character and hook the marker signal of the replicated track; Client: play the clip; print server time on both sides. Read back: delay per play in ms; whether (b) fires and its offset.

**S1-19 EvaluationThrottled and MoveDirection** (Client, then Server, Play)
Client: `print(pcall(function() return animator.EvaluationThrottled end))`. Server: spawn a 4 s loop printing `humanoid.MoveDirection` every 0.5 s; then `user_keyboard_input` (Client) holds W for 3 s. Read back: property present or error; the server values while walking (zero or not).

**S2-02 Move data boot checks** (Edit, then Play)
Edit: save the original `MoveData` source, set `.Source` to a version with a missing animation id, a hit time past the clip `Length` and a marker 3 frames off; read the source back to confirm it changed. If Rojo owns the file, edit the file on disk instead. Start Play; read the boot-check lines and the check time from the console. Stop Play and restore the original source (read back again). Verdict: all three caught; boot under 2 s with 40 moves.

**S2-04 M1 chain client** (Client context, Play)
Hook `Animator.AnimationPlayed` and each M1 track's marker signal to count markers per chain. Then 50 times: `user_mouse_input` three clicks with the chain's spacing, wait, print `#animator:GetPlayingAnimationTracks()`. Run the 50 chains across several calls (about 5 per call). Read back: 150/150 markers, a flat track count.

**S2-08 Default camera vs added rotation** (Client context, Play)
```lua
local RS, cam = game:GetService("RunService"), workspace.CurrentCamera
local p0 = select(1, cam.CFrame:ToOrientation())
local n = 0
RS:BindToRenderStep("MCPPitch", Enum.RenderPriority.Camera.Value + 1, function()
	n += 1
	cam.CFrame *= CFrame.Angles(math.rad(0.5), 0, 0)
	if n == 60 then
		RS:UnbindFromRenderStep("MCPPitch")
		local p1 = select(1, cam.CFrame:ToOrientation())
		print(`[MCP S2-08] after60={math.deg(p1 - p0)}`)
		task.delay(1, function()
			print(`[MCP S2-08] after release={math.deg(select(1, cam.CFrame:ToOrientation()) - p0)}`)
		end)
	end
end)
return "started"
```
Read back: about 30° after 60 frames means it accumulates; about 0.5° means the camera rebuilds each frame.

**S2-05, S2-10, S2-13, S2-18 to S2-22** follow the same shape: set up in the Server context (dummy, attacker position with `PivotTo`, statuses), drive with input in the Client context, log one tagged row per trial, and compare with the pass line in [[Studio Test Plan]]. Use the dummy readout from [[Training Dummies for Combat Testing]], the overlay code from [[Combat Debug Overlays]], the limits in [[R6 Ragdoll Joint Limits and Setup]] and the NPC rules in [[NPC Knockback Juggles and Ragdoll]].

**S4-02 Hit query cost** (Server context, Play)
Wrap the query calls in the hit resolver with `debug.profilebegin("Combat.Query")` / `debug.profileend()` for the MicroProfiler, and with `os.clock()` accumulators per query kind (box, sweep). Start the 24-bot brawl, sample every 30 s in a spawned thread, then double to 48. Read back: µs per query and per kind, parts per query, scaling 24 → 48. Compare with [[Combat Load Testing Plan]] thresholds. The Studio half of S4-01 uses the same sampler with heartbeat Hz from `workspace:GetRealPhysicsFPS()` and memory from `Stats:GetTotalMemoryUsageMb()`.

**S5-04, S5-05, S5-06 Forge** (Client context, Play)
Emit through the game's `ForgeFx` wrapper, not by hand. S5-04: list new descendants of the camera and PlayerGui within 0.2 s of each emit. S5-05: count rock parts after the crater and print their `Material` and `Color`. S5-06: log the camera's offset from the head after each of 20 shakes and the largest frame-to-frame jump for 1 s after the last one.

## 6. Script: asking Claude to run Session 1

Paste these one at a time and wait for each answer. Values in angle brackets are yours.

**Before you start (you):** open the Session 0 test place (not the game place); File → Save to File As `CC-test-<date>-pre-S1.rbxl`; turn on Assistant → … → Manage MCP Servers → Enable Studio as MCP server; open Claude Code in the vault folder; keep Studio as the front window during captures. Upload the Session 1 assets (numbered flipbook sheets, smoke texture, gradient-arrow texture, 2048 chart, a sound, a marked animation clip) and write their ids in a scratch note.

1. **Orient, no changes.**
   > Read `00 Home/Running Tests with Studio MCP.md` and section 4 of `Studio Test Plan.md`. Then call `list_roblox_studios` and `get_studio_state` and tell me the place name, place id and state. Don't change anything yet.

2. **Confirm the place and set the rules.**
   > That's the test place, `<place id>`. Rules for this session: never publish; edit only in Edit mode and check the state first; set `.Source` directly and read it back instead of `multi_edit`; keep every call under 1.5 s; put all test objects in `Workspace.MCPTest` and `ServerStorage.MCPTest`; tag every print `[MCP <test id>]`; stop Play when you finish a test; if a call is denied, stop and tell me.

3. **Write expected values first.**
   > Create a Session 1 results log using the table in section 10 of the test plan. Fill Expected for all 23 tests from the plan before running anything. Show it to me.

4. **Check the long-test pattern.**
   > Start Play. In the Server context, spawn a thread that prints `[MCP probe] tick` every 0.5 s for 3 s, return at once, then read the console. Tell me whether the thread kept running after the call returned. Stop Play.

5. **Run the four automatable tests.**
   > Run S1-16, S1-17, S1-18 and S1-19 one at a time using the outlines in section 5. Ids: sound `<id>`, texture `<id>`, clip `<id>` with markers `<names>` at 0.2 / 0.4 / 0.6 s. For each test show me the console rows you used, the measured value and pass / fail against the Expected column. Mark each "measured by Claude in <context>".

6. **Build the visual tests in batches.**
   > Build S1-06, S1-10, S1-12 and S1-13 in `Workspace.MCPTest`. Set each value, read it back, and report the read-backs. Then start Play and capture one screenshot per value from a fixed camera. Stop and ask me to judge each picture before you write a result.

   Repeat for S1-01, S1-02, S1-05, S1-09, S1-11, S1-14, S1-21 (then S1-03, S1-07, S1-08 after you import and upload their assets). For S1-04 and S1-15, also ask for the frame-time numbers.

7. **The mixed tests.**
   > S1-20: run the attribute-name half and log which names error. Then tell me when to edit the module during Play, and re-require it in the Server context after I say done. S1-22: print the handle table for my avatar and the 5 descriptions `<UserIds>` and run the filter; I'll do Avatar Settings and the layered jacket. S1-23: build the InputContext, test `Fire` on the key and Scriptable bindings; I'll do the trigger and the phone slide-off.

8. **Clean up and report.**
   > Stop Play. Delete both `MCPTest` folders and confirm with `search_game_tree`. Fill the results log: measured value, result, and how each was verified (measured / screenshot confirmed by me / not run). List the notes each result would change, as proposed edits. Don't edit them or the open questions until I approve.

9. **You:** review, approve the note edits, save the place, and fill the Session 1 row of the summary table.

## Common mistakes
- Letting Claude call a visual test a pass from a screenshot alone. Black or stale captures happen when Studio isn't the front window.
- Running a Session 3 test without checking each client's ping, so a "250 ms" run was really at 0 after a Studio restart.
- Trusting `multi_edit` without reading the source back, or editing scripts in Studio while Rojo owns the files.
- Trying to edit or build while Play is running (the Edit datamodel is unavailable).
- One long `execute_luau` loop that freezes Studio. Spawn and poll, or chunk.
- Using a `studio_id` from before a Studio restart.
- Testing in the game place, or a copy that shares the live data stores.
- Leaving `MCPTest` objects or modified sources in the place after the session.
- Planning on a local HTTP server for big sources; localhost is blocked here.
- Writing Expected after the result is in.

## Checklist
- [ ] Session 0 test place open; dated `.rbxl` backup saved; Version History point exists.
- [ ] MCP server enabled; `list_roblox_studios` shows the test place by place id; `get_studio_state` says Edit.
- [ ] Session rules pasted (section 6, step 2).
- [ ] Results log has Expected filled for every test in the session.
- [ ] Long-test pattern probed once (spawned thread survives or not).
- [ ] Assets uploaded and ids given to Claude before the tests that need them.
- [ ] Multi-client sessions: you started Server & Clients and applied the profile; Claude confirmed the ping per client.
- [ ] Every result records how it was verified.
- [ ] `MCPTest` folders deleted; sources restored and read back; Play stopped.
- [ ] Note edits reviewed by you before they go into the vault.

## Sources
- Roblox Docs, Studio MCP server: create.roblox.com/docs/studio/mcp (tool list and descriptions; `datamodel_type` Edit / Client / Server; `studio_id` on every call; no parameters listed for `start_stop_play`; nothing on multi-client tests or network simulation), checked 2026-11-05.
- Roblox Docs, Network Simulator (create.roblox.com/docs/studio/network-simulator) and the `NetworkSettings` reference: the simulator page says its controls map to NetworkSettings properties for plugins; the reference lists `InboundNetworkMinDelayMs` as read-only. Checked 2026-11-05; the conflict is why profiles stay manual here.
- LihFolk Vault V2: "Roblox Studio MCP Server" (tool table, gotchas 5.1–5.8, 1.5 s rule, clone-require), "MCP Workflows for Scripting and Debugging" (save gate, testing without Play, honest reporting), "UI Automation with VirtualInput and StudioTestService" (StudioTestService members, plugin runner), "Safety Rules for AI Agents in Studio" (session checklist).
- Skill file `roblox-studio-mcp` (`~/.claude/skills/roblox-studio-mcp/SKILL.md`): working loop, ChangeHistoryService recording, Rojo rule.
- This user's past sessions: Edit mode needed for edits, `multi_edit` silently not applying, localhost HttpService blocked, input tools Client-only.
- Vault: [[Studio Test Plan]] (all 88 tests and pass lines), [[Starter Combat Framework]] (module tree, boot order, Lune results, Rojo layout), [[Reproducing Combat Desyncs]] (Network Simulator profiles), [[Automated Combat Tests]] (StudioTestService scenarios), [[Build Roadmap - From Zero to First Playable Combat]] (milestones), [[Combat Craft Start Here]].

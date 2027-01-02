---
tags: [combat, networking, latency, game-feel, interpolation, remotes, unreliable, server-time, ping]
source_confidence: medium (Roblox API facts from the creator-docs reference pages; Roblox interpolation behaviour from DevForum community reports, not documented; budgets are rule of thumb and arithmetic)
updated: 2026-11-05
---
# Network Feel and Latency Budgets

> [!tldr]
> - **Three clocks of feel.** (1) Your own action: animation, swing sound and trail start on the input frame, **0 ms** budget. (2) Hit confirmation: one round trip plus a server frame, so 100-300 ms on real connections. That is too slow for impact feel, so predict the cosmetic impact ([[Client Prediction of Combat Feedback]]). (3) Seeing the enemy: about attacker one-way + victim one-way + an interpolation buffer, so 150-400 ms behind. This one decides parries ([[Ping and Parry Fairness]]).
> - **Roblox already interpolates other players' characters** and you can't tune it. Community reports put physics replication at about 20 Hz with a large, non-configurable buffer that varies with distance and ping. Assume **about 100 ms or more** on top of network latency, and measure it in your own game. [Community, not documented]
> - **Timing tools:** `Workspace:GetServerTimeNow()` is the shared clock (Unix seconds, monotonic, smoothed). `Player:GetNetworkPing()` is round-trip seconds without processing time. The client can only ask about `LocalPlayer`. The server can ask about anyone, but it is a client-influenced number, so clamp it. [Docs]
> - **UnreliableRemoteEvent** suits cosmetics and streams. Messages can be dropped or arrive out of order, payloads over **1,000 bytes are dropped**, and the throttle of about 500/s per client is shared by all unreliable remotes but is a separate pool from reliable ones. Never use it for outcomes. [Docs]
> - **Don't add input delay to your own actions.** On Roblox the move's startup *is* the input delay budget. Give moves enough startup that they can be reacted to at 200 ms, and keep the attacker's own feedback instant.

Revised 2026-11-05: Server Authority status made consistent with the vault (fully released 9 Jul 2026 per the DevForum announcement; the movement-validation docs page's "beta" line is stale), checked against Roblox sources as flagged by [[Build Roadmap - From Zero to First Playable Combat]].
Revised 2026-11-05: reaction-parry startup example changed from "0.45–0.6 s" to the receive-time floors (0.46 s at 150 ms, 0.56 s at 250 ms) from [[Ping and Parry Fairness]].

Labels: **[Docs]** creator-docs reference (checked 5 Nov 2026) · **[Community]** DevForum reports · **[Computed]** · **[Rule of thumb]** · **[Unverified]**.

## 1. The latency chain on Roblox

With round trip `a` for the attacker, `d` for the defender and `I` for the interpolation/replication buffer on the viewing client:

| Event | When it happens (attacker input at t = 0) | At a = d = 100 ms, I ≈ 100 ms |
|---|---|---|
| Attacker sees own swing | 0 | 0 ms |
| Server learns of swing | a/2 | 50 ms |
| Server hit decision at marker time `h` (with latency lead) | ≈ h | h |
| Attacker gets hit confirm (no prediction) | h + a/2 + a server frame | h + 67 ms |
| Defender sees swing start (anim replication) | a/2 + d/2 + I | ≈ 200 ms |
| Defender's parry reaches server | a/2 + d/2 + I + reaction + d/2 | 250 ms + reaction |
| Defender sees the hit land | h + d/2 + I | h + 150 ms |

**Animation replication delay** is not the same thing as the physics buffer, but owner-played tracks go owner → server → viewers, so viewers see them late by roughly that latency ([[Replicating VFX and Sounds]], LihFolk Replication and Ownership). How much extra buffering animation replication adds is **[Unverified]**. Measure it with the method below.

## 2. Budgets (what each layer may cost)

| Layer | Budget | If over budget | **[Rule of thumb]** |
|---|---|---|---|
| Own animation, swing SFX, trail, camera | 0 ms (same frame as input) | Feels "input lag". Never gate on the server |
| Own impact (spark, hit-stop, hit sound) on a predicted hit | ≤ 1 frame after the client's own contact frame | "Hits land at the end of the animation" (LihFolk field note) |
| Damage number, health bar, stun on the target | 1 round trip; at most about 250 ms is acceptable | Above it, show a provisional flash first |
| Defender sees startup | ≤ 40 % of the move's startup | Move becomes unreactable for that pair; lengthen startup or rely on a mix-up |
| Rewind compensation | capped at 0.25 s (existing rule) | Victims get hit "after dodging" |
| Cosmetic broadcast to others | Drop if older than 0.3 s on arrival | Late effects look like bugs; cull ([[Client-side VFX Replication Pattern]]) |

**Example.** An M1 with 0.30 s startup at 200 ms combined latency loses about 0.25-0.30 s before the defender even sees it, so it can only be parried on prediction (reading the string), not on reaction. That is fine for M1s. For **criticals and skills meant to be parried on reaction**, startup should be at least about 0.46 s at 150 ms and 0.56 s at 250 ms (starting value 0.55 s; [[Choosing Parry and Feint Values for Roblox]]). [Computed + Rule of thumb]

## 3. What Roblox does for replicated characters

- **Your own character** is simulated by your client (you own it), so your movement is effectively predicted for free. Everyone else sees it through the server, late.
- **Other characters** are interpolated by the engine. There is no documented buffer length and no setting. DevForum reports: physics replication at about 20 Hz with a large fixed buffer tuned for weak connections (Chrono's author); no fixed period, varying with camera distance, player distance, physics settings and ping (Character Interpolation Period thread). Custom replication libraries (Chrono, BetterReplication) exist to forward CFrames themselves with a smaller, configurable buffer. **[Community]**
- `Workspace.InterpolationThrottling` is marked deprecated in the docs. Don't build on it. **[Docs]**
- **What this means for combat:** the attacker hits a body that is about `victim one-way + I` in the past. That is why the server rewinds ([[Server Validation and Lag Compensation]]). The `INTERP = 0.1` constant there is a guess. Replace it with a measured value.
- **Server authority model** (`Workspace.AuthorityMode = Server`, opt-in, with client prediction and engine rollback) changes all of this. It reached **full release on 9 Jul 2026** ([DevForum, 9 Jul 2026: "[Full Release] Ship Fair And Competitive Games with Server Authority"](https://devforum.roblox.com/t/full-release-ship-fair-and-competitive-games-with-server-authority/4727993), checked 5 Nov 2026; LihFolk agrees). The announcement lists limits including **8 actively playing tracks per Animator** and remote events not synchronised with the simulation timeline. The older [movement-validation docs page](https://create.roblox.com/docs/scripting/security/network-ownership) still says beta; that line is out of date. For a layered-animation melee game it is a migration, not a switch. Revisit later. **[DevForum announcement + LihFolk V2]**

### Measuring the real buffer (cheap test)
1. Server: every Heartbeat, write the server time to an attribute on a test part, and move a server-owned dummy at constant speed.
2. Client: each frame, compare the dummy's rendered position with where the server time says it should be: `lag = (expectedPos - renderedPos).Magnitude / speed - GetNetworkPing() / 2`.
3. Log the median and the 95th percentile at different distances and with Studio's incoming replication lag setting. That figure is your `INTERP`.

## 4. The timing tools (facts)

| API | What it gives | Gotchas | Source |
|---|---|---|---|
| `Workspace:GetServerTimeNow()` | Client's best estimate of the server's Unix time in seconds, same on server | Monotonic, rate within 0.6 % of the local clock, smoothed. Errors on a client that isn't connected. Not secure for timed rewards | [Docs] |
| `Player:GetNetworkPing()` | Round-trip, isolated network latency in seconds (no deserialisation or processing) | Client: only `LocalPlayer`. The server can call it for any player, but the client can influence it, so clamp it (0-0.3 s for compensation) | [Docs] |
| `os.clock()` | Local high-precision timer | Different on every machine; local intervals only (buffers, cooldown UI) | [Docs] |
| `time()` | Time since the game started running | Use `GetServerTimeNow` for cross-boundary times | [Docs] |

Use server time **for start times you share** (`StunUntil`, a launch's `t0`, a VFX's spawn time). Use `GetNetworkPing` **only on the server, clamped**, to size grace windows and latency leads. Never accept a client-sent timestamp as an authority for windows ([[Anti-Exploit for Combat]]).

## 5. Remotes for combat

| Message | Remote | Why |
|---|---|---|
| Attack / parry / dodge request | `RemoteEvent` (reliable, ordered) | A lost parry is a lost fight |
| Hit result, stun, knockback, juggle curve | `RemoteEvent` | Outcomes must arrive; order matters |
| Cosmetic VFX hints, swing trails for others | `UnreliableRemoteEvent` | Loss-tolerant; doesn't wait behind lost packets |
| Aim / look-direction stream (if any) | `UnreliableRemoteEvent` + sequence number | Newest wins; drop stale |

UnreliableRemoteEvent facts **[Docs]**: unordered and unreliable; no resend; payloads over 1,000 bytes are dropped, and Studio's Output reports by how much; the client-to-server throttle is about 500 requests per second per client, shared by all remotes **of the same type**, so reliable and unreliable each have their own pool; a message with no connected handler is discarded. Payloads are encoded and compressed, so you can't know the exact size in advance. Keep them to an id, a few numbers and a CFrame.

## 6. Favour the attacker or the defender?

| Situation | Favour | Reason |
|---|---|---|
| Did the swing connect with the body I saw? | **Attacker**, rewind capped at 0.25 s | Visible hits that miss feel worst (Gambetta, Valve) |
| Parry, dodge i-frames, block timing | **Defender**: window from server receive time plus grace | Pressing a defence on your own screen must count |
| Hit vs parry at the same moment | **Defender** if the parry was received within its grace window | Deepwoken-style games live on parries |
| Very high ping attacker (RTT > about 220-250 ms) | **Stop favouring them**: cap the rewind, don't extend reach | Overwatch reportedly switches off shooter-favour above about 220 ms RTT (summary of the GDC 2017 talk) |
| Knockback, launch, float | **Server**, applied by the victim's owner, checked by the server | [[Detecting Clients That Ignore Knockback]] |

The cost of favouring the attacker is the "hit behind cover" or "hit after I dashed" complaint. The cap and the defender-favoured windows keep it rare.

## 7. Input delay: borrow from fighting games carefully

- Fighting games use **rollback plus a small fixed input delay** (often about 3 frames) so most remote inputs arrive in time and rollbacks stay small. Rollback hides corrections by starting the remote move a few frames into its startup (Infil's netcode explainer).
- **Roblox has no deterministic lockstep for characters**, so full rollback isn't available outside the server authority model. The usable lessons are:
  1. **Keep a consistent delay rather than a variable one.** Players adapt to a fixed delay, but not to jitter. Server latency leads should use a smoothed, clamped ping, not the raw value per message.
  2. **Remote moves appear a few frames into startup.** Viewers join a replicated track late. Design startup so the readable tell isn't in the first 0.1 s.
  3. **No visible correction when nothing could change**: during hitstun, knockdown and juggles the victim has no choices, so a late message just fast-forwards (the launcher note's `t0` pattern).
- **Never add artificial delay to the attacker's own animation** to "sync" it with the server. That trades the main source of feel for nothing.

## Common mistakes
- Waiting for the server before playing your own swing, trail or impact feedback.
- Treating `GetNetworkPing()` as one-way (it is round trip) or trusting it unclamped.
- Sending durations instead of server-time end stamps. Durations drift by the one-way latency.
- Assuming `INTERP = 0` because Studio has no lag. Test with simulated incoming lag and two clients.
- Putting outcomes (damage, stun, knockback) on an `UnreliableRemoteEvent`.
- A per-frame reliable `FireServer` stream eating the 500/s budget that parries also need.
- Designing reaction-parry moves with startup shorter than the latency they must survive.

## Checklist
- [ ] Own animation, SFX, trail and camera start on the input frame.
- [ ] Predicted cosmetic impact at the client's contact frame ([[Client Prediction of Combat Feedback]]).
- [ ] Interpolation delay measured in your own game and fed into the rewind `INTERP` constant.
- [ ] All shared timestamps in `GetServerTimeNow()`; ping used only on the server, clamped.
- [ ] Remote table: reliable for intents and outcomes, unreliable for cosmetics, all under 1,000 bytes.
- [ ] Startup review: every "parry on reaction" move survives 200 ms combined latency.
- [ ] Two-client tests at 0, 100, 250 ms.

## Sources
- Roblox docs (creator-docs reference, checked 5 Nov 2026): [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow) · [Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing) · [UnreliableRemoteEvent](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent) · [Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote)
- DevForum: [Chrono, custom physics replication](https://devforum.roblox.com/t/chrono-drop-in-custom-physics-replication-library/3873294) · [Character Interpolation Period](https://devforum.roblox.com/t/character-interpolation-period/1523855) · [BetterReplication](https://devforum.roblox.com/t/betterreplication-vastly-improve-your-combat-experience-by-fighting-lag/3260027) · [Responsiveness with high ping (Jan 2026)](https://devforum.roblox.com/t/how-to-handle-responsiveness-in-a-combat-system-with-high-ping/4257883) · [Ways to fix server hitbox delay (Jul 2025)](https://devforum.roblox.com/t/ways-to-fix-server-hitbox-delay/3820669)
- General netcode: [Gabriel Gambetta: Lag compensation](https://www.gabrielgambetta.com/lag-compensation.html) and series · [Glenn Fiedler: Snapshot Interpolation](https://gafferongames.com/post/snapshot_interpolation/) · [Valve: Source Multiplayer Networking](https://developer.valvesoftware.com/wiki/Source_Multiplayer_Networking) · [Infil: fighting game netcode, part 4](https://words.infil.net/w02-netcode-p4.html) · [Edgegap summary of the Overwatch GDC 2017 netcode talk](https://edgegap.com/blog/game-backend-deep-dive-overwatch-2016-netcode-architecture-rollback)
- LihFolk Vault V2: Client-Server Model; Client Prediction and Reconciliation for Combat (section 9, server authority model); RemoteEvents RemoteFunctions and Unreliable Remotes; Snapshot Interpolation for Custom Replication

Related: [[Client Prediction of Combat Feedback]] · [[Ping and Parry Fairness]] · [[Server Validation and Lag Compensation]] · [[Combat Systems MOC]]

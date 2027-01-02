---
tags: [combat, qa, bugs, triage, desync, ghost-hit, double-hit, stuck-state, infinite, exploit, debugging]
source_confidence: medium-low (taxonomy and triage rules are our design, built on the vault's combat architecture and LihFolk's desync classes and debugging method; Roblox API behaviour cited from the docs via the vault's checked notes; severity numbers are rule of thumb)
updated: 2026-11-05
---
# Combat Bug Taxonomy and Triage

> [!tldr]
> - Name the bug class first; the name points at the cause. Eight combat classes: **desync**, **ghost hit**, **double hit**, **stuck state**, **stuck animation**, **stuck camera**, **infinite combo**, **exploit**. Two smaller ones: **eaten input** and **device-only**.
> - Most classes come down to **two questions**: *which side is wrong?* (server truth vs one client's picture) and *what is missing?* (a deadline, an action token check, a dedupe key, a cleanup on death or respawn, a cap).
> - **Severity is about trust, not crashes.** Anything that decides fights wrongly at normal ping (ghost hits, parries that don't count, infinites, exploits) is S1 or S2, even if it never errors. A cosmetic desync is S3 at most.
> - **Triage needs evidence.** Every report must carry build, latency and the server's combat log for the moment. The in-game report button attaches it ([[In-game Bug Reports with Combat Logs]]). A report without it goes to "needs repro" and is not argued about.
> - Every fixed combat bug becomes a test (a resolve-matrix row, a fuzzer invariant or a test card row) **before** it is closed ([[Automated Combat Tests]]).

Labels: **[LihFolk]** · **[Docs]** · **[Ours]** · **[Rule of thumb]**.

## 1. The classes

| Class | What the player says | What is actually true | Usual causes | First check |
|---|---|---|---|---|
| **Desync** | "He was nowhere near me" / "I was already behind him" | The victim's picture differs from the server's by more than the rewind covers | Interpolation buffer larger than the `INTERP` guess; rewind cap; client-applied knockback ignored or late; state written on the client | Compare the server log row (rewind amount, positions) with a victim-side clip ([[Reproducing Combat Desyncs]]) |
| **Ghost hit** (hit shown, nothing happened) | "My hit went through him" | Client predicted a hit; the server rejected it (range, i-frames, parry, stale target) | Predicted VFX not rolled back; server reach check stricter than the client hitbox; whiff counted as a hit on screen | Server reject reason in the log; is the reject counter climbing for this move? ([[Client Prediction of Combat Feedback]]) |
| **Phantom hit** (damage, no visible contact) | "I got hit by nothing" / "I got hit after I dodged" | Server applied a hit the victim never saw connect | Rewind favouring the attacker (cap too high); hit landing after the attacker was stunned (token not checked); feint allowed after the hit time | Log shows `rewind=`, attacker state at hit time, token ([[Server Validation and Lag Compensation]]) |
| **Double hit** | "That did twice the damage" | One hit applied twice, or two hit events for one marker | No per-swing dedupe set; marker and timer both firing; two hitbox queries from two scripts; retried remote treated as new; multi-part character hit once per limb | Two `hit` rows with the same `(attacker, seq, hitIndex)` in the log ([[Hitbox Design]]) |
| **Stuck state** | "I can't attack/move until I die" | A state with no deadline, or a deadline that never expires | `set` without a duration; boolean flag reset by `task.delay` that was cut short; state not cleared on death or respawn; token mismatch leaving `Recovery` forever | Read `CombatState`, `CombatStateUntil`, `StunUntil` attributes on the server ([[Combat State Machine]]) |
| **Stuck animation** | "My character is frozen in a pose" / "T-pose" | An `AnimationTrack` never stopped, or a higher-priority looped track blocks the rest | Track not stopped on interrupt; `Looped` left on; hit-stop set `AdjustSpeed(0)` and the restore was skipped by an error; tracks loaded per use and leaked | List playing tracks with `Animator:GetPlayingAnimationTracks()` on the owner ([[Hit-Stop and Impact Frames]]) |
| **Stuck camera** | "Camera stayed in the cutscene" / "I can't turn" | `CameraType` left `Scriptable`, `CameraSubject` points at a destroyed Humanoid, or a render-step binding never unbound | Ultimate or grab cinematic ended by an error or death; respawn during a cinematic | Check `Camera.CameraType` and `CameraSubject`; list `BindToRenderStep` names ([[Combat Camera]]) |
| **Infinite combo** | "He killed me from full without me moving" | Hitstun outlasts the gap to the next hit with no decay, cap or immunity | Missing hitstun decay or juggle cap; wall bounce or OTG repeatable; reset into a new combo with no immunity; status stun stacking past CC limits | Dummy `Mash` mode plus the route; check scaling counters in the readout ([[Combo Scaling Resets and Air Combos]]) |
| **Exploit** | "He hits from 30 studs" / "he never gets stunned" | A client is sending something the server trusts | Unvalidated remote fields, no rate limit, client-side stun or knockback ignored | Suspicion log and reject reasons ([[Anti-Exploit for Combat]], [[Detecting Clients That Ignore Knockback]]) |
| **Eaten input** | "I pressed parry and nothing happened" | The input never reached the server, or arrived in a state that refuses it | Buffer dropped it; state refused it (stun not visible to the client yet); UI `gameProcessedEvent` swallowed it on touch | Client input log vs server receive log ([[Input Buffering Cancels and Feints]]) |
| **Device-only** | "Only on phone" | Input mapping, layout or performance differs | Touch button overlap; gamepad held-block plus parry; low FPS drops buffered inputs | Reproduce on that device class first ([[Cross-Device Combat Input Architecture]]) |

"Ghost hit" is used both ways in communities. Keep two names in the tracker: **ghost** (shown, didn't count) and **phantom** (counted, wasn't shown). They have opposite fixes. **[Ours]**

## 2. Desync sub-kinds (from LihFolk)

LihFolk splits desyncs into four kinds. Naming the kind narrows the cause. **[LihFolk]**

| Kind | Combat example | Typical cause |
|---|---|---|
| Missing | Hit VFX never shows for onlookers | Unreliable hint dropped; instance streamed out |
| Stale | Stun bar stays full after the stun ended | Client wrote the attribute locally, so the server never resends it |
| Divergent | Cooldown "ready" on the client, rejected by the server | Client counts its own timer instead of reading a server end time |
| Out of order | Knockback plays before the hit reaction | Unreliable cosmetic arrives before the reliable outcome |

Most desyncs are stale, and most stale bugs are a client writing replicated state or a UI that read a value once. **[LihFolk, rule of thumb]**

## 3. Severity and priority

| Severity | Definition (combat) | Examples | Target |
|---|---|---|---|
| **S1 Critical** | Decides fights wrongly for everyone, or lets one player win without skill | Working exploit; infinite on a common route; parry never counts at ≤ 100 ms; stuck state needing a reset | Hotfix or kill switch the move today ([[Live Tuning and Balance Configs]]) |
| **S2 Major** | Decides some fights wrongly in normal conditions | Phantom hits at 100–150 ms; double hit on one move; trade result random; stuck camera after an ultimate | Next patch |
| **S3 Minor** | Wrong picture, right outcome | Missing VFX for onlookers; late hit sound; stun bar stale for a moment | Batch with polish |
| **S4 Trivial** | Only visible in contrived set-ups | Clip through a wall corner in a 3-person juggle | Backlog |

**Priority = severity × reach.** Reach is how often it happens: in every fight, in one kit, or only at more than 250 ms. A frequent S2 outranks a rare S1 that needs a 400 ms connection. Exception: exploits are always handled first, because their reach grows once the method spreads. **[Rule of thumb]**

## 4. Triage flow

1. **Check the evidence.** Build label, latency (client ping and the server's clamped ping), device, report code. No code and no repro steps → "needs repro"; ask the reporter to press the report button next time.
2. **Read the server log for the moment.** The ring buffer shows actions, hits, rejects, state changes and their server times ([[In-game Bug Reports with Combat Logs]]).
3. **Pick the class** from the table. If the server log shows the right outcome, it is a **client-picture** bug (desync, ghost, stuck animation or camera). If the server log shows the wrong outcome, it is a **rules** bug (phantom, double, stuck state, infinite, exploit).
4. **Reproduce** with the smallest set-up: a dummy first, then two clients with the Network Simulator ([[Reproducing Combat Desyncs]]). Reproduce → isolate → bisect (LihFolk's method): turn systems off one by one, then bisect builds.
5. **Cluster.** Group reports by build and category, and by the first rejected reason or first error line. A new build whose reports cluster on one move is a regression; roll back the data change or kill switch the move. **[LihFolk]**
6. **Write the test, then fix.** Add the failing case as a resolve row, a fuzzer invariant or a test card row. Fix. Re-run the change tier for that move ([[Combat QA Test Matrix]]).
7. **Close with the build number** that contains the fix, and tell reporters in the patch notes.

## 5. Fix patterns that remove whole classes

| Class | Structural fix |
|---|---|
| Stuck state | Every timed state is a server-time deadline; lazy expiry; a fuzzer asserts that every non-Idle, non-Blocking, non-Dead state has a deadline ([[Automated Combat Tests]]) |
| Phantom hit after stun | Pending hits carry the action token; `applyHit` drops them when the token has moved on |
| Double hit | Dedupe key `(attacker, actionSeq, hitIndex, victim)` in a per-swing set; one hit-query path |
| Stuck animation | One animation handler owns all tracks; tracks are loaded once per character; interrupt stops by priority; hit-stop restore runs in a `pcall`-safe finaliser |
| Stuck camera | Cinematics hold a "camera lease" with an expiry; death, respawn and the lease timer all restore the default camera |
| Infinite | Hitstun decay, juggle points, one bounce per combo, combo immunity after a reset, shared CC budget ([[Crowd Control Diminishing Returns]]) |
| Ghost hit | Client prediction rolls back on reject; the client hitbox is never bigger than the server's reach plus rewind |
| Exploit | Intents only; validate every field; rate limit; server owns timing ([[Anti-Exploit for Combat]]) |

## 6. Tracker fields

| Field | Values |
|---|---|
| Class | One of the eleven above |
| Severity / reach | S1–S4 / every fight · one kit · high ping only · one device |
| Build | Build label and `PlaceVersion` |
| Latency | 0 / 100 / 250 ms simulated, or the reported ping |
| Device | KBM · touch · gamepad |
| Move ids | From the log |
| Report codes | One or more |
| Repro | Steps as test card rows (S1–S14) |
| Test added | Link to the spec or card row |

## Common mistakes
- Calling every bad hit "lag" and closing it.
- One word ("ghost hit") for two opposite bugs.
- Judging severity by error count. Most combat bugs never throw.
- Fixing an infinite by lowering one move's damage instead of adding the missing decay or cap.
- Arguing from one clip with no server log.
- Closing bugs without a regression test, so the same infinite returns two patches later.
- Leaving a broken move live while a fix is written instead of using the kill switch.

## Checklist
- [ ] Tracker uses the eleven classes, with ghost and phantom kept separate.
- [ ] Severity by fairness impact; priority = severity × reach; exploits first.
- [ ] Triage reads the server log first and splits client-picture bugs from rules bugs.
- [ ] Reports clustered by build, category and first reject reason after every release.
- [ ] Each fix adds a test or card row before it closes.
- [ ] Kill switch used for S1 bugs on live servers.

## Sources
- LihFolk Vault V2: Debugging Client-Server Desync (missing / stale / divergent / out-of-order, client writes are sticky, state vs events); The Debugging Method - Reproduce Isolate Bisect; In-Game Bug Report Button with Automatic Context (triage by version and first error); Debugging Animation Problems
- Roblox docs: [Animator:GetPlayingAnimationTracks](https://create.roblox.com/docs/reference/engine/classes/Animator#GetPlayingAnimationTracks) · [Camera](https://create.roblox.com/docs/reference/engine/classes/Camera) · [RunService:BindToRenderStep](https://create.roblox.com/docs/reference/engine/classes/RunService#BindToRenderStep)
- Builds on [[Combat State Machine]], [[Block Parry and Posture]], [[Server Validation and Lag Compensation]], [[Combo Scaling Resets and Air Combos]]

Related: [[Combat QA Test Matrix]] · [[Reproducing Combat Desyncs]] · [[Ragdoll on R6]] · [[Combat Systems MOC]]

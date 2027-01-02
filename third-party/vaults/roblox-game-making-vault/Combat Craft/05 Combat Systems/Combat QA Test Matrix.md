---
tags: [combat, qa, testing, test-matrix, regression, playtest, frame-data, latency, mobile, gamepad]
source_confidence: medium-low (matrix and process are our design built on the vault's combat rules; Studio Network Simulator and StudioTestService facts from the Roblox docs, checked 2026-11-05; playtest session types from LihFolk; fighting-game QA practice from public training-mode tools, community frame-data methods and Riot's 2XKO playtest write-up, since no studio publishes its internal frame-data QA)
updated: 2026-11-05
---
# Combat QA Test Matrix

> [!tldr]
> - Every move gets **one row per situation** (hit, block, parry, dodge, whiff, trade, clash, interrupted by stun, during hit-stop, at a wall, airborne, on an NPC). Each row is played **at three latencies** (0, 100, 250 ms) and **on three inputs** (KBM, touch, gamepad). Don't run the full grid every time. Tier it: a **smoke** set (8 cells per move, every build), a **change** set (the full situation column for every move a patch touched), and the **full** grid before a season or a big systems change.
> - Each cell has an **expected result written before testing**, taken from the move sheet and the resolve order (i-frames → parry → block → armor → hit; [[Block Parry and Posture]]). A tester ticks pass or fail. They don't judge whether it "felt right" in this pass; feel has its own loop ([[Feel Refinement Process]]).
> - **Automate the left half of the grid, play the right half.** Pure rules (resolve order, trades, frame advantage, stuck states) are unit tests and a fuzzer ([[Automated Combat Tests]]). Latency, ownership, animation, camera and device cells need humans or multi-client runs.
> - **Balance changes are regressions until proven otherwise.** Diff the move data snapshot, list every move whose numbers changed, and re-run the change set plus the true-combo and on-block checks on the training dummies ([[Training Dummies for Combat Testing]]).
> - Fighting-game practice to copy: frame data is **measured in the build, not trusted from the sheet**; values changed by a patch are flagged until re-measured; invited strong players get multi-day "break it" sessions that find infinites before launch.

Revised 2026-11-05: the example card now says Gale Step is **not feintable**, matching [[Move Sheet Template]] ([[Kit Showcase]] #6).

Revised 2026-11-05: the example Gale Step card now copies the sheet in [[Move Sheet Template]] (on hit +0.50, on block −0.35, hitstun 0.75; it said +0.18 / −0.05 / 0.45, which would have made the move safe on block).

Labels: **[Docs]** Roblox creator docs · **[LihFolk]** · **[Ours]** · **[Public]** published tools and write-ups · **[Unverified]**.

## 1. Situations per move (the rows)

| # | Situation | Set-up | Expected (fill per move from the sheet) | Common failure |
|---|---|---|---|---|
| S1 | **Hit** | Dummy `Idle`, front, in range | Damage after scaling, hitstun, knockback distance, hit-stop on both screens | Damage applied twice; knockback missing on the victim's screen |
| S2 | **Block** | Dummy `Block` | Blockstun, chip, posture added, on-block advantage as on the sheet | Block from behind succeeds; posture not added on the last hit of a multi-hit |
| S3 | **Parry** | Dummy `Parry`, plus a human parrying on a second client | Attacker staggered, defender's parry cooldown reset, no damage | Parry window measured from the client press, not server receive ([[Ping and Parry Fairness]]) |
| S4 | **Dodge** | Dummy `Dodge`; meaty timing | No effect inside i-frames; hit lands after them | Hit lands through i-frames at 250 ms; roll-catch gap missing ([[Dodge Dash and I-frames]]) |
| S5 | **Whiff** | Out of range or behind a wall | Whiff recovery, whiff penalty, no hit VFX | Hit VFX or sound plays on a whiff (predicted feedback not rolled back; [[Client Prediction of Combat Feedback]]) |
| S6 | **Trade** | Two clients, both M1 at the same moment | Your trade rule ([[Input Buffering Cancels and Feints]]): both hit, or priority wins | Result depends on which remote arrived first, so it varies run to run |
| S7 | **Clash** | Two heavies or two clash-tagged moves inside the clash window | Clash animation for both; nobody takes damage | One player sees a clash, the other takes a hit |
| S8 | **Interrupted by stun** | Attacker hit during Startup; again during Active | Pending hit cancelled (action token); no damage after the interrupt | "Ghost hit": the move's hit lands after the attacker was stunned |
| S9 | **During hit-stop** | Input during the attacker's own hit-stop; victim tries to act during it | Buffered input comes out after the stop; the stop doesn't extend server timers unless designed to | Hit-stop on the client delays the client's next input, but the server timer runs on, so the combo drops at ping ([[Hit-Stop and Impact Frames]]) |
| S10 | **At wall** | Victim against the training-room wall | Wall bounce or splat once per combo; no clipping through | Victim pushed through the wall; wall loop becomes an infinite ([[Throw Feel and Wall Impacts]]) |
| S11 | **Airborne** | Victim launched; attacker airborne | Juggle points, gravity scale, drop at the cap ([[Launchers and Air Combo System]]) | Air hitbox works on the dummy, misses on a player trailing by ping |
| S12 | **On NPC** | Mob or boss instead of a player | Same outcomes through the same pipeline ([[One Combat Path for Players and NPCs]]) | NPC ignores knockback, or ownership flips after a ragdoll ([[NPC Knockback Juggles and Ragdoll]]) |
| S13 | **Death and knock mid-move** | Attacker or victim dies during Startup or Active | Move cancelled; no hit from a dead attacker; no carry or grip of a player who left | Dead character keeps parrying; hit lands on a respawned character |
| S14 | **Respawn and rejoin** | Use the move, die, respawn, use again; leave and rejoin | Same result as the first time | Connections on the old character; cooldown lost or doubled |

Add rows per kit as needed: grabs (tech window, throw immunity; [[Grab Escapes Techs and Edge Cases]]), OTG ([[Ground Slams Bounces and OTG]]), team fights (friendly fire, CC budget; [[Crowd Control Diminishing Returns]]).

## 2. The columns: latency and device

| Column | How | Why |
|---|---|---|
| **0 ms** | Server & Clients, Network Simulator custom, all values 0 | Logic correctness. Note that the default "Ideal Fiber" preset still adds 8 ms each way **[Docs]** |
| **100 ms** | Custom: 50 ms inbound and 50 ms outbound, jitter 5 ms | Typical player. Ping is round trip, so the two directions add **[Docs]** |
| **250 ms** | Custom: 125 + 125 ms, jitter 20 ms; or the "Bad Connection (3G)" preset (150/180 ms, 70/90 ms jitter, 0.5% loss) **[Docs]** | Worst supported player; rewind cap and parry grace are tested here |
| **KBM** | PC | Reference |
| **Touch** | A real mid phone, plus Device Simulator for layout only | Button reach, soft lock-on, hold-to-repeat M1 ([[Mobile Combat Button Layout]]) |
| **Gamepad** | Controller on PC (or the Controller Emulator for layout) | Mapping, held block plus parry press, dash direction ([[Gamepad Combat Mapping]]) |

Network Simulator facts **[Docs, Beta]**: enable File → Beta Features → *New Device Simulator*, restart, turn on Device Simulator from the Test menu, then use the **Network** pill above the viewport. Inbound and outbound each have latency and jitter (0–1000 ms) and packet loss (0–0.50 %, meaning half of one percent). Presets only stage; press **Apply**. Applied values reset after a full Studio restart. The values map to `NetworkSettings.InboundNetworkMinDelayMs`, `InboundNetworkJitterMs`, `InboundNetworkLossPercent` and the `Outbound…` equivalents (Plugin security), and they add to real conditions in Team Test. Details and the legacy `IncomingReplicationLag` setting are in [[Reproducing Combat Desyncs]].

Device inputs don't change server outcomes, so the device column only needs the **smoke** situations (S1, S2, S3, S4, S6) plus anything with aim or direction. The latency column needs every row.

## 3. Tiers: what runs when

| Tier | Cells | When | Who |
|---|---|---|---|
| **Automated** | Resolve matrix, trades, frame checks, fuzzer, move-data validator | Every push | CI under Lune ([[Automated Combat Tests]]) |
| **Smoke** | S1–S5, S8 at 0 and 250 ms, on KBM; S1 and S3 on touch and gamepad | Every build that reaches testers | 1 tester, 2 clients, about 2 min per kit |
| **Change** | All 14 rows × 3 latencies, for every move the patch changed and every move that cancels into or out of it | Every balance patch | 2 testers |
| **Full** | Everything × every device | Before a season, a systems refactor (state machine, hit pipeline, rewind) or an engine change that touches characters | Playtest group |

A kit of 8 moves has 8 × 14 × 3 = 336 latency cells. With the smoke set at 8 cells per move, about 64 cells per kit per build is realistic for one tester. **[Ours]**

## 4. Test card format (one per move)

```
Move: sable_gale_step   Build: 0.42.3   Tester: A   Date: 2026-11-05
Sheet: startup 0.30 s, on-hit +0.50 s, on-block −0.35 s, hitstun 0.75 s, Not feintable (0.30 s startup is under the 0.35 s feint floor), cancels into sable_cyclone
| Row | 0 ms | 100 ms | 250 ms | Notes / report code |
| S1 Hit          | P | P | P |            |
| S2 Block        | P | P | F | adv −0.12 measured at 250 → BR-7F3A |
| S3 Parry        | P | P | P |            |
| S8 Stun-interrupt | P | F | F | hit landed after stun → BR-91C2 |
```

- "Measured" values come from the dummy readout (server-computed), not from eyeballing. Compare to the nearest 0.05 s, because 1 frame at 60 fps (16.7 ms) is below network jitter ([[Training Dummies for Combat Testing]]).
- Every F gets a **report code** from the in-game report button, so the server's combat log is attached ([[In-game Bug Reports with Combat Logs]]).
- Cards live next to the move sheet ([[Move Sheet Template]]), one per build.

## 5. Regression testing after balance changes

1. **Diff the data.** The exporter writes a JSON snapshot per build ([[Spreadsheet to Luau Move Data Pipeline]]). Diff it against the last released snapshot. Every changed field is listed, with buff and nerf labels.
2. **Expand the blast radius.** Add every move that cancels into or out of a changed move, every combo route that uses it ([[Move Sheet Template]] routes), and every move sharing a changed global (hitstun decay, gravity scale, parry window).
3. **Run the automated gates.** The validator, the true-combo rule (hitstun minus gap ≥ 0.1 s for every listed route), the on-block rule for Starters, the power budget within ±15 % ([[Power Budget and Kit Balancing]]). Gates fail the build; targets only warn.
4. **Run the change tier** on the expanded list at 0/100/250 ms.
5. **Re-measure frame data** on the dummies for changed moves and update the published sheet. Mark any value not yet re-measured as "pending" (community frame-data sheets do the same: unverified values and patch-changed values get their own colour) **[Public]**.
6. **Live-tuned changes count too.** An experience-config override goes through the same validator and the same change tier before the flag flips ([[Live Tuning and Balance Configs]]).
7. **Watch after release.** Pick and win rates per move and archetype for a week ([[Build Meta Management and Telemetry]]), plus report counts by category per build.

## 6. Playtest sessions

Pick **one goal per session** (LihFolk: verification, exploratory, experience). Mixing goals finds little. **[LihFolk]**

| Session | Combat version | Length | Output |
|---|---|---|---|
| **Verification** | Run the change-tier cards with 2–4 developers, Network Simulator on | 30–45 min | Pass or fail per cell |
| **Break-it** | Strong PvP players get a kit for a day and one brief: find infinites, unblockables, unreactables and stuck states | 2–4 h, ideally on more than one day | Report codes with routes written as move ids |
| **Experience** | New players, observed silently; no hints | 20–40 min | Where they get confused, which moves they never use |
| **Load** | 20+ people on real phones (the 45-minute script) | 45 min | [[Combat Load Testing Plan]] |

Rules **[Ours, LihFolk]**:
- Show the **build label** on screen in test builds. Testers get a **mark key** that logs a short code with server time, so you can find the moment in the server log later.
- Rehearse in Studio first (Server & Clients up to 8 clients, Network Simulator, Device Simulator). Live testers' time is for what Studio can't do: real phones, real networks, real people.
- Test place with its own data stores. Testers set level and kit through a gated cheat panel, never through the live save.
- Riot's 2XKO write-up describes the same pattern **[Public]**: invited experienced players spent several days pushing the game to its limits and found easy infinites and unclear tag interactions early. An internal mock tournament then checked build stability and showed which spectating features were missing. A tournament-style session is a cheap way to test KO flow, spectating and rematch for our ranked mode.

## 7. How fighting-game studios QA frame data (what can be copied)

No fighting-game studio publishes its internal frame-data QA process; the points below come from public tools and community methods. **[Public, inferred]**

- **Training modes measure frame data in the build.** Current fighters show frame advantage live in practice mode (SF6's frame meter, Tekken 8's frame data display). The number comes from the running game, not from a design sheet. Our version is the server-computed dummy readout.
- **Input playback for exact timing.** Community testers use input-playback tools (for example Eddienput on Virtua Fighter) to repeat a sequence frame-perfectly. Our version is the dummy's `Record / Replay` mode plus scripted `tryStartMove` calls in a test place.
- **Patch-changed values are flagged until re-measured**, so nobody quotes stale data.
- **Spreadsheet maths finds damage problems; infinites need people.** Combo damage can be checked by computing every listed route against every character. Many infinites, though, come from interactions (walls, tags, resets) that only exploratory play finds. That is why break-it sessions exist.
- **What doesn't transfer:** a fixed 60 Hz simulation with frame-exact determinism. Roblox combat runs on server timestamps with network jitter, so we compare in seconds with a 0.05 s tolerance and test each move at three latencies instead of chasing single frames ([[Network Feel and Latency Budgets]]).

## Common mistakes
- Testing only at 0 ms in Studio, where every parry and air combo works.
- Using the "Ideal Fiber" preset as "no lag". It adds 8 ms each way; set every value to 0 for a true baseline.
- Writing the expected result after seeing the outcome.
- Only re-testing the move that changed, not the moves and routes that link to it.
- Device tests in the Device Simulator only (it runs on your PC's hardware and input).
- Balancing against dummies and never running S6/S7 (trade, clash) with two humans.
- Fails logged as "parry felt off" with no build, latency, row or report code.
- Break-it sessions with no brief, so testers just play normally.

## Checklist
- [ ] 14-row card per move, expected values filled from the sheet before testing.
- [ ] Network Simulator custom profiles saved for 0, 100 and 250 ms.
- [ ] Smoke tier on every tester build; change tier on every balance patch; full grid before seasons and systems changes.
- [ ] Balance regression: snapshot diff → blast radius → automated gates → change tier → frame data re-measured.
- [ ] Every failed cell carries a report code from the in-game button.
- [ ] One goal per playtest; build label and mark key in test builds.
- [ ] Break-it session with strong players before each new kit ships.

## Sources
- Roblox docs (checked 2026-11-05): [Network Simulator](https://create.roblox.com/docs/studio/network-simulator) (location, presets, ranges, `NetworkSettings` mapping, Beta) · [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes) (Server & Clients up to 8, Device Simulator, Controller Emulator) · [StudioTestService](https://create.roblox.com/docs/reference/engine/classes/StudioTestService) · [NetworkSettings](https://create.roblox.com/docs/reference/engine/classes/NetworkSettings)
- Riot Games: [The Playtests that Changed 2XKO](https://2xko.riotgames.com/en-us/news/announcements/the-playtests-that-changed-2xko) (invited break-it tests, internal mock tournament)
- Community frame-data practice: [Virtua Fighter forum: Testing frame data](https://mail.virtuafighter.com/threads/testing-frame-data.22324) (input playback) · [Dustloop: Using Frame Data](https://dustloop.com/w/Using_Frame_Data) · [Prima Games: Tekken 8 frame data in practice mode](https://primagames.com/?p=325528)
- LihFolk Vault V2: Multi-Client and Device Playtesting Protocols (session types, build label, mark command, device matrix); Genre QA Passes - Test Checklists per Game Type; Automated Testing with TestEZ and Jest-Lua

Related: [[Combat Bug Taxonomy and Triage]] · [[Reproducing Combat Desyncs]] · [[Combat State Machine]] · [[Cross-Device Combat Input Architecture]] · [[Combat Systems MOC]]

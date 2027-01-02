---
tags: [combat, grab, throw-tech, escape, edge-cases, anti-exploit, design]
source_confidence: medium (fighting-game numbers from community wikis and guides; Roblox numbers are rule of thumb and need latency testing)
updated: 2026-11-05
---
# Grab Escapes Techs and Edge Cases

> [!tldr]
> - Grabs exist to **beat block**. That is the strike/throw mix-up at the core of fighting games. In return, every grab needs counterplay: **a long whiff recovery, a tech window or escape, throw immunity after stun, and post-grab immunity**.
> - **Normal grab:** fast (0.18–0.25 s startup; never under the 0.18 s / 11 f hit-frame floor), short range, low reward, **techable**. **Command grab:** slower or telegraphed (0.35–0.6 s; one meant to be **read on sight needs ≥ 0.46 s**, the 150 ms reaction floor in [[Ping and Parry Fairness]]; faster ones are mix-up tools), more reward, **untechable**, beaten by spacing, jumps, dodges and grab-invulnerable moves.
> - On Roblox a fighting-game tech window (7–16 frames, about 0.12–0.27 s) is **smaller than the latency**. Start the window when the **server attaches**, make it **0.3–0.45 s**, and accept the tech input against server receive time. That is the same defender-favoured rule as parry ([[Server Validation and Lag Compensation]]).
> - **Throw-on-stun:** most fighters make you unthrowable during hitstun and blockstun and for a few frames after. Without it, grab after a blocked string ("tick throw") is an unescapable loop. Use `GrabImmuneUntil = StunUntil + 0.1–0.15 s`.
> - Edge cases (death, interrupt, leaving, double grab, walls, ledges, carries into hazards) all end in the session's single guarded `release()` ([[Grab System Architecture]]).

Revised 2026-11-05: command grabs meant to be read on sight need ≥ 0.46 s startup (the 150 ms reaction floor); below that they are mix-up tools, not reactable ([[Kit Showcase]] #8, second half).
Revised 2026-11-05: normal grab startup is 0.18–0.25 s (was 0.15–0.25 s): nothing may hit before the 0.18 s floor the validator enforces ([[Kit Showcase]] #8).

Canonical name: `TechRequest` and escape presses are `Intent` verbs Tech and Escape; see [[Combat Network Protocol]].

## Normal vs command grabs

| | Normal grab | Command grab |
|---|---|---|
| Fighting-game form | Universal, two-button, short range | Special move (often a 360 input), character-specific |
| Startup | Fast (Killer Instinct: 5 frames, as fast as its fastest normal); ours ≥ 0.18 s | Slower or with a visible tell |
| Tech | Yes, in a short window | Usually no (KOF and Garou command throws are untechable; Killer Instinct's too) |
| Answers | Tech, step out, jump, backdash, crouch where relevant | Spacing, jump, backdash, throw-invulnerable moves, hitting the startup |
| Whiff | Long recovery (KI calls it very long) | Long recovery with a whiff animation |
| Reward | Small damage, position, knockdown | Big damage, wall carry, cinematic |
| On Roblox | M1-range grab, techable, ends in a short throw | Ability on cooldown, armored or not, cinematic paired clip |

Sources disagree on whether "command grab" means "untechable" in general: KOF and KI say yes, other games let you tech some. Decide per move and show it (glyph or colour, see [[Grabs in TSB JJS and Deepwoken]]).

### Why one-button throws felt cheap
A retrospective on Street Fighter 2 makes the design point: when a throw has **no whiff animation** (a missed throw comes out as a normal), the defender can't bait and punish it. Add **no throw immunity after blockstun** and grabbing the moment the victim leaves blockstun becomes nearly inescapable. Later games fixed this with two-button throws that whiff, tech windows, pre-jump throw immunity and invulnerable reversals. Every fix maps to a Roblox rule below.

## Throw tech on Roblox

| Rule | Fighting-game value | Roblox rule of thumb |
|---|---|---|
| Tech window | KI 7 frames after connect; KOF XIII 10–16; Garou about 9; Guilty Gear varies per character | **0.3–0.45 s** from server attach, judged at server receive time |
| Tech input | Same buttons as the throw | Same key as your grab, or block + M1. Pressing early shouldn't lock you out; use a short 2–3 press cooldown instead of a whiff penalty |
| Result | Both pushed apart to neutral | Both pushed 4–6 studs apart, small spark and sound, neither gets advantage (or the defender gets +0.1 s) |
| Option selects | Crouch tech (SF4) covers throws and pokes at once | Avoid inputs that both tech and attack. They make grabs useless |

Server flow inside the session: the attach sets `TechUntil = now + window`. The victim's `TechRequest` is accepted if `now <= TechUntil` (server time), the session exists, and it is not a command grab. On a tech: `release(s, "tech", false)`, then push both apart from the server-decided vector (each owner applies its own push).

> [!note] The paired clip must allow the tech
> If the hold animation has the attacker already lifting the victim by 0.2 s, a tech at 0.35 s looks wrong. Author a **pre-hold** section (the first 0.3–0.45 s: clinch, no lift) in the paired clip, and author a **tech break** pair (both stagger back). See [[Paired Grab Animations]].

## Escapes for long holds

Holds longer than about 1.5 s (carries, chokes, beatdowns) need an escape that isn't a single timing:
- **Mash meter:** the victim's client sends escape presses. The server accepts at most about 12–15 per second (from the LihFolk grab note), adds progress per accepted press, decays progress while idle, and frees the victim at a threshold scaled by the move. Autoclickers then reach the cap but can't beat it.
- **Directional QTE:** the server picks a direction, the client shows it, and a correct input within the window counts. Harder for macros.
- **Team break:** damaging the grabber over a stagger threshold, or a dedicated "save" action, releases the victim ([[Carry Grip and Execute]]).
- **Burst:** the victim's evasive / ragdoll-cancel works during a hold (TSB's evasive is the genre example). Cost it on a long cooldown.

## Throw immunity rules

| Rule | Value (rule of thumb) | Why |
|---|---|---|
| Unthrowable during hitstun and blockstun | `GrabImmuneUntil >= StunUntil` | Fighting games mostly forbid throwing a stunned victim (KI: throws can't hit someone in hitstun, with exceptions) |
| Throw immunity after stun | +0.1 to 0.15 s (fighters use about 4–7 frames) | Stops tick throws |
| Post-grab immunity | 1–3 s | Stops chain grabs and gank grab loops |
| Get-up immunity | Same as get-up i-frames | Stops grab on wake-up loops |
| Jump startup / airborne | Ground grabs whiff on airborne targets (unless an anti-air grab) | Keeps jump as an answer |
| Dodge i-frames | Grabs respect `IFrameUntil` | Dodge is the universal answer to command grabs |
| Blocking | Grabs ignore block | That's their job |
| Parry | Normal grabs ignore parry. Decide whether a parry beats a command grab | Deepwoken-style games may want "grab beats parry spam" |

## Edge cases

| Case | Resolution |
|---|---|
| **Victim dies mid-grab** | `Humanoid.Died` → `release(s, "died", false)`. Then the death ragdoll ([[Ragdoll on R6]]). In a Deepwoken-like game, death should go to **Knocked**, not to dead ([[Carry Grip and Execute]]) |
| **Attacker dies** | Same handler; release the victim at its body position with a short stagger, no launch |
| **Attacker interrupted** (third-party hit, stun) | Action token changes → release with reason `interrupted`, give the victim 0.5 s of grab immunity. Decide per move whether grabs have armor during the hold. TSB guides describe some grabs as armored and the grabber as usually invulnerable |
| **Victim takes third-party damage** | Default: allowed, scaled (combo scaling applies). Optional: the grabber gets kill credit protection |
| **Either player leaves** | `AncestryChanged(parent = nil)` on either character → release. If the victim left, skip ownership. If the attacker left, fully restore the victim |
| **Character reset during the hold** | Same as death |
| **Both grab at once** | The server processes remotes in order. Each grab checks the victim isn't already in a session. **Clash rule:** if the victim is in its own grab startup and both startups began within about 0.1 s of server time, resolve as a **tech** (both pushed apart). Otherwise the earlier confirm wins and the later one is cancelled by the action token |
| **Grab vs strike** | A strike's active frames beat a grab in startup (counter-hit). A grab beats block. A dodge beats both |
| **Grab near a wall** | Before attaching, test the victim's authored position with `GetPartBoundsInBox` (or a `Blockcast` from the attacker to it). If blocked: rotate the pair along the wall, slide the attacker back, use a compact variant, or downgrade to a short throw. Never attach a victim inside geometry |
| **Grab near a ledge or kill brick** | Placement check also raycasts down. Release outside the map → place on the last safe ground and count it as a normal kill (or no kill credit for void drops: designer's choice) |
| **Throw into a wall** | Predict the throw path at release on the server ([[Throw Feel and Wall Impacts]]) |
| **Grabbed while ragdolled / knocked** | Only specific moves (OTG grabs, carries, executions) can target `Knocked`. Normal grabs skip ragdolled targets |
| **Victim in a seat, a cutscene or a safe zone** | Refuse the grab |
| **Tools** | Unequip on both before welding (DevForum: tool equip during a two-character weld teleports both) |
| **Streaming** | Grabs are close range, so both characters are streamed in. Clients that see only one of them (far spectators) must ignore start hints for missing models |
| **Timeout** | Hard cap (4 s for grabs, 8–20 s for carries), then `release(s, "timeout", false)` |

## Anti-exploit
- The request carries a **move id only**. The server finds the victim at server positions. Optional: accept a target hint from the client, then validate reach, cone and line of sight with rewind ([[Server Validation and Lag Compensation]]).
- Rate-limit grab, tech and escape remotes separately. Escape presses are capped per second on the server.
- The owning attacker can move both bodies while welded. The movement validator must expect "victim moved by attacker" but still cap the **attacker's** speed. At release, sanitise the victim's position (inside walls, out of bounds, too far from the grab point).
- An exploiting victim can ignore `PlatformStand` or the per-frame CFrame on its own client. Damage and release don't depend on the victim's position, so ignoring it buys only a visual desync. Flag victims whose root drifts more than a few studs from the expected point during holds.
- Never let a client set `GrabbedBy`, `Grabbing`, `TechUntil` or immunity attributes. The server reads its own copies ([[Combat State Machine]]).
- Log every release reason. A spike of `tech` from one account at exactly the window start suggests a macro.

## Common mistakes
- No throw immunity after blockstun: grab-after-block loops.
- Tech windows copied from fighting-game frame data. At 150 ms ping nobody can tech.
- Command grabs with a short whiff recovery. Nobody is punished for fishing.
- Clash cases decided by remote arrival order alone. The player with lower ping always wins the double grab.
- Edge-case handlers that each restore part of the victim instead of calling the one `release()`.
- Attaching the victim inside a wall, then relying on physics to push it out (it flings).

## Checklist
- [ ] Each grab marked Normal (techable) or Command (untechable) in data, and shown to players.
- [ ] Tech window from server attach, judged at server receive time, 0.3–0.45 s.
- [ ] `GrabImmuneUntil` after stun, after a grab, after get-up; grabs respect i-frames.
- [ ] Whiff recovery long enough to punish (0.5–0.8 s normal, 0.8–1.2 s command).
- [ ] Mash or QTE escape for long holds, server-capped presses.
- [ ] Clash rule for simultaneous grabs.
- [ ] Placement check (walls, ledges, hazards) before attach; position sanitised at release.
- [ ] Every edge case routes to the guarded `release()`.

## Sources
- [Infil: Killer Instinct guide, The Basics (throws)](https://ki.infil.net/basics3.html)
- [Dreamcancel: The King of Details #2, Throws](https://dreamcancel.com/?p=1905)
- [SRK wiki: KOF XIII throws and throw teching](https://srk.shib.live/w/The_King_of_Fighters_XIII/Systems/Attacking:_Throws_Throwteching)
- [SRK wiki: Garou offense](https://srk.shib.live/w/Garou:_Mark_of_the_Wolves/Offense)
- [Dustloop: GGML mechanics](https://dustloop.com/w/GGML/Mechanics)
- [Fantasy Strike glossary (command throws can be jumped)](https://wiki.gbl.gg/w/Fantasy_Strike/Glossary)
- [YouTube: The Core of Fighting Games: How Do You Deal With Throws?](https://www.youtube.com/watch?v=0n6jeDL8wCA) (strike/throw as the core mix-up; the throw system shapes offense)
- [YouTube: Why Throws were "Cheap"](https://www.youtube.com/watch?v=JsYv1a7MNJs) (SF2: no whiff, no post-stun immunity, tick throws, reversals)
- [DevForum: Smooth weld between 2 characters (tool equip bug)](https://devforum.roblox.com/t/smooth-weld-between-2-characters/2692221)
- LihFolk Vault V2: Grabs, Carries and Throws - Moving Players Safely (escape rate cap, immunity, griefing)

Related: [[Grab System Architecture]] · [[Block Parry and Posture]] · [[Dodge Dash and I-frames]] · [[Input Buffering Cancels and Feints]] · [[Anti-Exploit for Combat]] · [[Combat Systems MOC]]

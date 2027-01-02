---
tags: [combat, offense, theory, frame-advantage, pressure, mixup, yomi, conditioning, fighting-games, deepwoken, tsb, jjs, design]
source_confidence: medium (fighting-game definitions paraphrased from Infil's glossary JSON and Sirlin's Playing to Win; Deepwoken, JJS and For Honor rules from their wikis via MediaWiki API, 2026-11-05; TSB rules from guides, low; payoff matrix values are rule of thumb, equilibria computed in Python by fictitious play)
updated: 2026-11-05
---
# Offense Theory for 3D Melee

> [!tldr]
> - Fighting-game offence rests on one idea: **whose turn it is** depends on frame advantage. If you're plus you attack. If you're minus you defend, or you gamble on stealing the turn (*abare*). Everything else (pressure, frame traps, tick throws, oki, meaties, shimmies) is a way to keep the turn or make the defender guess.
> - In a 3D Roblox melee game, **crouch-block high/low is replaced by answer-type mix-ups**: block vs parry vs dodge vs jump, front vs back (block arcs: Deepwoken front-only, JJS 170°), strike vs grab/guard-break, and timing (feint, delay, rhythm-breaking crits).
> - **The parry is our invincible reversal.** It has no startup, so it beats any honest string. Its whiff cost (1.0 s cooldown) is what lets feints, delays and grabs exist ([[Block Parry and Posture]], [[Anti-Spam and Whiff Penalties]]).
> - **Latency moves options from "reaction" to "read".** Below about 0.40–0.46 s of startup (100–150 ms ping), nothing is reactable, so short gaps become pure guesses. That is more yomi, but also more coin flips. Keep a few honest, reactable tells (crits, grabs and skills of 0.5 s or more) at the decisive moments ([[Frame Advantage and Pressure in Roblox Combat]]).
> - Computed payoff matrices (section 4): **when the attacker is even or minus, attacking loses about 2.5% HP per exchange on average**, so resetting is right. When plus, it gains about 0.8%. **Free feints raise the attacker's edge by about 70%.** **A grab used only 2–3% of the time cuts the defender's block rate from 75% to about 40%.**

Revised 2026-11-05: reaction floor changed from 0.45–0.55 s to 0.40–0.46 s at 100–150 ms and the checklist from ≥ 0.55 s to ≥ 0.46 s at 150 ms, matching the receive-time formula (no a/2 term) in [[Ping and Parry Fairness]].

Companion notes: [[Frame Advantage and Pressure in Roblox Combat]] (maths), [[Spacing Footsies and Whiff Punishing]] (neutral), [[Wake-up Pressure and Okizeme]] (knockdowns). Builds on [[Feint and Mix-up Design Across Games]] and [[Move Roles and Counterplay]].

Labels: **[Glossary]** Infil's Fighting Game Glossary · **[Sirlin]** Playing to Win / yomi writing · **[Wiki]** Deepwoken, JJS or For Honor wiki · **[Guide]** community guide · **[Computed]** · **[Rule of thumb]**.

## 1. Concept → 3D Roblox translation

| Concept | Fighting-game meaning (paraphrased) | 3D Roblox translation | Deepwoken | TSB | JJS |
|---|---|---|---|---|---|
| **Frame advantage / turn** | Whoever recovers first after a hit or block can act first; being plus means you "should" attack and the opponent "should" respect it [Glossary] | `advantage = stun − (remaining active + recovery)` in seconds, judged on the **server clock**. Plus by less than about 0.05 s is noise (jitter) | A blocker acts slightly before the attacker, so M1s are minus on block; a parry interrupts the attacker outright [Wiki] | Not published | A blocked M1 has **double endlag**, so it's clearly minus; a landed M1 stuns about 0.75 s [Wiki] |
| **Pressure** | Repeated close attacks using block strings and safe moves, varied in timing so the defender stays scared [Glossary] | Blocked M1 strings that build **posture**, plus the threat of feint, grab and delay | Posture damage on block toward a guard break; feints and crits break rhythm [Wiki] | Holding block too long invites a break (guide, unverified count) | Blocking is safe vs M1s but loses to downslams, grabs and side hits [Wiki] |
| **Block string** | Several plus or cancelable attacks that keep a blocker from acting [Glossary] | M1 chain on block. Gap = `minGap + nextHitTime − (hitTime + blockstun)` ([[Frame Advantage and Pressure in Roblox Combat]]) | M1 string; parry is allowed between hits on rhythm, but parrying right after being hit gives **shaky block** [Wiki] | M1 x4 with shove ender | 4-hit chain, then 2 s downtime [Wiki] |
| **Frame trap** | Two attacks with a gap shorter than the defender's fastest attack, so pressing gets counter-hit [Glossary] | Gap below the defender's fastest startup **minus about 0.06 s** of jitter margin; reward with a counter-hit bonus | Delayed M1s and crits vs mashers | Not published | Not published |
| **Tick throw** | Make them block a fast close normal, then throw at once [Glossary] | Blocked M1 → grab or guard-break crit, landing just after `GrabImmuneUntil` ([[Grab Escapes Techs and Edge Cases]]) | Guard-break crits after a blocked string (mid-fight grabs are rare; the grip is the death gate) | Grab skills after block (guides: grabs can't be escaped once active) | Guides warn that blocking leaves you open to grab moves ([[Grabs in TSB JJS and Deepwoken]]) |
| **Shimmy** | Walk in as if to throw, walk out, punish the whiffed tech [Glossary] | Step or back-dash out of grab range (3–4 studs) after a blocked string; punish a mashed M1 or grab | Back-step after M1 to bait a panic parry or roll | Back dash | Back dash |
| **Okizeme / meaty** | Offence on a rising opponent; a meaty hits on the first frame they can act, or late in its own active window for extra advantage [Glossary] | Strike timed to the **end of get-up i-frames**, on server time ([[Wake-up Pressure and Okizeme]]) | Knockdown status from some crits and mantras; Vent clears it; knocked (0 HP) has no wake-up [Wiki] | Community tech: dash on the exact rise frame (unverified) | About **0.5 s melee-stun immunity** after rising; a wake-up uppercut or neutral M1 **refunds 20% of the victim's evasive bar** [Wiki] |
| **Footsies / whiff punish** | Fight for the range you like; hit the recovery of a missed attack [Glossary] | Reach tiers + walk and dash speed; extended hurtboxes; recovery long enough to punish ([[Spacing Footsies and Whiff Punishing]]) | Running attack: more range, stops in place, more endlag. Airswing: a deliberate whiff to bait a parry [Wiki] | Hook dash; counter dash (dash into a dash to end up behind) [Guide] | Endlag exists to give punish windows; M1 box 8×8×8 studs [Wiki] |
| **Reversal** | An attack on the first possible frame after stun or knockdown, usually invincible [Glossary] | **Parry** (0 startup), counter skills, evasive / ragdoll cancel, Vent | Parry; Vent (40 Tempo, fails if parried or blocked) [Wiki] | Counter skills (Death Counter etc.); evasive on cooldown | Counters with a melee/bullet/explosion table; ragdoll cancel with about 1 s of i-frames [Wiki] |
| **Bait / respect** | Make them do a move, then punish it; or back off because you expect their reversal [Glossary] | Hold block or wait against a counter stance or parry; a grab beats counter stances ([[Move Roles and Counterplay]]) | Airswing or feint to bait parry, then hit during the cooldown | Baiting the counter or evasive before committing to a combo (guides) | Waiting out counter windows |
| **Conditioning** | Act one way for a long time so a later deviation catches the habit [Glossary, Sirlin] | Repeat a string ender or rhythm, then swap the last hit for a feint, delay or grab | The wiki advises feinting with no pattern; players who learn your feints swing into them [Wiki] | Ender variants (shove, uppercut, slam) | Ender variants by vertical motion [Wiki] |
| **Option select** | One input that gives different results depending on what happened [Glossary] | Avoid defender OS that beat everything (e.g. a tech input that also attacks); allow attacker OS that stay punishable | Deepwoken: miss a parry and keep holding F, and you block (parry→block OS) [Wiki] | — | — |

## 2. "High/low" in 3D: what the defender must guess

2D games force the guess with block direction. Our R6 characters have no crouch block, so the guess has to come from **which defensive verb** is right. Each axis needs a tell, a fast option and a slow option.

| Mix-up axis | Option A (beaten by…) | Option B (beaten by…) | Reactable at 150 ms? | Tell |
|---|---|---|---|---|
| **Strike / grab** | M1 or crit (block, parry) | Grab or guard-break (roll, jump, mash) | No for grabs under 0.5 s startup | Grab glyph / purple ring ([[Move Roles and Counterplay]]) |
| **Real / feint** | Real hit (parry, block) | Feint into follow-up (hold block, wait) | No: feints lock out 0.25 s before the hit ([[Choosing Parry and Feint Values for Roblox]]) | None by design; limited by cooldown |
| **Early / late (delay)** | On-rhythm hit (rhythm parry) | Delayed hit or held windup (late parry, block) | Partly: a delay adds reaction time | Hold pose or charge VFX |
| **Front / back** | Front hit (block) | Hook dash or cross-up to the side or back (parry, which works from behind in Deepwoken, or roll) | Depends on dash speed and camera | Dash VFX; block arc rules |
| **Blockable / unblockable** | Normal hit (block) | Guard-break or unblockable (parry or dodge) | Yes if startup is 0.45–0.6 s | Red flash or crit glyph |
| **Ground / air** | Ground hit (block) | Downslam (JJS: unblockable) or uppercut | Rarely | Jump is the tell |
| **Sweep / mid** | Low sweep (jump) | Mid strike (block) | Only with a long tell | Ground ring |

Rule: **every axis has a safe default that loses to exactly one thing.** Holding block is safe against strikes and feints but loses to grabs and guard-breaks. Rolling beats almost everything but costs tempo and loses to delays and follow-ups (rollcatch, [[Deepwoken Dodge Roll and Tempo]]). Parry wins most but costs 1.0 s when it whiffs.

## 3. The defence loop (rock-paper-scissors)

Sirlin's Yomi card game reduces fighting games to **attack beats throw, throw beats block and dodge, block and dodge beat attack**, with different payoffs: a won throw knocks down, a won block draws a card, a won dodge allows a counter-attack [Wiki: Yomi]. His point about yomi layers: you predict their move (layer 1), they predict your prediction (layer 2), you predict that (layer 3), and layer 4 loops back to your original strong move. So you only need counters up to layer 3. The guessing only matters if **options differ in value**; if all choices pay the same there's nothing to read [Sirlin]. His Virtua Fighter example: a habitual throw-escaper gets hit by a slow strong move, answers by blocking, and then gets thrown [Sirlin].

Our loop, with the R6 verbs:

```
          beats                beats                 beats
 Strike ────────▶ Mash/Grab ──────────▶ Block ──────────────▶ (Strike→chip only)
   ▲  (counter-hit)        (grab ignores block)                     │
   │                                                                │
 Feint ◀── beaten by Hold block / Wait            Parry ── beats ──▶ Strike, Delay(early press)
   │ beats Parry, Roll                              ▲ loses to Feint, Grab, Delay
 Roll ── beats Strike, Grab ── loses to Delay/Feint follow-up (rollcatch), costs tempo
```

| Defender → / Attacker ↓ | Hold block | Parry | Roll | Mash M1 |
|---|---|---|---|---|
| Strike (M1) | Attacker +posture | **Defender** (attacker staggered) | Defender (small) | Attacker if plus; trade if even |
| Feint → follow-up | Reset (feint cooldown spent) | **Attacker** (parry on cooldown) | Attacker (follow the roll) | **Defender** (hits feint endlag) |
| Grab / guard-break | **Attacker** | Attacker (normal grabs ignore parry) | **Defender** (long whiff recovery) | Defender (strike beats grab startup) |
| Delay strike | Attacker +posture | Attacker if the parry was early | Defender | Attacker if plus (frame trap) |

## 4. What the maths says (computed)

Payoffs in % HP to the attacker, rule-of-thumb values, solved for the mixed equilibrium by fictitious play (400k iterations, Python). **Read the shape, not the decimals.**

| Scenario | Attacker value per exchange | Attacker mix | Defender mix |
|---|---|---|---|
| **Even** (after a blocked sword M1, −0.04 s): strike trades with mash, delay is slow vs mash | **−2.5%** | Strike 61%, Delay 33%, Feint 6%, Grab 0% | Mash 61%, Parry 26%, Roll 13%, Block 0% |
| **Plus** (+0.10 s, chain cancel): strike beats mash, delay is a frame trap, grab beats mash | **+0.8%** | Delay 54%, Feint 44%, Grab 2% | Roll 43%, Block 41%, Mash 16%, Parry 0% |
| Plus, **feints free** (no endlag or cooldown) | **+1.45%** (+70%) | Feint 62%, Delay 21%, Grab 17% | Block 39%, Roll 38%, Mash 22% |
| Plus, **no grab in the kit** | +0.75% | Delay 58%, Feint 42% | **Block 75%**, Roll 25% |
| Plus, **cheap roll** (a whiffed grab costs only −4) | +0.9% | Delay 53%, Feint 44% | **Roll 57%**, Mash 30%, Block 13% |

Lessons:
1. **Don't attack when even or minus.** Pressing on is negative value; that's what "respecting the turn" means. Make sure players can **see** when they're plus: hit sparks, the 4th-M1 shove, posture-bar flashes.
2. **Mashing (abare) is the natural answer when the attacker isn't plus.** Frame traps exist to punish it. Without plus situations, offence has no edge.
3. **Grabs work by threat.** In equilibrium they're thrown 2–3% of the time, yet they halve turtling. Never balance grabs by usage rate alone.
4. **Cheap rolls flatten offence into rollcatch guesses.** The roll needs a real cost (cooldown, tempo, the Deepwoken +0.5 s after a cancel).
5. **Parry dropped to 0% in the plus matrix** because the delay option beat early parries. If delays get too strong, parry play disappears. Watch parry rate in telemetry; For Honor's fix for "defence too strong" was hiding the first 100 ms of attacks, not shrinking windows ([[Feint and Mix-up Design Across Games]]).

## 5. Conditioning and the latency problem

- **Conditioning needs readable habits.** If outcomes are random (jitter-band gaps, inconsistent hitboxes), players can't form habits, so they can't be conditioned, and every read feels like luck. Make timings **deterministic on the server** and consistent per move.
- **Latency removes reaction layers, not reads.** At 150 ms a 0.3 s M1 is never reacted to. Its defence is a layer-1 read (rhythm parry). That's fine for M1s. But if *everything* is under the reaction floor, each exchange becomes a 50/50. Keep **one reactable option per exchange**: a crit or guard-break at 0.5–0.6 s, a grab glyph, a feint cap ([[Ping and Parry Fairness]]).
- **Asymmetric rewards create real reads** (Sirlin). Block = small safe loss, parry = big win or a 1 s gamble, roll = medium win or tempo loss. If parry pays the same as block, nobody parries; if block pays nothing, nobody blocks.
- **Deepwoken "airswing"** (a deliberate whiff to bait a parry) is conditioning without a feint cooldown. It works only because M1 whiffs are cheap. Decide whether you want it; if not, give whiffed M1s a little extra recovery ([[Anti-Spam and Whiff Penalties]]).

## Common mistakes

- Making M1 strings 0.02 s from the mash threshold, so trades decide fights by jitter.
- No visible plus state: players can't tell whose turn it is, so offence feels like mashing.
- No grab or guard-break: block becomes a dominant 75%+ option.
- Free feints: the attacker's edge rises by about 70% and feints become the default.
- Removing every reactable option in the name of speed, so each exchange is a coin flip at Roblox ping.
- Copying 2D high/low literally (crouch blocking) instead of using answer-type mix-ups.
- Balancing grabs or counters by pick or use rate. They matter by the threat they create.

## Checklist

- [ ] Each kit has at least one option on each of the strike/grab, real/feint and early/late axes, with tells ([[Move Roles and Counterplay]]).
- [ ] Plus/minus state visible (VFX or SFX on shove, parry, block-push).
- [ ] Block strings designed clearly as traps or clearly as gaps, outside the jitter band ([[Frame Advantage and Pressure in Roblox Combat]]).
- [ ] Grab/guard-break exists and is punishable on whiff.
- [ ] Roll and parry each have a real whiff cost.
- [ ] One reactable option per exchange at 150 ms (startup ≥ 0.46 s; the 0.55 s starting value covers 250 ms).
- [ ] Telemetry: parry, block, roll and mash rates by situation (after block, after hit, on wake-up).

## Sources

- [Infil: The Fighting Game Glossary](https://glossary.infil.net/) (entries read from its `json/glossary.json`: Frame Advantage, Plus, Turn, Abare, Pressure, Block String, Frame Trap, Gap, Tick Throw, Shimmy, Delayed Tech, Okizeme, Meaty, Safe Jump, Reversal, Bait, Respect, Mixup, Conditioning, Option Select, Footsies, Poke, Whiff Punish, Counter Hit, Punish Counter, Stagger, Pushback)
- [Sirlin: Playing to Win, ch. 7 "Spies of the Mind"](https://www.sirlin.net/ptw-book/7-spies-of-the-mind) (yomi layers, wrap-around, unequal payoffs, VF3 example)
- [Wikipedia: Yomi (card game)](https://en.wikipedia.org/wiki/Yomi_(card_game)) (attack/throw/block/dodge loop and payoffs) · [Game Developer: What is yomi?](https://www.gamedeveloper.com/design/what-is-yomi-)
- Deepwoken wiki via MediaWiki API: [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (block acts first, shaky block, feints without pattern, makeshift feint by whiffing, running attack, uppercut on block) · [Terminology (game)](https://deepwoken.fandom.com/wiki/Terminology_(game)) (airswing, movestack, pdodge, spot dodge, flourish)
- JJS wiki via MediaWiki API: [Template:CombatTabs](https://jujutsu-shenanigans.fandom.com/wiki/Template:CombatTabs) (M1 numbers, 170° block, perfect-block-only attacks) · [Template:MechanicsTabs](https://jujutsu-shenanigans.fandom.com/wiki/Template:MechanicsTabs) (endlag, ragdoll immunity, evasive refunds, counters table, anti-run)
- [For Honor wiki: Guard Break](https://forhonor.fandom.com/wiki/Guard_Break) (via MediaWiki API)
- [games.gg: TSB combat guide](https://games.gg/roblox/guides/the-strongest-battlegrounds-combat-guide/) (guide-level, some claims dubious)
- LihFolk Vault V2: Genre Playbook - Battlegrounds and Arena Fighters (combat grammar, combo escape rules)

Related: [[Frame Advantage and Pressure in Roblox Combat]] · [[Spacing Footsies and Whiff Punishing]] · [[Wake-up Pressure and Okizeme]] · [[Feint and Mix-up Design Across Games]] · [[Move Roles and Counterplay]] · [[Grab Escapes Techs and Edge Cases]] · [[Combat Systems MOC]]

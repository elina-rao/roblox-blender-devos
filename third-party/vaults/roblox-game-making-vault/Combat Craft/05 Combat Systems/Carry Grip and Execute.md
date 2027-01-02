---
tags: [combat, deepwoken, knocked, carry, grip, execute, grab, design, network-ownership]
source_confidence: medium-low (Deepwoken verbs and terms from the fan wiki, read Nov 2026; durations and our rules are rule of thumb; no reliable public numbers for grip length)
updated: 2026-11-05
---
# Carry Grip and Execute

> [!tldr]
> - In Deepwoken, 0 HP doesn't kill. It **knocks**: the player ragdolls and is "at the mercy of anyone around them" (wiki). Anyone nearby can **carry** them (V) or **grip / execute** them (B, the actual kill; pressing B again cancels and drops the body). Knock → carry/grip is the game's **death gate**: the kill is a deliberate, interruptible choice.
> - The gate creates the best moments in that kind of game: allies rescue a knocked friend, "carry builds" run teammates out of danger, enemies race to grip before help arrives. It also creates the worst: carrying people into the void, carrying for minutes, combat logging.
> - Engineering: **Knocked** is a primary state (ragdoll, no actions, timer). **Carry** is a long grab: weld or anchor the carried body to the carrier's shoulder, carrier slowed and unable to attack. **Grip** is a short **stationary paired clip** (2–3 s) that the server completes only if the gripper wasn't interrupted.
> - Make every step interruptible by **damage to the actor**, cap every timer, refuse hazards and safe zones, and give the server the only say on the kill.

Canonical name: `GripRequest` is `Intent` verb Grip; see [[Combat Network Protocol]].

## What Deepwoken does (wiki, Nov 2026)

| Verb | Key | What it does | Source |
|---|---|---|---|
| Knock | — | 0% HP → knocked, ragdolled, can't act | Wiki: Combat Mechanics, Terminology |
| Carry | V | Pick up a nearby knocked player | Wiki: Terminology (game) |
| Grip / Execute | B | Finish a knocked player, enemy or monster. B again cancels and drops the body nearby | Wiki: Terminology (game); controls summary |
| AoE grip | Bell | Blood Scourge ("Reaper") instantly executes downed targets in a small radius. Blood Scorch makes an area where knocked targets are insta-gripped | Wiki: Terminology, bell pages |
| Protect | Bell | Preservation captures knocked players in a protective bubble | Wiki: bell pages |
| Carry build | — | Jetstriker movement builds that keep teammates from being gripped by carrying them away | Wiki: Terminology |
| Handcuffs | — | A handcuffed player who gets knocked is sent back to prison | Wiki: Handcuffs |

Not documented anywhere reliable: the grip animation length, the carry speed penalty, the knocked duration, whether the carried player can struggle. Measure these from footage before copying ([[How to Break Down a Combat Game]]). One wiki example sentence describes someone being carried for ten minutes before the carrier logged out in combat. That is the griefing case to design against.

## Our design (rule of thumb)

| Rule | Value | Why |
|---|---|---|
| Knocked duration | 15–25 s, then recover at 10–20% HP if nobody acts | Long enough to grip or rescue, short enough not to bore the victim |
| Knocked protection | Normal hits do nothing to knocked bodies (no OTG) | The gate is grip, not M1 spam ([[Ragdoll on R6]]) |
| Grip channel | 2.0–3.0 s paired clip, kill at about 80% of it | Long enough for an ally to stop it |
| Grip interrupt | Any damage over a small threshold, or any stun, to the gripper cancels it; the body drops | Rescues are the point |
| Grip cancel | Same key again cancels; small recovery | Matches Deepwoken's B-again cancel |
| Carry speed | Carrier WalkSpeed −30 to −40%, no sprint, no dash, no attacks | Carrying is a commitment, not a free kill-relocation tool |
| Carry max | 20–30 s, then auto-drop | Stops minute-long carries |
| Carried struggle | Optional mash meter after 3–5 s | Gives the victim agency; skip it if allies should do the rescue |
| Carry drop | Key again, any stun on the carrier, entering water, a safe zone or a hazard | |
| Throw from carry | Optional: short toss (8–15 studs) that leaves the body knocked | Tactical repositioning without void kills |
| Combat log | Carrier leaves → carried player recovers where dropped. Carried player leaves while knocked → counts as gripped | Removes both logging incentives |

## State flow

```
Alive --0 HP--> Knocked --V by anyone--> Carried --drop/stun/timeout--> Knocked
                   |                                                       |
                   +--B by anyone--> BeingGripped --complete--> Dead       |
                   |                      | interrupted/cancelled          |
                   |                      +------------------------> Knocked
                   +--timer ends--> Alive (low HP, GrabImmune + IFrame 1 s)
```

- `Knocked` uses the ragdoll from [[Ragdoll on R6]], but the body stays down until the timer ends (no get-up). The Humanoid must not die on knock: clamp `Health` at 1 and set a `Knocked` attribute, so `Humanoid.Died` keeps meaning "really dead" and fires only when the grip completes.
- `Carried` reuses the grab session from [[Grab System Architecture]] with three differences: the carrier keeps moving (`AutoRotate` on), the hold is long, and the weld goes to the **Torso** with a shoulder offset rather than root to root.
- `BeingGripped` reuses the session too, with the stationary option: both rooted (anchored or welded with the gripper's WalkSpeed at 0 through the stun system), paired clip from the server, kill applied by a **server timer** only if the session survives.

## Carry: engineering notes
- **Attach point:** weld the carried player's root to the carrier's Torso at a shoulder offset authored with a carry pose pair ([[Paired Grab Animations]]). The carried body's limbs are animated by a looping "limp carried" clip played from the server; the ragdoll sockets must be **off** during the carry or the limbs flop through the carrier.
- **Ownership:** the carrier owns the merged assembly (highest `RootPriority` on the carrier's root). The carried player's client only renders. Everything from the grab note applies: massless, non-colliding group, `PlatformStand`, restore on drop.
- **Collision:** the carried body is in the `Grabbed` group, which doesn't collide with characters or the carrier. It still shouldn't clip through walls: the carrier's own capsule is the only collider, so pick an offset close to the body.
- **Camera:** the carried player's camera follows its own Humanoid, which follows the carrier. A slight zoom-out helps them read rescue chances.
- **Drop:** put the body on the ground in front of the carrier (raycast down from the shoulder point), re-enable the knocked ragdoll, restore ownership to the carried player.
- **Anti-grief:** auto-drop on entering void, kill bricks, water or safe zones; refuse a pickup inside a safe zone; cap carry speed in the movement validator so a speed exploiter can't sprint a body across the map.

## Grip: engineering notes
- **Request:** `GripRequest()` with no target. The server picks the nearest `Knocked` body within 6 studs in front, not already in a session.
- **Start:** pin both (stationary), play the gripper and victim clips from the server in the same frame, set `GripCompleteAt = now + killTime`.
- **Interrupt:** the gripper's action token. Any `interrupt()` on the gripper (a hit, a stun) bumps it, and the completion callback checks it.
- **Complete:** server sets the victim dead (route through your death pipeline so kill credit, drops and logs fire), then releases.
- **AoE grip abilities** (Reaper-style): server query for `Knocked` bodies in radius, each validated as above. Make them rare and loud; the wiki's terminology page records that players resent them.

## Common mistakes
- Letting `Humanoid.Died` fire on knock, then building revive logic on top of a dead Humanoid.
- Grip completed by a client event or an animation marker. The server times it.
- Ragdoll sockets left enabled while carried: limbs fling through the carrier.
- No carry cap, no drop on hazards: the void becomes the real execute.
- Carrier keeps full speed and dashes: carrying becomes a free escape for gankers.
- Logging out while carrying or carried with no rule. Players learn the exploit in a day.

## Checklist
- [ ] `Knocked`, `Carried`, `BeingGripped` states with timers and server-only transitions.
- [ ] Knocked bodies immune to normal hits; only carry, grip and specific moves target them.
- [ ] Grip is a server-timed paired clip, cancelled by damage or stun on the gripper.
- [ ] Carry welds to the shoulder, slows the carrier, blocks attacks and dashes, caps at 20–30 s.
- [ ] Auto-drop on hazards, water and safe zones; position sanitised on drop.
- [ ] Combat-log rules for carrier and carried.
- [ ] Rescue telemetry: grips started vs completed vs interrupted.

## Sources
- [Deepwoken wiki: Terminology (game)](https://deepwoken.fandom.com/wiki/Terminology_(game)) (Knock, Carry, Grip/Execute, Reaper, carry builds; read through the MediaWiki API, Nov 2026)
- [Deepwoken wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (0% HP → knocked, "at the mercy of anyone around them")
- [Deepwoken wiki: Controls](https://deepwoken.fandom.com/wiki/Controls) (V carry, B execute, B+B cancel, per search summary)
- [Deepwoken wiki: Handcuffs](https://deepwoken.fandom.com/wiki/Handcuffs)
- [Sportskeeda: Roblox Deepwoken how to play](https://sportskeeda.com/roblox-news/roblox-deepwoken-how-to-play-features-and-more) (V carry, B execute)
- LihFolk Vault V2: Grabs, Carries and Throws - Moving Players Safely; Downed, Revive and Bleed-Out States; Teardown - Deepwoken
- [DevForum: How do I make a player carrying player system?](https://devforum.roblox.com/t/how-do-i-make-a-player-carrying-player-system/989351)

Related: [[Deepwoken Mechanics Reference]] · [[Grab System Architecture]] · [[Grab Escapes Techs and Edge Cases]] · [[Ragdoll on R6]] · [[Grabs in TSB JJS and Deepwoken]] · [[Combat Systems MOC]]

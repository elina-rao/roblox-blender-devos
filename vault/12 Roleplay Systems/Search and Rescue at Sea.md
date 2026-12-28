---
title: Search and Rescue at Sea
date: 2026-12-28
tags: [roleplay, sea-rescue, search, simulation]
status: verified
---

# Search and Rescue at Sea

Finding someone in the water is a planning problem: where have they drifted, which pattern do we sail, and how much time is left?

## Step 1: where are they now?
A person drifts with the current and a little with the wind. The best guess is called the *datum*.

```lua
-- last seen, seconds since then, current and wind in studs per second, share of the wind that moves them
local datum = Search.datum(lastSeen, 900, { x = 1.2, z = 0 }, { x = 0, z = 35 }, 0.02)
```

Game values for the wind share: person 0.01–0.02, small boat 0.04, life raft 0.05. They are chosen for play, not from tables.

## Step 2: choose a pattern

| Pattern | Use when | Function |
|---|---|---|
| Sector | position is known well | `Search.sector(datum, radius, heading)` |
| Expanding square | position is fairly good | `Search.expandingSquare(datum, spacing, legs, heading)` |
| Parallel tracks | large, uncertain area, many boats | `Search.parallel(centre, width, length, spacing)` |

Show the points on the boat's map as a thin line. Let the crew choose the pattern; that choice is the skill.

## Step 3: do we see them?
`Search.chance(sweepWidth, spacing)` gives the chance on one pass. Make the sweep width smaller in bad conditions:

| Condition | Multiply by |
|---|---|
| life jacket with light, at night | 1.5 |
| night, no light | 0.3 |
| force 6 or more | 0.5 |
| heavy rain or fog | 0.4 |
| look-out on deck | 1.3 each, two at most |

Better still, let players really see. Use the number only to decide when an NPC look-out calls "there!".

## Step 4: how long do they have?
Teaching rule *1-10-1*: about one minute to control the breathing, ten minutes of useful movement, about one hour before losing consciousness, if they float. The kit speeds this up: in 6 °C water without a suit an NPC loses consciousness after 2 to 7 minutes of play. A survival suit slows the cooling to a fifth.

## Step 5: out of the water
Flat if possible, out of the wind, wet clothes off, blanket, watch them. Someone who has *stopped* shivering is worse, not better. Show that as a symptom and let the crew work it out.

## Server rules
- The server alone knows the true position. Clients get the search area, never the point.
- Send a found event only when the server sees a boat close enough with a clear line of sight. Otherwise a cheater reads the position from memory.

## Common mistakes
- A marker on the missing person. The search is then only driving.
- An area so large that nobody finds anything. Aim for 5 to 8 minutes; shrink it with new information (a phone position, a witness).
- Punishing the crew when they did everything right and the person died. Say so in the debrief.

## How to test
`luau tests/Kit.spec.luau` in `roblox-template/`. **Tested 2026-12-28**: drift, leg lengths, three passes over the datum, cooling with and without a suit. The multipliers above are design guesses and need play tests.

## References
- [Water surface searches](https://en.wikipedia.org/wiki/Water_surface_searches) — encyclopedia · patterns
- [Leeway](https://en.wikipedia.org/wiki/Leeway) — encyclopedia · drift
- [1-10-1 principle](https://csbc.ca/1-10-1-principle/) — safety council · cold water
- [Treating a cold patient](https://rs.no/sikker-til-sjos/slik-behandler-du-en-nedkjolt-person/) — organisation

See also: [[Sea Rescue Service]] · [[Emergency Calls and Radio in Norway]]

Links: [[Roleplay Systems MOC]] · [[00 Home]]

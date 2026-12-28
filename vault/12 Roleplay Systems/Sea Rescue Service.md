---
title: Sea Rescue Service
date: 2026-12-28
tags: [roleplay, sea-rescue, boats, norway]
status: researched
---

# Sea Rescue Service

How sea rescue works in Norway, and how to turn it into a playable service with **your own** organisation, boats and name. Facts checked 2026-12-28 from public sources; the game part is original design.

## How it really works
- Redningsselskapet (RS) is a voluntary membership organisation from 1891. It is paid by members, gifts and lottery funds, not mainly by the state.
- It has 58 rescue boats. In 2024 it had 53 stations: 26 with a professional crew on duty day and night, and 27 with volunteers.
- In 2025 it reports 26 lives saved and 4,507 boats helped. Most work is ordinary: engine trouble, towing, a boat aground.
- In 2023 it did 10,289 missions. 4,074 were leisure boats, 2,337 were ambulance trips and 777 were fishing boats.
- Volunteers have three ranks: *matros*, *bestmann*, *båtfører*. A volunteer boat should be out within 15 minutes.
- Members get towing and simple help. Search and rescue always goes first.
- RS does not lead the rescue. **Hovedredningssentralen** (HRS, in Bodø and at Sola) does, with police-led local centres. See [[Emergency Calls and Radio in Norway]].
- The state's rescue helicopters stand at Banak, Bodø, Ørland, Florø, Sola and Rygge, with 15 minutes' readiness and a crew of six.

## What to keep in the game
1. **Calm work most of the time, danger sometimes.** The rhythm is what makes it feel real.
2. **A crew, not a hero.** One person steers, one handles the line, one looks after the patient.
3. **Someone else leads.** Dispatch gives the mission and can move you to a more serious one.
4. **The sea is the opponent.** Wind, waves, dark and cold make the same tow easy or hard.

## Mission mix (starting point)

| Mission | Share | Crew | What makes it fun |
|---|---|---|---|
| Engine failure, tow home | 35 % | 1–3 | smooth throttle, line load |
| Boat aground | 15 % | 2–3 | tide, pull direction, leak |
| Patient from an island | 15 % | 2–3 | fast but gentle driving |
| Boat taking on water | 10 % | 2–4 | pump against time |
| Search for a person or a boat | 10 % | 2–8 | search pattern, look-outs |
| Loose object, dangerous drift | 8 % | 1–2 | short, good for beginners |
| Fire on board | 5 % | 3–6 | with the fire service |
| Big incident (ferry) | 2 % | 8+ | server event, all services |

## Fleet: own designs
Real sizes are only used for proportion. 1 stud = 28 cm.

| Class in the game | Length | Studs | Crew | Feel |
|---|---|---|---|---|
| Harbour RIB | 8 m | 29 | 1–2 | quick, wet, starter boat |
| Coast boat | 14 m | 50 | 2–3 | does everything |
| Fast rescue vessel | 22 m | 79 | 3–4 | strong tow, fire monitor |
| Ocean vessel | 33 m | 118 | 4–6 | slow to turn, tows a ferry |

Do not copy: the names Redningsselskapet, RS, Redningsskøyta, Sjøredningskorpset or Elias; their logo, colours, hull numbers, real boat names, phone numbers or motto. Do not use a red cross on white at all: it is legally protected. Choose another main colour pair (for example deep green and warm yellow), your own stripe direction, and your own call signs such as *Fjord 21*. Search the name before you fall in love with it.

## Progress
*Matros* learns line, fenders and look-out. *Bestmann* leads the deck and gives first aid. *Båtfører* steers and talks to dispatch. Unlock responsibility, not stronger engines. A patient handed over alive gives most points; speed gives few.

## Working code

| Part | Module in `roblox-template/src/shared/Kit/` |
|---|---|
| sea and boats | `Sea`, `BoatRig`, `TowLine` → [[Boats Towing and Helicopters]] |
| search | `Search` → [[Search and Rescue at Sea]] |
| patient | `Casualty` → [[EMS and Fire Systems]] |
| missions and units | `Dispatch` → [[MDT and Dispatch]] |

## Towing as a job
1. Talk first: how many on board, are they all well, is there a leak?
2. Look: wind, rocks, which way they drift.
3. Come up slowly against the wind. Pass the line.
4. Take the strain slowly. Use a long line; in waves about one wave length, so both boats rise together.
5. Hold a steady speed and watch the load.
6. In the harbour: short line, then side by side with fenders out.

Real dangers to show: a line that snaps back, a small boat pulled over by a jerk, a rope in the propeller.

## Common mistakes
- Everything is a storm. Then no storm matters.
- A solo player with nothing to do. Give the harbour RIB missions for one.
- Long empty trips. A mission should start within 90 seconds of driving.
- Paying per rescue: players then cause accidents. Pay per shift, with a bonus for quality.

## How to test
Three people play one shift of 30 minutes. Count missions, minutes of waiting, and how often each person had a job. The modules are tested one by one; **the whole loop is not built or tested.**

## References
- [RS front page, numbers for 2025](https://rs.no/) — organisation · opened by research agent 2026-12-28
- [About RS](https://rs.no/om-oss/) — organisation
- [Menon report on RS, 2025](https://menon.no/uploads/images/2025-57-Redningsselskapets-samfunnsnytte-2025.pdf) — report · stations, volunteers
- [RS annual report 2023](https://rs.no/content/uploads/2024/06/RS_A%CC%8ArsOgBaerekraftsrapport2023_Nett.pdf) — report · missions by type
- [330 skvadron](https://snl.no/330_skvadron) — encyclopedia · helicopter bases
- [How to set up an astern tow](https://www.pbo.co.uk/seamanship/how-to-set-up-an-astern-tow-at-sea-24779) — magazine · towing

Links: [[Roleplay Systems MOC]] · [[00 Home]]

# Roleplay Game Development Research

Status: **documented**. Design guidance, not tested in a live game. Labels: see `CLAUDE.md` rule 4.
Per-system detail lives in the vault's `12 Roleplay Systems/` notes (short, `status: untested`). This file adds the cross-system layer they lack: how systems fit together, economy numbers, failure modes and a build order.

## 1. What makes RP work (INFERENCE from genre patterns in the vault's `01 Games/` profiles)

A city RP succeeds when **every role creates scenes for the other roles**. Police need crime; crime needs targets (shops, banks, civilians); EMS needs injuries; civilians need jobs, homes and things to spend on. A system that only serves one role is weak.

| Failure | Cause | Fix |
|---|---|---|
| Empty city | Map too large for server size; spawn spread thin | Size districts to players (rule of thumb: one active district per ~10 players); cluster jobs and shops around 2–3 hubs |
| Shallow interiors | Rooms built for looks, no interactions | Every public interior has at least one interaction tied to a job or the economy |
| Repetitive jobs | Single action loop (click → paid) | Each job has a trip, a skill or choice, and an interaction with another player |
| Unbalanced economy | Income outpaces sinks | Model income/hour per job and sinks (§3); review weekly with real data |
| Grind wall | Key items cost days of play | First car within 30–60 min of play; home within a few sessions |
| Overpowered police | Instant arrests, no counterplay | Rules in vault `Police Systems.md` ("Rules that prevent most abuse"); cuffing needs proximity + time; chases with escape routes |
| Weak civilian life | Nothing to do without a job | Housing, customisation, hangouts, events, phones/social |
| Exploits | Client-trusted money, items, positions | Server authority (§4) |
| Poor onboarding | New player spawns with no goal | Guided first 5 minutes: pick a job, earn first pay, see the map |

## 2. Role loops

| Role | Loop | Needs from other systems | Vault note |
|---|---|---|---|
| Civilian | job → earn → buy (car, home, clothes) → socialise | Jobs, shops, housing, vehicles | `Jobs Businesses and Housing.md` |
| Police | patrol → call (dispatch) → respond → arrest/cite → book → report | MDT, dispatch, cells, vehicles, permissions | `Police Systems.md`, `MDT and Dispatch.md` |
| EMS | call → drive → treat (minigame) → transport → hospital | Injury state, hospital, dispatch | `EMS and Fire Systems.md` |
| Fire | call → drive → extinguish (spreading fire) → rescue | Fire simulation, hydrants, dispatch | same |
| Criminal | plan → act (robbery, theft) → escape → launder/sell | Targets, alarms → dispatch, wanted level | `Criminal Systems.md` |
| Business owner | buy property → stock → serve players/NPCs → profit | Economy, permissions | `Jobs Businesses and Housing.md` |

Dispatch is the hub: crimes, injuries and fires create **calls**; emergency roles consume them. Build the call model early.

## 3. Economy model (starting numbers, all INFERENCE, tune with data)

- Currency created only by the server (job pay, events). Destroyed by sinks (cars, fuel, repairs, rent, fines, clothes, property tax).
- Target pay: legal jobs 1,000–2,000 per 10 min of active play; crime pays more per minute but with risk (fines, impound, jail time).
- First car ≈ 30–45 min of pay. Mid car ≈ 5–8 h. Best cars ≈ 30+ h. House ≈ 10–20 h.
- Daily sinks should remove 20–40 % of average daily income so prices stay meaningful.
- Log every currency change server-side (source, amount, player). Watch the money supply per day; inflation shows first in player-to-player trades.
- Never let the client report earnings, prices or quantities.

Vault: `11 LihFolk V2/48 Economy Design Deep Dive/`.

## 4. Engineering architecture

| Concern | Rule |
|---|---|
| Authority | Server owns money, inventory, job, wanted level, handcuff state, vehicle ownership. Client sends intent only |
| Remotes | One RemoteEvent per intent; validate type, range, allowlist, rate, distance, permission (template: `roblox-template/src/shared/Guard.luau`, tested) |
| Permissions | Roles grant flags; check flags on the server for every privileged action (vault `Permissions and Administration for RP.md`) |
| Data | One profile per player with session locking; save on change (throttled), on leave, and in `BindToClose` |
| Proximity actions | Server re-checks distance between the two characters before cuffing, treating, robbing |
| Vehicles | Server spawns and owns; network ownership to the driver for smooth driving; validate speed server-side for exploits |
| Performance | StreamingEnabled for the city; pool NPCs; limit active fires/effects per server |
| Testing | Pure logic in Luau modules with CLI tests; multi-client Studio playtests for interactions |

## 5. Build order (smallest playable slice first)

1. Spawn, onboarding, one job (taxi or delivery), pay, one shop. Economy logging on.
2. Vehicles: spawn, own, garage.
3. Police + simple crime (shop robbery) + dispatch calls + cells.
4. EMS + injury state + hospital.
5. Housing and businesses.
6. MDT, fire, advanced crime, events.

Each step ends with a 2+ client playtest and a short test record.

## 6. Norway-specific RP

See vault `Norwegian RP Considerations.md` (language, emergency numbers, vehicles). Norwegian police/EMS names and markings can be used as style, but avoid real agency logos.

## Open questions

- Which game is the first real project (decides the map size and server size). NEEDS the user's answer.

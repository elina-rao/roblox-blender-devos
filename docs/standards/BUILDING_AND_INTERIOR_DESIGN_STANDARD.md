# Building and Interior Design Standard

Status: **documented**. Dimensions are a starting point. A static camera check of the corridor/door/ceiling values was done in Studio; a full walk test is still pending (see "Validation" below).
Use with `docs/workflows/ARCHITECTURAL_PLANNING_WORKFLOW.md` and `docs/workflows/REFERENCE_TO_ROBLOX_BUILD_WORKFLOW.md`.

## 1. Scale

| Fact | Value | Evidence |
|---|---|---|
| 1 stud | 28 cm (1 m = 3.57 studs) | VERIFIED FACT: Roblox docs, `physics/units.md` |
| Classic avatar height | about 5 studs | DOCUMENTED CLAIM: `studio/avatar-settings.md` |
| Humanoid-proportion avatar | 6 to 6.5 studs (1.7–1.8 m at 28 cm) | DOCUMENTED CLAIM: same page |
| Measured: this account's R15 avatar | 5.60 studs tall | DEMONSTRATED: Studio play test, 2026-12-14 |
| Import units | Studio treats 1 file unit as 1 stud, whatever the unit name | DOCUMENTED CLAIM: `resources/beyond-the-dark/building-architecture.md` |
| Blender export | 1 Blender unit = 1 stud, FBX "Apply Scaling = FBX Unit Scale" | DEMONSTRATED: `blender/tests` round trip keeps a 4-stud cube at 4 units |

**Project rule:** use the official 28 cm stud. For realistic roleplay, set Avatar Settings > Scale to a custom range near 5.5–6.5 studs so every building fits every player.

### Two kinds of size

1. **Touch sizes** (things the body uses: door height, counter, seat, step, railing, bed): use real size × 3.57, then round up to 0.5 stud.
2. **Space sizes** (things the camera moves through: room width, corridor, ceiling, stair width): use real size × 3.57 × **1.25 to 1.5**. A third-person camera sits behind and above the avatar, so true-scale rooms feel cramped and the camera clips walls. INFERENCE from camera behaviour; confirm with the walk test.

## 2. Starting dimensions (studs)

| Element | Real | Studs | Kind |
|---|---|---|---|
| Door opening (single) | 0.9 × 2.1 m | 4 × 8 | touch, rounded up for 6.5-stud avatars |
| Double door / main entrance | 1.8 × 2.4 m | 8 × 9 | touch |
| Garage / ambulance bay door | 3.5 × 4 m | 14 × 16 | vehicle |
| Ceiling, homes and offices | 2.7 m | 12 | space |
| Ceiling, lobbies, halls | 3.5–4.5 m | 16–20 | space |
| Floor-to-floor | — | 14 (12 clear + 2 slab) | grid |
| Corridor, staff | 1.5 m | 8 | space |
| Corridor, public / hospital | 2.4 m | 10–12 | space (beds must pass) |
| Interior wall | 0.1–0.15 m | 0.5–1 | touch |
| Exterior wall | 0.3 m | 1–2 | touch |
| Stair step | 0.17 rise × 0.28 run | 0.7 rise × 1 run | touch |
| Stair width | 1.2 m | 6–8 | space |
| Counter / desk height | 0.9 / 0.75 m | 3.2 / 2.7 | touch |
| Seat height | 0.45 m | 1.6 | touch |
| Window sill | 0.9 m | 3–3.5 | touch |
| Road lane | 3.5 m | 14 | vehicle (Roblox cars are often oversized; measure yours) |
| Parking bay | 2.5 × 5 m | 10 × 20 | vehicle |

Stairs: model the visual steps, give them `CanCollide = false`, and add an invisible `WedgePart` ramp as the collision. Players then walk smoothly and do not snag on step edges.

## 3. Grid and modules

- Planning grid: **4 studs**. Detail grid: 1 stud (0.5 for trim).
- Wall modules: 8 and 16 studs wide, 14 tall (one storey). Door and window modules replace a wall module of the same width.
- Pivot: bottom-centre of the module's footprint, on the grid. Wall pivots sit on the wall's centre line.
- Naming: `SM_<Kit>_<Part>_<Variant>` in Blender, matching MeshPart names in Studio (`SM_Station_Wall16_Window`).
- Collision: walls and floors use `CollisionFidelity = Box` (or simple parts). Props the player does not stand on: `CanCollide = false` or `Box`. Only use `PreciseConvexDecomposition` when the shape needs it.
- Group repeated kit pieces as Packages so one edit updates every copy (DOCUMENTED CLAIM, same Roblox page).

## 4. Room programs for roleplay buildings

Each program lists zones in order from public to restricted. Arrows show required adjacencies. Scale room counts to the server size.

| Building | Public zone | Staff zone | Restricted zone | Key adjacencies |
|---|---|---|---|---|
| Police station | Lobby, front desk, waiting | Briefing room, offices, locker rooms, MDT/dispatch room | Booking, holding cells, interview rooms, evidence, armory, sally port | Sally port → booking → cells; interview next to cells; evidence only via staff zone; front desk sees lobby |
| Hospital | Entrance, reception, waiting | Nurse station, staff room | ER bays, treatment, surgery, pharmacy | Ambulance bay → ER directly (not through lobby); nurse station sees the ER bays; corridors fit a bed |
| Fire station | Small lobby | Kitchen, dorms, gym, office | Apparatus bay, gear room | Gear room opens onto the bay; dorms reach the bay in under 10 s of walking; bay doors face the street |
| Residential (house) | Entry, living room | Kitchen, dining | Bedrooms, bathroom | Entry → living; kitchen next to dining; bedrooms off a hallway, not through the living room |
| Apartment block | Lobby, mailboxes, lift/stair core | Corridors | Units | Core in the middle; every unit door within 20 studs of the core |
| School | Entrance, office | Classrooms, hall, canteen | Staff room, storage | Office watches the entrance; classrooms off wide corridors |
| Shop | Sales floor, till | Stockroom | Office, safe | Till near the exit; stockroom door behind the till line |
| Restaurant | Dining, entrance | Kitchen, pass | Storage, cold room | Kitchen ↔ dining via a pass/serving hatch; toilets reachable from dining |
| Office | Reception | Open plan, meeting rooms | Manager offices, server room | Reception controls access to the floor |
| Industrial / garage | Customer counter | Workshop, bays | Parts store | Vehicle door → bay → lift; counter sees the workshop |
| Government (city hall, court) | Hall, service counters | Offices | Courtroom backstage, holding | Separate routes for public, staff and detainees in a court |

## 5. Realism checklist

- Purpose first: every room has a reason a player would go there. Remove rooms nobody uses.
- Circulation: a player can find the main function within 5 seconds of entering. No dead-end corridors without a reason.
- Exterior and interior match: windows on the outside line up with rooms inside; floor count matches; the entrance leads where the façade suggests.
- Details tell a story: signage, wear on floors near doors, posters, cables, clutter in staff zones, clean public zones.
- Light like the real building type: warm homes, cool even light in hospitals, task lights in offices.
- Sound: room tone, door sounds, distant radio in a police station.
- Avoid: empty oversized rooms, repeated identical rooms, furniture floating or clipping, doors that open into walls.

## 6. Performance budgets (starting values)

| Item | Budget | Note |
|---|---|---|
| Triangles per kit piece | ≤ 2,000 (props ≤ 5,000) | enforced per object by `devos_asset.py --max-tris` |
| Materials per mesh | ≤ 4 (aim for 1–2) | enforced by `--max-materials` |
| Parts per building interior | ≤ 3,000 | INFERENCE; measure with the MicroProfiler and Stats |
| Lights with shadows in view | ≤ 8 | INFERENCE; shadowed lights are costly on mobile |

Use StreamingEnabled for city maps. Interiors far from players can stream out.

## 7. Validation

**Done 2026-12-14 (partial):** blockout with an 8-wide corridor, 12-stud ceiling, 4 × 8 door and a 5.6-stud avatar proxy, viewed from a third-person camera position (6 studs behind, 7.5 up). The ceiling and walls stayed clear of the camera and the door read correctly against the avatar. This was a static camera, not a moving one.

**Done 2026-12-14 (walk):** the character walked the corridor, through the door and up a 10-step stair (0.7 rise × 1 run, steps without collision, invisible ramp underneath) to a 7-stud landing, with no snagging.

**Still to do:**

Before a kit is locked:
1. Build a 3-room test blockout with the table values.
2. Walk it with a 5-stud and a 6.5-stud avatar in third and first person.
3. Drive a vehicle through the garage door and a stretcher route through the hospital corridor.
4. Record what changed in this file and mark the row `tested`.

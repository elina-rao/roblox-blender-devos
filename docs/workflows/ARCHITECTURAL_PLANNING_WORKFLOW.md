# Architectural Planning Workflow

Status: **documented**, not yet run on a real building. The skill `building-design` follows this file.

Pipeline: Requirements → Reference analysis → Concept → Measurements → Floor plans → Spatial check → Blockout → Validation → Modelling → Materials → Lighting → Optimisation → Export → Studio → Collision test → Gameplay test → Performance check.

## Scale the effort

| Size | Example | Do |
|---|---|---|
| Light | one room, one shop interior | Steps 1, 4, 6 as a short list |
| Standard | a house, a small station | All steps, plan as Markdown tables |
| Deep | hospital, police HQ, a city block | All steps + section and elevation sketches + a written walk route |

## 1. Brief (write it down first)

- Purpose and building type. Who uses it (players in which roles, NPCs, vehicles).
- Gameplay it must support: list the RP scenes (arrest and booking, ER treatment, shop robbery).
- Footprint limit on the map, number of floors, street side.
- Server size and expected players inside at once.
- Performance target (mobile included?).

## 2. Program

Copy the matching row from §4 of the building standard. Turn it into a **room schedule**:

| Room | Zone | Size (studs) | Floor | Connects to | Gameplay use | Must-have props |
|---|---|---|---|---|---|---|

Sizes snap to the 4-stud grid. Mark each size `measured`, `from reference`, or `estimated`.

## 3. Adjacency and circulation

- Draw a bubble diagram as a Mermaid graph: rooms as nodes, required links as edges, restricted links dashed.
- Check three routes: public visitor, staff member, special flow (detainee, patient, vehicle). Routes must not cross where the program forbids it.

```mermaid
graph LR
  Street --> Lobby --> FrontDesk
  FrontDesk -.staff only.-> Offices
  SallyPort --> Booking --> Cells
  Cells --> Interview
```

## 4. Floor plans as grids

Plan each floor on the 4-stud grid as a table or ASCII grid with origin (0,0) at the building's front-left corner, x to the right, z into the building.
Record per room: x/z extents, door positions (wall + offset), window positions. Stairs and lifts line up on every floor.

## 5. Sections and elevations (Standard and Deep)

- Section: floor-to-floor 14 studs, slab 2, ceiling heights per room, stair run fits the floor-to-floor rise.
- Elevations: window rhythm matches the rooms behind; entrance is the strongest feature on the street side.

## 6. Spatial check (before any modelling)

- Every room in the schedule appears on a plan.
- Every door opens onto circulation, not into another room's furniture.
- Corridors meet the minimum widths; vehicles and beds fit their routes.
- Exterior footprint equals the sum of the plans (no hidden rooms, no impossible windows).

## 7. Blockout in Studio

Grey parts only, one Model per floor, on the grid. Walk it with a 5- and 6.5-stud avatar. Fix scale now; it is cheap here and expensive later.

## 8. Kit and modelling

List modular pieces needed (walls 8/16, door, window, stair, trim). Model in Blender per `docs/pipelines/BLENDER_TO_ROBLOX_PIPELINE.md`. Unique hero pieces only where the kit cannot do it.

## 9. Materials, lighting, details

One material palette per building (5–8 materials). Lighting per room type. Add storytelling details last.

## 10. Verification and record

- Collision walk: no snagging on stairs, doors, furniture.
- Gameplay test: run each RP scene from the brief with 2+ players.
- Performance: MicroProfiler and memory stats in the busiest view.
- Write a short record: what was built, what was tested, what is still `planned`.

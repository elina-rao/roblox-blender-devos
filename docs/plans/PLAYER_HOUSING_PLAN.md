# Plan: Player Housing (first real slice)

Status: **planned**. Nothing is built yet. Written 2026-12-14.

## 1. Which game

The slice is the same whichever game it lands in, so the game is chosen when work starts.

| Candidate | How to start |
|---|---|
| New Norwegian town RP | New repo from `roblox-template/` |
| One of the owner's existing Norwegian RP places (two candidates) | Read the existing place first; copy its code into a repo; change nothing live |

The game repo stays **local only** until the owner decides otherwise.

## 2. What "done" means

A player can:

1. Walk up to an apartment building and claim one free apartment (one per player).
2. Enter it through the door and get their own copy of the interior.
3. Place, move, rotate and remove furniture from a small catalogue.
4. Leave, rejoin on another server, and find the furniture exactly where it was.
5. Lock or unlock the door. When unlocked, other players can visit.

Tested with 2 players in Studio, plus the exploit tests in §7.

**Not in this slice:** money, buying or renting, multiple homes, house exteriors that change, decorating walls or floors, roommates.

## 3. Interior shell (to the building standard)

From `docs/standards/BUILDING_AND_INTERIOR_DESIGN_STANDARD.md`:

| Part | Size (studs) |
|---|---|
| Apartment footprint | 24 × 32 (living + kitchen, bedroom, bathroom) |
| Ceiling | 12 |
| Doors | 4 × 8 |
| Inner corridor | 8 wide |
| Furniture grid | 4-stud cells, quarter-turn rotation only |

The shell is a Blender kit, exported with `blender/devos_asset.py`: `SM_Apt_Wall_Straight`, `SM_Apt_Wall_Door`, `SM_Apt_Floor`, `SM_Apt_Window`, plus 6 furniture items (`SM_Furn_Bed`, `SM_Furn_Sofa`, `SM_Furn_Table`, `SM_Furn_Chair`, `SM_Furn_Lamp`, `SM_Furn_Shelf`), each with a box or hull `COL_` mesh.

## 4. How it works

| Piece | Side | Job |
|---|---|---|
| `PlayerData` | Server | Load and save with a session lock (lease 120 s, autosave 60 s); Studio uses a separate key |
| `HousingService` | Server | Claims, the slot pool, the door teleport, lock state |
| `FurnitureService` | Server | Checks every placement request, then writes it |
| `Grid` (shared) | Both | Grid maths: cell ↔ world, rotation swaps the footprint, overlap test |
| `PlacementController` | Client | Ghost preview, input, red/green feedback. The server decides. |

**Instancing:** one pool of empty shells, placed far apart (spacing larger than the interior plus the streaming radius, all within 10,000 studs). The shell is shared; furniture belongs to the owner. When the last person leaves, the copy closes after 30–60 s. When the owner leaves the game, visitors are sent outside first.

## 5. Remotes and server checks

| Remote | Client sends | Server checks |
|---|---|---|
| `Housing.Claim` | building id | Player owns no apartment yet; a free unit exists; rate limit |
| `Housing.Enter` | unit id | Player is near the door; is the owner, or the door is unlocked |
| `Housing.SetLock` | locked: boolean | Sender is the owner |
| `Furniture.Place` | item id, cell x/z, rotation 0–3 | Item is in the catalogue; integer values in range; footprint inside the room; no overlap; sender owns this interior and is inside it; item limit (50) |
| `Furniture.Remove` | placement id | Sender owns it |

Every remote uses `Guard` from the template, with a per-player rate limit.

## 6. Saved data (version 1)

```lua
{
	version = 1,
	home = { building = "AptA", unit = 3 } | nil,
	locked = true,
	furniture = { { id = "Sofa", x = 2, z = 5, r = 1 } },  -- grid cells, never world positions
}
```

Because positions are stored as grid cells, nothing breaks if the pool moves a slot.

## 7. Tests

**Unit tests (`luau`):**
- Grid maths: rotation swaps the footprint.
- Out-of-bounds cells are rejected.
- Overlapping items are rejected.
- Migrating a v1 profile works.

**Studio, 2 players:**
1. Both players claim an apartment, place 3 items each, and rejoin. Everything is still there.
2. Player 2 visits while the door is unlocked, and is refused when it is locked.
3. The owner leaves while a visitor is inside. The visitor ends up outside the door.

**Exploit tests:** send each of these straight from the client and confirm the server refuses it.
- Place furniture in someone else's apartment.
- Place an overlapping item.
- Send a fractional cell, NaN or a huge number.
- Send rotation 5.
- Use an item id that isn't in the catalogue.
- Send 100 requests per second.
- Try to claim a second apartment.

## 8. Milestones

| # | Milestone | Done when |
|---|---|---|
| M1 | Game repo + `PlayerData` with session lock | Data survives a rejoin; Studio key is separate |
| M2 | Shell kit in Blender → Studio, walk test | Imports at the right size; walk test passes |
| M3 | Claim + pooled instancing + door | 2-player test: separate copies, lock and visit work |
| M4 | Grid placement + `FurnitureService` | Unit tests and exploit tests pass |
| M5 | Polish: lighting per interior, zone culling | Frame time checked in the busiest case (4 open interiors) |

## 9. Vault notes to read first

Search with `vault-research`. These notes are **CREATOR CLAIM** (status unspecified) until tested:

- Instanced Interiors - Pooled House and Room Copies for Many Players
- Grid Placement and Player Building Systems
- Saved Inventory End to End
- Session Locking and Profile Libraries
- Client Zone Culling for Interiors and Cities
- Jobs Businesses and Housing

## 10. Open decisions (the user decides when work starts)

1. Which of the three games it goes into.
2. Whether to build our own session lock or use a profile library.
3. Furniture catalogue: the 6 items above, or a different set.

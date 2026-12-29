"""Measure vault search quality: 30 paraphrased questions, each with the note or notes that answer it.

Run: python3 -I scripts/vault_search_eval.py [vault-root]
Prints hit@1 and hit@3. Questions avoid the target note's exact title on purpose.
"""
import os
import sys
from pathlib import Path

VAULT = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("DEVOS_VAULT") or
             Path(__file__).resolve().parents[1] / "vault").expanduser()
sys.path.insert(0, str(VAULT / "_tools"))
from vault import search  # noqa: E402

CASES = [
    ("stop two servers saving the same player's data at once", "Session Locking and Profile Libraries"),
    ("heat level when a player commits a crime and cops chase them", "Police Chases and Wanted Levels"),
    ("how big should a door and ceiling be in studs", "Studs Scale and Proportions"),
    ("prevent item dupes when players swap items", "Trading Systems Without Duplication"),
    ("throttle remote spam from exploiters", "Rate Limiting and Abuse Prevention"),
    ("many players each in their own copy of a house interior", "Instanced Interiors - Pooled House and Room Copies for Many Players"),
    ("spawn a car from the garage and despawn it later", "Vehicle Spawner and Garage - Spawn, Ownership, Despawn and Limits"),
    ("police computer for calls and records", "MDT and Dispatch"),
    ("hide interiors the player is not in to save performance", "Client Zone Culling for Interiors and Cities"),
    ("game runs badly on cheap phones", "Mobile and Low-End Optimization"),
    ("edit studio scripts in my own editor with git", "Script Sync and Rojo Syncback"),
    ("slow moving part freezes physics asleep", "Physics Sleep and Adaptive Timestepping"),
    ("verify signature of roblox webhook", "Open Cloud Apps and Webhooks"),
    ("may I use a real brand or famous character in my game", "Licensed IP Copyright and Takedowns"),
    ("boat floating on waves and towing another boat", "Boats Towing and Helicopters"),
    ("coast guard rescue job roles", "Sea Rescue Service"),
    # Added 2026-12-29, written before the first run.
    ("save money in a fivem database without duping it", "FiveM Saving Loops and Menus"),
    ("what is dont splash about", "Dont Splash"),
    ("how do I make npcs decide what to do", "Behavior Trees for NPCs", "Behaviour Trees Utility AI and State Machines for NPCs"),
    ("generate random floor plans for houses", "Procedural Floor Plans"),
    ("run code on several cpu cores", "Parallel Luau With Actors", "Parallel Luau and Actors"),
    ("send less data over the network by packing bits", "Packing State into Buffers", "Buffers and Binary Data"),
    ("should I use react or fusion for my menus", "React-Lua and Fusion", "Declarative UI - React-Lua and Fusion"),
    ("why did 99 nights in the forest get so popular", "99 Nights in the Forest", "Case Study - 99 Nights in the Forest"),
    ("how do I find what makes a frame slow", "Reading the MicroProfiler"),
    ("which skill should I use when several do the same", "Installed Skills Map"),
    ("fire truck and ambulance jobs", "EMS and Fire Systems"),
    ("which events can cheaters trigger in fivem", "FiveM Resources and Safe Events"),
    ("compare my model with the reference photo", "Final Reference Comparison"),
    ("upload my place automatically from github", "Automatic Checks and Publishing"),
]

hit1 = hit3 = 0
for query, *want in CASES:
    titles = [h["title"] for h in search(VAULT, query, limit=3)]
    rank = next((i for i, title in enumerate(titles, 1) if title in want), None)
    hit1 += rank == 1
    hit3 += rank is not None
    print(f"{'MISS' if rank is None else f'#{rank} '}  {query!r} -> {titles[:1]}")
print(f"hit@1 {hit1}/{len(CASES)}  hit@3 {hit3}/{len(CASES)}")

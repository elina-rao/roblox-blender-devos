---
tags: [combat, data-driven, move-data, pipeline, spreadsheet, csv, json, rojo, python, lune, patch-notes, balance, tooling]
source_confidence: medium (exporter written and run here with Python on sample CSVs on 2026-11-05, output loaded and validated under Lune 0.10.5; Rojo sync rules from the Rojo v7 docs; the CI workflow and Rojo JSON route are UNTESTED)
updated: 2026-11-05
---
# Spreadsheet to Luau Move Data Pipeline

> [!tldr]
> - Designers edit a **sheet**, Git stores the exported **CSV**, a script turns it into a **generated, typed `Moves.luau`** plus a **JSON snapshot**, and Rojo syncs the module into Studio. Never hand-edit the generated file.
> - Use **two tables, like a database**: `moves.csv` (one row per move: frame data, cooldown, tags, windows, cancels) and `hits.csv` (one row per hit: marker, time, shape, damage, stun, knockback, hooks). Multi-hit moves then don't need `hit2_damage` columns.
> - The exporter **validates before it writes** (types, ranges, tags, ids, orphan hits, `startup == first hit`, feint before hit, cancel targets) and exits 1. The output is **deterministic** (sorted keys, fixed float format), so Git diffs show only real changes. Two runs gave byte-identical output.
> - **Patch notes come from data diffs:** compare the new snapshot with the last release's and print `Gale Step: cooldown 11 → 12 (nerf); damage 6 → 5.5 (nerf)`. Each field has a buff/nerf direction. A human edits the wording; the numbers are never retyped.
> - Rojo can also sync a plain `.json` file straight to a ModuleScript that returns the table. That's simpler, but you lose the `--!strict` type annotation and the GENERATED header. Prefer generating `.luau`.

Revised 2026-11-05: the sample `moves.csv` row for Gale Step no longer has `Feintable` or `feint_until 0.20`. Gale Step is not feintable ([[Move Sheet Template]]), and 0.20 was the pre-lockout value. The sample was not re-run after this edit. The row still passes the exporter's rules, because no `Feintable` tag means no feint window is needed.

Labels: **[Docs]** · **[LihFolk]** · **[Ran]** · **[Ours]** · **[Unverified]**.

## 1. Pipeline

```
Google Sheet / Excel  --export CSV (UTF-8)-->  data/moves.csv, data/hits.csv   (in Git)
        |
python tools/export_moves.py data src/shared/Combat/MoveData --old releases/v41.snapshot.json
        |  validate -> exit 1 on any error (nothing written)
        v
src/shared/Combat/MoveData/Moves.luau   (GENERATED, typed, sorted)
src/shared/Combat/MoveData/moves.snapshot.json
patch-note lines on stdout
        |
lune run tests/MoveData.spec.luau        (pure validator + freeze tests)
        |
rojo serve / rojo build  ->  ReplicatedStorage.Combat.MoveData.Moves
```

Keep the JSON snapshot of each release (`releases/v41.snapshot.json`) as the diff base for the next patch notes. **[Ours]**

## 2. The sheet

Rules from the LihFolk pipeline note **[LihFolk]**, applied to moves:
- **Stable snake_case id column.** Display names change, ids don't. Cancels, saves, analytics and hook registries key off the id.
- **One row per thing, one column per field.** No merged cells, no colour meaning (colours don't export).
- **Columns starting with `#` are comments** and are dropped on export.
- Lists use `|` (`Melee|Parryable`), vectors use spaces (`5 6 5`). Both avoid fighting the CSV comma.
- Export as **UTF-8** with a fixed locale. A European locale writes `0,5`, which the validator rejects as not a number.
- Formulas (DPS per cooldown second, P/B budget) can live in extra `#` columns for designers. The game never reads them.

`data/moves.csv` (sample, Sable's kit from [[Move Sheet Template]]):

```csv
id,name,anim,speed,startup,rec_hit,rec_block,rec_whiff,cooldown,stamina,max_range,tags,feint_until,armor_from,armor_to,cancel_into,cancel_from,cancel_to,# notes
sable_gale_step,Gale Step,rbxassetid://1000001,1,0.30,0.25,0.55,0.60,11,0,14,Melee|Parryable,,,,sable_cyclone,0.40,0.70,starter
sable_cyclone,Cyclone Chain,rbxassetid://1000002,1,0.15,0.40,0.50,0.50,15,0,6,Melee|Parryable|HitsAirborne,,,,,,,extender
sable_downburst,Downburst,rbxassetid://1000003,1,0.50,0.45,0.45,0.70,16,0,8,Melee|Parryable|GuardBreak,,,,,,,ender
```

`data/hits.csv`:

```csv
move,marker,at,shape,size,offset,damage,posture,hitstun,blockstun,kb_strength,kb_up,vfx,sfx
sable_gale_step,Hit,0.30,Box,5 6 5,0 0 -2.5,6,15,0.75,0.20,20,0,sable_palm_burst,palm_crack
sable_cyclone,Hit1,0.15,Box,5 5 5,0 0 -3,3.5,8,0.40,0.20,0,0,cyclone_ring,kick_snap
sable_cyclone,Hit2,0.30,Box,5 5 5,0 0 -3,3.5,8,0.40,0.20,0,0,cyclone_ring,kick_snap
sable_cyclone,Hit3,0.45,Box,5 5 5,0 0 -3,3.5,8,0.40,0.20,10,45,updraft,kick_snap
sable_downburst,Hit,0.50,Sphere,7,0 0 -4,12,100,0.60,0,25,5,ground_crack,thunder_crack
```

(Animation ids are placeholders.)

## 3. The exporter (Python 3, standard library only) [Ran]

```python
# tools/export_moves.py
"""export_moves.py: moves.csv + hits.csv -> Moves.luau (GENERATED) + moves.snapshot.json,
plus patch notes from a diff against an older snapshot.

usage: python tools/export_moves.py data out [--old old.snapshot.json]
Exit code 1 on any validation error (nothing is written).
"""
import csv, json, re, sys
from pathlib import Path

SCHEMA = 1
TAGS = {"Melee", "Projectile", "Parryable", "Feintable", "Unblockable",
        "GuardBreak", "HyperArmor", "HitsAirborne", "Grab"}
SHAPES = {"Box": 3, "Sphere": 1}          # shape -> number of size values
RANGES = {                                 # field: (min, max) in seconds / studs / % HP
    "startup": (0.05, 1.5), "rec_hit": (0, 2), "rec_block": (0, 2), "rec_whiff": (0, 2.5),
    "cooldown": (0, 120), "stamina": (0, 100), "max_range": (0, 200), "speed": (0.25, 3),
    "at": (0, 5), "damage": (0, 60), "posture": (0, 100), "hitstun": (0, 3), "blockstun": (0, 2),
    "kb_strength": (0, 200), "kb_up": (0, 200),
}
# patch-note direction: +1 = bigger is a buff, -1 = bigger is a nerf
DIRECTION = {"damage": 1, "radius": 1, "posture": 1, "hitstun": 1, "blockstun": 1, "maxRange": 1,
             "startup": -1, "cooldown": -1, "stamina": -1, "whiff": -1, "block": -1, "hit": -1}
ID_RE = re.compile(r"[a-z][a-z0-9_]*")

errors: list[str] = []


def num(where, field, raw, optional=False):
    raw = (raw or "").strip()
    if raw == "":
        if optional:
            return None
        errors.append(f"{where}: {field} is empty")
        return 0.0
    try:
        v = float(raw)
    except ValueError:
        errors.append(f"{where}: {field}={raw!r} is not a number")
        return 0.0
    lo, hi = RANGES.get(field, (float("-inf"), float("inf")))
    if not lo <= v <= hi:
        errors.append(f"{where}: {field}={v} outside [{lo}, {hi}]")
    return v


def vec(where, field, raw, n):
    try:
        vals = [float(p) for p in (raw or "").split()]
    except ValueError:
        vals = []
    if len(vals) != n:
        errors.append(f"{where}: {field}={raw!r} needs {n} numbers")
        return [0.0] * n
    return vals


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        for line, row in enumerate(csv.DictReader(f), start=2):
            yield f"{path.name}:{line}", {k: (v or "") for k, v in row.items() if k and not k.startswith("#")}


def load(data_dir: Path) -> dict:
    moves: dict = {}
    for where, r in read_rows(data_dir / "moves.csv"):
        mid = r["id"].strip()
        if not ID_RE.fullmatch(mid):
            errors.append(f"{where}: bad id {mid!r}")
            continue
        if mid in moves:
            errors.append(f"{where}: duplicate id {mid}")
            continue
        tags = sorted(t.strip() for t in r["tags"].split("|") if t.strip())
        for t in tags:
            if t not in TAGS:
                errors.append(f"{where}: unknown tag {t!r}")
        if not re.fullmatch(r"rbxassetid://\d+", r["anim"].strip()):
            errors.append(f"{where}: anim must be rbxassetid://<digits>")
        m = {
            "id": mid, "name": r["name"].strip(), "schema": SCHEMA,
            "anim": {"id": r["anim"].strip(), "speed": num(where, "speed", r["speed"])},
            "startup": num(where, "startup", r["startup"]),
            "recovery": {"hit": num(where, "rec_hit", r["rec_hit"]),
                         "block": num(where, "rec_block", r["rec_block"]),
                         "whiff": num(where, "rec_whiff", r["rec_whiff"])},
            "cooldown": num(where, "cooldown", r["cooldown"]),
            "cost": {"stamina": num(where, "stamina", r["stamina"])},
            "maxRange": num(where, "max_range", r["max_range"]),
            "tags": tags, "hits": [], "cancels": [], "windows": {},
        }
        fu = num(where, "feint_until", r["feint_until"], optional=True)
        if fu is not None:
            m["windows"]["feint"] = {"from": 0.0, "to": fu}
        af = num(where, "armor_from", r["armor_from"], optional=True)
        at = num(where, "armor_to", r["armor_to"], optional=True)
        if af is not None and at is not None:
            m["windows"]["armor"] = {"from": af, "to": at}
        if r["cancel_into"].strip():
            m["cancels"].append({"into": sorted(r["cancel_into"].split("|")),
                                 "window": {"from": num(where, "cancel_from", r["cancel_from"]),
                                            "to": num(where, "cancel_to", r["cancel_to"])},
                                 "onlyOnHit": True})
        if "Feintable" in tags and "feint" not in m["windows"]:
            errors.append(f"{where}: Feintable but no feint_until")
        moves[mid] = m

    for where, r in read_rows(data_dir / "hits.csv"):
        mid = r["move"].strip()
        if mid not in moves:
            errors.append(f"{where}: hit for unknown move {mid!r}")
            continue
        shape = r["shape"].strip()
        if shape not in SHAPES:
            errors.append(f"{where}: shape {shape!r} not in {sorted(SHAPES)}")
            continue
        size = vec(where, "size", r["size"], SHAPES[shape])
        moves[mid]["hits"].append({
            "marker": r["marker"].strip(), "at": num(where, "at", r["at"]),
            "shape": {"kind": shape, "offset": vec(where, "offset", r["offset"], 3),
                      **({"size": size} if shape == "Box" else {"radius": size[0]})},
            "damage": num(where, "damage", r["damage"]), "posture": num(where, "posture", r["posture"]),
            "hitstun": num(where, "hitstun", r["hitstun"]), "blockstun": num(where, "blockstun", r["blockstun"]),
            "knockback": {"strength": num(where, "kb_strength", r["kb_strength"]),
                          "up": num(where, "kb_up", r["kb_up"])},
            "hooks": {"vfx": r["vfx"].strip(), "sfx": r["sfx"].strip()},
        })

    # cross-row rules
    for mid, m in moves.items():
        m["hits"].sort(key=lambda h: h["at"])
        hits = m["hits"]
        if not hits and "Grab" not in m["tags"]:
            errors.append(f"{mid}: no hits")
        if hits and abs(hits[0]["at"] - m["startup"]) > 1e-6:
            errors.append(f"{mid}: first hit at {hits[0]['at']} but startup is {m['startup']}")
        if len({h["marker"] for h in hits}) != len(hits):
            errors.append(f"{mid}: duplicate marker names")
        if "feint" in m["windows"] and m["windows"]["feint"]["to"] >= m["startup"]:
            errors.append(f"{mid}: feint window must end before the first hit")
        for c in m["cancels"]:
            if c["window"]["from"] > c["window"]["to"]:
                errors.append(f"{mid}: cancel window from > to")
            for target in c["into"]:
                if target not in moves:
                    errors.append(f"{mid}: cancel into unknown move {target!r}")
    return moves


def lua(v, ind=1):
    pad = "\t" * ind
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else repr(round(v, 4))
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return json.dumps(v)  # JSON string escapes are valid Luau for plain text
    if isinstance(v, list):
        if not v:
            return "{}"
        if all(isinstance(x, (int, float, str)) for x in v):
            return "{ " + ", ".join(lua(x, ind) for x in v) + " }"
        return "{\n" + "".join(f"{pad}\t{lua(x, ind + 1)},\n" for x in v) + pad + "}"
    if isinstance(v, dict):
        if not v:
            return "{}"
        body = ""
        for k in sorted(v):
            key = k if re.fullmatch(r"[A-Za-z_]\w*", k) else f"[{json.dumps(k)}]"
            body += f"{pad}\t{key} = {lua(v[k], ind + 1)},\n"
        return "{\n" + body + pad + "}"
    raise TypeError(type(v))


def vec_records(m):
    """[x, y, z] lists -> { x, y, z } records, matching the Luau Vec3 type."""
    out = json.loads(json.dumps(m))
    for h in out["hits"]:
        for key in ("offset", "size"):
            if key in h["shape"]:
                x, y, z = h["shape"][key]
                h["shape"][key] = {"x": x, "y": y, "z": z}
    return out


def write_luau(moves, path, source):
    lines = ["--!strict",
             f"-- GENERATED by tools/export_moves.py from {source}. Do not edit by hand.",
             "local MoveTypes = require(\"./MoveTypes\")",
             "",
             "local Moves: { [string]: MoveTypes.MoveDef } = {"]
    for mid in sorted(moves):
        lines.append(f"\t{mid} = {lua(vec_records(moves[mid]), 1)},")
    lines += ["}", "", "return Moves", ""]
    text = "\n".join(lines)
    if len(text) >= 200_000:
        errors.append(f"{path.name}: {len(text)} chars; split the module (about 200k practical cap)")
        return
    path.write_text(text, encoding="utf-8", newline="\n")


def flatten(d, prefix=""):
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            yield from flatten(v, key)
        elif isinstance(v, list) and v and isinstance(v[0], dict):
            for i, x in enumerate(v, 1):
                yield from flatten(x, f"{key}[{x.get('marker', i)}]")
        else:
            yield key, v


def patch_notes(old: dict, new: dict) -> list[str]:
    out = []
    for mid in sorted(set(old) | set(new)):
        if mid not in old:
            out.append(f"- **{new[mid]['name']}**: new move")
            continue
        if mid not in new:
            out.append(f"- **{old[mid]['name']}**: removed")
            continue
        a, b = dict(flatten(old[mid])), dict(flatten(new[mid]))
        changes = []
        for key in sorted(set(a) | set(b)):
            if a.get(key) == b.get(key):
                continue
            sign = DIRECTION.get(key.split(".")[-1], 0)
            tag = ""
            if sign and isinstance(a.get(key), float) and isinstance(b.get(key), float):
                tag = " (buff)" if (b[key] - a[key]) * sign > 0 else " (nerf)"
            changes.append(f"{key} {a.get(key)} -> {b.get(key)}{tag}")
        if changes:
            out.append(f"- **{new[mid]['name']}**: " + "; ".join(changes))
    return out


def main():
    data_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    old_path = Path(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[3] == "--old" else None
    moves = load(data_dir)
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_luau(moves, out_dir / "Moves.luau", "data/moves.csv + data/hits.csv")
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    (out_dir / "moves.snapshot.json").write_text(
        json.dumps(moves, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"ok: {len(moves)} moves, {sum(len(m['hits']) for m in moves.values())} hits")
    if old_path:
        old = json.loads(old_path.read_text(encoding="utf-8"))
        print("\n".join(patch_notes(old, moves)) or "no balance changes")


if __name__ == "__main__":
    main()
```

What it guarantees:
- **Fails closed.** Every error is collected with `file:line`, printed, and the exit code is 1 before anything is written.
- **Deterministic.** Keys sorted, whole floats printed as integers, others rounded to 4 places, `\n` line endings. Two runs on the same CSV produced byte-identical `Moves.luau`. **[Ran]**
- **Matches the Luau schema** in [[Move Data Schema]]: vectors become `{ x, y, z }` records in the module but stay arrays in the JSON snapshot.
- **Size guard.** It refuses to write past about 200,000 characters (a practical ModuleScript source cap measured in one production game **[LihFolk]**). Split by kit into child modules before that.
- The validator duplicates part of the Luau `MoveValidator` on purpose. Python catches CSV-shaped errors with line numbers. Luau re-checks the generated result and every live override ([[Validating Move Data at Startup]]).

### Run log (2026-11-05, Python 3 on Windows) [Ran]

Clean export:
```
> python tools/export_moves.py data out
ok: 3 moves, 5 hits
```

Patch notes after editing the sheet (Gale Step cooldown 11 → 12, damage 6 → 5.5, block recovery 0.55 → 0.65; Downburst radius 7 → 8):
```
> python tools/export_moves.py data2 out2 --old out/moves.snapshot.json
ok: 3 moves, 5 hits
- **Downburst**: hits[Hit].shape.radius 7.0 -> 8.0 (buff)
- **Gale Step**: cooldown 11.0 -> 12.0 (nerf); hits[Hit].damage 6.0 -> 5.5 (nerf); recovery.block 0.55 -> 0.65 (nerf)
```

Broken sheet (typo'd tag, startup moved without the hit, a hit row for a move that doesn't exist):
```
> python tools/export_moves.py data3 out3
moves.csv:4: unknown tag 'Parryble'
hits.csv:7: hit for unknown move 'sable_ghost'
sable_gale_step: first hit at 0.3 but startup is 0.35
(exit code 1, nothing written)
```

The generated `Moves.luau` then passed `MoveValidator` and the freeze tests under Lune.

## 4. From diff lines to patch notes

The script prints raw diff lines. Turn them into player-facing notes by hand, keeping the numbers:

| Raw line | Patch note |
|---|---|
| `Gale Step: cooldown 11 -> 12 (nerf); hits[Hit].damage 6 -> 5.5 (nerf); recovery.block 0.55 -> 0.65 (nerf)` | **Gale Step** (nerf): cooldown 11 s → 12 s; damage 6 → 5.5; now −0.45 on block (was −0.35). *Too safe as a starter.* |
| `Downburst: hits[Hit].shape.radius 7 -> 8 (buff)` | **Downburst** (buff): slam radius 7 → 8 studs. |

Tips:
- Translate derived numbers players care about: on-block advantage = blockstun − (remaining active + block recovery) ([[Combat Balancing Numbers]]). Add a `derived` section to the snapshot if you want the script to print them.
- Be specific and give the reason in one short line. An unexplained balance change reads as a stealth nerf, and "bug fixes and improvements" says nothing. **[LihFolk]**
- Changes from live overrides ([[Live Tuning and Balance Configs]]) go into the next patch notes too, when they are folded back into the sheet.
- The `(buff)`/`(nerf)` label is per field. A move with mixed labels needs a human verdict.

## 5. Rojo: two ways to get the data in [Docs]

| Route | What Rojo does | Pros | Cons |
|---|---|---|---|
| Generate `Moves.luau` (this note) | A `.lua`/`.luau` file that isn't `.server`/`.client` becomes a **ModuleScript** | `--!strict` types, GENERATED header, comments | Needs the exporter step |
| Export `moves.json` and sync it | Rojo turns a plain `.json` file (not `.model.json` / `.project.json`) into a **ModuleScript that returns the same structure** | No codegen; the snapshot *is* the module | No type annotation (cast in the registry: `require(MoveData.moves) :: { [string]: MoveTypes.MoveDef }`); JSON arrays for vectors don't match the `{ x, y, z }` type unless the exporter writes records |
| `.toml` | Also becomes a returning ModuleScript (DateTime values turn into strings) | Hand-editable | Same typing issue |
| `.csv` | Becomes a **LocalizationTable**, not data | — | Don't drop move CSVs into a Rojo-synced folder |

Keep `data/` (the CSVs) **outside** the Rojo-synced tree. A CSV inside `src/` would become a LocalizationTable. **[Docs]**

The Rojo v7 sync page lists `.lua` extensions. Current Rojo also accepts `.luau`, which the LihFolk tooling notes use throughout. Check your Rojo version if `.luau` files don't appear. **[Unverified for your version]**

## 6. CI gate [UNTESTED]

```yaml
# .github/workflows/move-data.yml  (UNTESTED sketch)
name: move-data
on: [push, pull_request]
jobs:
  data:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - name: Regenerate and fail if the committed module is stale
        run: |
          python tools/export_moves.py data src/shared/Combat/MoveData
          git diff --exit-code -- src/shared/Combat/MoveData
      - name: Install Lune (pin the version in your toolchain file)
        run: cargo install lune --locked   # slow; a toolchain manager such as Rokit is faster
      - name: Pure data tests
        run: lune run tests/MoveData.spec.luau
```

The `git diff --exit-code` step catches the two classic drifts: someone hand-edited the generated file, or someone edited the CSV and forgot to regenerate. **[LihFolk]** Installing Lune through `cargo` is slow. In a real repo, use the toolchain manager that already pins your Rojo and Lune versions. **[Unverified]**

### Lune instead of Python?
Lune has `@lune/fs` for reading and writing files and `@lune/serde` for encoding and decoding (JSON at least). **[Docs]** A Lune exporter would keep the whole toolchain in Luau and could `require` the real `MoveValidator`. CSV parsing support in serde wasn't confirmed, so you'd parse CSV by hand. Python was used here because it shipped with the machine and its `csv` module handles quoting. **[Unverified for CSV]**

## 7. Without Rojo
If the team edits in Studio only, paste the generated source with a one-shot plugin or command-bar script that **re-reads, backs up, compiles (`loadstring`), clone-requires and only then writes**. That's the LihFolk "one-insert" install gate. Whole-file replacement is fine for a fully generated module, since nobody may hand-edit it anyway. **[LihFolk]**

## Common mistakes
- Hand-editing `Moves.luau` in Studio. The next export wipes it. Edit the sheet.
- One wide sheet with `hit1_*`, `hit2_*`, `hit3_*` columns. Use a hits table.
- Non-deterministic output (unsorted keys, float noise like `0.30000000000000004`). Every export then diffs everything.
- Booleans or numbers as free text ("TRUE", "0,5", "11s"). Parse strictly and reject.
- Trailing spaces in ids or tags. Strip, and reject unknown values.
- Hidden rows used to "disable" moves. They still export. Use a tag or the live kill switch.
- CSVs inside the Rojo tree (they become LocalizationTables).
- Patch notes typed from memory instead of generated from the snapshot diff.
- No stored release snapshot, so there's nothing to diff against.

## Checklist
- [ ] Sheet has stable ids, `#` comment columns, `|` lists, space vectors; exported as UTF-8.
- [ ] `moves.csv` + `hits.csv` in Git, outside the Rojo tree.
- [ ] Exporter validates, fails closed, writes deterministic typed Luau and a JSON snapshot.
- [ ] CI regenerates and fails on diff, then runs the Lune spec.
- [ ] Release snapshot stored; patch notes start from the diff.
- [ ] Module size watched; split by kit before about 200k characters.

## Sources
- [Rojo v7: Sync details](https://rojo.space/docs/v7/sync-details/) (JSON/TOML to ModuleScript, CSV to LocalizationTable, `.model.json`, `.meta.json`)
- [Lune: roblox library](https://lune-org.github.io/docs/api-reference/roblox) (and the fs/serde examples on that page)
- [Unreal Engine: Data Driven Gameplay Elements](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine) (the same sheet → CSV → typed table → reimport loop)
- LihFolk Vault V2: Data and Config Pipeline - Spreadsheets to Game (stages, typed columns, deterministic generation, 200k cap, one-insert install, read-back); Patch Notes and Player Communication; Code Pipeline - Rojo Git and CI
- Run log: `export_moves.py` and the sample CSVs above, Python 3, 2026-11-05

Related: [[Move Data Schema]] · [[Validating Move Data at Startup]] · [[Live Tuning and Balance Configs]] · [[Move Sheet Template]] · [[Power Budget and Kit Balancing]] · [[Combat Systems MOC]]

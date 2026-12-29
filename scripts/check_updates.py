#!/usr/bin/env python3
"""Show what changed in the official Roblox docs since the last check.

    python3 -I scripts/check_updates.py           # report only
    python3 -I scripts/check_updates.py --save    # report, then remember today's state

Reads two public files from create.roblox.com. Also lists own vault notes whose code uses an old API.
Blender and FiveM are not fetched: their release pages are in the README.
"""
import datetime
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / "docs/research/official-docs-snapshot.json"
BASE = "https://create.roblox.com/docs/"
OLD_API = {
    "task library, not wait/spawn/delay": r"(?<![\w.:])(wait|spawn|delay)\(",
    "mover constraints, not Body* movers": r"Instance\.new\([\"']Body(Velocity|Gyro|Position|Force|AngularVelocity|Thrust)",
    "Animator:LoadAnimation, not Humanoid": r"[Hh]umanoid:LoadAnimation\(",
}


def fetch(name: str) -> str:
    # curl, because python.org installs on macOS have no certificates until set up by hand
    done = subprocess.run(["curl", "-sSfL", "--max-time", "30", BASE + name], capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        sys.exit(f"Could not read {BASE + name}: {done.stderr.strip()}")
    return done.stdout


def current() -> dict:
    pages = sorted(set(re.findall(r"\]\((?:https://create\.roblox\.com)?/docs/(en-us/[^)#?]+?\.md)\)", fetch("llms.txt"))))
    features = {f["id"]: f"{f.get('releasedAt', '?')} {f.get('status', '?')}: {f['name']}"
                for f in json.loads(fetch("best-practices.json"))["features"]}
    if not pages or not features:
        sys.exit("The official files changed shape: nothing was read. Update this script.")
    return {"checked": datetime.date.today().isoformat(), "features": features, "pages": pages}


def old_api_notes() -> list:
    found = []
    for note in sorted((ROOT / "vault").rglob("*.md")):
        if {".plugins", "11 LihFolk V2"} & set(note.parts):
            continue
        code = "\n".join(re.findall(r"^```lua[u]?\n(.*?)^```", note.read_text(encoding="utf-8"), re.M | re.S))
        code = re.sub(r"--.*", "", code)
        found += [f"{note.relative_to(ROOT)}: {why}" for why, pattern in OLD_API.items() if re.search(pattern, code)]
    return found


def main() -> None:
    now = current()
    old = json.loads(SNAPSHOT.read_text(encoding="utf-8")) if SNAPSHOT.exists() else None
    if old:
        print(f"Changes since {old['checked']}:")
        for title, items in [
            ("New features", [now["features"][k] for k in now["features"] if k not in old["features"]]),
            ("Changed features", [now["features"][k] for k in now["features"] if old["features"].get(k, now["features"][k]) != now["features"][k]]),
            ("New pages", sorted(set(now["pages"]) - set(old["pages"]))),
            ("Removed pages", sorted(set(old["pages"]) - set(now["pages"]))),
        ]:
            print(f"\n{title}: {len(items)}")
            for item in items:
                print("  " + item)
    else:
        print(f"No snapshot yet: {len(now['pages'])} pages and {len(now['features'])} features read.")
    notes = old_api_notes()
    print(f"\nOwn notes with old APIs: {len(notes)}")
    for line in notes:
        print("  " + line)
    if "--save" in sys.argv:
        SNAPSHOT.write_text(json.dumps(now, indent=1) + "\n", encoding="utf-8")
        print(f"\nSaved {SNAPSHOT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

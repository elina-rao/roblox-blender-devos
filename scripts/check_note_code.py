#!/usr/bin/env python3
"""Compile the Luau blocks marked `-- check:` in own vault notes, and run those marked `check: run`."""
import pathlib
import re
import subprocess
import sys
import tempfile

vault = pathlib.Path(__file__).resolve().parent.parent / "vault"
blocks = failed = 0
with tempfile.TemporaryDirectory() as tmp:
    for note in sorted(vault.rglob("*.md")):
        if {".plugins", "11 LihFolk V2"} & set(note.parts):
            continue
        for code in re.findall(r"^```luau\n(.*?)^```", note.read_text(encoding="utf-8"), re.M | re.S):
            mode = re.search(r"^-- check: (run|compile)$", code, re.M)
            if not mode:
                continue
            blocks += 1
            source = pathlib.Path(tmp) / f"block{blocks}.luau"
            source.write_text(code, encoding="utf-8")
            tool = ["luau"] if mode[1] == "run" else ["luau-compile", "--null"]
            result = subprocess.run([*tool, str(source)], capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            if result.returncode:
                failed += 1
                print(f"{note.relative_to(vault)}:\n{result.stdout}{result.stderr}")
print(f"{blocks} note code blocks, {failed} failed")
sys.exit(1 if failed or not blocks else 0)

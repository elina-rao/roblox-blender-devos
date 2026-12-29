#!/usr/bin/env python3
"""Install the Dev OS skills without a plugin: write them into your Claude Code or Codex skills folder.

    python3 scripts/install.py                  # into ~/.claude/skills
    python3 scripts/install.py --codex          # into ~/.agents/skills, for Codex
    python3 scripts/install.py --target DIR     # somewhere else
    python3 scripts/install.py --remove         # take them out again

Keep this folder where it is afterwards: the skills read the vault from here. Run again after moving or updating it.
Only SKILL.md files that this script wrote are replaced or removed. A skill of yours with the same name is left alone,
and if you edited an installed SKILL.md it is renamed to SKILL.md.backup first. Other files are never touched.
"""
import argparse
import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = "<!-- installed by roblox-blender-devos scripts/install.py"
STAMP = re.compile(re.escape(MARK) + r" ([0-9a-f]{16}) -->")


def digest(text: str) -> str:
    return hashlib.sha256(STAMP.sub(MARK + " -->", text).encode()).hexdigest()[:16]


def build(source: pathlib.Path) -> str:
    head, frontmatter, body = source.read_text(encoding="utf-8").split("---", 2)
    note = f"\n{MARK} -->\n**Dev OS root for this installation: `{ROOT}`.** Read every relative path below from that folder.\n"
    text = head + "---" + frontmatter + "---" + note + body
    return text.replace(MARK + " -->", f"{MARK} {digest(text)} -->", 1)


def backup(file: pathlib.Path) -> None:
    number, spare = 1, file.with_name(file.name + ".backup")
    while spare.exists():
        number += 1
        spare = file.with_name(f"{file.name}.backup{number}")
    file.rename(spare)
    print(f"         your edited copy is kept as {spare}")


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    place = parser.add_mutually_exclusive_group()
    place.add_argument("--target", type=pathlib.Path, default=pathlib.Path.home() / ".claude/skills")
    place.add_argument("--codex", dest="target", action="store_const", const=pathlib.Path.home() / ".agents/skills")
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args(argv)
    skipped = 0
    for source in sorted((ROOT / ".claude/skills").glob("*/SKILL.md")):
        name = source.parent.name
        folder = args.target / name
        file = folder / "SKILL.md"
        old = file.read_text(encoding="utf-8", errors="replace") if file.is_file() else None
        stamp = STAMP.search(old or "")
        if folder.is_symlink() or file.is_symlink() or (folder.exists() and not stamp):
            print(f"skipped  {name}: something of yours is already there")
            skipped += 1
            continue
        if args.remove:
            if not stamp:
                print(f"absent   {name}")
                continue
            print(f"removed  {name}")
            if stamp[1] != digest(old):
                backup(file)
            else:
                file.unlink()
            if not any(folder.iterdir()):
                folder.rmdir()
            continue
        text = build(source)
        if stamp and old != text and stamp[1] != digest(old):
            backup(file)
        folder.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        print(f"installed  {name}")
    if not args.remove:
        print(f"\nSkills are in {args.target}. Start a new session to use them.")
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Install the Dev OS skills without /plugin: copy them into your Claude Code skills folder.

    python3 scripts/install.py                  # into ~/.claude/skills
    python3 scripts/install.py --target DIR     # somewhere else
    python3 scripts/install.py --remove         # take them out again

Keep this folder where it is afterwards: the skills read the vault from here. Run again after moving or updating it.
A skill of yours with the same name is never touched.
"""
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = "<!-- installed by roblox-blender-devos scripts/install.py -->"


def main(args: list) -> int:
    target = pathlib.Path(args[args.index("--target") + 1] if "--target" in args else pathlib.Path.home() / ".claude/skills")
    skipped = 0
    for source in sorted((ROOT / ".claude/skills").iterdir()):
        skill = source / "SKILL.md"
        if not skill.is_file():
            continue
        dest = target / source.name
        ours = dest.is_dir() and not dest.is_symlink() and (dest / "SKILL.md").is_file() and MARK in (dest / "SKILL.md").read_text(encoding="utf-8")
        if (dest.exists() or dest.is_symlink()) and not ours:
            print(f"skipped  {source.name}: a skill with that name is already there")
            skipped += 1
            continue
        if ours:
            shutil.rmtree(dest)
        if "--remove" in args:
            print(f"removed  {source.name}" if ours else f"absent   {source.name}")
            continue
        shutil.copytree(source, dest)
        head, frontmatter, body = skill.read_text(encoding="utf-8").split("---", 2)
        note = f"\n{MARK}\n**Dev OS root for this installation: `{ROOT}`.** Read every relative path below from that folder.\n"
        (dest / "SKILL.md").write_text(head + "---" + frontmatter + "---" + note + body, encoding="utf-8")
        print(f"installed  {source.name}")
    if "--remove" not in args:
        print(f"\nSkills are in {target}. Start a new Claude Code session to use them.")
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

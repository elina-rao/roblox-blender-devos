#!/usr/bin/env python3
"""install.py must never lose a file the user made or changed."""
import contextlib
import io
import pathlib
import tempfile

import install

with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    target = pathlib.Path(tmp) / "skills with space"
    (target / "vault-research").mkdir(parents=True)
    (target / "vault-research/SKILL.md").write_text("mine")
    assert install.main(["--target", str(target)]) == 1
    assert (target / "vault-research/SKILL.md").read_text() == "mine"
    edited, extra = target / "building-design/SKILL.md", target / "building-design/notes.md"
    edited.write_text(edited.read_text(encoding="utf-8") + "my line\n", encoding="utf-8")
    extra.write_text("keep")
    install.main(["--target", str(target)])
    assert "my line" in edited.with_name("SKILL.md.backup").read_text(encoding="utf-8") and extra.read_text() == "keep"
    assert "my line" not in edited.read_text(encoding="utf-8")
    edited.write_text(edited.read_text(encoding="utf-8") + "second\n", encoding="utf-8")
    install.main([f"--target={target}", "--remove"])
    assert "second" in edited.with_name("SKILL.md.backup2").read_text(encoding="utf-8") and extra.exists()
    assert not (target / "luau-engineering").exists()
    assert (target / "vault-research/SKILL.md").read_text() == "mine"
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    real, pathlib.Path.home = pathlib.Path.home, classmethod(lambda cls: cls(tmp))
    assert install.main(["--codex"]) == 0 and install.main([]) == 0
    pathlib.Path.home = real
    for folder in (".agents/skills", ".claude/skills"):
        assert "**Dev OS root for this installation:" in (pathlib.Path(tmp) / folder / "vault-research/SKILL.md").read_text(encoding="utf-8")
for bad in (["--codex", "--target", "x"], ["--help"], ["--dry-run"], ["--target"], ["--targ", "x"]):
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            install.main(bad)
    except SystemExit:
        continue
    raise AssertionError(f"{bad} installed something")
print("install.py tests passed")

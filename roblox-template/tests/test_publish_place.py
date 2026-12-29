#!/usr/bin/env python3
"""Tests scripts/publish_place.py against a local stand-in for Roblox. Nothing leaves this computer."""
import http.server
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading

SCRIPT = pathlib.Path(__file__).parent.parent / "scripts" / "publish_place.py"
seen: list = []


class Roblox(http.server.BaseHTTPRequestHandler):
    polls = 0

    def answer(self, code: int, data: dict) -> None:
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_PATCH(self) -> None:
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if self.headers["x-api-key"] != "test-key":
            return self.answer(403, {"message": "no permission"})
        seen.append((self.path, body))
        self.answer(200, {"path": "operations/one"})

    def do_GET(self) -> None:
        Roblox.polls += 1
        if Roblox.polls % 3:
            return self.answer(200, {"path": "operations/one", "done": False})
        path, body = seen[-1]
        if b"BROKEN" in body:
            return self.answer(200, {"done": True, "error": {"message": "bad file"}})
        live = b'"published": true' in body
        self.answer(200, {"done": True, "response": {"path": "assets/1", "revisionId": "7", "isPublished": live}})

    def log_message(self, *_: object) -> None:
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Roblox)
threading.Thread(target=server.serve_forever, daemon=True).start()
with tempfile.TemporaryDirectory() as tmp:
    good, broken = pathlib.Path(tmp, "a.rbxl"), pathlib.Path(tmp, "b.rbxl")
    good.write_bytes(b"\x89place\r\n\x00")
    broken.write_bytes(b"BROKEN")

    def run(*args: str, key: str | None = "test-key") -> tuple[int, str]:
        env = {k: v for k, v in os.environ.items() if k != "ROBLOX_API_KEY"} | ({"ROBLOX_API_KEY": key} if key else {})
        api = f"http://127.0.0.1:{server.server_port}"
        done = subprocess.run([sys.executable, "-I", str(SCRIPT), "--api", api, *args], env=env, capture_output=True, encoding="utf-8")
        assert "test-key" not in done.stdout + done.stderr, "the key must never be printed"
        return done.returncode, done.stdout + done.stderr

    assert run("1", str(good)) == (0, "Version 7 saved, not live.\n")
    assert seen[-1][0] == "/assets/1" and good.read_bytes() in seen[-1][1], "the file arrives unchanged"
    assert run("1", str(good), "--publish") == (0, "Version 7 is live.\n")
    count = len(seen)
    for args, key, words in (
        (("1", str(good)), None, "Set ROBLOX_API_KEY"),
        (("1", str(good)), "wrong", "403"),
        (("1", str(pathlib.Path(tmp, "none.rbxl"))), "test-key", "Not a .rbxl"),
    ):
        code, text = run(*args, key=key)
        assert code and words in text, text
    assert len(seen) == count, "nothing was uploaded in the failing cases"
    code, text = run("1", str(broken), "--publish")
    assert code and "bad file" in text, text
print("publish_place: all tests passed")

#!/usr/bin/env python3
"""Run the README steps in the real Claude Code and Codex programs, without a login and without a model.

    python3 scripts/test_portability.py claude codex     # needs `claude` and `codex` on PATH, and the tag v1.0.0

A fake model server on this computer records what each program sends, and answers once with a command to run.
So this proves: install, update from 1.0.0, skills and session-start hint reach the model, and the vault search
runs through the program's own command tool with the user's own notes. It does not prove what a real model does.
Everything is written to a temporary folder; your own Claude Code and Codex settings are not used or changed.
Only committed files are tested.
"""
import http.server
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO, PLUGIN, MARKET = "elina-rao/roblox-blender-devos", "roblox-devos", "roblox-blender-devos"
HINT = "Roblox Dev OS (roblox-devos plugin) is installed"
SKILLS = sorted(p.parent.name for p in (ROOT / ".claude/skills").glob("*/SKILL.md"))
VERSION = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
TOPICS = [p["name"] for p in json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["plugins"] if p["name"] != PLUGIN]
failures = 0


def report(ok: bool, what: str, detail: object = "") -> None:
    global failures
    failures += not ok
    print(("ok      " if ok else "FAILED  ") + what + ("" if ok else f"\n        {str(detail)[-1500:]}"), flush=True)


def git(*args: str, cwd: pathlib.Path = ROOT) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, encoding="utf-8").stdout.strip()


class Model(http.server.ThreadingHTTPServer):
    """Answers the first request that offers a command tool with `command`, and every other one with an error that ends the run."""

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), Handler)
        self.command, self.seen, self.sent = "", [], False
        threading.Thread(target=self.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server_port}"


def claude_events(command: str, tools: list) -> list:
    name = next(t for t in ("Bash", "PowerShell") if t in tools)
    call = json.dumps({"command": command, "description": "Search the vault"})
    return [
        {"type": "message_start", "message": {"id": "m1", "type": "message", "role": "assistant", "model": "fake", "content": [],
                                              "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}},
        {"type": "content_block_start", "index": 0, "content_block": {"type": "tool_use", "id": "toolu_1", "name": name, "input": {}}},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "input_json_delta", "partial_json": call}},
        {"type": "content_block_stop", "index": 0},
        {"type": "message_delta", "delta": {"stop_reason": "tool_use", "stop_sequence": None}, "usage": {"output_tokens": 1}},
        {"type": "message_stop"},
    ]


def codex_events(command: str) -> list:
    code = f"const r = await tools.exec_command({json.dumps({'cmd': command, 'yield_time_ms': 30000})}); text(r);"
    return [
        {"type": "response.created", "response": {"id": "r1"}},
        {"type": "response.output_item.done", "output_index": 0,
         "item": {"type": "custom_tool_call", "id": "ctc_1", "call_id": "call_1", "name": "exec", "input": code, "status": "completed"}},
        {"type": "response.completed", "response": {"id": "r1", "usage": {
            "input_tokens": 1, "input_tokens_details": None, "output_tokens": 1, "output_tokens_details": None, "total_tokens": 2}}},
    ]


class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        text = self.rfile.read(int(self.headers.get("content-length", 0))).decode("utf-8", "replace")
        self.server.seen.append(text)
        events = []
        if not self.server.sent and self.server.command:
            if self.path.startswith("/v1/responses"):
                events = codex_events(self.server.command)
            elif self.path.startswith("/v1/messages"):
                tools = [t.get("name") for t in json.loads(text).get("tools", [])]
                if {"Bash", "PowerShell"} & set(tools) and HINT in text:  # not a side request
                    events = claude_events(self.server.command, tools)
        self.server.sent |= bool(events)
        if events:
            body = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()
        else:
            body = b'{"type":"error","error":{"type":"invalid_request_error","message":"end of test"}}'
        self.send_response(200 if events else 400)
        self.send_header("content-type", "text/event-stream" if events else "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        self.send_error(404)

    def log_message(self, *args: object) -> None:
        pass


def test(app: str, tmp: pathlib.Path) -> None:
    program = shutil.which(app)
    if not program:
        return report(False, f"{app}: not on PATH")
    model, home, game = Model(), tmp / f"{app} home", tmp / f"{app} my game"
    home.mkdir()
    game.mkdir()
    notes = tmp / "my vault" / "My Notes"
    # The README commands name the GitHub repo. This sends them to a local copy that starts at release 1.0.0.
    github = tmp / f"{app}.git"
    git("clone", "-q", "--bare", str(ROOT), str(github))
    head = git("rev-parse", "HEAD")
    git("symbolic-ref", "HEAD", "refs/heads/main", cwd=github)
    git("update-ref", "refs/heads/main", git("rev-parse", "v1.0.0^{commit}"), cwd=github)
    rules = "".join(f'\tinsteadOf = {u}\n' for u in (f"https://github.com/{REPO}.git", f"https://github.com/{REPO}", f"git@github.com:{REPO}.git"))
    (tmp / f"{app}.gitconfig").write_text(f'[url "{github.as_uri().replace("%20", " ")}"]\n{rules}[protocol "file"]\n\tallow = always\n[core]\n\tlongpaths = true\n', encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not re.match(r"(?i)(claude|codex|anthropic|openai|devos)", k)}
    env |= {"GIT_CONFIG_GLOBAL": str(tmp / f"{app}.gitconfig"), "CLAUDE_CONFIG_DIR": str(home), "CODEX_HOME": str(home),
            "ANTHROPIC_BASE_URL": model.url, "ANTHROPIC_API_KEY": "not-a-key", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}

    def run(*args: str) -> subprocess.CompletedProcess:
        try:
            return subprocess.run([program, *args], cwd=game, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, encoding="utf-8", errors="replace", timeout=240)
        except subprocess.TimeoutExpired as error:
            return subprocess.CompletedProcess(args, 124, f"timed out: {error.stdout}")

    def installed() -> list:
        return sorted(p.parent.parent.name for p in home.glob(f"plugins/cache/{MARKET}/{PLUGIN}/*/.claude-plugin/plugin.json"))

    if app == "codex":
        (home / "config.toml").write_text(
            f'model_provider = "fake"\n[model_providers.fake]\nname = "fake"\nbase_url = "{model.url}/v1"\nwire_api = "responses"\n'
            f"[projects.{json.dumps(str(game.resolve()))}]\ntrust_level = \"trusted\"\n", encoding="utf-8")
    print(f"        {app} {run('--version').stdout.strip()}, Python {sys.version.split()[0]}, {sys.platform}")
    one = run("plugin", "marketplace", "add", REPO)
    two = run("plugin", "install" if app == "claude" else "add", f"{PLUGIN}@{MARKET}")
    report(installed() == ["1.0.0"], f"{app}: install 1.0.0 with the README commands", one.stdout + two.stdout + str(installed()))

    git("update-ref", "refs/heads/main", head, cwd=github)
    if app == "claude":
        one, two = run("plugin", "marketplace", "update", MARKET), run("plugin", "update", f"{PLUGIN}@{MARKET}")
    else:
        one, two = run("plugin", "marketplace", "upgrade", MARKET), run("plugin", "add", f"{PLUGIN}@{MARKET}")
    report(VERSION in installed(), f"{app}: update to {VERSION} with the README commands", one.stdout + two.stdout + str(installed()))

    for topic in TOPICS:
        run("plugin", "install" if app == "claude" else "add", f"{topic}@{MARKET}")

    # Own notes, set up as in the README. Claude's setting is passed as a file: the trust question needs a person.
    tool = home / f"plugins/cache/{MARKET}/{PLUGIN}/{VERSION}/vault/_tools/vault.py"
    if app == "claude":
        settings = game / "settings.json"
        settings.write_text(json.dumps({"env": {"DEVOS_MY_NOTES": notes.as_posix()}, "permissions": {"allow": ["Bash", "PowerShell"]}}), encoding="utf-8")
        args = ["-p", "hi", "--model", "sonnet", "--settings", str(settings)]
    else:
        (game / ".codex").mkdir()
        (game / ".codex/config.toml").write_text(f"[shell_environment_policy]\nset = {{ DEVOS_MY_NOTES = {json.dumps(notes.as_posix())} }}\n", encoding="utf-8")
        args = ["exec", "--skip-git-repo-check", "--ephemeral", "--dangerously-bypass-hook-trust", "-s", "read-only", "hi"]
        if os.name == "nt" and os.environ.get("CI"):  # throwaway machine without Codex's Windows sandbox: nobody is there to approve the command
            args[args.index("-s"):args.index("-s") + 2] = ["--dangerously-bypass-approvals-and-sandbox"]
    python = "python3" if os.name != "nt" else "python"
    model.command = f'{python} -I "{tool.as_posix()}" search "session lock" -k 2'
    out = run(*args).stdout
    first = next((t for t in model.seen if HINT in t), "")
    report(bool(first), f"{app}: the session-start hint reaches the model", out)
    everything = "\n".join(model.seen)
    names = [f"{PLUGIN}:{s}" for s in SKILLS] + [f"{t}:{t}" for t in TOPICS]
    missing = [n for n in names if n not in everything.replace(HINT, "")]
    report(not missing, f"{app}: all {len(SKILLS)} skills and {len(TOPICS)} topic plugins are offered to the model", missing)
    last = model.seen[-1] if model.sent and model.seen else ""
    report("47 studs" in last and "YOUR NOTE" in last, f"{app}: its command tool runs the vault search and finds the user's own note", out + last[-1200:])
    report("[status: " in last.replace("[status: YOUR NOTE]", ""), f"{app}: the same search finds a note in the vault", last[-1200:])
    model.shutdown()


def main(apps: list) -> int:
    if not apps or set(apps) - {"claude", "codex"}:
        print(__doc__)
        return 2
    with tempfile.TemporaryDirectory(prefix="dev os ", ignore_cleanup_errors=True) as name:
        tmp = pathlib.Path(name).resolve()
        own = tmp / "my vault" / "My Notes"
        own.mkdir(parents=True)
        (own / "Båt.md").write_text("A session lock test note: the rescue boat does 47 studs per second.", encoding="utf-8")
        for app in apps:
            test(app, tmp)
    print("ALL PASSED" if not failures else f"{failures} FAILED")
    return bool(failures)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))

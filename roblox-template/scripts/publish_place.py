#!/usr/bin/env python3
"""Upload a built place file to Roblox with Open Cloud (Assets API) and wait for the result.

  ROBLOX_API_KEY=... python3 scripts/publish_place.py <place id> game.rbxl            save a version, players see nothing
  ROBLOX_API_KEY=... python3 scripts/publish_place.py <place id> game.rbxl --publish  make it live for players

The key comes from the environment only. Give it one game and one permission: universe-places:write to save,
universe:publish to publish.
"""
import argparse
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request
import uuid

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("place_id", type=int)
parser.add_argument("file", type=pathlib.Path)
parser.add_argument("--publish", action="store_true", help="make this version live for players")
parser.add_argument("--api", default="https://apis.roblox.com/assets/v1", help=argparse.SUPPRESS)  # for the test
args = parser.parse_args()

key = os.environ.get("ROBLOX_API_KEY")
if not key:
    sys.exit("Set ROBLOX_API_KEY first.")
kinds = {".rbxl": "application/octet-stream", ".rbxlx": "application/xml"}
if args.file.suffix not in kinds or not args.file.is_file():
    sys.exit(f"Not a .rbxl or .rbxlx file: {args.file}")


def call(method: str, path: str, body: bytes | None = None, kind: str | None = None) -> dict:
    headers = {"x-api-key": key} | ({"Content-Type": kind} if kind else {})
    request = urllib.request.Request(f"{args.api}/{path}", data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=120) as answer:
            return json.load(answer)
    except urllib.error.HTTPError as error:
        sys.exit(f"Roblox answered {error.code}: {error.read().decode(errors='replace')[:500]}")
    except urllib.error.URLError as error:
        sys.exit(f"Could not reach Roblox: {error.reason}")


mark = uuid.uuid4().hex
fields = json.dumps({"assetId": args.place_id, "assetType": "Place", "published": args.publish})
body = (
    f'--{mark}\r\nContent-Disposition: form-data; name="request"\r\n\r\n{fields}\r\n'
    f'--{mark}\r\nContent-Disposition: form-data; name="fileContent"; filename="place{args.file.suffix}"\r\n'
    f"Content-Type: {kinds[args.file.suffix]}\r\n\r\n"
).encode() + args.file.read_bytes() + f"\r\n--{mark}--\r\n".encode()

operation = call("PATCH", f"assets/{args.place_id}", body, f"multipart/form-data; boundary={mark}")
for _ in range(60):
    if operation.get("done"):
        break
    time.sleep(2 if "127.0.0.1" not in args.api else 0.01)
    operation = call("GET", operation["path"])
else:
    sys.exit(f"Still not done after two minutes. Look it up: {operation['path']}")
if "error" in operation:
    sys.exit(f"Roblox refused the file: {operation['error'].get('message')}")
result = operation["response"]
if bool(result.get("isPublished")) != args.publish:
    sys.exit(f"Uploaded as version {result.get('revisionId')}, but published is {result.get('isPublished')}")
print(f"Version {result['revisionId']} {'is live' if args.publish else 'saved, not live'}.")

# Studio MCP Connection Checklist

Status: **documented, not yet run as a checklist** (proposal P3, approved 2026-12-15).
A connection did work on 2026-12-14 (`docs/reports/MAC_DEVELOPMENT_ENVIRONMENT_REPORT.md`). This checklist was written afterwards from that run. It does not claim any new connection. Mark it `tested` only after it has been followed start to finish in a real session.

Rules that apply: ADR-09 (official Roblox Studio MCP only, test places only) and the approval list in `CLAUDE.md` (writing to a live place needs the user's approval).

## Before connecting

1. Roblox Studio is installed (`/Applications/RobloxStudio.app`).
2. The user opens Studio by hand and signs in. On 2026-12-14, `open -a RobloxStudio` from the shell did not leave Studio running: only the `StudioMCP` helper processes stayed.
3. Open a **test place**, never a live game.
4. Studio's setting that lets MCP clients connect is on. The setting's exact name and menu: NEEDS VERIFICATION against official Roblox documentation the next time this is run.

## Check the connection (read-only first)

5. `list_roblox_studios` lists one Studio. If the list is empty, Studio is not running or has no place open. A running `StudioMCP` process alone does not mean Studio is connected.
6. `get_studio_state` names the expected test place.
7. Only then make any change, and only in the test place.

## Record the result

8. Add a row to `docs/reports/VERIFICATION_REPORT.md`: date, Studio version, the steps that passed, the step that failed.
9. If a step here was wrong or missing, correct this file, and change its status only once a full run has passed.

## If it fails

| Symptom | First thing to check |
|---|---|
| `list_roblox_studios` is empty | Studio open, signed in, and a place open (steps 2 and 3) |
| Studio is open but still not listed | The MCP setting (step 4); restart Studio |
| Tools are missing in Claude | The MCP server is enabled for this Claude session |

Users in community help threads report the same kind of connection trouble (CREATOR CLAIM, `docs/mission/CROSS_COMMUNITY_SYNTHESIS.md` F8).

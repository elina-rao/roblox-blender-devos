# Security policy

## Reporting

Report a vulnerability through GitHub's private reporting: the repository's "Security" tab, then "Report a vulnerability". Please do not post it in a public issue. If that option is not shown, open an issue that says only "security contact needed", with no details.

## What counts

- Secrets or personal data committed to the repo.
- Example Luau code in `roblox-template/` that lets a client bypass server checks.
- Scripts in `scripts/` or `blender/` that run or delete things you did not expect.
- Skills or hook text that could make an agent act on instructions found in notes or downloads.

## Out of scope

Notes marked `status: untested` are guidance, not proven code. The vendored `vault/11 LihFolk V2` is third-party; report its problems upstream as well.

## Supported versions

Only the latest release and `main`.

## Handling third-party content

Downloads and community material are treated as untrusted data. They are inspected as files and never run. See `CLAUDE.md` rule 5 and `docs/mission/MISSION_STATUS.md`.

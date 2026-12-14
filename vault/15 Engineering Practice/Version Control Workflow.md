---
title: Version Control Workflow
date: 2026-12-13
tags: [git, rojo, version-control, workflow]
status: untested
---

# Version Control Workflow

Two layers protect a Roblox project: Studio's own history and external source control for scripts.

- **Studio side:** Team Create and Version History ([[Team Create and Collaboration]], [[Version History and Backups]]).
- **Code side:** keep scripts in files with Rojo and Git ([[External Tooling - Rojo Wally Selene StyLua]], [[Git and Source Control for Roblox]], [[Code Pipeline - Rojo Git and CI]]).
- **Releases:** [[Build Test and Release Pipeline]] and [[Release and Rollback Runbook]].

## Suggested habits

1. Small commits with clear messages; one system per branch.
2. Never commit credentials, API keys or cookies.
3. Tag every published version and record what was tested ([[Release Record]]).
4. Keep a rollback plan before each publish.

> [!planned] Status on this machine
> Git and Python are not installed on this PC at the time of writing. Install them before using the commands above, and run `python _tools/build_plugins.py` after editing vault notes (see [[System Documentation]]).

Links: [[Engineering Practice MOC]] · [[00 Home]]

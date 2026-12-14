---
title: Luau Engineering Standards
date: 2026-12-13
tags: [luau, standards, architecture]
status: untested
---

# Luau Engineering Standards

House rules for Luau in Filhao projects. They summarise good practice and point to the detailed notes; adapt them per project.

## Structure

- One responsibility per ModuleScript; services on the server, controllers on the client ([[Project Architecture and Frameworks]]).
- Shared code in `ReplicatedStorage`, server secrets and logic in `ServerScriptService` or `ServerStorage`. Anything on the client can be read by an exploiter.
- Use `--!strict` for new modules and annotate public function signatures.
- Use `task.spawn`, `task.wait`, `task.delay` instead of the deprecated `spawn`/`wait`.

## Networking

- Server-authoritative: the client sends intent, the server validates and decides ([[Networking and Remotes]]).
- Validate type, range, state, cooldown and permission on every remote ([[RemoteEvents RemoteFunctions and Unreliable Remotes]]).

## Data

- Load once per session, save on change and on leave, handle `BindToClose`, use session locking ([[Session Locking and Profile Libraries]]).

## Style

- Names: PascalCase for modules and types, camelCase for locals and functions, UPPER_SNAKE for constants.
- No magic numbers; configuration in a module.
- Comment the *why*. Mark unproven code `status: untested` in its note.

## Before merging

- [ ] Strict mode clean (analyze in Studio or the LihFolk `audit` command)
- [ ] Remotes validated ([[Security Review Checklist]])
- [ ] Tested per [[QA and Testing Practice]]

Links: [[Engineering Practice MOC]] · [[00 Home]]

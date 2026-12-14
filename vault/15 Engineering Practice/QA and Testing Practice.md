---
title: QA and Testing Practice
date: 2026-12-13
tags: [qa, testing, quality]
status: untested
---

# QA and Testing Practice

A practical testing ladder. Each level is something you actually run; record outcomes in a *Test Report* note, never as an assumption.

## Levels

1. **Static checks:** strict-mode analysis and a read-through of changed code.
2. **Single-player run:** Play and Run modes ([[Testing Modes - Play Run and Multi-Client]]).
3. **Multi-client:** at least two clients plus a server to check replication, ownership and races ([[Multi-Client and Device Playtesting Protocols]]).
4. **Streaming on:** force stream-out to catch nil bugs ([[StreamingEnabled QA - Forcing Stream-Out to Catch Nil Bugs]]).
5. **Device pass:** a real low-end phone, and gamepad if supported ([[Mobile and Low-End Optimization]]).
6. **Abuse tests:** fuzz your own remotes ([[Testing Your Own Remotes - Fuzzing and Abuse Tests]]).
7. **Persistence tests:** join, change, leave, rejoin; shutdown a server mid-session ([[Debugging DataStore Problems]]).
8. **Soak test:** long session, many clients ([[Load and Soak Testing Servers - Long Sessions and Many Clients]]).

Automated tests: [[Automated Testing with TestEZ and Jest-Lua]] for pure logic modules.

## Bug handling

Use the *Bug Report* template: reproduction steps, expected vs actual, severity, evidence. Fix, then re-run the same steps and note the result. Use [[Debugging Start Here]] to isolate.

## Release gate

Use [[Release and Rollback Runbook]] and the worksheet [[Release Record]]. Do not publish without a recorded pass on levels 3, 5 and 7 for the changed systems.

Links: [[Engineering Practice MOC]] · [[00 Home]]

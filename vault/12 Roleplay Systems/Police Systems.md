---
title: Police Systems
date: 2026-12-13
tags: [roleplay, police, design]
status: untested
---

# Police Systems

Original design guidance for a police department in a Roblox RP game. Nothing here has been built or tested; verify each system in Studio with at least two clients (see [[QA and Testing Practice]]).

## Core loop

Patrol → dispatch call or self-initiated stop → interaction (check ID, search, cuff) → outcome (warn, fine, arrest, release) → record in the [[MDT and Dispatch]] system.

## Systems to design

| System | Key decisions | Server must own |
|---|---|---|
| Duty and loadout | On/off duty toggle, uniform, tool set per rank | Who is on duty, which tools they hold |
| Interactions | Check ID, frisk, cuff, escort, put in vehicle | Range and line-of-sight checks, target state |
| Arrest and jail | Booking, timer, release, escape rules | Sentence timer, location, release |
| Fines and records | Fine amounts, record visibility | Money changes and record writes |
| Evidence | Item bagging, storage, chain of custody | Item ownership and state |
| Wanted level | Triggers, decay, who can see it | Wanted value ([[Police Chases and Wanted Levels]]) |
| Radio and sirens | Channels, lights, siren, speed rules | Channel membership |

## Rules that prevent most abuse

1. Every action (cuff, search, fine) is a server-validated request: check the actor is on duty, has the rank, the target is within range and not already in a conflicting state. See [[RemoteEvents RemoteFunctions and Unreliable Remotes]] and [[Rate Limiting and Abuse Prevention]].
2. Keep a state machine per player (free, cuffed, escorted, jailed) so two officers cannot create contradictory states.
3. Persist jail time and records with the data patterns in [[Session Locking and Profile Libraries]] so leaving the game does not clear a sentence.
4. Log every arrest, fine and release with actor, target and time. See [[Admin Commands Done Safely - Permissions and Audit Logs]].
5. Power abuse is a social problem too: give moderators a way to review reports ([[Community and Moderation Start Here]]).

## Rank sketch

Recruit → Officer → Senior Officer → Sergeant → Command. Ranks map to permission flags, not to hard-coded names; see [[Permissions and Administration for RP]].

> [!security] Never trust the client
> A client claiming "I arrested player X" must be rejected unless the server's own checks agree. Test this with the abuse tests in [[Testing Your Own Remotes - Fuzzing and Abuse Tests]].

Links: [[Roleplay Systems MOC]] · [[00 Home]]

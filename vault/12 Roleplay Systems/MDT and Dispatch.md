---
title: MDT and Dispatch
date: 2026-12-13
tags: [roleplay, mdt, dispatch, ui]
status: untested
---

# MDT and Dispatch

The Mobile Data Terminal (MDT) is the in-game computer officers and dispatchers use for calls, records and unit status. Dispatch is the role (player or automated) that creates calls and assigns units. This note is original design guidance; nothing is built or tested.

## Data model

| Entity | Fields (suggested) |
|---|---|
| Call | id, type, location, priority, status (new, assigned, on scene, closed), createdAt, notes |
| Unit | player, callsign, role (police, EMS, fire), status (available, en route, on scene, off duty) |
| Record | subject (character id), kind (fine, arrest, warning), author, time, text |
| Citizen | character id, name, licences, vehicles ([[Character and Identity Systems]]) |

Keep the authoritative copy on the server. Clients receive only what their role may see.

## Flow

1. A player or script raises a call (panic button, 112-style command, fire alarm).
2. Dispatch (or an auto-dispatcher) assigns units by role and distance.
3. Units change status from the MDT; the server broadcasts updates to the right audience only.
4. Closing a call writes a record entry and an audit log line.

## UI

- One MDT window with tabs: Calls, Units, Search, Records. Build it responsively; see [[Mobile Console and Responsive UI]] and [[UI Design Principles for Roblox]].
- Search must be rate limited and logged; searching a citizen is a gameplay action that should leave a trace.
- Prefer lists with pagination over loading everything. See [[Network Bandwidth Budgets and Measuring Them]].

## Security

- Role checks on every request; never rely on hiding the UI. See [[Permissions and Administration for RP]].
- Rate limit call creation to stop spam ([[Rate Limiting and Abuse Prevention]]).
- Validate and length-limit free text; never trust it for formatting.

Links: [[Roleplay Systems MOC]] · [[Police Systems]] · [[00 Home]]

---
title: Character and Identity Systems
date: 2026-12-13
tags: [roleplay, character, identity, data]
status: untested
---

# Character and Identity Systems

RP characters are separate from Roblox accounts: one player may have several characters, each with a name, history, licences and property. Original design guidance; untested.

## Model

| Field | Notes |
|---|---|
| characterId | stable unique id; never reuse |
| owner | the Roblox UserId |
| name, birthdate | free text validated for length and filtered text; use Roblox text filtering for anything other players see |
| appearance | `HumanoidDescription` saved per character; see [[HumanoidDescription and Outfit Systems]] |
| licences | driving, weapon, business; each with issue and expiry |
| records | fines and arrests ([[MDT and Dispatch]]) |
| property | vehicles ([[Vehicles and Garages for RP]]), housing ([[Jobs Businesses and Housing]]) |

## Rules

1. Character slots are a data-layer concern: store a list of characters per player profile ([[Session Locking and Profile Libraries]]).
2. Switching character = save, clear, load; do it on the server and never mid-action.
3. Names displayed to others must pass text filtering; do not trust client-provided names ([[Security and Anti-Exploit]]).
4. Provide a name-change or deletion path, and keep logs for moderation.

Links: [[Roleplay Systems MOC]] · [[00 Home]]

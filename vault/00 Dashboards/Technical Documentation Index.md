---
title: Technical Documentation Index
date: 2026-12-13
tags: [dashboard, documentation, technical]
status: untested
cssclasses: [filhao-dashboard]
---

# Technical Documentation Index

## Your specs and systems

```dataview
TABLE WITHOUT ID file.link AS Document, type AS Type, state AS State, file.mtime AS Updated
FROM ""
WHERE (type = "architecture-spec" OR type = "luau-system" OR type = "rp-system") AND !contains(file.path, "_Templates")
SORT file.mtime DESC
```

## Core reference maps

| Area | Start |
|---|---|
| Coding | [[Coding MOC]] |
| Architecture and networking | [[Project Architecture and Frameworks]] · [[Networking and Remotes]] |
| Data | [[Data Saving and Player Profiles]] |
| Security | [[Security and Anti-Exploit]] · [[Anti-Exploit Start Here]] |
| Performance | [[Performance Budgets and Optimization]] · [[Performance Audit Checklist]] |
| Blender export | [[Modeling for Roblox]] · [[Blender Exporter PR 8 Test Report]] |
| Debugging | [[Debugging Start Here]] · [[SYMPTOMS]] |
| Vehicles and physics | [[Physics and Vehicles Start Here]] |
| API lookups | [[Coding References]] |
| LihFolk router | [[ROUTER]] |

## Engine reference cards

```dataview
LIST
FROM "11 LihFolk V2/62 Engine Reference Cards"
SORT file.name ASC
LIMIT 40
```

Tip: the LihFolk `INDEX.md` is very large. Search it instead of opening it (see [[ABOUT THIS IMPORT]]).

Links: [[00 Home]] · [[Engineering Practice MOC]]

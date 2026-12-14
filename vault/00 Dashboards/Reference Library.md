---
title: Reference Library
date: 2026-12-13
tags: [dashboard, references]
status: untested
cssclasses: [filhao-dashboard]
---

# Reference Library

Visual and written references. Before reusing any image or clip, read [[Media Attribution and Reuse]].

## Visual study boards

```dataview
LIST
FROM "09 Visual References"
SORT file.name ASC
```

## Your building references

```dataview
TABLE WITHOUT ID file.link AS Reference, building_type AS Type, location AS Location, images AS Images, rights AS Rights
FROM ""
WHERE type = "building-reference" AND !contains(file.path, "_Templates")
SORT file.mtime DESC
```

## Game profiles

```dataview
TABLE WITHOUT ID file.link AS Game, status AS Status
FROM "01 Games"
WHERE file.name != "Games MOC" AND !contains(file.name, "Top Games Chart")
SORT file.name ASC
```

## Other libraries

- [[Visual References MOC]] · [[Roblox AI External Library]] · [[UI References]] · [[Animation References]] · [[Audio References]] · [[VFX References]] · [[Coding References]]
- LihFolk resource library: [[00 Start Here]]

Media files live in `_Media/` (see [[Media Attribution and Reuse]]).

Links: [[00 Home]] · [[Asset Library]]

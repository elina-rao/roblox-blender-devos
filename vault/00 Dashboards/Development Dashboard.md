---
title: Development Dashboard
date: 2026-12-13
tags: [dashboard, development]
status: untested
cssclasses: [filhao-dashboard]
---

# Development Dashboard

Live view of work in progress. Queries read note properties (Dataview plugin must be enabled). Empty tables are normal until you create notes from the templates in `_Templates/Dev OS/`.

## Open tasks

```dataview
TABLE WITHOUT ID file.link AS Task, project AS Project, priority AS Priority, state AS State
FROM ""
WHERE type = "task" AND state != "done" AND !contains(file.path, "_Templates")
SORT priority ASC, file.mtime DESC
```

## Open bugs

```dataview
TABLE WITHOUT ID file.link AS Bug, severity AS Severity, state AS State, date AS Reported
FROM ""
WHERE type = "bug" AND state != "fixed" AND !contains(file.path, "_Templates")
SORT severity ASC, date DESC
```

## Active projects

```dataview
TABLE WITHOUT ID file.link AS Project, state AS State, genre AS Genre, date AS Started
FROM ""
WHERE type = "project" AND !contains(file.path, "_Templates")
SORT file.mtime DESC
```

## Systems and their status

```dataview
TABLE WITHOUT ID file.link AS System, state AS State, tested AS Tested
FROM ""
WHERE (type = "luau-system" OR type = "rp-system") AND !contains(file.path, "_Templates")
SORT file.name ASC
```

## Recent test reports

```dataview
TABLE WITHOUT ID file.link AS Report, result AS Result, device AS Device, date AS Date
FROM ""
WHERE type = "test-report" AND !contains(file.path, "_Templates")
SORT date DESC
LIMIT 10
```

## Checkbox tasks in projects

```tasks
not done
path includes 14 Projects
limit 20
```

## Recently edited knowledge notes

```dataview
TABLE WITHOUT ID file.link AS Note, file.folder AS Folder, status AS Status, file.mtime AS Edited
FROM ""
WHERE !contains(file.folder, "11 LihFolk V2") AND !contains(file.path, "_Templates") AND !contains(file.path, "00 Dashboards")
SORT file.mtime DESC
LIMIT 12
```

## Quality: notes still marked stub or untested (own notes)

```dataview
TABLE WITHOUT ID status AS Status, length(rows) AS Notes
FROM "01 Games" OR "02 Game Design" OR "03 3D Assets and Models" OR "04 UI and GUI" OR "05 Animation and Cutscenes" OR "06 SFX and Audio" OR "07 VFX" OR "08 Coding" OR "12 Roleplay Systems" OR "13 Environment Building" OR "15 Engineering Practice"
GROUP BY status
```

Links: [[00 Home]] · [[Projects MOC]] · [[Getting Started]]

---
title: Projects MOC
date: 2026-12-13
tags: [moc, projects, dashboard]
status: untested
cssclasses: [filhao-dashboard]
---

# Projects MOC

Your own games and builds. Create a project note from the *Roblox Project* template (`Alt+Ctrl+N`), keep it in this folder, and link its tasks, bugs, systems and test reports to it with the `project` property.

> [!planned] Empty on purpose
> No sample projects exist yet. Tables fill up as soon as you create notes from the templates.

## Projects

```dataview
TABLE WITHOUT ID file.link AS Project, state AS State, genre AS Genre, date AS Started
FROM "14 Projects"
WHERE type = "project"
SORT file.mtime DESC
```

## Test reports

```dataview
TABLE WITHOUT ID file.link AS Report, result AS Result, date AS Date
FROM "14 Projects"
WHERE type = "test-report"
SORT date DESC
```

- [[Blender Exporter PR 8 Test Report]] — Dev OS exporter fix; Studio import pending

## Daily logs

```dataview
LIST
FROM "14 Projects/Daily Logs"
SORT file.name DESC
LIMIT 7
```

Daily notes are created by the Daily Notes core plugin using the *Daily Dev Log* template.

Links: [[00 Home]] · [[Development Dashboard]]

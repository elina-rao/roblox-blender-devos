---
title: Learning Dashboard
date: 2026-12-13
tags: [dashboard, learning]
status: untested
cssclasses: [filhao-dashboard]
---

# Learning Dashboard

A path through the vault for learning Roblox development.

## Suggested path

1. [[What Every Roblox Game Needs]] → [[Core Gameplay Loops]]
2. Studio and Luau basics: start from [[00 Start Here]] in the LihFolk library (folders *01 Studio and Workflow* and *02 Luau Scripting*)
3. Networking and security: [[Networking and Remotes]] → [[Security and Anti-Exploit]]
4. Data: [[Data Saving and Player Profiles]]
5. Build something: [[Feature Triage and Build Contract]] → [[Reference-to-Roblox Workflow]]
6. Test and release: [[QA and Testing Practice]]

## Every "Start Here" guide (LihFolk library)

```dataview
LIST
FROM "11 LihFolk V2"
WHERE contains(file.name, "Start Here")
SORT file.name ASC
```

## Field notes: short lessons

```dataview
TABLE WITHOUT ID file.link AS Note
FROM "11 LihFolk V2/56 Field Notes"
SORT file.name ASC
LIMIT 25
```

## Your learning notes

```dataview
TABLE WITHOUT ID file.link AS Topic, date AS Date, confidence AS Confidence
FROM ""
WHERE type = "research" AND !contains(file.path, "_Templates")
SORT date DESC
```

Links: [[00 Home]] · [[Getting Started]]

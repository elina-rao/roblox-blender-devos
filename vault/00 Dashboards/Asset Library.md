---
title: Asset Library
date: 2026-12-13
tags: [dashboard, assets]
status: untested
cssclasses: [filhao-dashboard]
---

# Asset Library

Tracks **your** project assets by honest status (planned, generated, tested; see [[Reference-to-Roblox Workflow]]). Create one note per asset from the *3D Asset* template.

## Assets by status

```dataview
TABLE WITHOUT ID asset_status AS Status, length(rows) AS Assets
FROM ""
WHERE type = "asset" AND !contains(file.path, "_Templates")
GROUP BY asset_status
```

## All assets

```dataview
TABLE WITHOUT ID file.link AS Asset, asset_status AS Status, category AS Category, license AS License, source AS Source
FROM ""
WHERE type = "asset" AND !contains(file.path, "_Templates")
SORT asset_status ASC, file.name ASC
```

## Assets missing a licence note

```dataview
LIST
FROM ""
WHERE type = "asset" AND !license AND !contains(file.path, "_Templates")
```

## Where to find existing assets

- Sources and marketplaces: [[Free and Paid Asset Sources]] · [[3D Asset References]]
- Intake rules for third-party items: [[Third Party Asset Intake Review]] and the worksheet [[Asset Intake Record]]
- The LihFolk Asset Pack is a **separate download, not stored in this vault**. Use the plugin skill `/lihfolk:assets` (set `LIHFOLK_ASSETS` to the pack folder). Follow its licence: use in your games, do not re-upload or resell.

Links: [[00 Home]] · [[Environment Building MOC]]

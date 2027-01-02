---
tags: [combat, pipeline, packages, multi-place, lobby, versioning, vfx, weapons, permissions, roblox]
source_confidence: medium-high (package behaviour checked against the Roblox Packages page on 2026-11-05 and the LihFolk notes that cite it; dev/stable pairs, canary order and what-to-package table are rules of thumb; the manifest script comes from the LihFolk vault and was not run here)
updated: 2026-11-05
---
# Roblox Packages for Combat Content

> [!tldr]
> - Use Packages for **Studio-owned combat content that more than one place needs**: the VFX template library, weapon models, dummy rigs, the HUD ScreenGui. Use Rojo/Git for **code and move data**, built into every place from the same commit ([[Combat Asset Naming and Folder Structure]]).
> - **A package publish reaches players only after each place is published.** AutoUpdate pulls the new version when the place is **opened in Studio**; **Update All** saves the chosen places but does **not** publish them. Lobby + match places = one publish per place, then restart servers.
> - **Create packages under the group.** Ownership transfers are not supported. A personally owned package stays personal forever.
> - **Editing a copy marks it modified and stops auto-update** for that copy until you publish or revert. Per-copy differences go in **root attributes** (configurations), which survive updates.
> - **Nested packages: publish the inner one first**, then the parent. AutoUpdate only applies to the top-level package. Keep nesting to one level for combat content.
> - Use a **dev/stable pair** (`CC_VFX_Library_Dev` used only in the test place, `CC_VFX_Library` in live places) so a half-finished effect can't ride into a live place that someone opens.

Labels: **[Docs]** Roblox Packages page (checked 2026-11-05) · **[LihFolk]** · **[Ours]**.

## 1. Package facts that matter here [Docs]

| Fact | Consequence for combat content |
|---|---|
| A package is a model asset plus a `PackageLink` in each copy (`PackageId`, `VersionNumber`, `AutoUpdate`) | Never delete or move the `PackageLink`. That turns the copy into a normal object |
| Wrap a single object in a Model before converting | Convert the whole `VFX` folder's content as one Model, or one Model per family |
| Ownership: pick the group; **transfers aren't supported** | One personal package means a migration later |
| AutoUpdate updates copies **when a place opens in Studio** | Not in running servers, not in places nobody opens |
| Most edits mark a copy modified and **stop auto-update** | Renaming or moving the root, toggling `Enabled` on a root GUI, and outside Weld references don't count |
| Scripts in an unmodified package are read-only; unlocking marks it modified | Don't put code you edit often inside packages |
| Nested: modifying the inner package flags both; **publish inner first**; AutoUpdate only on the top level | Avoid deep nesting |
| **Update All** saves selected places, doesn't publish, skips modified copies and reports how many | Publish every place afterwards; close other Studio windows on those places first |
| Versions tab: restore an old version; **restoring doesn't reset configurations** | Rollback path for a bad VFX publish |
| Compare versions: visual, property and script diffs | Review a package change before Update All |
| Root attributes become default configurations; per-copy overrides survive updates; only scripts apply them | Use for weapon tint or scale per place, read by your systems |
| Permissions: **Use & View** or **Edit**, to friends, groups, group roles or games; revoking doesn't remove existing copies | Grant builders Use & View, leads Edit |
| Restricted assets inside a package don't show or play in a game that lacks permission to them | Granting the package isn't enough across universes ([[Asset Ownership Backups and Creator Store Hygiene]]) |

## 2. What to package for a combat game [Ours]

| Content | Package? | Why |
|---|---|---|
| VFX template library (`Combat.VFX.Base`, `Moves`, `Status`, `Weapons`) | **Yes**, one package per folder or one for the lot | Forge/Studio-authored, binary attributes, needed in lobby (previews, shop) and every match place |
| Weapon models | **Yes** (one package per weapon class or one library) | Shop preview in lobby, combat in match |
| Dummy rigs and the training room kit | **Yes** | Test place, lobby practice area and match place use the same dummies ([[Training Dummies for Combat Testing]]) |
| Combat HUD ScreenGui | Optional | Designers can publish without a code release; or build it from code |
| Combat code, EffectPlayer, CombatAudio | **No**: Rojo/Git | Code review, CI, one commit built into every place |
| Move data, AssetIds, VfxRegistry | **No**: generated files | Diffs and patch notes ([[Spreadsheet to Luau Move Data Pipeline]]) |
| Animation clips | **No**: asset ids in the registry | A clip is already a shared asset; universe-wide permission ([[Asset Registry and Preloading]]) |
| Maps and arenas | Not as one big package | Big packages are slow to update and easy to modify by accident **[LihFolk]** |
| Balance numbers | **No**: data + live configs | Changes without republishing ([[Live Tuning and Balance Configs]]) |

**Why the VFX library is a package and not a Rojo `.rbxm`:** templates are tweaked in Studio with plugins, and VFX Forge curve attributes are binary strings that JSON two-way sync can corrupt ([[VFX Forge Gotchas and Version Differences]]). A package carries the instances as Roblox saved them.

**Keep the package out of the Rojo tree.** Rojo doesn't know about packages; a sync over a package copy can modify it (stopping auto-update) or overwrite it **[LihFolk]**. Put the library at `ReplicatedStorage.Combat.VFX` and map only `ReplicatedStorage.Combat.Shared`.

**Packages as transport.** For content placed by code (weapons spawned into hands, templates cloned by EffectPlayer) you can ship through a package and keep it as a package copy in ReplicatedStorage. Game code clones from the copy; it never edits it. One production game used packages purely to move 889 MeshParts into place and then unpacked them into plain instances **[LihFolk, measured]**. For a live combat library, keeping the copy linked is simpler, because Update All then works.

## 3. Multi-place consistency: lobby + match places

Grants and asset permissions are per **universe**, so every place in the experience (lobby, ranked match, casual match, test place) can use the group's assets. A separate staging *experience* is a different universe and needs its own grants **[LihFolk, citing Docs]**.

What must match between lobby and match places, and how:

| Shared thing | Mechanism | Drift check |
|---|---|---|
| Code and move data | Same Rojo commit built into every place (`rojo build` per place project file) | The build stamps a `BuildId` attribute on `ReplicatedStorage`; match servers compare it with the teleport data |
| VFX, weapons, dummies | Package copies, AutoUpdate on | Package manifest per place (below) |
| Asset ids | `AssetIds` module (code) | Built with the code |
| Avatar type (R6), `StarterPlayer` and `Workspace` settings | Game Settings plus per-place properties | Check in every newly added place; whether a setting is per place or per experience varies, so don't assume **[Unverified per setting]** |

**Version handshake.** When the lobby teleports a party into a match, put the lobby's `BuildId` in the teleport data. The match server logs a mismatch (it can't refuse a player who has already arrived, but you learn that one place wasn't republished). Teleport data comes from the client, so use it only for this diagnostic, never for anything that grants power **[Ours]**. Matchmaking flow: [[Cross-Server Matchmaking on Roblox]].

**Release order for a combat content update [Ours, after LihFolk]:**
1. Publish the inner packages, then the outer ones, with a version note (what changed, who approved, any configuration attribute renamed).
2. Update and **play the test place** first. Run the asset audit and the live clip load check.
3. Update All for the live places, with every other Studio window on those places closed. Check the skipped-modified count is 0.
4. **Publish every place** (lobby and each match place) from the same code commit.
5. Restart or migrate servers (lobby last, so nobody teleports from a new lobby into an old match server, or the other way round).
6. If something breaks: restore the previous package version, Update All again, republish.

## 4. Dev and stable packages [LihFolk, rule of thumb]

Packages have versions but no branches. If an artist publishes a half-finished slash, the next person who opens a live place pulls it in.

- `CC_VFX_Library_Dev`: AutoUpdate on, used only in the test place. Artists publish freely.
- `CC_VFX_Library`: stable, used in lobby and match places. A lead copies the approved content from the dev copy into a stable copy and publishes it with a note.

The cost is one extra package per library. Write the package's **contract** (child folder names, attribute names, tag names that code relies on) into a `README` StringValue at the package root, and treat breaking it as a change that needs a code release at the same time.

## 5. Seeing drift across places

The LihFolk vault has a read-only Command Bar script that prints one JSON line per place with every `PackageLink`'s id, versions and AutoUpdate state, plus a short Python script that compares those lines across places. Run it in each place before a multi-place release. Modified status isn't exposed as a scriptable property in the docs, so check modified copies by eye (Explorer icon) **[LihFolk]**. A minimal per-place check:

```lua
--!strict
-- Command Bar, read-only: list package copies under ReplicatedStorage.Combat with version and AutoUpdate.
for _, inst in game:GetService("ReplicatedStorage").Combat:GetDescendants() do
	if inst:IsA("PackageLink") then
		local parent = inst.Parent
		print(parent and parent:GetFullName() or "?", inst.PackageId, "v" .. inst.VersionNumber,
			if inst.AutoUpdate then "auto" else "MANUAL")
	end
end
```

(Written for this note from the documented `PackageLink` properties; not run.)

## Common mistakes

- Publishing a package and expecting live servers to change. Nothing is live until each place is published and servers restart.
- Running Update All and forgetting it only **saved** the places.
- Tweaking one emitter "just in the lobby", which marks that copy modified, so it never auto-updates again.
- Nesting a `base_*` package inside the moves package and publishing the parent first.
- Creating the library under a personal account. Ownership can't be transferred.
- Letting Rojo sync a folder that contains a package copy.
- Granting another universe the package but not the restricted textures inside it, so effects render as nothing there.
- Lobby and match places built from different commits, so the shop preview and the real move disagree.

## Checklist

- [ ] VFX library, weapons and dummies are group-owned packages; code and data are not packages.
- [ ] Package copies sit outside every Rojo-mapped folder.
- [ ] Dev/stable pair; artists publish only the dev package.
- [ ] Inner packages published first; version notes written.
- [ ] Test place updated and played before Update All; skipped-modified count is 0.
- [ ] Every place published from the same commit; `BuildId` stamped; servers restarted.
- [ ] Package manifest compared across places before release.

## Sources

- Roblox docs, Packages (create, ownership, AutoUpdate, modifications, nested, permissions, mass update, versions, configurations): https://create.roblox.com/docs/projects/assets/packages
- Roblox docs, Asset privacy (universe grants, restricted assets in packages): https://create.roblox.com/docs/projects/assets/privacy
- LihFolk Vault V2: Packages and Asset Reuse; Packages and Shared Assets Across Places; Animation Asset Permissions and Groups; Teleporting and Multi-Place Games
- Vault notes: [[VFX Forge Gotchas and Version Differences]], [[Building an Effect Library]]

Related: [[Combat Asset Naming and Folder Structure]] · [[Asset Registry and Preloading]] · [[Asset Ownership Backups and Creator Store Hygiene]] · [[New Move Production Workflow]] · [[Combat Systems MOC]]

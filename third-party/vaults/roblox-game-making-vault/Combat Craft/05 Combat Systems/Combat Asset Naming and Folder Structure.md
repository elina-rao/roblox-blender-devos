---
tags: [combat, pipeline, assets, naming, folders, rojo, argon, replicatedstorage, serverstorage, vfx, animation, sfx, tooling]
source_confidence: medium (Rojo file-type rules and its binary-property limit from the Rojo v7 sync docs; Argon scope from its README and older DevForum posts; Forge attribute corruption from the vault's Forge notes; the naming scheme and folder layout are ours, a rule of thumb, not tested at scale)
updated: 2026-11-05
---
# Combat Asset Naming and Folder Structure

> [!tldr]
> - **One key per move, everywhere.** The move id from the sheet (`sable_gale_step`) is the root of every other name: the clip key, the VFX hook ids (`sable_gale_step_hit`), the SFX hook ids and the Roblox asset titles. If you know the move id you can find every piece without searching.
> - **Two casings, two jobs.** Anything code looks up by string is `lower_snake_case` (move ids, clip keys, hook ids, template names). Containers people browse are `PascalCase` (`ReplicatedStorage.Combat.VFX.Moves`). Never key code off a display name.
> - **Server-only things go in `ServerStorage` and `ServerScriptService`**: anti-cheat thresholds, live override sources, NPC brains, hidden test kits. Everything a client must render (VFX templates, weapon models, Animation objects, the asset registry, move data) goes in `ReplicatedStorage`. Exploiters can read all of ReplicatedStorage, so frame data being public is fine and detection numbers are not.
> - **Code lives in files (Rojo or Argon); authored instances live in the place.** VFX templates, weapon models and rigs are Studio-owned. Rojo can't live-sync binary properties, and VFX Forge curve attributes are binary strings that two-way sync can corrupt. Map only code folders, keep Studio-owned folders out of the project file, and move templates between places with Packages or `.rbxm` files.
> - **Ids are append-only.** Never rename or reuse a hook id or move id once shipped. Retire it, keep the old entry and add a new one.

Revised 2026-11-05: SFX hook ids added to the naming table (`<move id>_<beat>`, like VFX hooks) with the hook → bank mapping spelled out; the framework sample used a bank name (`fist_light_hit`) as the hook (conflict 14 in [[Weapon Movesets - Full Data]]).

Revised 2026-11-05: hit-marker Value convention (hit index) and the ±1 frame marker rule added to the clip marker row; the fist Styl recipes now use clip keys as doc names and `CC_anim_<clip key>_v<n>` titles ([[Styl Recipe Book]] mapping table; inconsistencies 9 and 10 in [[Styl Weapon Recipe Book]]).

Labels: **[Docs]** official docs · **[LihFolk]** LihFolk vault · **[Ours]** this vault's convention · **[Unverified]**.

## 1. The naming scheme [Ours]

Everything hangs off the **move id**: `<kit>_<move>`, lower snake case, letters, digits and underscores, starting with a letter. It is the same regex the exporter checks (`[a-z][a-z0-9_]*`, [[Spreadsheet to Luau Move Data Pipeline]]).

| Thing | Pattern | Example | Where it lives |
|---|---|---|---|
| Move id | `<kit>_<move>` | `sable_gale_step` | `moves.csv` id column, `MoveDef.id` |
| Animation clip key | `<move id>` or `<move id>_<part>` | `sable_gale_step`, `sable_cyclone_loop` | Registry `anim` table ([[Asset Registry and Preloading]]) |
| Shared clip key | `<class>_<action>_<n>` | `fist_m1_1`, `sword_block_hold` | Registry `anim` table |
| Clip marker | PascalCase beat | `Hit`, `Hit1`, `Hit2`, `FeintEnd`, `Release` | In the clip; must match `HitEvent.marker`; hit markers carry the hit index as Value (`1`, `2`) and sit within ±1 frame of the hit's `at` ([[Markers for Hitboxes and VFX]]) |
| VFX hook id / template name | `<move id>_<beat>` | `sable_gale_step_hit`, `sable_gale_step_windup` | `MoveDef.hits[].hooks.vfx`, template Model name |
| Shared VFX template | `base_<thing>_<variant>` | `base_flash_hard`, `base_ring_ground_l` | `ReplicatedStorage.Combat.VFX.Base` |
| SFX hook id | `<move id>_<beat>`, same as the VFX hook | `sable_gale_step_hit`, `fist_m1_1_hit` | `MoveDef.hits[].hooks.sfx`; the SFX registry maps it to a bank, never the other way round |
| SFX bank id | `<class or move>_<event>` | `fist_hit_light`, `sable_gale_step_whoosh` | Audio bank table ([[Combat Audio in Roblox - Sound vs Audio API]]); many hooks may share one bank (`fist_m1_1_hit` … `fist_m1_3_hit` → `fist_hit_light`) |
| SFX file and asset title | `CC_sfx_<bank>_<nn>` | `CC_sfx_fist_hit_light_03` | Disk and Roblox asset title |
| Texture file and asset title | `CC_tex_<family>_<name>_<px>` | `CC_tex_slash_crescent01_512` | Disk and Roblox asset title |
| Flipbook | `CC_fb_<name>_<grid>_<px>` | `CC_fb_smoke_puff_4x4_1024` | Grid and size in the name so nobody has to guess the `FlipbookLayout` ([[Uploading and Testing VFX Textures in Roblox]]) |
| Animation asset title | `CC_anim_<clip key>_v<n>` | `CC_anim_sable_gale_step_v3` | Roblox asset title (the Styl publish dialog's title becomes the Animation object name, [[Styl Exporting and Publishing]]) |
| Weapon model | `<class>_<name>` | `katana_basic`, `greatsword_ashen` | `ReplicatedStorage.Combat.Weapons` ([[Weapon Rigging on R6]]) |
| Status VFX | `status_<effect>` | `status_burn`, `status_posture_break` | `ReplicatedStorage.Combat.VFX.Status` |

Rules behind the table:
- **`CC_` prefix on Roblox asset titles** (your game's short code). The Creator Hub, Toolbox inventory and Asset Manager list hundreds of assets by title. A prefix lets you filter your game's assets from tests, downloads and other projects.
- **Version suffix only on asset titles, never on keys.** Each Roblox upload of an image, audio or animation is a new asset id, so `_v3` in the title tells you which upload is current. The key `sable_gale_step` never changes; the registry entry just points at the new id.
- **Beats, not effect descriptions, in hook ids.** `sable_gale_step_hit` survives a reskin from wind to fire. `sable_wind_burst` doesn't. This matches "name hooks by marker" in [[Move Data Schema]].
- **Variants are suffixes:** `_s`, `_m`, `_l` for sizes; `_fire`, `_wind` for element copies ([[Element Themes]]); `_lo` for a low-detail version ([[Graphics Quality and VFX Scaling]]).
- [[Building an Effect Library]] names templates `Fist_M1_Hit` (PascalCase). Pick one casing for template names and stick to it. This note uses snake case so a hook id *is* the template name and the lookup is `Moves:FindFirstChild(hookId)` with no mapping table.

## 2. Folder structure

```
ReplicatedStorage
  Combat                         (Folder, Studio-owned except Shared)
    Shared                       <- Rojo-mapped: code and generated data only
      MoveData/                  MoveTypes, Moves (GENERATED), DeepFreeze, MoveValidator
      Assets/                    AssetIds (GENERATED or hand-kept), AssetRegistry, AssetAudit
      VfxRegistry                numeric id <-> hook id for the network (append-only)
    VFX                          <- Studio-owned
      Base/                      base_flash_hard, base_spark_burst, base_ring_ground_m ...
      Moves/                     sable_gale_step_hit, sable_gale_step_windup ...
      Status/                    status_burn, status_bleed ...
      Weapons/                   trail_katana, trail_greatsword ...
    Weapons                      <- Studio-owned: katana_basic (Model with Handle, grip attachments)
    Animations                   <- optional: Animation objects for preview tools only
ServerStorage
  Combat                         <- server-only templates
    NpcKits/                     boss rigs and NPC-only weapons
    TestKits/                    unreleased moves' templates (not replicated to players)
ServerScriptService
  Combat/                        <- Rojo-mapped: MoveRegistry, services, AntiCheatConfig
StarterPlayer.StarterPlayerScripts
  Combat/                        <- Rojo-mapped: EffectPlayer, CombatAudio, controllers
```

Why these splits:
- **ReplicatedStorage is readable by every client.** Templates there replicate on join and cost memory on every device, so keep unreleased moves' templates in `ServerStorage.Combat.TestKits` until they ship. That also stops dataminers from leaking a kit early. **[Ours]**
- **Detection thresholds, override sources and reward values stay server-side** ([[Move Data Schema]], [[Anti-Exploit for Combat]]).
- **One `Shared` subtree is the only Rojo-managed part of `ReplicatedStorage.Combat`.** Rojo-managed folders get overwritten by the files on sync, so a VFX template dropped into a Rojo-managed folder in Studio can vanish on the next sync **[LihFolk]**.
- The `Animations` folder of Animation objects is for preview plugins and the live load check. Game code gets clips from the registry, not by walking the folder ([[Asset Registry and Preloading]]).

## 3. What lives in files and what lives in the place

| Asset | Home | Why |
|---|---|---|
| Combat code (services, controllers, EffectPlayer, validators) | Files + Git, synced by Rojo or Argon | Reviewable diffs, CI, one source for every place |
| Move data (`Moves.luau`), asset registry (`AssetIds.luau`), VFX id registry | Files (generated from the sheet or hand-kept) | Same: diffs and patch notes ([[Spreadsheet to Luau Move Data Pipeline]]) |
| Sheets and CSVs | Git, **outside** the synced tree | Rojo turns a `.csv` into a LocalizationTable **[Docs]** |
| VFX templates (emitters, beams, mesh VFX, Forge attributes) | The place (Studio-owned), shared by Packages or `.rbxm` | Authored with plugins; binary curve attributes |
| Weapon models, rigs, dummy rigs | The place, shared by Packages | Visual authoring; MeshIds |
| Animation sources (Styl projects, KeyframeSequences, `.blend`) | Off-Roblox backup folder + the source place | Published clip ids can't be downloaded back into editable keys easily; keep the source |
| Texture and SFX source files (`.psd`, `.kra`, `.wav` stems) | Shared drive or Git LFS | Re-exporting needs the source; a moderated asset needs a re-upload |
| Maps | The place | Terrain and CSG are binary; Rojo can't live-sync them **[Docs]** |

**Rojo facts [Docs, Rojo v7 sync details]:** `.rbxm`/`.rbxmx` files sync as the instances inside them, `.model.json` describes instances in JSON, `.meta.json` adds properties to a sibling, `.json` and `.toml` become ModuleScripts that return a table, `.csv` becomes a LocalizationTable, `.txt` a StringValue. Some property types **can't sync live** because of plugin API limits, including binary data such as Terrain and CSG, and `MeshPart.MeshId`. For those, Rojo suggests building a place file instead.

**Why not put VFX templates in `.rbxm` files under Rojo?** It works for static models, but every Studio tweak then needs a re-export, and live sync can't carry every property. VFX Forge stores its curves as **binary string attributes**, and two-way sync tools that serialise to JSON can corrupt them (DevForum report and an Argon issue, [[VFX Forge Gotchas and Version Differences]]). Treat templates as Studio-owned.

**Argon.** Its README advertises two-way sync of code and other instances with properties. Older DevForum posts say two-way sync covered scripts only. The scope has changed over versions, so check your version before letting it write instance trees back to disk **[Unverified for current Argon]**. The safe rule is the same as for Rojo: map code folders only.

**Studio Script Sync** (Roblox's built-in file sync) syncs scripts, including scripts inside packages, but doesn't write the `PackageLink` to disk **[LihFolk, citing Docs]**.

## 4. Keeping data, animation, VFX and SFX in sync by id

The move record is the hub. Every other asset is found from it by key:

```
moves.csv row  sable_gale_step
  anim  ------> AssetIds.anim["sable_gale_step"]        -> rbxassetid://...   (clip)
  hits[1].marker "Hit" ----> KeyframeMarker "Hit" in that clip
  hits[1].hooks.vfx "sable_gale_step_hit" -> ReplicatedStorage.Combat.VFX.Moves.sable_gale_step_hit
                                          -> VfxRegistry numeric id (network)
  hits[1].hooks.sfx "sable_gale_step_hit" -> audio bank -> AssetIds.sfx[...]  (files)
```

The hook never names the bank. Shared sounds are a mapping in the SFX registry: `fist_m1_1_hit`, `fist_m1_2_hit`, `fist_m1_3_hit` → `fist_hit_light`; `fist_m1_4_hit`, `fist_heavy_hit` → `fist_hit_heavy`. Then a reskin or a per-move sound later only changes the map, not the move data ([[Starter Combat Framework]] sample `MoveData.luau` follows this since 2026-11-05).

Three checks keep it honest:
1. **Export time:** the exporter rejects unknown hook ids if you give it the list of template names and bank ids (add an `assets.csv` tab with key, kind, id, owner).
2. **Boot and CI:** `AssetAudit.run` cross-checks every move's clip key, hook ids, templates and bank ids ([[Asset Registry and Preloading]]), next to the `MoveValidator` ([[Validating Move Data at Startup]]).
3. **Engine check in a test server:** marker names and times in the published clip match the data ([[Server-side Animation Markers and Clip Timing]]).

## Common mistakes

- Naming templates after the effect ("BlueSlash2") instead of the move and beat, so nobody knows which move uses it and reskins break references.
- Renaming a shipped hook id or template. Old servers, old replays and the numeric VFX registry still point at the old name.
- Using display names ("Gale Step") as keys. A rename for localisation or a typo fix then breaks lookups.
- Dropping a VFX template into a Rojo-mapped folder in Studio and losing it on the next sync.
- Two-way syncing Forge templates to JSON and corrupting curve attributes.
- Keeping unreleased kits in ReplicatedStorage, which leaks them to dataminers and costs memory on every phone.
- Uploading textures named `image (3).png`. The asset title is all you see later in the Asset Manager.

## Checklist

- [ ] Move ids are snake case and match the exporter regex; hook ids are `<move id>_<beat>`.
- [ ] Template names equal hook ids; shared pieces are `base_*`.
- [ ] Roblox asset titles start with the game prefix and carry `_v<n>`.
- [ ] Rojo/Argon project maps only code and generated-data folders; Studio-owned folders aren't in the project file.
- [ ] CSVs sit outside the synced tree.
- [ ] Unreleased templates in `ServerStorage.Combat.TestKits`.
- [ ] `AssetAudit` passes in CI and at server start.

## Sources

- Rojo v7, Sync details (file types, properties that can't live-sync): https://rojo.space/docs/v7/sync-details/
- Argon README (two-way sync claim): https://github.com/argon-rbx/argon ; DevForum Argon thread (older scope notes): https://devforum.roblox.com/t/argon-full-featured-tool-for-roblox-development/2021776
- Roblox docs, Packages (Script Sync not covered there; PackageLink rules): https://create.roblox.com/docs/projects/assets/packages
- LihFolk Vault V2: Code Pipeline - Rojo Git and CI; Packages and Asset Reuse; External Tooling - Rojo Wally Selene StyLua
- Vault notes: [[Building an Effect Library]], [[Move Data Schema]], [[VFX Forge Gotchas and Version Differences]]

Related: [[Asset Registry and Preloading]] · [[Roblox Packages for Combat Content]] · [[Asset Ownership Backups and Creator Store Hygiene]] · [[New Move Production Workflow]] · [[Combat Systems MOC]]

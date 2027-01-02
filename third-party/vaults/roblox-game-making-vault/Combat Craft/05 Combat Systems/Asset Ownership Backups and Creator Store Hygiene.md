---
tags: [combat, pipeline, assets, permissions, groups, ownership, backups, creator-store, asset-privacy, animation, audio, release]
source_confidence: medium-high (asset privacy and Creator Store distribution rules checked against the Roblox docs on 2026-11-05; animation permission behaviour from the LihFolk vault citing Roblox docs and the Aug 2025 announcement; backup cadence and manifest are rules of thumb)
updated: 2026-11-05
---
# Asset Ownership Backups and Creator Store Hygiene

> [!tldr]
> - **The group that owns the game should own every clip, sound, texture, mesh and package.** An animation owned by you plays in your own games but **not** in your group's game unless you grant that experience. In a live server a blocked clip doesn't error: `track.Length` stays 0 and the character stands still.
> - **Grants to an experience are permanent** and cover the whole universe (lobby and match places). Open Use is irreversible. Revoking a collaborator only stops future grants. Plan which universes ever see your private art.
> - **Asset Privacy** (Restricted by default) covers only **images, decals and meshes**, and only assets created after you turn it on. Animations, audio, video, models, MeshParts and packages keep their own defaults. Turn it on for the group **before** the first texture upload.
> - **Don't distribute what you didn't mean to.** An asset goes public on the Creator Store only when someone switches on **Distribute on Creator Store** on its Configure page. Signature moves, VFX kits and weapon meshes are the game's identity: keep them undistributed and Restricted.
> - **Back up outside Roblox:** weekly `.rbxl` exports of every place, `.rbxm` exports of the VFX library, Git for code and data, and the **source files** (Styl projects, `.blend`, `.psd`, `.wav`) next to an asset manifest. Roblox keeps place versions and package versions, but not your sources, and a moderated asset is gone.

Labels: **[Docs]** checked 2026-11-05 · **[LihFolk]** · **[Ours]** · **[Unverified]**.

## 1. Who must own what

| Asset | Plays in the group game when... | Failure looks like |
|---|---|---|
| Animation | Owned by the group, or the experience granted on the asset's Permissions page **[LihFolk, citing Docs]** | Studio: clickable Output error. Live: nothing, `Length` 0 |
| Audio | Owned by the group, or experience granted **[Docs via vault audio note]** | Silence plus an Output error |
| Images, decals, meshes (Restricted) | Owned by the group or granted **[Docs]** | Invisible at runtime; white or grey particle squares |
| Package | Group-owned (ownership can't be transferred) **[Docs]** | Can't update it once the owner leaves |
| Restricted assets inside a package | The game also has permission to those assets **[Docs]** | Package inserts, but the effect is invisible |

The practical rules:
- **Create the group first** and publish every asset as the group: Styl and the Animation Editor publish through Roblox's dialog, where you pick the group as creator ([[Styl Exporting and Publishing]]); the Asset Manager and Creator Hub upload to the creator you choose; Open Cloud keys are created for the group creator ([[Asset Registry and Preloading]]).
- **Collaborators and contractors publish as the group** (they need the group role permission to create assets), or hand over source files for the team to publish. A contractor's personal upload stops being fixable when the contract ends **[LihFolk]**.
- **Fixing a personal upload:** grant the group's universe on the asset's Permissions page (Experiences tab, by universe id). No ids change. Re-uploading under the group also works, but every id changes; that's where the registry pays off.
- **Studio is your detector.** When the experience lacks permission but you have it, the Output error offers to grant the experience **[Docs]**. Open the place as someone with access, play, read Output.
- **Staging experiences are separate universes** and need their own grants. Prefer a test **place** inside the same experience: it shares the universe grants and avoids "works in staging, broken live" **[LihFolk]**.
- **Bulk permissions:** the revamped Asset Manager (beta) can bulk-grant permissions, bulk-share with groups or users, and bulk-set Open Use **[Docs]**. Check that you aren't bulk-setting Open Use by accident; it's permanent.

### Live load check before every release

The LihFolk animation-permissions note has a server Script that loads every registry clip onto a server-owned test rig, waits up to a timeout and lists clips whose `Length` stays 0. Run it in a **live test server** of the release build (not Studio), with a generous timeout (10 s or more), never on player-facing servers. Feed it `AssetRegistry.animation(key)` for every key in `AssetIds.anim`.

## 2. Creator Store hygiene

Facts **[Docs]**:
- An asset becomes public only through **Development Items → asset → Configure → Distribution → Distribute on Creator Store**, then Save.
- Only Models, Plugins, MeshParts, Decals and audio you created can be distributed; distributing needs an account at least 2 days old, not recently banned, and age- or ID-verified.
- Composite models can include Open Use dependencies from others, but you can't list composites containing **Restricted** assets you didn't create (Store audio and video excepted). Restricted assets listed as dependencies stay protected from repackaging.
- Asset names and descriptions are visible to everyone even when the asset is Restricted.

Our rules **[Ours]**:
- **Never switch on distribution for game assets.** If you want to give something away (a free VFX sample), copy it into a separate model with its own uploads, check every texture licence, and publish that.
- **Keep animations Restricted.** As of the Aug 2025 change, public sharing of animations wasn't offered anyway **[LihFolk]**. Don't set clips to Open Use "to make permission errors go away"; your signature moves would then work in any game.
- **Titles and descriptions are public.** Don't name an upload `CC_anim_secret_ult_season3`; that leaks the roadmap. Use the move id, not marketing names, for unreleased content.
- **Licences travel with the asset.** Third-party textures and SFX need the licence recorded in the manifest ([[Free VFX Texture Sources and Licences]], [[Free Combat SFX Sources and Licences]], [[VFX Forge Licensing]]).
- **Toolbox imports go into a scratch place first**, with scripts reviewed, before anything reaches the combat place. Free models can carry malicious scripts and ids you have no permission for **[LihFolk, Docs]**.

## 3. Backups

What Roblox keeps and what you must keep **[LihFolk]**:

| Thing | Roblox keeps | You keep |
|---|---|---|
| Places (lobby, each match place, test place) | Version History per place | Named save before risky work; **weekly `.rbxl` export** off Roblox, last month at least |
| VFX library, weapons, dummies | Package versions (restore, compare) | **`.rbxm` export** of each package root per release, in the backup folder |
| Code, move data, AssetIds | Script history in places | Git remote plus a second copy (`git bundle`), release tags |
| Clips | The published asset | **Styl project files** (File › Save project to a file), KeyframeSequences saved as `.rbxm`, `.blend` sources |
| Textures, flipbooks | The asset (unless moderated) | Layered sources (`.psd`, `.kra`), exported PNGs |
| Sounds | The asset (unless taken down) | Stems and final `.wav` |
| Asset list | — | **Manifest**: key, id, kind, owner, source path, licence, uploaded by, date (`assets.csv`, which also generates `AssetIds`) |

Habits:
- **Named save with notes** before Update All, before a big VFX pass and before any AI-agent session in Studio.
- **Don't keep backup folders inside the place.** They replicate, cost memory and confuse audits. Export to disk instead **[LihFolk]**.
- **Restoring a place version doesn't change live servers** until you publish and restart. Turn off Team Create before restoring, or a live session can overwrite it **[LihFolk]**.
- **Restore drill once per month:** rebuild the test place from Git + package `.rbxm` + the latest `.rbxl`, run the audits, play one kit. A backup you never restored is a guess.
- **Two people can publish** and hold 2-step verification; the group owner role isn't a single point of failure.

## Common mistakes

- Uploading clips as yourself for a group game: "works in Studio, frozen live".
- A staging experience with no grants, or grants staging has and live lacks.
- Bulk-setting assets to Open Use in the Asset Manager while meaning to grant one experience.
- Switching on Creator Store distribution for a weapon model that contains the game's meshes and textures.
- Unreleased move names in public asset titles.
- Only Roblox-side history: no source files, so a moderated texture or a corrupted clip can't be remade.
- Backup copies of the VFX folder left inside ReplicatedStorage.

## Checklist

- [ ] Group created and owning the game before the first upload; Asset Privacy on for the group.
- [ ] Every manifest row's owner is the group; contractors publish as the group.
- [ ] Live load check passes in a test server of the release build.
- [ ] No game asset distributed on the Creator Store; animations Restricted; neutral asset titles.
- [ ] Weekly `.rbxl` exports of every place; `.rbxm` of every package per release; Git + second copy.
- [ ] Source files stored by asset key; licences in the manifest.
- [ ] Restore drill done this month.

## Sources

- Roblox docs, Asset privacy: https://create.roblox.com/docs/projects/assets/privacy
- Roblox docs, Creator Store (distribution, requirements, Restricted dependencies): https://create.roblox.com/docs/production/creator-store
- Roblox docs, Packages (ownership transfers not supported): https://create.roblox.com/docs/projects/assets/packages
- LihFolk Vault V2: Animation Asset Permissions and Groups; Disaster Recovery for a Roblox Game - Places, Code, Assets, Data and Accounts; Version History and Backups; Creator Store and Toolbox Safety; Packages and Shared Assets Across Places
- Vault notes: [[Styl Exporting and Publishing]], [[Uploading and Testing VFX Textures in Roblox]], [[Combat Audio in Roblox - Sound vs Audio API]]

Related: [[Combat Asset Naming and Folder Structure]] · [[Asset Registry and Preloading]] · [[Roblox Packages for Combat Content]] · [[New Move Production Workflow]] · [[Combat Systems MOC]]

---
tags: [workflow, pipeline, combat, review, approval, move-data, animation, vfx, sfx, testing, release]
source_confidence: rule-of-thumb (a process assembled from this vault's notes; the gates, status values and sign-off owners are ours and untried on a real team; each linked note carries its own confidence)
updated: 2026-11-05
---
# New Move Production Workflow

> [!tldr]
> - One move goes through **eight stages in a fixed order: pitch → data → greybox → animation → VFX → SFX → integration → test**, then approval and ship. Each stage ends at a **gate** with a named reviewer and a short pass list. A move doesn't advance with an open gate.
> - **Data first, art last.** The sheet row (frame data, hits, hooks) exists before anyone animates, and the move is playable as a greybox (placeholder clip, `base_*` VFX, stock SFX) against dummies. Animation is timed **to** the data; the validator then holds the clip's markers to the data.
> - Everything is keyed by the **move id**, so every stage knows the names of its outputs before it starts ([[Combat Asset Naming and Folder Structure]]).
> - The sheet carries a **`status` column** (`pitch`, `data`, `greybox`, `anim`, `vfx`, `sfx`, `integration`, `test`, `approved`, `shipped`). Only `approved` and `shipped` moves go into live builds; the rest are in test places only, with templates in `ServerStorage.Combat.TestKits`.
> - Ship = packages published, every place published from one commit, patch notes from the data diff, servers restarted ([[Roblox Packages for Combat Content]]).

Labels: **[Ours]** this process · linked notes carry their own labels.

## The stages

| # | Stage | Output (named by move id) | Gate reviewer | Gate passes when |
|---|---|---|---|---|
| 0 | Pitch | One-line identity, role, counterplay | Design lead | Role and answer are clear |
| 1 | Data | `moves.csv` + `hits.csv` rows, hook ids | Design lead | Exporter passes; budget within band |
| 2 | Greybox | Playable move with placeholder assets | Design + combat programmer | Feels right with no art; dummies show the intended frame advantage |
| 3 | Animation | Published clip, group-owned, in `AssetIds` | Animation lead | Markers match data; reads on R6 at gameplay distance |
| 4 | VFX | `<move id>_<beat>` templates in the dev library | VFX lead | Within budget; readable; detail tiers work |
| 5 | SFX | Bank entries, group-owned uploads | Audio owner | Mix sits under the hit; cooldown and voice caps respected |
| 6 | Integration | Audits green; preload list updated | Combat programmer | All automated checks pass |
| 7 | Test | Test report | Design lead + QA | Latency, load and fairness checks pass |
| 8 | Approval and ship | `status = approved`, release | Lead who publishes | Release checklist done |

### 0. Pitch
- Write the identity sentence and the slot (starter, extender, ender, mobility, counter, special, ult): [[Ability Kit Design Principles]].
- Name the role and the counterplay contract (tell, startup, answer, punish): [[Move Roles and Counterplay]].
- Pick the move id now (`<kit>_<move>`). It never changes after this.

### 1. Data
- Fill the row from [[Move Sheet Template]]: startup, active, recovery per outcome, cooldown, cost, tags, windows, cancels; one `hits.csv` row per hit with marker name, shape, damage, stun, knockback and **hook ids** (`<move id>_<beat>`).
- Check the power budget: [[Power Budget and Kit Balancing]]; starting numbers: [[Combat Balancing Numbers]].
- Run the exporter; fix every error it prints: [[Spreadsheet to Luau Move Data Pipeline]]. Schema reference: [[Move Data Schema]].
- Add placeholder rows to `assets.csv` (`rbxassetid://0`) for the clip and banks. The audit will fail until they're real, which is the point.

### 2. Greybox
- Play the move with a placeholder pose clip (or a Studio-only test clip, never shipped), `base_*` VFX and stock SFX hooked through the real ids.
- Test on [[Training Dummies for Combat Testing]] in Block, Mash and Counter modes; read frame advantage and true-combo gaps.
- If it doesn't work as a greybox, fix the data now. Art won't save a bad move.

### 3. Animation
- Animate to the data timing: [[Combat Animation Timing]], [[Anticipation Contact Follow-through]], [[Posing and Silhouette on R6]]; tool workflow in [[Styl Workflow - Ability with VFX]] or [[Blender to Roblox R6 Animation Pipeline]].
- Place markers with the exact names from `hits.csv` ([[Markers for Hitboxes and VFX]]); set the priority from the layer plan ([[Animation Priorities Blending and Layering in Roblox]]).
- Export Baked step 1 and publish **with the group as creator** ([[Styl Exporting and Publishing]]); title `CC_anim_<move id>_v<n>`.
- Put the new id in `assets.csv`/`AssetIds` with owner and source path ([[Asset Registry and Preloading]]). Save the Styl project file to the backup folder.
- Gate: run the marker audit ([[Server-side Animation Markers and Clip Timing]], [[Validating Move Data at Startup]]); check against [[Refinement Pass Checklist]].

### 4. VFX
- Build templates named exactly as the hook ids, composed from the `base_*` set ([[Building an Effect Library]]); anatomy and timing: [[Anime Impact VFX Anatomy]], [[VFX Timing and Layering]]; class look: [[Weapon Trails and Impact VFX by Class]].
- Forge users: every emitter has `EmitCount`, no stray Sounds, no `Enabled` attribute on non-screen parts ([[VFX Forge Gotchas and Version Differences]]).
- New textures: upload as the group, check after moderation ([[Uploading and Testing VFX Textures in Roblox]]); add to the registry's `tex` table.
- Publish to the **dev** library package only.
- Gate: [[VFX Performance Budgets]] cost audit and [[VFX Refinement Checklist]]; check the low-detail tier ([[Graphics Quality and VFX Scaling]]).

### 5. SFX
- Design and layer: [[Hit Sound Layering Recipes]], [[Weapon Class Sound Sets]]; edit and master: [[Editing and Mastering Combat SFX]].
- Upload as the group (audio is private to the uploader otherwise), title `CC_sfx_<bank>_<nn>`, add to the registry with the licence in the manifest ([[Combat Audio in Roblox - Sound vs Audio API]], [[Free Combat SFX Sources and Licences]]).
- Gate: priority and ducking against the rest of the fight ([[Combat Mix and Priority]]).

### 6. Integration
- CI: exporter, `MoveValidator` under Lune, `AssetAudit` (no placeholders, owners = group, every hook has a template and bank), stray-id grep ([[Asset Registry and Preloading]]).
- Add the clip and textures to the kit's preload list; register the VFX numeric id (append-only) for the network ([[Client-side VFX Replication Pattern]], [[Replicating VFX and Sounds]]).
- Server start in the test place: engine checks warn about nothing.

### 7. Test
- Two clients at 100 ms and 250 ms: hit timing, parry and block feel ([[Ping and Parry Fairness]], [[Network Feel and Latency Budgets]]).
- A crowded fight: VFX and voice caps, frame time on a phone ([[Combat Performance Budget at 20+ Players]], [[Combat Load Testing Plan]]).
- Live test server: clip load check passes (group ownership proven), first use after join isn't late or silent.
- Feel pass: [[Feel Refinement Process]], [[Polish Checklist]].

### 8. Approval and ship
- Lead sets `status = approved`. Move the templates from TestKits into the dev library, then promote dev → stable package.
- Release order: inner packages → test place → Update All → **publish every place from one commit** → restart servers ([[Roblox Packages for Combat Content]]).
- Patch notes from the snapshot diff ([[Spreadsheet to Luau Move Data Pipeline]]); live tweaks afterwards through [[Live Tuning and Balance Configs]].
- Backups: `.rbxm` of the library, release tag in Git, sources filed by key ([[Asset Ownership Backups and Creator Store Hygiene]]).

## Sending a move back

| Problem found at | Goes back to |
|---|---|
| Animation can't hit the data timing and still read | Data (change the numbers in the sheet, never in the clip only) |
| VFX hides the tell or the startup | VFX, then re-check the gate in Test |
| Marker audit mismatch | Animation (move the marker) or Data (if the new timing is better) |
| Budget or balance issue in Test | Data, then re-run Greybox checks |
| Permission or load failure | Upload again as the group, or grant the universe |

The rule: **the data is the truth.** Any change in timing goes through the sheet, so validators, patch notes and the server stay correct.

## Common mistakes

- Animating before the data row exists, then bending the numbers to fit the clip.
- Polishing VFX for a move that fails as a greybox.
- Skipping the live-server load check because "it plays in Studio".
- Artists publishing straight into the stable library package.
- Approving a move tested only at 0 ms ping.
- Shipping a move whose templates still sit in ReplicatedStorage under a temporary name.

## Checklist

- [ ] Move id chosen at pitch; status column updated at every gate.
- [ ] Exporter, validator, asset audit and stray-id grep green.
- [ ] Clip and sounds group-owned; registry rows have owner, source and licence.
- [ ] Greybox, latency, crowd and live-load tests passed.
- [ ] Packages promoted dev → stable; every place published from one commit; servers restarted.
- [ ] Patch notes from the data diff; backups filed.

## Sources

- Assembled from this vault's notes, linked per stage.
- LihFolk Vault V2: Packages and Shared Assets Across Places; Animation Asset Permissions and Groups

Related: [[Combat Craft Start Here]] · [[Combat Systems MOC]] · [[Combat Asset Naming and Folder Structure]] · [[Asset Registry and Preloading]] · [[Roblox Packages for Combat Content]] · [[Asset Ownership Backups and Creator Store Hygiene]]

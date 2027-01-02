---
tags: [template, move-study, breakdown, frame-data, move-data, styl-animator, vfx-forge, sfx, qa, workflow]
source_confidence: rule-of-thumb (structure generalised from two studies written on 2026-11-05, Flowing Water and Fire Blade; each linked note carries its own confidence)
updated: 2026-11-05
---
# Move Study Template

> [!tldr]
> - Use this to study **one reference move end to end** and turn it into a buildable plan. Copy the block below into `07 Game Breakdowns/Move Study - <move>.md`.
> - Order: **source sweep → reconstruction (15 fields) → build plan (MoveDef, Styl, Forge, SFX, QA)**. Each section links the vault notes that define how to fill it.
> - Label every value: **[Wiki]**, **[Patch]** (with date), **[Guide]**, **[Measured]** (frame-stepped), **[Ours]**, **⏯** (needs frame-stepping), **[Conflict]**. Never let an **[Ours]** number pass as a game's real number.
> - Visual and audio details are almost never written down. Say so, mark them ⏯, and design your own layers instead of copying the game's.
> - Worked examples: [[Move Study - Flowing Water]] (TSB, multi-hit lunge starter, thin sources) · [[Move Study - Fire Blade]] (Deepwoken, slow guard-break mantra, rich patch history).

## How to use it
1. **Pick a documented move.** One wiki row and nothing else makes a short study. Check the wiki's page revision date and the game's version history first.
2. **Sweep sources in this order:** the wiki via the MediaWiki API (`https://<wiki>.fandom.com/api.php?action=parse&page=<Page>&prop=wikitext&format=json&redirects=1`; mantra and skill pages often redirect to a parent page), related mechanics pages (status effects, combat mechanics, telegraphs), the **version history** (search every year for the move name), then community guides. Record what each gives and how stale it is.
3. **Reconstruct** the 15 fields. Write the game's value and your build's value side by side.
4. **Build plan**: the data first, then animation, VFX and SFX timed to it ([[New Move Production Workflow]]).
5. **List the gaps** you'll frame-step later ([[Frame-Stepping Method for Combat Footage]]). Wiki GIFs are a fallback visual source, but GIF frame delays are unreliable for timing.
6. Paraphrase. Don't copy text, names of assets or files from the game ([[Free Combat SFX Sources and Licences]], [[Free VFX Texture Sources and Licences]]).

## The template

````markdown
---
tags: [breakdown, move-study, <game>, <role>, ...]
source_confidence: <level> (<what came from where, page revision dates, what is reconstructed>)
updated: YYYY-MM-DD
---
# Move Study - <Move name>

> [!tldr]
> - What it is (game, character or element, one-line mechanic, headline numbers with labels)
> - Its key rule
> - What's missing (⏯)
> - How we'd build it (records, clips, templates)
> - Top 3 lessons

Labels: [Wiki] · [Patch] · [Guide] · [Measured] · [Ours] · ⏯ · [Conflict]

## 1. Source sweep
| Source | What it gives | Reliability (revision date) |
|---|---|---|
### Patch timeline
| Date | Change |
|---|---|
[Conflict] notes: ...

## 2. Reconstruction
### Purpose and role
### Inputs
| Input | Value | Source |
### Frame data
| Phase | Game value | Our value | Confidence |
(startup, active, recovery hit/block/whiff, cooldown, feint window, armor/i-frames, advantage)
### Damage, posture, stun, status
| Item | Game | Ours |
### Hitbox shape and reach
### Cancels
### Counterplay
| Field | Value |  (tell, answer, punish, escape, weakness)
### Animation beats
| Beat | What |  (anticipation, hold, contact, follow-through)
### VFX layers, in order
### SFX layers
### Camera
### UI feedback

## 3. Build it in our stack
### MoveDef record(s)
```lua
-- schema 1 record(s); then "Sheet-only fields" and "Candidates for schema 2"
```
### Styl Animator plan (60 fps)
| Frame | Pose | Preset |
Markers: ...
### VFX Forge template plan
| Template (hook id) | Layers | Notes |
### SFX layer list
| Event (marker) | Layers | Length |
### QA card
```
Move: <id>   Build:   Tester:   Date:
Sheet: ...
| Row | Expected | 0 | 100 | 250 |
S1–S14 + extras
```

## Common mistakes
## Checklist
## Sources
Related: [[Move Study Template]] · ...
````

## Field guide (what to read per section)

| Section | Fill it with | Read |
|---|---|---|
| Source sweep | Wiki parse, mechanics pages, version history, guides; revision dates | [[How to Break Down a Combat Game]] (for open items; don't tick it from a study) |
| Purpose and role | One primary role, secondary weaker; the kit's identity rule | [[Move Roles and Counterplay]] · [[Ability Kit Design Principles]] · [[Kit Structures in TSB JJS and Deepwoken]] |
| Inputs | Key, direction, variants, hold, cancel input | [[Cross-Device Combat Input Architecture]] · [[Mobile Combat Button Layout]] · [[Gamepad Combat Mapping]] |
| Frame data | Seconds from cast start; recovery per outcome; windows absolute | [[Combat Balancing Numbers]] · [[Combat Animation Timing]] · [[Choosing Parry and Feint Values for Roblox]] · [[Deepwoken Parry Feint and Posture Numbers]] |
| Damage, posture, stun | % HP, posture on block, hitstun/blockstun, knockback, status | [[Power Budget and Kit Balancing]] · [[Stun Hitstun and Knockback]] · [[Block Parry and Posture]] · [[Status Effects]] · [[Combo Scaling Resets and Air Combos]] |
| Hitbox | Shape, size, offset, sweep, samples, maxRange | [[Hitbox Design]] · [[Hitboxes vs Hurtboxes and Reach]] · [[Friendly Fire and AoE Rules]] |
| Cancels | Feint window and cost; cancel into/out of; auto-branches | [[Input Buffering Cancels and Feints]] · [[Feint and Mix-up Design Across Games]] · [[Cooldowns Stamina and Resources]] |
| Counterplay | Tell, answer, punish, escape, weakness; answer-matrix row | [[Move Roles and Counterplay]] · [[Grab Escapes Techs and Edge Cases]] · [[Anti-Spam and Whiff Penalties]] |
| Animation beats | Anticipation, hold, contact, follow-through; R6 posing | [[Anticipation Contact Follow-through]] · [[Anime Holds and Limited Animation on R6]] · [[Posing and Silhouette on R6]] · [[Heavy and Critical Attacks]] · [[Paired Grab Animations]] · [[Deepwoken Mantra Casting Animation]] |
| VFX layers | In emit order; colour = answer; status visuals | [[Anime Impact VFX Anatomy]] · [[VFX Timing and Layering]] · [[Color and Value for Readable VFX]] · [[Deepwoken Mantra VFX Language]] · [[Element Themes]] · [[Status Effect VFX Language]] |
| SFX layers | Whoosh, transient, body, tail, sub, sweetener | [[Hit Sound Layering Recipes]] · [[Weapon Class Sound Sets]] · [[Combat Sound Design]] · [[Deepwoken Combat Audio and UI Cues]] |
| Camera | Shake, FOV, hit-stop, cinematic or not | [[Camera Shake]] · [[Combat Camera]] · [[Hit-Stop and Impact Frames]] · [[Air Combo Camera and Feel]] |
| UI feedback | Damage numbers, posture, status icons, cooldowns, armor indicator | [[Damage Numbers and Hit Indicators]] · [[Health and Posture Bars - Implementation]] · [[Cooldown and Status Display]] · [[Combat HUD Design]] · [[Combat HUDs Compared]] |
| MoveDef | Schema 1 record(s); sheet-only fields; schema 2 candidates | [[Move Data Schema]] · [[Move Sheet Template]] · [[Validating Move Data at Startup]] · [[Spreadsheet to Luau Move Data Pipeline]] · [[Combat Asset Naming and Folder Structure]] |
| Styl plan | 60 fps frames, presets, joints keyed, markers named as in `hits` | [[Styl Worked Example - 3-Hit R6 M1 Chain]] · [[Styl Workflow - Ability with VFX]] · [[Styl Keyframing and Timeline]] · [[Styl VFX, Sound Events and Markers]] · [[Styl Exporting and Publishing]] · [[Markers for Hitboxes and VFX]] |
| Forge plan | One template per hook id; layers with Forge attributes; 1.4.5 traps | [[Forge Worked Example - Full Punch Impact]] · [[Workflow - Slash Arc in VFX Forge]] · [[VFX Forge Gotchas and Version Differences]] · [[VFX Performance Budgets]] · [[Building an Effect Library]] |
| SFX list | Per marker: layers and target length; voice caps | [[Hit Sound Layering Recipes]] · [[Combat Mix and Priority]] · [[Editing and Mastering Combat SFX]] |
| QA card | S1–S14 with expected values written first; move-specific extras | [[Combat QA Test Matrix]] · [[Training Dummies for Combat Testing]] · [[Automated Combat Tests]] |

## Patterns the two studies found
| Pattern | Where | What to do |
|---|---|---|
| Hit-confirmed branch (lunge → locked flurry) | Flowing Water | Two records plus an auto-cancel on hit; propose `branch.onConfirm` for schema 2 |
| Multi-hit flurry | Flowing Water | One combo-scaling step for the whole flurry; capped hit-stop; one damage number |
| Tiered move (base / guard-break) | Fire Blade | Separate generated rows; the tell changes when the answer changes |
| Status on hit, mana cost | Fire Blade | Sheet-only today; propose `HitEvent.status` and `cost.ether` |
| Feint-bait startup | Fire Blade | Identical windup on real and cancelled casts; VFX cleared on cancel |
| Stale wiki | Both | Record the revision date; prefer dated patch lines; flag conflicts |

## Common mistakes
- Writing a game's number and your own number in one column, so nobody can tell which is real.
- Studying a move from one wiki row and calling the reconstruction "data".
- Skipping the version history. Patch lines are dated, and wiki infoboxes often aren't.
- Describing VFX "from memory" without footage. Mark it ⏯.
- Copying the game's damage straight into our power budget.
- Building art before the MoveDef record passes the validator.
- Forgetting the blocked, parried and cancelled versions of the move's presentation.

## Checklist
- [ ] Source sweep table with revision dates; patch timeline searched year by year
- [ ] All 15 reconstruction fields filled, each value labelled
- [ ] MoveDef record(s) written; sheet-only fields and schema 2 candidates listed
- [ ] Styl plan: frames at 60 fps, markers named exactly as `hits[].marker`
- [ ] Forge plan: one template per hook id, 1.4.5 traps handled
- [ ] SFX list per marker; QA card with expected values
- [ ] Gaps listed as ⏯; note added to [[Game Breakdowns MOC]]

## Sources
- Generalised from [[Move Study - Flowing Water]] and [[Move Study - Fire Blade]] (2026-11-05)
- MediaWiki API parse endpoint (`action=parse&prop=wikitext`), as used throughout this vault

Related: [[Combat Craft Start Here]] · [[New Move Production Workflow]] · [[Move Sheet Template]] · [[Move Data Schema]] · [[Game Breakdowns MOC]]

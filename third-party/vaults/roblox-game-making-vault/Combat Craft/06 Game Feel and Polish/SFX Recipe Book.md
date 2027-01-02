---
tags: [audio, sfx, recipes, combat, index, roblox, game-feel]
source_confidence: medium-low (layer anatomy, priority and mix rules come from the vault's sound notes and published game-audio guides; every search term, processing value, length and bank number is rule of thumb, not auditioned or playtested)
updated: 2026-11-05
---
# SFX Recipe Book

> [!tldr]
> - **Fourteen combat sound recipes in 14 notes**, built to pair with the [[Forge Recipe Book]] VFX templates. Each gives role, priority and moment tier, length, layers (transient / body / tail / sweetener / sub), free CC0 / royalty-free search terms per layer, an Audacity and Reaper processing chain, a peak target, variations, the sync point against the Forge recipe's frames, and Roblox Audio API bank settings.
> - The 15 requested sounds are grouped into 12: light and heavy whoosh share a note, block thud and chip share a note, and the charge loop and its release share a note.
> - **Shared rules:** layers aligned on one sample, file starts on the transient, one-shots **peak-normalised to −1 dBFS** (runtime layers such as subs and sweeteners −3 to −6 dBFS), loops **loudness-normalised**, mono 48 kHz for 3D. Escalate with layers, not volume. **Never early**; 0 to 30 ms late fuses.
> - **Outcome sounds (block, parry, perfect parry, guard break) are never predicted, never pitch-jittered** (parry and guard break), and play on the never-ducked **Defensive** bus at priority 5.
> - Everything is a starting point: nothing here has been auditioned in game. Search terms describe what to look for; nothing was downloaded.

Revised 2026-11-05: logged the missing pierce impact recipe under "Gaps and conflicts" (conflict 17 in [[Weapon Movesets - Full Data]]).
Revised 2026-11-05: gap closed by recipe 14, [[SFX Recipe - Pierce Thrust]] (whip snap + narrow thock + dry spray, thrust whoosh cut at contact), paired with [[Forge Recipe - Pierce Thrust]] (`Pierce_Thrust`); the gap line is removed.
Revised 2026-11-05: added recipe 13, [[SFX Recipe - Beam Attack]] (start, two-layer hold loop, impact loop at the end point, end). The guard-break sound now pairs with [[Forge Recipe - Guard Break]]. Both gaps below are closed.

Labels used in the recipes: **[Vault]** · **[LihFolk]** read-only V2 notes · **[Guide]** published game-audio guide · **[Docs]** Roblox docs · **[Rule of thumb]** · **[Unverified]** menu names, library naming or pack contents.

Revised 2026-11-05: weapon-trail markers renamed `TrailOn` / `TrailOff` → **`TrailStart` / `TrailEnd`** (Value `Blade`, or `BladeL` for an off-hand blade), the one pair in [[Markers for Hitboxes and VFX]] (inconsistency 3 in [[Styl Weapon Recipe Book]]).

## The fourteen recipes
| # | Sound | Note | Role | Priority tier (own / opponent / others) | Moment tier | Length | Jitter | Bus (duelists) |
|---|---|---|---|---|---|---|---|---|
| 1 | Light + heavy whoosh | [[SFX Recipe - Whoosh Light and Heavy]] | Swing, speed; heavy = telegraph | 2 / 3 (heavy 4) / 4 | T0 | 80–220 ms / 250–400 ms | per class, ±3–8 % | Combat |
| 2 | Fist hit light | [[SFX Recipe - Fist Hit Light]] | M1 punch contact | 2 / 3 / 4 | T0 | 120–200 ms | ±5 % | Combat |
| 3 | Fist hit heavy | [[SFX Recipe - Fist Hit Heavy]] | Ender, heavy punch | 2 / 3 / 4 | T0 | 300–500 ms + sub | ±3 % | Combat |
| 4 | Blade hit | [[SFX Recipe - Blade Hit]] | Sword/katana contact | 2 / 3 / 4 | T0 | 150–300 ms | ±5 % | Combat |
| 5 | Block thud + chip | [[SFX Recipe - Block Thud and Chip]] | Blocked; blocked but chipped | 1 (both duelists) / 4 | T0 | 100–200 ms; chip +200–300 ms | ±3 % | **Defensive** |
| 6 | Parry ring | [[SFX Recipe - Parry Ring]] | Signature: the turn swapped | 1 / 4 | T1 | 400–800 ms | **none** | **Defensive** |
| 7 | Perfect parry | [[SFX Recipe - Perfect Parry]] | Parry core + sub + partial | 1 / 4 | T2 | 0.8–1.2 s | **none** | **Defensive** |
| 8 | Guard break | [[SFX Recipe - Guard Break]] | Guard open, descending | 1 / 4 | T2 | 0.6–1 s | **none** | **Defensive** |
| 9 | Dash | [[SFX Recipe - Dash]] | Movement; evasion info | 2 / 3 / 4 | T0 | 250–400 ms + arrival | ±4 % | Combat |
| 10 | Ground slam / crater | [[SFX Recipe - Ground Slam and Crater]] | Heaviest non-ult impact | 2 / 3 (4) / 4 | T0 (ult T4) | 1–1.8 s + sub | ±3 % | Combat |
| 11 | Lightning crack | [[SFX Recipe - Lightning Crack]] | Element strike + warning | 2 / 3 (warning: 1 for the target) / 4 | T0 | 0.8–1.5 s; warning 0.3–0.5 s | ±4 %; warning none | Combat; warning Defensive for the target |
| 12 | Charge-up loop + release | [[SFX Recipe - Charge-up Loop and Release]] | Telegraph loop, payoff | 2 / 3 (4) / 4 | T0 | loop 1.5–3 s; release 0.5–1 s | loop none; release ±3 % | Combat |
| 13 | Beam attack (start, hold loop, impact loop, end) | [[SFX Recipe - Beam Attack]] | Telegraph loop; where it hits; "it stopped" | 2 / 3 (4) / 4 | T0 (ult T4) | start 0.3–0.5 s; loops 1.5–3 s; end 0.5–0.9 s | loops none; start/end ±3 % | Combat |
| 14 | Pierce thrust (spear, rapier) + thrust whoosh | [[SFX Recipe - Pierce Thrust]] | Thrust contact; "it reached" | 2 / 3 / 4 | T0 | 120–220 ms (heavy 250–350 ms) | ±4 %; crit none | Combat |
Priority tiers from [[Combat Mix and Priority]] (1 danger and defence ... 5 world); moment tiers from [[Special Moment Feedback Tiers]].

## Sound pairing with the Forge recipes
| SFX recipe | Forge recipe (template) | Sync point (60 fps) |
|---|---|---|
| Light whoosh | [[Forge Recipe - Light Slash Arc]] (`Slash_Light_A/B`) | whoosh peak at f0–f2 (glint f0, contact f2); start on `TrailStart` |
| Heavy whoosh | [[Forge Recipe - Shockwave Ring]] (`Shockwave_Air`), [[Forge Worked Example - Full Punch Impact]] | starts in the wind-up, peak at f−2 to f0 |
| Fist hit light | [[Forge Recipe - Punch Impact Light Variant]] (`Punch_Impact_Light`) | transient at f0 (`Hit` marker) with the flash f0–f3 |
| Fist hit heavy | [[Forge Worked Example - Full Punch Impact]] (`Punch_Impact`) | transient + sub at f0; sub fills the hit-stop |
| Blade hit | [[Forge Recipe - Light Slash Arc]] | transient at contact f2, not the f0 marker |
| Block thud + chip | [[Forge Recipe - Block Spark and Perfect-Parry Flash]] (`Block_Spark`, `Block_Spark_Chip`) | thud at f0 with the steel pop; grit f1–f18 with the falling grit |
| Parry ring | same note (`Parry_Spark`) | transient at f0 with the 5-frame star; ring blooms f1–f10 |
| Perfect parry | same note (`Parry_Perfect`) | transient + sub at f0 (frozen star); partial at f2 (ring 2); rise resolves at f9 |
| Guard break | [[Forge Recipe - Guard Break]] (`Guard_Break`); posture shatter in [[Health and Posture Bars - Implementation]] | clang + crack + sub at f0 with the crack glint; boom fills the f0–f7 freeze; descending ring from f7 as the shards fall |
| Dash | [[Forge Recipe - Dash Afterimage Burst]] (`Dash_Burst`, `Dash_Arrive`) | scuff at f0; arrival file at f15 (the real dash end) |
| Ground slam / crater | [[Forge Recipe - Ground Crater with Rocks]] (`Crater_Heavy`), [[Forge Recipe - Shockwave Ring]] (`Shockwave_Ground`) | duck before f0; crack + sub at f0; tail under f2–f70 dust; optional settle at f90–f150 |
| Lightning crack | [[Forge Recipe - Lightning Strike]] (`Lightning_Strike`) | warning buzz f−24 → f0; crack at f0; stutter at f3 and f6 (bolts B, A′) |
| Charge loop + release | [[Forge Recipe - Charge-up Aura]] (`Charge_Loop`, `Charge_Release`) | bed at f0; whine at f36; ready ping at f60; release at r0 |
| Beam attack | [[Forge Recipe - Beam Attack]] (`Beam_Attack`) | start + sub at f0 (muzzle flash); roar + crackle at f3 (beams open); impact loop on the moving End; end file at f3 + 0.9H (fade), loops out over 120 ms |
| Pierce thrust | [[Forge Recipe - Pierce Thrust]] (`Pierce_Thrust`, `Pierce_Heavy`) | thrust whoosh peaks at f−2 and is cut at f0; transient at f0 (`Hit` marker) with the puncture flash f0–f4; tail under the sparks f0–f11 |

## Shared defaults (every recipe assumes these)
**Pipeline:** clean → trim → fade → EQ → layer → glue → normalise → export ([[Editing and Mastering Combat SFX]]). Fade-in 0.5 to 1 ms on anything with a transient; whooshes and swells keep a 30 to 60 ms rise instead. High-pass 30 to 40 Hz on everything except subs.

**Loudness:** baked one-shots peak −1 dBFS; runtime layers (sub, chip, element sweeteners) −3 to −6 dBFS; loops around −20 LUFS integrated, peak under −3 dBFS. Final levelling is in Roblox per bank, by measurement. The whole-game target is about −16 LUFS with true peak at or below −1 dBTP on a recorded fight.

**Bake vs runtime layers:** bake each sound's layers into **one file per variant**. Keep only reusable pieces as runtime layers: the shared sub (`sh_sub_*`), the chip sweetener, element sweeteners ([[Hit Sound Layering Recipes]]).

**Variation:** swap takes, not just pitch; never the same take twice in a row; pitch jitter shrinks with weight (daggers ±8 %, fists and swords ±5 %, greatswords ±3 %); +1 semitone per M1 step, capped at 4 ([[Weapon Class Sound Sets]]). **No jitter** on parry, perfect parry, guard break, warnings, charge loops, ready pings and UI.

**Bank triplet** (the `Bank` shape from [[Combat Audio in Roblox - Sound vs Audio API]]): each sound registers up to three banks on the same files:
| Bank | Who plays it | Spatial | Bus | Priority | Volume |
|---|---|---|---|---|---|
| `name` | the player who caused it (whoosh, predicted hit) or the duelists (outcomes) | no (2D: the camera is 10 to 20 studs back) | Combat, or Defensive for outcomes | 4 (outcomes 5) | 1× |
| `name@3d` | the opponent / victim | yes | Combat | 3 (telegraphs 4) | ~0.9× |
| `name@far` | onlookers | yes, simpler file (no sub) | Combat | 2 | ~0.7× |
The module has a fixed priority per bank, so promotion of "your opponent" from tier 4 to tier 3 is done by choosing `@3d` instead of `@far` on the client.

**Roll-off** ([[Combat Audio in Roblox - Sound vs Audio API]]): M1 whooshes and hits 6–10 / 80–120 studs; parry, block, guard break 8–12 / 120–150; abilities 10–15 / 150–250; slams and ultimates 20–40 / 300–600.

**Who triggers what:** whoosh, dash, charge and predicted neutral contact play locally; outcomes come from the reliable `CombatOutcome` remote; onlooker impacts from the `UnreliableRemoteEvent` broadcast; others' whooshes from their replicated animation markers ([[Replicating VFX and Sounds]], [[Client Prediction of Combat Feedback]]).

**File naming:** `wpn_<class>_<role>_<nn>`, `sh_<shared>_<nn>` (parry, guard break, block, chip, sub), `mv_<move>_<nn>`, `el_<element>_<role>_<nn>`.

**Sources and licences:** Freesound with the licence filter set to CC0 (the FAQ's "Free Cultural Works" option also includes CC BY), Sonniss GDC bundles (royalty free, no attribution, no redistribution, no AI training), Kenney (CC0; the Impact Sounds pack has 130 files). Keep raw files out of the Creator Store and upload private to the group that owns the game ([[Free Combat SFX Sources and Licences]]). Signature sounds (parry, perfect parry, guard break) are designed in-house.

## Gaps and conflicts
- ~~No Forge VFX recipe for guard break~~: resolved 2026-11-05 by [[Forge Recipe - Guard Break]].
- ~~No SFX recipe for the beam attack~~: resolved 2026-11-05 by [[SFX Recipe - Beam Attack]]. **The shockwave ring still has no SFX recipe of its own**; it is covered by the heavy whoosh (air) and slam (ground).
- **Loudness method conflict.** This vault peak-normalises one-shots to −1 dBFS ([[Editing and Mastering Combat SFX]]). The LihFolk `lihfolk-sfx` skill normalises every one-shot to **−18 LUFS momentary max** with a −1 dBTP limit, so per-layer `volume` becomes the whole mix. Both are defensible; pick one per project. These recipes follow the vault.
- **Source tier conflict.** The LihFolk skill prefers Roblox-licensed Creator Store audio and paid libraries and drops ZapSplat; this vault uses free CC0 sources. Both agree on private uploads and no redistribution.
- **Search terms are unverified against the libraries.** Sonniss file naming varies by publisher; Kenney pack contents other than the Impact Sounds file count were not checked file by file.
- **Written sources only.** The A Sound Effect and Designing Sound searches returned no article specifically on fighting-game hit layering; the recipes lean on the vault's existing notes, Violet Recording, Pixflow, Source Audio and the God of War interview. GDC talks and YouTube tutorials were not available.
- **Nothing auditioned.** Every value needs a listen test in Studio with the matching Forge VFX and the blind, crowd, phone and fatigue tests from [[Combat Mix and Priority]].

## Common mistakes
- Treating a recipe's numbers as final instead of a first pass.
- Building outcome sounds (block, parry, guard break) that differ only in volume; they collapse after distance and compression.
- Randomising learned cues.
- Sub layers on light hits, onlooker copies or every move.
- Sound files that start with silence, so every hit is late.
- Runtime-layering four files per hit in a crowded server instead of baking.

## Checklist
- [ ] Each of the 14 recipes built with its takes and named by convention.
- [ ] Bank triplets registered; Defensive bus for outcomes; priorities set.
- [ ] Each sound synced against its Forge template in Studio by frame-stepping a recording.
- [ ] Manifest row per uploaded id (source, licence, uploader, date, peak time).
- [ ] Blind, crowd, latency, phone, fatigue and silence tests passed.
- [ ] Gaps above logged in the open questions (not ticked here).

## Sources
- Vault: [[Hit Sound Layering Recipes]], [[Weapon Class Sound Sets]], [[Editing and Mastering Combat SFX]], [[Combat Audio in Roblox - Sound vs Audio API]], [[Combat Mix and Priority]], [[Free Combat SFX Sources and Licences]], [[Special Moment Feedback Tiers]], [[Forge Recipe Book]].
- Violet Recording, "How to Make Impact and Hit Sounds" and "How to Design Weapon Sounds for Games": https://violetrecording.com/how-to-make-impact-sounds/ · https://violetrecording.com/how-to-design-weapon-sounds/
- Pixflow, punch and impact sounds for fight scenes: https://pixflow.net/blog/punch-impact-sound-effects-for-fight-scenes/
- Source Audio, "Audio Production Essentials: How to Create Impact Hits": https://www.sourceaudio.com/?p=5135
- A Sound Effect, God of War sound interview: https://asoundeffect.com/god-of-war-sound/
- Freesound FAQ (licences, CC0, licence filter): https://freesound.org/help/faq/
- Sonniss GDC bundle licence: https://sonniss.com/gdc-bundle-license/
- Kenney, Impact Sounds (130 files, CC0): https://kenney.nl/assets/impact-sounds
- Roblox docs, AudioEmitter (`SetDistanceAttenuation`): https://create.roblox.com/docs/reference/engine/classes/AudioEmitter · audio objects: https://create.roblox.com/docs/audio/objects
- LihFolk Vault V2: "Combat Sound Design and Feedback", "Feedback Timing - Sound Visual and Haptic Sync", "Sound Design Pitfalls - Reused Ids Onsets and Layered Loops", `lihfolk-sfx` skill.

Related: [[Game Feel MOC]] · [[Combat Sound Design]] · [[Forge Recipe Book]] · [[VFX Forge MOC]]

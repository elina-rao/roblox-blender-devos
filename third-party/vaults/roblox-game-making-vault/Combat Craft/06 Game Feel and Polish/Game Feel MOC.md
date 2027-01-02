---
tags: [moc, game-feel, polish, index]
source_confidence: medium
updated: 2026-11-05
---
# Game Feel MOC

> [!tldr]
> - Map of the game feel and polish notes for a Deepwoken-style R6 anime PvP game.
> - Start with [[Game Feel Principles for Combat]], build contact feedback with [[Hit-Stop and Impact Frames]] and [[Camera Shake]], then tune with [[Feel Refinement Process]] and ship against [[Polish Checklist]].

Revised 2026-11-05: Haptics entry marks HapticService as deprecated ([[API Facts Checked]] #1).

Revised 2026-11-05: added [[Feel Preset Library]] (one table of feedback values per move tier, plus a strict Luau preset module).

Revised 2026-11-05: combat sound kit now links every `SFX Recipe - *` note (including [[SFX Recipe - Pierce Thrust]]) and every `Forge Recipe - *` note (including [[Forge Recipe - Pierce Thrust]]); SFX Recipe Book count corrected from 12 to 14.

## Start here

- [[Game Feel Principles for Combat]]: what feel is made of, the feedback ladder, contrast.

## Contact feedback (the hit stack)

- [[Hit-Stop and Impact Frames]]: durations, Sakurai's eight techniques, catch-up `AdjustSpeed` sketch, impact frames.
- [[Camera Shake]]: trauma, Perlin noise, directional kicks, strict Luau sketch (untested).
- [[Screen Effects]]: Highlight flash, ColorCorrection, blur, timing rules.
- [[Combat Sound Design]]: layers, peak alignment, variation, mixing for PvP.
- [[Haptics and Rumble]]: HapticEffect (current) and the deprecated HapticService patterns.
- [[Deepwoken Combat Audio and UI Cues]]: per-verb cooldown icons, shaky-block posture glow, parry and telegraph sounds, the auto-parry problem.
- [[Feel Preset Library]]: one consolidated table for 16 move tiers (M1 light to ult KO and the low-HP state): hit-stop (attacker screen / victim and onlookers), trauma, FOV, flash, impact frames, slow-mo, sound bus, rumble, callout, who sees what; 15 source conflicts listed with picks; a strict, frozen `FeelPresets.luau` data module checked in Lune.

## Combat sound kit

- [[Free Combat SFX Sources and Licences]]: Sonniss GDC, Kenney, Freesound CC0, Pixabay, Zapsplat, OpenGameArt, BBC limits, Roblox library; attribution and no-ripping rules.
- [[Hit Sound Layering Recipes]]: whoosh, bite, thud, pierce, clang, parry ring, guard break, slam with sub, body fall, footsteps, elements, UI.
- [[Weapon Class Sound Sets]]: per-class banks for fists, daggers, swords, spears, greatswords; pitch/volume jitter; string escalation; file naming.
- [[Editing and Mastering Combat SFX]]: Audacity and Reaper workflows, trim and fades, peak vs LUFS, Roblox export rules.
- [[Combat Audio in Roblox - Sound vs Audio API]]: upload and privacy rules, client vs server playback, roll-off, voice limits, strict Luau pooled player (untested).
- [[Combat Mix and Priority]]: priority tiers, buses, sidechain ducking (untested sketch), voice budget, fairness and mix tests.
- [[SFX Recipe Book]]: 14 combat sound recipes paired with the VFX Forge recipes (whooshes, fist and blade hits, pierce thrust, block and chip, parry, perfect parry, guard break, dash, slam, lightning, charge loop, beam); layers, CC0 search terms, Audacity/Reaper chains, peak targets, sync frames, Audio API banks.

- Per-recipe notes, paired with the Forge templates: [[SFX Recipe - Whoosh Light and Heavy]] · [[SFX Recipe - Fist Hit Light]] · [[SFX Recipe - Fist Hit Heavy]] · [[SFX Recipe - Blade Hit]] · [[SFX Recipe - Pierce Thrust]] · [[SFX Recipe - Block Thud and Chip]] · [[SFX Recipe - Parry Ring]] · [[SFX Recipe - Perfect Parry]] · [[SFX Recipe - Guard Break]] · [[SFX Recipe - Dash]] · [[SFX Recipe - Ground Slam and Crater]] · [[SFX Recipe - Lightning Crack]] · [[SFX Recipe - Charge-up Loop and Release]] · [[SFX Recipe - Beam Attack]].
- Matching VFX templates: [[Forge Recipe - Light Slash Arc]] · [[Forge Recipe - Punch Impact Light Variant]] · [[Forge Recipe - Dash Afterimage Burst]] · [[Forge Recipe - Charge-up Aura]] · [[Forge Recipe - Beam Attack]] · [[Forge Recipe - Shockwave Ring]] · [[Forge Recipe - Ground Crater with Rocks]] · [[Forge Recipe - Lightning Strike]] · [[Forge Recipe - Block Spark and Perfect-Parry Flash]] · [[Forge Recipe - Guard Break]] · [[Forge Recipe - Pierce Thrust]] (index: [[Forge Recipe Book]]).

## Combat HUD and feedback UI

- [[Combat HUD Design]]: what the HUD must answer, zones, minimal vs loud lanes, readability under VFX, safe areas, accessibility, ScreenGui structure.
- [[Health and Posture Bars - Implementation]]: delayed damage-chunk bar and centre-growing posture bar with shaky pulse (strict Luau, untested), overhead BillboardGui rules, AlwaysOnTop pitfalls, cost.
- [[Damage Numbers and Hit Indicators]]: whether to show numbers, merged pooled numbers (untested sketch), combo counter, parry/guard-break callouts, lock-on reticle, kill feed.
- [[Cooldown and Status Display]]: wipe vs radial, defensive row and hotbar, stamina/ether/tempo states, status icon rules, cooldown controller (untested).

## Lighting and post-processing

- [[Lighting for Combat Readability]]: LightingStyle vs deprecated Technology, arena starting values, value and saturation budgets, character readability, night and depths, reference-game looks.
- [[Post-processing and VFX Interaction]] (in VFX): bloom vs LightEmission and Neon, atmosphere contrast, exposure, effect ownership.
- [[Arena Lighting Presets]]: Day, Dusk, Night, Depths as data; region volumes; strict Luau switcher with tweened transitions (untested).
- [[Graphics Quality and VFX Scaling]]: what quality levels disable (documented vs community), unreadable effective level, own preset, never-scaled gameplay layers.

## Arenas and level geometry

- [[PvP Arena Design for Melee]]: arena sizes derived from sprint, dash and knockback numbers; computed wall-reach table by arena radius; open vs cluttered; cover heights and projectile lanes; verticality, chokepoints, spawns and anti-stall; ground readability and part budgets; starter spec for a 96-stud duel ring, 128 x 96 team arena and 400 x 400 open server.
- [[Camera-Friendly Level Geometry]]: what the default Popper camera ignores (from the PlayerModule source), collision groups for a custom shoulder-camera probe, the wall-splat victim camera fix, map rules (clear height, prop band, pillar spacing) and a walk-through test protocol.
- Systems side: [[Walls Ledges and Hazards in Combat]]. Reference maps: [[Maps in TSB JJS Deepwoken and For Honor]].

## Consequence and framing

- [[Knockback Feel]]: launch shape, network ownership, ragdolls.
- [[Throw Feel and Wall Impacts]]: catch/hold/impact beats, throw travel, server-predicted wall splats, ground slams, grab cameras.
- [[Air Combo Camera and Feel]]: launch/air/slam hit-stop ladder, hang time, attacker-only pitch assist (untested sketch), victim camera rules.
- [[Combat Camera]]: shift-lock, lock-on, FOV punches, cinematic ultimates.
- [[Movement Feel - Leniency Camera and Momentum]]: Celeste forgiveness tricks mapped to Roblox, Titanfall speed-as-reward and wall-run camera tilt, camera values per movement event, momentum rules.
- [[Slow Motion and Time Effects]]: faking time scale on Roblox.

## Controls across devices

- [[Mobile Combat Button Layout]]: thumb zones, sizes relative to the jump button, ScreenInsets, press-fired buttons, auto-run, layout editor.
- [[Gamepad Combat Mapping]]: Deepwoken console reference, our "Shoulders" preset, block on bumper vs trigger, skill selection schemes, deadzones, B for menus.
- [[Mobile Targeting and Soft Lock-on]]: soft facing on action, angle-first target picker with hysteresis, tap vs drag aim, strict Luau sketch (untested), server fairness.
- [[Combat Controls Accessibility and Device Fairness]]: parity audit, hold vs toggle, IAS remapping, settings list, per-input analytics, ranked options.

## Accessibility

- [[Colour-blind Safe Combat]]: protan/deutan/tritan simulation of the vault's status and element palette (Machado + Oklab), the stun-vs-Shield collision, proposed defaults and CVD presets as theme data, shape and pattern redundancy table.
- [[Audio and Visual Cue Redundancy]]: cue matrix per move, one sound family per answer, off-screen direction sting and edge indicator, combat captions (XAG 104), Fortnite-style sound radar capped to audible range, strict Luau sketch (untested).
- [[Photosensitivity and Motion Settings]]: WCAG 2.3.1 and XAG 118 thresholds, audit of impact frames and ult flashes, FlashGate at 2 per second, motion sliders and ReducedMotionEnabled defaults, strict Luau Comfort module (untested).
- [[Accessibility Settings Menu for Combat Games]]: six groups and four presets with defaults, remap/hold-toggle/one-handed/mash-to-hold, timing assists vs PvP fairness, PreferredTextSize rules, cognitive load, strict Luau schema + server + client store (untested).
- Reference games: [[Accessibility in Fighting and Action Games]] (GAG/XAG table, SF6, MK1, TLOU2, Forza, Fortnite).

## Onboarding and new players

- [[Combat Onboarding and Tutorials]]: a 3-minute teach-by-doing script (M1 → block → guard break → parry → dodge → feint → combo → duel), escalating dummies that slow the attacker and never widen the defence windows, device-token prompts, failing forward, Strive-style drills, how TSB, JJS and Deepwoken onboard.
- [[First Match and New-Player Protection]]: rookie flag, custom matchmaking signals (max 2), spawn shield, escapes and bounties instead of hidden damage changes, labelled bots, the one-cause death recap, first-match funnel events.

## Special moments (counter, parry, low HP, KO)

- [[Special Moment Feedback Tiers]]: five loudness tiers (hit stack, accent, callout, spotlight, climax); preset table per moment for camera, hit-stop, VFX, SFX, UI and who sees it; SF6, Tekken, Smash, Sekiro, JJS lessons; merge, budget and group-fight rules.
- [[Low HP and Clutch Feedback]]: low HP as one level (vignette, capped desaturation, heartbeat, music muffle), 25/35% hysteresis, opponent sees only the bar, server-detected clutch and comeback paid after the exchange, strict Luau sketch (untested).
- [[KO and Finishing Blow Presentation]]: freeze → impact frame → slow-mo → stinger → callout → return; kill types by tier; killer keeps control, victim gets the death cam; confirm-only (no Finish Zoom lies); first blood and streaks.
- [[Combat Moment Event Bus]]: server picks recipients and roles, client bus maps kind + role to data presets with cooldowns, merge window, slow-mo budget, group scaling and comfort gate; strict Luau server and client sketches (untested).
- [[Adaptive Combat Music]]: vertical layering vs horizontal resequencing, per-player Explore/Tension/Combat/Clash/After states, stinger table, mixer-time stems, sidechain and low-HP filter.

## Ultimates and cinematics

- [[Ultimate Move Staging]]: beat sheet with timings for cinematic ults, awakenings and domains; anime pacing.
- [[Cinematic Camera for Ultimates]]: shot types, FOV punch, dolly zoom, letterbox, strict Luau camera sequencer (untested) with safe restore.
- [[Multiplayer Cinematics and Fairness]]: who sees what, capped invulnerability, server flow, latency, interrupts.

## Voice lines

- [[Combat Voice Lines and Barks]]: eight voice jobs (efforts, pain, death, callouts, ult cries, clash, low HP, taunts) with frequency rules, priority and relevance stealing, team-fight caps, a Voice bus ducked by defensive cues, fair voice packs, strict Luau bark scheduler (untested).
- [[Voice Sourcing Rights and AI Voices]]: actors vs libraries vs TTS vs AI, a contract clause table (usage, pickups, AI consent, minors), Roblox `AudioTextToSpeech` and `generateSpeechAsset` facts and limits, third-party AI rights, upload and moderation, localisation strategy.

## Marketing footage

- [[Capturing Combat for Trailers]]: built-in freecam and GUI-hide shortcuts, capture place, combat shot list, `CaptureService` (screenshots and video), dev-only capture mode with freeze, slow-mo, HUD-off and auto-focus DOF (strict Luau, untested), OBS settings.
- [[Combat Trailer and Clip Editing]]: what shots sell a fighting game, store-video, YouTube and short-form structures, beat-synced cuts and speed ramps, impact frames in the edit, Roblox ad formats (video thumbnail vs Ads Manager stills), honesty rules.

## Cosmetics and monetisation

- [[Cosmetic Monetisation for Combat Games]]: what to sell (skins, VFX skins, kill effects, finishers, emotes, auras, titles) and never sell, the L0 telegraph / L1 identity / L2 flourish VFX layers with the L1 envelope (timing, size, brightness, reserved hues), hitboxes from data not meshes, battle pass, private servers, subscriptions, price ladder, policy table (paid random items, PolicyService, regional pricing, maturity). Receipts: [[Purchases and Receipts for Combat Cosmetics]]. Reference games: [[Monetisation in Roblox Combat Games]].

## Characters and customisation

- [[Character Customisation for Combat Games]]: pass-through vs hybrid vs fixed heroes, Deepwoken aspects and appearance editor (wiki), race-feature rules for PvP (head-top, envelope, no reserved hues, fixed hurtbox), anime art direction on R6 (faces, few-clump hair, 2-3 block classic clothing templates), team and clan markers (shape plus colour, local ally outline), storing choices as index tables. Readability side: [[R6 Silhouette and Readability]]; server filter: [[Avatar Filtering for Fair Combat]]. Race passives and their balance: [[Races and Passive Traits in PvP]].

## Player communication

- [[Writing Combat Patch Notes]]: specific, numbered and explained notes with buff/nerf/adjust/fix/removal labels (Deepwoken's icon set), what numbers to show vs hide, a full patch-note template, Riot "context" and Overwatch Developer Comments, Roblox channels (in-game panel canonical, 60-character update announcements every 3 days, experience notifications only for personal messages, no in-game Discord links), roadmaps without dates, handling backlash and reverts, hotfix and incident notes. Rollout side: [[Public Test Servers and Balance Rollouts]].

## Process

- [[Feel Refinement Process]]: record, frame-step, compare, change one thing.
- [[Polish Checklist]]: pass/fail list before a playtest or release.

## Suggested build order

1. Instant client M1s ([[Combat Animation Timing]]) and server-validated hits ([[Hitbox Design]]).
2. Victim flash + layered impact sound.
3. Hit-stop with catch-up, scaled by strength.
4. Knockback for enders.
5. Camera kicks and trauma shake for heavies.
6. VFX polish ([[Anime Impact VFX Anatomy]]).
7. Screen effects, slow-mo and impact frames for climaxes.
8. Comfort settings, then the [[Polish Checklist]].

## Sibling maps

- [[Styl Animator MOC]] · [[VFX Forge MOC]] · [[Game Breakdowns MOC]]

## Sources

Each note lists its own sources. Core talks: Sakurai (hit-stop), Nijman ("The art of screenshake"), Jonasson and Purho ("Juice it or lose it"), Eiserloh ("Juicing Your Cameras With Math"). Built on, not copied from, the read-only LihFolk Vault V2 notes "Hit-Stop and Screen Shake Tuning by Numbers", "Hit Reactions Stagger and Hit-Stop" and "Camera Shake and Camera FX".

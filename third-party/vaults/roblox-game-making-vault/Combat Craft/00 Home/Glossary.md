---
tags: [home, glossary, reference, combat, animation, vfx, netcode, roblox]
source_confidence: medium (one-line summaries of the linked notes; each definition is only as reliable as the note it points to)
updated: 2026-11-05
---
# Glossary

> [!tldr]
> - 169 terms used across the vault, grouped into **combat**, **animation**, **VFX**, **feel and audio**, **netcode** and **Roblox API**. Each has a one-line definition and a link to the note that explains it best.
> - Frame counts are at **60 fps** unless stated. Numbers are the vault's starting points, not rules; the linked note says how they were sourced.
> - Studio plugin terms are specific to the installed versions: **Styl Animator v17.0** and **VFX Forge v1.4.5**.

Revised 2026-11-05: "One-way latency" no longer says the defender loses the attacker's one-way (the a/2 term was removed in [[Ping and Parry Fairness]]); "Parry window" now gives the vault value (0.20 s + 0.05–0.10 s grace) from [[Choosing Parry and Feint Values for Roblox]].
Revised 2026-11-05: 25 terms added from research passes 20–27 (hitstun decay model and floor, one-starter rule, jitter band, trap vs gap, parriedStun, attack tokens, PRD, power ratio E, race trait budget, ult damage and film caps, detail levels, Core level, Gameplay layer, Feel preset, FOV kick cap, FlashGate, Intent verbs, HitClaim, DIStream, CombatEvents / CombatFx, NetBatch, CombatSlot, hold-back window); "Hitstun decay" now gives the formula and "Intent" points to [[Combat Network Protocol]].

## Combat

| Term | Definition | Best note |
|---|---|---|
| Startup | Frames from input until the attack can hit; the wind-up. | [[Combat Animation Timing]] |
| Active | Frames during which the attack can hit (2-4 f on an M1). | [[Combat Animation Timing]] |
| Recovery (endlag) | Frames after the active window when the attacker can't act and can be punished. | [[Combat Animation Timing]] |
| Frame advantage (plus / minus) | Who acts first after a hit or block: stun minus the attacker's remaining active + recovery. | [[Combat Balancing Numbers]] |
| True combo | A string the victim can't escape because each hitstun outlasts the gap to the next hit, plus about 0.1 s for latency. | [[Combat Balancing Numbers]] |
| Hitstun | Time the victim can't act after being hit. | [[Stun Hitstun and Knockback]] |
| Blockstun | Hitstun's shorter equivalent on a blocked hit. | [[Stun Hitstun and Knockback]] |
| M1 | The basic left-click attack; chained 4-5 times into a combo. | [[M1 Combo System]] |
| Finisher (ender) | The last M1 of a chain: knockback, launch or guard pressure, with longer endlag. | [[M1 Combo Chains]] |
| Combo reset window | Idle time (about 1.0-1.5 s) after which the M1 step returns to 1. | [[M1 Combo System]] |
| Damage scaling (proration) | Each successive hit in a combo deals less damage. | [[Combo Scaling Resets and Air Combos]] |
| Hitstun decay | Stun shortens as a combo grows, to prevent infinites: `hitstun × max(0.50, 0.93 ^ hitsAlreadyInCombo)`. | [[Stun Hitstun and Knockback]] |
| Decay model (every hit counts) | The vault's decided decay rule: every landed hit in the victim's combo counts, starters, skills, grabs and other attackers' hits included, because the counter belongs to the victim. | [[Stun Hitstun and Knockback]] |
| Hitstun floor | The 0.50 lower limit on the decay multiplier (`HITSTUN_FLOOR`), so stun never drops below half its base value. | [[Stun Hitstun and Knockback]] |
| One-starter rule | Every M1 chain must stay a true combo after up to one starter hit (link *n* checked at ×0.93^n); the framework validator enforces it. | [[M1 Combo System]] |
| Jitter band | A blocked-string gap within about ±0.06 s of the defender's fastest startup (0.18 s fist M1), where network jitter, not skill, decides whether mashing wins. | [[Frame Advantage and Pressure in Roblox Combat]] |
| Trap vs gap | A blocked step is a trap (gap ≤ 0.12 s: the defender can't act in time) or a gap (≥ 0.24 s: the defender's turn), never in the jitter band between. | [[Frame Advantage and Pressure in Roblox Combat]] |
| parriedStun | Proposed per-move field for how long the attacker is stunned when that move is parried; `nil` means the game-wide 0.40 s, validator range 0.30-0.60 s. | [[Move Data Schema v2 Proposal]] |
| Attack tokens | A shared per-target pool that limits how many mobs attack at once (2 melee plus 1 heavy or ranged), with hits from different mobs at least 0.35 s apart. | [[Mob Archetypes for Combat Games]] |
| PRD (pseudo-random distribution) | Proc chance that grows after each miss and resets on a proc (Dota 2 style), cutting proc streaks and droughts versus a true roll. | [[On-hit Procs Deterministic vs Random]] |
| Power ratio E | One side's damage × EHP edge over the other; the weaker side breaks even only by winning `E ÷ (1 + E)` of openings. The vault caps race edges at E ≤ 1.05. | [[Races and Passive Traits in PvP]] |
| Race trait budget | 5 points per race (1 point ≈ 1% damage or EHP), up to 3 more bought with a downside, any single condition ≤ +10%; a race shifts a fair duel by ±2 win-rate points at most. | [[Races and Passive Traits in PvP]] |
| Ult damage cap | Ultimate finishers deal ≤ 30% HP **after** the optional +10% low-HP bonus, so base damage is ≤ 27.3%. | [[Ultimate and Awakening Meters]] |
| Ult film cap | Every taken-camera film lasts ≤ 3.0 s; film protection is capped at 3.25 s (film + 0.25 s). | [[Multiplayer Cinematics and Fairness]] |
| Block | Hold to guard: turns frontal hits into posture damage and blockstun. | [[Block Parry and Posture]] |
| Parry | A timed tap that negates a hit and staggers the attacker. | [[Block Parry and Posture]] |
| Parry window | The short time after the press in which a parry succeeds: 0.20 s base plus 0.05-0.10 s ping grace in this vault (other games 0.15-0.30 s). | [[Block Parry and Posture]] |
| Whiff | An attack or parry that hits nothing; a whiffed parry carries a cooldown or endlag. | [[Block Parry and Posture]] |
| Whiff punish | Hitting an opponent during the recovery of a move that missed; long follow-through creates the window. | [[Anticipation Contact Follow-through]] |
| Auto-parry | Deepwoken's brief automatic parry after a successful parry. | [[Deepwoken Parry Feint and Posture Numbers]] |
| Posture | A second bar that fills from blocked hits; full posture means guard break. | [[Block Parry and Posture]] |
| Guard break | Posture overflow: about 1 s of stun plus bonus damage. | [[Block Parry and Posture]] |
| Feint | Cancelling an attack's startup before the hit frame to bait a parry or dodge. | [[Input Buffering Cancels and Feints]] |
| Buffer | Storing an input pressed slightly early (0.10-0.20 s) and firing it on the first legal frame. | [[Input Buffering Cancels and Feints]] |
| Cancel | Interrupting one action into another under explicit rules (phase, target action, hit needed). | [[Input Buffering Cancels and Feints]] |
| I-frames | Invulnerability time, usually during a dodge (about 0.25-0.35 s). | [[Dodge Dash and I-frames]] |
| Super armor / hyper armor | Taking hits without flinching. The vault now uses five kinds instead (Reduction, Hits, Threshold, Hyper, TrueHyper); "super armor" is retired because games use it for opposite things. | [[Armor Types and Hyperarmor]] |
| Critical (crit) | A slow, distinct, high-payoff weapon attack with a punishable recovery. | [[Heavy and Critical Attacks]] |
| Telegraph | A readable wind-up (pose, glyph, sound) that warns the opponent and tells them the answer. | [[Heavy and Critical Attacks]] |
| Mantra | Deepwoken's Ether-cost ability, cast with a 0.45-0.7 s windup. | [[Deepwoken Mantra Casting Animation]] |
| Movestack | Deepwoken: a move input just after another is queued, and the character flashes white before it fires. | [[Deepwoken Parry Feint and Posture Numbers]] |
| Knockback | The push after a hit; starts after hit-stop and eases out. | [[Knockback Feel]] |
| Launcher | A hit that sends the victim airborne to start an air combo. | [[Launchers and Air Combo System]] |
| Juggle (air combo) | Keeping an airborne victim in stun with repeated air hits. | [[Launchers and Air Combo System]] |
| Slam (spike) | Sending an airborne victim into the floor to end a juggle. | [[Ground Slams Bounces and OTG]] |
| Ground bounce / wall bounce | Combo extenders that pop the victim back; allowed once per combo. | [[Ground Slams Bounces and OTG]] |
| OTG | Off-the-ground: hitting a knocked-down victim, with heavy scaling and a limit of one. | [[Ground Slams Bounces and OTG]] |
| Grab | An attack that beats block and locks attacker and victim into a paired sequence. | [[Grab System Architecture]] |
| Tech | Escaping a grab by inputting within a window (0.3-0.45 s on Roblox). | [[Grab Escapes Techs and Edge Cases]] |
| Ragdoll | Physics-driven limp body that ends a combo. | [[Ragdoll on R6]] |
| Hitbox | The query volume that finds who an attack hit. | [[Hitbox Design]] |
| Hurtbox | The volume that can be hit; never shaken during hit-stop. | [[Hit-Stop and Impact Frames]] |
| Combat state machine | One primary state per character (Idle, Startup, Hitstun...) plus flags, with a transition table. | [[Combat State Machine]] |
| applyHit | The single server function resolving a hit in order: i-frames, parry, block, damage, stun. | [[Combat State Machine]] |
| Intent | What the client sends ("I pressed M1"); the server decides the result. Also the canonical reliable remote that carries it. | [[Combat Network Protocol]] |

## Animation

| Term | Definition | Best note |
|---|---|---|
| Stance (combat idle) | The origin pose every move starts from and returns to. | [[Combat Idle and Stances]] |
| Anticipation (wind-up) | The pose and motion before a strike that signals it. | [[Anticipation Contact Follow-through]] |
| Contact pose | The strike frame; must be crisp because hit-stop freezes it. | [[Anticipation Contact Follow-through]] |
| Follow-through | Motion after contact that sells weight and hosts the cancel window. | [[Anticipation Contact Follow-through]] |
| Overlap | Parts starting and stopping at different times (torso leads, arm overshoots, head settles last). | [[Refinement Pass Checklist]] |
| Arcs | Curved paths traced by hands, fists or blade tips. | [[Weapon Swing Arcs]] |
| Line of action | The main curve through a pose; it should change between wind-up and strike. | [[Posing and Silhouette on R6]] |
| Silhouette | A pose's outline; key poses must read as black shapes from any side. | [[Posing and Silhouette on R6]] |
| Hold | A pose kept still for several frames for emphasis. | [[Anime Holds and Limited Animation on R6]] |
| Moving hold | A near-still hold with slight drift, so the pose doesn't die. | [[Combat Animation Timing]] |
| Limited animation | The anime look: strong held poses snapped to the next instead of constant smooth motion. | [[Anime Holds and Limited Animation on R6]] |
| Stepped (Constant) | Interpolation with no in-betweens; used for blocking and anime holds. | [[Styl Easing and Graph Editor]] |
| Blocking | First pass: key poses only, stepped, to lock poses and timing. | [[Refinement Pass Checklist]] |
| Spline (splining) | Switching blocked keys to smooth interpolation, then fixing the curves. | [[Styl Workflow - M1 Combo]] |
| Easing | How motion speeds up or slows down between keys (in, out, in-out). | [[Styl Easing and Graph Editor]] |
| Graph editor | Curve view of channels with tangent handles (Tab in Styl). | [[Styl Easing and Graph Editor]] |
| Smear | A stretched pose, mesh or VFX standing in for motion blur on fast frames. | [[Anime Fight Cinematography]] |
| Impact frame (body) | The victim's most extreme reaction pose on the first 1-2 frames, held under hit-stop. | [[Hit Reactions and Stun]] |
| Root motion | Moving the character through the clip; Roblox doesn't extract it, so travel goes in code. | [[Root Motion vs Velocity in Roblox]] |
| RootJoint | R6's torso joint; doubles as spine, hips and knees for posing. | [[Posing and Silhouette on R6]] |
| Motor6D | The joint type clips can animate; weapons need one instead of a weld. | [[Weapon Rigging on R6]] |
| Animation priority | Core, Idle, Movement, Action, Action2-4; the higher-priority track wins each joint. | [[Animation Priorities Blending and Layering in Roblox]] |
| Marker (KeyframeMarker) | A named event on the clip timeline that fires in code. | [[Markers for Hitboxes and VFX]] |
| KeyframeSequence | Roblox's keyed animation asset; Styl's Baked export produces one. | [[Styl Exporting and Publishing]] |
| CurveAnimation | Roblox's per-channel curve asset with real tangents (Styl's Curve export). | [[Styl Exporting and Publishing]] |
| Baked export | Styl export sampled every N frames; exact and plays everywhere (use step 1). | [[Styl Exporting and Publishing]] |
| Styl module | A ModuleScript player Styl exports for camera, VFX and 2D tracks; it takes the camera. | [[Styl Limitations and Gotchas]] |
| Phobos transforms | Styl's Blender-style modal rotate (R) and grab (G). | [[Styl Posing, IK and Welds]] |
| IK / FK | Posing a limb by its end target / by rotating each joint; R6 uses aim IK. | [[Styl Posing, IK and Welds]] |
| Weld (Styl, Alt+W) | Sticks a limb to a prop or rig from that frame on; baked on export. | [[Styl Posing, IK and Welds]] |
| Onion skin | Ghosted neighbouring frames for checking spacing. | [[Styl Interface Tour]] |
| Paired animation | Attacker and victim clips authored together and played in the same frame. | [[Paired Grab Animations]] |

## VFX

| Term | Definition | Best note |
|---|---|---|
| Layer | One element of an effect with one job (flash, ring, sparks, dust). | [[Anime Impact VFX Anatomy]] |
| Flash | The 1-3 frame white pop at contact. | [[Anime Impact VFX Anatomy]] |
| Anticipation / impact / dissipation | The three beats of every effect; peak in the first ~25% of the life. | [[VFX Timing and Layering]] |
| Value | Lightness regardless of hue; every frame needs a white core, a body and a dark. | [[Color and Value for Readable VFX]] |
| Greyscale test | Viewing an effect with saturation at -1 to check it reads by value alone. | [[VFX Refinement Checklist]] |
| Additive | Blending that adds light and stacks toward white (`LightEmission` 1). | [[Color and Value for Readable VFX]] |
| LightEmission | 0 = normal blend, 1 = fully additive glow. | [[Color and Value for Readable VFX]] |
| LightInfluence | How much map lighting tints the effect; set 0 on VFX. | [[Color and Value for Readable VFX]] |
| ZOffset | Pushes a particle layer toward or away from the camera for draw order. | [[VFX Timing and Layering]] |
| Emit / burst | `ParticleEmitter:Emit(n)` spawns n particles at once; never toggle `Enabled` for a burst. | [[Anime Impact VFX Anatomy]] |
| Billboard | A flat sprite that always faces the camera (the default particle orientation). | [[Textures and Flipbooks]] |
| Flipbook | A sprite sheet of frames played on a particle. | [[Textures and Flipbooks]] |
| FlipbookLayout | None, Grid2x2, Grid4x4, Grid8x8 or Custom (`FlipbookSizeX/Y`) on a 1024 × 1024 sheet; frame rate up to 30 fps (ignored in OneShot). | [[Textures and Flipbooks]] |
| Overdraw | Cost of stacked transparent pixels; scales with screen area. | [[VFX Performance Budgets]] |
| Mesh VFX | 3D shapes (rings, domes, crescents) animated by size, CFrame and transparency. | [[Mesh VFX]] |
| SpecialMesh vs MeshPart | SpecialMesh can swap mesh and texture and scale freely; MeshPart can't change its mesh at runtime. | [[Animating Mesh VFX in Roblox]] |
| UV scroll | Moving a texture along a surface; free on Beams and Trails, faked on meshes. | [[Scrolling Textures for Beams and Meshes]] |
| UV layout | Mapping U to the direction of travel or fade so the texture's gradient lands right. | [[UV Layout for Fading and Scrolling VFX]] |
| Transparency sorting | Roblox sorts transparent objects per object, not per pixel, so nested layers flicker. | [[Mesh VFX Sorting and Transparency Issues]] |
| Beam | A textured strip between two attachments, curvable with CurveSize. | [[Beam Attacks and Explosions]] |
| Trail | A ribbon left behind two moving attachments; enable only in the swing window. | [[Dash and Movement Trails]] |
| Shockwave ring | Expanding ring on the ground, in the air or as a dome. | [[Shockwaves and Rings]] |
| Crater | Raycast-placed rocks coloured from the ground that pop up and sink away. | [[Ground Debris and Craters]] |
| Impact frame (screen) | 1-3 frames of high-contrast black and white on the biggest hits. | [[Impact Frames and Screen Effects]] |
| Speed lines | Radial or parallel lines toward a vanishing point that sell speed. | [[Ultimate VFX Escalation]] |
| Charge-up / aura | A readable telegraph before a move / a gentle looping state indicator. | [[Auras and Charge-ups]] |
| Element theme | A palette plus a motion signature per element that reads in greyscale. | [[Element Themes]] |
| Hit tier | The ladder that sizes feedback: M1 small, skill bigger, ultimate full stack. | [[VFX Principles for Combat]] |
| Pooling | Reusing effect instances instead of Clone and Destroy each time. | [[Building an Effect Library]] |
| Preset id / registry | A numeric id the server sends so clients build the effect locally. | [[Client-side VFX Replication Pattern]] |
| Emit Module | VFX Forge's runtime: `init()` on every client, then `emit(effect)`. | [[VFX Forge Emitting Effects in Game]] |
| EmitCount / EmitDelay | Forge attributes for how many to emit and when, used to stagger layers. | [[VFX Forge Attribute Reference]] |
| Forge curve | A normalised bezier (0-1) plus Start/End inputs driving each value. | [[VFX Forge Curves and Presets]] |
| Start/End mesh | Forge's Mesh VFX: a copy of `Start` tweens to `End`. | [[VFX Forge Mesh VFX]] |
| Retime / Resize | Forge windows to scale an effect's timing or size for variants. | [[VFX Forge Interface Tour]] |
| Detail levels (High / Medium / Low) | Pre-baked copies of each Forge template (`Name@High` …) with decor scaled ×1 / ×0.6 / ×0.35; chosen once per effect from preset, thermal, role, distance and budget. | [[VFX Detail Levels - Selection Logic]] |
| Core level (LOD) | The cut for far or off-screen onlookers: Gameplay layers only (telegraphs, hit-confirm core, block/parry/guard break); recipes with no Gameplay layer are skipped. | [[Forge Recipe LOD Table]] |
| Gameplay layer (L0) | A VFX layer marked `Gameplay = true` that carries information and is never removed or scaled at any detail level. | [[Forge Recipe LOD Table]] |

## Feel and audio

| Term | Definition | Best note |
|---|---|---|
| Hit-stop (hitlag) | A short pause of both bodies on contact, scaled by hit strength. | [[Hit-Stop and Impact Frames]] |
| Trauma | A 0-1 value hits add and that decays; visible shake = trauma squared. | [[Camera Shake]] |
| FOV punch | A brief field-of-view change for impact. | [[Combat Camera]] |
| Shift-lock camera | Over-the-shoulder camera where the character faces the camera direction. | [[Combat Camera]] |
| Soft lock-on | Turning toward the best target on attack start, capped in angle. | [[Mobile Targeting and Soft Lock-on]] |
| Slow motion | A local, short presentation slow-down for kills and ultimates. | [[Slow Motion and Time Effects]] |
| Whoosh / transient / body / tail | The four layers of a hit sound, aligned on the contact frame. | [[Hit Sound Layering Recipes]] |
| Beat sheet | Trigger → cut-in → hold → release → climax → aftermath for an ultimate. | [[Ultimate Move Staging]] |
| Frozen anchor | The server-sent CFrame all ultimate shots are authored against. | [[Cinematic Camera for Ultimates]] |
| Frame-stepping | Measuring timings by counting video frames between two events. | [[Frame-Stepping Method for Combat Footage]] |
| Feel preset | One row of the feel table per move tier (16 rows, M1 light to low-HP state): hit-stop, shake, FOV kick, flash, slow-mo, sound, rumble, callout and who sees each; stored in `FeelPresets.luau`. | [[Feel Preset Library]] |
| FOV kick cap | All gameplay FOV kicks sum to ±6° or less through one FOV owner; a FOV change inside a film is a shot, not a kick. | [[Feel Preset Library]] |
| FlashGate | The gate every large flash asks first: at most 2 large flashes per rolling second, and off with the Flashes setting. | [[Photosensitivity and Motion Settings]] |

## Netcode

| Term | Definition | Best note |
|---|---|---|
| RTT (ping) | Round-trip time between client and server. | [[Network Feel and Latency Budgets]] |
| One-way latency | Half-trip delay. The server times hits from receive time, so the defender loses their own one-way twice (seeing, then answering) plus the interpolation buffer; the attacker's one-way counts only through the capped latency lead. | [[Ping and Parry Fairness]] |
| Interpolation | Showing other players slightly in the past, smoothed between updates; Roblox does it and you can't tune it. | [[Network Feel and Latency Budgets]] |
| Client prediction | Playing your own swing, sound and cost at once before the server answers. | [[Client Prediction of Combat Feedback]] |
| Rollback (presentation) | On Roblox: cutting the animation and refunding cost when the server rejects an action. | [[Client Prediction of Combat Feedback]] |
| Reconciliation | Matching predicted actions with server answers by sequence number. | [[Client Prediction of Combat Feedback]] |
| Lag compensation (rewind) | Checking a hit against where the target was when the attacker saw it. | [[Server Validation and Lag Compensation]] |
| Favour the attacker | Accepting hits as the attacker saw them, capped at high ping. | [[Network Feel and Latency Budgets]] |
| Parry grace | Extra parry time based on the defender's ping, capped. | [[Ping and Parry Fairness]] |
| Network ownership | Which machine simulates a part; players own their character. | [[Detecting Clients That Ignore Knockback]] |
| Rate limit | Capping how often a client may fire a remote. | [[Anti-Exploit for Combat]] |
| Plausibility check | Server checks of reach, angle, line of sight and timing on a claimed hit. | [[Anti-Exploit for Combat]] |
| Intent verbs | The one enum `Intent` carries per action: Attack, Feint, Defend, Move, Grab, Tech, Escape, Burst, Stance, Ult, Grip, Heal; each with a `seq`. | [[Combat Network Protocol]] |
| HitClaim | Reliable client remote naming the targets of a predicted hit; it must reference an open swing and never overtakes its `Intent`. | [[Combat Network Protocol]] |
| DIStream | Unreliable client remote streaming directional-influence input during knockback. | [[Combat Network Protocol]] |
| CombatEvents / CombatFx | The two batched server channels: `CombatEvents` (reliable, every Heartbeat) for outcomes, `CombatFx` (unreliable, every 2nd Heartbeat, range-culled) for cosmetics. | [[Combat Network Protocol]] |
| NetBatch | Server module that queues records per recipient and sends at most one `buffer` per client per flush on each channel. | [[Combat Network Protocol]] |
| CombatSlot | A `u8` attribute on every combatant model (players 1-63, NPCs 64-255, recycled after 5 s) so records name fighters without Instance references. | [[Combat Network Protocol]] |
| Hold-back window | `HIT_HOLDBACK` 0.05 s: hits are resolved that long after they are due, in a sorted batch, so mirror hits inside the clash window can trade or clash. | [[Starter Combat Framework]] |

## Roblox API

| Term | Definition | Best note |
|---|---|---|
| `GetMarkerReachedSignal` | Fires when a playing track passes a named marker. | [[Markers for Hitboxes and VFX]] |
| `AnimationClipProvider` | Reads a published clip (and its marker times) at runtime. | [[Server-side Animation Markers and Clip Timing]] |
| `GetPartBoundsInBox` | Box overlap query; the standard M1 hitbox. | [[Hitbox Design]] |
| `LinearVelocity` | Constraint mover for dashes, lunges and knockback. | [[Root Motion vs Velocity in Roblox]] |
| `Workspace:GetServerTimeNow` | Shared clock for deadlines and cooldowns. | [[Network Feel and Latency Budgets]] |
| `UnreliableRemoteEvent` | Remote that may drop or reorder; for cosmetic VFX hints. | [[Replicating VFX and Sounds]] |
| `BallSocketConstraint` | Joint that replaces Motor6Ds in an R6 ragdoll. | [[Ragdoll on R6]] |
| `ColorCorrectionEffect` | Post effect used for impact frames and colour pulses. | [[Impact Frames and Screen Effects]] |
| `Highlight` | Outline and fill on a model; cheap to change, costly to add and remove. | [[Auras and Charge-ups]] |
| Input Action System | `InputContext` / `InputAction` / `InputBinding` for cross-device verbs. | [[Cross-Device Combat Input Architecture]] |
| Audio API | `AudioPlayer` → `Wire` → `AudioEmitter`, replacing classic `Sound`. | [[Combat Audio in Roblox - Sound vs Audio API]] |
| `CameraType.Scriptable` | Takes the camera from Roblox for cinematic shots. | [[Cinematic Camera for Ultimates]] |

## Related
[[Combat Craft Start Here]] · [[Two-Week Practice Plan - Animation and VFX]] · [[Combat Systems MOC]] · [[Combat Animation MOC]] · [[Anime PvP VFX MOC]] · [[Game Feel MOC]] · [[Styl Animator MOC]] · [[VFX Forge MOC]]

## Sources
- Compiled from the linked vault notes and their own sources; no new external claims.
- creator-docs ParticleFlipbookLayout enum: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/enums/ParticleFlipbookLayout.yaml
- Fact-check 2026-11-05: [[API Facts Checked]]

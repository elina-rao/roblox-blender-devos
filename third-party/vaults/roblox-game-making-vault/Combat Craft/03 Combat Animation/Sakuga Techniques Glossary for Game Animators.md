---
tags: [combat-animation, anime, sakuga, glossary, timing, smears, impact-frames, effects-animation, camera, r6]
source_confidence: medium (term definitions from Sakugabooru tag wiki, Sakuga Blog, Animetudes and production interviews; game conversions are rule of thumb)
updated: 2026-11-05
---
# Sakuga Techniques Glossary for Game Animators

> [!tldr]
> - About 35 terms that come up in sakuga write-ups and animator interviews, each with **what it means**, **where to see it** in the [[Anime Fight Scene Library]], and **what it becomes in an R6 game**.
> - The conversion that matters most: anime is drawn against **24 fps**. A drawing held for 2 frames ("on twos") lasts about **5 frames at 60 fps**; on threes about **7-8 frames**. A 1-drawing smear is about 2-3 game frames.
> - Most sakuga effects terms (Yutapon cubes, Kutsuna lightning, Kanada flares, spherical smoke) describe **simplified shapes**. That is good news for Roblox: shapes are cheap Parts and meshes, not dense particles.
> - The general vault [[Glossary]] covers game terms; this note covers the anime-production words.

Labels: **[Booru wiki]** Sakugabooru tag wiki · **[Blog]** · **[Interview]** · **[Rule of thumb]**.

## 1. Timing and drawing count

| Term | Meaning | Seen in | R6 translation |
|---|---|---|---|
| **On ones / twos / threes** | A new drawing every 1, 2 or 3 film frames at 24 fps (24, 12 or 8 drawings a second) | Spider-Verse is mostly twos; Sushio's Gurren Lagann sequence switches 1s/2s/3s **[Interview, Blog]** | Styl **Constant** keys every 5 (twos) or 7-8 (threes) frames at 60 fps; smooth for gameplay moves ([[Styl Easing and Graph Editor]]) |
| **Limited animation** | Few drawings, held longer; only parts redrawn | Kill la Kill, most TV anime | Stepped holds on committed beats only ([[Anime Holds and Limited Animation on R6]]) |
| **Full animation** | Many drawings, often on ones | Sword of the Stranger duel | Default smooth Roblox interpolation |
| **Hold** | One drawing on screen for many frames | Broly's ~38-frame punch hold | Duplicate key with tiny drift; camera or VFX keep moving |
| **Modulated timing** | Mixing timings in one cut for rhythm (Imaishi's stark slow-in/slow-out) **[Blog]** | Gurren Lagann | Wind-up on threes, strike on ones, follow-through on twos |
| **Irregular cycles / dropped frames** | Removing frames to make rhythm jerky on purpose (Arai) **[Blog]** | Gurren Lagann ep 22 | Delete one key from a loop so an aura flicker never repeats evenly |
| **Fewer drawings as acting** | Lower drawing count to fit a character | Reze, a "less intelligent" fight on fewer drawings **[Blog]** | A brute's kit on threes, a technician's smooth |
| **Key animation (genga)** | The main drawings by the key animator | Every credit list | Your Styl key poses |
| **In-betweens (douga)** | Drawings between keys | Every show | Roblox interpolation; Constant easing removes them |
| **Second key animation** | Cleaning up another animator's rough keys | Shippuden 167 (Natsume, Fujisawa) **[Blog]** | A polish pass by a second animator on someone's blocking |

## 2. Motion tricks

| Term | Meaning | Seen in | R6 translation |
|---|---|---|---|
| **Smear** | One frame that shows a quick blur of motion instead of in-betweens **[Booru wiki]** | Nearly every library scene; Spider-Verse caps them at 1-2 frames **[Interview]** | Smear mesh or Beam on the release frame, or a 1-drawing stretched pose |
| **Multiples / afterimages** | Several copies of a limb in one frame | Spider-Verse "stepped echo" instead of blur **[Interview]** | 2-3 Highlight-filled clones at stepped positions ([[Dash and Movement Trails]]) |
| **Stretch / off-model** | Bodies distorted beyond the model sheet for speed or impact | Shippuden 167 (rubbery faces), Matsumoto's style **[Blog]** | Scale the victim's Head or over-rotate joints for 1-2 frames, finishers only |
| **Breaking joints** | Bending limbs past natural limits on extremes | Broly breakdown (vault) | Over-rotate R6 Motor6Ds 1-3 frames on extremes ([[Posing and Silhouette on R6]]) |
| **Kanada pose / Kanada perspective** | Exaggerated perspective, dynamic posing and offbeat timing, from Yoshinori Kanada **[Booru wiki]** | Gurren Lagann, Kameda's work | Strike toward the lens, extreme foreshortening via camera FOV 35-45 close |
| **Obari punch** | A punch delivered toward the camera after set prep poses: start pose, arm pulled back, chest thrust with head tilt, then the punch at the screen **[Booru wiki]** | Common in mecha and battle anime | A 4-key finisher: idle, coil, chest-out, punch to camera; camera dead ahead |
| **Perspective punch** | Fist foreshortened huge toward the viewer | Obari punch, Broly | RootJoint twist so the fist points at the lens, FOV narrow, camera close |
| **Pose-to-pose with acting reference** | Animator acts out the move for rhythm | Chengxi Huang on Naruto 476-477 **[Interview]** | Film yourself before keying; use it for rhythm, not poses |
| **Filmed martial reference** | Choreography performed and filmed, then animated | Avatar/Korra with Sifu Kisu **[Interview]** | Reference videos per style; one martial art per element |
| **Dance-like flow** | End pose of one strike is the start of the next | Demon Slayer ep 19 **[Blog]** | Link poses that double as next wind-up ([[M1 Combo Chains]]) |
| **Slowed contact** | Contact played slower with resistance instead of instant | Chainsaw Man ep 2 hammer **[Blog]** | `AnimationTrack:AdjustSpeed(0.3)` for a few frames after contact, client-side |

## 3. Effects animation

| Term | Meaning | Seen in | R6 translation |
|---|---|---|---|
| **Effects animation (sakuga effects)** | Hand-drawn fire, smoke, water, lightning, debris | All | Particles, Mesh VFX, Beams |
| **Yutapon cubes** | Debris drawn as simplified cuboids, popularised by Yutaka Nakamura because they are easy to draw; now widely used **[Booru wiki]** | OPM 12, MHA 23 | Cube Parts from a pool; Forge `Debris` template = a cube ([[Ground Debris and Craters]]) |
| **Kutsuna lightning** | Lightning drawn as zigzag rays, from Kenichi Kutsuna; common among web-generation animators **[Booru wiki]** | OPM 12 | Short-lived Beams with a zigzag texture, or Forge v2 `LightningBolt` |
| **Spherical smoke** | Smoke and explosions built from shaded spheres with angular outlines (Yoshinari) **[Blog, Booru wiki]** | Gurren Lagann, Kill la Kill | Cel-shaded sphere meshes that scale and fade (Forge Mesh VFX) |
| **Wakame shadows** | Seaweed-like shadow and highlight shapes for metallic shine, 1980s robot anime **[Booru wiki]** | Gurren Lagann ep 22 (Arai) | Hard-edged highlight decals on armour or weapon meshes |
| **Kanada light flare** | Stylised cross-shaped lens flare, often with circles, for shiny robots **[Booru wiki]** | Gurren Lagann eyecatches | Cross-texture BillboardGui that pops in over 2 frames on the finisher |
| **Itano circus** | A dodging actor chased by swirling missiles or projectiles **[Booru wiki]** | Mecha shows; useful for barrages | Homing projectile volley on bezier paths (Forge `BezierParticle`) |
| **Rough effect lines** | Deliberately uneven lines on digital effects to imitate hand-painted cels **[Interview]** | Broly (Shintani) | Broken-alpha edges on effect textures |
| **Paint-on-glass** | Paint animated frame by frame on glass | Mob Psycho 100 (Miyo Sato) **[Blog]** | Painted texture wipes on a ScreenGui for transitions |
| **Background animation** | The background itself animated by hand (collapsing buildings, moving terrain) | Sukuna vs Mahoraga (tag on almost half the clips) **[Booru]** | Client-side destruction tweens in the cinematic |

## 4. Impact and screen

| Term | Meaning | Seen in | R6 translation |
|---|---|---|---|
| **Impact frames (shock frames)** | Special frames that flash for a split second to make an impact land harder **[Booru wiki]** | OPM 12, MHA 23, JJK 20 | 1-3 rendered frames of ColorCorrection + Highlight silhouettes ([[Impact Frames and Screen Effects]]) |
| **Black-and-white frames** | Desaturated or two-tone frames on a hit | OPM 12, JJK 7 | ColorCorrection Saturation -1, Contrast up |
| **Speed lines** | Lines radiating to or streaming past the subject | Imaishi's work everywhere **[Blog]** | ScreenGui line pool; Forge Screen Effect part with particles |
| **Colour burn / filter** | A warm contrast spike on big hits | Broly (vault) | ColorCorrection TintColor + Contrast for 2-4 frames |
| **Heavier shading in action** | More shadow shapes in fight scenes than daily scenes **[Interview]** | Broly | Contrast up, moving key light during ultimates |

## 5. Camera and layout

| Term | Meaning | Seen in | R6 translation |
|---|---|---|---|
| **Storyboard (ekonte)** | The shot-by-shot plan | Every credit list; AoT animators follow Araki's boards closely **[Interview]** | Beat sheet in [[Ultimate Move Staging]] |
| **Layout** | The detailed drawing of each shot's composition | Demon Slayer 19, Shirai drew all layouts **[Blog]** | Camera keys in Styl, posed against a test arena |
| **Action animation director** | Supervises action cuts across an episode or series | Gosei Oda (OPM 12), Arifumi Imai (AoT) | A combat lead who owns timing across a kit |
| **3D background / CG camera** | Background built in 3D so the camera can move through it **[Booru wiki]** | Demon Slayer, AoT, Broly | Free on Roblox: orbit cuts around fighters |
| **Rotation shot** | A shot with significant camera rotation **[Booru wiki]** | JJK 7, MHA 23 (Kiso) | Camera sequencer yaw keys around the anchor |
| **Free-flowing camera** | A digital animator's continuous moving camera | AoT S3 ep 46 (Sakazume) **[Blog]** | One long eased camera key path instead of cuts |
| **Cut on action** | Cutting during the motion so the move hides the cut | All | `cut` flag on a camera key at the strike frame |
| **Three cuts fake an orbit** | Three close cuts at slightly rotated angles read as a camera orbit | Demon Slayer (vault) | Three hard cuts 20-30° apart |
| **Silent beat** | Music dropped, only SFX | Naruto 476-477 (reviewer) | Duck music bus to 0 during the climax ([[Combat Mix and Priority]]) |

## 6. People and movements

| Term | Meaning |
|---|---|
| **Sakuga** | Strictly "drawing pictures"; in fandom, standout animation, and the community that tracks who animated what |
| **Webgen (web-generation) animators** | Animators who came up posting work online and often draw digitally in Flash or similar; associated with Yutapon cubes and Kutsuna lightning **[Booru wiki, Blog]** |
| **Kanada school / neo-Kanada** | Animators influenced by Yoshinori Kanada; the Gainax revival (Imaishi, Yoshinari, Sushio, Amemiya) **[Blog]** |
| **Sakugabooru** | Community database of animation clips tagged by animator; good for finding who to study, not a credit list |

## Common mistakes

- Using "on twos" to mean "every second game frame". At 60 fps that is 30 drawings a second, smoother than anime ones. Twos at 60 fps is a hold of about 5 frames.
- Treating smears as a trail effect that lasts. A smear is one drawing.
- Calling every flash an impact frame. Impact frames are designed images (silhouettes, inverted values, lines), not a white screen.
- Copying Kanada perspective with a wide FOV. Extreme foreshortening on Roblox comes from being **close** with a moderate FOV; very wide FOV just distorts the whole frame.

## Checklist

- [ ] Every borrowed timing is converted from 24 to 60 fps.
- [ ] Smears are 1 drawing (2-3 game frames), ink lines 1-2.
- [ ] Debris, smoke and lightning use simplified shapes.
- [ ] Each term used in a move doc links back here so the team speaks one language.

## Related

[[Anime Fight Scene Library]] · [[Stealing from Anime - Technique to Roblox Map]] · [[Glossary]] · [[Anime Fight Cinematography]] · [[Anime Holds and Limited Animation on R6]] · [[Anime Impact VFX Anatomy]] · [[Combat Animation MOC]]

## Sources

- Sakugabooru tag wiki (via the public wiki API, 2026-11-05): yutapon_cubes https://www.sakugabooru.com/wiki/show?title=yutapon_cubes ; kutsuna_lightning https://www.sakugabooru.com/wiki/show?title=kutsuna_lightning ; impact_frames https://www.sakugabooru.com/wiki/show?title=impact_frames ; smears https://www.sakugabooru.com/wiki/show?title=smears ; wakame_shadows https://www.sakugabooru.com/wiki/show?title=wakame_shadows ; kanada_light_flare https://www.sakugabooru.com/wiki/show?title=kanada_light_flare ; obari_punch https://www.sakugabooru.com/wiki/show?title=obari_punch ; itano_circus https://www.sakugabooru.com/wiki/show?title=itano_circus ; yoshinori_kanada https://www.sakugabooru.com/wiki/show?title=yoshinori_kanada ; yoh_yoshinari https://www.sakugabooru.com/wiki/show?title=yoh_yoshinari ; rotation https://www.sakugabooru.com/wiki/show?title=rotation ; 3d_background https://www.sakugabooru.com/wiki/show?title=3d_background
- Animetudes, neo-Kanada: https://animetudes.com/2021/07/02/gainax-and-the-neo-kanada-renaissance/
- CG Spectrum, Spider-Verse: https://cgspectrum.com/blog/spider-man-into-the-spider-verse-how-they-got-that-mind-blowing-look
- Kanzenshuu, Shintani interview: https://kanzenshuu.com/translations/dbs-broly-theatrical-program-naohiro-shintani-2
- Sakuga Blog articles cited in [[Anime Fight Scene Library]] (Mob Psycho, Demon Slayer, Chainsaw Man, AoT, Reze).
- Slashfilm, Shippuden 167: https://www.slashfilm.com/948641/the-naruto-fight-that-changed-animation-history
- Wave Motion Cannon, Chengxi Huang: https://wavemotioncannon.com/2017/08/08/interview-with-naruto-animator-chengxi-huang-part-22/

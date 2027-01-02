---
tags: [combat-animation, anime, sakuga, reference-library, choreography, impact-frames, smears, camera, vfx, r6]
source_confidence: medium (credits from Wikipedia episode tables, ANN and Sakuga Blog; per-cut animator names from Sakugabooru community tags, which are crowd-sourced and sometimes "presumed"; technique notes paraphrased from Sakuga Blog, Animetudes, interviews; Roblox mapping is rule of thumb)
updated: 2026-11-05
---
# Anime Fight Scene Library

> [!tldr]
> - 22 well-known animated fights, one row each: the show and episode, the key animators where they are documented, what the scene is known for, and one thing to steal for each of animation, VFX and camera. Longer write-ups are in [[Anime Fight Scene Library - TV Series]] (S01-S13) and [[Anime Fight Scene Library - Films and Studio Styles]] (S14-S22).
> - The same few techniques keep coming back: **wide-spaced smears on the fastest frame**, **simplified debris and smoke drawn as shapes** (Yutapon cubes, spherical smoke), **1-3 impact frames**, **long holds next to very fast frames**, **rotating 3D-background cameras**, and **timing that switches between ones, twos and threes inside one cut**. See [[Sakuga Techniques Glossary for Game Animators]].
> - Every row maps onto R6 with **Styl** (Constant easing, holds, camera tracks), **VFX Forge** (Mesh VFX, rock rings and debris, screen effects) and **camera code** (render-step sequencer, trauma shake, FOV kicks). The full map is [[Stealing from Anime - Technique to Roblox Map]].
> - Anime runs at **24 fps**. On twos = 12 new drawings a second, about **5 game frames** held at 60 fps. On threes = 8 a second, about **7-8 frames**. Convert before copying any timing.
> - Not available: Gojo vs Sukuna has **not been animated** as of 2026-11-05 (the JJK anime has reached Culling Game Part 1, with Part 2 announced). Sukuna vs Mahoraga (S11) stands in.

Labels: **[Credits]** official episode credits (Wikipedia/ANN) · **[Booru]** Sakugabooru community tags on clips from that episode · **[Blog]** Sakuga Blog or another written analysis · **[Interview]** the animator or staff · **[Unverified]** a common claim with no written source found.

## How to use this library

1. Pick the move you are building (M1 finisher, heavy, grab, ultimate, awakening, movement).
2. Find a scene whose **problem** matches it: a sword clash, an element clash, a speed blitz, a giant-scale hit, a teleport mix-up.
3. Watch the scene with a frame-stepper ([[Frame-Stepping Method for Combat Footage]]) and write down holds, smears, impact frames and cuts **as frame counts at 24 fps**, then convert to 60 fps.
4. Steal **one** animation idea, **one** VFX idea and **one** camera idea per move. Stealing all three from the same scene keeps the move's language consistent.
5. Check the result against [[Anime Fight Cinematography]] and [[Ultimate Move Staging]].

## The library

| # | Show · episode · fight | Key animators (documented) | Known for | Steal: animation / VFX / camera |
|---|---|---|---|---|
| S01 | **Naruto** (2002) ep 133 · Naruto vs Sasuke, Valley of the End | Norio Matsumoto (most tagged clips), Atsushi Wakabayashi **[Booru]** | Elastic smears, rain and water effects, wide-spaced flying hits | Stretched 1-frame smear pose / rain and splash bursts on impact / tracking pan with the fighters falling |
| S02 | **Naruto Shippuden** ep 167 · Naruto vs Pain climax | Dir/SB Atsushi Wakabayashi; KA Norio Matsumoto, Shingo Yamashita, Kenichi Kutsuna; 2nd KA Shingo Natsume, Kenichi Fujisawa **[Blog, Booru]** | Motion over model: rubbery faces on punches, stretched speed, simplified detail; famously divisive | Squash the victim's head/limbs for 1-2 frames on contact / steam and water rush / hold the frame on the distorted impact |
| S03 | **Naruto Shippuden** eps 476-477 · Naruto vs Sasuke, final battle | SB ep 477 Hiroyuki Yamashita; Chengxi Huang (~70 cuts); Hiroyuki Horiuchi, Toshiro Fujii **[Interview, Booru]** | Long hand-to-hand exchanges, lightning and smoke, a stretch with no music | Act out the move for rhythm before keying / layered lightning beams / drop the music, keep only SFX on the climax |
| S04 | **One-Punch Man** S1 ep 12 · Saitama vs Boros | Dir/SB Shingo Natsume, AD Chikashi Kubota **[Credits]**; Gosei Oda (action AD), Yutaka Nakamura, Yoshimichi Kameda, Arifumi Imai, Norimoto Tokura **[Booru]** | A relay of star animators; cuboid debris, zigzag lightning, B&W impact frames, beams | Snap to a held pose after a blur / Yutapon-cube debris plus zigzag lightning / B&W impact frame then a huge wide |
| S05 | **Mob Psycho 100** S1 ep 5 · Mob vs Teru | SB/ED/AD Kenichi Fujisawa; KA incl. Hiromitsu Seki, Norio Matsumoto (uncredited); paint-on-glass Miyo Sato **[Blog]** | Very simple drawings built for motion, strong spatial perspective, fight extended beyond the manga | Simple, readable silhouettes over detail / psychic distortion as flat shapes / framing changes on every beat |
| S06 | **Mob Psycho 100** S1 ep 12 · finale vs Claw | Yutaka Nakamura (Ishiguro vs Sho), Yuki Igarashi (smoke), Takuji Miyamoto; ADs Yoshimichi Kameda, Kanako Yoshida **[Blog]** | Snappy distortion, smoke as a "signature", unconventional angles | Distorted anticipation frame / smoke puffs that carry the motion / extreme high or low angles on taunts |
| S07 | **My Hero Academia** ep 23 (S2 #10) · Deku vs Todoroki | AD Yoshihiko Umakoshi; Yutaka Nakamura, Yuki Hayashi, Masaya Sekizaki, Yuuta Kiso, Shunichi Ishimoto; effects AD Takashi Hashimoto **[Booru]** | Ice vs fire vs shockwave, cube debris, a rotating clash, heavy resources poured in | Recoil on both fighters / two-element collision (ice shards + blast ring) / orbit cut around the clash point |
| S08 | **Jujutsu Kaisen** S1 ep 7 · Gojo vs Jogo, Unlimited Void | Dir Sunghoo Park, SB Takahiro Shikama **[Credits]**; Sunghoo Park (most clips), Eiji Komatsu **[Booru]** | Fire effects, rotation shots, B&W frames, the domain reveal | Calm, slow "untouchable" walk / domain = full environment swap / slow orbit around a still caster |
| S09 | **Jujutsu Kaisen** S1 ep 20 · Yuji and Todo vs Hanami | Dir Masataka Akai, SB Fuminori Kizaki **[Credits]**; Akai, Sunghoo Park, Norimoto Tokura, Takuji Miyamoto, Hironori Tanaka **[Booru]** | Black Flash, Boogie Woogie swap, smears, impact frames | Perfect-timing crit with its own pose / black-and-red inverted impact frame + black lightning / hard cut on the swap clap |
| S10 | **Jujutsu Kaisen** S2 ep 4 · Gojo vs Toji | Ep dir Arifumi Imai **[Credits]**; Hayato Kurosaki, Yoshihide Ideue, Takahito Katayama, Fei Hung **[Booru]**; series dir Shota Goshozono | Close-quarters weapon fight, heavy smearing, realistic weight | Weapon-chain swings with follow-through / smear arcs on the weapon / tight handheld framing |
| S11 | **Jujutsu Kaisen** S2 ep 17 · Sukuna vs Mahoraga | Dirs Itsuki Tsuchigami, Hakuyu Go, Harumi Yamazaki **[Credits]**; Hakuyu Go, Hayato Kurosaki, Vincent Chansard, Sota Shigetsugu, Takumi Sunakohara **[Booru]** | City-scale destruction, animated backgrounds, fire arrow finale; rushed on TV, fixed on Blu-ray | Feint pose taught by the storyboard / building-scale debris + fire / wide shots where the background itself moves |
| S12 | **Demon Slayer** ep 19 · Tanjiro vs Rui, Hinokami Kagura | Dir/SB/all layouts Toshiyuki Shirai; Masayuki Kunihiro, Mitsuru Obunai; CGI/compositing Yuichi Terao **[Blog]** | Hokusai-style water, 2D characters in 3D spaces, clarity despite busy shots | Dance-like flow between strikes / stylised element ribbon with ink outline / 3D-space rotation around the swordsman |
| S13 | **Chainsaw Man** ep 12 · vs Katana Man | Kouki Fujimoto, Takuya Niinuma, Shouichi, Tatsuya Yoshihara, Benjamin Faure **[Booru]**; dir Ryu Nakayama | "Animating live action": grounded, film-like choreography, 2D/CG blend | Slow the contact for resistance / blood and spark sprays / film-style coverage, few anime shortcuts |
| S14 | **Sword of the Stranger** (2007) · final duel | Yutaka Nakamura (KA, action animation supervisor), Tsunenori Saito, Hidetsugu Ito **[Booru, Blog]** | About 2.5 min sword duel; Nakamura reworked boards and planned the action | Read the blade path in every frame / sparks + dust per clash / camera tracks low and close, then a wide |
| S15 | **Dragon Ball Super: Broly** (2018) | Dir Tatsuya Nagamine; AD/design Naohiro Shintani; Yuya Takahashi, Naotoshi Shida, Naoki Tate **[Credits, Booru]** | More shading in action than in daily scenes, rough brush-like effect lines, 38-frame punch hold, low angles | Long hold on the climax punch / rough-edged energy textures / low angle + 3D-background orbit |
| S16 | **Gurren Lagann** eps 8, 15, 27 | Dir Hiroyuki Imaishi; Sushio, Yoh Yoshinari, Akira Amemiya, Tadashi Hiramatsu **[Booru, Blog]** | Neo-Kanada: huge poses, timing that switches 1s/2s/3s, speed lines + smears, Kanada light flares, spherical smoke | Mix stepped and smooth timing in one move / cross-shaped lens flare on the finisher / mecha pushes toward the lens |
| S17 | **Kill la Kill** eps 1, 24, 25 | Yoh Yoshinari, Takafumi Hori, Sushio, Akira Amemiya **[Booru]**; dir Hiroyuki Imaishi | Limited animation, held poses with effects moving, bold type on screen | Pose-to-pose stepped holds / effects keep moving while bodies hold / giant type card as the cut-in **[Unverified analysis]** |
| S18 | **Fate/Zero** ep 4 (Saber vs Lancer), eps 14-15 (Berserker vs Archer) | Ep 4 dir Takashi Suhara, AD Keita Shimizu **[Credits]**; Masayuki Kunihiro, Mitsuru Obunai, Nozomu Abe **[Booru]** | Weapon clashes with composited sparks and glow, CG-assisted chase | Reach difference in poses (spear vs sword) / spark bursts with glow / camera moves "like a film" |
| S19 | **Attack on Titan** S1 ODM scenes; S3 ep 54 (Levi vs Beast Titan) | Arifumi Imai (action AD, ODM concept with Tetsuro Araki and CG dir Shuuhei Yabuta), Yasuyuki Ebara **[Booru wiki, Booru]** | ODM swings over 3D backgrounds, spinning blade attacks | Arc-based grapple swing / wind streaks + blade trail / camera rides the swing arc |
| S20 | **Chainsaw Man – The Movie: Reze Arc** (2025) | Dir Tatsuya Yoshihara; action dir Sota Shigetsugu; Toshiyuki Sato, Riki Matsuura, Hayato Kurosaki, Kaito Tomioka **[Blog]** | Explosions as fireworks, fewer drawings on purpose for a dumber fight, sparks leaving colour trails | Fewer keys as a character choice / firework-palette explosions / snappy manga-rhythm cuts |
| S21 | **Spider-Man: Into the Spider-Verse** (2018) | Josh Beveridge (head of character animation), Jeff Panko **[Interview]** | Mostly on twos; ones for some shots; ink lines and smears for 1-2 frames only; stepped echoes instead of motion blur | Twos for bodies, ones for camera / ink-line accents for 1-2 frames / no blur: afterimage echoes |
| S22 | **Avatar: The Last Airbender** and **The Legend of Korra** | Martial-arts consultant Sifu Kisu; Korra: Studio Mir (In Seung Choi most tagged), Joaquim Dos Santos **[Interview, Booru]** | Each element built on a real martial art, choreography from filmed reference | One real martial style per element / effects follow the body's arc / clean, readable wides |

## Patterns across the library

- **Specialists in relay.** OPM 12 and Sukuna vs Mahoraga are built from many short cuts, each by a different specialist. The scene holds together through the storyboard and a shared colour script, not one style. For a kit: let each move look different, but lock palette, glow and impact-frame language across the kit ([[Building an Effect Library]]).
- **Simplify the effect, not the timing.** Yutapon cubes, spherical smoke and Kutsuna zigzags are simplified *shapes* animated with careful timing. On Roblox that means cheap Parts and meshes with good easing, not dense particles ([[VFX Performance Budgets]]).
- **The hold is the punchline.** Broly's punch hold, Gojo's calm walk and Kill la Kill's poses all put a held drawing next to the fastest frames. See [[Anime Holds and Limited Animation on R6]].
- **3D space is common now.** Demon Slayer, AoT, MHA and Broly all rotate the camera around fighters on 3D backgrounds. Roblox already is 3D space: orbit cuts cost little ([[Cinematic Camera for Ultimates]]).
- **Divisive styles exist.** Shippuden 167 (off-model) and Chainsaw Man (live-action realism) split audiences. Pick one register per game and keep it.

## Common mistakes

- Copying anime timing frame-for-frame at 60 fps. A 24 fps 2-frame smear is about 5 game frames; a 1-frame smear at 60 fps disappears.
- Stealing the whole scene. A 2.5-minute duel is not a move. Take one beat.
- Trusting Sakugabooru tags as credits. They are community attributions on individual clips; some are marked "presumed". Use them to find who to study, not to cite as fact.
- Copying the most famous cut instead of the one that solves your problem (a sword game learns more from Sword of the Stranger than from Boros).
- Putting held anime poses in M1s. Holds belong in committed, hit-confirmed moments.
- Six impact frames and a domain-scale environment swap on a mid-tier skill. Reserve the top tier ([[Ultimate VFX Escalation]]).

## Checklist

- [ ] The move has one reference scene and one beat chosen from it.
- [ ] The beat is written as 24 fps frame counts and converted to 60 fps.
- [ ] One animation, one VFX and one camera idea taken, not more.
- [ ] The technique is mapped in [[Stealing from Anime - Technique to Roblox Map]].
- [ ] Holds and impact frames only on committed or hit-confirmed beats.
- [ ] Screen effects respect the reduce-flashing and shake settings ([[Combat Controls Accessibility and Device Fairness]]).

## Related

[[Anime Fight Scene Library - TV Series]] · [[Anime Fight Scene Library - Films and Studio Styles]] · [[Sakuga Techniques Glossary for Game Animators]] · [[Stealing from Anime - Technique to Roblox Map]] · [[Anime Fight Cinematography]] · [[Anime Holds and Limited Animation on R6]] · [[Impact Frames and Screen Effects]] · [[Cinematic Camera for Ultimates]] · [[Ultimate Move Staging]] · [[Combat Animation MOC]]

## Sources

- Sakugabooru post search (artist tags filtered by episode, queried 2026-11-05 through the public `post.json` API), e.g. https://www.sakugabooru.com/post?tags=one-punch_man , https://www.sakugabooru.com/post?tags=my_hero_academia , https://www.sakugabooru.com/post?tags=jujutsu_kaisen_season_2 , https://www.sakugabooru.com/post?tags=naruto_shippuuden
- Wikipedia: One-Punch Man season 1 https://en.wikipedia.org/wiki/One-Punch_Man_season_1 ; Jujutsu Kaisen season 1 https://en.wikipedia.org/wiki/Jujutsu_Kaisen_season_1 ; season 2 https://en.wikipedia.org/wiki/Jujutsu_Kaisen_season_2 ; season 3 https://en.wikipedia.org/wiki/Jujutsu_Kaisen_season_3 ; Fate/Zero episodes https://en.wikipedia.org/wiki/List_of_Fate/Zero_episodes
- Sakuga Blog: MHA eps 21-22 https://blog.sakugabooru.com/2017/05/31/my-hero-academia-episodes-21-and-22-season-2-episodes-8-and-9/ ; Mob Psycho 100 ep 5 https://blog.sakugabooru.com/2016/08/08/mob-psycho-100-episode-5/ ; ep 12 https://blog.sakugabooru.com/2016/09/27/mob-psycho-100-episode-12/ ; Demon Slayer https://blog.sakugabooru.com/2019/08/15/kimetsu-no-yaiba-the-power-of-ufotables-harmony/ ; CSM notes 01-03 https://blog.sakugabooru.com/2022/10/31/the-two-chainsaw-mans-csm-production-notes-01-03/ ; Reze https://blog.sakugabooru.com/2026/01/06/chainsaw-man-reze-the-movie-of-the-moment/ ; JJK S2 notes https://blog.sakugabooru.com/2023/10/24/creators-rebelling-against-the-odds-jujutsu-kaisen-season-2-production-notes-1-13/ ; AoT S3 ep 46 https://blog.sakugabooru.com/2018/09/19/attack-on-titan-season-3-09-episode-46-production-highlights/
- Slashfilm, Naruto Shippuden ep 167 production: https://www.slashfilm.com/948641/the-naruto-fight-that-changed-animation-history
- Wave Motion Cannon, Chengxi Huang interview part 2: https://wavemotioncannon.com/2017/08/08/interview-with-naruto-animator-chengxi-huang-part-22/
- Animetudes, "Gainax and the Neo-Kanada Renaissance": https://animetudes.com/2021/07/02/gainax-and-the-neo-kanada-renaissance/
- Kanzenshuu, Naohiro Shintani theatrical program interview: https://kanzenshuu.com/translations/dbs-broly-theatrical-program-naohiro-shintani-2
- CG Spectrum, Spider-Verse look (Panko, Beveridge, Basantani): https://cgspectrum.com/blog/spider-man-into-the-spider-verse-how-they-got-that-mind-blowing-look
- Sifu Kisu and Avatar/Korra choreography: https://www.cbr.com/avatar-animator-realistic-martial-arts/ ; https://news.yahoo.com/takes-reference-actor-animation-151633414.html
- Sword of the Stranger and Nakamura: https://japansociety.org/?p=53413 ; https://blog.alltheanime.com/sword-of-the-stranger/
- Vault: the Broly 38-frame hold and low-angle notes come from the ForgottenRelics Yuya Takahashi breakdown cited in [[Anime Fight Cinematography]].

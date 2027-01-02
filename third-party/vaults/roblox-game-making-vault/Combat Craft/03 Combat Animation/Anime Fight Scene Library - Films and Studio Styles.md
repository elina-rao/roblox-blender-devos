---
tags: [combat-animation, anime, sakuga, reference-library, dragon-ball, gurren-lagann, kill-la-kill, fate-zero, attack-on-titan, spider-verse, avatar, korra, r6]
source_confidence: medium (credits from Wikipedia, interviews and Sakuga Blog; per-clip animator names from Sakugabooru tags; Kill la Kill technique notes have no dedicated written analysis found; R6 steals are rule of thumb, not tested)
updated: 2026-11-05
---
# Anime Fight Scene Library - Films and Studio Styles

> [!tldr]
> - Scenes S14-S22 of the [[Anime Fight Scene Library]]: films (Sword of the Stranger, Dragon Ball Super: Broly, Chainsaw Man Reze, Spider-Verse), the Gainax/Trigger lineage (Gurren Lagann, Kill la Kill), ufotable and WIT action (Fate/Zero, Attack on Titan), and Western martial-arts choreography (Avatar, Korra). TV shonen fights are in [[Anime Fight Scene Library - TV Series]].
> - What these add to the TV list: **timing that changes inside a shot** (Gurren Lagann, Spider-Verse), **style as a lighting switch** (Broly's heavier shading in action), **movement systems designed with CG** (AoT's ODM gear), and **real martial arts as the source of each style** (Avatar).
> - Spider-Verse is the most directly useful for 3D: mostly on twos, ones for some shots, hair and cloth simulated on ones, ink lines and smears for **1-2 frames only**, and stepped echoes instead of motion blur.

Labels: **[Credits]** · **[Booru]** Sakugabooru clip tags · **[Blog]** written analysis · **[Interview]** · **[Unverified]** · **[Rule of thumb]** the Roblox translation.

## S14 Sword of the Stranger (2007): the final duel

- **Who:** Studio Bones. **Yutaka Nakamura** was key animator and action animation supervisor; as action director he reworked the storyboards and planned the action before drawing **[Blog]**. Sakugabooru clips from the film name Tsunenori Saito (mostly production art), Yutaka Nakamura, Hidetsugu Ito and Masahiro Sato **[Booru]**. Animator LeSean Thomas described the film as Nakamura's breakout **[Blog]**.
- **Known for:** a sword duel of about two and a half minutes, often listed among the best animated fights.
- **Steal for R6:**
  - *Animation:* **the blade path must read in every frame**. Key the sword tip first, then the arm ([[Weapon Swing Arcs]]). On clashes, both blades bounce back 2-3 frames.
  - *VFX:* every clash gets a **spark burst plus a small dust kick** at the feet. The dust sells that the fighters push off the ground ([[Weapon Trails and Impact VFX by Class]]).
  - *Camera:* stay **low and close** during exchanges, then cut to a wide when a fighter is knocked back. The wide resets the viewer's sense of space.

## S15 Dragon Ball Super: Broly (2018)

- **Who:** directed by **Tatsuya Nagamine**; **Naohiro Shintani** was animation director and character designer **[Credits]**. Sakugabooru clips name Shintani most often (largely design sheets), then **Yuya Takahashi**, Naoki Tate, Isami Takara, Mehdi Aouichaoui, Naotoshi Shida and Ryo Onishi **[Booru]**. A fan forum singles out Shida's work on the Gogeta fight for camera work and sharp shading **[Unverified]**.
- **Known for:** Shintani says action scenes use more shading than everyday scenes to feel more thrilling, and the battle effect lines were roughened to imitate uneven hand-painted cel lines instead of uniform digital lines **[Interview]**. The vault's Broly breakdown notes low-angle close-ups and a punch held about 38 frames ([[Anime Fight Cinematography]]).
- **Steal for R6:**
  - *Animation:* a **long hold on the climax punch** inside a cinematic, 0.8-1.5 s, with the camera, aura and debris still moving ([[Anime Holds and Limited Animation on R6]]).
  - *VFX/lighting:* a **lighting switch for action**: when the ultimate starts, raise ColorCorrection Contrast, drop Brightness slightly and give both fighters a darker Highlight-free rim from a moving PointLight. More "shading" in the action beat only. Use **rough-edged** energy textures (broken alpha edges) instead of clean gradients ([[Texture Recipes - Slashes Stars Sparks Smoke]]).
  - *Camera:* a **low angle** with FOV 40-50 for the hero shot, and an orbit across open terrain for the wide.

## S16 Gurren Lagann (2007): eps 8, 15, 27

- **Who:** directed by **Hiroyuki Imaishi** (storyboard eps 1, 8, 27; episode direction ep 27) **[Credits]**. Sakugabooru clips from eps 8, 15 and 27 name **Sushio**, Imaishi, Tadashi Hiramatsu, **Yoh Yoshinari**, **Akira Amemiya** and Chikashi Kubota **[Booru]**.
- **Known for (neo-Kanada style):** exaggerated poses; robots moving toward and away from the camera in 3D space; Sushio's sequence switches between ones, twos and threes for a wild rhythm; speed lines combined with smears; Kanada-style cross-shaped light flares; Yoshinari's smoke and explosions shaded as round volumes; Amemiya's camera-like rotating backgrounds **[Blog]**.
- **Steal for R6:**
  - *Animation:* **switch timing inside one move**: the wind-up on threes (Constant keys every 3 drawings = about 7-8 game frames), the strike on ones (smooth, wide spacing), the follow-through on twos. Styl lets you set easing per key, so mix Constant and Linear in one clip.
  - *VFX:* a **Kanada light flare** (a cross-shaped flare with a few circles) on the finisher's contact point. A BillboardGui with a cross texture that scales up over 2 frames and fades over 6. Spherical, cel-shaded smoke: Forge Mesh VFX spheres with a two-tone texture instead of soft particles.
  - *Camera:* the subject **pushes toward the lens** on the release. Animate the attacker's root toward the camera (or the camera toward the attacker) in the last 3 frames before contact.

## S17 Kill la Kill (2013): eps 1, 24, 25

- **Who:** Studio Trigger, directed by Hiroyuki Imaishi; character design and chief animation direction by Sushio **[Credits]**. Sakugabooru clips from eps 1, 24 and 25 name **Yoh Yoshinari** most often, then Takafumi Hori, Sushio, Akira Amemiya, Shuhei Handa and Kengo Saito **[Booru]**.
- **Known for:** smears and effects on most tagged clips **[Booru]**. Imaishi's limited, highly modulated animation and stark slow-in/slow-out comes from his earlier work **[Blog]**. The show's huge on-screen typography and frozen-pose comedy are widely recognised, but I found no written analysis of them for this library **[Unverified]**.
- **Steal for R6:**
  - *Animation:* **pose-to-pose with stepped holds** for taunts and ultimates. Bodies hold while effects move.
  - *VFX:* effects **never stop moving during a body hold**: a flowing cape accessory, aura flicker, scrolling Beam textures.
  - *Camera/UI:* a **giant type card** as the cut-in: the move name filling the screen in bold type for 0.4-0.6 s ([[Ultimate VFX Escalation]]).

## S18 Fate/Zero (2011-2012): ep 4 Saber vs Lancer, eps 14-15 Berserker vs Archer

- **Who:** ufotable. Ep 4 directed by **Takashi Suhara**, AD **Keita Shimizu** **[Credits]**. Sakugabooru clips from eps 4, 5, 14 and 15 name **Masayuki Kunihiro** most often, then Mitsuru Obunai, Takeyoshi Omagari, Nozomu Abe and Atsushi Ikariya; cgi and sparks tags are common **[Booru]**.
- **Known for:** weapon clashes with composited sparks and glow; a camera that reviewers compare to live-action films.
- **Steal for R6:**
  - *Animation:* **reach in the pose**. A spear user's stance is wide and long, a swordsman's compact. The difference should read from the silhouette alone ([[Spears Polearms and Scythes]], [[Swords and Katanas]]).
  - *VFX:* **spark bursts with bloom**: high-LightEmission spark particles plus a 1-frame bright core, so post-processing Bloom picks them up ([[Post-processing and VFX Interaction]]).
  - *Camera:* smooth dolly moves between clashes, hard cuts on each clash.

## S19 Attack on Titan: S1 ODM scenes, S3 ep 54 (Levi vs Beast Titan)

- **Who:** **Arifumi Imai** was action animation director for seasons 1-3. Together with director Tetsuro Araki and CG director Shuuhei Yabuta he worked out how ODM gear should move, and he storyboarded and animated many action set pieces **[Booru wiki]**. Sakugabooru clips from key S1 episodes name Yasuyuki Ebara and Imai, tagged 3d_background and cgi; ep 54 clips name Imai most often **[Booru]**. At an ANN panel, the action animators explained that when 2D characters move through 3D environments they draw rough keys to guide the 3D staff, and that much praised choreography comes straight from Araki's storyboards **[Interview]**. In S3 ep 46, Takahito Sakazume added a free-flowing camera **[Blog]**.
- **Known for:** swinging ODM flight over 3D backgrounds; Levi's spinning blade attacks.
- **Steal for R6:**
  - *Animation:* a **grapple swing** is an arc: pose the body along the arc tangent, legs trailing, and snap the pose forward at the bottom of the swing ([[Animating Movement Tech on R6]]).
  - *VFX:* **wind streaks plus a blade trail** during the swing, and a spinning ring trail for a Levi-style spin attack ([[Dash and Movement Trails]]).
  - *Camera:* the camera **rides the swing arc** a little behind the player, with FOV widening at the bottom of the swing (speed) and narrowing at the top (hang time) ([[Movement Feel - Leniency Camera and Momentum]]).

## S20 Chainsaw Man – The Movie: Reze Arc (2025)

- **Who:** directed by **Tatsuya Yoshihara**, who handled the final confrontation himself; action director **Sota "Honehone" Shigetsugu**; key animators include Toshiyuki Sato, Riki Matsuura (2D effects), Hayato Kurosaki (dense effects), Benjamin Faure, Kouki Fujimoto, Aya Suzuki, Keiichiro Watanabe and Kaito Tomioka **[Blog]**. Sakugabooru clips name Shouichi, Sota Shigetsugu and Takuya Niinuma most often **[Booru]**.
- **Known for:** snappy cuts that follow the manga's rhythm; explosions styled like the fireworks from an earlier date scene; sparks moving so fast that colour trails behind; one sequence uses **fewer drawings on purpose** to fit a less intelligent fight; some CG elements sit awkwardly against the hand-drawn work **[Blog]**.
- **Steal for R6:**
  - *Animation:* **fewer keys as characterisation**. A brute's kit can be on threes with big holds; a technical fighter's kit smooth. Timing is part of the character.
  - *VFX:* **firework-palette explosions**: multi-colour sparks with long trails and a burst shape, not orange fireballs. Particles with `LightEmission` 1, long `Lifetime` on trails ([[Beam Attacks and Explosions]]).
  - *Camera:* fast cuts on the beats of a combo cinematic, with one wide shot used as a "breath" before the end.

## S21 Spider-Man: Into the Spider-Verse (2018)

- **Who:** Sony Pictures Imageworks; **Josh Beveridge** (head of character animation), supervising animator **Jeff Panko**, VFX supervisor **Geeta Basantani** **[Interview]**.
- **Known for:** the film is mostly on twos. Animators worked on ones and then deleted every second key, because posing directly on twos looked choppy. Hair and cloth had to simulate on ones or they jumped. Beveridge ruled that smears and ink lines work for one or two frames and overwhelm the animation beyond that. There is no motion blur; a stepped echo effect suggests blur while keeping the image sharp **[Interview]**. A WIRED video breakdown (read as a transcript) describes switching to ones for shots where Miles is fast or skilled and twos where he struggles **[Interview, secondary]**.
- **Steal for R6:**
  - *Animation:* **key on ones, then step**. Author the move smooth in Styl, check it, then convert the cinematic section to Constant keys every 2 drawings (every 5 game frames). Keep capes, hair and accessories simulated smoothly.
  - *VFX:* **ink-line accents for 1-2 frames** around the fist or blade on contact. A flat black Beam or decal flash; never longer.
  - *Camera:* **twos for bodies, ones for the camera**. The camera moves smoothly every frame while bodies step, which keeps it readable at 60 Hz. Replace motion blur with **afterimage echoes**: 2-3 Highlight-filled clones at stepped positions ([[Dash and Movement Trails]]).

## S22 Avatar: The Last Airbender and The Legend of Korra

- **Who:** martial-arts consultant **Sifu Kisu**. Fights were performed by martial artists, filmed, and used as animation reference; Kisu sometimes performed both fighters separately **[Interview]**. Korra added MMA fighters for the pro-bending moves. Sakugabooru clips from Korra name **In Seung Choi** (Studio Mir) most often, then Lee Dae Woo and **Joaquim Dos Santos** **[Booru]**.
- **Known for:** each bending art built on a real martial art. Sources mostly list **Ba Gua** for air, **Hung Gar** for earth, **Northern Shaolin** for fire and **Tai Chi** for water (the mapping varies slightly between sources) **[Interview]**.
- **Steal for R6:**
  - *Animation:* **one real martial style per element or attunement**. Flame: fast, linear Northern Shaolin kicks. Earth: rooted Hung Gar stances. Wind: circular Ba Gua footwork. Water: Tai Chi push-pull. Players read the element from footwork before the VFX appears ([[Fists and Martial Arts]], [[Element Themes]]).
  - *VFX:* the effect **follows the body's arc**: a fire kick's flame trail follows the foot's path, not a fixed projectile. Attach a Trail or Beam to the foot attachment during the kick window.
  - *Camera:* clean, readable wides with both fighters in frame. Martial choreography is about exchanges, so frame the relationship, not just the hit.

## Common mistakes

- Converting a whole move to twos. Spider-Verse keeps camera and secondary motion on ones; only the bodies step.
- Ink lines or smears held for 3+ frames. They stop reading as speed and start reading as a glitch.
- Long Broly-style holds outside a locked cinematic.
- Mixing styles without a rule: a Trigger-style giant type card on one ult and a grounded Chainsaw Man camera on the next.
- Copying the element look of Avatar without the footwork. The body is the tell.

## Checklist

- [ ] Timing changes inside the move are deliberate (threes for wind-up, ones for strike).
- [ ] Camera and secondary motion stay smooth while bodies step.
- [ ] Smears and ink lines are 1-2 drawings long.
- [ ] Each element or style has its own footwork vocabulary.
- [ ] Cinematic lighting changes reset when control returns.

## Related

[[Anime Fight Scene Library]] · [[Anime Fight Scene Library - TV Series]] · [[Sakuga Techniques Glossary for Game Animators]] · [[Stealing from Anime - Technique to Roblox Map]] · [[Anime Holds and Limited Animation on R6]] · [[Combat Animation MOC]]

## Sources

- Sakugabooru clip tags (queried 2026-11-05): https://www.sakugabooru.com/post?tags=sword_of_the_stranger ; https://www.sakugabooru.com/post?tags=dragon_ball_super%3A_broly ; https://www.sakugabooru.com/post?tags=tengen_toppa_gurren_lagann ; https://www.sakugabooru.com/post?tags=kill_la_kill ; https://www.sakugabooru.com/post?tags=fate%2Fzero ; https://www.sakugabooru.com/post?tags=shingeki_no_kyojin ; https://www.sakugabooru.com/post?tags=chainsaw_man_reze-hen ; https://www.sakugabooru.com/post?tags=the_legend_of_korra
- Sakugabooru wiki, arifumi_imai: https://www.sakugabooru.com/wiki/show?title=arifumi_imai
- Japan Society on Sword of the Stranger: https://japansociety.org/?p=53413 ; All The Anime: https://blog.alltheanime.com/sword-of-the-stranger/
- Kanzenshuu, Shintani interview: https://kanzenshuu.com/translations/dbs-broly-theatrical-program-naohiro-shintani-2 ; Broly credits (Wikipedia mirror): https://wiki.riteme.site/wiki/Dragon_Ball_Super_Broly ; Kanzenshuu forum on Broly animators: https://www.kanzenshuu.com/forum/viewtopic.php?p=1789168
- ANN, Hiroyuki Imaishi credits: https://www.animenewsnetwork.com/encyclopedia/people.php?id=915 ; Sushio credits: https://www.animenewsnetwork.com/encyclopedia/people.php?id=31564
- Animetudes, neo-Kanada: https://animetudes.com/2021/07/02/gainax-and-the-neo-kanada-renaissance/
- Wikipedia, Fate/Zero episodes: https://en.wikipedia.org/wiki/List_of_Fate/Zero_episodes
- ANN, Kabaneri and Attack on Titan action panel: https://animenewsnetwork.com/interest/2018-03-06/behind-the-action-animation-of-kabaneri-of-the-iron-fortress-and-attack-on-titan/.128546
- Sakuga Blog: AoT S3 ep 46 https://blog.sakugabooru.com/2018/09/19/attack-on-titan-season-3-09-episode-46-production-highlights/ ; Reze https://blog.sakugabooru.com/2026/01/06/chainsaw-man-reze-the-movie-of-the-moment/
- CG Spectrum, Spider-Verse: https://cgspectrum.com/blog/spider-man-into-the-spider-verse-how-they-got-that-mind-blowing-look ; WIRED breakdown transcript: https://rosetta.to/u/wired/how-animators-created-the-spider-verse-wired?t=0
- Avatar/Korra: https://www.cbr.com/avatar-animator-realistic-martial-arts/ ; https://news.yahoo.com/takes-reference-actor-animation-151633414.html ; https://www.gameinformer.com/games/the_legend_of_korra/b/ps3/archive/2014/08/01/five-things-you-need-to-know-about-the-legend-of-korra.aspx

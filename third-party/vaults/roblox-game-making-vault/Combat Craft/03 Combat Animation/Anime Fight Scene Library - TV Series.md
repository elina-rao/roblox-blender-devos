---
tags: [combat-animation, anime, sakuga, reference-library, naruto, one-punch-man, mob-psycho, my-hero-academia, jujutsu-kaisen, demon-slayer, chainsaw-man, r6]
source_confidence: medium (credits from Wikipedia/ANN and Sakuga Blog; per-clip animator names from Sakugabooru tags, crowd-sourced; techniques paraphrased from written analyses; R6 steals are rule of thumb, not tested)
updated: 2026-11-05
---
# Anime Fight Scene Library - TV Series

> [!tldr]
> - Scenes S01-S13 of the [[Anime Fight Scene Library]]: the TV battle-shonen fights (Naruto, One-Punch Man, Mob Psycho 100, My Hero Academia, Jujutsu Kaisen, Demon Slayer, Chainsaw Man). Films and studio styles are in [[Anime Fight Scene Library - Films and Studio Styles]].
> - Each entry: who animated it (as far as written sources say), what it is known for, and a concrete **steal list for R6**: one animation, one VFX and one camera technique, named in Styl, VFX Forge or camera-code terms.
> - Biggest lessons from TV fights: **simple shapes with good timing beat detailed drawings** (Mob 5, Shippuden 167), **one recognisable effect "signature" per move** (Yutapon cubes, Kutsuna lightning, Black Flash), and **a hold or a calm beat next to the chaos** (Gojo's walk, Boros's held aftermath).
> - Frame counts in anime are at 24 fps. At 60 fps multiply by 2.5 (2 drawings = 5 frames).

Labels: **[Credits]** · **[Booru]** Sakugabooru clip tags · **[Blog]** written analysis · **[Interview]** · **[Unverified]** · **[Rule of thumb]** the Roblox translation.

## S01 Naruto (2002) ep 133: Naruto vs Sasuke at the Valley of the End

- **Who:** Sakugabooru clips from eps 133-134 are mostly tagged **Norio Matsumoto** (12 of 21), with **Atsushi Wakabayashi** **[Booru]**.
- **Known for:** liquid (rain, waterfall), smears and smoke on almost every tagged clip. Matsumoto's stretch-and-smear style is the visual root that Slashfilm points to when explaining Shippuden 167 **[Blog]**.
- **Steal for R6:**
  - *Animation:* on the fastest frame of a dash-punch, key a **stretched pose** (arm over-extended past the R6 limit, torso leaning far forward) for one 24 fps frame = 2-3 frames at 60, then snap to contact. Styl: put it on its own key with **Constant** easing in and out so it never blends ([[Styl Easing and Graph Editor]]).
  - *VFX:* rain or water **splash bursts on contact** rather than a generic flash, for a water-themed fighter. Forge: a Mesh VFX droplet crown (Start small, End wide, fade) plus `:Emit()` of a splash flipbook ([[VFX Forge Mesh VFX]]).
  - *Camera:* a **tracking pan** that falls with both fighters in a slam. Camera sequencer: keyframe the offset relative to the frozen anchor and move the anchor down with the victim ([[Cinematic Camera for Ultimates]]).

## S02 Naruto Shippuden ep 167: Naruto vs Pain climax

- **Who:** directed and storyboarded by **Atsushi Wakabayashi** (his first Shippuden episode). Key animation by **Norio Matsumoto**, **Shingo Yamashita** (aged 22; he animated the first several minutes alone) and **Kenichi Kutsuna**; second key animation by **Shingo Natsume** and **Kenichi Fujisawa** **[Blog]**. Sakugabooru clips from the episode carry those three key animators' names **[Booru]**.
- **Known for:** motion over model. Faces turn rubbery when punched, Pain's face stretches at high speed, detail is stripped away, and the Nine-Tails transformation reads as a mutating orange mass. Water and steam carry the speed. It was made with Flash for faster checks, took about 6-7 weeks of storyboarding and about 2.5 months of animation **[Blog]**. Many fans found it off-model and out of tone with the manga; it is still studied by animators.
- **Steal for R6:**
  - *Animation:* the **victim deforms, not the attacker**. R6 parts cannot bend, so fake it: scale the victim's Head mesh (or a face decal swap) and over-rotate the Neck for 1-2 rendered frames on contact. Keep it to the hit-confirmed finisher.
  - *VFX:* a **steam/water rush** behind a dash: Forge Mesh VFX streaks aligned to travel plus a smoke flipbook trail ([[Dash and Movement Trails]]).
  - *Camera:* **hold the camera still** on the distorted frame (no shake for 2-3 frames), then release with a hard trauma kick. The still frame makes the distortion readable.
- **Caution:** divisive register. If your game is clean and on-model elsewhere, a rubbery finisher will look like a bug.

## S03 Naruto Shippuden eps 476-477: Naruto vs Sasuke, the final battle

- **Who:** Chengxi Huang animated about **70 cuts** across both episodes. Ep 477 was storyboarded by **Hiroyuki Yamashita**, who also guided the battle as animation director, and they discussed ideas daily **[Interview]**. Sakugabooru clips name Hiroyuki Yamashita most often, then Hiroyuki Horiuchi, Chengxi Huang and Toshiro Fujii **[Booru]**.
- **Known for:** long hand-to-hand exchanges with lightning, smoke and wind on most clips. Huang reworked a dagger throw so the blades rebound together and curve toward Naruto. He acts movements out to find their rhythm before drawing **[Interview]**. One reviewer noticed a stretch that drops the music and keeps only sound effects and voices.
- **Steal for R6:**
  - *Animation:* **film yourself** (phone camera, side view) doing the combo before keying it in Styl. Use the video only for rhythm and weight shifts, not for poses; R6 rigid limbs need stronger poses than a human ([[Mocap and Retargeting for R6]]).
  - *VFX:* stacked **lightning beams** on clashes. On Forge 1.4.5 build them by hand (Beam with a zigzag texture); on v2 use the `LightningBolt` tag ([[VFX Forge Beams Beziers and Lightning]]).
  - *Camera/audio:* in a finisher, **duck the music to silence** for the climax and play only the hit SFX layers. Silence reads as a big moment ([[Combat Mix and Priority]]).

## S04 One-Punch Man S1 ep 12: Saitama vs Boros

- **Who:** directed and storyboarded by **Shingo Natsume**, animation director **Chikashi Kubota** (Madhouse) **[Credits]**. ANN lists ep 12 key animation under an alias that Sakugabooru records as one of **Yutaka Nakamura**'s pen names. Sakugabooru clips from ep 12 name **Gosei Oda** (credited as action animation director on two clips), Yutaka Nakamura, Yoshimichi Kameda, Arifumi Imai, Norimoto Tokura, Isao Hayashi, Fumiaki Kouta, Hidehiko Sawada, Mahiro Maeda, Shin Ogasawara and others **[Booru]**.
- **Known for:** a relay of guest specialists. Tags on the clips: debris, smoke, impact frames, beams, **Yutapon cubes** (cuboid debris), **Kutsuna lightning** (zigzag rays) and black-and-white frames. A forum poster at the time noted that every animator from the earlier sakuga posts worked on this episode.
- **Steal for R6:**
  - *Animation:* after a blur of exchanges, **snap into a held pose** (attacker settled, cape still) for 0.4-0.6 s. The contrast between blur and hold is the gag and the power.
  - *VFX:* **Yutapon-cube debris**: pure cube Parts, random sizes, thrown outward and spinning. Forge: a `Debris` folder under a `Shockwave` attachment with a cube template Part ([[VFX Forge Shockwaves Shake and Screen Effects]]). Add **zigzag lightning** on the aura with short-lived Beams.
  - *Camera:* a **black-and-white impact frame** (ColorCorrection Saturation -1, high contrast) for 2-3 frames, then cut to a **very wide** shot to show the scale ([[Impact Frames and Screen Effects]]).

## S05 Mob Psycho 100 S1 ep 5: Mob vs Teru

- **Who:** **Kenichi Fujisawa** did storyboard, episode direction, animation direction and key animation. Key animators include Hiromitsu Seki, Shin Ogasawara, Yukihiro Urata, Keiichiro Watanabe, Yuki Igarashi and others; **Norio Matsumoto** worked uncredited; paint-on-glass by **Miyo Sato** **[Blog]**. A later Sakuga Blog note calls Fujisawa the main figure behind this fight.
- **Known for:** mostly very simple drawings focused on motion; Seki's sequences show strong understanding of spatial motion and perspective; Fujisawa extended the fight beyond the manga and changed framing freely **[Blog]**.
- **Steal for R6:**
  - *Animation:* R6 is already simple. Lean into **silhouette and spacing** over detail: big, clear key poses and wide spacing on the fastest frames ([[Posing and Silhouette on R6]]).
  - *VFX:* psychic power as **flat 2D shapes**: BillboardGui or flat-shaded Mesh VFX rings with no glow gradients, coloured by the user's aura.
  - *Camera:* change the **framing on every beat** of a combo cinematic (close, wide, low), with cuts not moves, as long as the 180° line holds ([[Anime Fight Cinematography]]).
  - *Transition:* paint-on-glass suggests a **painted texture wipe** (a ScreenGui ImageLabel sequence) for awakening or mantra transitions.

## S06 Mob Psycho 100 S1 ep 12: the finale against Claw

- **Who:** **Yutaka Nakamura** animated Ishiguro's breakdown and fight with Sho; **Yuki Igarashi** animated Ishiguro's attack on Reigen (the smoke gives him away); **Takuji Miyamoto** likely animated Reigen dispelling the clones; ADs **Yoshimichi Kameda** and **Kanako Yoshida**; director Yuzuru Tachikawa chose many unusual angles **[Blog]**.
- **Known for:** snappy movement with playful distortion, smoke as an animator's signature, and theatrical angles.
- **Steal for R6:**
  - *Animation:* a **distorted anticipation** frame: over-squash the wind-up (torso pitched hard, arm far behind) for 1-2 drawings, then release.
  - *VFX:* **smoke that carries the motion**: smoke puffs spawned along the punch path and pushed in the punch direction, not a static cloud. Forge Mesh VFX with velocity in `End` offset, or particles with `Speed` and directional `EmissionDirection`.
  - *Camera:* **extreme high or low angles** for taunts and stance switches, never during neutral.

## S07 My Hero Academia ep 23 (S2 #10): Deku vs Todoroki

- **Who:** Sakugabooru clips from the episode name **Yutaka Nakamura** (a clip tagged ice, fire, debris, impact frames and Yutapon cubes), **Yuki Hayashi**, **Masaya Sekizaki**, **Yuuta Kiso** (a rotation shot), **Shunichi Ishimoto**, Yoshino Matsumoto and Aiko Sonobe, with **Yoshihiko Umakoshi** as AD on several and **Takashi Hashimoto** as effects AD on one **[Booru]**. Sakuga Blog notes the fight got a higher priority than nearby fights and used an immense amount of resources **[Blog]**.
- **Known for:** ice walls against blasts against fire, cube debris, rotation around the clash.
- **Steal for R6:**
  - *Animation:* **recoil on both fighters** at the clash, the attacker's arm bouncing back 2-3 frames, not just the victim flinching.
  - *VFX:* a **two-element collision**: ice shards (Forge rock `Ring` with ice material) meeting a white shockwave ring, with a hot core where they meet ([[Element Themes]], [[Shockwaves and Rings]]).
  - *Camera:* a **three-cut fake orbit** around the clash point, each cut rotated 20-30° ([[Anime Fight Cinematography]]).

## S08 Jujutsu Kaisen S1 ep 7: Gojo vs Jogo and Unlimited Void

- **Who:** directed by **Sunghoo Park** (series director), storyboarded by **Takahiro Shikama** **[Credits]**. Sakugabooru clips name Sunghoo Park on all seven tagged clips, plus Eiji Komatsu and Takayuki Sano **[Booru]**. Park said Domain Expansion scenes were the hardest part to create **[Interview]**.
- **Known for:** fire effects, rotation shots, black-and-white frames, and the domain reveal.
- **Steal for R6:**
  - *Animation:* the **untouchable walk**: a slow, relaxed walk cycle at a much slower playback (`AdjustSpeed(0.6)`) while attacks fail around the caster. Calm against chaos sells power.
  - *VFX:* the domain as an **environment swap**: hide the swap behind a 1-1.5 s white or black flood, then a different skybox, lighting and ColorCorrection preset for the domain owner and victim ([[Ultimate VFX Escalation]], [[TSB Awakenings and JJS Domains Shot Breakdown]]).
  - *Camera:* a **slow orbit** around a still caster (one full 360° over 3-4 s) during the reveal.

## S09 Jujutsu Kaisen S1 ep 20: Yuji and Todo vs Hanami

- **Who:** directed by **Masataka Akai**, storyboarded by **Fuminori Kizaki** **[Credits]**. Sakugabooru clips name Akai, Sunghoo Park, Eiji Komatsu, Norimoto Tokura, Takuji Miyamoto, Hironori Tanaka, Takashi Hashimoto and others; tags include smears and impact frames **[Booru]**.
- **Known for:** Yuji's Black Flash and Todo's Boogie Woogie (a clap that swaps positions).
- **Steal for R6:**
  - *Animation:* a **perfect-timing crit** with its own unique pose. If the player presses inside a tiny window, play a different, more extreme contact pose and a longer hit-stop.
  - *VFX:* **inverted impact frame plus black lightning**: ColorCorrection with negative Contrast for 1-2 frames, red TintColor, and black Beams crackling around the fist ([[Impact Frames and Screen Effects]]).
  - *Camera:* on a swap or teleport, **hard cut** on the clap SFX instead of tweening. The cut is the teleport. Pair with a clap sound as the audio tell for fairness.

## S10 Jujutsu Kaisen S2 ep 4: Gojo vs Toji (Hidden Inventory)

- **Who:** episode directed by **Arifumi Imai** **[Credits]**; series director **Shota Goshozono**, whose storyboards tie the arc's visual motifs together **[Blog]**. Sakugabooru clips from eps 3-4 name Hayato Kurosaki, Yoshihide Ideue, Takahito Katayama, Fei Hung, Taiwei Lu, Seina Sato and Arifumi Imai; smears appear on most of them **[Booru]**.
- **Known for:** a close-quarters weapon fight with a chain weapon, heavy smearing and grounded weight.
- **Steal for R6:**
  - *Animation:* for chain or flail weapons, give the weapon its **own follow-through** that lags the arm by 2-4 frames. On R6, animate the weapon's Motor6D separately ([[Weapon Rigging on R6]], [[Weapon Swing Arcs]]).
  - *VFX:* **smear arcs on the weapon**, a crescent mesh or Beam swept along the tip path for 2-3 frames ([[Slash and Arc VFX]]).
  - *Camera:* tight, **handheld-feel framing** in close quarters: low-amplitude noise shake (trauma 0.1-0.2) held for the whole exchange ([[Camera Shake]]).

## S11 Jujutsu Kaisen S2 ep 17: Sukuna vs Mahoraga

- **Who:** directed by **Itsuki Tsuchigami, Hakuyu Go and Harumi Yamazaki** **[Credits]**. Sakugabooru clips name **Hakuyu Go** most often (10 of 37), then Hayato Kurosaki, Vincent Chansard, Sota Shigetsugu, Takumi Sunakohara, Kai Ikarashi, Kazuto Arai, Hironori Tanaka and Kaito Tomioka **[Booru]**. Key animator Weilin Zhang shared storyboard panels, one showing Sukuna teaching Mahoraga to feint. Several animators said publicly the TV version fell short of their plans; the Blu-ray restored and extended the fight **[Blog/press]**.
- **Known for:** city-scale destruction, animated backgrounds (tagged background_animation on almost half the clips), debris and smoke, a fire-arrow finale.
- **Steal for R6:**
  - *Animation:* a **feint as a story beat**: start the heavy wind-up, cancel into a different strike. Make the cancel readable with a distinct feint pose ([[Feint and Mix-up Design Across Games]]).
  - *VFX:* **building-scale destruction** only inside the cinematic, client-side, then restored ([[Wall Breaks and Map Damage VFX]], [[Map Restoration and Destruction Budgets]]).
  - *Camera:* wide shots where the **background itself moves** (collapsing parts, sliding debris) while fighters are small in frame.
  - *Production lesson:* the rushed TV cut shows what happens when scope exceeds time. Ship fewer ultimates, finished.

## S12 Demon Slayer ep 19: Tanjiro vs Rui, Hinokami Kagura

- **Who:** **Toshiyuki Shirai** directed, storyboarded and drew all the layouts himself. **Masayuki Kunihiro**'s exaggerated poses with strong anticipation and follow-through, and **Mitsuru Obunai**'s forceful timing, carry ufotable's fights; **Akira Matsushima** supervised character animation; **Yuichi Terao** handled CGI and compositing **[Blog]**. Sakugabooru clips name Shirai, Kunihiro, Nozomu Abe, Shun Yamaoka and others, with cgi and 3d_background tags **[Booru]**.
- **Known for:** Hokusai-inspired water attacks mixing hand-drawn animation with digital effects; 2D characters in rotating 3D spaces; the episode reads clearly even in busy shots **[Blog]**.
- **Steal for R6:**
  - *Animation:* a **dance-like flow**: the end pose of each strike is the start pose of the next, so a 3-hit special reads as one gesture ([[M1 Combo Chains]]).
  - *VFX:* a **stylised element ribbon**: a Beam or mesh ribbon with a flat colour body, a hard dark outline and curled "wave crest" flipbook cards at the tip ([[Scrolling Textures for Beams and Meshes]]).
  - *Camera:* a **3D rotation around the swordsman** (90-180° over 0.5-0.8 s) during a multi-hit form, then a hard cut to the final slash.

## S13 Chainsaw Man ep 12: Denji and Aki vs Katana Man

- **Who:** Sakugabooru clips from eps 8 and 12 name Kouki Fujimoto, Takuya Niinuma, Shouichi, Tatsuya Yoshihara, Benjamin Faure, Kaito Tomioka and others **[Booru]**. Director Ryu Nakayama aimed for "animating live action": Hollywood-like choreography, no stylised comic shortcuts, 2D and CG blended so some "CG" shots were actually 2D **[Blog]**.
- **Known for:** grounded, film-like action; in ep 2, Power's hammer smash is slowed and given physical resistance for impact **[Blog]**. The realism split audiences.
- **Steal for R6:**
  - *Animation:* **slow the contact** for resistance: on a heavy hit, play the 3-4 frames after contact at `AdjustSpeed(0.3)` before full speed, instead of freezing ([[Hit-Stop and Impact Frames]]).
  - *VFX:* directional **blood or spark sprays** that follow the weapon's exit direction, not radial bursts.
  - *Camera:* film-style coverage: over-the-shoulder and medium shots, fewer speed lines. Good for a grounded weapon game; too flat for an ultimate in an anime-PvP game.

## Common mistakes

- Treating every Sakugabooru name as a credit. Tags mark clips; "presumed" ones are guesses.
- Copying the rubbery deformation of S02 on the attacker. Deform the victim, briefly.
- Using S08's domain swap on a mid-tier move. It is the top of the ladder.
- Freezing the game for slowed contact (S13) on the server. It is client presentation only ([[Slow Motion and Time Effects]]).
- Black Flash style inverted frames on every crit. Gate it on a skill check so it stays special.

## Checklist

- [ ] One scene per move, one beat per scene.
- [ ] Each steal names a tool: a Styl key setting, a Forge effect type, or a camera key.
- [ ] Deformation, slowed contact and inverted frames only on hit-confirmed beats.
- [ ] Destruction is client-side and restored.
- [ ] Audio tells exist for teleports and swaps.

## Related

[[Anime Fight Scene Library]] · [[Anime Fight Scene Library - Films and Studio Styles]] · [[Sakuga Techniques Glossary for Game Animators]] · [[Stealing from Anime - Technique to Roblox Map]] · [[Anime Fight Cinematography]] · [[Combat Animation MOC]]

## Sources

- Sakugabooru clip tags (queried 2026-11-05): https://www.sakugabooru.com/post?tags=naruto_%282002%29 ; https://www.sakugabooru.com/post?tags=naruto_shippuuden ; https://www.sakugabooru.com/post?tags=one-punch_man ; https://www.sakugabooru.com/post?tags=my_hero_academia ; https://www.sakugabooru.com/post?tags=jujutsu_kaisen ; https://www.sakugabooru.com/post?tags=jujutsu_kaisen_season_2 ; https://www.sakugabooru.com/post?tags=kimetsu_no_yaiba ; https://www.sakugabooru.com/post?tags=chainsaw_man
- Sakugabooru wiki: yutaka_nakamura (aliases) https://www.sakugabooru.com/wiki/show?title=yutaka_nakamura ; hakuyu_go https://www.sakugabooru.com/wiki/show?title=hakuyu_go
- Slashfilm, Shippuden ep 167: https://www.slashfilm.com/948641/the-naruto-fight-that-changed-animation-history
- Wave Motion Cannon, Chengxi Huang interview: https://wavemotioncannon.com/2017/08/08/interview-with-naruto-animator-chengxi-huang-part-22/
- ANN review, Shippuden 476-477: https://www.animenewsnetwork.com/review/naruto-shippuden/episodes-476-477/.107067
- Wikipedia: OPM S1 https://en.wikipedia.org/wiki/One-Punch_Man_season_1 ; JJK S1 https://en.wikipedia.org/wiki/Jujutsu_Kaisen_season_1 ; JJK S2 https://en.wikipedia.org/wiki/Jujutsu_Kaisen_season_2
- ANN, Yutaka Nakamura credits: https://www.animenewsnetwork.com/encyclopedia/people.php?id=3474
- ANN interview, Sunghoo Park: https://www.animenewsnetwork.com/interview/2021-02-12/jujutsu-kaisen-director-sung-hoo-park/.167356
- Sakuga Blog: Mob ep 5 https://blog.sakugabooru.com/2016/08/08/mob-psycho-100-episode-5/ ; Mob ep 12 https://blog.sakugabooru.com/2016/09/27/mob-psycho-100-episode-12/ ; Mob II notes 3 https://blog.sakugabooru.com/2019/01/26/mob-psycho-100-ii-production-notes-3/ ; MHA 21-22 https://blog.sakugabooru.com/2017/05/31/my-hero-academia-episodes-21-and-22-season-2-episodes-8-and-9/ ; JJK S2 notes https://blog.sakugabooru.com/2023/10/24/creators-rebelling-against-the-odds-jujutsu-kaisen-season-2-production-notes-1-13/ ; Demon Slayer https://blog.sakugabooru.com/2019/08/15/kimetsu-no-yaiba-the-power-of-ufotables-harmony/ ; CSM https://blog.sakugabooru.com/2022/10/31/the-two-chainsaw-mans-csm-production-notes-01-03/
- Sukuna vs Mahoraga press: https://www.sportskeeda.com/anime/jujutsu-kaisen-season-2-s-storyboard-reveals-sukuna-corrupted-mahoraga ; https://www.animeexplained.com/news/jjk-animator-clarifies-on-sukuna-vs-mahoraga-fight-being-only-30-complete/

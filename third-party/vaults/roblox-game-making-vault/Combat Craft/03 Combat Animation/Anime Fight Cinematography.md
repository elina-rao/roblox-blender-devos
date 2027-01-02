---
tags: [combat-animation, cinematography, anime, shot-composition, cut-in, speed-lines, holds, impact-frames, ultimates, r6]
source_confidence: medium (anime techniques from sakuga and production breakdowns and a manga tutorial; Roblox translations are rule of thumb)
updated: 2026-11-05
---
# Anime Fight Cinematography

> [!tldr]
> - Anime fights sell power with **camera and timing**, not drawing count: low angles for menace, quick angle changes for speed, **long holds** before and on the big hit, **cuts on action**, and a wide after the climax.
> - The anime toolbox maps onto Roblox: **holds** = stepped keys and hit-stop; **smears** = smear meshes or 1-frame stretched poses; **speed lines** = ScreenGui lines to a vanishing point; **impact frames** = ColorCorrection inversion plus silhouettes; **cut-ins** = ScreenGui banners; **camera shake on power-up** = trauma shake; **colour burn** = TintColor pulses.
> - Composition rules for ultimate shots: strike **toward the lens**, put the victim **half out of frame** on the hit, keep the subject in the centre 60% for phones and tablets, and frame on thirds for holds.
> - Rhythm is the master rule: fast-fast-HOLD, impact-pause-bigger impact. Contrast in timing, brightness, saturation and scale.

Labels: **[Breakdown]** sakuga/production analysis · **[Rule of thumb]** Roblox translation.

## 1. Techniques and their Roblox equivalents

| Anime technique | What it does | Roblox equivalent |
|---|---|---|
| **Low-angle close-up** | Makes a character imposing; Broly's rage reads from the eyes and the low angle **[Breakdown]** | HERO shot: eye at waist height looking up, FOV 40-50 |
| **Camera tilting with the head** | Monstrous, out-of-control feel **[Breakdown]** | Roll (dutch) keyed with the head turn, 3-7° |
| **Quick angle changes, then long holds** | Fast cuts read as speed; held angles let the audience read the action and build anticipation **[Breakdown]** | 0.15-0.3 s shots in the build, 0.6-1.0 s holds before the release |
| **Long hold on the punch** | A Broly punch holds about 38 frames for drama **[Breakdown]** | Climax hold 0.5-1.5 s inside a cinematic only; hit-stop plus camera-time slow-mo |
| **Smears** | Fast motion in one drawing | Smear mesh or stretched trail on the release frame ([[Anime Holds and Limited Animation on R6]]) |
| **Animated on ones for knockback** | Wide spacing, a new drawing every frame = violent speed **[Breakdown]** | Linear keys, wide spacing on the victim's launch; no easing |
| **Breaking joints** | Exaggerated dynamic poses **[Breakdown]** | Over-rotate R6 limbs past natural limits for 1-3 frames on extremes |
| **Character half out of frame on the hit** | The frame "cannot contain" the impact **[Breakdown]** | CLIMAX shot framed so the victim exits the frame edge during slow-mo |
| **Colour burn filter on big impacts** | Warm contrast spike **[Breakdown]** | `ColorCorrection` TintColor orange/red, Contrast +0.3 for 2-4 frames |
| **Impact frames, back to back** | Up to six high-contrast frames before an eruption **[Breakdown]** | Inversion / mono ColorCorrection plus silhouette Highlights ([[Impact Frames and Screen Effects]]) |
| **Impact, pause, bigger impact, longer pause** | Keeps attention without overwhelming **[Breakdown]** | Beat sheet spacing in [[Ultimate Move Staging]] |
| **Three close cuts that fake an orbit** | Demon Slayer's neck slice: three cuts at similar angles read as the camera rotating **[Breakdown]** | Three 0.1-0.15 s hard cuts, each rotated 20-30° around the subject |
| **Horizontal calm frame** | A strong horizontal line gives the eye a rest before the next burst **[Breakdown]** | A wide, level shot (no roll) between the build and the climax |
| **Saturated subject, desaturated world** | Colour contrast **[Breakdown]** | World desaturated with ColorCorrection, VFX and character Highlights in full colour |
| **Depth of field by the imaginary lens** | Compositing respects the camera's focal length **[Breakdown]** | `DepthOfFieldEffect` with FocusDistance on the subject during close shots |
| **Speed lines** | Thick-to-thin, grouped in threes or fours, longest at the edges, radiating from a vanishing point **[Manga tutorial]** | ScreenGui line pool anchored at the subject's screen point ([[Ultimate VFX Escalation]]) |
| **Cut-in (portrait panel)** | Announces the special; a manga panel inside the frame | Diagonal ScreenGui banner, 0.6-1.2 s |
| **Animated light on a held pose** | Sells power without new drawings (Nakamura) | Moving PointLight and Highlight colour swaps during a hold |

## 2. Composition for Roblox shots

- **Strike toward the lens.** Twist the RootJoint so the fist or blade comes at the camera during the hold; a strike across the frame reads weaker.
- **Rule of thirds for holds**: subject on a third line, looking into the open two thirds.
- **Victim placement on the climax**: the victim at the frame edge, flying out of it during slow-mo.
- **Safe framing**: keep subjects within the centre 60% horizontally so 4:3 tablets and tall phones still see them (LihFolk).
- **Readable silhouettes**: R6 is blocky; choose angles where limbs separate from the torso (three-quarter, not front-on). See [[Posing and Silhouette on R6]].
- **Lens choice**: FOV 35-50 for heroes and holds (flatter, more "anime still"), 70-90 for action and aftermath (more speed and space).
- **Axis rule (180° line)**: keep the attacker on one side of the screen across cuts, except a deliberate reverse smash cut on the climax.

## 3. Applying it to an R6 ultimate (worked outline)

1. **Setup** (normal camera): grab connects, 1-frame white flash.
2. **Black card** 0.3 s, kanji or name card 0.6 s (glyph cut-in).
3. **HERO**: low angle, FOV 45, stepped coil pose held 0.6 s, slow push, aura specks converging.
4. **Three fast cuts** around the victim (0.12 s each) as the attacker blurs in with smears.
5. **Calm wide** 0.25 s, level horizon, world darkened.
6. **Release**: strike toward the lens, radial speed lines, colour burn.
7. **Impact frames**: 3 frames, inversion then mono.
8. **Hold + slow-mo**: 0.4 s, victim half out of frame, FOV kick out.
9. **Aftermath wide** 0.6 s, crane up; return blend.

## Common mistakes

- Constant camera motion with no holds: nothing reads.
- Front-on R6 shots where arms vanish against the torso.
- Crossing the 180° line by accident between cuts (attacker flips sides).
- Every shot at FOV 70: no difference between hero and action shots.
- Holds outside the cinematic (in neutral), extending gameplay time.
- Six impact frames on every ult; reserve back-to-back frames for the top one.

## Checklist

- [ ] Each shot has a purpose (menace, speed, read, payoff).
- [ ] Holds placed before and on the climax; fast cuts in the build.
- [ ] Strike toward the lens; victim exits the frame on the hit.
- [ ] Subjects in the centre 60%; 180° line respected.
- [ ] At least one calm wide before the climax and one after.

## Related

[[Ultimate Move Staging]] · [[Cinematic Camera for Ultimates]] · [[Ultimate Animation Workflow]] · [[Anime Holds and Limited Animation on R6]] · [[Posing and Silhouette on R6]] · [[Anticipation Contact Follow-through]] · [[Impact Frames and Screen Effects]] · [[Ultimate VFX Escalation]] · [[Combat Animation MOC]]

## Sources

- "Yuya Takahashi: Animation Breakdown - Vegeta VS Broly" (ForgottenRelics): https://www.youtube.com/watch?v=Gjvb0mP2fSE
- "The Secret Behind Demon Slayer's Animation! | VISUALS BREAKDOWN" (Damon Billiot): https://www.youtube.com/watch?v=lEkLJX0q6gs
- Draw like a Sir, "3 Manga/Comic Effects EVERYONE needs to know": https://www.youtube.com/watch?v=1eH9VRHbeqE
- Sakuga breakdown, Yutaka Nakamura's impact frames (via [[Impact Frames and Screen Effects]]): https://www.youtube.com/watch?v=xDBH0ehRqQs
- LihFolk Vault V2: "Cameras and Cutscenes" (centre-60% framing for phone aspect ratios)

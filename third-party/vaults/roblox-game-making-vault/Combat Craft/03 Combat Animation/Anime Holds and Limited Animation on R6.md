---
tags: [combat-animation, anime, stepped-keys, holds, limited-animation, style, r6]
source_confidence: medium (technique documented for Arc System Works; R6 adaptation is community practice and rule of thumb)
updated: 2026-11-04
---
# Anime Holds and Limited Animation on R6

> [!tldr]
> - Anime's look comes from **limited animation**: strong drawings held on screen, then snapped to the next, rather than constant smooth interpolation.
> - Arc System Works (Guilty Gear Xrd, DBFZ) recreated this in 3D by treating every key as a **drawing**: **stepped or held keys**, chosen hold lengths, deliberate imperfections, and 2D-style effects (New Frame Plus, summarising Junya Motomura's GDC 2015 talk).
> - On R6 you can get much of this: use **Constant easing** (stepped) for cinematic beats, hold key poses for **4 to 20 f**, and let VFX (speed lines, smears, impact frames) cover the snaps.
> - Use it **selectively**. Keep M1s and defensive moves smooth and responsive; reserve stepped holds for abilities, crits and ultimates. That is the JJS / TSB look: snappy normals, cinematic specials.

## What limited animation is

- TV anime animates with as few drawings as possible, holds single drawings and only redraws parts (mouth, hair) when needed.
- ArcSys replicated this by blocking the computer's in-betweening: poses pop from one to the next, each held for a chosen number of frames.
- DBFZ holds even longer than Guilty Gear, with lower motion fidelity, to match the Dragon Ball source. The register is a style choice.
- Smears differ by show: DBFZ leans on speed lines, Guilty Gear on stretched solid shapes.

## Translating to R6 (rule of thumb)

| Technique | How on R6 | Where to use |
|---|---|---|
| Stepped keys ("on twos or threes") | Constant easing between key poses, one pose every 2 to 3 frames at 60 fps | Ability wind-ups, transformations, taunts |
| Long hold on a power pose | Duplicate a key 6 to 20 f later with tiny drift (or constant) | Coil before a crit, post-hit pose after a finisher |
| Snap with smear | 1 frame between extremes plus a smear mesh or speed lines | Ultimate strikes |
| Partial animation | Hold the body, animate only the head or the off-arm (or a cape or hair accessory) | Charge loops, stare-downs |
| Impact frame | 1 to 3 frame inverted or high-contrast screen flash plus a held pose | Finisher contact (see [[Anime Impact VFX Anatomy]]) |
| Camera-facing pose | Twist the RootJoint so the strike points toward the camera for its hold | Cinematic ability hits |

Moon Animator and the Roblox editor both offer a Constant easing style for stepped interpolation. Check the exact name in your tool's ease menu.

## Mixing smooth and stepped

- Smooth (interpolated) for anything the player controls frame-to-frame: M1s, blocks, dashes, locomotion.
- Stepped for anything cinematic where the player has already committed: ultimate sequences, hit-confirmed finishers, transformations.
- Transition points: go from smooth to stepped at the **commit** (the hit confirm), and back to smooth at the **release** (control returns).
- Watch **frame rate**: stepped keys authored for 60 fps still look stepped on 144 Hz clients, which is good. Smooth curves can show one-frame pops at high refresh rates (LihFolk), so stepped is more consistent across devices.

## Common mistakes

- Stepped M1s. The game feels laggy and choppy rather than stylish.
- Holds with zero motion on everything (no VFX, no camera, no secondary), so it reads as a freeze or lag.
- Mixing smear languages (speed lines on one character, solid smears on another) without intent.
- Holds that extend gameplay time unintentionally. Cinematic holds should happen while the opponent is already locked (hit-confirmed).

## Checklist

- [ ] Style register chosen (how long holds are, which smear language)
- [ ] Stepped/held keys only on committed, cinematic moves
- [ ] Every hold has something alive: VFX, camera, or a secondary part
- [ ] Impact frames are 1 to 3 frames, high contrast
- [ ] Smooth gameplay moves remain smooth

## Related
[[Combat Animation MOC]] · [[Heavy and Critical Attacks]] · [[Anime Impact VFX Anatomy]] · [[Hit-Stop and Impact Frames]] · [[Posing and Silhouette on R6]] · [[Styl Animator MOC]]

## Sources
- New Frame Plus, "The Animation of Guilty Gear Xrd & Dragon Ball FighterZ" (limited animation, stepped keys, holds, smear styles; based on Junya C. Motomura's GDC 2015 talk): https://www.youtube.com/watch?v=kZsboyfs-L4
- GDC Vault, Junya C. Motomura, "Guilty Gear Xrd's Art Style: The X Factor Between 2D and 3D" (GDC 2015): https://www.gdcvault.com/play/1022031/GuiltyGearXrd-s-Art-Style-The
- Motomura's GDC 2015 handout (PDF): https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf
- CG Wire, smear frames: https://blog.cg-wire.com/smear-frames/
- "All Battlegrounds Impact Frames" compilation (reference viewing): https://www.youtube.com/watch?v=LZuSLM6LumU
- LihFolk Vault V2: "Timing Spacing and Frame Charts" (high-refresh pops)

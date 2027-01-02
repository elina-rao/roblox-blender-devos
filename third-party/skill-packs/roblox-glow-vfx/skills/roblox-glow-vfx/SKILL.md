---
name: roblox-glow-vfx
description: Make glowing Roblox VFX (sword-slash crescents and hit bursts) from original flipbook textures, one effect at a time. Asks the user to pick the effect, element and feel first, shows a preview for approval, then wires it into ParticleEmitters. Use whenever the user asks for a Roblox effect such as a slash, swing trail, punch impact or skill hit, or says an effect looks dull, flat, blocky or cheap.
---

# Roblox glow VFX

Reply in the user's language.

## Rule 1: ask before making, every time

Each time this skill is used, and for every new effect, ask with a choice box (AskUserQuestion;
a numbered list if there is no such tool). Make nothing until the user has answered.

Ask 2-4 questions, 2-4 options each, recommended option first:

- Which effect: slash crescent / hit burst / (name other concrete variants of what they asked)
- Element: fire / wind / water / lightning, or their own colours
- Feel: small and quick / big and heavy / anime exaggerated
- Use: basic attack, combo finisher, skill (sets size and how many layers)

## Rule 2: one effect, one preview, one approval

Never batch. Make one effect, look at it yourself, show the preview beside the chat (artifact
page with the GIF if there is such a tool, else send the file), ask "approve / change something",
and start the next only after approval.

## Rule 3: no lazy geometry

Never build an effect out of plain primitives: no neon Part spheres, cylinders, cubes or wedges,
no flat uniform rings, no solid discs, no stock default particle. Those look cheap.

Every effect needs:

- a custom texture that is light only, with a broken, uneven shape (streaks, fibres, shards)
- a tapered silhouette that is thick in one place and pointed at the ends
- a colour ramp: deep tail, vivid middle, white-hot core
- at least two timing layers: the main shape, then sparks that outlive it
- change over time: appears fast, breaks apart as it fades, never just scales and fades

## Making an effect

Needs Python with `numpy`, `scipy`, `pillow`, and Roblox Studio.

1. `python <skill>/scripts/vfx.py <slash|impact> <fire|wind|water|lightning> <outdir>`
2. Open the preview GIF (left: dark background, right: daylight) and judge it against rule 3.
3. To change the look, copy the script into the work folder and edit `PAL`, `slash()` or `impact()`.
   A new kind of effect is a new function that returns 16 frames of light.
4. After approval, upload `_sheet.png` and `_spark.png` to Roblox. Uploading publishes to the
   user's account: ask first.
5. Put the two asset ids in the `.lua` file, add it as a ModuleScript, and call it from the client:
   `require(mod)(rootPart.CFrame * CFrame.new(0, 0, -3), 4)`.
   For a slash, the CFrame's look direction is the normal of the slash plane; rotate it to match the swing.
6. Check in play mode with the game camera, on a bright and a dark background.

## Mistakes to avoid

| Problem | Fix |
|---|---|
| Looks muddy or dark | remove dark tones from the texture; alpha is brightness, `LightEmission = 1` |
| Washes out to white in daylight | keep the normal-blend colour layer under the additive one |
| Hard edge at the frame border | fade alpha to zero before the edge of each frame |
| Slash looks like a thin line | it is seen edge-on; rotate the CFrame toward the camera |

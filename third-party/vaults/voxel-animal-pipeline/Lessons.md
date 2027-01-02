---
tags: [lessons]
stage: root
summary: General lessons that change how the next animal is built, one heading per lesson.
updated: 2026-12-01
---
# Lessons

> [!tldr]
> Short, general lessons from real builds, each with a trust tag. One `###` heading per lesson so `_tools/find.py` finds it. Specific errors and their fixes go to [[Symptoms]] instead.

### Grade blind right after the first delivery [Measured]
Self-scores of 9 met blind medians of 5–7. Start the three raters as soon as a builder reports, and base the fix brief on what the raters agree on.

### Two targeted fix rounds, then stop [Measured]
Two rounds with concrete fixes moved scores most; later rounds moved them little, and one model got worse every round. After two rounds ask the user: accept, or rebuild.

### Give builders numbers, not adjectives [Measured]
A walk with a short stride and a still head scored 5.3. Fix briefs with numbers ("stride 0.7 × hip height, bob 2 % twice per cycle, hold the pose 1.2 s"), added to the brief while the others were still building, lifted the next first rounds. See [[Clip review lessons]].

### Test tool fixes on copies of real rigs [Measured]
Synthetic test rigs with plain box legs hid a bug that only real legs (wider at the thigh than at the sole) showed. Re-run the gate on copies of finished animals before trusting a fix.

### The first approved sheet is the style reference for the rest [Measured]
With the template, a style lineup and the first approved sheet attached, the other sheets of a biome came right on the first try.

### Edit an image instead of drawing it again [Measured]
Attach the sheet and ask to "change ONLY the ears to …, keep everything else": the rest of the sheet survives.

### Templates and a one-command gate save the most time [Measured]
Clip templates, `ARCHETYPES.md` and `finish.py` cut an animal from about 64 to about 46 minutes. The 30-minute target is not reached yet: the fix rounds take the rest.

### Write the brief once as a file [Measured]
One shared `BRIEF_animal.md` plus a two-line dispatch per builder keeps every builder on the same rules and saves context.

### Check the usage before starting parallel builders [Measured]
A usage limit stopped seven parallel agents at once. They resumed from their files, but the window was gone: see [[000 Start Here#Pro mode|Pro mode]].

### Upload and install one animal while the next one builds [Rule of thumb]
Builders only touch their own `assets/animals/<Id>/`; the main session can upload and install finished animals in the meantime, one upload at a time (one writer to the ledger).

### Measure before you change a number [Rule of thumb]
"It feels slow" or "the colour is off" first gets a measurement (a script, a snapshot in Studio), then one change, then the same measurement again.

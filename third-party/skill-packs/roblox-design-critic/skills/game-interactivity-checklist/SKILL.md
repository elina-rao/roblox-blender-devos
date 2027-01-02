---
name: game-interactivity-checklist
description: Use on every game feature a player can tap, talk to, walk up to, gift, craft with or show off (NPCs, prompts, props, shops, plots, pets, social, story scenes), and by critics scoring those features. A 12-point check that it answers back with motion, sound and character on phone and PC.
license: MIT
---
# Game interactivity checklist

Everything a player can touch should be interactive. Visual and interactive quality comes first. The project's rules, locks and approved refs win over this file.

## Read first
- The project's motion bible: for example, feedback within 0.1 s, 0 s input block, no screen shake, a reduced-motion rule.
- The approved refs for dialogue and interact prompts.
- The story rules, cast and voice locks (who speaks, which characters only make sounds).
- The interactivity gap research, if any.

## Example limits (replace with your project's locks)
- Talk content plays on the Talk prompt only. No walk-by NPC barks.
- Extra NPC lines must fit the story rules. Some creature characters may only make sounds, with subtitles.
- Keep the locked launch look and season.
- Captures use the project's locked resolution.
- No live AI chat NPCs: pre-written, pre-rendered lines only.
- Never change locked prices, rewards or economy.

## Checklist (every item gets pass / fail / N/A with proof)
1. **Reachable:** the player can tell it can be used (prompt in the approved look, shows the right key/tap for PC, gamepad and phone, 48 px tap target).
2. **Answers within 0.1 s:** press animates the prompt, plus motion on the object, plus a sound. All three land together.
3. **Never blocks:** input blocked for 0 s; the player can walk or tap the next thing while effects finish.
4. **Has a purpose:** every NPC line or reaction gives a hint, request, reaction or in-character joke. No filler lines like "I'm tired".
5. **Varies:** townsfolk lines change with time of day and story progress, so repeat talks are not identical.
6. **Voice where owned:** if a voiced line exists in the voice manifest, it plays, captions show, music ducks, lip sync runs. If no file exists, captions only; never fake a voice id.
7. **Markers:** NPCs with a quest, order or gift ready show a marker and play a ready sound; turning it in plays a complete sound.
8. **Social reacts:** gifts, visits and invites get a visible reaction from the receiver (line, hearts, hop).
9. **Shareable:** big moments (rare find, new collection entry, hatch, concert) read clearly with the HUD quiet, so a capture looks good.
10. **Accessible:** reduced motion fades in place; color is not the only signal; captions readable on phone.
11. **No primitives:** any new prop or marker is smooth, beveled and textured like the approved refs; no blocky shapes or code-drawn boxes.
12. **Proof:** a clip or before/after shots of the interaction in Studio, with the phone layout checked.

## Critic use
Score the feature on these 12 items. Any fail on items 2, 4, 6 or 11 keeps the feature under the high bar (for example 8.5). Cite the clip timestamp for each fail.

## Report lines
End with NOTES-READ, SKILLS-USED (include game-interactivity-checklist), RESEARCH and Gates.

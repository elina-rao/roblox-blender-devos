---
tags: [roblox, animation, combat]
---
# Attack Animation

## Five parts of a swing
1. **Snap back.** Get to the wind-up pose quickly, in about a tenth of a second.
2. **Hold.** Stay there long enough to be read. This is where a slow weapon gets its weight.
3. **Cut.** Under a tenth of a second. Most of the movement happens here.
4. **Land.** Hold the end pose for a few frames. Overshoot slightly.
5. **Settle.** Return without rushing.

Beginners spread the movement evenly. Even spacing looks like swimming.

## What moves first
Hips, then chest, then shoulder, then hand, then weapon. Each starts just after the one before. The head stays on the target. If only the arm moves, it looks weak at any speed.

## Make weapons different
| Weapon | Hold | Path | Feel |
|---|---|---|---|
| Dagger | almost none | short, close to the body | quick, twitchy |
| Sword | short | wide, clean arc | balanced |
| Spear | short | straight line | pushes from the back foot |
| Axe | medium | big diagonal | drags the body round |
| Hammer | long | overhead | body falls with it |
| Fists | almost none | straight or hooked | shoulders do the work |

If two weapons would look the same as a black shape, change one.

## Matching an animation to the game's timing
If the clip's hit is at 0.2 s and the game's hit is at 0.35 s, don't slow the whole clip evenly. Stretch the **hold**, then keep the cut fast.

Every timer that plays a clip should check the outcome first. See the parry note in [[06 Combat Feel]].

## Trails
- Turn the trail on only for the cut.
- Two or three thin streaks look sharper than one fat ribbon.
- Let the trail reach a bit past the tip.
- A trail that's on during the wind-up makes the swing look slow.

## Combos
- The end of swing one should be close to the start of swing two.
- Alternate sides.
- The last hit has a longer wind-up, a longer recovery, and does something different.

## Checking your work
- Look from the front, the side **and above**. A flat slash looks wrong from the front even when it's right.
- Look at it at the real game distance.
- Step through still frames of the wind-up, the hit and the landing. Each should read as a picture.
- Check the blade doesn't pass through the body or floor.
- For a loop, the first and last frames must match.
- Don't judge smoothness from a Studio recording. Capturing lowers the frame rate.

Next: [[12 Blender to Roblox]] · [[15 Visual Effects]]

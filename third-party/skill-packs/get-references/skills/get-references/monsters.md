# Monsters, creatures and other centrepieces

A sculpting method for monsters and centrepieces. Use it whenever a model must look sculpted instead of "goofy" or "AI-generated".

1. **Name what is wrong and what stays.** Goofy usually means simple shapes with a face stuck on. List the parts the user likes and leave those alone.
2. **Search per feature, not only the whole creature.** For an invented creature there is no exact version to pin down (SKILL.md step 2), so search each part that carries the look: the whole body, the eye, the mouth, the surface. Combine them in one original design.
3. **Turn each reference into a rule you can build**, and write it in notes.md. "Looks scary" is not a rule; these are:
   - Mouth corners turn down. A smile curve reads as friendly.
   - The eye sits deep under a heavy brow, with skin folds running round the socket.
   - A few big fangs cross the lips, with short uneven teeth behind them, then gums, tongue and a dark throat.
   - Horns grow out of swollen skin. Nothing is just plugged in.
   - Cracks are recessed, taper and fork. They never lie on top like tape.
   - Ethereal comes from contrast: dark body, few glowing spots (eye, cracks, horn tips).
4. **Sculpt big to small as one body:** mass, then brow, cheeks and muzzle melted into it, then socket and mouth cut out, then folds, drips and blisters. Keep fine detail away from the lips and eye so the face stays readable. In code this is a distance field with smooth blends (`smin`/`smax`).
5. **Plan movement before detailing.** Jaw, lids, brows and eye are separate parts, each with its origin at its hinge. Model the jaw open, then check it closed.
6. **Paint by shape:** dark in the hollows, bright on the edges, a colour gradient over the whole body. Bake colour and normals from the dense sculpt onto a low mesh (game engines cap triangles per mesh; check yours).
7. **Render every pose** (asleep, awake, side, close-up). One good pose hides a bad one: here awake passed while asleep still looked goofy.
8. **Blind review (SKILL.md step 7), fix, render again.** Give the reviewer the user's own complaint and ask what still looks goofy. Then judge it in the game's own light and from the player's distance, because the preview lies about colour.

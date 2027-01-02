---
tags: [roblox, playbook]
---
# Debug Playbook

Goal: one bug you can repeat, one fix with a reason, and proof that it worked.

1. Read the exact error and the nearest script. Write what should happen and what does happen.
2. Repeat it in Studio with as few players as possible. Use two clients if anything is shared between players.
3. Find who owns the state. Checks and rewards belong on the server. Display, sound and camera belong on the client.
4. Make the smallest fix, then run the same steps again.
5. Check respawning, double triggers and touch controls. List what you could not test.

If your files and the open place differ, stop and sort that out first. Otherwise you fix code that isn't running.

Related: [[Bug Report Template]] · [[19 Pitfalls and Fixes]] · [[18 Testing in Studio]]

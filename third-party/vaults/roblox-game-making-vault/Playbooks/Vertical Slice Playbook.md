---
tags: [roblox, playbook]
---
# Vertical Slice Playbook

Use this for any new gameplay feature. It gets one thing working from start to finish before you widen it.

1. Pick **one path**: player action, then server outcome, then what the player sees.
2. Read the real code first, not only your notes. Write down which script owns the state.
3. Write 3 to 5 checks that prove it works, and one check that nothing old broke.
4. Make the smallest change that completes the path. Leave unrelated tidying for later.
5. Test in Studio by playing it, then with two clients, then after dying and rejoining.
6. Write a short handoff and save a version.

**Example:** a player touches a coin. The server checks distance and that the coin still exists, then adds the reward. That player sees a quick pop and the counter move. Nobody is paid twice.

Related: [[Task Brief]] · [[Session Handoff Template]] · [[04 Server Authority and Remotes]]

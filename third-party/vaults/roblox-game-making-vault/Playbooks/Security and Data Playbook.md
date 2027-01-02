---
tags: [roblox, playbook]
---
# Security and Data Playbook

Use this for remotes, money, purchases, progress, inventory and damage.

- The server checks ownership, cooldown, distance, type, range, state and how often the player is asking.
- Never accept a reward amount or a hit result from the client as true.
- For saved data, plan for retries, request limits, the same player in two servers, failures and shutdown.
- A purchase must be granted from the receipt, and granting it twice must be impossible.
- Read the whole relevant page of the Roblox docs before shipping anything about money or policy.
- Test the failures too: a save that errors, a player who leaves halfway, two clicks at once.

Related: [[04 Server Authority and Remotes]] · [[05 Saving Player Data]] · [[21 Safety and Rights]]

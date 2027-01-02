---
tags: [roblox, safety]
---
# Safety and Rights

## Free models can carry backdoors
A backdoor lets a stranger run code in your game. Leaked or "uncopylocked" copies of popular games are the worst for it.

Before using any model:
1. Put it in an **empty** place first.
2. Search it for `Script`, `LocalScript` and `ModuleScript`. A tree needs none.
3. Look for these inside scripts:
   - `require(` followed by a long number
   - `getfenv`, `loadstring`, or text that has been scrambled
   - a line pushed far to the right with hundreds of spaces
   - `HttpService` in something that shouldn't use the internet
4. Look in strange places, such as inside welds or deep in folders.
5. Delete every script you don't need. "No scripts" in a description is not proof.

Do the same for plugins. Never install a cracked one.

## Whose is it?
- **Names, characters, logos and maps** from other games, films and shows belong to someone. Being "inspired by" a feeling is fine. Copying the name, the look and the moves is a takedown waiting to happen.
- **Ripped models** are not free because someone uploaded them.
- **Music** needs a licence.
- **Free doesn't always mean do anything.** Read whether you can sell it, change it and share it, and whether you must give credit.
- Keep a list as you go: what it is, who made it, where from, the licence. It's a few seconds now or a miserable day later.

## Permissions on Roblox
Meshes, images, sounds and animations can be limited to certain owners. Animations are restricted by default, and the game needs permission to use them ([asset privacy](https://create.roblox.com/docs/projects/assets/privacy)). If the game belongs to a group, upload to the group.

## Selling things
Read the current rules before adding purchases. In particular, when players can pay for a **random** result, including with currency bought with Robux:
- show every possible result and its chance as a percentage, adding up to exactly 100
- update the shown chances when a luck boost is active
- use `PolicyService` to find players who aren't allowed random paid items, and give them another way
- declare it in the content questionnaire

[Paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items)

Don't push people with fake countdowns, or hide what something costs. Many of your players are children.

## Protect your own account and game
- Turn on two-step verification.
- Give each helper only the access they need.
- Keep API keys and webhook addresses out of scripts that players can read, and out of anything you share.
- If you hand your game to someone else, product ids, admin lists, webhooks and place ids must all be replaced with theirs.

## Players' safety
- Filter all text that other players can see.
- Don't ask for real names, ages, schools or other accounts.
- Be honest in the content questionnaire about violence, blood and fear.
- Give people a way to turn down flashing and shaking.

Next: [[22 Release Checklist]]

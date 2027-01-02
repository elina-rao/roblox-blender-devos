---
tags: [roblox, playbook]
---
# Studio Release Gate

Go through this before you call a feature finished. If you could not check something, write **not tested**. Never write passed.

- [ ] The right place is open and it holds the latest version of the code
- [ ] The normal path was played by hand
- [ ] Two clients were tested for anything shared
- [ ] The server checks every remote this feature uses
- [ ] Dying, rejoining and cleanup were tested
- [ ] Touch controls are readable and clear of the screen edges
- [ ] Errors and warnings were read, and what is left is written down
- [ ] Performance was checked if this added effects, loops or lots of parts
- [ ] The changed files are listed

For a whole game, use [[22 Release Checklist]].

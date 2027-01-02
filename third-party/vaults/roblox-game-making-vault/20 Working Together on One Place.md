---
tags: [roblox, workflow]
---
# Working Together on One Place

For friends, a team, or several AI helpers working on the same game.

## The danger
Two people open the same place file, both save, and the second save erases the first person's work. Nobody sees an error.

## Rules that work
1. **One person writes the main file at a time.** Say "my turn", save, say "done".
2. **Build in your own test copy.** Bring in only your change.
3. **Back up before every save**, with a name that says what comes next: `game_before_boats`.
4. **Check nobody saved in between.** Compare the file's date, or better, a checksum.
5. **List what you changed**: which scripts, which parts of the map, which keys.
6. **Never copy a whole test file over the main one.** It carries test tools and old versions of other people's work.
7. **Close old windows.** An old window saved later undoes everything since.

Team Create removes some of this pain, since everyone edits one live place. You still need to agree who owns which script. Rojo with Git removes more of it for code.

## Agree the joints between systems
Before two people build parts that meet, write down the names: tags, attributes, remotes, who sets them, who reads them. One short message saves a day.

## A shared note
Keep one page with:
- keys already used
- colours that mean something
- who owns each system
- things that must not be touched, and why

## Working with an AI helper
AI is quick at code, tables, tests and first versions. It is weak at knowing whether something is fun or sounds right.

- Ask for one small change at a time.
- Give it pictures of what you want and of what you have.
- Ask what it tested and what it didn't.
- Ask it to back up first and to work on a copy.
- Its knowledge of Roblox may be old. Ask it to check the current docs.
- Look at the result in the game yourself. "It compiles" isn't "it works".
- If you undo something, say what was wrong with it: shape, colour, speed or feel.

## Asking for changes well
"Make it better" gets a guess. These get results:
- "The swing feels late. I click and the sword waits."
- "I can't tell the enemy is about to hit me."
- "Like this picture, but keep our colours."

Next: [[21 Safety and Rights]]

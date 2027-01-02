---
name: game-research-before-build
description: Use before any new batch of game build tasks, system, monetization, store-page or look decision. Check existing work, tear down comparable games, cite platform rules, gather player voice, score through a genre lens, and validate against your own capture.
license: MIT
---
# Game research before build

Use before any new batch of build tasks, new system, new game, monetization, store page, trailer/marketing or look decision for a Roblox game. Two example genres:
- A cozy farm/market sim.
- A phone-first physics party game (for example, carrying water without spilling).

Past failures: building started before any research; a plan came out thin because the writer never read the research; research said the water was invisible, but the first fix still looked like a blue ball. This skill builds on the Standard tier guide in [`deep-research-before-task`](https://github.com/arcade-kitten/no-fake-done), if installed, and adds the game parts.

## 1. Check what exists first (no repeats)
Read the project's plan docs, design doc, monetization and policy doc, launch and metrics doc, open questions (LOCKED sections win), prior research summaries, and the project notes. List what's already known in 3-5 bullets.
Research only the gaps. LOCKED decisions get re-opened only if new evidence is strong, and then as a question to the owner.

## 2. Comp teardown (a handful of live comparable games; real case studies count as a trusted source type)
| Game | Players now (date) | Likes % | Visits | Session / D1 if public | What they do we don't | Link |
|---|---|---|---|---|---|---|
- Pick comps in the same genre: cozy farm/garden/market sims, or carry/physics/party/obby-carry games.
- Numbers come from the game page or a cited tracker with a date. Unknown = "not public", never invented.
- Pull 2-3 screenshots or clip frames per top comp for the look question.

## 3. Platform rules from primary sources
Roblox Creator Hub docs, policy pages and DevForum staff posts on what this decision touches: paid random items and odds disclosure, PolicyService, ads, page video/trailer rules, age/ID rules, Share Links, Experience Guidelines, monetization limits. Example: one research round found a trailer plan broke Roblox page-video rules. Cite the page and date.

## 4. Real-player voice
A few links from DevForum, r/roblox / r/robloxgamedev, YouTube devlogs and comments, TikTok trend notes. Label each vendor/dev or player. Note what players hate (pay-to-win, clutter, grind) as much as what they love.

## 5. Genre lens
- **Cozy sim:** score the plan or build with the `roblox-cozy-game-research` rubric: loop, fair monetization, UI/juice, red flags, each 0-10, overall = the LOWEST. Cite a source for every must-fix. Locked prices and starter offers never change without the owner.
- **Physics party:** is the core verb readable in 1 second on a phone (portrait, about 1/3 of the screen for the carried object)? Is failure funny, not frustrating (grace window, "SAVED!" moment)? Is the feel readable without UI (wobble, lip, arrow)? Does a 0-6 minute session have a reason to replay? Does it work for co-op AND versus? Is the theme kept distinct from the owner's other games? Score each 0-10, overall = the lowest.

## 6. Visual validation (before anything is "locked")
Any claim about how something should LOOK or FEEL gets checked against a real capture from your own build (phone shape, the tested capture method), side by side with a comp frame. Math or a spec alone is not proof. Still unchecked = mark "unverified on your screen".

## 7. Output (save next to the project's research; paste the top in chat; same chat/file split as [`deep-research-before-task`](https://github.com/arcade-kitten/no-fake-done), if installed, and end with one clear next step; a question only for a real decision)
```
<Game> research - <topic> - <date> - 14 sources (5 primary, 6 player, 3 negative)
Takeaways: 1-8, each "-> note #" and "Use in <game>: <task/step>" (or "skip")
Comps table (section 2)
Decisions: | Question | Options | Star pick | Why | Source |
Genre lens scores (section 5) + top 3 blockers
Still unknown: <what, why it couldn't be reached, who could answer>
Task changes: <new/edited build tasks, with what changes>
```
Every note ends with a "Use in <game>" line pointing at a real build step, or is marked skip. Decisions the owner must make go on a question card (recommended option, max 6), with comp images for look questions, one look question at a time.

## 8. Gate
No build task in that area starts until the research note exists and its decisions are picked or defaulted. Briefs ([`agent-brief-builder`](https://github.com/arcade-kitten/agent-crew-safety), if installed) list the research note under Read first.

## Self-check
- [ ] Existing plan, notes and research were read; only the gaps were researched.
- [ ] A handful of comps with dated numbers and links, or "not public".
- [ ] Primary Roblox policy pages cited for anything about money, ads, video or age.
- [ ] A few player-voice links, labeled.
- [ ] Genre lens scored with sources.
- [ ] Look/feel claims checked against your own capture, or marked unverified.
- [ ] Takeaways have "Use in" lines; decisions table has star picks; Still-unknown list is present.
- [ ] Standard source guide met (about 10 real sources with a good mix).

# roblox-design-critic

Agent skills that review and plan Roblox games like a strict design critic: loops, fair monetization, phone-first UI and real in-game proof.

## What it does

Markdown playbooks for AI agents working on Roblox games. They include a research-backed cozy game rubric, a research-before-build process with comparable games and platform rules, a 12-point interactivity checklist, a monetization safety check and a HUD build check with phone sizes and real in-game captures.

Who it's for: Roblox developers and small studios using Claude Code, Codex, Cursor or similar agents for design, UI and review work.

## Before and after

You share a Roblox Studio clip of the phone layout and ask, “Can you make harvesting feel better?”

Here's one finding from the 12 checks in [`game-interactivity-checklist`](skills/game-interactivity-checklist/SKILL.md).

| Review | Agent's answer |
|---|---|
| **Before** | “Add sparkles and a louder pop when you pick a carrot.” |
| **After** | “At 0:03 you tap Harvest, but the carrot stays still for 0.4 seconds. **Fail (item 2).** Animate the button, lift the carrot and play the pop together within 0.1 seconds of the tap. Let players keep walking as the carrot pops out.” |

## Install

One line, works across agents:

```bash
npx skills add arcade-kitten/roblox-design-critic
```

Or copy the folders by hand:

- **Claude Code:** copy the folders in `skills/` into `.claude/skills/` in your project (or `~/.claude/skills/` for all projects). You can also package them as a plugin.
- **Codex:** copy the folders in `skills/` into `.agents/skills/` in your project (or `~/.agents/skills/`).
- **Cursor:** copy the folders in `skills/` into `.cursor/skills/` or `.agents/skills/` in your project.

Each skill is a folder with a `SKILL.md` in the [Agent Skills](https://agentskills.io/specification) format, so the same files work in any agent that reads it.

## Skills

| Skill | What it does |
|---|---|
| [`roblox-cozy-game-research`](skills/roblox-cozy-game-research/SKILL.md) | Rubric for cozy farm and sim games: loop, fair monetization, UI and juice, red flags. Includes references.md and research-notes.md. |
| [`game-research-before-build`](skills/game-research-before-build/SKILL.md) | Comparable games, platform rules, player voice, genre lens, and checks against your own capture. |
| [`game-interactivity-checklist`](skills/game-interactivity-checklist/SKILL.md) | 12-point check that anything a player can touch answers back with motion, sound and character. |
| [`monetization-safe`](skills/monetization-safe/SKILL.md) | Robux products without dark patterns, odds shown, PolicyService fallbacks. |
| [`hud-ui-build`](skills/hud-ui-build/SKILL.md) | One screen per mockup, desktop and phone layouts, 48 px taps, real in-game shot proof. |

## Contributing

Outside contributions are welcome, including small ones like fixing wording, adding an example, or adapting a step to another tool.

1. Open an issue first if the change is bigger than a typo, so we can agree on it.
2. Fork the repo and make a branch.
3. Keep each skill in its own folder with a `SKILL.md`. The frontmatter `name` must be lowercase with hyphens and match the folder name, and `description` must say when to use it.
4. Keep personal details out: no real names, emails, file paths, account names or secrets. Use generic placeholders.
5. Keep the technique concrete: steps, checks and proof, not vague advice.
6. Open a pull request that says what changed and why. Screenshots or example outputs help.

See [CONTRIBUTING.md](CONTRIBUTING.md) for details and [ISSUES-TO-OPEN.md](ISSUES-TO-OPEN.md) for good first issues.

Good additions: a retention-loop planning skill, an economy balance review, a store-page and thumbnail review.

## License

[MIT](LICENSE)

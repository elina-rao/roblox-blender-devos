---
tags: [roblox, ai]
---
# AI Assistant Prompts

Prompts to paste into an AI coding assistant. Replace the last line with one specific task.

## Build one feature
> Act as the lead Roblox developer on this project. I am the creative director. Read the project's own rules and the most recent handoff, then inspect the real Luau code before changing anything. Build one complete vertical slice rather than a long plan. The server checks rewards and damage, and the client shows feedback. Test what you can and never claim a Studio test you did not run. Finish with the files changed, what was tested, what was not, and one next task.
>
> TASK:

## Review a change
> Review this change as a sceptical Roblox engineer. Read the diff, the related scripts and the acceptance checks only. Look first at remote checks on the server, cleanup on respawn, behaviour with several players, touch controls and performance. Give each problem with its file, line and severity, then the smallest fix. Do not mark anything as passed that you could not run.

## End a session
> Write a handoff with only what changed since the last one: the exact files, what was actually tested, unfinished problems and one next action. Name at most three files to read next time. If nothing was tested in Studio, say so.

## Habits that help
- Give it one task at a time, with how you will judge it.
- Point it at three files, not the whole project.
- Ask what it did **not** test.
- Read every script before it goes in your game. You are the one publishing it.

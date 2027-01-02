---
name: roblox-cozy-game-research
description: Use when designing, reviewing, or critiquing a cozy Roblox farm or simulator game's loop, monetization, UI, or polish.
license: MIT
---
# Roblox cozy game research

Research-backed checklists for a cozy Roblox farm or sim: low-stress sessions, clear loops, fair shops, mobile-first UI, and juice. Sources (34 YouTube devlogs/talks/breakdowns plus official Roblox Creator Hub docs) are kept in `references.md` and `research-notes.md` next to this file when copied into a project. Never invent retention, CCU, or revenue numbers. If you use a number, name the video or official doc it came from.

## How to use as a strict critic

1. Walk a first session, a return session, the shop, and one social moment (visit, trade, or co-op).
2. Score each checklist below 0–10 with the rubric. Do not average away a collapse in one category.
3. Cite a source for every must-fix. If the evidence is only a commentary video, say so.
4. Report: four scores, overall (the **lowest** of the four, not the mean), the top three blockers, and what already meets the bar.

### Rubric (per checklist)

| Score | Meaning |
| --- | --- |
| 9–10 | Every item passes. Feels like a top-tier cozy / sim. |
| 7–8 | Solid. One or two gaps. No red flags. |
| 5–6 | Playable, but the loop, fairness, or feel leaks players. |
| 3–4 | Several failed checks, or one severe red flag. |
| 0–2 | Broken loop, predatory shop, or unusable UI. |

A beautiful game with a predatory shop is a 3, not a 7.

## Loop check

- The loop has all three official parts: minute-to-minute action, a repeated core verb (plant, harvest, tend, trade), and a progression engine that makes the next cycle feel like growth.
- A new player can complete one full, joyful loop in the first few minutes, ideally under five, without a lecture.
- Onboarding teaches only essentials (what to do and why), then gets out of the way.
- Teaching is visual and just-in-time: world trails, highlights, contextual prompts. Timed hints appear only when someone is stuck.
- Early progression is fast enough to feel, slow enough not to empty the content. Short, mid, and long-term goals are visible before the FTUE ends.
- The FTUE ends on a moment of joy and a reason to come back tomorrow, not a dead prompt.
- Return sessions are meaningfully different (new growth, weather, visitors, goals), not the same dry click.
- If the fantasy includes pets, they are raised and lived with, not only hatched as power stats.
- Offline or idle progress, if any, rewards coming back without punishing absence with decay.
- Social play is possible in the first session (help, share, visit, trade, or chat). Players are not isolated "until later."
- The loop is not jammed by a scarce resource, an unexplained verb, or a hard gate.
- Session length matches real play: a short visit can complete something; a long visit stays low-stress, not a chore treadmill.
- Performance on low-end mobile is part of retention: stable frame rate, short join time, no crash in the first session.
- D1 problems are treated as FTUE/loop/performance problems. D7 as progression. D30 as endgame, social, and update cadence.

## Monetization fairness check

- Paying is optional. A non-payer can complete the core loop, progress, and feel proud.
- Passes are one-time lasting perks. Developer products are consumables. Do not sell a consumable as a required pass.
- Prefer expression (looks, pets as companions, celebration) and convenience over enhancement that wins the game.
- Soft currency has earnable sources and real sinks. Hard currency is never the only path to a core verb.
- The shop is easy to find, clearly explained, and inviting to browse. Players know what an item does before they buy.
- Starter offers, if any, are honest value, not a fake countdown.
- No fake urgency: no always-on "sale," no restarting timers, no false "last chance" or "out of stock."
- No appointment gates that stop the fun, and no pay-to-skip wait as the main monetization. Official guidance: Roblox players downvote this pattern.
- Copy is calm and kid-safe. No "GET IT NOW" / "ACT NOW" pressure. Use "View item" / "See price."
- If anything is a paid random roll (eggs, wheels, chests bought with Robux or Robux-bought currency): numerical odds that sum to 100% are shown first, and `PolicyService` restricts players who cannot have paid random or paid trading.
- Season or event tracks have a real free track, not a hollow one.
- Rewarded ads are optional, skippable as a choice, and actually worth finishing. If players bail mid-ad, the reward or frequency is wrong.
- Membership or Premium is never a login paywall and never a tactical advantage.
- Live-ops has a predictable cadence players can trust. Official pages call weekly ideal and monthly a minimum; they also describe smaller 2–4 week updates and bigger 2–3 month ones. A hype peak with a content drought is a failure mode.
- Economy changes (prices, payouts, Robux sinks) are called out for human sign-off. Do not invent program names or payout rates; current engagement rewards live under Creator Rewards in official docs.

## UI / juice check

- UI is mobile-first and one scalable system, not a PC layout shrunk down, and not several device-specific UIs to maintain.
- Primary actions sit in the thumb zone (lower corners / easy reach). Hit targets are large enough for a finger.
- Scale plus offset keeps type and buttons legible on a small phone and a large desktop.
- HUD is quiet. The world carries as much information as the chrome (plots, prompts, billboards, trails).
- First-session teaching is visual. Assume many players are not fluent in the UI language; do not dump paragraphs.
- Every meaningful input gets immediate feedback: motion, sound, and a little exaggeration (tween, squash/stretch, particles, camera, audio).
- Juice is cozy, not violent: harvests, sales, pets, and UI confirms should feel alive, not like a shooter.
- Success, purchases, and milestones are celebrated. Dry instant state changes fail this check.
- Errors are obvious and recoverable. The player always knows what to do next.
- Shops, inventories, and world UI share one visual language and can be entered and left without breaking flow.
- Sound supports feel (readable, warm, bass on confirms) and can be lived with in a long session.
- The game still feels good if you strip the metasystems and only do the core verb.

## Red flags

Stop and fail the relevant category if any of these are true:

- The first five minutes are a tutorial, a loading wall, or a shop, not a complete joyful loop.
- The core verb is gated on Robux, a membership modal, or a skippable timer.
- Fake urgency, always-on sales, or high-pressure copy aimed at kids.
- Paid random without odds or without `PolicyService`.
- Pay-to-win enhancement (speed, damage, exclusive best crops/pets) that non-payers cannot reasonably match.
- A prettier clone of another game's loop with no new fantasy.
- v1 tries to ship every system at once (combat, clans, seasons, gacha, housing) before one loop sings.
- PC-only UI, tiny buttons, or text-heavy onboarding on a phone.
- No reason to return tomorrow, or return is punished (decay, lost work) rather than welcomed.
- Update promises with no cadence, or a launch spike followed by silence.
- Weak thumbnail / title / first-screen read that hides the fantasy.
- Crashes, long joins, or unplayable frame rate on low-end mobile.
- Invented stats, guessed payout rules, or "Premium payouts" language that ignores the current Creator Rewards docs.

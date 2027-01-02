---
tags: [breakdown, mobile, gamepad, controls, tsb, jjs, deepwoken, blox-fruits, roblox]
source_confidence: low
updated: 2026-11-05
---
# Mobile Controls in TSB JJS Deepwoken and Blox Fruits

> [!tldr]
> - Only **Deepwoken's console layout** is well documented (wiki Settings page): every core combat verb is on the shoulders plus B, mantras are on the D-pad, and there are trigger and stick deadzone settings. The wiki has **no mobile section**.
> - **TSB and JJS** on touch, per guides: a joystick on the left, combat buttons (M1, block, dash, jump) on the right, skills on a tappable hotbar, and dash direction from the stick. JJS adds a **lock (shift-lock) icon** and an **Auto Run** setting. Guides disagree on several bindings.
> - **Blox Fruits** on touch: an Attack button plus skill buttons. Guides call mobile fine for grinding but weaker for PvP aiming. Controller maps conflict between sources.
> - Footage could not be checked: YouTube blocked downloads ("confirm you're not a bot") for every video tried. Everything below is **guide-sourced or wiki-sourced**; verify in game before copying.
> - Pattern across all four: few buttons on touch, the stick sets dash direction, and a lock toggle replaces shift-lock. None of the sources describe soft-aim systems, so that remains our opportunity ([[Mobile Targeting and Soft Lock-on]]).

## Side-by-side (labels per cell)

| Verb | TSB | JJS | Deepwoken | Blox Fruits |
|---|---|---|---|---|
| PC M1 | Left click (store description) | Left click (guides) | M1 (wiki) | Left click (guides) |
| PC block | F (store description) | F (one guide), right click (another) | F, tap = parry (wiki) | n/a (no block focus) |
| PC dash | Q; Q + A/D side; S + Q back (store description, tutorial) | Q (guides) | Q dodge (wiki) | Flash step / Soru (guides) |
| PC skills | 1–4 | 1–4 (guides) | Hotbar 1–0, -, = (wiki) | Z, X, C, V, F (guides) |
| PC ult / awakening | G | G awakening, R special (guide) | n/a | n/a |
| PC run | Double-tap W | W W sprint (guide) | Alt (wiki) | n/a |
| Console M1 | Not found | B / Circle (one guide; unverified) | RB / R1 (wiki) | RT / R2 (one guide; others conflict) |
| Console block | Not found | Not found | LB / L1 (wiki) | n/a |
| Console dash | Not found | Not found | B / Circle (wiki) | Not found |
| Console skills | Not found | LB / LT / RT / RB (one guide) | D-pad, LT + D-pad / face (wiki) | X, Y, B, LB (one guide; conflicting) |
| Touch layout | Block, jump, attack and dash buttons with a joystick (guide) | Joystick left, actions right, hotbar tap, lock icon on the left (guides) | No wiki section | Attack + Skill 1–5 buttons (guide) |
| Touch dash direction | Stick + dash (inferred from PC Q + direction; one Heroes Battlegrounds guide says stick + dash) | "Swipe to dash" (one guide) | n/a | n/a |
| Touch helpers | Not found | Auto Run setting recommended; shift-lock with auto-skill helps aim (guides) | n/a | n/a |
| Rebinding | Not found | A "How to change controls" video exists (not watched) | PC: two binds per verb; console mostly unbound extras (wiki) | "No custom keybinds" claim (unverified) |

## Per game

### The Strongest Battlegrounds
- PC verbs (from [[The Strongest Battlegrounds Combat Breakdown]]): left click punch, Q dash (direction-sensitive), F block, G ultimate, double-tap W run, Q while ragdolled for evasive.
- Touch: guides describe a small fixed cluster for Block, Jump, Attack and Dash, plus the moveset hotbar. Side dash on touch comes from camera or stick direction plus Dash. Many side-dash tutorial videos exist; mobile-specific ones were found but not watched.
- Design read: TSB's dash tech (side, back, counter dash) depends on direction plus one button, which ports cleanly to touch. That is a big reason the genre works on phones.

### Jujutsu Shenanigans
- PC (TechWiser): LMB melee, 1–4 skills, Q dash (also during stun to escape), F block, R special when the bar is full, W W sprint that avoids obstacles, G awakening.
- Touch (TechWiser, games.gg): joystick, tap to attack, a hotbar for movesets, a lock icon on the left side for shift-lock, dedicated buttons for block, skills, ultimate and jump. One guide says swiping performs a dash.
- Console (one guide, conflicting): skills on all four shoulders, M1 on B / Circle. TechWiser says touch is "similar to console".
- Design read: shoulders for skills and a face button for M1 is the opposite of Deepwoken. It favours skill-spam combo games over camera-aimed M1 duels.

### Deepwoken
- Console layout (wiki): RB attack, LB block/parry, LT feint/cancel/offhand/air counter, RT critical, B dodge, Y vent, A jump, R3 lock-on, D-pad hotbar slots 1–4, LT chords for slots 5–12, D-pad + X for execute and carry.
- Settings: trigger deadzone (default 0.1) and stick deadzone (default 0.2, for drift), console only.
- The wiki Settings page lists PC and console only. Mobile support or layout was not confirmed from any reliable source; search results were spam. Treat it as unknown.
- Bug tracker titles mention controller input issues and a console parry bug (contents behind a login).
- Design read: the best reference for a parry-centric pad layout ([[Gamepad Combat Mapping]]).

### Blox Fruits
- PC: skills on Z / X / C / V with F as an extra slot; M1 on left click ([[Blox Fruits PvP Breakdown]]).
- Touch (one guide with a mobile column): an Attack button plus Skill 1–5 buttons. The same guide recommends keyboard and mouse for PvP and says mobile has aiming limits.
- Console: guides conflict.
- Design read: skill-heavy kits with aimed projectiles suffer most on touch without tap-to-auto-aim.

## What to take

| Take | Leave |
|---|---|
| Stick direction + one Dash button (TSB) | Swipe gestures for core verbs |
| A lock toggle on touch (JJS) plus soft facing on attack | A PC-style hotbar of 10+ skills on touch |
| Shoulder-heavy pad layout for camera aim (Deepwoken) | Leaving advanced verbs unbound on console |
| Auto-run on touch (JJS setting) | Conflicting docs: publish an in-game controls screen per device |
| Deadzone settings (Deepwoken) | Mobile treated as an afterthought, given that most sessions are mobile |

## Common mistakes when copying

- Copying a guide's controller map without checking the game; guides contradict each other.
- Assuming a game "supports mobile" means its combat is designed for touch.
- Copying JJS's face-button M1 into a Deepwoken-style camera-aimed game.

## Checklist

- [ ] Each claim re-checked in game (Studio emulator is not enough) before it informs design.
- [ ] Footage pass with a working YouTube setup: TSB mobile beginner guide, JJS full mobile guide, side-dash tutorials.
- [ ] Our in-game controls screen documents PC, pad and touch.

## Sources

- Deepwoken Wiki: Settings (controls for PC, Xbox, PlayStation; deadzone settings), read via the MediaWiki API 2026-11-05: https://deepwoken.fandom.com/wiki/Settings
- [TechWiser: Jujutsu Shenanigans controls guide](https://techwiser.com/jujutsu-shenanigans-controls-guide/)
- [games.gg: Jujutsu Shenanigans beginner's guide](https://games.gg/roblox/guides/jujutsu-shenanigans-beginners-guide/)
- Search summaries (pages blocked with 403/405): [Pro Game Guides JJS controls](https://progameguides.com/roblox/all-controls-in-jujutsu-shenanigans-roblox/), [Deltia's Gaming TSB controls](https://deltiasgaming.com/?p=398768), [Prima Games TSB controls](https://primagames.com/gaming/all-controls-in-roblox-the-strongest-battlegrounds-listed), [Deltia's Heroes Battlegrounds guide](https://deltiasgaming.com/?p=333720) (stick + dash on mobile), [Mejoress Blox Fruits controls](https://www.mejoress.com/blox-fruits-controls-pc-xbox/)
- [BetaHub: Deepwoken controller input issues](https://app.betahub.io/projects/pr-8346521607/issues/1153), [console parry bug](https://app.betahub.io/projects/pr-8346521607/issues/1294) (titles only)
- Found, not watched (YouTube blocked downloads): [ROBLOX TSB beginner guide (MOBILE)](https://www.youtube.com/watch?v=osYbh2khaoc), [JJS FULL Mobile Guide](https://www.youtube.com/watch?v=PTfhUQWyuVM), [The COMPLETE MOBILE GUIDE to JJS](https://www.youtube.com/watch?v=vpJ4O1haXPA), [Designing Good Mobile Game Controls](https://www.youtube.com/watch?v=YGKpxO6CBhE)
- Vault: [[The Strongest Battlegrounds Combat Breakdown]], [[Jujutsu Shenanigans Combat Breakdown]], [[Deepwoken Combat Breakdown]], [[Blox Fruits PvP Breakdown]]

Related: [[Mobile Combat Button Layout]] · [[Gamepad Combat Mapping]] · [[Reference Game Comparison]] · [[Game Breakdowns MOC]]

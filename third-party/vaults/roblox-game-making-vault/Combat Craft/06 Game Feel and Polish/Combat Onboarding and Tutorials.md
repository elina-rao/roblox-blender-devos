---
tags: [game-feel, onboarding, tutorial, ftue, block, parry, feint, dodge, combos, training-dummy, cross-device, retention, roblox, pvp]
source_confidence: medium-low (principles from the Roblox onboarding docs, LihFolk onboarding notes and fighting-game tutorial coverage; timings are rule of thumb; reference-game onboarding is observed or community-sourced; the step sketch is untested)
updated: 2026-11-05
---
# Combat Onboarding and Tutorials

> [!tldr]
> - **Teach by doing, one verb per step.** Each step is: a verb, a dummy that makes the verb necessary, and a completion signal from the **server** combat pipeline. The objective line is at most 8 words. No page of rules (LihFolk onboarding notes; Roblox onboarding docs).
> - **Order: M1 → block → parry → dodge → feint → a 3-hit combo → a graduation duel.** Every step uses a dummy mode that already exists in [[Training Dummies for Combat Testing]]. Each new dummy forces the next verb: the dummy that attacks back teaches block, the dummy whose blocks hold teaches guard break, the dummy that parries teaches feint.
> - **Make the attack easier, never the defence.** Tutorial dummies swing slower and with louder tells. The **parry window, cooldown and whiff penalty stay the real values** ([[Choosing Parry and Feint Values for Roblox]]). A wider tutorial window teaches a timing that fails in the first real match.
> - **Prompts come from the current device** (`UserInputService.PreferredInput`) and the player's actual binding. Hints appear only after 2 to 3 failures or about 8 s stuck, once per step. The whole tutorial should take under about 3 minutes, and players can skip it at any time.
> - **The stakes on Roblox are early bounce.** The Roblox docs say Discovery counts sessions under about 60 s and between 1 and 3 minutes against you (LihFolk, Roblox docs). GameAnalytics puts the median Roblox D1 at about 10%, and the top 1% at about 22%. The first minute has to contain a hit that lands and feels good.

Labels: **[Docs]** Roblox Creator Hub · **[LihFolk]** LihFolk V2 onboarding notes · **[FG]** fighting-game tutorial coverage · **[Observed]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Principles (what the sources agree on)

| Principle | Where from | What it means for a combat tutorial |
|---|---|---|
| Teach the essentials, get to the fun fast, leave a goal | **[Docs]** Roblox onboarding page | Control within 10 s; the first M1 connects within 20 s; the tutorial ends with a match or a goal, not a menu |
| Teach by doing; one verb, one goal, one pointer | **[LihFolk]** Onboarding and FTUE | Never two new verbs in one step. Never two highlights at once |
| Hints only when stuck, once, then fade | **[LihFolk]**; **[Docs]** suggest A/B testing hint delays | Count failures for each verb. Show the hint after 2 to 3 failures, and remove it once the player has done the verb unaided |
| Invisible tutorials beat announced ones | **[FG]** SF6 World Tour reviews; GDC "Press A to Skip" talk listing | Wrap the steps in a short fight scenario ("the sparring master") instead of a numbered checklist |
| A tutorial can work and still fail to prepare players for real fights | **[FG]** PCGamesN on SF6 World Tour | Finish with a real duel against a mixed-behaviour bot at real speed |
| Segment players; give each segment a route | **[FG]** MK11 GDC 2020 talk (Keschinger): roadmap for different player types | Three entry routes: new to fighting games, knows battlegrounds games, skip |
| Missions grouped by topic and difficulty | **[FG]** Guilty Gear Strive Mission Mode (100+ missions in themed groups: movement, attack, defence, knockdown, meter) | Optional "drills" after the tutorial, one group per mechanic, in the training room |
| Per-character guides plus combo trials that start easy | **[FG]** SF6 character guides and combo trials | A per-kit trial (3 routes per kit) unlocked when the player equips the kit |
| Shorter input = acceptable trade | **[FG]** SF6 Modern controls (one button for specials); the community reports lower damage on the assisted inputs **[Unverified]** | Any assist (auto-facing, hold-to-repeat M1) changes *how*, not *what* ([[Combat Controls Accessibility and Device Fairness]]) |

Sakurai's public videos stress kindness to beginners and the controls as the first hurdle. No source found quotes him on "players don't read". Treat the "learn by playing" label as a shorthand for the principles above, not as a quote **[Unverified]**.

## 2. The tutorial script (about 3 minutes)

Write it as a table before building ([[Move Sheet Template]] style). The times are targets **[Rule of thumb]**.

| # | Time | Verb | Dummy (mode) | Completion signal (server) | Objective text | Hint after failing |
|---|---|---|---|---|---|---|
| 1 | 0–20 s | M1 chain | `Idle` | 1 full chain landed (4 hits) | "{M1} to attack" | Pointer to the dummy; facing assist on |
| 2 | 20–45 s | Block | `Counter` (slow, telegraphed M1s) | 3 hits blocked | "Hold {BLOCK} when it swings" | Slow-motion replay of the tell (0.5×, 1 s) |
| 3 | 45–60 s | Guard break | `Block` | Posture broken once | "Keep hitting its guard" | Posture bar pulses |
| 4 | 60–90 s | Parry | `Counter` with a heavy, long wind-up (≥ 0.6 s) | 2 parries (real window) | "Tap {BLOCK} as it hits" | Audio tell plus a ring that closes at contact time (tutorial only) |
| 5 | 90–110 s | Dodge | Unblockable sweep (red tell) | 2 dodges through the active frames | "{DASH} through red attacks" | Show the red tell twice |
| 6 | 110–135 s | Feint | `Parry` (parries the first M1) | 1 feint baits a parry, then a hit lands | "Cancel with {BLOCK} to bait parries" | Ghost demo of feint → hit timing |
| 7 | 135–160 s | Combo | `Idle`, then `BlockAfterFirst` | Route M1×3 → skill → ender lands as a true combo (gap checker) | "M1 ×3, then {SKILL1}" | Input display on, plus a route card |
| 8 | 160–200 s | Graduation duel | Bot fighter mixing everything at real speed, slightly lower aggression | Win, or lose with a recap | "Beat the sparring master" | After a loss: a death recap and a "try again" button |

Why this order:
- **Block comes before parry** because parry is "block with timing". Teaching block first gives a safe fallback for every later step.
- **Guard break is taught by the player doing it**, before anyone does it to them, so the posture bar means something.
- **Dodge comes before feint.** Dodge is a reaction to a *visible* threat. Feint is a mind game and needs the player to understand why an opponent parries.
- The **combo** step uses the gap checker from [[Training Dummies for Combat Testing]], so the server can say "that wasn't a true combo: the gap was 0.12 s".

## 3. Escalating dummies (difficulty ladder)

| Rung | Dummy behaviour | Attack speed | What it proves |
|---|---|---|---|
| 0 | Stands still | – | The player can attack |
| 1 | Swings on a fixed rhythm (every 2.0 s), loud tell | 1.5× slower wind-up | Can block on rhythm |
| 2 | Swings at random intervals (1.2–2.5 s) | 1.25× slower | Can block on reaction |
| 3 | Real speed, single hits | 1.0× | Can parry at real timing |
| 4 | Mixes: M1 string, heavy, feint, unblockable | 1.0× | Reads, not rhythm |
| 5 | Graduation bot | 1.0×, aggression 0.6 | Can win a fight |

Slow the **attacker's wind-up** with `AnimationTrack:AdjustSpeed` and scale the server's hit time to match. Keep the **defender's** windows real. The tutorial dummies go through the same `tryStartMove` and `applyHit` as everything else ([[One Combat Path for Players and NPCs]]). A tutorial that uses its own damage code teaches a game that doesn't exist.

## 4. Contextual prompts by device

- **Tokens, not literals.** Objectives use `{M1}`, `{BLOCK}`, `{DASH}`, `{SKILL1}`. The client resolves them from `UserInputService.PreferredInput` (`KeyboardAndMouse`, `Touch`, `Gamepad`) and re-renders when that property changes **[Docs via LihFolk]**.
- **Read the real binding.** With the Input Action System, read the action's `InputBinding.KeyCode` so remapped keys show correctly ([[Cross-Device Combat Input Architecture]]). For keyboard labels, use `UserInputService:GetStringForKeyCode`.
- **Touch verbs are different verbs.** On touch, point at the on-screen button itself (a ring around the Block button), not at text. Use "Hold Block" and "Tap Block", not "Press F". Feint folded into Block needs its own touch wording ([[Mobile Combat Button Layout]]).
- **Gamepad:** use button glyph images, not letters (Xbox and PlayStation differ).
- **Placement:** the objective goes top centre, inside `ScreenInsets = CoreUISafeInsets`, never over the thumb zones or the dummy.
- **Reduced Motion** (`GuiService.ReducedMotionEnabled`): no slow-motion replays and no pulsing rings. Use static arrows and text.
- **Every cue in three forms:** a sound, a shape and a word. Players with sound off still see the parry ring ([[Combat Mix and Priority]], section 6).

## 5. Failing forward

| Signal | Response |
|---|---|
| 2 failures on the same step | Hint line (where or how, not a repeat of the objective) |
| 3 failures | Slow-motion demo of the correct timing: a ghost or the dummy at 0.5×, 1–1.5 s, skippable |
| 5 failures | Offer "skip this step" (the step is marked skipped and comes back later as a drill) |
| About 8 s with no attempt | Pointer back to the dummy |
| Success before the hint appears | Don't show that hint again for this verb |

Never fail the whole tutorial. Losing the graduation duel shows a recap ("you were parried three times: try a feint") and restarts the duel instantly.

## 6. Entry routes and skip

- **First join:** one choice card: "New to fighting games" (full tutorial), "I've played battlegrounds games" (steps 4, 6 and 8 only: parry, feint, duel), "Skip". Returning players never see it again.
- **Skip is server-side.** It grants whatever the steps would have given (a starter cosmetic, the title) and logs a skip event ([[First Match and New-Player Protection]]).
- **Drills stay available** in the training room as replayable missions grouped by topic, Strive-style: Defence (block, parry timing, feint reads), Offence (strings, guard break), Movement (dodge, dash cancels), Combos (per-kit trials).
- **Contextual tips after the tutorial:** the first time the player is guard-broken in a real match, show one line about posture, once. The same goes for the first time they are feinted, the first time they are comboed past a hitstun gap, and the first ultimate meter fill.

## 7. How the reference games onboard

| Game | First minutes | Lesson for us | Label |
|---|---|---|---|
| **The Strongest Battlegrounds** | No grind before fun: a new player can land a combo in minute one. Some movement tech is taught by community videos, not by the game. Lower vote ratio (about 84%), linked to frustration with veterans | Fast to fun is right. Don't leave defence to YouTube | **[LihFolk]** case study; **[Observed]** breakdown ([[The Strongest Battlegrounds Combat Breakdown]]) |
| **Jujutsu Shenanigans** | Quick character select; the free first character can win; basic combo is 3 presses and block is 1 button; you see high-skill combos in the first minute (the ceiling is visible) | Short basic grammar plus a visible ceiling | **[LihFolk]** teardown ([[Jujutsu Shenanigans Combat Breakdown]]) |
| **Deepwoken** | Character creator, then a hostile start with little hand-holding. The first fights teach attack, block, parry, dodge and posture by pressure. Permadeath raises the cost of every mistake | Copy the readable tells and the feint rules, not the harsh start. The first death must be readable | **[LihFolk]** teardown; [[Deepwoken Combat Breakdown]] |
| **Grand Piece Online** | A quest that asks for hundreds of perfect blocks | Practice quests work for depth, but they belong *after* onboarding | [[Grand Piece Online Combat Breakdown]] |
| **SF6 / GG Strive / MK11** | Tutorial plus per-character guides, combo trials and themed missions; MK11 built routes for player segments | Separate onboarding (3 minutes) from mastery (drills) | **[FG]** |

## 8. Step data sketch (strict Luau, UNTESTED)

```lua
--!strict
-- ReplicatedStorage/Tutorial/CombatSteps.luau  (UNTESTED sketch)
-- Pure data: the server decides completion; the client only renders text and pointers.
export type Step = {
	id: string,                 -- saved by id, never by index
	verb: string,               -- token key, e.g. "BLOCK"
	text: string,               -- objective with {TOKENS}, 8 words or fewer
	dummyMode: string,          -- a mode from DummyModes
	windupScale: number,        -- >1 slows the DUMMY's attack only
	goal: number,               -- successes needed
	event: string,              -- server pipeline event that counts, e.g. "Parried"
	hint: string,
	hintAfterFails: number,
}

local Steps: { Step } = {
	{ id = "m1", verb = "M1", text = "{M1} to attack", dummyMode = "Idle",
		windupScale = 1, goal = 4, event = "HitLanded", hint = "Face the dummy", hintAfterFails = 3 },
	{ id = "block", verb = "BLOCK", text = "Hold {BLOCK} when it swings", dummyMode = "Counter",
		windupScale = 1.5, goal = 3, event = "Blocked", hint = "Watch its arm pull back", hintAfterFails = 2 },
	{ id = "parry", verb = "BLOCK", text = "Tap {BLOCK} as it hits", dummyMode = "Counter",
		windupScale = 1.25, goal = 2, event = "Parried", hint = "Tap on the flash, not before", hintAfterFails = 2 },
	{ id = "feint", verb = "BLOCK", text = "Cancel with {BLOCK} to bait parries", dummyMode = "Parry",
		windupScale = 1, goal = 1, event = "FeintBaitedParry", hint = "Start an M1, then cancel", hintAfterFails = 2 },
}
table.freeze(Steps)
return Steps
```

The server listens to its own combat events (`Parried`, `Blocked` and so on) for the player's tutorial dummy only. It advances the step, saves the step id and logs `AnalyticsService:LogOnboardingFunnelStepEvent(player, n, id)` (server only, published games only **[Docs via LihFolk]**). The client never sends "step done".

## Common mistakes
- A rules page at spawn ("Welcome! Press F to block, time it to parry…"). Nobody reads it, and it delays the first hit.
- A wider parry window in the tutorial. Players learn a timing that fails in the first real match.
- Teaching parry before block. A failed parry then leaves no fallback.
- Two new verbs in one step ("block and then counter").
- Hard-coded "Press F" on phones and controllers.
- Tutorial dummies with their own damage code, so frame data differs from the real game.
- No final real-speed fight, so the tutorial "passes" players who then lose 0–10.
- A tutorial that can't be skipped or resumed, or that repeats for returning players.
- Steps completed by a client message (exploitable, and analytics become noise).

## Checklist
- [ ] Script table written: verb, dummy, server event, objective (8 words or fewer), hint.
- [ ] First M1 lands within 20 s of control; the whole tutorial takes 3 minutes or less.
- [ ] Order: M1 → block → guard break → parry → dodge → feint → combo → duel.
- [ ] Only dummy wind-ups are slowed; windows, cooldowns and penalties are real.
- [ ] Device tokens resolved from `PreferredInput` and actual bindings; re-rendered when the device changes.
- [ ] Hints after 2 to 3 failures, once; demo after 3; skip offered after 5.
- [ ] Three entry routes and a server-side skip; drills replayable in the training room.
- [ ] Funnel logged on the server for each step id ([[First Match and New-Player Protection]], section 6).

## Sources
- Roblox docs: [Onboarding](https://create.roblox.com/docs/production/game-design/onboarding) (teach essentials, fun fast, goals, A/B testing tutorial variants; no figures given)
- GameAnalytics, [2025 Roblox report](https://www.gameanalytics.com/cn/reports/2025-roblox-report) (median D1 about 10.3%, top 1% about 22.2%; median session about 9.8 min), via search summary
- Fighting-game tutorials: [Game Developer: MK11 tutorial talk](https://gamedeveloper.com/design/video-designing-i-mortal-kombat-11-i-s-empowering-tutorial-mode) and [GDC Vault listing](https://gdcvault.com/play/1026766/Mastering-Kombat-Designing-Mortal-Kombat) · [GDC Vault: This is a Talk About Tutorials, Press "A" to Skip](https://www.gdcvault.com/play/1023845/contactUs) · [GDC Vault: Prime, Teach, Observe](https://www.gdcvault.com/play/1020131/contactUs) · [Shacknews GG Strive review](https://shacknews.com/article/124773/guilty-gear-strive-review-the-exquisite-smell-of-heaven-or-hell) · [NME GG Strive review](https://www.nme.com/reviews/guilty-gear-strive-review-a-well-considered-reboot-looks-to-revitalise-the-series-2963429) · [PCGamesN SF6 review](https://www.pcgamesn.com/street-fighter-6/review) · [GamesRadar SF6 review](https://gamesradar.com/street-fighter-6-review) · [Can I Play That: SF6 Modern controls](https://caniplaythat.com/2022/06/16/street-fighter-6-game-director-says-modern-control-type-is-by-no-means-an-easy-mode/) · [ANU paper: fighting game tutorial guidelines tested against GG Strive](https://openresearch-repository.anu.edu.au/handle/1885/286595)
- Sakurai: [Automaton on his game design channel](https://automaton-media.com/en/news/20220916-15744/) · [GoNintendo: kindness to beginners](https://gonintendo.com/contents/38983-sakurai-talks-about-the-importance-of-taking-it-easy-on-beginner-gamers)
- LihFolk Vault V2: Onboarding and FTUE - Tutorials That Keep Players; Tutorial Step Design Patterns - Teach by Doing; Onboarding Accessibility and Cross-Device Prompts; Onboarding by Genre - The First Five Minutes; Measuring Onboarding - Funnels, Drop-off and A-B Tests; Case Study - The Strongest Battlegrounds; Teardown - Deepwoken; Teardown - Jujutsu Shenanigans

Related: [[Training Dummies for Combat Testing]] · [[First Match and New-Player Protection]] · [[Combat HUD Design]] · [[Game Feel MOC]]

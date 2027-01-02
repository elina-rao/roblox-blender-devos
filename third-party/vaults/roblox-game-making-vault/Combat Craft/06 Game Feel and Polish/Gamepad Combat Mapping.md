---
tags: [game-feel, gamepad, console, xbox, playstation, controls, roblox, pvp]
source_confidence: medium
updated: 2026-11-05
---
# Gamepad Combat Mapping

> [!tldr]
> - In a shoulder-cam PvP game the right thumb is the camera. Put **frequent verbs on the shoulders** (M1, Block, two skills) so players can aim while fighting. Deepwoken's console layout does this: RB attack, LB block/parry, LT feint, RT critical, B dodge (wiki Settings page).
> - **Block on a bumper or a trigger?** A bumper is digital and instant, which is better for parry timing. A trigger feels natural for "hold to guard" but has travel, so it needs a low `PressedThreshold`. Our default is a bumper; offer a "Trigger Block" preset.
> - Roblox's common schema: A confirm/jump, B cancel or dodge, left stick move, right stick camera, triggers for primary actions (Roblox docs). Dash on B fits both the docs and Deepwoken.
> - Choose skills 1–4 by frequency: direct buttons (RT, LT, X, Y) by default. A "selector" scheme (D-pad cycles, one Use button) is too slow for PvP.
> - Show glyphs with `GetImageForKeyCode` (PlayStation players see PlayStation glyphs). Bind B to "close menu" only while a menu is open. Expose trigger and stick deadzones; Deepwoken ships 0.1 and 0.2 defaults.

## Reference: Deepwoken console (wiki Settings page, read 2026-11-05)

| Verb | Xbox | PlayStation |
|---|---|---|
| Basic attack | RB | R1 |
| Block / parry | LB | L1 |
| Feint / cancel, offhand attack, air counter | LT | L2 |
| Critical attack | RT | R2 |
| Dodge | B | Circle |
| Vent | Y | Triangle |
| Jump | A | Cross |
| Crouch | Left stick click | L3 |
| Camera lock / lock-on | Right stick click | R3 |
| Interact | X | Square |
| Hotbar slots 1–4 | D-pad left / up / right / down | same |
| Hotbar slots 5–12 | LT + D-pad, LT + face buttons | L2 + ... |
| Execute / carry | D-pad up + X / D-pad down + X | D-pad + Square |

Console-only settings: **Deadzone (Triggers)**, 0–1, default **0.1**, and **Deadzone (Analog Sticks)**, 0–1, default **0.2**, the latter "largely used to combat stick drift". Most ability-specific actions are unbound by default on console. A BetaHub bug report title mentions multiple controller input issues; its contents were behind a login and not read.

Read: Deepwoken puts its whole read-and-punish loop (attack, parry, feint, critical, dodge) on the four shoulders plus B, and pushes mantras (skills) to the D-pad and LT chords. That suits a game where mantras are slower, deliberate casts. A battlegrounds game where skills are combo links needs them closer to hand.

Other games (guide-sourced, conflicting): one JJS guide lists skills 1–4 on LB / LT / RT / RB (L1 / L2 / R2 / R1) with M1 on B / Circle. Blox Fruits guides disagree with each other. See [[Mobile Controls in TSB JJS Deepwoken and Blox Fruits]].

## Our default preset ("Shoulders")

| Verb | Xbox | PlayStation | Why |
|---|---|---|---|
| M1 (hold repeats) | RB | R1 | Most-pressed verb, no travel, thumb stays on the camera |
| Block / parry; press during own startup = feint | LB | L1 | Digital for parry timing; mirrors Deepwoken |
| Skill 1 | RT | R2 | Combo link, aimable while turning |
| Skill 2 | LT | L2 | Same |
| Skill 3 | X | Square | Thumb leaves the camera briefly; put less aim-critical skills here |
| Skill 4 | Y | Triangle | Same |
| Dash (direction = left stick) | B | Circle | Roblox schema (B = dodge) and Deepwoken |
| Jump | A | Cross | Roblox schema |
| Ultimate | D-pad Up | D-pad Up | Rare and deliberate; can't misfire in a mash |
| Lock-on toggle / flick to retarget | Right stick click | R3 | Deepwoken convention |
| Run toggle (or auto-run) | Left stick click | L3 | Common convention; offer auto-run |
| Emote / taunt | D-pad Down | D-pad Down | Off the combat buttons |
| Menu | Start / Menu | Options | Reserved: never rebindable |

Presets to ship: **Shoulders** (default), **Trigger Block** (Block on LT, Skill 2 on LB), **Face Skills** (skills on X / Y / B / A, dash on RT, jump on LB; for players coming from JJS-style layouts), and **Left-handed** where practical.

### Skill selection schemes compared

| Scheme | How | Speed | Aim while casting | Verdict |
|---|---|---|---|---|
| Direct buttons | Each skill has its own button (preset above) | Fastest | Shoulder skills yes, face skills no | **Default** |
| Modifier layer | Hold a bumper + face button = skill (`InputBinding.PrimaryModifier`) | Fast once learned | No | Good for 6+ skills. Chord behaviour is unverified, so test that the plain binding doesn't also fire |
| D-pad hotbar | D-pad = slots (Deepwoken) | Slow: the left thumb leaves the stick | Yes | Fine for slow casts and utility, poor for combo links |
| Selector | D-pad or bumpers cycle the selected skill, one Use button | Slowest; two inputs per cast | Yes | Avoid for PvP; fine for menus and items |

## Triggers, deadzones and feel

- **Trigger thresholds**: set `PressedThreshold` and `ReleasedThreshold` on trigger bindings, with release below press (hysteresis) so a resting finger doesn't chatter. Defaults are `PressedThreshold` 0.5 and `ReleasedThreshold` 0.2 (docs, checked 2026-11-05) ([[Cross-Device Combat Input Architecture]]).
- **Stick deadzone**: offer a slider. Deepwoken's 0.2 default is a sensible start for drift; LihFolk suggests 0.1–0.15 radial with rescale for vehicles. `InputBinding.Deadzone` exists on IAS bindings (engine dump, NumberRange default 0.1-1, not on the docs page); semantics are unverified.
- **Dash direction** reads the left stick through `Humanoid.MoveDirection`, with a threshold of about 0.2–0.3 so drift doesn't turn a neutral (forward) dash into a side dash.
- **Camera sensitivity**: respect `UserGameSettings.GamepadCameraSensitivity` and Y-invert in any custom camera ([[Combat Camera]]).
- **Rumble**: on contact and parry, victim stronger than attacker ([[Haptics and Rumble]]).

## Menus vs combat on B

B is both "cancel" (UI) and "dash" (combat). Bind "close top panel" at high priority **only while a panel is open**, sinking both press and release, and unbind when the stack empties. Also disable the Combat context while any panel is open (LihFolk field note "Shift-Lock Sprint and Gamepad B for Menus"). Every menu must select something on open (`GuiService.SelectedObject`) and keep selection inside the panel (`SelectionGroup`).

## Glyphs and prompts

- Prompts come from the binding, not from strings: `InputActionLabel` (beta) or `InputAction.PreferredBinding` plus `UserInputService:GetImageForKeyCode(keyCode)`.
- Re-render when `PreferredInput` changes; a PC player may pick up a pad mid-match.
- The tutorial shows the pad glyph next to each verb on the HUD skill slots while `PreferredInput == Gamepad`.

## Common mistakes

- Putting M1 on a face button (X) in a free-camera game, so players can't attack and aim at once.
- Parry on a trigger with a high threshold: the parry fires late by the trigger's travel time.
- B bound globally to close menus, eating dashes in combat.
- Shipping only Xbox glyph art; PlayStation players see the wrong buttons.
- No deadzone setting, so drifting sticks produce side dashes and walk-offs.
- Allowing rebinds onto Start / Menu.

## Checklist

- [ ] M1, Block and two skills on shoulders; dash on B; jump on A.
- [ ] Trigger thresholds tuned with hysteresis; stick and trigger deadzone sliders.
- [ ] Presets: Shoulders, Trigger Block, Face Skills; per-family reset.
- [ ] B closes menus only while one is open; combat disabled in menus.
- [ ] Glyphs from bindings, correct per pad type, live on device switch.
- [ ] Tested with Studio's Controller Emulator and on a real Xbox and PlayStation pad.

## Sources

- Deepwoken Wiki: Settings page (console control tables and deadzone settings), read via the MediaWiki API on 2026-11-05 (the Controls page redirects there): https://deepwoken.fandom.com/wiki/Settings
- [Roblox docs: Gamepad input](https://create.roblox.com/docs/input/gamepad) (common control schema, PreferredInput, Controller Emulator, haptics)
- [Roblox docs: InputBinding](https://create.roblox.com/docs/reference/engine/classes/InputBinding) (thresholds, modifiers, Deadzone)
- [Roblox docs: UserInputService](https://create.roblox.com/docs/reference/engine/classes/UserInputService) (`GetImageForKeyCode`, `GetStringForKeyCode`)
- Search summary of Pro Game Guides "All Controls in Jujutsu Shenanigans" (JJS console skills LB/LT/RT/RB; page itself returned 403; unverified)
- [BetaHub: Multiple Controller Input Issues in Deepwoken](https://app.betahub.io/projects/pr-8346521607/issues/1153) (title only; login wall)
- LihFolk Vault V2: "Gamepad and Console UX", "Controller Support QoL", "Shift-Lock Sprint and Gamepad B for Menus", "Vehicle Controls on Phone and Gamepad - Input Actions for Throttle and Steer" (deadzone 0.1–0.15)
- creator-docs InputAction.yaml (Fire tagged Deprecated: "Use InputBinding:Fire() with a Scriptable binding instead") and InputBinding.yaml (PressedThreshold 0.5, ReleasedThreshold 0.2, ResponseCurve 1), checked 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/InputBinding.yaml
- Engine API dump 0.746 (InputBinding.Deadzone default NumberRange 0.1-1, undocumented): https://github.com/MaximumADHD/Roblox-Client-Tracker/blob/roblox/Mini-API-Dump.json
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Cross-Device Combat Input Architecture]] · [[Mobile Combat Button Layout]] · [[Combat Controls Accessibility and Device Fairness]] · [[Haptics and Rumble]] · [[Combat Camera]] · [[Game Feel MOC]]

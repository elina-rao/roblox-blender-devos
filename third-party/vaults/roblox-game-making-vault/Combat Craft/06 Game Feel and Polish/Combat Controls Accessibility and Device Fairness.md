---
tags: [game-feel, accessibility, remapping, fairness, cross-platform, settings, roblox, pvp]
source_confidence: medium-low
updated: 2026-11-05
---
# Combat Controls Accessibility and Device Fairness

> [!tldr]
> - **Fairness principle**: devices may change *how* an intent is produced, never *what* it can do. The server uses the same windows, reach, cooldowns and cadence for everyone. Assist only changes facing and presentation.
> - **Mechanical parity**: no tech may need more than one thumb plus the stick at once, or a frame-perfect double input. If a PC trick (for example a dash cancel) needs two keys within 50 ms, give it a single-input route or cut it.
> - **Remapping** comes almost free with the Input Action System: edit `InputBinding.KeyCode` at runtime, save `action/binding` names, and reject reserved keys. Touch "remapping" is the layout editor.
> - **Hold vs toggle** for Block, Run and lock-on. **Hold-to-repeat M1**. Sliders for button size and opacity, deadzones, assist strength and vibration. Respect `GuiService.ReducedMotionEnabled`.
> - **Measure, don't guess**: log win rate, hit rate and parry success by input type. Consider input-aware matchmaking for ranked only, and show input icons on the scoreboard.

## Where devices really differ

| Factor | Mouse + keyboard | Gamepad | Touch | Equaliser |
|---|---|---|---|---|
| Camera turn speed and precision | Highest | Medium | Lowest; the thumb also presses buttons | Soft facing on action ([[Mobile Targeting and Soft Lock-on]]) |
| Simultaneous inputs | Many fingers | 2 thumbs + 4 shoulders | 1 right thumb (2 with a claw grip) | Fold Feint into Block; no required chords |
| Mash rate | High | High | Lower, tiring | Hold M1 repeats at the server cadence |
| Timing precision | Digital keys | Digital buttons; triggers have travel | Taps are imprecise, no tactile edge | Same parry window for all; parry on digital buttons; touch press-fired |
| Screen space | Large | TV distance | Thumbs cover parts of the screen | Telegraphs above the thumb zones; readable tells ([[Deepwoken Combat Audio and UI Cues]]) |
| Frame rate and latency | Often high | 30–60 | 30–60, throttles on heat | Server-side windows in seconds; defender-favoured grace ([[Server Validation and Lag Compensation]]) |

Rule of thumb: assist may close *precision* gaps (aim), but never *decision* gaps (when to parry or feint). An assist that parries for you is what Deepwoken's auto-parry cheat configs do ([[Deepwoken Combat Audio and UI Cues]]); it is not an accessibility feature.

## Parity audit for every new move or tech

1. Can it be done with the right thumb plus the left stick only? If not, redesign or add an alternative input.
2. Does it need two inputs within one or two frames? Then widen the window to 0.1 s or more for everyone, or make it one input.
3. Does it depend on a camera flick? Give touch and pad a facing-assisted version, or accept that it is PC-favoured and keep it optional.
4. Is its tell visible on a phone screen with thumbs in place? Check it at 667×375.
5. Does its button exist on touch without adding a new button? If not, what does it share?

## Accessibility settings (combat page)

| Setting | Options | Notes |
|---|---|---|
| Block mode | Hold / Toggle | Toggle: press to guard, press again or attack to drop. Parry still triggers on the first press |
| Run | Hold / Toggle / Auto | Auto: stick past ~90% runs; touch default |
| Lock-on | Off / Toggle / Hold | Hard lock is opt-in ([[Combat Camera]]) |
| M1 | Hold to repeat (on) | Default on for all devices |
| Aim assist | Off / Low / Standard | Pad and touch only |
| Button size and opacity | 0.75–1.5×, 0.3–1 | Touch ([[Mobile Combat Button Layout]]) |
| Left-handed layout | Mirror | Touch; pad preset where possible |
| Deadzones | Sticks, triggers | Pad; Deepwoken defaults 0.2 / 0.1 ([[Gamepad Combat Mapping]]) |
| Vibration | Off / Low / High | [[Haptics and Rumble]] |
| Camera shake and flashes | Slider; reduced when `GuiService.ReducedMotionEnabled` | [[Camera Shake]], [[Screen Effects]] |
| Parry and telegraph cues | Sound + flash + shape | Never colour alone |

### Remapping with the Input Action System (summary)

From LihFolk "Rebinding Controls with the Input Action System":
- Action and binding names are **save keys**; never rename them after launch.
- Disable the Combat context while capturing a key. Cancel with Esc or B, and time out.
- Reserved: Escape, Start/Menu, F9. On conflict within the same context, **offer a swap**.
- Save only changed bindings. The server validates names against an allow-list and real `Enum.KeyCode` names.
- Apply saved bindings **before** enabling the context on spawn.
- Every prompt reads its glyph from the binding (`InputActionLabel` beta, `PreferredBinding`, `GetImageForKeyCode`).

## Fairness in matchmaking and ranked (options, not decisions)

| Option | Pros | Cons |
|---|---|---|
| Open crossplay (default) | Big queues; how Roblox battlegrounds games work | Perceived unfairness both ways |
| Input icon on the scoreboard and kill feed | Transparency, cheap | Can invite blame |
| Input-aware ranked queue (touch vs non-touch pools, opt-out) | Fairer ranked | Splits queues; a device switch mid-session complicates it |
| Per-input analytics review each patch | Finds real gaps | Needs instrumentation |

The server can't see `PreferredInput` (not replicated). Report it from the client for analytics only, and never gate combat outcomes on it.

## Common mistakes

- "Mobile mode" with shorter cooldowns or bigger hitboxes. That's unfair to PC players and invites device-spoofing exploits.
- Techs that only exist on PC (two-key chords, mouse-flick cancels) becoming meta.
- Toggle block that drops the parry on the first press.
- Rebinding that lets players bind Start/Escape, or renames actions in an update and loses saved binds.
- Accessibility settings hidden in a menu that the gamepad can't navigate.
- No per-input data, so balance arguments rest on anecdotes.

## Checklist

- [ ] Same server rules for every device; assist is facing and presentation only.
- [ ] Parity audit passed for each move and tech.
- [ ] Hold/toggle for Block, Run and lock-on; hold-to-repeat M1.
- [ ] IAS rebinding with reserved keys, swap-on-conflict, server-validated save.
- [ ] Size, opacity, deadzone, assist, vibration and motion settings.
- [ ] Per-input analytics (hit rate, parry rate, win rate) reviewed each patch.

## Sources

- LihFolk Vault V2: "Rebinding Controls with the Input Action System", "Aim Assist and Generous Hitboxes" (limit assist in ranked, show input type), "Onboarding Accessibility and Cross-Device Prompts" (ReducedMotionEnabled, PreferredInput, 44 px targets), "Controller Support QoL"
- [Roblox docs: UserInputService](https://create.roblox.com/docs/reference/engine/classes/UserInputService) (`PreferredInput` not replicated)
- [Roblox docs: GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService) (`ReducedMotionEnabled`, `PreferredTextSize`; `IsTenFootInterface` deprecated)
- Deepwoken Wiki: Settings page (deadzone defaults) https://deepwoken.fandom.com/wiki/Settings

Related: [[Cross-Device Combat Input Architecture]] · [[Mobile Combat Button Layout]] · [[Gamepad Combat Mapping]] · [[Mobile Targeting and Soft Lock-on]] · [[Polish Checklist]] · [[Game Feel MOC]]

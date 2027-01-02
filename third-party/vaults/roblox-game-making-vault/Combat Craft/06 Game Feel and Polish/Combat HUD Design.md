---
tags: [game-feel, ui, hud, readability, health-bar, posture, cooldown, accessibility, mobile, roblox, pvp]
source_confidence: medium (Roblox API facts from the docs; layout and sizing rules are rules of thumb; game observations from wikis and earlier breakdowns)
updated: 2026-11-05
---
# Combat HUD Design

> [!tldr]
> - A PvP combat HUD has to answer three questions at a glance: **"Can I act?"** (own health, posture, stamina, cooldowns), **"Can they act?"** (enemy health, posture, what they have on cooldown) and **"What just happened?"** (hit, block, parry, guard break). Anything that answers none of these goes in a menu.
> - Use **few, dense signals**, as Deepwoken does: segmented bars, one icon per defensive verb, body language and sound for most states. Loud HUDs (Blox Fruits, GPO) reward with numbers. Deepwoken-style games build trust by letting players read the fight.
> - **Put status at the edges and keep the centre for feedback.** Own vitals go bottom-left or bottom-centre. The lock-on target's bars sit top-centre or overhead. The centre third is left for the fighters and short-lived callouts (PARRY, GUARD BREAK).
> - **Readability under heavy VFX** comes from value contrast, not size: a dark backing plate plus a 1–2 px dark `UIStroke` on every bar, and HUD colours the VFX palette doesn't use. Post-processing such as bloom and colour correction doesn't touch `ScreenGui`s. Overhead billboards with `AlwaysOnTop = false` can still be buried in particles.
> - **Mobile and accessibility are part of the layout, not an afterthought**: `CoreUISafeInsets` for anything interactive, nothing under the thumbs, colour never the only channel (shape, segment, icon or text as well), and respect `GuiService.PreferredTextSize` and `ReducedMotionEnabled`.

Revised 2026-11-05: "never put another player's shake on your screen" replaced by the onlooker rule in [[Camera Shake]] (about 0.3× with distance falloff); the flash part stays.

## 1. What the HUD must show (inventory)

| Element | Answers | Default treatment (your game) | Where it's detailed |
|---|---|---|---|
| Own health | Can I take another exchange? | Bar with a **delayed damage chunk**, 5 segment ticks (Deepwoken-style 20% notches) | [[Health and Posture Bars - Implementation]] |
| Own posture | How close am I to a guard break? | Bar that fills from the centre; red outline pulse during shaky block | [[Block Parry and Posture]] |
| Stamina / ether / tempo | Can I dash, cast, vent? | Thin bars under health; tempo has a notch at its spend threshold | [[Cooldown and Status Display]] |
| Defensive cooldowns | Can I parry, roll, feint right now? | One icon per verb, greyed with a wipe while cooling | [[Deepwoken Combat Audio and UI Cues]] |
| Skill cooldowns | Which skill is up? | Hotbar (PC/pad) or the touch buttons themselves | [[Cooldown and Status Display]] |
| Status effects | Am I burning, slowed, stunned? | Icon row with timer rings; hard CC also shown on the body | [[Status Effects]] |
| Target health and posture | Is a guard break or kill close? | Lock-on target: large bars top-centre. Others: small overhead bars only when recently hit | [[Health and Posture Bars - Implementation]] |
| Hit result | Did it land? Was it blocked? | Victim flash + sound first; a text callout only for state changes | [[Damage Numbers and Hit Indicators]] |
| Combo counter | Is my string a true combo? | Attacker only, resets when the victim could act | [[Damage Numbers and Hit Indicators]] |
| Lock-on marker | Who am I attacking? | Small reticle on the target's torso, not through walls | [[Damage Numbers and Hit Indicators]] |
| Combat tag | Will leaving be punished? | Top-centre warning (Deepwoken's "in danger") | [[Deepwoken Combat Breakdown]] |
| Kill feed | Who died to whom? | Top-right, 4–6 lines, arena modes only | [[Damage Numbers and Hit Indicators]] |

## 2. Layout zones (landscape, PC and touch)

```
+--------------------------------------------------------------------+
| [Roblox top bar]     [combat tag]  [TARGET name / HP / posture]  [kill feed]
|                                                                    |
|                                                                    |
|                     (centre third: fighters, callouts,            |
|                      lock-on reticle, combo counter by target)     |
|                                                                    |
| [status icons]                                                     |
| [HP ===|====|====]                                 touch cluster   |
| [posture  ==]  [stam] [ether] [tempo|]            or PC hotbar     |
|            [roll][parry][feint]  [1][2][3][4][ULT]                 |
+--------------------------------------------------------------------+
```

- **Own vitals bottom-left (PC) or above the left stick zone (touch).** Deepwoken stacks its bars bottom-left with a centre-bottom bar over the hotbar ([[Deepwoken Combat Breakdown]]). TSB and JJS keep a small centred bottom bar with four ability slots ([[The Strongest Battlegrounds Combat Breakdown]], [[Jujutsu Shenanigans Combat Breakdown]]).
- **Target bars top-centre**, like boss bars in Souls games and both health bars in fighting games. Your eyes go to the top for "how are they doing" and to the bottom for "what can I do" (LihFolk "HUD Design": status high, actions low).
- **Mirror nothing on touch.** On phones the touch buttons *are* the hotbar. Draw cooldowns on the buttons ([[Mobile Combat Button Layout]]) and remove the PC hotbar row, or it duplicates information under the thumbs.
- **Leave the centre third clear** except for feedback that lasts under about 1 s (rule of thumb).

## 3. How loud should it be? Pick a lane

| Lane | Looks like | Pros | Cons | Fits |
|---|---|---|---|---|
| Minimal / diegetic | Deepwoken, TSB, JJS: bars, icons, body language, sound; almost no numbers | The fight is readable from the characters; feels skilful | Harder for new players; damage values are opaque | Read-and-punish PvP (us) |
| Fighting-game | Two big top bars, meters underneath, combo counter and callout text | Every resource visible to both players | Takes the top of the screen; designed for 1v1 | Ranked duels, arena mode |
| Reward-loud | Blox Fruits, GPO: big numbers, combo totals, banners | Feels powerful; good for grind loops | Noise in group fights; hides tells | Not for our core mode |

**Recommendation for your project:** minimal in the open world, with a "duel layout" toggle for ranked or arena modes that moves the target's bars into fighting-game position. Damage numbers are optional and off by default ([[Damage Numbers and Hit Indicators]]).

## 4. Readability during heavy VFX

Anime PvP throws full-screen effects at the player. The HUD has to survive them.

- **Value contrast first.** Each bar sits on a dark plate at about 0.3–0.4 transparency with a 1–2 px near-black `UIStroke`. That reads over white flashes and dark domains alike (rule of thumb; same logic as dark-core VFX in [[Color and Value for Readable VFX]]).
- **Reserve HUD colours.** If your VFX are cyan and red, a cyan ether bar disappears under a cyan slash. Give each resource a hue *and a lightness* the effects library doesn't use, and keep the palette list in one style module.
- **Post-processing doesn't affect `ScreenGui`s** (LihFolk "Screen Damage Effects"). Bloom, blur and `ColorCorrectionEffect` desaturation leave the HUD crisp, which is good. A red low-health vignette is therefore an `ImageLabel` you author, and it must not cover the bottom-corner HUD.
- **Overhead bars are different.** A `BillboardGui` with `AlwaysOnTop = false` is depth-tested, so particles, hair and accessories can cover it (DevForum reports bars clipping behind accessories). `AlwaysOnTop = true` fixes that but shows the bar through walls. See section 6 of [[Health and Posture Bars - Implementation]].
- **During ultimates and cinematics** hide everything except your own health and the callout lane, then restore it. Cinematic staging owns the screen ([[Multiplayer Cinematics and Fairness]]).
- **Others' effects quieter, your HUD constant.** Another player's hit reaches your camera only as reduced, distance-scaled shake (about 0.3×, [[Camera Shake]]); never put another player's screen flash on your screen.

## 5. Mobile scaling and safe areas

- **Interactive HUD** (touch cluster, skill buttons): `ScreenInsets = CoreUISafeInsets`. The docs say `None` is only for "noninteractive content like background images".
- **Full-bleed effects** (vignette, impact frames): a separate `ScreenGui` with `ScreenInsets = None`.
- `IgnoreGuiInset = true` switches `CoreUISafeInsets` to `DeviceSafeInsets`. It is not true full screen (docs).
- `SafeAreaCompatibility`: the docs recommend avoiding fullscreen extensions for new work and using `ScreenInsets` instead.
- Size bars in **scale with `UISizeConstraint` min/max** (the Roblox HUD-meter tutorial caps its bar at 20 px tall) so they don't become slivers on a phone or slabs on a 4K monitor.
- One `UIScale` controller for device base × player "HUD size" slider (0.75–1.5), clamped so the layout still fits at 667×375 (LihFolk "Readable Text and UI Scale").
- Test at 667×375, 1334×750, 2048×1536 (4:3 tablet) and 1920×1080, in both landscape orientations, during a combat scenario with every status icon visible.

## 6. Accessibility

| Rule | How | Source |
|---|---|---|
| Colour is never the only signal | Posture "shaky" = red **and** a pulsing outline; buff vs debuff = colour **and** border shape; ready vs cooling = colour **and** wipe/greyscale | Game Accessibility Guidelines; LihFolk "Colour-Blind Safe Design" |
| Avoid red/green pairs | Health green→red gradients fail for deuteranopes. Use lightness steps, or red only as the low-health state with a pulse | LihFolk "Colour-Blind Safe Design" |
| Team or ally colours | Blue vs orange plus an emblem | Game Accessibility Guidelines |
| Readable text | Phone body text 14 px, 12 px hard floor; numbers that move at 20 px or more; TV text 24 px or more (the GAG floor is 28 px at 1080p for TV) | LihFolk "Readable Text and UI Scale"; Game Accessibility Guidelines |
| Player text size | Don't use `TextScaled` on content text, or `GuiService.PreferredTextSize` does nothing | LihFolk "Readable Text and UI Scale" |
| Motion | Bounce, shake and ready-pulses off when `GuiService.ReducedMotionEnabled`; fades only | [[Combat Controls Accessibility and Device Fairness]] |
| Settings | HUD size, HUD opacity, damage numbers on/off, overhead bars (off / target only / all), screen-effect intensity | [[Polish Checklist]] |

## 7. Roblox structure (overview)

```
StarterGui
  HUD_Static      (ScreenGui, DisplayOrder 10, CoreUISafeInsets, ResetOnSpawn false)
    Vitals        (health, posture, stamina, ether, tempo frames)
    Defensive     (roll / parry / feint icons)
    Hotbar        (PC and pad only)
  HUD_Dynamic     (ScreenGui, DisplayOrder 11): callouts, combo counter, damage numbers, lock-on reticle
  HUD_Target      (ScreenGui, DisplayOrder 10): lock-on target's bars
  FX_Fullscreen   (ScreenGui, DisplayOrder 5, ScreenInsets None): vignette, impact frames
  Overheads       (Folder) – client-created BillboardGuis with Adornee set to other characters
```

- **Split by update rate.** The docs say a `ScreenGui` caches its appearance and recomputes it on the next frame after a descendant changes. Keeping fast-changing elements (cooldown wipes, numbers) out of the static gui avoids invalidating the whole HUD every frame (rule of thumb built on that doc note).
- **Drive everything from replicated state**: `Humanoid.Health` and `MaxHealth`, and server-set attributes (`Posture`, `PostureMax`, `ShakyUntil`, `CD_<id>`, `Statuses`, `Tempo`). Countdowns compare against `workspace:GetServerTimeNow()` ([[Cooldowns Stamina and Resources]]).
- **Never predict confirmed results** (damage, posture gained by the target). Predict only your own cooldown start and stamina spend ([[Client Prediction of Combat Feedback]]).
- `StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)` removes the default health meter (Roblox HUD-meter tutorial). Set `Humanoid.DisplayDistanceType = None` on characters if you draw your own overhead names and bars.
- React-lua or Fusion both work for the static HUD (state → props). Keep per-frame animation (wipes, chunk tweens) in plain instances driven by `TweenService` or one `RenderStepped` loop, not in component re-renders (LihFolk UI notes; rule of thumb).

## Common mistakes
- Adding HUD elements one feature at a time with hand positions. They overlap on a phone during a fight with five statuses active. Use zones and a slot list (LihFolk "HUD Design").
- Showing every resource of every nearby player. Overhead clutter in a 25-player server hides the tells.
- Bars with no backing or outline, so they vanish under a white flash.
- HUD hues that match the VFX palette.
- A PC hotbar left on touch screens under the thumbs.
- Red/green health gradients and colour-only status pips.
- `AlwaysOnTop` enemy bars: free wallhack.
- A HUD that keeps showing during an ultimate cinematic, covering the shot.

## Checklist
- [ ] Every element answers "can I act / can they act / what happened"; the rest is in menus.
- [ ] Zones agreed: vitals low, target high, centre for short feedback.
- [ ] Dark plate + outline on every bar; HUD palette distinct from VFX palette.
- [ ] Interactive guis on `CoreUISafeInsets`; full-bleed effects in a separate `None` gui.
- [ ] HUD size and opacity sliders; overhead-bar mode; damage-number toggle.
- [ ] Colour always paired with shape, segment, icon or text; reduced-motion path.
- [ ] Static and dynamic elements in separate `ScreenGui`s; all values from replicated state.
- [ ] Tested at 667×375 and on a 4:3 tablet in a full-VFX fight.

## Sources
- Roblox docs: [ScreenGui](https://create.roblox.com/docs/reference/engine/classes/ScreenGui) (ScreenInsets, IgnoreGuiInset, SafeAreaCompatibility, appearance caching), [BillboardGui](https://create.roblox.com/docs/reference/engine/classes/BillboardGui), [Create HUD meters tutorial](https://create.roblox.com/docs/tutorials/use-case-tutorials/ui/create-hud-meters) (SetCoreGuiEnabled Health, UISizeConstraint, HealthChanged), read 2026-11-05
- [Game Accessibility Guidelines: no essential information by colour alone](https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-a-colour-alone/) and [easily readable default font size](https://gameaccessibilityguidelines.com/use-an-easily-readable-default-font-size/)
- DevForum: [Help with rendering BillboardGui healthbar](https://devforum.roblox.com/t/help-with-rendering-billboardgui-healthbar/2310425) (bars clipping behind accessories)
- Deepwoken Wiki, Combat Mechanics (GUI section), via [[Deepwoken Combat Audio and UI Cues]]
- LihFolk Vault V2: "HUD Design", "Colour-Blind Safe Design", "Readable Text and UI Scale", "Screen Damage Effects - Hit Flash, Low-Health Vignette and Blur", "Nametags and Overhead Bars - Cost and Visibility Rules"

Related: [[Health and Posture Bars - Implementation]] · [[Damage Numbers and Hit Indicators]] · [[Cooldown and Status Display]] · [[Combat HUDs Compared]] · [[Screen Effects]] · [[Mobile Combat Button Layout]] · [[Game Feel MOC]]

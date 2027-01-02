---
tags: [breakdown, tsb, battlegrounds, m1, ragdoll, combos, roblox, pvp]
source_confidence: medium
updated: 2026-11-04
---
# The Strongest Battlegrounds Combat Breakdown

> [!tldr]
> - TSB (Yielding Arts, 2022) defined the Roblox battlegrounds genre: pick a moveset, same base stats, fight everyone in a small server. Depth comes from **M1 variants, dashes, block and a ragdoll escape**, not stats.
> - The M1 chain is 4 hits; the ender changes with input: a shove on a plain 4th hit, a mini uppercut if you hold jump, a downslam if you are airborne (tutorial video captions).
> - Movement tech (side dash, counter dash, back dash) is the real skill layer; combos are known routes that start from a dash or a punish.
> - Feel: snappy, comic-like impacts, chunky ground debris on slams, ragdolls, and a meter-based ultimate. Simple grey map so effects read.

## Snapshot

| Field | Value | Label |
|---|---|---|
| Creator | Yielding Arts | Measured (vault, Roblox API, 29 Oct 2026) |
| Created | 2 August 2022 | Measured (vault) |
| Server size | 15 | Measured (vault) |
| Visits | about 19.5 billion | Measured (vault, 29 Oct 2026) |
| Controls | Left click punch, Q dash, F block, G ultimate, double-tap W run, Q while ragdolled for evasive | Observed (store description, via vault) |

## M1 chain and variants

From an in-game tutorial video (captions shown on screen):
- **4 left clicks**: the 4th hit is a "mini shove" that pushes the target away and ends the string.
- **3 clicks, hold space on the last**: mini uppercut (launcher into air follow-ups).
- **3 clicks, then jump and click**: downslam (ground bounce, crater debris).
- **Q**: forward dash. **Camera turned 90 degrees + Q**: shorter side dash. **Hold S + Q**: back dash.

One frame-stepped measurement from that tutorial (20 fps contact sheet, a relaxed click rate, not a speed test): each M1 took about 3 to 4% of the dummy's health, and the displayed health changed about 0.9 s apart between two of the hits. Treat this as measured but weak; it shows tutorial pacing, not the fastest possible chain.

## Defence and escapes

- **Block (F)**: guards; holding it too long invites guard-break pressure (tips video advises not to hold it).
- **Evasive (Q while ragdolled)**: breaks a combo; combo guides start with "make sure they don't have evasive". It is the main anti-infinite rule.
- **Ragdoll cancel timing**: tips video stresses saving it for when the opponent is clearly continuing a combo, and using a "ragdoll counter" toward the opponent to start your own combo.
- **Counter dash**: dashing into an opponent's dash to end up behind them.

## What it looks and feels like (observed in footage)

- Third-person camera pulled back enough to see knockback travel and ragdolls.
- Plain grey arena with trees and buildings; slams spawn chunky grey rock debris and cracked ground decals that linger for a few seconds.
- Minimal HUD: small health bar and ability slots at the bottom.
- Ultimates are meter-earned (vault) and switch the character into a stronger mode, with bigger VFX.
- Community culture is clip-driven (meme edits around combos), which says the game produces short, legible highlight moments.

## Why it feels good

1. **Low floor, visible ceiling.** M1 x4 works in minute one; side-dash routes and evasive baits keep experts busy.
2. **Readable kits.** Distinct silhouettes and VFX per moveset; few, clear controls.
3. **Every ender is a moment.** Shove, uppercut and downslam each have a clear consequence (space, air, ground bounce).
4. **Physical aftermath.** Debris, craters and ragdolls make hits leave marks on the world.
5. **Comeback structure.** A meter-earned ultimate gives each fight a climax.

## What to take for an anime R6 PvP game

- M1 enders that change with directional or jump input, each with a distinct knockback ([[Knockback Feel]]).
- A universal escape with a cooldown that combo routes must respect.
- Movement options (side dash, back dash) as part of neutral, tuned against knockback distances.
- World reaction on heavy hits (debris, decals) with short lifetimes. See [[Anime Impact VFX Anatomy]].

## Common mistakes when copying this style

- Copying the four-hit chain but not the evasive, producing infinite combos.
- Ragdolls with no maximum duration.
- Server-only hit detection: M1s feel late. See [[Hitbox Design]].
- Movesets that look different but play the same (vault warning).

## Checklist

- [ ] 4-hit M1 chain with 2 to 3 input-dependent enders.
- [ ] Evasive / ragdoll escape with cooldown.
- [ ] Dash variants and their distances written down.
- [ ] Ender knockback distances tested against dash range.
- [ ] Debris and decals cleaned up within seconds.

## Related

[[Jujutsu Shenanigans Combat Breakdown]] · [[Reference Game Comparison]] · [[What Top Combat Games Share]] · [[Knockback Feel]] · [[Combat Animation Timing]] · [[Game Breakdowns MOC]]

## Sources

- "Guide to basic attacks and controls in Tsb (Pc)" (GuidetoTsb), frame-stepped for this note: https://www.youtube.com/watch?v=GcAAtd-i6iU
- "15 Tips and Trick to Become a Pro Fast | TSB" (Vinty): https://www.youtube.com/watch?v=TWQ124jwLyg
- "ONE SHOT Combos For EVERY MOVESET in TSB" (FloatyZone): https://www.youtube.com/watch?v=vKRKprVU_AE
- ExitLag overview of TSB: https://www.exitlag.com/blog/the-strongest-battlegrounds-overview/
- LihFolk Vault V2: "Case Study - The Strongest Battlegrounds"

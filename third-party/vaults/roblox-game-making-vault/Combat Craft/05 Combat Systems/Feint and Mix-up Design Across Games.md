---
tags: [combat, feint, mixup, morph, bash, throw, parry, design, comparison]
source_confidence: medium (For Honor, Mordhau, Chivalry 2 and Absolver rules from official patch notes; base feint windows mostly from community wikis; Roblox latency arithmetic computed; no game publishes a full feint frame sheet)
updated: 2026-11-05
---
# Feint and Mix-up Design Across Games

> [!tldr]
> - A parry is only interesting if the attacker has **ways to make it guess**: feints (cancel the attack), morphs (turn it into a different attack), delays (hold the windup), and **attacks the parry can't stop**: throws, guard-breaks, bashes, perilous moves, multi-hits.
> - **Feints end before the hit, with a margin.** Mordhau allows feints until the **last 50 ms of windup**. Morphs have a smaller window than feints. For Honor heavy finishers soft-feint into a guard break at **500 ms**. On Roblox, add the latency margin: **lock feints out ≥ 0.15 s + capped one-way latency before the hit** ([[Ping and Parry Fairness]]).
> - **Feints cost something after the cancel.** Mordhau has a feint lockout (raised +25 ms globally in patch 16, +50 ms for stab-after-feint). Chivalry 2 doesn't let a feinted attack be feinted again. Deepwoken has ~0.15 s endlag and a >1 s cooldown. Absolver fixed a feint-into-parry bug.
> - **The defender needs a safe answer to the guessing game.** For Honor gives a guard-break counter (200–300 ms). Mordhau gives the chamber. Chivalry 2's riposte and counter windows **keep running if the attacker feints** (2.0.1). Deepwoken lets you roll and then parry.
> - **Throw beats parry** is the oldest mix-up. SF6 makes throws on a parry always Punish Counter. SF3 blocks throw techs while a parry window is open. Garou Just Defend can't stop throws. Every parry-heavy Roblox game needs its own "throw": a guard-break or grab.
> - **When defense got too strong, For Honor hid the first 100 ms of every attack** and slowed some openers. Use this lever before you shrink the parry window.

Revised 2026-11-05: feint visibility restated as `d/2 + I` after the server plus `d/2` for the answer (same 0.15–0.25 s), dropping the attacker one-way that [[Ping and Parry Fairness]] no longer counts (raised by [[Frame Advantage and Pressure in Roblox Combat]]).

## 1. The mix-up toolbox, by game

| Tool | Game | Rule / number | Conf. |
|---|---|---|---|
| Feint (cancel windup) | Mordhau | Allowed until the last 50 ms of windup. Feint lockout raised +25 ms globally (patch 16) "to make feints easier to punish"; stab after a feint +50 ms (patch 14 hotfix 3); later strike and stab lockout −25 ms. Base lockout unpublished | M (window) / H (deltas) |
| Morph (switch attack mid-windup) | Mordhau | Smaller window than the feint; exact ms unpublished | M |
| Feint | Chivalry 2 | Windup only. **A feinted attack can't be feinted again.** Counters can be feinted | M |
| Feint vs riposte/counter | Chivalry 2 | The defender's riposte and counter windows keep running if the attacker feints or morphs to a heavy (2.0.1) | M–H |
| Feint | For Honor | Heavies can be feinted; heavy finishers soft-feint into GB at 500 ms (2.39). Reflex Guard heroes can quick-GB out of a feint after a stance change (2.18) | H |
| Bash / unblockable | For Honor | Bashes beat guard; community rule of thumb: reaction window ≈ attack speed − 200 ms for bashes vs − 100 ms for lights and heavies (disputed) | L |
| Guard break after parry | For Honor | Was guaranteed, removed in 2017; feint-into-GB no longer works against a baited parry | H (dated) |
| Hidden start | For Honor | 2020: the first 100 ms of every attack's animation and indicator is hidden; some top-light openers slowed to 500 ms; designers said defense was too strong | H |
| Chamber (counter-attack in the same direction) | Mordhau | Strike/stab chamber windows equalised (patch 22); costs extra stamina; low stamina + chamber = disarm | H |
| Drag / accel (turn to delay or speed the hit) | Mordhau, Chivalry 2 | Changes when the hit lands within the release; no numbers found | L |
| Feint and mantra cancel | Deepwoken | Endlag ~0.15 s max (patch-derived), cooldown >1 s (likely ~2 s), mantra feints cost Ether. Double feint: M1 → mantra → feint | see [[Deepwoken Parry Feint and Posture Numbers]] |
| Feint | Absolver | Exists; feint-into-parry bug fixed; after any successful defense you can't dodge or attack right away (1.16) | H |
| Throw vs parry | SF6 | Throw on a Drive Parry is always a Punish Counter; S3 fixed a case where it could whiff | H |
| Throw vs parry | SF3 | Throws can't be teched while a parry window is open | M |
| Throw vs Just Defend | Garou | JD doesn't stop throws or command grabs | M |
| Multi-hit vs parry | Smash Ultimate | One parry per shield release (since 3.0.0), so each hit needs a new press | H |
| Multi-hit vs parry | SF3 | Each hit needs its own parry; red parry after blocking is 2–3 f | M |
| Perilous attack | Sekiro | Thrusts, sweeps and grabs can't be deflected; need Mikiri, a jump or a dodge | M |
| Direction / correct guard | SF6 S3 | Perfect Parry needs the correct guard direction; harder vs Drive Rush attacks | H |
| Wrong-direction forgiveness | Chivalry 2 | 0.10 s grace on a wrong-direction counter (2.2.3) | H |
| Overblocking | Hellish Quart | Physics guard; blocking too much lets strong cuts through (review) | M |
| Ball speed | Blade Ball | Each parry speeds the ball, so the effective reaction time shrinks every exchange | H (mechanic) |
| Guard-break glyph | Deepwoken | Some crits and mantras break block outright; telegraphed by a glyph | H |

## 2. Rules that fall out of the table

1. **Feint window ends before the defender's decision point.** Mordhau's 50 ms-before-hit is fine at LAN latency. On Roblox the defender sees your cancel `d/2 + I` after the server does, and their answer needs another `d/2` to get back (`d + I`, ~0.15–0.25 s at ordinary ping). A late feint therefore looks like a real attack until they've already pressed parry. Feints that land after the defender commits aren't mind games; they're latency exploits. [Computed, see [[Ping and Parry Fairness]]]
2. **Morph window < feint window.** A morph keeps the attack alive, so it must be decided earlier (Mordhau).
3. **One cancel per attack.** Chivalry 2's "no feinting a feinted attack" and Deepwoken's per-layer cooldowns stop infinite cancel chains. The Jan 2026 Deepwoken zero-endlag feint bug shows what happens without this ([[Input Buffering Cancels and Feints]]).
4. **The defender's reward window must survive the attacker's cancel.** Chivalry 2 keeps riposte and counter windows alive through feints. Otherwise a feint becomes a free way to delete the defender's earned turn.
5. **Every hard read needs a safe line.** Hold block vs feints, but then guard-break or throw beats block; parry beats the real attack; roll beats all of it but costs tempo. Draw the triangle for your game and make sure no option wins everything.
6. **Fix "defense too strong" with information first.** Hiding 100 ms of windup (For Honor) or raising feint pressure is gentler than cutting the parry window, which hurts high-ping players most.

## 3. A triangle for an R6 anime PvP game

| Attacker option | Beats | Loses to | Our tool |
|---|---|---|---|
| Real M1 / crit | Early roll, late parry | Parry on time | Base attack |
| Feint | Parry, roll | Hold block, waiting | M2 during startup, cooldown |
| Guard-break (crit or grab) | Hold block | Parry (crit) / roll or jab (grab) | Glyph-telegraphed crit, grab |
| Delay (held windup or slow variant) | Rhythm parries | Reaction, waiting | Charge or delayed variant |
| Multi-hit mantra | One-press parries | Auto-parry after success, roll | Per-hit parry rule |

## Common mistakes
- Feint windows tuned in Studio at 0 ms; at 150 ms they become unreactable.
- Feints that cost nothing afterwards. The defender has no punish for a read.
- Feints that cancel the defender's earned reward window.
- No throw / guard-break, so a good parrier can hold one button forever.
- Shrinking the parry window to fix "too much defense" when hiding the windup start would have worked.
- Morphs allowed as late as feints, so a heavy can become a fast attack on the hit frame.

## Checklist
- [ ] Feint lockout ≥ 0.15 s + capped one-way latency before the server hit.
- [ ] Morph window ends before the feint window.
- [ ] Each attack can be cancelled once; each cancel layer has its own cooldown.
- [ ] Defender riposte/auto-parry windows survive attacker cancels.
- [ ] A guard-break or grab beats hold-block; a parry beats it in turn (or a roll does).
- [ ] Multi-hit moves: per-hit parry with a post-success auto-parry, decided on purpose.
- [ ] Feint success rate logged by both players' RTT.

## Sources
- For Honor (Ubisoft): [Public test meta changes 2017](https://www.ubisoft.com/en-us/game/for-honor/news-updates/1IZoiczWorTTTsrEYprgzR/public-test-meta-changes) · [Testing Grounds fight system 2020](https://www.ubisoft.com/en-au/game/for-honor/news-updates/66WvNXYWFKSpanlTv5rXBQ/testing-grounds-fight-system-improvements) · [Patch 2.39](https://www.ubisoft.com/en-us/game/for-honor/news-updates/2203fmh7jD1gohfN25aDRi/patch-notes-2390-for-honor) · [2.18 summary](https://www.thesixthaxis.com/2020/03/13/for-honor-2-18-update-patch-note-breach/) · [Community frame guide v6](https://pastebin.com/EsyHF2Ca)
- Mordhau: [patch 16](https://www.allpatchnotes.com/mordhau-16-patch-notes-hotfixes) · [patch 22](https://allpatchnotes.com/g/mordhau/unreal-engine-upgrade-new-skins-in-patch-22) · [patch 14](https://allpatchnotes.com/g/mordhau/combat-changes-optimizations) · Mordhau Fandom wiki (search excerpt for feint/morph windows)
- Chivalry 2: [wiki.gg Combat](https://chivalry.wiki.gg/wiki/Combat_(Chivalry_II)) · patches 2.0.1, 2.2.3, 2.6.0 (Torn Banner, via mirrors)
- SF6: [EventHubs S3 patch notes](https://www.eventhubs.com/news/2025/jun/03/street-fighter-s3-patch-notes) · SF3/Garou: SuperCombo (search excerpts) · engineered.at
- Smash: [SmashWiki: Perfect shield](https://www.ssbwiki.com/Perfect_shield)
- Absolver: [Fextralife Patch Notes](https://absolver.wiki.fextralife.com/Patch+Notes)
- Sekiro: [Fextralife Deflection](https://sekiroshadowsdietwice.wiki.fextralife.com/Deflection)
- Blade Ball: [Fandom: Ball](https://bladeball.fandom.com/wiki/Ball)

Related: [[Parry Systems Across Games - Numbers]] · [[Anti-Spam and Whiff Penalties]] · [[Choosing Parry and Feint Values for Roblox]] · [[Input Buffering Cancels and Feints]] · [[Grab Escapes Techs and Edge Cases]] · [[Combat Systems MOC]]

---
tags: [vfx, status-effects, clutter, layering, performance, budgets, stacks, ui, pvp, roblox]
source_confidence: medium (Roblox limits from the docs; budgets are rule-of-thumb arithmetic on the vault's measured aura numbers; layering rules from Riot's clarity guidance and the LihFolk vault)
updated: 2026-11-05
---
# Combining Status Effects Without Clutter

> [!tldr]
> - **Give each body zone one owner.** Head = hard CC, neck = silence, torso = DoT or poison, hands = weaken, feet = movement (burn embers, chill, slow, haste), silhouette rim = Highlight claimant. Two statuses that want the same zone use different **motion** (rising vs falling) or the lower priority moves to the UI only.
> - **Max 3 statuses on the body, max 6 icons on the HUD.** Priority decides: hard CC > DoT > control > buffs. The rest are icon-only ([[Cooldown and Status Display]] section 4).
> - **Intensity grows one effect, never stacks copies.** Stack 3 burns as one burn at a higher rate and wider coverage, not three emitters. An exact count belongs on the icon.
> - **Per-character status budget: about 40 particles alive, 6 emitters, 2 Beams, 1 Highlight, 1 loop sound.** With 12 players that's at most about 480 status particles before culling, a third of a phone's total budget, so distance tiers are mandatory **[Rule of thumb]**.
> - **Combos get a combo visual, not a pile-up.** If two statuses react (chill + shock = shatter), play a one-shot reaction burst and replace both with the result.

Labels: **[Docs]** · **[Measured]** LihFolk reference project · **[Rule of thumb]** · **[Unverified]**.

## 1. Zone ownership

| Zone | Owner(s) | Shares with | How they share |
|---|---|---|---|
| Above head | Stun, daze, (paralysis) | Nothing | Hard CC only; Dota and Deepwoken both put the stun signal here |
| Neck | Silence seal ring | Nothing | Small rotating ring |
| Torso surface | Poison bubbles, shock crackle, armour-break shards | Burn stack 2+ | Poison rises slowly and pops; shards orbit; flames lick. Max two at once |
| Hands / weapon | Weaken wisps, burn stack 3 | Weapon trail | Weaken dims the trail instead of adding particles |
| Legs and feet | Burn, chill, slow, haste, bleed drips (on the struck limb) | Each other | **Direction split**: burn rises, chill sinks and pools, bleed falls in drops, slow drags down and back, haste streaks backward |
| Silhouette rim | One Highlight claimant | Nothing | Priority list in [[Persistent Body VFX on R6]] section 2 |
| Ground | Regen pulse ring, slow ring | Aura rings | Pulses only on tick, so it rarely overlaps |

**Opposites cancel visually as well as mechanically.** If burn and chill can't coexist in your rules (fire melts ice, Deepwoken's Cool Head blocks burning), the newer one replaces the older one with a short steam puff. That's both a readable rule and less clutter.

## 2. What goes where: body, bar or icon

| Kind of status | Body VFX | Overhead bar (others see) | Own HUD |
|---|---|---|---|
| Hard CC (freeze, stun, shock) | Yes, loudest | Icon | Icon + timer ring, and the affected buttons greyed |
| DoT (burn, bleed, poison) | Yes | Icon on the lock-on target only | Icon + stacks + timer |
| Number changes (wither, anti-heal, armour break, weaken) | Optional small cue | No | Icon; and change the **bar itself** where it fits (Deepwoken shows Wither as a dark section of the health bar and Blood Poison on the blood bar) |
| Skill lock (silence) | Small neck ring | No | Grid or lock over skill buttons (Dota's silence grid) |
| Buffs (haste, shield, regen) | Yes if it changes how the fight plays (haste, shield); regen as tick pulses | Shield only (as a bar overlay) | Icon |
| Build-up (if used) | Proc burst only | Thin fill under the lock-on target's health bar | Fill near the status row |

## 3. Showing intensity

| Method | Good for | Example |
|---|---|---|
| **Coverage** (more of the body) | DoTs that stack | Burn: legs → torso → arms |
| **Rate step** at 2-3 thresholds | Any stacking loop | Bleed drips ×1, ×1.5, ×2 |
| **Physical tokens** (one per stack) | Stacks the attacker will spend | Deepwoken's rods and crystals; cap visible tokens at 5-6 |
| **Speed** | Building danger | Freeze crack spread; shock jitter faster near a threshold |
| **Icon number** | Exact count | ×3 corner badge |
| **Warning blink** | About to expire or about to proc | Last 1 s of a shield; the build-up bar near full |

Never use **brightness** as the stack signal on large shapes; bright large sprites blow out bloom and hide the body ([[Color and Value for Readable VFX]] section 3).

## 4. Performance limits

### Per-status and per-character budgets **[Rule of thumb]**

| Item | Budget | Why |
|---|---|---|
| Loop emitters per status | 1-2 | One shape + one optional secondary |
| Loop `Rate` per emitter | 3-12 /s | LihFolk ships persistent layers at 3-8 /s; well under the 100/s mobile cap **[Docs cap]** |
| Particles alive per status | ≤ 15-20 | `Rate × Lifetime.Max` summed |
| Particles alive per character (all statuses) | ≤ 40 | Three statuses at about 13 each |
| Beams per character | ≤ 2 | Shock arcs |
| Highlights per character | 1 | First Highlight up to about 1 ms GPU on mobile; add/remove causes rebuild spikes **[Docs]** |
| Loop sounds per character | 1 | Top priority only |
| Lights | 0 | Persistent lights tint the body and cost; use none **[LihFolk]** |

### Worked sum

12 players, 8 fighting nearby, each with 3 statuses at 13 particles: 8 × 40 = 320 alive. Four far players show only hard CC: about 4 × 10 = 40. Total about 360 status particles, against the vault's per-client ceiling of about 1,500-2,000 ([[VFX Performance Budgets]]). That leaves room for hits and ultimates **only if** statuses stay at these rates. One careless 50/s burn emitter on all six limbs (about 300 per character) would eat the whole budget alone.

### Rules

- **Statuses are governor-exempt only for hard CC.** Freeze, stun and shock are gameplay telegraphs and never get culled; DoT decor and buffs can be reduced first ([[VFX Performance Budgets]] section 4).
- **Don't write properties per frame.** Rate and Enabled change at stack changes and distance-tier changes only **[Docs: frequent emitter property changes are costly]**.
- **Overdraw over counts.** A big translucent body glow per status is worse than many small embers. Keep status sprites small (under about 1 stud) and near the silhouette.
- **Pool templates** per status id; never Clone and Destroy on every refresh ([[Building an Effect Library]]).
- **Flipbooks may be disabled on low-memory devices** **[Docs]**, so each status must still read with the first frame: the shape and motion carry it.

## 5. Status combos and reactions

| Combo (example) | Visual | Rule |
|---|---|---|
| Chill + shock → shatter | One-shot shard burst + white flash, both statuses removed | The reaction replaces both; no lingering mix |
| Burn + chill → steam (cancel) | Steam puff, newer status wins | Opposites don't coexist |
| Poison + bleed | Both shown (torso vs struck limb) | Different zones, so no conflict |
| Burn ×3 + freeze | Freeze shell hides the burn, which pauses | Hard CC owns the whole body; lower statuses hide while it lasts |
| Shield + any debuff | Shield rim + debuff particles | Rim and particles coexist; shield ripples show which hits were absorbed |

If you build reactions, put a small **element pip** on the overhead bar (Genshin's aura icon idea, [[Status Effects in Reference Games]] section 5) so the attacker can see what the target is primed with.

## Common mistakes

- Every status adding a Highlight fill, so the character turns into a colour-cycling blob.
- Three emitters for three burn stacks.
- Statuses filling the head zone (buff icons, haste sparkles), which dilutes the stun signal.
- Burn and chill both playing at full on the legs with no rule for which wins.
- Decor statuses exempt from the governor, or hard CC culled by it.
- Big translucent body glows per status (overdraw).
- Showing every status of every enemy on overhead bars.

## Checklist

- [ ] Zone ownership table written; contested zones split by motion.
- [ ] Body shows ≤ 3, HUD shows ≤ 6, with a priority list.
- [ ] Intensity method chosen per status (coverage, rate, tokens, speed); exact counts on icons.
- [ ] Per-character budget: ≤ 40 particles, ≤ 6 emitters, ≤ 2 Beams, 1 Highlight, 1 loop, 0 lights.
- [ ] Hard CC never culled; decor reduced first; distance tiers in place.
- [ ] Opposite statuses and reactions have a one-shot visual and a clear winner.
- [ ] Profiled: 8 dummies × 3 statuses on a mid phone ([[VFX Performance Budgets]] section 5).

## Sources

- Roblox docs, Particle emitters (100/s mobile rate cap, flipbooks on low-memory devices): https://create.roblox.com/docs/effects/particle-emitters
- Roblox docs, Highlighting (mobile cost, rebuild spikes): https://create.roblox.com/docs/effects/highlighting
- Roblox docs, Improve performance: https://create.roblox.com/docs/performance-optimization/improve
- Riot Games, Clarity in League (weight matches impact, low noise in team fights): https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/
- Deepwoken Wiki, Status Effects (Wither and Blood Poison on bars, Cool Head blocks burning, rods and crystals as stacks): https://deepwoken.fandom.com/wiki/Status_Effects
- Liquipedia Dota 2, Silence (HUD grid): https://liquipedia.net/dota2/Silence
- LihFolk Vault V2: Auras, Shields and Status Effects (3-8/s persistent layers, one or two layers per status, no lights), VFX Performance Budgets and Culling

Related: [[Status Effect VFX Language]] · [[Persistent Body VFX on R6]] · [[Status Effects in Reference Games]] · [[VFX Performance Budgets]] · [[Cooldown and Status Display]] · [[Anime PvP VFX MOC]]

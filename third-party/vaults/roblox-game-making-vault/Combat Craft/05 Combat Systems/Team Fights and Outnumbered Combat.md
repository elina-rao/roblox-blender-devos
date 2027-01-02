---
tags: [combat, team-fights, 2v2, 3v3, open-world-pvp, outnumbered, revenge, focus-fire, support, spectating, for-honor, tsb, jjs, deepwoken, mordhau]
source_confidence: medium (For Honor Revenge numbers from the For Honor Fandom wiki; TSB, JJS, Deepwoken and Mordhau rules from their Fandom wikis via api.php on 2026-11-05; League healing-reduction value from the legacy League Fandom wiki; our design and all our numbers are rule of thumb, not playtested)
updated: 2026-11-05
---
# Team Fights and Outnumbered Combat

> [!tldr]
> - A 1v1 system breaks in groups in three places: **combos** (two players can lock one target), **attention** (you can't parry what you can't see) and **turn-taking** (the defender's "your turn now" moment never comes). Fix all three, or 2v1 is just a delete button.
> - **Combos:** key every limit by the victim and add a **shared control budget** with attacker-count scaling ([[Crowd Control Diminishing Returns]]). **Attention:** soft lock-on with a fast target swap, off-screen attack indicators, and attacks that are readable from the side. **Turns:** give the outnumbered player a comeback tool that **stalls rather than wins**.
> - **For Honor Revenge** is the reference comeback tool (wiki): the meter fills **only when you're outnumbered** (you have more "tags" than your opponent; a tag lasts 5 s), mostly from **blocks and parries**, least from damage. Activation: a 0.9 s auto-parry, then 7.5 s with a 120 HP shield, +30% damage, infinite stamina and super armor. The wiki states its purpose plainly: hold out until help arrives.
> - Roblox references: **TSB** gives every character an anti-team **Burst** that hits everyone around and extends a combo, and 2v2 ranked forces teammates onto different characters. **JJS** 2v2 uses a shared pool of 5 lives and friendly fire. **Deepwoken** shows how many players have tagged you, and the Lone Warrior talent gives +5% damage per tag when you're not the one outnumbering.
> - **Support and healing** stay small in a melee anime game: shields and peel beat raw heals, heals stop during hitstun, and there's an anti-heal counter (League's Grievous Wounds: −40% healing).
> - Spectating: dead teammates watch **their own team first** (Mordhau orders party and friends, then team, then enemies) and never see what their team can't.

Labels: **[Wiki]** · **[LihFolk]** · **[Ours]** · **[Computed]** · **[Unverified]**.

## 1. What changes when there are more than two players

| 1v1 assumption | Breaks in groups because | Fix | Note |
|---|---|---|---|
| Combo limits stop infinites | Each attacker restarts "their" combo | Victim-keyed combo record + shared control budget + attacker-count stun scaling | [[Crowd Control Diminishing Returns]], [[Combo Scaling Resets and Air Combos]] |
| The defender can see every attack | Attacks come from behind and off-screen | Off-screen indicators, readable side silhouettes, sound cues per attacker | [[Combat Camera]], [[Combat HUD Design]] |
| Blocking covers the front | Two attackers flank | Block covers a front arc (e.g. 120°). Don't add a backstab damage bonus: flanking already wins |  [[Block Parry and Posture]] |
| Parry punishes the attacker | Parrying A while B hits you | Parry stagger on A still happens; B's hit lands. Give the outnumbered a comeback meter instead of buffing parry | Section 3 |
| Cooldowns are traded 1-for-1 | Two players have twice the cooldowns | Comeback tool; anti-team burst; HP/lives economy per team, not per player | Section 3, 6 |
| Damage race decides the fight | Focus fire halves time to kill | That's fine: it's the reward for coordination. Cap it with control, not damage | Section 2 |
| Grabs are 1-on-1 | Third party hits the grabber or the grabbed | Already ruled in [[Grab Escapes Techs and Edge Cases]] (attacker interrupted → release + grab immunity) | |
| Knock → grip is a choice | Allies rescue, enemies race | [[Carry Grip and Execute]] | |

## 2. Target swapping and focus fire [Ours, with sources noted]

**Focus fire is legitimate.** It's the main skill of team play. The anti-lock systems should stop **permanent control**, not stop two players from killing one faster.

| Rule | Value | Why |
|---|---|---|
| Targeting | Soft lock-on (camera assist, not hard lock), aim assist toward the locked target within ±30° | Hard lock (For Honor) makes multi-target awareness hard; no lock (Mordhau) is hard on mobile ([[Mobile Targeting and Soft Lock-on]]) |
| Swap | One key / swipe cycles to the nearest threat by screen angle; swap is instant, no cooldown | Peeling needs instant swaps |
| Hits on non-locked targets | Allowed: hitboxes hit whatever is in them | Locks guide aim; they don't filter hits |
| Who is targeting me | Thin coloured line or chevron per enemy whose lock is on you | Deepwoken shows a count of players on you; For Honor shows tag pips. The defender needs that information to choose when to burst [Wiki] |
| Off-screen attacks | Edge-of-screen arrows for attacks that start behind you, coloured by answer (parry / dodge) | Telegraph rules from [[Boss Telegraphs and Fairness]] apply to player attacks in groups |
| Focus-fire cap | Shared control budget (5 s per victim per window) and attacker-count stun scaling (2 attackers → 80% stun) | [[Crowd Control Diminishing Returns]] |
| Peel | Each kit has one move that knocks an enemy **off an ally** (a push, pull or interrupt) | Team fights need a counter to focus fire; this is it ([[Move Roles and Counterplay]]) |

**For Honor detail worth copying:** Revenge decays if you are **not locked onto anyone** (after 5 s, 20% of the bar per second). It rewards the defender for staying engaged rather than running. **[Wiki]**

## 3. How games handle being outnumbered

| Game | Mechanism | Numbers and rules | Lesson | Source |
|---|---|---|---|---|
| For Honor (4v4) | **Revenge** meter | Fills only when outnumbered: you need more tags than the enemy you're fighting. An enemy tags you by hitting you or by having their attack blocked/parried; tags last 5 s. Gain: 60% of damage taken/blocked/parried with 1 extra tag, 80% with 2, 90% with 3. Parry gives the most, damage the least; bashes give a flat 30. Perfect dodges give a little; bleed gives none. Heroes with more HP need more to fill. Activation: 100 ms startup, 900 ms auto-parry. Then 7.5 s: 120 HP shield, +30% damage, full and infinite stamina, super armor (still guard-breakable), guard breaks ignore guard-break immunity, light attacks become uninterruptible | **Meter from defence, only when outnumbered, stalls rather than wins.** Revenge used to also give damage reduction (removed as redundant with the shield); and 1v1 gain was removed in a later season. Activation was made non-interruptible by emotes in patch 1.05 | For Honor Wiki: Revenge; [[Death and Execution Animations]] |
| TSB | **Burst** (anti-team) per character | Each character has a burst that hits all nearby enemies and allows a combo extension; e.g. the default burst deals 10% + 7% and knocks everyone back in random directions. Ragdoll recovery gives 0.5 s stun immunity | A **built-in area escape** in every kit. Random knockback directions split up the gankers | TSB Wiki: Basic Combat |
| TSB ranked 2v2 | Team rules | 2 lives each; team loses when both members are out; friendly fire on; teammates can't pick the same character (one gets switched) | **No duplicate kits** in team modes keeps comps varied | TSB Wiki: Gamemodes, Ranked |
| JJS duels | Lives pool | 3 lives in 1v1, **5 for 2v2** and larger; most lives left wins on time; ranked 2v2 allows FF | A **shared team pool** lets a strong player cover a weak one | JJS Wiki: Gamemodes |
| JJS team events | One-life team deathmatch; a juggernaut mode where the boss's HP scales with player count | — | The juggernaut is a boss problem ([[Multiplayer Boss Scaling and Aggro]]) | JJS Wiki: Gamemodes |
| Deepwoken (open world) | Combat tag count, Lone Warrior talent, ally rules | The PvP tag shows how many players tagged you; Mark of the Lone Warrior: +5% damage per combat tag if the opponent has as many or fewer tags; void threshold drops 5% per extra tag (down to 40% HP at 8 tags) | **Show the outnumbering**, and give a small, transparent buff to the side being ganged | Deepwoken Wiki: Combat Tag, Lone Warrior |
| Mordhau (large team fights) | No comeback mechanic found on the pages read; team damage 50%; teammates in the way are a real risk | Spectate order: party and friends on your team first, then your team, then enemies | Outnumbered players survive by **positioning** and by allies' swings hitting each other | Mordhau Wiki: Perks, Patch 21 |

### 3.1 Our comeback tool: "Resolve" [Ours]

| Rule | Value | Why |
|---|---|---|
| Who gains | Only a player whose hostile tag count is higher than the tag count of the enemy they hit or are hit by (For Honor rule). A tag = an enemy hit you or had an attack blocked, parried or dodged by you in the last 5 s | 2v2 split into two 1v1s gives no Resolve; 2v1 does |
| Gain sources | Parry 100%, block 60%, perfect dodge 40%, damage taken 30% (of the damage, as % of max HP) | Defence-weighted: you earn it by holding out, not by eating combos |
| Gain multiplier | +1 tag: ×0.6, +2: ×0.8, +3 or more: ×0.9 | For Honor ladder |
| Fill | 100 points; ~2 parries + a few blocks under 2v1 pressure **[Computed, our values]** | |
| Activation | 0.1 s startup, 0.6 s parry-all window (shorter than For Honor's 0.9 s for our faster game), radial push that knocks attackers back 10 studs | Breaks the lock and the flank in one move |
| State | 5 s: control immunity (no stun, no grab), +15% damage, posture regen ×2. **No shield** at first; add one if playtests show the activation is just a delay | Our damage is fast; +30% plus a shield risks turning 2v1 into a 1v1 win |
| Decay | Starts 5 s after the last hostile tag; 20%/s | For Honor-style; can't bank it for later |
| Visible | Glow and a sound on activation; enemies see the bar fill on the target's nameplate | Revenge was made visible in a later season because invisible meters felt unfair (For Honor Wiki trivia) |

Resolve and TSB-style bursts overlap. Pick one per mode: **Resolve for open world and 3v3**, a **burst on long cooldown** for battleground-style FFA servers. **[Ours]**

## 4. Healing and support roles

| Rule | Value / reference | Why |
|---|---|---|
| Heals are small and slow | HoT over 3–5 s, cancelled by taking a hit; burst heals ≤15% max HP on 30+ s cooldowns **[Ours]** | A healer that out-heals a combo makes team fights unwinnable |
| No healing during hitstun | Heals queued until the target's `StunUntil` passes **[Ours]** | Stops "pocket healer" erasing a landed combo |
| Shields over heals | Shields absorb a fixed amount for a few seconds | Shields are readable (visible bar) and expire; heals inflate HP pools |
| Anti-heal | A "wound" debuff: −40% healing received (League's Grievous Wounds is 40% [Wiki, legacy Fandom]) | The counterplay to a healer |
| In-combat regen | Reduced while combat-tagged (Deepwoken slows natural regen and campfire healing; in PvP it only heals from knocking players [Wiki]) | Fights end; nobody regens out of a 2v1 |
| Support roles that aren't heals | **Peel** (push enemies off an ally), **rescue** (carry a knocked ally, [[Carry Grip and Execute]]), **cleanse** (end one debuff), **buff** (damage or speed, capped 1.5× like the vault's damage-buff cap in [[Status Effects]]), **zone** (area denial) | These keep team play deep without healing inflation |
| Credit | Heals and peels within the last few seconds count as assists (LihFolk: non-damage contributions as zero-damage ledger entries) | Supports need rewards too |

## 5. Team compositions [Ours]

Roles come from the kit archetypes in [[Ability Kit Design Principles]] and [[Kit Structures in TSB JJS and Deepwoken]].

| Role | Team job | Example kit traits |
|---|---|---|
| Starter / rushdown | Opens the focus target | Fast gap-closer, true-combo starters |
| Controller | Locks or splits | Launchers, roots, area pulls (all through DR) |
| Zoner | Denies space, punishes clumps | Projectiles, delayed AoE |
| Peel / support | Saves the focused ally | Push, carry, shields, cleanse |

| Comp rule | Value |
|---|---|
| Duplicate kits | Not allowed in ranked team modes (TSB does the same [Wiki]) |
| Team-mode balance | Re-check AoE and control moves: in [[Power Budget and Kit Balancing]], count AoE value × expected targets (≈1.5 in 2v2, ≈2 in 3v3 **[Ours]**) |
| Lives | Shared pool (JJS style) for casual; per-player lives for ranked so a carry can't hide a weak player forever |
| Revive | Knocked → carry/rescue in open world and 3v3; no revive in 1v1-style 2v2 |

## 6. Spectating teammates

| Rule | Value | Source |
|---|---|---|
| Order | Party/friends on your team → your team → (casual only) enemies | Mordhau Patch 21 [Wiki] |
| Info | Ranked: dead players see only what their team sees (no enemy cooldown UI, no enemy nameplates through walls) | Anti-ghosting **[Ours]** |
| Chat | Dead players can chat with their team (they'll use Discord anyway), but not with the living enemy team | **[Ours]** |
| Camera | `Camera.CameraSubject` set to the teammate's Humanoid; re-evaluate when anyone's role attribute changes | LihFolk: Arena Rounds with Teams and Spectating End to End |
| Cinematics | Ultimate cameras play for spectators too, or are skipped consistently | [[Multiplayer Cinematics and Fairness]] |
| HUD | Teammate's HP, posture, cooldowns and Resolve bar while spectating | [[Combat HUD Design]] |

Spectating is client-only (camera subject) and needs no remotes beyond the round state the server already replicates.

## 7. Our defaults per mode [Ours]

| Mode | Players | Friendly fire | Control budget | Comeback | Lives / death | Leaving |
|---|---|---|---|---|---|---|
| Ranked 2v2 | 4 | 50% damage, no ally stun | On | Burst on 60 s cooldown | 2 per player | Loss + leave strike ([[Ranked Integrity - Smurfs Leavers Boosting]]) |
| Ranked 3v3 | 6 | 50% damage, no ally stun | On | Resolve | Knock + rescue; 1 life | Loss |
| Casual team arena | up to 12 | Off | On | Resolve | Respawn 5 s | None |
| Open world | server | Party/guild allies off; others hostile | On | Resolve | Knock → carry/grip ([[Carry Grip and Execute]]) | Combat-log rules ([[Combat Tagging and Combat Logging]]) |
| Battleground FFA | 15–25 | n/a | On | Burst | Respawn | None |

## Common mistakes
- Testing combat only in 1v1. Every infinite and every unfair lock shows up in 2v1 first.
- Comeback mechanics that **win** fights instead of stalling them. Outnumbered players then beat coordinated teams, and teams feel punished for working together.
- Comeback meters that fill in 1v1 or in even fights. For Honor removed 1v1 gain.
- Invisible meters. For Honor added indicators after players complained.
- Peel tools missing from kits, so the only answer to focus fire is to already be winning.
- Big heals with no anti-heal and no hitstun rule; team fights never end.
- Allowing duplicate kits in ranked teams, so one strong kit fills every slot.
- Spectators seeing enemy information their team can't (ghosting).
- Off-screen attacks with no indicator. Defenders feel cheated by hits they couldn't possibly see.
- Balancing AoE in 1v1 and shipping it in 3v3.

## Checklist
- [ ] Victim-keyed combo and control budget in place; two-attacker tests pass.
- [ ] Soft lock-on with instant swap; "locked on you" indicators; off-screen attack arrows.
- [ ] One peel move per kit.
- [ ] Comeback tool chosen per mode (Resolve or burst), gated on being outnumbered, visible to all.
- [ ] Healing rules: small, slow, not during hitstun; anti-heal debuff exists.
- [ ] Team-mode rules table: FF, lives, revive, duplicates, leaving.
- [ ] Spectate order team-first; ranked spectators see only team info.
- [ ] AoE re-budgeted for expected targets in team modes.

## Sources
- [For Honor Wiki: Revenge](https://forhonor.fandom.com/wiki/Revenge) (tags, 5 s tag duration, 60/80/90% gain, 900 ms auto-parry, 7.5 s state, 120 HP shield, +30% damage, decay when out of lock, history of changes; read via api.php on 2026-11-05)
- [TSB Wiki: Basic Combat](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Basic_Combat) (Burst anti-team, ragdoll and 0.5 s stun immunity); [Gamemodes](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Gamemodes) and [Ranked](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Ranked) (2v2 lives, FF, no duplicate characters)
- [JJS Wiki: Gamemodes](https://jujutsu-shenanigans.fandom.com/wiki/Gamemodes) (lives 3/5, ranked 2v2 FF, team events)
- [Deepwoken Wiki: Combat Tag](https://deepwoken.fandom.com/wiki/Combat_Tag) and [Lone Warrior](https://deepwoken.fandom.com/wiki/Lone_Warrior) (tag count, +5% per tag, void threshold per tag, regen while tagged)
- [Mordhau Wiki: Patch 21](https://mordhau.fandom.com/wiki/Patch_21) (spectate order) and [Perks](https://mordhau.fandom.com/wiki/Perks) (team damage)
- [League of Legends Wiki (legacy Fandom): Grievous Wounds](https://leagueoflegends.fandom.com/wiki/Grievous_Wounds) (−40% healing; may lag the current official wiki)
- LihFolk Vault V2: Arena Rounds with Teams and Spectating End to End (CameraSubject spectating, role attributes); Kill Credit, Assists, Kill Feed and Death Recaps (non-damage assists)

Related: [[Crowd Control Diminishing Returns]] · [[Friendly Fire and AoE Rules]] · [[Combat Tagging and Combat Logging]] · [[Multiplayer Boss Scaling and Aggro]] · [[Stun Hitstun and Knockback]] · [[Launchers and Air Combo System]] · [[Status Effects]] · [[Combat Systems MOC]]

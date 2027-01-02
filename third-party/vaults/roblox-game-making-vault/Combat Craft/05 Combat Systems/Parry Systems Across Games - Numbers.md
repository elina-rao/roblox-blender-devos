---
tags: [combat, parry, deflect, block, just-defend, frame-data, reference, comparison]
source_confidence: mixed, labelled per row (official patch notes and SmashWiki are high; wiki tables without a stated method are medium; forum posts and guides are low). SuperCombo and Dustloop figures come from search excerpts because both sites blocked automated reading.
updated: 2026-11-05
---
# Parry Systems Across Games - Numbers

> [!tldr]
> - **Action games cluster around a 200 ms parry window.** Sekiro deflect (about 12 f at 60 fps), the Elden Ring buckler (6 f at 30 fps), the SF6 Drive Parry (12 active frames) and For Honor (opens 300 ms before impact, closes 100 ms before) all land near **0.2 s**. Mordhau is wider at about 333 ms.
> - **"Perfect" tiers are tiny.** They run 33–117 ms: SF6 Perfect Parry 2 f, Strive Instant Block 2 f, Smash Ultimate parry 5 f, Garou Just Defend about 7 f, SF3 ground parry 10 f. These games run with 1–3 frames of netcode delay. **Roblox games can't use windows this small.**
> - **Roblox games go wide:** Blade Ball and Combat Warriors use about 0.5 s and Arcane Odyssey about 0.25 s. All of them pair that with a **heavy whiff penalty**: 1.5–3 s of lockout or stun.
> - **Window ≈ 30% of the time you commit.** SF6 is 12 active frames out of 45 total, the Elden Ring buckler 6 of 21, SF3 ground parry 10 of 33 (window plus lockout), Mordhau about 333 of 950 ms. A parry that covers much more than a third of its commitment is spammable.
> - **A successful parry almost always refunds the cost.** Deepwoken resets the cooldown, Sekiro clears the spam penalty, SF6 gives the Drive gauge back, Combat Warriors recharges in about 1 s, and Absolver gives stamina back. Spam costs you; skill gets paid back.
> - **Every strong parry has a hard counter that isn't timing.** SF6 parry loses to throws (Punish Counter), SF3 can't tech throws while a parry window is open, Garou Just Defend doesn't stop throws, Sekiro perilous attacks can't be deflected, and Smash allows one parry per shield release, so multi-hits beat it.

Confidence: **H** = official patch notes, the developer, or a wiki page with a stated method · **M** = a community wiki table or several guides that agree · **L** = one guide, a forum post or a search excerpt · **Derived** = my arithmetic. 1 frame at 60 fps = 16.7 ms; at 30 fps = 33.3 ms.

## 1. The big table

Windows are in ms (frames in brackets). "Whiff cost" is what a press that catches nothing costs you.

| Game · mechanic | Startup | Active window | Whiff cost | Reward on success | Main counter-play | Anti-spam | Conf. |
|---|---|---|---|---|---|---|---|
| **Sekiro** deflect (tap guard) | effectively instant | **~200 ms (12 f @60)**; current wiki and a TAE animation-data reading agree. Older wiki text says 30 f | No recovery; a normal guard comes out if held | Large posture damage to the enemy. Chained deflects deal more each. Enemy deflects don't hurt Wolf's posture | Delayed swings, perilous attacks (thrust, sweep, grab) that need Mikiri, jumps or dodges | **Window shrinks with each recent press, to 4 f minimum and 0 f if mashed. Resets after 30 f idle or on a successful deflect** | M |
| **Sekiro** guard (hold) | instant | n/a | — | None; Wolf takes posture damage | Same | — | M |
| **Elden Ring** Buckler Parry | 3 f @30 (100 ms) | **6 f (200 ms)** | 12 f recovery (400 ms); 700 ms total | Riposte (critical). Some bosses need 2–3 parries | Delayed boss swings; early/late = partial guard with big stamina loss | Recovery only | M |
| Elden Ring medium shield, fist, thrusting sword | 4 f (133 ms) | 6 f (200 ms) | 13 f (433 ms) | Riposte | Same | Same | M |
| Elden Ring curved sword | 3 f | 4 f (133 ms) | 14 f | Riposte | Same | Same | M |
| Elden Ring Golden Parry | 4–5 f | **3 f (100 ms) since 1.12** (was 6 f, undocumented nerf) | 16 f | Riposte, longer reach | Same | Same | M |
| Elden Ring Storm Wall vs projectiles | 0 f | 10 f (333 ms) | 13 f | Deflects projectile | — | — | M |
| Elden Ring Guard Counter | after a block | Input window unpublished | — | Fast, high stance-damage heavy | — | Needs a block first | M (mechanic) |
| **Dark Souls 3** buckler / parry shields | ~8–9 f | 10–12 f (fps basis unstated) | Parry shields slightly longer than the dagger | Riposte | Parry dagger starts later, so you have to predict | Recovery | L–M |
| DS3 medium shields | ~12 f | 4–6 f | — | Riposte | — | — | L |
| **For Honor** parry (heavy into the attack) | Parry is instant; guard switch 100 ms | **Opens 300 ms before impact, closes 100 ms before (~200 ms)** | Parry animation about 800 ms; parrying too early always opens you up (2017) | Light parried: guaranteed attack ≤900 ms (usually a heavy). Heavy parried: ≤600 ms (usually a light) (S5, 2018) | Feints, soft feints into guard break, bashes, hidden first 100 ms of every attack (2020) | Whiff exposes you. Stamina penalties on parry and block were removed in 2020 | H (rewards) / M (window) |
| For Honor deflect (dodge-timed) | ~100 ms | Narrower than parry vs side attacks | Dodge recovery 633–800 ms | Hero-specific punish | — | — | L–M |
| For Honor guard-break counter | — | 200 ms (2017), 300 ms (later patch) | GB lands | Escapes GB, including post-parry punishes | — | — | M |
| **Mordhau** parry (right click) | instant | **~333 ms ("a third of a second")** | Window + recovery = **950 ms** after one patch (window −15 ms, recovery +10 ms). Recovery +25 ms in patch 16 and again in patch 22 "to reduce double parries" | Riposte: faster, can't be feinted or interrupted (can be chambered) | Feints, morphs, drags/accels, chambers | Recovery on whiff plus stamina; low stamina + parry = disarm | M (window) / H (deltas) |
| Mordhau chamber (attack into an attack, same direction) | windup of your attack | Strike/stab chamber windows equalised in patch 22; riposte chamber = whole windup | Costs extra stamina (cleaver/dagger 15→20) | Your attack wins | Feints | Stamina | H (deltas) |
| **Chivalry 2** block (hold) + riposte | — | Block is held, not timed | Stamina drains while held; a blocked hit drains ⅓ of weapon base damage | Riposte within ~0.5 s of the block gives ~0.5 s frontal auto-parry | Feints (once per attack), morphs | Stamina; out of stamina = weapon dropped | M |
| Chivalry 2 counter (attack after the enemy releases) | your windup | Between enemy release and impact | Eat the hit | No stamina loss, ~0.5 s auto-parry that extends if hit | Feinted counters | — | M |
| Chivalry 2 wrong-direction forgiveness | — | 0.10 s | — | Still blocks and allows a riposte (2.2.3) | — | — | H |
| **SF6 Drive Parry** | 1 f | **12 f (200 ms) since S2**; was 8 f in S1 | **33 f recovery (45 f total, 750 ms) since S2**; was 29 f | Normal parry: less pushback, no advantage over block, gauge back | Throws (always Punish Counter), delays, Drive Rush pressure | 0.5 Drive bar on use plus drain while held; whiff is punishable | M (S2 data from a pre-patch stream) |
| **SF6 Perfect Parry** | — | **First 2 f (33 ms)** | as above | Screen freeze, near-instant recovery, but the punish combo gets **+50% damage scaling** | Since S3: needs the correct guard direction, and is harder vs Drive Rush attacks | Wrong direction still gives some gauge | M / H (S3 rules) |
| **SF3 3rd Strike** ground parry | 0 | **10 f (167 ms)** tapped, 6 f if held | **23 f before you can parry again** | Parrier gets 16 f free (block or parry again); attacker frozen 2–4 f longer. No chip, meter gain | Throws (can't tech while a parry window is open), multi-hits, red parry needs 2–3 f | Lockout, and holding shrinks the window | M |
| SF3 anti-air / air parry | 0 | 5 f / 7 f | 18 f / 20 f lockout | Same | — | — | M |
| SF3 red parry (after blocking) | 0 | 3 f vs normals, 2 f vs specials (Retro XP says flat 2 f) | — | Same | — | — | M / disputed |
| **Garou** Just Defend | 0 (block input) | **~7 f (117 ms)** | Normal block | Blockstun −2 f, health recovered (scales with hit), no guard-crush meter, no chip, can guard-cancel into super | Throws and command grabs | It's a timed block, so a miss is just a block | M |
| **GG Strive** Instant Block | 0 (block input) | **2 f (33 ms)** | Normal block | No defender pushback, double Tension on block, no chip, no R.I.S.C. | Frame traps, throws | None needed | M |
| GG Xrd Instant Block | 0 | 8 f (133 ms) | Normal block | +1000 Tension Pulse, shorter blockstun | — | — | M |
| GG Strive Faultless Defense | 0 | Held, no timing | Drains Tension while held and per hit | More pushback, no chip | Throws, running out of Tension | Gauge | M |
| GG Xrd Blitz Shield | 1 f | — | Costs 25% Tension | Refund 12.5% (base Xrd) or 10% + Burst (Rev 2) | — | Gauge | M |
| **Smash Ultimate** parry (shield release) | Shield held ≥3 f first | **First 5 f (83 ms) of the 11 f shield drop** | **11 f shield drop** | vs melee: no shield stun, intangible, act 3 f sooner than the attacker (14 vs 11 extra hitlag). vs projectiles: worse than a normal shield | Multi-hits (**one parry per shield release since 3.0.0**), grabs, delays | One parry per release | H |
| Smash Melee powershield | — | First 4 f of shield (2 f vs projectiles) | — | Reflects projectiles; more pushback vs hits | — | — | H |
| **Absolver** parry | Instant (Faejin front parry 16 f after 1.30) | **5 f** (7→5 in 1.11, matched to absorb) | Whiff mostly blocks parrying again (forum) | Attacker stun 14 f (was 19→16→14). Stamina bonus 30 (cost 15) | Feints (feint-into-parry bug fixed), quadrant (directional since 1.08) | After any successful defense you can't dodge or attack right away (1.16) | H (patch notes, fps basis assumed 60) |
| **Hellish Quart** | — | No discrete parry. Guard is automatic and physics-based | — | Depends on blade angle, mass, speed | Fast combos, sidesteps, hooks; overblocking lets cuts through | Physics | H (mechanic) / no numbers |
| **Deepwoken** parry | on press | **Unpublished; inferred ~0.2 s** | **1.2 s cooldown** | Cooldown reset, 0.45 s auto-parry (patch; wiki still says 0.3), attacker parry stun ~0.4 s | Feints, mantra cancels, guard-break moves, delays | Cooldown | see [[Deepwoken Parry Feint and Posture Numbers]] |
| **Blade Ball** parry | on press | **500 ms** shield | **2 s cooldown** if the ball doesn't arrive (a 2023 article says 1 s) | Ball redirected toward your aim, slightly faster | Ball speed rising each parry; clashes at close range | Cooldown | M |
| **Combat Warriors** parry | on press | **~0.5 s** | **~1.5 s self-stun plus ~3 s recharge** | Attacker stunned (3 s on the Parry page, 1.75–2 s elsewhere), parry recharges in ~1 s | Baiting | Whiff stun | M |
| **Arcane Odyssey** parry | on press | **0.25 s**, tagged "verify" | — | 90% less damage, no poise damage, attacker knocked back and stunned, energy back | — | **Window shrinks with spam** | L–M |
| **Rogue Lineage** perfect block | block raise | "Exact moment" | — | Cancels the hit, attacker briefly open | Baiting the raise | **3 s lockout from raising the block** | M |
| **Type Soul** parry | — | **Unpublished** ("very short" in guides) | — | Parry stun, also applies to hyper-armor moves (update log) | Block-breaking, unblockable moves, counter stances | — | L |
| **Jujutsu Shenanigans** perfect block | — | Per move, unpublished | — | 5% awakening vs marked targets | Endlag on block tuned in 0.1–0.3 s steps | Holding block "searches" for the next window (a buffer) | M (patterns only) |

## 2. Patterns worth stealing

| Pattern | Who | Why it works |
|---|---|---|
| Window ≈ ⅓ of the commitment | SF6, Elden Ring, SF3, Mordhau | A guess has to be right about a third of the time to break even, so pressing has to be a decision |
| Shrinking window on repeated presses | Sekiro, Arcane Odyssey, SF3 (holding = 6 f instead of 10 f) | Punishes mashing without punishing a single honest miss |
| Refund on success | Deepwoken, Sekiro, SF6, Combat Warriors, Absolver | Reading a string pays; only guessing costs |
| Two tiers (normal + perfect) | SF6, Sekiro (disputed), GG (IB vs block), Garou | Low skill floor, high ceiling. Only works when the perfect tier can be *seen* and isn't too lethal (SF6 added +50% scaling and the direction rule in S3 because it was) |
| Non-timing hard counter | SF6 throws, Sekiro perilous, Garou throws, Smash multi-hits, Deepwoken guard-break | Keeps the parry from being the answer to everything |
| Parried-attacker stun sized to give *exactly one* punish | For Honor (≤900 / ≤600 ms rule), Absolver (14 f), Deepwoken (~0.4 s) | A clear reward without a free combo; designers can reason about it |
| Hide the start of every attack | For Honor 2020 (first 100 ms hidden) | Moves defense from reaction to reads when reaction parries were too strong |

## Disagreements

| Point | Side A | Side B | Verdict |
|---|---|---|---|
| Sekiro deflect window | Current Fextralife and a TAE animation reading: ~12 f (0.2 s), min 4 f | Older wiki text: 30 f default, min 7 f; one player measured 400 ms+ | Use 0.2 s; nobody published a param dump |
| Sekiro "perfect deflect" | Some players: the golden spark means tighter timing | Others: it depends on the attack | Unresolved; don't design around it |
| SF6 Drive Parry | S1: 8 active / 29 recovery | S2: 12 / 33 (from a pre-patch stream, EventHubs) | Check the in-game frame meter |
| SF3 red parry | SuperCombo: 3 f vs normals, 2 f vs specials | Retro XP: 2 f flat | Minor |
| Elden Ring Golden Parry startup | Parrying table: 4 f | Skill page: active frames 5–8, so startup 5 | Minor |
| DS3 buckler | 12 active (one poster) | 10 from frame 9 (Fextralife) / 10.1 (another poster) | ~10–12 f, fps unknown |
| For Honor GB counter | 200 ms (patch 1.05) | 300 ms (patch 2.1.1) | Later value likely current |
| Combat Warriors success stun | 3 s (Parry page) | 1.75–2 s (Keybinds page, a guide) | Shorter is likely newer |
| Blade Ball whiff cooldown | 2 s (wiki) | 1 s (2023 article) | Wiki is newer |
| Deepwoken auto-parry | Wiki Combat Mechanics (Oct 2026): 0.3 s | Patch 21 Mar 2026: 0.45 s | Patch wins (see the Deepwoken note) |
| Mordhau window | Wiki: ~333 ms | An unsourced "600 ms" | 333 ms |
| Unattributed "Exhausted 2.0" SteamDB note (parry 400→350 ms, recovery 650→350 ms, riposte input 150→400 ms) | Attributed to Chivalry 1, Mordhau or Chivalry 2 by different searches | — | **Not used** until the game is identified |

## Common mistakes
- Copying a 2-frame "perfect" window from a fighting game. Those games have 1–3 frames of input delay and rollback. At Roblox ping a 33 ms window is a coin flip.
- Copying Blade Ball's 500 ms window without its 2 s whiff cooldown, or Combat Warriors' 0.5 s without the 1.5 s self-stun. The big window only works because missing is expensive.
- Reading a parry's *total* animation (For Honor's 800 ms, Mordhau's 950 ms) as its window.
- Mixing 30 fps (FromSoftware) and 60 fps (fighting games) frame counts in one spreadsheet.
- Trusting one wiki row without a date. Elden Ring nerfed Golden Parry without patch notes; Deepwoken's wiki lags its patches.
- Making the perfect tier invisible. SF6 and Sekiro show a distinct spark and sound; players learn from it.

## Checklist
- [ ] Every number in our data table cites a row here, or is marked as our own choice.
- [ ] Window ÷ (startup + window + whiff recovery or cooldown) is about 0.25–0.35, or there's a refund rule that justifies more.
- [ ] Success refunds the cost (cooldown, stamina, gauge).
- [ ] At least one non-timing counter (throw, guard-break, perilous, multi-hit rule).
- [ ] Parried-attacker stun sized for one punish, written down as a time.
- [ ] Values chosen via [[Choosing Parry and Feint Values for Roblox]].

## Sources
- Sekiro: [Fextralife: Deflection](https://sekiroshadowsdietwice.wiki.fextralife.com/Deflection) · [Nexus article on deflect timing from TAE data](https://www.nexusmods.com/stellarblade/articles/199) (seen as a search summary; 403) · [Nexus: Sekiro deflect window mod](https://www.nexusmods.com/sekiro/mods/1374) · [Nexus: mod 1129 (deflect frames on hitbox frames)](https://www.nexusmods.com/sekiro/mods/1129) · [r/Sekiro thread on deflect spark](https://lr.sudovanilla.org/r/Sekiro/comments/b9hlhu/lesser_known_aspect_of_the_deflect_system/ek6nruc/)
- Elden Ring: [wiki.gg: Parrying](https://eldenring.wiki.gg/wiki/Parrying) · [Skill: Golden Parry](https://eldenring.wiki.gg/wiki/Skill:_Golden_Parry) · [Guard Counter](https://eldenring.wiki.gg/wiki/Guard_Counter) · [PCGamesN: patch 1.17](https://www.pcgamesn.com/elden-ring/patch-notes-1-17-tarnished-pack-dlc)
- Dark Souls 3: [Steam discussion: parry frames](https://steamcommunity.com/app/374320/discussions/0/1488861734093515248) · [Fextralife: Parry](https://darksouls3.wiki.fextralife.com/Parry)
- For Honor (Ubisoft): [Season 5 core fight update](https://www.ubisoft.com/en-us/game/for-honor/news-updates/1ZO1qG5mqCaURiMFVgwlJl/season-5-core-fight-update) · [Public test meta changes (2017)](https://www.ubisoft.com/en-us/game/for-honor/news-updates/1IZoiczWorTTTsrEYprgzR/public-test-meta-changes) · [Testing Grounds fight system improvements (2020)](https://www.ubisoft.com/en-au/game/for-honor/news-updates/66WvNXYWFKSpanlTv5rXBQ/testing-grounds-fight-system-improvements) · [Y9S2 Testing Grounds](https://www.ubisoft.com/en-us/game/for-honor/news-updates/48J9Wz5FZviNr9w1zitiTT/y9s2-testing-grounds) · [Community frame guide v6 (Pastebin)](https://pastebin.com/EsyHF2Ca)
- Mordhau: [patch 16](https://www.allpatchnotes.com/mordhau-16-patch-notes-hotfixes) · [patch 22](https://allpatchnotes.com/g/mordhau/unreal-engine-upgrade-new-skins-in-patch-22) · [patch 14 combat changes](https://allpatchnotes.com/g/mordhau/combat-changes-optimizations) · [SteamDB patch note 5209020](https://steamdb.info/patchnotes/5209020) · Mordhau Fandom wiki (search excerpt)
- Chivalry 2: [wiki.gg: Combat (Chivalry II)](https://chivalry.wiki.gg/wiki/Combat_(Chivalry_II)) · [wiki.gg: Weapons](https://chivalry.wiki.gg/wiki/Category:Weapons_(Chivalry_II)) · patch 2.2.3 (mp1st mirror), 2.0.1, 2.6.0
- SF6: [EventHubs: Drive Parry frame data S2](https://www.eventhubs.com/news/2024/may/20/frame-data-parry-sf6-s2) · [EventHubs: Season 3 patch notes](https://www.eventhubs.com/news/2025/jun/03/street-fighter-s3-patch-notes) · [Infil: SF6 beta write-up](https://words.infil.net/w03-sf6beta-p3.html) · SuperCombo SF6 (search excerpts)
- SF3, Garou, Guilty Gear: SuperCombo and Dustloop pages (search excerpts; blocked) · engineered.at SF3 notes · Retro XP · HG101 (Garou)
- Smash: [SmashWiki: Perfect shield](https://www.ssbwiki.com/Perfect_shield)
- Absolver: [Fextralife: Patch Notes](https://absolver.wiki.fextralife.com/Patch+Notes) · [Absolver 1.30 balance patch](https://absolvergame.com/news/absolver-130-balance-patch-is-live) · [Critical Points: Absolver impressions](https://critpoints.net/2017/08/29/absolver-impressions/)
- Hellish Quart: [Presskit](https://www.hellishquart.com/presskit) · [Steam discussion](https://steamcommunity.com/app/1000360/discussions/0/7128707542442269327) · [GOG forum request for active parry](https://gog.com/forum/hellish_quart/please_make_parrying_active_not_automatic)
- Roblox (Fandom wikis read through the MediaWiki API, 5 Nov 2026): [Blade Ball: Ball](https://bladeball.fandom.com/wiki/Ball) · [Combat Warriors: Parry](https://combat-warriors.fandom.com/wiki/Parry) · [Arcane Odyssey: Guarding](https://roblox-arcane-odyssey.fandom.com/wiki/Guarding) · [Rogue Lineage: Block](https://rogue-lineage.fandom.com/wiki/Block) · [Type Soul: Update Logs](https://type-soul.fandom.com/wiki/Update_Logs) · [Jujutsu Shenanigans update logs](https://jujutsu-shenanigans.fandom.com/wiki/Update_Log/V1.60_to_V1.51)

Related: [[Feint and Mix-up Design Across Games]] · [[Anti-Spam and Whiff Penalties]] · [[Choosing Parry and Feint Values for Roblox]] · [[Block Parry and Posture]] · [[Deepwoken Parry Feint and Posture Numbers]] · [[Ping and Parry Fairness]] · [[Combat Systems MOC]]

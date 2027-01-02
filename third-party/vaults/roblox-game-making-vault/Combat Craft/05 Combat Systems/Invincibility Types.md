---
tags: [combat, invincibility, iframes, intangibility, throw-invulnerable, projectile-invulnerable, counters, ragdoll-immunity, wake-up, move-data, server-authority]
source_confidence: medium (fighting-game invincibility types from Infil's glossary; intangible vs invincible from SmashWiki; Deepwoken i-frames, counters and Ghost from the wiki via the MediaWiki API on 2026-11-05; TSB and JJS counters and armor tags from their Fandom wikis via the API, community-edited and possibly dated; the per-kind deadline model and numbers are ours; the contact rows ran under Lune, nothing ran in Studio)
updated: 2026-11-05
---
# Invincibility Types

> [!tldr]
> - "I-frames" are really **three deadlines**, one per hit kind: **strike**, **throw** and **projectile**. A roll that is strike-invulnerable but throwable, or a dash that passes through projectiles but eats a punch, is one row of data, not a special case. Full invincibility = all three.
> - Separate **damage invulnerability** (hits do nothing) from **control immunities** (you still take damage but can't be stunned, grabbed, ragdolled or knocked back). TSB's evasive and our post-combo immunity are control immunities; a dodge is damage invulnerability.
> - **Intangible vs invincible** matters on the server. **Intangible**: the hitbox passes through and the victim is **not** added to the move's already-hit set, so a lingering hitbox can still hit after the window ends (Smash). **Invincible**: contact registers (hit-stop, a "ting" cue), no damage, and the victim **is** marked as hit. Pick per window.
> - **Counters are not invincibility.** A counter stance (TSB Prey's Peril and Split Second Counter, JJS Manji Kick, Deepwoken Prediction) resolves like a parry: in the stance window, a matching hit triggers the counter instead of landing. Put it next to parry in the resolve order, with its own kind filter.
> - Every invulnerable window has a **visible cause** (roll pose, wake-up, a counter stance pose) and a **cost** (cooldown, stamina, long whiff recovery). Invisible invulnerability reads as a desync.

Labels: **[Docs]** · **[Wiki]** · **[Ran]** executed under Lune here · **[Ours]** · **[Rule of thumb]** · **[Unverified]**.

## 1. The types

| Type | Beats | Loses to | Fighting-game reference (Infil glossary) **[Wiki]** | Our uses |
|---|---|---|---|---|
| **Full invincible** | Strikes, throws, projectiles | Nothing during the window; recovery after | Reversals (invincible moves used to escape pressure), usually costly or unsafe | Perfect-dodge frames, get-up frames, ultimate start-up before the cinematic |
| **Strike invulnerable** | Strikes (projectiles depending on game) | Throws | Rare; used when designers want a move to lose to throws | Normal roll and side dash ([[Dodge Dash and I-frames]]) |
| **Throw invulnerable** | Throws | Strikes | Common on moves that leave the ground; makes close-range attacks safe from defensive throws | Hitstun and blockstun plus 0.1–0.15 s, post-grab immunity ([[Grab Escapes Techs and Edge Cases]]) |
| **Projectile invulnerable** | Projectiles | Strikes and throws | Strong for going through a fireball from a bad range | Gap-closers built to answer zoning ([[Projectiles in Melee PvP]]) |
| **Partial (body region)** | Hits aimed at one region | Hits elsewhere | "Low profile" ducks under mid hits; Smash has head-only intangibility on some anti-airs **[Wiki]** | Anti-air uppercuts (upper body), slides (high attacks). Model as a tag test (`HitsHigh`), not as a hurtbox swap, unless you already have hurtboxes ([[Hitboxes vs Hurtboxes and Reach]]) |

Deepwoken examples **[Wiki]**: the base roll gives i-frames and a roll cancel keeps them until the feint; the **Ghost** talent gives a few seconds of i-frames after a successful dodge; some resonances grant invisibility plus i-frames; NPCs ragdoll for 5 s after an assassination. The wiki's own definition is just "invincible to damage", with no per-kind split, so we can't tell from the wiki whether Deepwoken rolls are throwable **[Unverified]**.

## 2. Control immunities (you still take damage)

| Immunity | What it blocks | Reference | Our default **[Rule of thumb]** |
|---|---|---|---|
| Stun immunity | Hitstun from hits | TSB Blade Master described as stun-immune in one tier list **[Unverified]**; our post-combo `StunImmuneUntil` ([[Stun Hitstun and Knockback]]) | 1.0 s after a combo cap or hard CC |
| Ragdoll immunity | Moves that ragdoll you instead hit normally (or hitstun only) | TSB: moves tagged "can hit ragdolled" are the exception, ragdoll cancel/evasive on Q **[Wiki]**; JJS tags moves "bypasses ragdoll" **[Wiki]** | 1.5 s after a ragdoll ends ([[Ragdoll on R6]]) |
| Knockback immunity | Push and launch vectors | Smash knockback-based armor subtracts or ignores knockback **[Wiki]** | During grabs and cinematics only |
| Grab immunity | Throws | Fighting-game throw protection after stun | `GrabImmuneUntil = StunUntil + 0.1–0.15 s`; 1–3 s after a grab |
| Combo immunity | Juggle continuation | Our `ComboImmuneUntil` ([[Combo Scaling Resets and Air Combos]], [[Crowd Control Diminishing Returns]]) | Per the DR budget |

Control immunities answer **lock loops**; damage invulnerability answers **one specific attack**. Treat them as different fields, or you'll end up giving get-up i-frames when you only wanted to stop OTG loops.

## 3. Intangible vs invincible

SmashWiki: intangible characters aren't physically hit, so no hitlag happens, and a long-lasting attack can still hit once intangibility ends. Invincible characters are hit (hitlag happens) but take no damage or knockback **[Wiki]**.

| | Intangible | Invincible |
|---|---|---|
| Contact registered? | No | Yes |
| Victim added to the move's hit set | **No**: a still-active hitbox can hit them after the window | **Yes**: the move is spent on them |
| Hit-stop / feedback | None; the swing visibly passes through (whoosh) | Short hit-stop + a "ting"/deflect spark so both players see it connected and did nothing |
| Use for | Rolls, dashes, get-up | Counter-stance trigger frames, ultimates' invulnerable start-up, "armor-like" invulnerable bosses |

**Implementation:** in the hitbox dedupe ([[Hitbox Design]]), only mark a target as hit when `contact` returns something other than an intangible `Invulnerable`. Carry an `intangible: boolean` on each invulnerable window; the resolver's `Invulnerable` outcome plus that flag decide dedupe and feedback.

## 4. Counters

| Game | Counter | Rules **[Wiki]** |
|---|---|---|
| TSB | Prey's Peril (Hero Hunter) | Guard pose; if hit, drags the attacker into a juggle; reflects projectiles; fails if turned away |
| TSB | Split Second Counter (Blade Master) | Raise the sword; when hit, teleports behind the attacker and slashes; single target plus an unblockable AoE around the victim |
| TSB | Death Counter (Saitama awakening) | 10 s invisible counter, one use per awakening |
| JJS | Manji Kick (Vessel) | 0.6 s window; counters melee with a kick and bullets with a dodge-in |
| Deepwoken | Prediction, Punishment, Equalizer | The wiki's terminology page defines "counters" as moves that negate an attack and retaliate without block, parry or dodge |

How we model a counter: a `counter` window on the move with `vs = { "Strike" }` (or Strike + Projectile), `front` required or not, and an `onTrigger` move id. In `contact`, check it **in the parry slot**: after invulnerability, before block. A triggered counter returns `Parried`-like data (`outcome = "Countered"`), and the server starts the follow-up move with its own armor or invulnerability. Throws beat counters (a counter is a strike answer), which keeps the strike/throw triangle intact.

Counter design rules (from [[Move Roles and Counterplay]] and [[Feint and Mix-up Design Across Games]]):
- Distinct stance pose and sound at start, so the attacker can **stop or feint** (Deepwoken feints exist to bait exactly this).
- A whiffed counter has long recovery and the full cooldown. A counter that fails cheaply is a free parry with a bonus.
- Counters work against **one** attacker. In team fights, the second attacker's hit should land ([[Team Fights and Outnumbered Combat]]).

## 5. Move data and server state [Ours]

```lua
--!strict
-- MoveTypes.luau additions (schema 2, alongside ArmorWindow in [[Armor Types and Hyperarmor]])
export type HitKind = "Strike" | "Throw" | "Projectile"
export type InvulnWindow = {
	from: number, to: number,       -- seconds from cast start
	vs: { HitKind },                -- { "Strike", "Throw", "Projectile" } = full invincibility
	intangible: boolean,            -- true: pass-through, victim not added to the hit set
}
export type CounterWindow = {
	from: number, to: number,
	vs: { HitKind },                -- never includes "Throw"
	frontOnly: boolean,
	onTrigger: string,              -- move id of the counter attack
}
-- HitEvent gains kind: HitKind (default "Strike"); Tag gains "HitsRagdolled", "HitsHigh", "Transcendent"
```

Server state per character (attributes, server-written, deadlines in server time):
- `InvulnStrikeUntil`, `InvulnThrowUntil`, `InvulnProjectileUntil`, plus `InvulnIntangible`.
- `StunImmuneUntil`, `RagdollImmuneUntil`, `GrabImmuneUntil`, `ComboImmuneUntil`.
- Merge overlapping sources with `math.max`, never overwrite: a dodge during get-up invulnerability must not shorten it ([[Combat State Machine]]).
- Cancels clear move-granted invulnerability with the action token, exactly like armor.
- Dodge invulnerability starts at **server receive time**, with the defender-favoured grace from [[Server Validation and Lag Compensation]] and [[Ping and Parry Fairness]].

The pure `Priority.contact` in [[Clashes Trades and Attack Priority]] already takes the three deadlines. Rows that ran: strike-invulnerable victim is still thrown; projectile-invulnerable victim is still hit by a strike; throw-invulnerable victim ignores a throw; the window closing exactly at hit time doesn't protect **[Ran]**.

## 6. Readability

| State | Cue **[Rule of thumb]** |
|---|---|
| Roll / dash i-frames | The pose itself; optional faint afterimage. No glow: rolls are frequent |
| Full invincibility on a reversal or ult start-up | Brief white-gold flash on the body at the start (not the white hit flash, which is reserved) |
| Counter stance | Unique guard pose + a sharp "shing"; on trigger, a freeze and a callout |
| Get-up invulnerability | The get-up animation; no extra VFX ([[Knockdown Get-up and Wake-up Options]]) |
| Control immunity after a combo | Subtle: a short desaturated flicker on the rim, or none, plus the attacker's hits making a "dull" sound instead of the normal impact |
| Hit while invincible | "Ting" spark + small hit-stop (invincible) or a clean whoosh pass-through (intangible) |

Keep these away from the reserved signals: red rim = armor, pale-gold orbiting stars = stun, white flash = hit confirm ([[Status Effect VFX Language]]).

## Common mistakes
- One `IFrameUntil` for everything, so rolls also dodge grabs and grabs become useless against roll spam.
- Marking an intangible victim as hit, so a lingering active window can never catch a late roll.
- Invulnerability that starts from the client's timestamp.
- Overwriting deadlines instead of `max`-merging them.
- Counters that also beat throws, or that work from behind with no facing check.
- Giving get-up i-frames to fix OTG loops when a combo immunity was the right tool.
- Hiding invulnerability: no pose, no cue, so the attacker thinks the server ate their hit.

## Checklist
- [ ] Three invulnerability deadlines per character plus `intangible`; control immunities as separate deadlines.
- [ ] `kind` on every hit event (Strike, Throw, Projectile).
- [ ] Counter windows checked in the parry slot, strike/projectile only, whiff recovery long.
- [ ] Hit-set dedupe skips intangible victims.
- [ ] Deadlines `max`-merged, cleared on cancel, opened at server receive time.
- [ ] Every window has a visible cause and a distinct cue.

## Sources
- Infil, The Fighting Game Glossary (Invincible, Strike Invincible, Throw Invincible, Projectile Invincible, Reversal, Low Profile, Guard Point): https://glossary.infil.net/
- SmashWiki, Intangibility (intangible vs invincible, hitlag, partial and head intangibility): https://www.ssbwiki.com/Intangibility
- SmashWiki, Armor (knockback-based armor): https://www.ssbwiki.com/Armor
- Deepwoken Wiki, Terminology (I-frames, Counter definitions, Ghost) and Combat Mechanics (roll cancel keeps i-frames, assassination ragdoll), MediaWiki API, read 2026-11-05: https://deepwoken.fandom.com/wiki/Terminology_(game) · https://deepwoken.fandom.com/wiki/Combat_Mechanics
- The Strongest Battlegrounds Wiki, Blade Master (Split Second Counter, "can hit ragdolled", "bypasses armor" tags), MediaWiki API, read 2026-11-05: https://the-strongest-battlegrounds.fandom.com/wiki/Blade_Master
- Jujutsu Shenanigans Wiki, Tips & Techs (melee armor on grab moves, abilities lacking armor), MediaWiki API, read 2026-11-05: https://jujutsu-shenanigans.fandom.com/wiki/Tips_%26_Techs
- Vault: [[Kit Structures in TSB JJS and Deepwoken]] (Prey's Peril, Death Counter, Manji Kick, JJS property tags, read from the wikis earlier)
- LihFolk Vault V2: Combat Systems Architecture (dash i-frames 0.40 s vs boss-class attacks, one damage entry point)

Related: [[Armor Types and Hyperarmor]] · [[Clashes Trades and Attack Priority]] · [[Dodge Dash and I-frames]] · [[Grab Escapes Techs and Edge Cases]] · [[Knockdown Get-up and Wake-up Options]] · [[Combat Systems MOC]]

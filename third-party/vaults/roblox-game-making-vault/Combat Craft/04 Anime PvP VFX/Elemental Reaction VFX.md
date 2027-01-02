---
tags: [vfx, elements, reactions, status-effects, readability, pvp, steam, shatter, swirl, roblox, r6]
source_confidence: medium (reaction set and rules from this vault's design notes; Deepwoken steam and freeze behaviour from the wiki; Genshin aura icon and DOS2 cloud behaviour from their wikis; every recipe and timing here is rule of thumb, not yet built or playtested; client sketch UNTESTED)
updated: 2026-11-05
---
# Elemental Reaction VFX

> [!tldr]
> - A reaction is **one short event that replaces two statuses**. Play a 0.15-0.4 s burst, remove both status loops, and leave at most one small lingering effect (the steam cloud). Never layer a reaction on top of the statuses that caused it.
> - **Each reaction needs a shape neither parent has.** Steam is a white billow (fire licks, chill mist sinks), Shatter is angular shards flying out, Swirl is a spiral ring, Conduct is arcs jumping between rods. If the reaction looks like "fire plus ice at once", players can't tell it happened.
> - **Sound carries the confirm.** Every reaction gets a one-shot in the combat priority tier ([[Combat Mix and Priority]]): hiss, glass crack, whoosh-spin, electric snap, wet pop. Only the attacker and the victim hear it at full volume.
> - **Show what's primed, not just what happened.** Up to two small aura pips over the target's bar (Genshin's aura icon idea), read from the server's `Auras` attribute. The attacker can plan the reaction; the victim can see it coming and roll out.
> - **Budget per reaction: about 30 particles, 1 sound, 0.4 s, no new Highlight, no lights.** A steam cloud is the only lingering piece, and it stays thin at the edges so silhouettes stay readable for parries.

Canonical name: `VfxHint` is a `ReactionFx` record in `CombatFx`; see [[Combat Network Protocol]].

Revised 2026-11-05: added §6, which covers building these bursts as Forge templates (the burst and the steam cloud are `Gameplay` layers) and maps the reaction colours to the element-variant tokens from [[Forge Elemental Variants]]. The Shatter core moves to pure white, because (230,245,255) is 0.01 from Shield. Conduct arcs move to periwinkle, Boil and Shadowflame move to the blood and shadow tokens. The §2 table is kept as written for history.
Revised 2026-11-05: the §2 table and the aura pips now use the §6 tokens (Shatter core pure white, Conduct arcs periwinkle (150,160,255), Swirl tints from the element tokens, Boil (130,0,20) with an ember flash, Shadowflame ink with the (190,60,255) rim). The old values are in the §6 "Was" column.

Labels: **[Wiki]** game wikis · **[Rule of thumb]** · **[Untested]**.

## 1. Rules

1. **Replace, don't stack.** The reaction event removes the parent statuses' loops on the same frame the burst starts ([[Combining Status Effects Without Clutter]] section 5). One readable event per hit, because the server allows one reaction per hit ([[Elemental Reactions as Data]]).
2. **New shape, inherited colours.** Colours come from both parents in [[Element Themes]] (steam is fire's warmth bleached to white; shatter is ice body with lightning's white core), but the **silhouette** is new.
3. **Short.** 0.15-0.4 s for the burst. Hard CC and posture events (Shatter) may use one extra frame of white flash; nothing else does. Riot's clarity rule applies: weight follows gameplay weight.
4. **Reserved signals stay reserved.** No reaction uses stun stars, the hyperarmor red rim or the hit-confirm white flash pattern ([[Status Effect VFX Language]] section 2).
5. **Readable in greyscale and at 40 studs.** Test each burst with the colour-blind presets from [[Colour-blind Safe Combat]].
6. **Cooldown has its own small cue.** When Steam is on cooldown and fire simply cancels chill, play a tiny puff (a quarter of the size, no sound). Players learn "small puff = no reaction, cooldown running."

## 2. Reaction table

All values **[Rule of thumb]** for an R6 character at 20-40 studs.

| Reaction | Shape and location | Colour | Motion | Length | Sound | Replaces | Lingering piece |
|---|---|---|---|---|---|---|---|
| **Steam** (fire ↔ ice) | Thick white billow from the torso, then a low cloud | White (240,240,235) core, warm grey (170,160,150) edge; **non-additive** | Bursts outward and up, then settles | 0.3 s burst | Sharp hiss + kettle whistle tail | Burn flames and chill mist | Cloud 3 s, radius about 6 studs, `Rate` 6-8/s, transparency ≥ 0.6 at the edge |
| **Shatter** (ice ↔ lightning) | 6-10 angular ice shards flying out from the chest, plus a crack decal flash on the body | Ice body (150,220,255), **pure white** core (255,255,255), tiny and ≤ 3 frames, never an outline | Shards fly out and fall with gravity (`Acceleration` −40) | 0.25 s | Glass crack + electric snap layered | Chill mist and charged sparks | None |
| **Swirl** (wind + any aura) | Horizontal spiral ring at waist height that expands to the spread radius | Pale teal wind ring **tinted by the swirled element**: ember (255,95,20), ice (150,220,255), periwinkle (150,160,255) or violet rim (190,60,255) | Spins and expands (`Size` ease-out) | 0.35 s | Whoosh-spin, pitched by element | The swirled aura's loop on the source | None (spread targets get their own normal onset cue) |
| **Conduct** (metal + lightning) | Beam arcs jumping **rod to rod** on the body, then to other rod-bearers within range | **Periwinkle arcs (150,160,255)** with a white core over metal grey rods (170,175,185) (rods are a status token) | Each arc ≤ 0.15 s, chained one after another | 0.2 s + 0.1 s per chained target | Electric snap per arc + metallic ring | Rod tokens (they pop off) | None |
| **Brittle Steel** (metal + ice) | Frost cracks spreading across the rods, rods snap off | Rust-blue (110,140,170) frost on grey | Cracks spread, rods drop | 0.3 s | Metallic clank + ice creak | Rod tokens; then the armour-break shards from [[Status Effect VFX Language]] | Armour-break status (its own loop) |
| **Boil** (blood + fire) | Dark blood bubbles erupting from the torso and popping | Matte blood **(130,0,20)** bubbles, small ember **(255,95,20)** flash inside each pop | Bubbles rise and pop (size 0 → 0.4 → gone) | 0.3 s | Wet bubbling pop + low burn whoomp | Blood Poison tint on the blood bar (bar drains visibly) | None |
| **Shadowflame** (shadow + fire) | Burn flames turn black-violet; thin Ether wisps pulled from victim to attacker | Ink **(15,0,25)** flames with an electric violet rim **(190,60,255)** | Flames flicker; wisps stream toward the attacker | 0.3 s onset | Low hollow whoosh | Gloom particles; burn keeps going recoloured | The recoloured burn (status loop) |

### Steam cloud fairness

DOS2 treats steam as a sight-blocking cloud you can still move through **[Wiki]**. Deepwoken's Flashboil steam is a stationary 5 s cloud that ticks unblockable typeless damage **[Wiki]**. In a parry-based game a thick cloud hides animations, which makes parrying a coin flip. So:

- Keep the cloud **low** (waist height) and **thin at the edges**: characters inside must still show a silhouette.
- Hide **VFX inside the cloud** (lower priority) before hiding bodies.
- Shorter than Deepwoken's: 3 s, not 5 s.

## 3. Aura pips and reaction labels

| Element | Pip shape | Pip colour |
|---|---|---|
| Fire | Flame | Ember (255,95,20) |
| Ice | Snowflake | Ice (150,220,255) |
| Lightning | Bolt | Periwinkle (150,160,255) |
| Shadow | Eye or crescent | Violet (120,30,200) |
| Metal | Rod count (1-5) | Gunmetal (95,100,115) |
| Blood | Drop with a fill level | Matte (130,0,20) |

- **Max 2 pips** (the server caps auras at 2). Place them on the overhead bar of the lock-on target only, plus your own HUD ([[Combat HUD Design]], [[Cooldown and Status Display]]).
- Pip opacity follows the aura gauge, so a decaying aura fades. Genshin's icon pulses and fades near expiry, which makes the exact end hard to read **[Wiki community note]**; use a fill ring instead.
- **Reaction label:** a small text pop ("STEAM", "SHATTER") at the target for 0.6 s, attacker's screen only, toggleable. It teaches the system; experienced players turn it off.

## 4. Budgets

| Item | Per reaction | Notes |
|---|---|---|
| Particles alive | ≤ 30 at peak | Burst `Emit`, no looping emitters except the steam cloud |
| Beams | ≤ 6 for Conduct (pooled), 0 for others | Arcs live ≤ 0.15 s |
| Sounds | 1 one-shot | Victim and attacker full volume, others quiet 3D |
| Highlights | 0 new | The victim's single Highlight slot isn't touched ([[Persistent Body VFX on R6]]) |
| Lights | 0 | |
| Steam cloud | ≤ 25 particles alive | `Rate` 6-8/s × lifetime 3 s |

A 2v2 with a reaction every few seconds costs far less than the status loops it removes. The risk is Swirl and Conduct in team fights, which spawn several onsets at once; give spread targets the normal onset cue at half size.

## 5. Client side **[Untested]**

```lua
--!strict
-- StarterPlayerScripts/ReactionVfx.client.luau  (UNTESTED sketch)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local VfxHint = ReplicatedStorage.Remotes.VfxHint :: UnreliableRemoteEvent
local Templates = ReplicatedStorage.VfxTemplates.Reactions :: Folder -- one Attachment per reaction id

type Burst = { counts: { [string]: number }, life: number }
local BURSTS: { [string]: Burst } = { -- emitter name -> Emit count
	SteamFromIce = { counts = { Billow = 14, Mist = 6 }, life = 0.4 },
	SteamFromFire = { counts = { Billow = 14, Mist = 6 }, life = 0.4 },
	ShatterFromIce = { counts = { Shards = 10, Flash = 1 }, life = 0.35 },
	ShatterFromLightning = { counts = { Shards = 10, Flash = 1 }, life = 0.35 },
	Boil = { counts = { Bubbles = 12 }, life = 0.4 },
}

VfxHint.OnClientEvent:Connect(function(kind: string, reactionId: string, victim: Model)
	if kind ~= "Reaction" or not victim or not victim.Parent then return end
	local burst = BURSTS[reactionId]
	local template = Templates:FindFirstChild(reactionId)
	local root = victim:FindFirstChild("HumanoidRootPart")
	if not burst or not template or not root then return end
	local fx = template:Clone() -- swap for a pool in production ([[Building an Effect Library]])
	fx.Parent = root
	for name, count in burst.counts do
		local emitter = fx:FindFirstChild(name)
		if emitter and emitter:IsA("ParticleEmitter") then
			emitter:Emit(count)
		end
	end
	task.delay(burst.life + 1, function() fx:Destroy() end) -- wait for the longest particle lifetime
end)
```

Real APIs: `UnreliableRemoteEvent.OnClientEvent`, `ParticleEmitter:Emit`, `Instance:Clone`. Reaction hints are cosmetic, so an unreliable remote is fine ([[Replicating VFX and Sounds]]); outcomes (damage, statuses, auras) come from the server. Read the `Auras` attribute with `GetAttributeChangedSignal("Auras")` for pips.

## 6. Forge templates and colour tokens (added 2026-11-05)

Pointers for building these bursts as VFX Forge templates next to the element variants in [[Forge Elemental Variants]]:

- **Templates.** Build one `Reaction_<Id>` Model per reaction in `ReplicatedStorage.VFX` (`Reaction_Steam`, `Reaction_Shatter`…), using the recipe skeleton from [[Forge Recipe Book]]. Play it with `ForgeLod.play` instead of raw `Emit` once the detail-level baker is in ([[VFX Detail Levels - Selection Logic]]). Every ParticleEmitter needs an `EmitCount` attribute (v2.3+ skips emitters without one), and no template contains a `Sound`: the one-shot comes from the SFX system ([[VFX Forge Gotchas and Version Differences]] #19).
- **Detail levels.** Mark the reaction's new shape (billow, shards, spiral ring, rod arcs) `Gameplay true`, because both players read the outcome from it, as with guard break in [[Forge Recipe LOD Table]]. **The steam cloud is `Gameplay true` too.** It blocks sight, so a Low-detail player who sees a thinner cloud would get an advantage. Extras (mist, sparks) take `MinDetail 0.6`.
- **No element suffix.** A reaction's colours are fixed per reaction, so `ElementVfx` never bakes `Reaction_*__<Element>` copies. Set the colours directly in the template from the tokens below.
- **Swirl** is the exception. Bake one `Reaction_Swirl__<Element>` per swirlable element (Fire, Ice, Lightning, Shadow) with `ElementVfx`, using an `ElemRole Body` (or `Accent` for shadow) on the spiral ring. The pale-teal base stays at waist height (Haste lives at the feet).

**Colour tokens to use** (the element variants moved several Element Themes values; distances computed with the method in [[Colour-blind Safe Combat]]):

| Reaction | Was (§2 before 2026-11-05) | Use (now in §2) | Why |
|---|---|---|---|
| Steam | white (240,240,235), warm grey (170,160,150) | keep | the cloud is non-additive and has no outline, so it doesn't read as Shield (0.03) or block steel (0.06) |
| Shatter | ice body (150,220,255), white-blue core (230,245,255) | ice body + **pure white** core, tiny and ≤ 3 frames | (230,245,255) is **0.01** from Shield silver-white. Never let the core form an outline or shell |
| Swirl | tinted by the swirled element | fire (255,95,20), ice (150,220,255), lightning (150,160,255), shadow rim (190,60,255) | the variant tokens; old fire and lightning sat on the amber and blue parry candidates |
| Conduct | arcs (120,200,255) over rods (170,175,185) | arcs **periwinkle (150,160,255)** with a white core; rods unchanged (status) | (120,200,255) is 0.03 from parry blue. Rod grey is 0.04 from block steel, which is tolerable because rods sit still on a body |
| Brittle Steel | rust-blue frost (110,140,170) on grey | keep, frost only on the rods | 0.09 from block steel, carried by location (on the body, not at a weapon) |
| Boil | dark red (120,0,15), orange flash | blood body **(130,0,20)**, flash = fire ember **(255,95,20)** | same blood family (0.02); ember avoids amber |
| Shadowflame | black (20,0,30), magenta rim (200,60,220) | ink **(15,0,25)**, rim **(190,60,255)** | one shadow rim token across variants and reactions (old vs new 0.05-0.07, so the look barely changes) |

Aura pips can use the same body tokens (ember, ice, periwinkle, violet, gunmetal, blood). They are UI, so their shape (flame, snowflake, bolt) stays the main channel.

## Common mistakes

- Playing the reaction burst while both parent loops keep running, so a steam reaction looks like fire and ice fighting.
- A reaction with no new shape (orange and cyan particles at once).
- Thick, tall steam clouds that hide the body and break parrying.
- Big screen flashes on every reaction.
- No cue when a reaction is on cooldown, so players think the system is broken.
- Pips on every enemy's overhead bar in a team fight.
- Reaction VFX spawned by the server, or on the attacker's prediction before the server confirms.

## Checklist

- [ ] Every reaction has a unique shape, a one-shot sound and a ≤ 0.4 s burst.
- [ ] Parent status loops removed on the reaction frame.
- [ ] Steam cloud low, thin at the edges, 3 s.
- [ ] Cooldown-cancel puff exists and is visibly smaller.
- [ ] Two aura pips max, lock-on target and own HUD only, opacity from gauge.
- [ ] Reaction label optional and off by default for veterans.
- [ ] Budget: ≤ 30 particles, 0 new Highlights, 0 lights; greyscale and colour-blind checks passed.

## Sources

- Deepwoken Wiki, Flamecharm (Flashboil steam cloud: stationary, 5 s, unblockable typeless ticks) and Status Effects (Frozen block, Chill cyan smoke): https://deepwoken.fandom.com/wiki/Flamecharm · https://deepwoken.fandom.com/wiki/Status_Effects
- Divinity Wiki, Original Sin Environmental Effects (steam blocks sight but allows movement; steam can be electrified): https://divinity.fandom.com/wiki/Original_Sin_Environmental_Effects
- Genshin Impact Wiki, Elemental Reaction (aura model): https://genshin-impact.fandom.com/wiki/Elemental_Reaction
- Riot Games, Clarity in League: https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/
- Roblox docs, ParticleEmitter (Emit): https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- LihFolk Vault V2: Elemental VFX Kits (ice snaps in and shatters on expiry; shatter is the payoff, timed with the sound), Auras, Shields and Status Effects

Related: [[Elemental Mechanics Design]] · [[Elemental Reactions as Data]] · [[Status Effect VFX Language]] · [[Combining Status Effects Without Clutter]] · [[Element Themes]] · [[Anime PvP VFX MOC]]

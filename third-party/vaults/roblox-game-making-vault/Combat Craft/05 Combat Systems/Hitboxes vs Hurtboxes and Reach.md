---
tags: [combat, hitbox, hurtbox, disjoint, reach, whiff-punish, spacing, fighting-games, smash, guilty-gear, street-fighter, soulcalibur, roblox-api, luau]
source_confidence: medium (definitions and examples from Dustloop and SmashWiki via their MediaWiki APIs; SF6 per-move hurtbox notes from SuperCombo search excerpts; Soulcalibur from SuperCombo's API; Souls and Monster Hunter claims are unverified; Roblox members checked against docs; Luau untested)
updated: 2026-11-05
---
# Hitboxes vs Hurtboxes and Reach

> [!tldr]
> - A **hitbox** (attackbox) is where a move can hurt; a **hurtbox** is where a character can be hurt. A hit is an overlap of the two. A **disjoint** is a hitbox with no hurtbox near it, so it out-ranges and beats attacks into it (Dustloop, SmashWiki).
> - In fighting games **most attacks extend the attacker's hurtbox** (the limb, sleeve or weapon becomes hittable). That is what makes **whiff punishing** work: a missed long poke leaves a hittable limb out during recovery. SF6 even tunes specific moves with a hurtbox that stays expanded **until the end of recovery on whiff**.
> - Our Roblox setup is **fully disjointed by default**: the hitbox is a box 3 to 4 studs in front of the root, the weapon has `CanQuery = false`, and the hurtbox is only the R6 body. A whiffed spear thrust can only be punished in **time**, never in **space**.
> - Fix with an **extended hurtbox**: a query-only box attached to the attacker for chosen moves (long reach, heavy, scythe sweeps) from startup to the end of recovery, and add that extension to server reach validation.
> - Reach tiers give each class a range band, **at least 3 studs apart** (close 4.5–5.5, mid 7.5–8.5, long 10.5–11.5). Deepwoken's wiki ranges (dagger 6.5, sword 8, spear 9, bow 12) are not studs; their ratios are a starting point, but they are too close together to survive Roblox latency.

Revised 2026-11-05: reach tiers now at least 3 studs apart (close 4.5–5.5, mid 7.5–8.5, long 10.5–11.5; greatswords and scythes moved to the mid band) and the spacing rule adds latency position error to the old 2-stud figure, as found by [[Spacing Footsies and Whiff Punishing]].
Revised 2026-11-05: the spear's "startup frame 4" start is now expressible in data: [[Move Data Schema v2 Proposal]] gives `hurtExtend` an optional `delay` (s after `from`), so the spear rows use `from = "Startup", delay = 0.067` (conflict 16 in [[Weapon Movesets - Full Data]]).
Revised 2026-11-05: extended-hurtbox table corrected to the note's own "1 to 2 studs shorter than the hitbox" rule (spear far edge 5 → 9.5 studs; greatsword and scythe 4 → 6.5) with far-edge columns, found by [[Spacing Footsies and Whiff Punishing]] (reach tiers) and the 2026-11-05 vault consistency check.
Revised 2026-11-05: spacing-rule example uses the 11 f / 0.18 s fastest M1 (was an 8 f / 0.13 s M1 from the old frame columns), so a defender covers about 3 studs, not 2; the 3-stud tier rule is unchanged.

Labels: **Documented** (wiki) · **Docs** (Roblox) · **Rule of thumb** · **Unverified** · **Derived**.

## 1. Vocabulary (Dustloop, SmashWiki)

| Term | Meaning | Roblox equivalent |
|---|---|---|
| Hitbox / attackbox | Area where an attack can hurt; drawn red | The box, sphere or cast you query ([[Hitbox Design]]) |
| Hurtbox | Area where a character can be hurt; drawn blue or green | Character parts that the query can see (`CanQuery = true`) |
| Collision box / pushbox | Body space; can't overlap, pushes others | The Humanoid's physical collision |
| Disjointed hitbox | Hitbox with no hurtbox nearby, so it can't be hit back in that area | Any box in front of the root while the weapon is unqueryable |
| Extended hurtbox | Attack pushes the attacker's hurtbox outward | A temporary query-only part (section 4) |
| Shrunk hurtbox / low profile | Move pulls the hurtbox in, so attacks pass over or under | Swapping or removing hurtbox parts, or i-frames by region |
| Whiff punish | Hitting the recovery of a missed attack | Our recovery state plus a counter-hit bonus |

Dustloop's points, paraphrased: a typical attack makes you a **bigger target**, so throwing out attacks in neutral is risky; some moves shrink the hurtbox (Guilty Gear's 6P anti-airs are not hittable above the knees, so they beat jump-ins); hurtboxes can sit on things that make no physical sense (a sword, a sleeve, empty space), and hitboxes can reach more or less than they look. Examples from the page: one character hits another's **sword** because the sword has a hurtbox; another hits the opponent's **sleeves**; a third waits outside a knee attack's range and punishes its recovery.

SmashWiki's points, paraphrased:
- Disjoints come mostly from weapons. They reach farther, keep the attacker safe and make trades unlikely. Link's sword smash in Smash 64 breaks a target his non-weapon aerial can't reach.
- Some moves make body parts **intangible** during the attack (Mario's head in his up smash; Ridley's wing, head and arm in his up tilt). A limb that attacks can be protected on purpose.
- **Hitboxes interpolate, hurtboxes don't.** A Smash hitbox covers where it was last frame, where it is now, and the straight line between, so fast moves can't skip through a target. Hurtboxes don't sweep, so a very fast character can pass through a slow hitbox. That is exactly the case for sweeps (`Blockcast`, `Spherecast`) on fast attacks in Roblox.
- **Hitbox stack:** when several hitboxes of one move hit at once, the one with priority wins. Marth's tipper sweet spot was easy to land in Melee (top of the stack) and hard in Brawl (bottom). Sweet spots are a data decision.

## 2. Patterns from fighting and action games

| Game | Pattern | Lesson for us |
|---|---|---|
| Street Fighter 6 | Specific normals get a hurtbox that stays **expanded on whiff until the end of recovery**; one 2025 patch added 2 frames of whiff recovery plus a bigger foot hurtbox to a strong poke (SuperCombo excerpts, M). A Punish Counter state rewards hitting recovery | Long pokes need an extended hurtbox **and** whiff recovery; reward hitting recovery with a counter-hit bonus |
| Guilty Gear | Anti-air normals with shrunk upper hurtboxes; low-hitting moves with no hurtbox below the knee (Dustloop) | Directional disjoints decide **which** answer works: an uppercut beats jumpers, a sweep beats crouchers |
| Smash | Weapon disjoints, intangible limbs, interpolated hitboxes, tipper priority | Weapons out-range fists by design; sweep fast moves; sweet spots as stack priority |
| Soulcalibur VI (Zasalamel) | Mid-range scythe; **step containment** with fast horizontals; long "pull-in" moves that drag the opponent toward him; weak fast punishes at range (SuperCombo) | In 3D, a horizontal arc's **width** is a defensive answer to side-stepping, separate from reach |
| Souls, Monster Hunter | Hitboxes follow the weapon model through the swing, so reach equals the weapon's length plus the step (Unverified, common community description) | Matches attachment-raycast hitboxes; we use boxes for latency reasons, so size boxes to the blade tip |

## 3. Reach tiers (rule of thumb for R6, 60 fps)

| Tier | Classes | Box far edge from root (studs) | Width | Whiff cost |
|---|---|---|---|---|
| 0: grab | Grabs, command throws | 3 to 4 | narrow | Long recovery ([[Grab System Architecture]]) |
| 1: close | Fists, daggers | 4.5 to 5.5 | 4 to 5 | Almost none (they are the punishers) |
| 2: mid | Swords, katanas, twinblades; greatswords and scythes (wide) | 7.5 to 8.5 | 5 to 6; 7 to 8 for greatswords and scythe sweeps | Small recovery for swords; greatswords and scythes pay with startup, recovery and an extended hurtbox on heavies |
| 3: long | Spears, polearms | 10.5 to 11.5 | narrow (thrust) or wide (sweep) | Extended hurtbox + longer recovery |
| 4: ranged | Crit shots, cannon, bow | Projectile | Projectile radius | Cooldown, falloff ([[Projectiles in Melee PvP]]) |

Deepwoken ratios (Documented, not studs): dagger 6.5, sword 8, spear 9 (Lunge), greatsword 9, bow 12, pistol 10. Copy the **order** (dagger < sword < spear), not the spacing: a spear only 1.15x the sword is about 1 stud longer, which latency erases. Greatswords and scythes share the mid band and differ by width, posture and armor, not reach ([[Weapon Classes Overview]]).

**Spacing rule:** tiers must be **at least 3 studs apart**. The distance a defender covers in their punish startup (walk speed 16 and the 11 f, 0.18 s fastest M1) gives about 3 studs (Derived), but the attacker also sees the defender `a/2 + d/2 + I` late, which is about 2.4–3.2 studs of position error at 50–100 ms ([[Spacing Footsies and Whiff Punishing]]). Tiers closer than about 3 studs feel identical at real ping.

## 4. Translating to Roblox

### Hitbox placement relative to the weapon
- **Default: root-relative box** sized to the weapon's reach at the hit frame ([[Hitbox Design]]). The box's far edge should sit at the **blade tip at contact plus 0.5 to 1 stud** of latency padding, and never more than 1.5 studs past the visual tip. Players forgive hits that look close; they don't forgive hits from air.
- **Weapon-relative casts** (attachments `BladeBase` and `BladeTip`, raycasts or shapecasts per frame) match the art best, but need the animated pose where the query runs. The server's view of a player character's limbs may not match the client's animation (Unverified; measure it), so keep these for client-detected hits with server validation.
- **Sweet spots:** a second, smaller box at the tip with priority (Marth's tipper). Resolve "tip wins" by checking the tip box first per target.
- **Fast moves:** sweep between last and current positions (Smash's interpolation lesson) plus an overlap at the start, as [[Hitbox Design]] says.

### Hurtbox choices
| Option | How | Pros | Cons |
|---|---|---|---|
| R6 parts (default) | Torso 2×2×1, arms and legs 1×2×1, head 2×1×1 are queryable | Free; matches the body | Bounds queries use axis-aligned boxes, so rotated limbs are generous; poses change it |
| One custom box per character | Body parts excluded from hit queries; a query-only `Hurtbox` part welded to the root | Stable, pose-independent, easy to shrink for low profiles | Doesn't follow limbs |
| Collision-group split | Body parts in one collision group, hurtbox parts in a `Hurtbox` group; hit queries set `OverlapParams.CollisionGroup` to a group that only collides with `Hurtbox` | Clean separation, extensions and shrinks are just parts | More setup; check group rules on every new part |

### Extended hurtboxes during attacks (the whiff-punish fix)
For tier 3 moves, heavies and anything with a long recovery, attach a query-only box ahead of the attacker from startup until recovery ends. Other players' hitboxes then catch it, so stepping back from a spear thrust and swinging into the extended shaft punishes the whiff. Make the extension **shorter than the move's own hitbox** (by 1 to 2 studs) so the move still wins when spaced well: that is the disjoint you keep on purpose.

| Move | Extension box (W×H×D) | Centre ahead of root | Far edge (spans) | Own hitbox far edge (tier) | Shorter by | Live from → to |
|---|---|---|---|---|---|---|
| Spear thrust | 1.5 × 2 × 8 | 5.5 | 9.5 (1.5 → 9.5) | 10.5–11.5 (long) | 1–2 | Startup frame 4 (`from = "Startup", delay = 0.067`) → end of recovery |
| Greatsword overhead | 3 × 4 × 5 | 4 | 6.5 (1.5 → 6.5) | 7.5–8.5 (mid) | 1–2 | Startup → end of recovery |
| Scythe sweep | 4 × 3 × 5 | 4 | 6.5 (1.5 → 6.5) | 7.5–8.5 (mid) | 1–2 | Active → end of recovery |
| Fist, dagger, sword M1 | none | — | — | — | — | Fast classes are the punishers |

Far edge = centre + depth/2, the value `HurtExtend` writes to `HurtExtendReach`. The extension starts 1.5 studs ahead of the root (just past the R6 torso front at 0.5) so it doesn't double the body hurtbox. If a move's hitbox is retuned, move the extension's far edge with it: always 1 to 2 studs short of the hitbox's far edge.

### Server extended hurtbox (strict Luau, untested)

```lua
--!strict
-- ServerScriptService/Combat/HurtExtend.luau   (UNTESTED sketch)
-- A query-only part inside the attacker's character. Existing box queries climb from the part to the
-- Humanoid model, so they treat a hit on it as a hit on the attacker with no other changes.
local HurtExtend = {}

export type Extension = { size: Vector3, offset: CFrame } -- offset relative to the root, -Z forward

local NAME = "HurtExtend"

function HurtExtend.start(char: Model, ext: Extension)
	HurtExtend.stop(char)
	local root = char:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then return end

	local p = Instance.new("Part")
	p.Name = NAME
	p.Size = ext.size
	p.CFrame = root.CFrame * ext.offset -- aligned with the root, so its bounding box stays tight
	p.Transparency = 1
	p.Massless = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = true -- the whole point: hit queries must see it
	p.Anchored = false

	local weld = Instance.new("WeldConstraint")
	weld.Part0 = root
	weld.Part1 = p
	weld.Parent = p
	p.Parent = char

	-- Reach validation reads this: the target can be hit this much farther from its root.
	char:SetAttribute("HurtExtendReach", (ext.offset.Position.Magnitude + ext.size.Z / 2))
end

function HurtExtend.stop(char: Model)
	local old = char:FindFirstChild(NAME)
	if old then old:Destroy() end
	char:SetAttribute("HurtExtendReach", nil)
end

return HurtExtend
```

Wiring:
- Call `start` when the server accepts the attack (if `move.hurtExtend` exists) and `stop` when the attack's recovery ends, is cancelled by a feint, or the attacker is stunned. Tie it to the action token in the [[Combat State Machine]] so a stale timer can't remove a newer extension.
- **Validation:** in `verifyHit` ([[Server Validation and Lag Compensation]]), allow `reach + bodyRadius + (target:GetAttribute("HurtExtendReach") or 0) + slack`. Without this, legitimate hits on the extension get rejected as reach hacks.
- **Counter-hit bonus:** if a hit lands while the target is in its recovery state, add hitstun or posture (SF6's Punish Counter idea). Flag it in the hit result so VFX can show it ([[Client Prediction of Combat Feedback]]).
- Exclude the extension from the attacker's own queries (it's inside their character, so excluding the character already does it) and from **projectile** hits if you don't want shots to clip it.
- Bounds queries use axis-aligned bounding boxes. A part rotated 45° has a much larger box. Keep extensions aligned with the root, or use `GetPartsInPart` for the precise test.
- Created on the server, the part replicates, so client-detected hit queries see it too. The welded part moves with the root under the client's network ownership.

### Shrunk hurtboxes (low profile) on Roblox
- With R6 parts you can't shrink a limb. Use the custom-box or collision-group option, swap the box for a lower one during slides and ducks, and keep it data-driven.
- Simpler alternative: **height-gated i-frames** ("immune to hits whose box centre is above 3 studs") resolved in `applyHit`. That is attribute invincibility in Dustloop's terms.

## Common mistakes
- Everything fully disjointed, so long weapons have no spatial weakness and whiffs are free.
- Extensions longer than the move's hitbox, so the long weapon loses even when spaced perfectly.
- Forgetting to add the extension to reach validation, so legitimate punishes get rejected.
- Leaving the extension alive after a feint, stun or death (no action token).
- Rotated extension parts with bounds queries (huge, invisible hurtboxes).
- Hitboxes that reach far past the visual blade tip.
- Using weapon-model hurtboxes (`CanQuery = true` on the weapon) without thinking: your own queries may hit your weapon, and enemies can hit a sheathed sword on your back.
- Tiers spaced closer than a punish step, so classes feel the same.

## Checklist
- [ ] Each move lists hitbox size, offset, optional tip box, and optional `hurtExtend` in data.
- [ ] Box far edge within 1.5 studs of the visual blade tip at contact.
- [ ] Tier 3 moves and heavies have extended hurtboxes from startup to end of recovery, shorter than their hitbox.
- [ ] Server reach validation adds the target's extension.
- [ ] Counter-hit bonus on recovery hits.
- [ ] Debug view draws hitboxes red and hurtboxes (body plus extensions) blue.
- [ ] Two-client test: spaced whiff punish on a spear thrust works at 50, 150 and 250 ms.

## Related
[[Combat Systems MOC]] · [[Hitbox Design]] · [[Server Validation and Lag Compensation]] · [[Anti-Spam and Whiff Penalties]] · [[Combat Balancing Numbers]] · [[Weapon Classes Overview]] · [[Spears Polearms and Scythes]] · [[Scythe Move Sets]] · [[Weapon Swing Arcs]] · [[Dodge Dash and I-frames]] · [[Feint and Mix-up Design Across Games]]

## Sources
- Dustloop Wiki: [Hitboxes](https://www.dustloop.com/w/Hitboxes) (read via MediaWiki API), Help:Glossary (Hurtbox, Disjointed Hitbox, Low Profile, Whiff Punish)
- SmashWiki: [Hitbox](https://www.ssbwiki.com/Hitbox) (hurtbox, disjoint, interpolation, hitbox stack; via MediaWiki API), [Disjointed hitbox](https://www.ssbwiki.com/Disjointed_hitbox)
- SuperCombo Wiki (search excerpts): SF6 Kimberly and Ken pages (expanded hurtbox on whiff until end of recovery; 2025 whiff-recovery change); [Soulcalibur VI/Zasalamel](https://wiki.supercombo.gg/w/Soulcalibur_VI/Zasalamel) and [Strategy](https://wiki.supercombo.gg/w/Soulcalibur_VI/Zasalamel/Strategy) (via MediaWiki API)
- EventHubs, [SF6 Punish Counter overview](https://www.eventhubs.com/news/2022/aug/20/street-fighter-6-punish-counter) (search excerpt)
- Roblox docs: [WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot), [OverlapParams](https://create.roblox.com/docs/reference/engine/datatypes/OverlapParams) (CollisionGroup), [BasePart](https://create.roblox.com/docs/reference/engine/classes/BasePart) (CanQuery, Massless)
- Deepwoken Wiki: weapon infobox ranges (see [[Weapon Classes Overview]] and [[Ranged Weapons in Melee Games]])
- LihFolk Vault V2: "Hitboxes and Hit Detection", "Raycasts Shapecasts and Spatial Queries" (via [[Hitbox Design]])

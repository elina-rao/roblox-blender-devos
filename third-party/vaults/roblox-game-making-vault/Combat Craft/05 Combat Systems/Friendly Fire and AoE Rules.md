---
tags: [combat, friendly-fire, aoe, teams, team-damage, teamkill, mordhau, jjs, tsb, luau]
source_confidence: medium (Mordhau rules from the Mordhau Fandom wiki and patch-note mirrors; JJS and TSB from their Fandom wikis; Deepwoken ally rules from its wiki; Roblox Teams facts from the LihFolk vault citing Roblox docs; the relation matrix and numbers are ours; Luau sketch is UNTESTED)
updated: 2026-11-05
---
# Friendly Fire and AoE Rules

> [!tldr]
> - Friendly fire (FF) is **a decision per mode, per effect type**, not one switch. Damage, stun, knockback, grabs, status effects and healing each need a rule for allies, enemies, neutrals and yourself.
> - What the reference games do: **Mordhau** keeps team damage on but **reduced by 50%** on official servers, made the old "Friendly" perk default, subtracts team points for teamkills, and **auto-kicks at 5 teamkills** (a 30-minute ban from that server, not global). **JJS ranked 2v2 allows teammates to hurt each other**; private servers have a Friendly Fire toggle. **TSB ranked 2v2 has friendly fire on**. **Deepwoken** allies (vows, guild, Roblox friends) don't trigger combat tag, and a "No Holds Barred" setting opts in to tagging allies.
> - Our default: **ranked team modes: FF on at 50% damage, no ally stun, ally knockback at 50%** (positioning matters, but one stray AoE doesn't ruin a teammate's combo). **Open world: party and guild are allies with FF off; everyone else hostile.** Casual arenas: FF off.
> - All of it lives in one `relation(attacker, victim)` function inside the damage core. Never in individual moves. Roblox has no built-in FF prevention (LihFolk, citing docs).
> - AoE is where FF bites. Telegraph your AoE to allies too, let it **pass through allies** for stun even when FF damage is on, and never let FF give kill credit.

Labels: **[Wiki]** · **[Docs]** · **[LihFolk]** · **[Ours]** · **[Computed]**.

## 1. What other games do

| Game | Mode | Ally damage | Other ally effects | Abuse controls | Source |
|---|---|---|---|---|---|
| Mordhau | Official servers (team modes) | On, reduced 50% by default. The old "Friendly" perk halved it again on top (and again if both had it); Patch 21 removed the perk and made it default | Fire bombs and arrows hurt allies (a fire-resist perk cuts friendly fire too). Friendly damage no longer dismounts riders (Patch 21) | Team loses 10 points per teamkill in TDM. Auto-kick at 5 teamkills (Patch 11 cut it to 5); Patch 13 hotfix: TK ban is 30 min on that server only, not a global matchmaking ban. Vote-kick shows team damage. Kill credit for team damage was fixed so a teammate isn't credited for an enemy's suicide | Mordhau Wiki: Perks, Team Deathmatch, Patches 10/11/13/21/26 |
| Chivalry-style melee (same family) | Team modes | On, reduced | Wide swings hit allies | Vote-kick | [Unverified] general knowledge; not checked this session |
| JJS | Ranked 2v2 | On: teammates can hurt each other (the wiki contrasts this with two other team modes) | — | — | JJS Wiki: Gamemodes |
| JJS | Private servers | Toggle "Friendly Fire" and "Team Icons" | — | Host setting | JJS Wiki: Private Servers |
| JJS | Co-op event mode | On; one weapon unlocked later "can bypass friendly fire" | — | — | JJS Wiki: Gamemodes |
| TSB | Ranked 2v2 | On ("possible to friendly-fire your teammates") | Burst knocks back everyone around | — | TSB Wiki: Gamemodes |
| Deepwoken | Open world | Ally hits don't tag you (vows, guildmates, Roblox friends); "No Holds Barred" opts in | Grips and carries work on anyone | Tag removal for accidental hits | Deepwoken Wiki: Combat Tag |
| For Honor | 4v4 | Off for weapon attacks [Unverified: general knowledge, not on the pages read] | Revenge tags only come from enemy heroes and the Commander | — | For Honor Wiki: Revenge |

**What to take.** Mordhau's lesson is that **reduced** FF keeps swings meaningful (you still have to aim around allies) without letting a teammate grief you in two hits. Its abuse controls are cheap: count teamkills, kick at a threshold, keep the ban local. The Roblox battlegrounds keep it simple: FF on in competitive 2v2, a toggle elsewhere. **[Ours]**

## 2. Relation matrix [Ours]

Relations: `Self`, `Ally` (same team, party, guild, opted-in friend), `Hostile`, `Neutral` (open-world strangers when your game has a peaceful flag), `Protected` (safe zone, spawn protection, knocked-and-carried by an ally).

| Effect | Self | Ally (ranked team) | Ally (open world) | Hostile | Protected |
|---|---|---|---|---|---|
| Damage | 0 (except your own hazards: 25%) | 50% | 0 | 100% | 0 |
| Posture damage | 0 | 0 | 0 | 100% | 0 |
| Hitstun / hard stun | none | **none** | none | yes (through [[Crowd Control Diminishing Returns]]) | none |
| Knockback | yes for self-launch moves | 50% | 0 | 100% | 0 |
| Grab / carry | — | carry allowed (rescue), no command grabs | carry allowed | yes | no |
| Debuffs (burn, slow) | no | no (DoT ticks: 50% if the source was FF damage) | no | yes | no |
| Buffs, heals, shields | yes | yes | yes | **no** | yes |
| Combat tag | — | no | no | yes | no |
| Kill credit | suicide → last hostile | **never**; counts as a teamkill | never | yes | — |
| Revenge / outnumbered meter | — | no | no | yes | — |

Why no ally stun even with FF on: a stray AoE that stuns your teammate mid-combo drops **their** combo and hands the enemy a free punish. Damage-only FF punishes careless AoE without destroying a teammate's turn. **[Ours]**

## 3. AoE rules [Ours]

| Rule | Detail |
|---|---|
| Query, then filter by relation | One `GetPartBoundsInRadius`/`Box` query, group parts by character, dedupe, then filter with `relation()` ([[Hitbox Design]]) |
| Line-of-sight for blasts | Explosions check cover with raycasts to a few sample points (LihFolk: Explosions note) |
| Falloff | Full damage inside an inner radius, linear to 50% at the edge. Allies use the ally multiplier on top |
| Telegraph to allies | Ground marks visible to **both** teams, ally colour for your team ([[Boss Telegraphs and Fairness]] uses the same marker language) |
| Self-damage | Off for skills; on (reduced) for placed hazards so traps can't be spammed at your own feet |
| Owned hazards | Hazards carry an owner; their damage uses the owner's relation and gives the owner credit |
| Hit caps | AoE hits at most N targets (e.g. 4) to keep 20-player brawls from becoming one-button wipes. Order by distance |
| Multi-target scaling | Optional: AoE damage per target × `1 / sqrt(targets)` beyond 2 targets **[Computed]**: 4 targets → ×0.71 each, total 2.8× instead of 4× |
| Healing AoE | Same query with relation filter `Ally or Self`; heals never land on hostiles, even in FFA |
| Projectiles | Pass through allies by default (no collision consumed), or are blocked by allies in "realistic" modes; decide per mode ([[Projectiles in Melee PvP]]) |

## 4. Teamkill and griefing controls [Ours, Mordhau-inspired]

| Control | Value |
|---|---|
| Teamkill counter per match / per server session | Auto-remove at 3 in ranked (match counts as a leave), 5 in casual (30-min server-local ban) |
| Team-damage meter | Track FF damage dealt; warn at 150% of a max HP in one match |
| Reflect | Optional: after the warning, reflect 50% of further FF damage to the attacker |
| Victim forgiveness | After a teamkill, the victim can choose "forgive" (no strike) |
| Score | Teamkill subtracts team points in score modes (Mordhau TDM: −10) |
| Ranked report | FF damage per player in the match log for review ([[Ranked Integrity - Smurfs Leavers Boosting]]) |

## 5. Sketch (strict Luau, UNTESTED: not run, not type-checked)

```lua
--!strict
-- ServerScriptService/Combat/Relations.luau  (UNTESTED sketch)
local Players = game:GetService("Players")

export type Relation = "Self" | "Ally" | "Hostile" | "Protected"
export type Effect = "Damage" | "Posture" | "Stun" | "Knockback" | "Debuff" | "Buff" | "Tag" | "Credit"
export type ModeRules = { [Relation]: { [Effect]: number } } -- 0 = blocked, 1 = full, 0.5 = half

local RANKED_TEAMS: ModeRules = {
	Self = { Damage = 0, Posture = 0, Stun = 0, Knockback = 1, Debuff = 0, Buff = 1, Tag = 0, Credit = 0 },
	Ally = { Damage = 0.5, Posture = 0, Stun = 0, Knockback = 0.5, Debuff = 0, Buff = 1, Tag = 0, Credit = 0 },
	Hostile = { Damage = 1, Posture = 1, Stun = 1, Knockback = 1, Debuff = 1, Buff = 0, Tag = 1, Credit = 1 },
	Protected = { Damage = 0, Posture = 0, Stun = 0, Knockback = 0, Debuff = 0, Buff = 1, Tag = 0, Credit = 0 },
}

local Relations = {}
Relations.rules = RANKED_TEAMS              -- swapped by the mode controller
Relations.isProtected = function(_victim: Model): boolean return false end
Relations.areAllies = function(a: Player, b: Player): boolean -- party/guild/friends, cached at join
	return a.Team ~= nil and a.Team == b.Team and not a.Neutral and not b.Neutral
end

function Relations.of(attacker: Model, victim: Model): Relation
	if attacker == victim then return "Self" end
	if Relations.isProtected(victim) then return "Protected" end
	local pa = Players:GetPlayerFromCharacter(attacker)
	local pv = Players:GetPlayerFromCharacter(victim)
	if pa and pv and Relations.areAllies(pa, pv) then return "Ally" end
	-- NPC factions: compare a "Faction" attribute set by the server
	local fa = attacker:GetAttribute("Faction")
	if fa ~= nil and fa == victim:GetAttribute("Faction") then return "Ally" end
	return "Hostile"
end

-- Multiplier for one effect; 0 means skip it entirely.
function Relations.scale(attacker: Model, victim: Model, effect: Effect): number
	local row = Relations.rules[Relations.of(attacker, victim)]
	return row and row[effect] or 0
end

return Relations
```

In `applyHit`: `local dmgMult = Relations.scale(attacker, victim, "Damage")`, and skip stun, tag and credit if their scale is 0. Do this **before** combo scaling, the control budget and combat tag, so friendly hits never feed those systems. Owned hazards pass their owner as `attacker`.

## Common mistakes
- One global FF boolean. You need per-effect, per-mode rules.
- FF checks inside each move script. One move forgets and becomes a team-griefing tool.
- Ally hits feeding the victim's combo record, control budget, combat tag or revenge meter.
- FF kills granting kill credit or rewards (or teamkills not counted at all).
- Heals or shields that can land on enemies in FFA because "ally" was defined as "not me".
- AoE telegraphs only visible to enemies, so your own team walks into your blast.
- Using `Player.Team` alone in an open world where parties and guilds don't map to Roblox Teams. Use your own ally check (LihFolk: changing `TeamColor` switches `Team`; `Neutral` detaches).
- Calling `Player:IsFriendsWithAsync` per hit (it yields). Cache at join.
- Teamkill bans that are global for accidental kills. Mordhau moved to a server-local ban.

## Checklist
- [ ] Relation matrix written per mode (ranked teams, casual, open world, events).
- [ ] One `Relations.of` / `scale` in the damage core; moves never check teams.
- [ ] Ally stun off even when ally damage is on; knockback decided.
- [ ] Friendly hits skip combo, budget, tag, revenge and credit.
- [ ] AoE filtered after dedupe; hit cap; falloff; cover check for blasts.
- [ ] Ally-coloured telegraphs visible to your own team.
- [ ] Teamkill counter, warnings, server-local removal; FF damage in match logs.
- [ ] Heals and buffs filtered to allies and self only.

## Sources
- [Mordhau Wiki: Perks](https://mordhau.fandom.com/wiki/Perks) (Friendly perk: default 50% team damage reduction on official servers, halving again; removed and made default in Update #21)
- [Mordhau Wiki: Team Deathmatch](https://mordhau.fandom.com/wiki/Team_Deathmatch) (−10 points for a teamkill)
- Mordhau Wiki patch pages: [Patch 10](https://mordhau.fandom.com/wiki/Patch_10), [Patch 11](https://mordhau.fandom.com/wiki/Patch_11), [Patch 21](https://mordhau.fandom.com/wiki/Patch_21), [Patch 26](https://mordhau.fandom.com/wiki/Patch_26) and Patch 13 Hotfix 1 (auto-kick at 5 TKs; 30-min server-local ban; kill credit fix; friendly damage no longer dismounts; spectate order; vote-kick team damage), read via api.php on 2026-11-05
- [JJS Wiki: Gamemodes](https://jujutsu-shenanigans.fandom.com/wiki/Gamemodes) and [Private Servers](https://jujutsu-shenanigans.fandom.com/wiki/Private_Servers) (ranked 2v2 FF; Friendly Fire and Team Icons toggles)
- [TSB Wiki: Gamemodes](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Gamemodes) (2v2 friendly fire)
- [Deepwoken Wiki: Combat Tag](https://deepwoken.fandom.com/wiki/Combat_Tag) (allies don't tag; No Holds Barred)
- [For Honor Wiki: Revenge](https://forhonor.fandom.com/wiki/Revenge) (only enemy heroes and the Commander apply tags)
- LihFolk Vault V2: Spawning Teams and Rounds (no built-in FF prevention; `canDamage` in the damage core; Teams facts citing docs); Explosions - Radius Damage, Falloff and Cover Checks; Kill Credit, Assists, Kill Feed and Death Recaps (FF never grants credit)

Related: [[Team Fights and Outnumbered Combat]] · [[Crowd Control Diminishing Returns]] · [[Combat Tagging and Combat Logging]] · [[Hitbox Design]] · [[One Combat Path for Players and NPCs]] · [[Combat Systems MOC]]

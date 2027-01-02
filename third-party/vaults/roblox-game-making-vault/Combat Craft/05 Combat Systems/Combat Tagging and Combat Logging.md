---
tags: [combat, combat-tag, combat-logging, open-world-pvp, ganking, bounty, deepwoken, safe-zones, luau]
source_confidence: medium (Deepwoken combat tag, bounty and terminology from the Deepwoken Fandom wiki via api.php, 2026-11-05; Roblox API members checked against the current API dump; safe-zone rules from the LihFolk vault (rule of thumb); our durations and penalties are design choices; Luau sketch is UNTESTED)
updated: 2026-11-05
---
# Combat Tagging and Combat Logging

> [!tldr]
> - A **combat tag** is a server timer that says "you are in a fight". While it runs, leaving the game, entering safe zones, swapping gear and healing at rest points are blocked or punished. Its real job is to make **leaving mid-fight cost more than losing**.
> - **Deepwoken** (wiki, Nov 2026): any hit, block, parry or dodge of an attack tags you. **PvE tag 30 s** (or until the mobs that hit you are dead), **boss tag 3 min**, **PvP tag 1 min 20 s**. Leaving while PvP-tagged = **death at any HP**; leaving while PvE-tagged below 60% HP = death. Allies (vows, guildmates, Roblox friends) **don't** tag you. The skull UI shows who tagged you, the time left and how many players are on you. Attackers can drop their tag on a player ("mb Name", "sorry Name", or a menu).
> - **Roblox can't tell a crash from Alt+F4.** `Players.PlayerRemoving` passes an `Enum.PlayerExitReason` with only `Unknown`, `PlatformKick` and `CreatorKick`. So the penalty has to be **fair to accidental disconnects**: keep the body in the world for a few seconds, or treat it as a knock rather than a wipe, and never punish server shutdowns.
> - Give players a **clean exit**: a logout channel (Deepwoken's door button) that only works out of combat. When your own server kicks the player after the channel, you know it was clean.
> - **Open-world ganking and third-partying** are part of the genre. Make them a choice with costs: visible tag counts, outnumbered buffs ([[Team Fights and Outnumbered Combat]]), a shared control budget ([[Crowd Control Diminishing Returns]]), bounties on repeat killers, and protection for new players.

Labels: **[Wiki]** · **[Docs]** · **[LihFolk]** · **[Ours]** · **[Unverified]**.

## 1. What Deepwoken does [Wiki]

| Rule | Deepwoken | Notes |
|---|---|---|
| What tags you | Being hit by, or interacting with (dodge, parry, block), an attack from an enemy, monster, boss, player or hazard | Defending counts, so you can't escape a tag by blocking forever |
| Who doesn't tag you | Allies through Vow of Mastery / Vow of Allegiance, guildmates, Roblox friends. A "No Holds Barred" setting lets attacks on allies tag them | Ally hits used to tag with a shorter PvP timer; that was removed |
| PvE tag (blue skull) | 30 s or until the mobs that hurt you die. Self-applied and environmental tags count as PvE | Leaving below 60% HP = death (sent to the Depths, or wiped if already there). Vow of Iron and some enemies: death on leaving at any HP |
| Boss tag (orange skull) | 3 min or until the boss dies; overrides other tags | Same leave rules as PvE |
| PvP tag (red skull) | 1 min 20 s; overrides PvE | Leaving or disconnecting = death **at any HP** |
| While tagged | Damage-modifier soft cap +50% → +25%; slower natural regen and campfire healing; no weapon or gear swap; no assassinations (without a talent); no guild base or Chime of Dwelling; some NPC services refused; some items blocked | In PvP: hard cap +75% → +50%; healing only from knocking players |
| UI | Skull at the top; hover shows who tagged you and the time left; in PvP the number of players who tagged you; combat music | |
| Dropping a tag | Attackers can remove their tag from a player by chat ("mb Name", "sorry Name", "all") or a right-click menu | Lets accidental hits be forgiven without a leave penalty |
| Exceptions | Server shutdown for updates; dungeon teleporters; jumping into the void above the void threshold | Never punish leaves you caused |
| Clean logout | A door button that despawns the character immediately (out of combat) | |
| Combat log (terminology) | Leaving while tagged counts as being killed by whoever tagged you | Kill credit goes to the tagger |

**Bounties [Wiki].** Players with low faction reputation appear on bounty boards (20+ "bounty points", from power, oath, resonance, weapon and armor tier: 1 to 8 stars). An account-wide tier stops veterans taking bounties on newer accounts. The hunter sees the target's location, refreshed every 2 minutes. The hunter gets a loot chest; if the target kills the hunter, **the target** gets the chest. Bounty kills need a manual execution by the bounty holder (or a gripping bell) with enough damage contributed.

**Ganking culture [Wiki].** "Gank" and "depths gank" (a guild filling a server to hunt) are standard terms. The wiki's own tips say hunters bring tools to stop targets from logging before the tag lands, and that a target who hasn't been tagged can still leave or flee. So the tag is the line between "I can walk away" and "I'm committed".

**Outnumbered help [Wiki].** The Lone Warrior origin's talent gives **+5% damage per combat tag** if the opponent has as many or fewer tags. A small, visible buff for the player being ganged up on.

## 2. Roblox facts that shape the design [Docs, checked in the API dump 2026-11-05]

| Fact | Consequence |
|---|---|
| `Players.PlayerRemoving(player, reason: Enum.PlayerExitReason)`; reasons are `Unknown`, `PlatformKick`, `CreatorKick` | A crash and a rage-quit are both `Unknown`. Only *your* kicks are distinguishable |
| `DataModel:BindToClose(fn)` runs on shutdown | Set a `shuttingDown` flag there and skip every combat-log penalty |
| `Player:Kick(message)` from the server gives `CreatorKick` | A logout channel that ends in your own kick is a **provably clean exit** |
| `Workspace:GetServerTimeNow()` | Store the tag as a deadline the client can show ([[Status Effects]]) |
| `Player:IsFriendsWithAsync(userId)` yields (`IsFriendsWith` is deprecated) | Cache friend checks at join; never call them per hit |
| `Players:BanAsync` | Only for proven abuse, never for combat logging alone ([[Ranked Integrity - Smurfs Leavers Boosting]]) |

Penalties must be **saved before the profile session ends**. Write the result into the profile in `PlayerRemoving` before releasing it, the same rule as ranked leavers ([[Cross-Server Matchmaking on Roblox]]). If the player rejoins another server first, the session lock makes them wait for the first server's write.

## 3. Our rules [Ours]

| Rule | Value | Why |
|---|---|---|
| Tag sources | Any hit, block, parry, or dodge against a hostile attack; owned hazards and summons tag as their owner | Same as Deepwoken; defenders can't stall out a tag |
| Not a source | Allies (party, guild, friends opted in), friendly-fire hits when FF is on, healing | Friendly hits shouldn't trap a teammate ([[Friendly Fire and AoE Rules]]) |
| PvP tag | 30–45 s, refreshed by new hostile events | Deepwoken's 80 s suits slow open-world chases; our fights are shorter. Long enough that running away for a few seconds doesn't clear it |
| PvE tag | 15–20 s, or until the mobs that hit you are dead | |
| Boss tag | Whole encounter | Stops arena resets by logging |
| Safe-zone entry while tagged | No protection until the tag expires | LihFolk safe-zone rule: combat logging into the zone |
| Attacking from a safe zone | Removes protection | LihFolk |
| Leaving while PvP-tagged | Body stays in the world for **10 s** as a limp, hittable copy; if it is knocked in that time, it counts as knocked → gripped; otherwise **knocked on rejoin** with a lost-item roll like a death in the current zone | Fair to crashes: a 10 s body that nobody touched costs little; a real escape from a losing fight costs a death |
| Leaving while PvE-tagged | Same body rule only below 60% HP | Deepwoken threshold |
| Leaving in ranked / arena | Loss, full value ([[Ranked Integrity - Smurfs Leavers Boosting]]) | |
| Exempt | Shutdown (BindToClose), our own teleports, our own anti-cheat kicks (handled separately), staff kicks | Never punish what we caused |
| Clean logout | Hold "Log out" for 5 s out of combat → server kicks with a clean flag | Gives honest players a safe exit |
| Drop tag | Attacker can release their tag on a player | For accidental hits in hubs |
| Kill credit | Combat log = kill for whoever tagged last; assists to others in the window | Denying the kill by leaving shouldn't work |

**Why the 10 s body and not instant death?** Roblox can't tell a crash from a quit (section 2), and mobile players disconnect more often. Instant death at any HP (Deepwoken) is the harsh end. A body that stays hittable for a short time keeps the outcome where the fight was going: a winner can finish it, and a crash in a fight you were winning is cheap. **[Ours]**

### 3.1 Ganking and third-parties [Ours]

| Problem | Countermeasure |
|---|---|
| Two fresh players join a fight that's nearly over and take the kill | Kill credit by damage window + assists; loot rolls per contributor; the fight's original winner gets first loot claim for 10 s |
| A group farms solo players | Outnumbered buff and revenge meter ([[Team Fights and Outnumbered Combat]]); shared control budget ([[Crowd Control Diminishing Returns]]); bounty stars for repeated kills of much weaker targets |
| High-level players farm new players | Level or account-tier gate on bounties (Deepwoken's account tier); new-player protection zones ([[First Match and New-Player Protection]]); reduced loot from targets far below you |
| A third party waits for both fighters to burn cooldowns | Fine: it's the genre. Show the tag count so the duelists know they're being watched; let both duelists drop their tag on each other to team up |
| Spawn camping after death | Spawn protection that ends when the player attacks or moves out of the zone; respawn away from the killer (LihFolk: Spawn Points Safe Zones and Respawn Flow) |
| Hunter prevents the target from logging before tagging them | Fine if they actually catch them. Don't add untaggable logout windows in the open world |
| Logging out to dodge an incoming hunter | Allowed if not tagged. The tag is the commitment point; that's the trade-off |

## 4. Sketch (strict Luau, UNTESTED: not run, not type-checked)

```lua
--!strict
-- ServerScriptService/Combat/CombatTag.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

export type Kind = "PvE" | "PvP" | "Boss"
type Tag = { kind: Kind, untilT: number, by: { [number]: number } } -- userId (or 0 for NPCs) -> last time

local DURATION: { [Kind]: number } = { PvE = 18, PvP = 40, Boss = math.huge }
local PRIORITY: { [Kind]: number } = { PvE = 1, PvP = 2, Boss = 3 }

local tags: { [Player]: Tag } = {}
local cleanExit: { [Player]: boolean } = {}
local shuttingDown = false

local CombatTag = {}

-- Supplied by the game: party/guild/friend check (cached at join), profile write, knock/drop logic.
CombatTag.areAllies = function(_a: Player, _b: Player): boolean return false end
CombatTag.onCombatLog = function(_player: Player, _tag: { kind: Kind, lastBy: number? }) end

local function publish(player: Player, t: Tag?)
	player:SetAttribute("CombatTagUntil", if t then t.untilT else 0)
	player:SetAttribute("CombatTagKind", if t then t.kind else "")
	local n = 0
	if t then
		for userId in t.by do
			if userId ~= 0 then n += 1 end
		end
	end
	player:SetAttribute("CombatTagCount", n) -- HUD: number of players on you
end

-- Call from applyHit for hits, blocks, parries and dodged attacks (both sides of a PvP event).
function CombatTag.tag(victim: Player, kind: Kind, attacker: Player?)
	if attacker and (attacker == victim or CombatTag.areAllies(attacker, victim)) then
		return
	end
	local now = Workspace:GetServerTimeNow()
	local t = tags[victim]
	if not t or now >= t.untilT then
		t = { kind = kind, untilT = 0, by = {} }
		tags[victim] = t
	end
	if PRIORITY[kind] >= PRIORITY[t.kind] then
		t.kind = kind -- a higher-priority tag overrides
	end
	t.untilT = math.max(t.untilT, now + DURATION[kind])
	t.by[if attacker then attacker.UserId else 0] = now
	publish(victim, t)
end

function CombatTag.isTagged(player: Player): boolean
	local t = tags[player]
	return t ~= nil and Workspace:GetServerTimeNow() < t.untilT
end

-- Attacker forgives a victim (accidental hit). Clears the tag if nobody else is on them.
function CombatTag.release(attacker: Player, victim: Player)
	local t = tags[victim]
	if not t then return end
	t.by[attacker.UserId] = nil
	if next(t.by) == nil then
		tags[victim] = nil
		publish(victim, nil)
	else
		publish(victim, t)
	end
end

-- Logout channel finished on the server (5 s, not tagged, not moving): provably clean exit.
function CombatTag.cleanLogout(player: Player)
	if CombatTag.isTagged(player) then return end
	cleanExit[player] = true
	player:Kick("Logged out safely.")
end

game:BindToClose(function()
	shuttingDown = true
end)

Players.PlayerRemoving:Connect(function(player: Player, reason: Enum.PlayerExitReason)
	local t = tags[player]
	local wasClean = cleanExit[player] == true
	tags[player] = nil
	cleanExit[player] = nil
	if shuttingDown or wasClean or not t then return end
	if Workspace:GetServerTimeNow() >= t.untilT then return end
	-- Unknown = quit OR crash (indistinguishable). CreatorKick here means one of OUR kicks
	-- (anti-cheat, staff): those are handled by their own systems, not as combat logs.
	if reason == Enum.PlayerExitReason.CreatorKick then return end
	local lastBy: number? = nil
	local lastT = -math.huge
	for userId, at in t.by do
		if userId ~= 0 and at > lastT then
			lastBy, lastT = userId, at
		end
	end
	-- Must write the penalty into the profile BEFORE the session is released.
	CombatTag.onCombatLog(player, { kind = t.kind, lastBy = lastBy })
end)

return CombatTag
```

`onCombatLog` is where the body rule lives: clone a limp, hittable copy of the character for 10 s (server-owned, like an NPC body from [[NPC Knockback Juggles and Ragdoll]]), and write `pendingCombatLog = { at, zone, lastBy }` to the profile. On rejoin, if the copy was knocked or the PvP tag was active, start the player knocked or apply the death rule. Credit `lastBy` with the kill.

## Common mistakes
- Instant wipe for any disconnect while tagged on a platform where crashes and quits look the same. Mobile players get wiped by their network.
- Penalising server shutdowns or your own teleports. Deepwoken lists these as explicit exceptions.
- Tagging only on damage. A player who blocks and parries forever never gets tagged and can leave freely.
- Letting friendly hits tag allies. Teammates then can't leave after a training spar.
- Applying the penalty after the profile session is released. Data is lost or overwritten by the rejoin.
- Tag stored on the client or in a client-writable place. An exploiter clears it and leaves.
- No visible timer. Players leave thinking they are out of combat.
- Safe zones that protect tagged players. The zone becomes the escape.
- A clean-logout button that works while tagged or while moving (logout as an escape).
- Banning for combat logging. It's a gameplay penalty, not a moderation case.

## Checklist
- [ ] Tag on hit, block, parry and dodge; owned hazards tag as owner; allies never tag.
- [ ] Server deadlines in attributes; HUD shows kind, time left and number of players.
- [ ] Higher-priority tags override (Boss > PvP > PvE).
- [ ] `BindToClose` flag; teleports and our kicks exempt.
- [ ] Penalty written in `PlayerRemoving` before the session ends; applied on rejoin.
- [ ] Body-in-world rule tuned for crash fairness; knocked copy counts as gripped.
- [ ] Clean logout channel out of combat ends in a server kick.
- [ ] Safe zones refuse tagged players; attacking from inside removes protection.
- [ ] Attackers can release their tag; kill credit goes to the last tagger on a combat log.
- [ ] Bounty and new-player protection rules decided for open-world PvP.

## Sources
- [Deepwoken Wiki: Combat Tag](https://deepwoken.fandom.com/wiki/Combat_Tag) (durations, leave rules, 60% threshold, allies, tag removal, exceptions; read via api.php on 2026-11-05)
- [Deepwoken Wiki: Bounty Hunting](https://deepwoken.fandom.com/wiki/Bounty_Hunting) (bounty points and stars, account tier, 2-minute location refresh, reverse reward)
- [Deepwoken Wiki: Terminology (game)](https://deepwoken.fandom.com/wiki/Terminology_(game)) (combat log, gank, depths gank, door button)
- [Deepwoken Wiki: Lone Warrior](https://deepwoken.fandom.com/wiki/Lone_Warrior) (+5% damage per combat tag when not outnumbering)
- [Roblox Engine API: Players.PlayerRemoving and Enum.PlayerExitReason](https://create.roblox.com/docs/reference/engine/classes/Players#PlayerRemoving) (signature and enum items checked in the MaximumADHD Roblox-Client-Tracker API dump, 2026-11-05)
- [Roblox Engine API: DataModel:BindToClose](https://create.roblox.com/docs/reference/engine/classes/DataModel#BindToClose)
- LihFolk Vault V2: Spawn Points Safe Zones and Respawn Flow (safe-zone edge cases, 5–10 s combat window); Kill Credit, Assists, Kill Feed and Death Recaps (last player attacker within a window, suicide credit); Players - Engine Reference Card

Related: [[Team Fights and Outnumbered Combat]] · [[Friendly Fire and AoE Rules]] · [[Crowd Control Diminishing Returns]] · [[Carry Grip and Execute]] · [[Anti-Exploit for Combat]] · [[Status Effects]] · [[Deepwoken Mechanics Reference]] · [[Combat Systems MOC]]

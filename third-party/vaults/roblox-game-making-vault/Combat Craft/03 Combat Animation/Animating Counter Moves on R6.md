---
tags: [combat-animation, counter, stance, r6, pose, vfx, sfx, readability, telegraph, paired-animation]
source_confidence: medium (pose and VFX descriptions come from wiki move descriptions for TSB, JJS and Deepwoken read on 2026-11-05, not from footage; frame counts and clip structure are rule of thumb built on the vault's animation notes; the Luau client snippet is untested)
updated: 2026-11-05
---
# Animating Counter Moves on R6

> [!tldr]
> - A counter has **four clips**: **enter** (snap into the stance, 3–6 f), **wait** (a held, readable pose that loops for the window), **trigger** (the "catch" key pose within 1–2 f, then the counter-attack) and **whiff** (a visible relax into endlag). Cinematic counters add a **paired** attacker/victim clip like a grab.
> - The **waiting pose must not look like block.** Block is "arms closed and tucked"; a counter should be **open, still and inviting** or a distinct guard (TSB Garou: one hand up at the face; Blade Master: sword raised; JJS Supernova: arms crossed; Brutal Demon: bat raised). If the silhouette matches your block, attackers can't read it ([[R6 Silhouette and Readability]]).
> - **The snap sells it.** When the counter triggers, cut (don't blend) to the catch pose, freeze both players for 4–8 f of hit-stop, flash, then explode into the counter-attack. SF6 freezes the screen 4 f on a Drive Reversal for the same reason.
> - **VFX tells the attacker how long to wait**: a shrinking ring like Deepwoken's Payback, or a mark that changes colour on success like Punishment's white-to-red circle. Activation is quiet and cool-coloured; success is loud, warm and brief.
> - The counter stance must replicate **before** it goes live on the server (a 0.10–0.15 s startup), or attackers at normal ping never see it in time ([[Counter Stances and Reversals]]).

Labels: **[Wiki]** move descriptions from Fandom wikis, 2026-11-05 · **[FG]** fighting-game wikis · **[Rule of thumb]** · **[Untested]**.

## 1. Clip set

Frames at 60 fps. Priorities follow the ladder in [[Animation Priorities Blending and Layering in Roblox]].

| Clip | Length | Priority | Loop | Content |
|---|---|---|---|---|
| `Counter_Enter` | 3–6 f to the key pose (pose fully held by the server's `opensAt`) | Action | No | Fast snap with a tiny anticipation (1–2 f dip) so it reads as intentional, not a flinch |
| `Counter_Wait` | 30–60 f breathing loop, or a near-frozen hold | Action | Yes | The readable pose. Very small movement: a slow breath, cloth or a weapon glint. See [[Anime Holds and Limited Animation on R6]] |
| `Counter_Trigger` | Catch pose in 1–2 f, held during hit-stop, then 15–40 f counter-attack | Action3 | No | Blocks or slips the hit, then the retaliation. Markers for the damage frame and VFX ([[Markers for Hitboxes and VFX]]) |
| `Counter_Whiff` | 30–48 f (0.5–0.8 s, matches whiff endlag) | Action2 | No | Shoulders drop, weight shifts back, the guard opens. Must look punishable |
| `Countered_Victim` | 12–30 f, or the paired clip | Action3 | No | The attacker's swing is stopped: arm knocked aside, torso pitched back |
| `Counter_Cinematic_A` / `_B` | Film length (cap ~3 s) | Action4 | No | Paired counterer and victim clips authored in one scene ([[Paired Grab Animations]], [[Ultimate Animation Workflow]]) |

Why `Counter_Wait` is Action and `Counter_Trigger` is Action3: a trigger must override any flinch the incoming hit might play on Action2. Hit reactions arrive at almost the same moment as the trigger.

## 2. The waiting pose

The waiting pose is the move's whole telegraph. Its job is to say "**don't hit me**" from across the arena.

| Rule | Why | How on R6 |
|---|---|---|
| **Different silhouette from block** | Block reads as "safe to pressure"; counter reads as "stop" | Block: arms crossed in front of the head, torso turned ([[Block Parry and Dodge Animations]]). Counter: one arm extended or raised high, legs wide, chest open, or a weapon held vertically (JJS Mangaka's awakening counter holds the spear upright [Wiki]) |
| **Stillness** | Stillness in a fast game is a strong tell; it reads as a hold, not idle | Freeze 90% of the body; move only one element (hand, weapon tip, eyes VFX) |
| **Frontal emphasis** | Most counters are frontal (TSB Prey's Peril fails when turned away [Wiki]) | Square the torso to the target; the camera-facing read is "chest toward you" |
| **Readable at R6 resolution** | R6 has six parts; detail is lost at 30+ studs | Big angles: arm at 90–150°, legs apart 1.5× hip width, head tilted 10–20° down ([[Posing and Silhouette on R6]]) |
| **One family per counter type** | Players learn "that pose = melee counter, that one = reflect" | Melee counter: raised guard; projectile reflect: open palm or spin-ready stance; aura counter: body glow with a neutral pose |

> [!warning] Don't reuse the block pose
> The JJS wiki describes Aspiring Mangaka's Eye Catching as crossing the arms "into their block stance" [Wiki]. That is efficient, but it makes the counter indistinguishable from block until the VFX appears. If you share a pose, the VFX and SFX must carry the whole difference ([[Audio and Visual Cue Redundancy]]).

### Pose ideas by archetype (R6)

| Archetype | Waiting pose | Trigger | Reference |
|---|---|---|---|
| Martial artist, hand guard | Lead hand open at face height, rear hand at the hip, weight on the back foot | Lead hand slaps the strike aside; step in; jab flurry | TSB Prey's Peril [Wiki] |
| Swordsman | Sword raised vertically in front of the face, edge out | Blink behind the attacker (teleport VFX), sheathe; delayed cut | TSB Split Second Counter [Wiki] |
| Brawler / blunt weapon | Weapon raised overhead, knees bent | Block, shove, walk behind, slam | TSB Death Blow [Wiki] |
| Hardened body | Arms crossed at the chest, chin down | Metallic clang at the contact point, slash, punch away | JJS Supernova [Wiki] |
| Illusion / swap | Relaxed, hands low (bait) | Swap places, clone appears | Deepwoken Illusory Counter [Wiki] |
| Reflect | Circle on the floor or body, open stance | Attack bounces back along its path | Deepwoken Prediction, Payback [Wiki] |

## 3. Timing: enter, wait, snap

| Phase | Frames | Animation rule |
|---|---|---|
| Enter | 3–6 f to key pose | `Play(0.03)`: near-zero fade. The pose should be clear before the server window opens (0.10–0.15 s) |
| Wait | Window (0.45–0.6 s = 27–36 f) | Hold. A held pose with a slow 2–4° breath on the torso. No foot slide |
| Catch (trigger) | 1–2 f to catch pose | **Cut, don't blend**: `Play(0)` on the trigger track. The catch pose is a contact key: the hand or weapon meets the incoming limb |
| Hit-stop | 4–8 f on both players | Freeze both tracks with `AdjustSpeed(0)`, then restore ([[Hit-Stop and Impact Frames]]) |
| Counter-attack | 15–40 f | Strong anticipation is unnecessary (it's already earned); go straight to a smear or blink and the impact |
| Whiff | 30–48 f | The relax should start exactly at the window close so attackers see "now" |

The "snap" is a contrast between stillness and the fastest motion in the kit. The longer and stiller the wait, the harder the trigger should hit ([[Anticipation Contact Follow-through]]).

### Who plays what (latency)

- **Counterer's own client** plays `Counter_Enter` on input (predicted) so it feels instant, then waits for the server's resolution before playing `Counter_Trigger`. Never play the trigger on prediction: if the server says the hit landed, you'd get a counter animation followed by a flinch.
- **Other clients** play the stance when the `CounterUntil` attribute arrives. They are already 50–150 ms late, which is why the server's startup exists.
- **Trigger and cinematic** play on all clients from one server broadcast with a server-time start, skipping ahead by `workspace:GetServerTimeNow() - startTime` ([[Multiplayer Cinematics and Fairness]]).

```lua
--!strict
-- Client: play the stance for any character whose CounterUntil changes (UNTESTED).
local Workspace = game:GetService("Workspace")

local function watchCounter(char: Model, enterAnim: Animation, waitAnim: Animation, whiffAnim: Animation)
	local hum = char:WaitForChild("Humanoid") :: Humanoid
	local animator = hum:WaitForChild("Animator") :: Animator
	local enter = animator:LoadAnimation(enterAnim)
	local hold = animator:LoadAnimation(waitAnim)
	local whiff = animator:LoadAnimation(whiffAnim)
	enter.Priority = Enum.AnimationPriority.Action
	hold.Priority = Enum.AnimationPriority.Action
	hold.Looped = true
	whiff.Priority = Enum.AnimationPriority.Action2

	local token = 0
	char:GetAttributeChangedSignal("CounterUntil"):Connect(function()
		token += 1
		local my = token
		local untilT = (char:GetAttribute("CounterUntil") :: number?) or 0
		local remaining = untilT - Workspace:GetServerTimeNow()
		if remaining <= 0 then
			-- Cleared early: the server resolved a trigger (its own broadcast plays it) or a cancel.
			enter:Stop(0.05)
			hold:Stop(0.05)
			return
		end
		enter:Play(0.03)
		enter.Stopped:Once(function()
			if my == token then
				hold:Play(0.05) -- the enter clip ends on the hold pose
			end
		end)
		task.delay(remaining, function()
			if my ~= token then
				return -- a trigger or a new counter replaced this one
			end
			hold:Stop(0.05)
			whiff:Play(0.05)
		end)
	end)
end

return watchCounter
```

## 4. VFX for activation and success

| Moment | Goal | VFX | Reference |
|---|---|---|---|
| **Activation** | "Counter is live; here's how long" | A ring on the floor or around the torso that **shrinks to zero at the window end**; a thin cool-coloured rim light; maybe a single glint on the weapon | Payback's green circle shrinks until it ends; Punishment's white torso circle [Wiki] |
| **Readiness** (off cooldown) | "This player has a counter available" | A subtle persistent cue (eye glow, weapon tint) | JJS Mangaka's staff turns red as awakening fills toward Foresight [Wiki] ([[Persistent Body VFX on R6]]) |
| **Success (catch)** | "You got read" | Contact flash at the catch point, radial lines, colour flips from cool to warm (white → red), brief impact frame | Punishment's circle turns red on catch [Wiki]; TSB Death Counter shows the 死 ("death") character on screen [Wiki] |
| **Counter-attack** | Payoff | Blink trail or afterimage for teleports, a heavy impact burst, debris for slams ([[Anime Impact VFX Anatomy]]) | Split Second Counter's dash behind; Death Blow's crater [Wiki] |
| **Whiff** | "Punish now" | The ring fades out dull and grey; no burst | — |

Colour language: keep counters in **one hue family across the game** (for example white/cyan for "live", red for "caught") and never reuse it for unblockables or grabs ([[Color and Value for Readable VFX]], [[Status Effect VFX Language]]). Payback is green, Punishment white-then-red, Equalizer blue: each Deepwoken counter has a colour, but they don't share one family, which costs readability.

Impact frames on success should be the **same tier as a guard break**, below an ultimate ([[Special Moment Feedback Tiers]], [[Impact Frames and Screen Effects]]).

## 5. SFX for activation and success

| Moment | Sound | Mix |
|---|---|---|
| Activation | Short, airy "shing" or breath; a soft low tone under it if the stance is long | Quiet; heard within ~30 studs; 3D at the counterer |
| Holding | Optional faint loop (hum, wind) that cuts when the window ends | Very low; stops exactly at close so the silence is a cue |
| Catch | Sharp transient (metal clang, glass, palm slap) + sub thump; Supernova's catch is a loud metallic sound [Wiki] | Loudest moment; duck other combat SFX for ~0.15 s ([[Combat Mix and Priority]]) |
| Counter-attack impact | Heavy hit layer ([[Hit Sound Layering Recipes]]) | Normal hit tier, one step louder |
| Cinematic sting | Short music sting or vocal for one-shot counters (Death Counter's tone) | Both players hear it fully; onlookers get a 3D version |
| Whiff | A dull exhale or cloth rustle | Quiet but present; it's the attacker's go signal |

Keep the catch sound **distinct from the parry sound**. Parry and counter are different reads, and players learn by ear ([[Combat Sound Design]]).

## Common mistakes

- Counter stance = block pose. Attackers can't tell when to stop.
- Blending into the catch pose over 0.1–0.2 s: the counter feels like a slow reaction, not a read. Cut to it.
- Predicting the trigger on the counterer's client, then having to undo it.
- A waiting loop with a lot of motion (bouncing, swaying): reads as idle, not as a held guard.
- No whiff clip: the counter just ends, and the attacker can't see the punish window.
- VFX that hide the counterer's pose (a dome covering the body) instead of framing it.
- Success VFX louder than an ultimate. The counter is a mid-tier moment.
- One colour for counters and unblockables.

## Checklist

- [ ] Four clips (enter, wait, trigger, whiff) plus victim reaction; cinematic counters have paired clips.
- [ ] Waiting pose silhouette tested against block at 30 and 60 studs.
- [ ] Enter pose fully visible before the server window opens.
- [ ] Trigger is a cut, hit-stop on both, markers for damage and VFX.
- [ ] Shrinking-ring activation VFX matched to the window; cool → warm colour flip on success.
- [ ] Catch SFX distinct from parry SFX; whiff has an audible cue.
- [ ] Priorities: wait on Action, whiff on Action2, trigger on Action3, cinematic on Action4.

## Sources

- TSB Wiki (MediaWiki API, 2026-11-05): [Hero Hunter (Prey's Peril)](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) · [Blade Master (Split Second Counter)](https://the-strongest-battlegrounds.fandom.com/wiki/Blade_Master) · [Brutal Demon (Death Blow)](https://the-strongest-battlegrounds.fandom.com/wiki/Brutal_Demon) · [The Strongest Hero (Death Counter)](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero)
- JJS Wiki (MediaWiki API, 2026-11-05): [Blood Manipulator (Supernova)](https://jujutsu-shenanigans.fandom.com/wiki/Blood_Manipulator) · [Aspiring Mangaka (Eye Catching, Foresight)](https://jujutsu-shenanigans.fandom.com/wiki/Aspiring_Mangaka)
- Deepwoken Wiki (MediaWiki API, 2026-11-05): [Payback](https://deepwoken.fandom.com/wiki/Payback) · [Attunement-less Mantras (Punishment, Prediction)](https://deepwoken.fandom.com/wiki/Attunement-less_Mantras) · [Oath: Visionshaper (Illusory Counter)](https://deepwoken.fandom.com/wiki/Oath:_Visionshaper)
- [SuperCombo: SF6 Gauges (Drive Reversal screen freeze)](https://wiki.supercombo.gg/w/Street_Fighter_6/Gauges)
- Roblox API used: `Animator:LoadAnimation`, `AnimationTrack.Priority`, `AnimationTrack.Looped`, `AnimationTrack:Play(fadeTime)`, `AnimationTrack:Stop(fadeTime)`, `AnimationTrack:AdjustSpeed`, `AnimationTrack.Stopped`, `RBXScriptSignal:Once`, `Instance:GetAttributeChangedSignal`, `Workspace:GetServerTimeNow`

Related: [[Block Parry and Dodge Animations]] · [[Combat Idle and Stances]] · [[Counter Stances and Reversals]] · [[Counters in TSB JJS and Deepwoken]] · [[Combat Animation MOC]]

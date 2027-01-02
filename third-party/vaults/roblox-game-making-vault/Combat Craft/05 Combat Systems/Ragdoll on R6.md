---
tags: [combat, ragdoll, r6, physics, humanoid, network-ownership]
source_confidence: medium
updated: 2026-11-05
---
# Ragdoll on R6

> [!tldr]
> - An R6 ragdoll means replacing the 4 limb `Motor6D`s and the neck in the Torso with `BallSocketConstraint`s. Build the sockets once at spawn, then toggle `Motor6D.Enabled` and the constraints' `Enabled`.
> - Set **`Humanoid.RequiresNeck = false`** before disabling the Neck, or the character dies. Set **`Humanoid.BreakJointsOnDeath = false`** if you want death ragdolls.
> - The Humanoid state must change **on the owning client** for player characters: `ChangeState(Enum.HumanoidStateType.Physics)` during the ragdoll, `GettingUp` after. The server builds the joints; the client switches the state.
> - Stop locomotion tracks during the ragdoll. Give **get-up i-frames** (0.5–1 s). Keep combat ragdolls short (1–2 s): every client simulates them.
> - Limb parts need collision during the ragdoll (add collider parts, or set `CanCollide` on limbs in a collision group), or limbs sink into the floor.

Revised 2026-11-05: the socket sketch that copied Motor6D `C0`/`C1` into the attachments (which misaims the cones on R6) is replaced by dedicated attachments and per-joint values from the builder in [[R6 Ragdoll Joint Limits and Setup]], which found the issue.

## R6 joint map

In R6, all limb joints live in the **Torso**: `Left Shoulder`, `Right Shoulder`, `Left Hip`, `Right Hip`, `Neck` (Motor6D). `RootJoint` sits in the HumanoidRootPart. Keep `RootJoint` enabled so the root follows the torso; disabling it detaches the camera subject.

## Where each step runs

| Step | Player character | NPC (server-owned) |
|---|---|---|
| Create attachments and sockets (once) | Server | Server |
| Toggle Motor6D / socket `Enabled` | Server (replicates) | Server |
| `Humanoid:ChangeState(Physics)` and back to `GettingUp` | **Owning client** | Server |
| Stop animation tracks | Owning client | Server |
| Apply launch velocity | Owning client (or the server with brief ownership) | Server |

The vault's ragdoll snippet calls this table the most common source of "works for me, others see a T-pose" bugs.

## Build sockets once (server, untested)

Use the builder in [[R6 Ragdoll Joint Limits and Setup]] (section 5, `R6RagdollRig`). Don't copy the Motor6D `C0`/`C1` into the socket attachments: R6 motor frames are rotated 90° and the hip pivot sits at the leg's outer top edge, so copied frames aim the cones forward (arms swing 70° fore and aft but only ±30° sideways, legs splay from the outer corner). The builder makes **dedicated attachments** instead and uses these per-joint values:

| Joint | Attachment0 (Torso) | Attachment1 (limb) | `UpperAngle` | Twist low / high |
|---|---|---|---|---|
| Neck | `(0, 1, 0)`, identity | Head `(0, −0.5, 0)`, identity | 30 | −40 / 40 |
| Right / Left Shoulder | `(±1, 0.5, 0)`, X out of the torso, Y up | Arm `(∓0.5, 0.5, 0)`, X down the arm | 110 | −85 / 85 |
| Right / Left Hip | `(±0.5, −1, 0)`, identity | Leg `(0, 1, 0)`, identity | 40 | −5 / 80 (hinge; check the sign per side) |

The short version of what it does:

```lua
--!strict
-- ServerScriptService/Combat/R6RagdollRig.luau  (UNTESTED; full code in R6 Ragdoll Joint Limits and Setup, section 5)
local R6RagdollRig = require(script.Parent.R6RagdollRig)

-- At spawn (players and NPCs): RequiresNeck = false, BreakJointsOnDeath = false, dedicated attachments,
-- BallSocketConstraints with the table's limits (Enabled = false), NoCollisionConstraints, RagdollLimb group.
R6RagdollRig.build(character)

-- Toggle: motors off/on, sockets on/off, limb collision, HRP collision off, then the RagdollSeq and
-- Ragdolled attributes that the owning client listens to. NPCs get their Humanoid state set on the server.
R6RagdollRig.set(character, true)
R6RagdollRig.set(character, false)
```

Check every cone and twist sign in Studio's constraint visualiser on a live R6 avatar before tuning.

## Owning client (untested)

Minimal version below. The full owner script, with the `RagdollSeq` check and the upright-snap recovery, is section 6 of [[R6 Ragdoll Joint Limits and Setup]].

```lua
--!strict
-- StarterCharacterScripts/RagdollClient.client.luau  (UNTESTED sketch)
local character = script.Parent :: Model
local humanoid = character:WaitForChild("Humanoid") :: Humanoid
local animator = humanoid:WaitForChild("Animator") :: Animator

character:GetAttributeChangedSignal("Ragdolled"):Connect(function()
	if character:GetAttribute("Ragdolled") then
		for _, track in animator:GetPlayingAnimationTracks() do
			track:Stop(0.1)
		end
		humanoid:ChangeState(Enum.HumanoidStateType.Physics)
	else
		humanoid:ChangeState(Enum.HumanoidStateType.GettingUp)
	end
end)
```

Some setups also call `humanoid:SetStateEnabled(Enum.HumanoidStateType.GettingUp, false)` during the ragdoll so the Humanoid doesn't try to stand mid-fall. Re-enable it before you change to `GettingUp`.

## Collisions while ragdolled

R6 limbs normally have `CanCollide = false` (the Humanoid handles collisions), so a ragdoll's arms and legs pass through the floor. Two options:
1. Weld a small invisible collider part (about 1×1×1) to each limb, with `CanCollide` on only during the ragdoll, in a `RagdollLimb` collision group that does not collide with other characters.
2. Set the limbs' `CanCollide = true` during the ragdoll, in a `RagdollLimb` collision group, with `NoCollisionConstraint`s for Leg–Leg, Head–Arms and HumanoidRootPart–limbs. This is what the `R6RagdollRig` builder does. If the Humanoid resets `CanCollide` on some parts in your tests, fall back to option 1.

## Combat integration
- Finisher → `Reactions.knockback` plus `R6RagdollRig.set(character, true)` for about 1.2 s, then `set(character, false)`, then `IFrameUntil = now + 0.6` for the get-up.
- **OTG rule:** decide whether ragdolled targets can be hit. Most battlegrounds games allow some OTG hits with heavy scaling. Deepwoken-like games mostly protect a knocked body until a grip/carry interaction.
- Death ragdoll: `BreakJointsOnDeath = false`, then `R6RagdollRig.set(character, true)` on `Humanoid.Died`.

## Performance
- 10 ragdolls at once is normal in a 20-player battlegrounds server (vault playbook). Keep them 1–2 s and skip extra collider parts on low-end devices.
- Unanchored accessory handles add cost. Consider disabling accessory collisions entirely.

## Common mistakes
- `RequiresNeck` left true: the knocked player dies instantly.
- `BreakJointsOnDeath` left true: the death ragdoll falls apart into loose parts.
- `ChangeState(Physics)` called from the server on a player: it doesn't stick.
- Animations still playing during the ragdoll: the limbs fight the physics.
- Disabling `RootJoint`: the camera detaches and the root slides away.
- Copying Motor6D `C0`/`C1` into the socket attachments: the cones aim forward on R6. Use the dedicated attachments above.
- Snap on get-up with no transition pose. Play a short get-up animation from the ragdoll pose.

## Checklist
- [ ] Sockets built at spawn with dedicated attachments and the per-joint limits (not copied `C0`/`C1`); toggled by attribute.
- [ ] `RequiresNeck = false`, `BreakJointsOnDeath = false`.
- [ ] The owner switches Physics/GettingUp; NPCs are switched on the server.
- [ ] Limb colliders in their own collision group.
- [ ] Get-up i-frames; OTG rule decided.
- [ ] Duration capped at 1–2 s.

## Sources
- LihFolk V2: Ragdolls and Physics-Based Animation; Snippets - Ragdoll; Genre Playbook - Battlegrounds and Arena Fighters
- [Roblox docs: Humanoid (RequiresNeck, BreakJointsOnDeath, ChangeState)](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- [Roblox docs: BallSocketConstraint](https://create.roblox.com/docs/reference/engine/classes/BallSocketConstraint)
- [Roblox docs: Collision filtering](https://create.roblox.com/docs/workspace/collisions)
- [DevForum: Open Source Simple Combat System (credits an R6 ragdoll module)](https://devforum.roblox.com/t/open-source-simple-combat-system-with-blocking-and-stun/2484521)

Deeper: [[R6 Ragdoll Joint Limits and Setup]] (per-joint values, dedicated attachments, full builder and owner recovery) · [[Ragdoll Bugs and Fixes]]

Related: [[Stun Hitstun and Knockback]] · [[Combat State Machine]] · [[Combat Systems MOC]]

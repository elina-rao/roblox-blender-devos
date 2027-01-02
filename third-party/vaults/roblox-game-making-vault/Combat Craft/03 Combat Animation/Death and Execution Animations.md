---
tags: [combat-animation, death, execution, finisher, grip, paired-animation, ragdoll, r6, deepwoken, for-honor]
source_confidence: medium-low (Roblox API from docs; For Honor numbers from the community wiki via search summaries; Deepwoken verbs from its wiki; lengths and design rules are rule of thumb)
updated: 2026-11-05
---
# Death and Execution Animations

> [!tldr]
> - Three ways to show a death: a **death clip** (authored, readable, same on every screen), a **ragdoll** (physical, varied, cheap to make, costly to simulate), or the **hybrid** most combat games want: a 0.2 to 0.4 s keyed death recoil that hands off to a ragdoll or a held lying pose. Keep `Humanoid.BreakJointsOnDeath = false` (and `RequiresNeck = false` if the neck becomes a socket), or Roblox breaks the joints and the body falls apart.
> - In a **knock-gate** game (Deepwoken), the visible "death" at 0 HP is the **knock**: the body ragdolls and stays down. The real kill is the **grip/execute**, a paired, server-timed, interruptible clip ([[Carry Grip and Execute]]). Don't let `Humanoid.Died` fire on knock.
> - An **execution** is a paired animation ([[Paired Grab Animations]]): two clips authored together, played at Action4 in the same frame, a fixed root offset, and the **kill applied by a server timer** at a kill point about 60 to 80% through. Everything after the kill point is a cosmetic tail the executor can cancel.
> - For Honor's design makes length a **risk-for-reward trade**: per the community wiki, executions of 4 s or less heal 20 HP, 4 to 5 s heal 35, over 5 s heal 50, and **any damage** from any source interrupts. Some executions split into a kill part and a cancellable cosmetic part. Use the same idea: short grips are safe, long showy ones pay more and risk a rescue.
> - Keep PvP executions short (1.5 to 3 s). Players complain about long executions followed by a respawn timer, because the victim waits through both.

## 1. Death presentation options

| Option | Readability | Cost to make | Runtime cost | Network | Best for |
|---|---|---|---|---|---|
| Death clip (fall, held) | High, authored | 1 to 3 clips | Cheap | Like any clip | Story NPCs, bosses, a stylised game |
| Ragdoll | Medium, varied | Socket setup only | Physics on every client | Owner state changes ([[Ragdoll on R6]]) | Battlegrounds finishers, launches |
| Hybrid: recoil clip → ragdoll | High at the start, physical after | 1 to 2 short clips | Medium | Clip, then ragdoll | Most PvP games |
| Anchored topple (no clip, no physics) | Medium | Code only | Cheapest | Identical everywhere | Fallback, mobile-heavy servers |
| Fizzle or dissolve after | n/a | VFX | Cheap, local | Every client runs it | Hiding bodies before respawn |

The LihFolk reference project shipped this order: a death clip (hit recoil, onto both knees, onto the back, held) with sounds at 0.48 s (knees) and 1.3 s (back), a white-highlight fizzle at 1.55 s, and the camera moving to respawn at 2.45 s. Its fallback was an anchored 0.55 s topple to 84° with a cubic ease-out. It also needed a respawn watchdog after players got stuck anchored.

### Directional deaths
Pick the death recoil with the same direction maths as hits ([[Directional Hit Reactions on R6]]): `Death_FromFront` falls backwards, `Death_FromBack` pitches forwards. Two clips cover it. Side deaths fold into front or back. With a ragdoll, apply the killing hit's push to the torso when the ragdoll starts, so the body flies away from the attacker.

### Roblox death plumbing (docs)
- `Humanoid.Died` fires when Health reaches 0, and the Humanoid enters `Enum.HumanoidStateType.Dead`.
- `Humanoid.BreakJointsOnDeath` (default true) breaks the joints on death. Set it to false to keep the body for a clip or a ragdoll.
- `Humanoid.RequiresNeck` (default true) kills the Humanoid if the Neck is removed or disabled. Set it to false before ragdolling the neck.
- `Players.RespawnTime` sets the delay before a new character loads (default 5 s). With `Players.CharacterAutoLoads = false`, you call `Player:LoadCharacter()` yourself after the death presentation finishes.
- Whether the default `Animate` script and your tracks keep playing after `Dead` varies by setup. Many combat games avoid the question: they clamp Health above 0, play the death sequence from their own state machine, and only then set Health to 0 (or respawn directly). Test it with your rig.

## 2. Executions and finishers

### Kinds

| Kind | Example | Trigger | Length (rule of thumb) | Interruptible |
|---|---|---|---|---|
| Grip / execute on a knocked body | Deepwoken B | Press near a knocked body | 2 to 3 s, kill at about 80% | Yes: damage or stun on the gripper |
| Finisher on the killing blow | For Honor execution (heavy finisher on the last hit) | Last hit with a finisher input | 1.5 to 5+ s | Yes in For Honor: any damage |
| Cinematic finisher or ultimate | TSB or JJS ultimate ending | Ultimate hits | 2 to 6 s | Usually no (victim locked); see [[Multiplayer Cinematics and Fairness]] |
| AoE execute | Deepwoken Reaper-style bell | Ability in radius | Instant | n/a; players resent these, so keep them rare |

### For Honor lessons (community wiki and patch notes)
- **Length is a cost.** Healing scales with execution length (20 / 35 / 50 HP at ≤4 s / 4 to 5 s / >5 s), so a long execution is a deliberate risk in a team fight.
- **Any damage interrupts**, from heroes, soldiers or captains, including an ally hitting the victim. Rescue is always possible.
- **Two-part executions:** the kill portion, then a cosmetic portion that can be cancelled. The cosmetic tail never holds the executor hostage.
- **Revenge activation** was made non-interruptible by emotes in patch 1.05. Defensive comeback states must win over cosmetic animations.
- Player criticism: long executions on top of a respawn timer frustrate the victim. Keep the victim's wait short or give the victim a camera worth watching.

### Execution structure (paired, R6)

| Section | Executor clip | Victim clip | Server |
|---|---|---|---|
| Start | Reach and grab (6 to 12 f) | Knocked pose → pulled up or pinned | Pin both, set `KillAt = now + killTime` |
| Build | 0.6 to 1.5 s of wind-up and strikes | Reactions keyed to the strikes | Interrupt check every tick (the gripper's action token) |
| Kill point | Big strike, hold for hit-stop | Death snap | At `KillAt`: if not interrupted → route through the death pipeline (credit, drops, logs) |
| Tail | Follow-through, pose | Limp fall → ragdoll or held corpse pose | Executor can cancel from here; the victim is already dead |

Rules:
- **Author both rigs in one scene**, roots unkeyed, and record `victimOffset` and `victimEndOffset` ([[Paired Grab Animations]]). Executions are the most-watched paired clips, so offset errors show most.
- **Action4 on both clips**, set in code. Nothing else may override them visually.
- **The server times the kill.** Markers fire on clients for VFX and sound only ([[Server-side Animation Markers and Clip Timing]]). A client marker that triggers the kill is an exploit.
- **Interrupt on damage to the executor.** Release both: the victim returns to knocked (ragdoll on), the executor gets a short stagger. The victim's end pose for an interrupt is whatever the clip had, so author the build section so the victim is never far from the knocked pose.
- **Turn off the procedural flinch layer and the ragdoll sockets** on both bodies for the duration ([[Procedural Flinch Layer]], [[Ragdoll on R6]]).
- **Camera:** keep the executor's camera free in PvP (they need to see the rescue coming). A short cinematic camera is only safe when executions can't be interrupted ([[Cinematic Camera for Ultimates]]).
- **Variety:** 3 to 5 executions per weapon class, chosen by the player (For Honor style unlocks) or randomly. A short default plus longer showy ones fits the length-as-risk model.

### Grip animation craft (Deepwoken style)
1. **Readable from 30+ studs:** the executor's silhouette must say "executing" (raised weapon, planted stance) so allies can react in the 2 to 3 s window.
2. **Telegraph the kill point:** a hold or rising wind-up just before it, so rescuers know how long they have.
3. **Victim stays low** until the kill point: pinned, kneeling or held by the collar. An interrupted grip then drops the body without a pop.
4. **Weapon-class flavour:** a fist grip (neck snap or stomp), a blade grip (stab down), a heavy weapon (overhead crush). Share the timing data across classes so balance doesn't depend on the clip.

## Common mistakes

- `BreakJointsOnDeath` left true: the body falls apart instead of playing the death clip or ragdoll.
- `Humanoid.Died` used as the knock event in a knock-gate game, with revive logic built on a dead Humanoid.
- The kill applied by an animation marker or a client event instead of a server timer.
- Long executions with no interrupt and a long respawn timer on top: the victim waits through both.
- Paired executions with roots keyed in the clip, so the victim snaps on release.
- Death clips authored on flat ground, so bodies float or sink on slopes. LihFolk's reference project needed a runtime ground clamp for this.
- Bodies left anchored or in odd states after respawn (anchored root, `PlatformStand`, transparency). Add a respawn watchdog.

## Checklist

- [ ] Death presentation chosen (clip, ragdoll, hybrid, topple) and the same on every client.
- [ ] `BreakJointsOnDeath = false`, `RequiresNeck` handled, respawn timing controlled.
- [ ] Directional death recoil (front and back) or a push applied to the ragdoll.
- [ ] Knock versus death separated if the game has a knock gate.
- [ ] Executions are paired, Action4, with recorded offsets, server-timed kill and an interrupt rule.
- [ ] Cosmetic tail after the kill point is cancellable.
- [ ] Execution lengths fit the risk model. The victim's total wait is acceptable.
- [ ] Respawn watchdog clears anchors, states and transparency.

## Related
[[Combat Animation MOC]] · [[Carry Grip and Execute]] · [[Paired Grab Animations]] · [[Ragdoll on R6]] · [[Ragdoll and Get-up]] · [[Knockdown Get-up and Wake-up Options]] · [[Directional Hit Reactions on R6]] · [[Deepwoken Mechanics Reference]] · [[Ultimate Animation Workflow]]

## Sources
- Roblox Creator Docs, Humanoid (Died, BreakJointsOnDeath, RequiresNeck, HumanoidStateType.Dead): https://create.roblox.com/docs/reference/engine/classes/Humanoid
- Roblox Creator Docs, Players (RespawnTime, CharacterAutoLoads) and Player:LoadCharacter: https://create.roblox.com/docs/reference/engine/classes/Players
- For Honor wiki, Executions (healing by length, any damage interrupts, two-part cancellable executions; read via search summaries because the page returned HTTP 402): https://forhonor.fandom.com/wiki/Executions
- For Honor patch 1.05 notes (Revenge activation no longer interruptible by emotes): https://www.psu.com/news/32685/for-honor-update-1-0-5-patch-notes
- Steam community, For Honor thread on execution length and respawn wait (player opinion): https://steamcommunity.com/app/304390/discussions/0/4408543304942057887
- Deepwoken wiki, Terminology (knock, carry, grip/execute): https://deepwoken.fandom.com/wiki/Terminology_(game)
- LihFolk Vault V2: "Procedural Death Knockdown and Hit Reactions" (death clip timeline, topple, fizzle, respawn watchdog, ground clamp), "Ragdolls and Physics-Based Animation", "Snippets - Ragdoll"

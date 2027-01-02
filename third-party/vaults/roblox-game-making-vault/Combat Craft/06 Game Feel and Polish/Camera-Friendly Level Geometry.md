---
tags: [game-feel, camera, level-design, occlusion, poppercam, invisicam, spherecast, collision-groups, wall-splat, roblox]
source_confidence: medium (default camera occlusion rules read from the current PlayerModule Popper source in the Roblox Client Tracker on 2026-11-05; API from the creator docs; level rules from LihFolk and The Level Design Book; the custom-boom Luau is an untested sketch)
updated: 2026-11-05
---
# Camera-Friendly Level Geometry

> [!tldr]
> - **The default zoom camera ("Popper") ignores a part** if its combined transparency is 0.25 or more, if it has `CanCollide` off, if it is a `TrussPart`, or if it belongs to the camera subject's own assembly. It also skips every player character **[Source: PlayerModule Popper.lua]**. So decoration with `CanCollide = false` never pops the camera, and invisible barrier walls never block it.
> - **A custom shoulder camera does not inherit those rules.** Its own `Spherecast` hits invisible barriers, grass and banners unless you filter them. Put barriers and decoration in collision groups that the camera probe's `RaycastParams.CollisionGroup` does not collide with.
> - **The worst camera moment in a melee game is the wall splat.** The victim faces the attacker with their back to the wall, so the victim's camera is pinned between their head and the wall. Fade the splat wall locally (or swing the camera to the side) during wall stun instead of jamming the boom into the head.
> - Map rules that prevent most problems: **35+ studs** of clear height over fight floors, no 4–6 stud props in fight lanes, pillars at least a dash apart, interiors 14+ studs high and 16+ wide, and decoration set to no collide and no query.
> - **Test by walking**: back into every wall and corner, rotate 360°, jump under every ceiling, get splatted on every splat wall, on a tall phone and on PC.

Labels: **[Docs]** · **[Source]** (PlayerModule source, which Roblox can change in any release) · **[LihFolk]** · **[LDB]** · **[Rule of thumb]**.

## 1. What blocks the default camera

The default camera's occlusion mode is set with `StarterPlayer.DevCameraOcclusionMode` (per player: `Player.DevCameraOcclusionMode`). `Zoom` pulls the camera in front of obstacles; `Invisicam` keeps the distance and fades obstacles locally **[Docs]**.

In `Zoom` mode, the current Popper code allows a part to occlude only if **[Source]**:

| Condition | Code (paraphrased) | Level-design consequence |
|---|---|---|
| Mostly opaque | `1 - (1 - Transparency) * (1 - LocalTransparencyModifier) < 0.25` | Glass, fences and anything 25%+ transparent never pop the camera. Neither do invisible barrier walls |
| Collidable | The cast uses `RaycastParams.RespectCanCollide = true` (older path: `part.CanCollide`) | Decor with `CanCollide = false` lets the camera pass through, which is good for foliage and bad for a hollow building shell |
| Not the subject's assembly | `part:GetRootPart() ~= subjectRoot` | Welded accessories and held weapons never block |
| Not a truss | `not part:IsA("TrussPart")` | Ladders never block |
| Not a character | Every player's character is in the exclude list | Other fighters never pop your camera |

Raycasts also skip parts with `CanQuery = false` **[Docs]**, but `CanQuery` only takes effect when `CanCollide` is false (a collidable part is always queryable). For decoration, set all three: `CanCollide`, `CanQuery` and `CanTouch` to false. That keeps it out of the camera, out of hitbox queries ([[Combat Performance Budget at 20+ Players]]) and out of `Touched`.

**Invisicam** fades whatever is between the camera and the character, using `LocalTransparencyModifier` (client-only). It works per part, so one huge wall part vanishes completely, and it can reveal what is behind walls **[LihFolk]**. For an arena it is rarely needed. For interiors it can be switched on by zone.

## 2. Custom shoulder cameras

Our combat camera is an always-on shoulder camera ([[Combat Camera]]), so the boom collision is our own code. LihFolk's rules **[LihFolk]**:
- Cast a **sphere** (radius 0.5–1), not a ray, so the near plane does not slice into walls.
- Cast from the **pivot** (head or shoulder), not from the root.
- **In fast, out slow**: snap in at once, ease out with a 0.2–0.4 s half-life, so the boom doesn't pump past pillars.
- Below about 1.5 studs of boom, fade the local character with `LocalTransparencyModifier` instead of showing the back of the head.

What the map must give the probe:
- **Collision groups.** Create `CameraProbe`, `Barrier` and `Decor` groups. Set `CameraProbe` not to collide with `Barrier` or `Decor`, and set `params.CollisionGroup = "CameraProbe"` on the camera cast. The probe then ignores invisible walls and decoration, just like Popper does.
- **A `CameraFade` tag** on parts that may be faded instead of popping the camera: splat walls, thin interior walls and pillars.

Sketch (UNTESTED):

```lua
--!strict
-- Server, once at startup: collision groups the camera probe should ignore.
-- Collision-group methods now live on WorldRoot (Workspace); the PhysicsService versions are deprecated.
local Workspace = game:GetService("Workspace")
for _, name in { "CameraProbe", "Barrier", "Decor" } do
	if not Workspace:IsCollisionGroupRegistered(name) then
		Workspace:RegisterCollisionGroup(name)
	end
end
Workspace:CollisionGroupSetCollidable("CameraProbe", "Barrier", false)
Workspace:CollisionGroupSetCollidable("CameraProbe", "Decor", false)
-- Characters still collide with Barrier (the default). Map tooling sets part.CollisionGroup = "Barrier" / "Decor".
```

```lua
--!strict
-- Client: boom length for the shoulder camera. Called from the camera's render-step update.
local Workspace = game:GetService("Workspace")

local probe = RaycastParams.new()
probe.FilterType = Enum.RaycastFilterType.Exclude
probe.CollisionGroup = "CameraProbe"

local current = 12

local function boomLength(pivot: Vector3, back: Vector3, wanted: number, exclude: { Instance }, dt: number): number
	probe.FilterDescendantsInstances = exclude -- own character, ragdoll parts, VFX folders
	local hit = Workspace:Spherecast(pivot, 0.75, back.Unit * wanted, probe)
	local target = if hit then math.max(hit.Distance - 0.2, 0.5) else wanted
	if target < current then
		current = target                                        -- in: instant
	else
		current += (target - current) * (1 - math.exp(-dt * 3)) -- out: slow
	end
	return current
end
```

## 3. The wall-splat camera

The geometry of a splat: the victim is against the wall, facing the attacker. A shoulder camera sits behind the victim's head, which means **inside the wall**. The boom collapses to half a stud, and the victim's screen fills with the back of their own head for the whole wall stun. That is the moment they most need to see the follow-up coming.

Options, best first **[Rule of thumb]**:
1. **Fade the wall locally.** During `WallStun`, the victim's client uses `Camera:GetPartsObscuringTarget` with cast points at the root and head **[Docs]**. Any obstructing part tagged `CameraFade` gets `LocalTransparencyModifier = 0.6`, and the boom is allowed to stay at its normal length. Restore the parts on exit. Exactly one system may write `LocalTransparencyModifier` ([[Combat Camera]]: one owner per camera property).
2. **Swing the camera.** Rotate the camera yaw by 60–90° toward the open side for the stun, so it looks along the wall. This works without fades but disorients if overused.
3. **Short minimum boom plus body fade.** This is the fallback for walls that can't fade, such as huge terrain cliffs.

The attacker's camera is fine: it looks at the wall from the open side. The same fix applies to corner pressure in general (the defender with their back in a corner), so consider running option 1 whenever the local player's root is within about 4 studs of a `CameraFade` surface and they are in a hit or block state.

## 4. Map rules

| Rule | Number | Why |
|---|---|---|
| Clear height over fight floors | 35+ studs | Jump (about 7) + launcher (15–30) + camera above the head. LihFolk says 30+ for enclosed arenas **[LihFolk]** |
| Interior rooms and corridors | 14+ studs high, 16+ wide | LihFolk gives 12–14 high and 8 wide for a default camera; combat needs more width for dashes and the side offset of a shoulder camera **[LihFolk, adjusted]** |
| Props in fight lanes | None between 4 and 6 studs tall | The chest-high band blocks the camera when close and also stops dashes **[LihFolk]** |
| Pillar spacing | 22+ studs (one forward dash) | The boom has time to ease back out between pillars, so it doesn't pump |
| Space behind full cover | Leave open floor behind likely standing spots | A player backing into full cover gets a sudden close-up **[LihFolk]** |
| Thin overhead pieces (chains, banners, canopies) | `CanCollide`/`CanQuery` false, or out of the fight zone | Popper ignores them, but a custom probe may not |
| Large walls | Split at about room width if Invisicam or fades are used | Fades work per part |
| Camera lanes for cinematics | Nothing taller than 8 studs inside the ultimate camera lanes around arena centres | LihFolk's reference project kept boss and intro camera lanes clear for the same reason **[LihFolk]** |

The Level Design Book's process applies directly: measure the player and the camera in a gridded **metrics map**, then walk the blockout before any art **[LDB]**. Camera height and field of view change how big and fast the space feels, so lock the camera settings before building metrics.

## 5. Test protocol

1. Walk the arena with the shipped camera settings at 70 FOV and at the player's maximum FOV setting.
2. Back into every wall and every corner, then rotate the camera 360°.
3. Jump and get launched under every ceiling and overhang.
4. Get splatted on every `SplatWall` from several angles. The victim must still see the attacker.
5. Run past every pillar group while sprinting. Watch for boom pumping.
6. Repeat on a tall phone (more vertical view) and with graphics quality at the lowest level.
7. Run an ultimate cinematic at the arena centre and at the edge ([[Cinematic Camera for Ultimates]]).

## Common mistakes
- Hollow decorative shells with `CanCollide = false` in `Zoom` mode: the camera passes into the void behind them.
- A custom shoulder camera that hits invisible barriers and grass, because it casts against everything.
- Ignoring the victim's camera during wall stun, so the most important moment shows the back of a head.
- Two scripts writing `LocalTransparencyModifier` (a fade system and first-person body hiding), leaving parts stuck invisible.
- Low ceilings in combat interiors, so every launcher pushes the camera into the roof.
- Treating the Popper rules as an engine contract. They are script behaviour, so re-check after Roblox updates the PlayerModule or after forking it.

## Checklist
- [ ] Decoration: `CanCollide`, `CanQuery`, `CanTouch` off; in the `Decor` group.
- [ ] Invisible barriers in the `Barrier` group; the camera probe ignores both groups.
- [ ] Custom boom: sphere cast from the pivot, instant in, slow out, body fade at short boom.
- [ ] Splat walls and corner surfaces tagged `CameraFade`; the victim's wall-stun camera handled.
- [ ] Clear height, interior size, prop band and pillar spacing meet the table.
- [ ] Test protocol run on PC and a tall phone, at lowest graphics quality.

## Sources
- [Roblox Client Tracker: PlayerModule Popper.lua](https://github.com/MaximumADHD/Roblox-Client-Tracker/blob/roblox/scripts/PlayerScripts/StarterPlayerScripts/PlayerModule.module/CameraModule/ZoomController/Popper.lua) (`canOcclude`: transparency under 0.25, collidable, not the subject's assembly, not a truss; characters excluded; read 2026-11-05)
- [Roblox docs: DevCameraOcclusionMode](https://create.roblox.com/docs/reference/engine/enums/DevCameraOcclusionMode) · [Camera:GetPartsObscuringTarget](https://create.roblox.com/docs/reference/engine/classes/Camera#GetPartsObscuringTarget) · [BasePart (CanQuery, LocalTransparencyModifier, CollisionGroup)](https://create.roblox.com/docs/reference/engine/classes/BasePart) · [RaycastParams](https://create.roblox.com/docs/reference/engine/datatypes/RaycastParams) · [WorldRoot collision-group methods](https://create.roblox.com/docs/reference/engine/classes/WorldRoot) (PhysicsService versions marked deprecated, checked 2026-11-05) · [WorldRoot:Spherecast](https://create.roblox.com/docs/reference/engine/classes/WorldRoot#Spherecast)
- [The Level Design Book: Metrics](https://book.leveldesignbook.com/process/blockout/metrics)
- LihFolk Vault V2: Camera Obstruction Handling - Occlusion Modes, Fades and Collision; Combat Arena and Encounter Layout (cover heights and the camera, camera lanes, ceiling height)

Related: [[Game Feel MOC]] · [[Combat Camera]] · [[Air Combo Camera and Feel]] · [[Camera Shake]] · [[PvP Arena Design for Melee]] · [[Walls Ledges and Hazards in Combat]] · [[Throw Feel and Wall Impacts]]

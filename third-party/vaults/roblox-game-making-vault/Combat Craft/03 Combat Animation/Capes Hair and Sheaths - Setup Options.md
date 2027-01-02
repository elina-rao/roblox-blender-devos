---
tags: [combat-animation, secondary-motion, cape, hair, scarf, sash, sheath, coat, bones, skinned-mesh, constraints, r6, accessories, blender]
source_confidence: medium-low (API from Roblox docs; R6 attachment names and skinning rules from the LihFolk vault; skinned accessories on R6 and all tuning numbers unverified or rule of thumb)
updated: 2026-11-05
---
# Capes Hair and Sheaths - Setup Options

> [!tldr]
> - A recipe for each item, built on [[Procedural Secondary Motion on R6]]. **Cape, coat tails, long scarf:** a skinned MeshPart with a 3 to 4 strand bone grid driven by the spring chain. **Hair:** rigid by default; give the hero or clan hair 2 to 4 short stiff bone strands. **Sash, tassels, beads:** a chain of anchored client parts. **Sheath:** one single-axis spring on its own joint.
> - Mount points on R6: game items weld to the **Torso**. The cape root goes at the upper back (`BodyBackAttachment` is the standard back slot). The scarf root goes at the neck (`NeckAttachment`). The sheath goes at the waist (`WaistBackAttachment`, or your own attachment for a side carry). Check the attachment names on your R6 rig before relying on them.
> - Build cosmetics **on each client** from a server attribute (`Outfit = "Clan:Red;Sheath:Katana"`). The server never makes moving cosmetic parts.
> - Every cosmetic part: `Massless = true` if welded, `CanCollide`, `CanQuery` and `CanTouch` all false, no `Anchored` parts welded to the character (anchored parts are only for the client chain parts that `BulkMoveTo` positions).
> - Constraint versions (`HingeConstraint` sheath, `BallSocketConstraint` cape strips, `RopeConstraint` tassels) are fine for a 10-minute prototype. Replace them before playtests: they're separate assemblies, so `Massless` doesn't apply and their mass tugs the fighter.

Revised 2026-11-05: one default sheathe method across the vault. The sheath carries a **cosmetic copy** of the equipped weapon on the client-made Torso joint `SheathJoint`; draw and sheathe clips swap it with the held weapon (Motor6D `WeaponGrip`, Right Arm → `BodyAttach`) on their `Grab` / `Seat` markers. Moving the real weapon with a `Part0` swap (`WeaponRig.setDrawn` in [[Weapon Rigging on R6]]) is the alternative, pending [[Studio Test Plan]] S2-16 (inconsistency 14 in [[Styl Weapon Recipe Book]]).

Labels: **[Docs]** · **[LihFolk]** · **[DevForum]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Item-by-item recipes

| Item | Recommended setup | Points or bones | Clip and readability guard | Fallback for low-end or far away |
|---|---|---|---|---|
| **Cape** | Skinned MeshPart welded to the Torso at the upper back, 3 strands × 5 to 6 bones, spring chain → Bones | 15 to 18 | Back plane + leg allowance; mid-thigh max; calm factor in startup | Rest pose (rigid) |
| **Coat tails** (long coat, haori) | Rigid coat body welded to the Torso + 2 skinned tail flaps (left and right of the spine), 4 bones each | 8 | Split at the sides so the legs show; strong leg allowance | Rigid flaps |
| **Scarf** (anime trailing scarf) | Rigid wrap welded at the neck + 1 or 2 skinned tails, 6 bones, low gravity, loose | 6 to 12 | Tails drift **back**, never forward over the face; cap the hit impulse | Short rigid tail |
| **Hair** | Rigid accessory by default. Hero/clan hair: 2 to 4 strands × 2 to 3 bones, stiff (high stiffness, cone 10 to 20°) | 4 to 12 | Head-top silhouette must stay the same shape. Bounce, don't flow | Rigid |
| **Sash / belt tassel / prayer beads** | Chain → anchored client parts (`BulkMoveTo`), 4 to 6 segments | 4 to 6 | Short; same colour value as the outfit | Hide |
| **Sheath / scabbard** | Its own `Motor6D` (or weld) from the Torso, with one spring angle on `C0` | 1 | Must not swing into the weapon arm's draw path | Rigid |
| **Earrings, charms, pouch** | Single spring (as sheath) | 1 | Tiny | Rigid |
| **Ponytail / long braid** | Chain → Bones, 4 bones, back plane on the **Head** (back face +Z 0.5) and Torso | 4 | Keep above the shoulder blades in combat | Rigid |

## 2. Cape: skinned mesh pipeline

1. **Model in Blender** a cape plane with some thickness: 2 studs wide at the top and about 3 studs long (mid-thigh on R6). Use around 300 to 800 tris, which is plenty for a cape at combat distance. [Rule of thumb]
2. **Bones:** 3 vertical strands (left, centre, right), each a chain root to tip of 5 to 6 bones. The roots sit along the top edge. Bone transforms must be frozen (scale 1, rotation 0) and each vertex can take at most **4 influences**. [LihFolk citing Docs]
3. **Weights:** each column of vertices follows its strand, blending smoothly to the neighbours. The top row is weighted 100% to the roots, so the collar never moves.
4. **Import** with the 3D Importer as a MeshPart. The Bones appear under it. Name them `Cape_L_1..6`, `Cape_C_1..6`, `Cape_R_1..6`.
5. **Mount (client):** clone the MeshPart, set `Massless`, `CanCollide`, `CanQuery` and `CanTouch` to false, and weld it to the Torso with a `WeldConstraint` or `RigidConstraint` at an offset that puts the collar at the upper back (Torso local about `(0, 0.8, 0.55)`).
6. **Simulate:** one `SpringChain` per strand. The root `Attachment` sits on the Torso at the strand's top, and the rest direction is Torso `(0, -1, 0.15)` (hangs down, slightly away from the back). Pass the strand's bones as the renderer.
7. **Link strands sideways (optional):** after each step, nudge neighbouring strands' points toward their rest spacing. This stops strands crossing on sharp turns. With 3 strands it's often unnecessary. [Rule of thumb]

Notes:
- `Bone` inherits from `Attachment`. `CFrame`/`WorldCFrame` are the **rest** frame; `Transform` is the animated offset; `TransformedWorldCFrame` is where the bone is now. **[Docs]** The sketch assigns `WorldCFrame` directly on the client. That's fine because bones aren't replicated or serialized **[Docs]**, and absolute assignment can't accumulate.
- **Skinned MeshPart as an R6 accessory or weld:** the bones live inside the MeshPart, not in the rig, so the R6 body type shouldn't matter. **[Unverified]** Test a skinned cape on a live R6 avatar on mobile before committing art time.
- **Player UGC capes and hair** are rigid and have no bones, so you can't animate them. Your filter drops back items anyway ([[Avatar Filtering for Fair Combat]]).

## 3. Hair

- The **head-top is the only free silhouette slot on R6** ([[R6 Silhouette and Readability]]). Motion must keep the outline recognisable. Spiky anime hair should **bounce** (stiff springs, cone 10 to 20°, short chains) and not flow.
- Back the strands with the Head's back plane, plus the Torso back plane for anything past the neck.
- Long flowing hair (past the shoulders) behaves like a scarf: low gravity, loose, calmed during startup.
- Most players wear their own UGC hair (rigid, kept by the avatar filter if it's within size caps). Secondary motion on hair is only for game-made styles. Don't build a system expecting most heads to move.

## 4. Sheath and other single-pivot items

The cheapest secondary motion: one damped spring angle driven by the Torso's acceleration.

- Joint: a `Motor6D` named **`SheathJoint`** from the Torso to the sheath's root part (`Handle` if it's an accessory). Create it on each client so the Animator ignores it; no clip keys it. Write `C0 = baseC0 * CFrame.Angles(angle, 0, 0)` every `PreRender`. Writing `C0` keeps you out of the Animator's way. [LihFolk]
- Spring input: the Torso's velocity change in Torso space between frames. Forward acceleration swings the tip back. Use a 3 to 4 Hz spring with a damping ratio of about 0.4, clamped to ±25°. [Rule of thumb, from the LihFolk spring tables]
- **Readability and gameplay:** the drawn weapon is a separate held model on `WeaponGrip` ([[Weapon Rigging on R6]]). The sheath is cosmetic and must never collide with the draw path. If it does, rotate the rest pose, don't add collision.
- **Sheathed weapon (default):** weld a cosmetic, non-colliding copy of the equipped weapon into the sheath, on the same client. While sheathed, hide the held weapon and show the copy; the draw clip's `Grab` marker swaps them one way and the sheathe clip's `Seat` marker the other (the server's `WeaponDrawn` attribute covers a missed marker). Alternative: move the real weapon with a `Part0` swap to the Torso, unverified with clips ([[Studio Test Plan]] S2-16). Draw and sheathe recipes: [[Styl Weapon Recipe Book]].
- Constraint version (prototype only): a `HingeConstraint` with `LimitsEnabled`, `LowerAngle`/`UpperAngle` about ±25°, and a little `Restitution` gives the same one-axis swing. But the sheath becomes its own assembly and its mass counts.

## 5. Sash, tassels, beads: anchored part chains

- Client-made parts, `Anchored = true`, `CanCollide`/`CanQuery`/`CanTouch` false, `CastShadow` false for tiny pieces.
- Move them all at once each frame with `Workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)`. One call for every chain on screen.
- Segment ends overlap slightly, or use rounded meshes, so gaps don't show at bends.
- `RopeConstraint` is not a cloth or rope simulation. It's a **maximum distance** limit with a drawn line: it pulls, never pushes, doesn't collide, can't wrap and has no sag of its own. **[Docs + LihFolk]** It's fine for a tassel that only needs to "stay within N studs" in a prototype, and wrong for anything that should drape.

## 6. Constraint prototypes: what they're good for

If you want a fast prototype in Studio before the chain code exists:

| Constraint | Use | Required settings | Why it's temporary |
|---|---|---|---|
| `BallSocketConstraint` strips (cape of 4 × 3 parts) | Fast cape mock-up | `LimitsEnabled`, `UpperAngle` 30 to 45, `TwistLimitsEnabled` ±10; `MaxFrictionTorque` small to stop endless swinging; `Restitution` 0 | Separate assemblies: mass tugs the character, jitter at the Torso overlap, replicated if the server makes them |
| `HingeConstraint` sheath | One-axis swing | `LimitsEnabled`, `LowerAngle`/`UpperAngle`, `Restitution` low | Same |
| `RopeConstraint` tassel | Dangle within a distance | `Length`, `Restitution` 0 | No collision, no sag, no wrapping |

Make prototype parts **on the client** (no replication), give them minimum-density `CustomPhysicalProperties`, and put them in a collision group that collides with nothing.

## 7. Building cosmetics from the outfit attribute (outline)

1. The server sets `character:SetAttribute("Outfit", "Cape:ClanRed;Scarf:None;Sheath:Katana")` from player data ([[Character Customisation for Combat Games]]).
2. Each client, on character added and on the attribute changing: destroy the old cosmetic folder; clone templates from `ReplicatedStorage.Cosmetics`; weld rigid bodies; create a `SpringChain` per strand.
3. Destroy everything on `character.Destroying`. `SpringChain` already drops chains whose torso is gone.
4. Hide all cosmetics in first person or while the camera is inside the character, and during paired grabs and executions if they clip ([[Paired Grab Animations]]).

## Common mistakes
- Making moving cape parts on the server: physics replication and knockback drift.
- Giving every cosmetic long bone chains: GPU skinning cost scales with bones × visible fighters.
- Hair that flows like cloth and loses the head-top silhouette.
- Scarf tails blowing forward over the face or across the weapon arm.
- Sheaths that swing into the draw path, "fixed" with collision instead of a new rest angle.
- Forgetting the Head back plane for ponytails, so the braid clips into the head on turns.
- Treating `RopeConstraint` as a rope simulation.
- Expecting a skinned cape to work on R6 without testing it on a live avatar.

## Checklist
- [ ] Each item has a recipe from the table and a far or low-end fallback.
- [ ] Cape: 3 strands × 5 to 6 bones, at most 4 influences per vertex, frozen transforms, mid-thigh length.
- [ ] Hair: stiff and bouncy, head-top silhouette preserved.
- [ ] Sheath: `C0` spring on a client-made `SheathJoint`, ±25° clamp, clear of the draw path; cosmetic weapon copy swapped on `Grab` / `Seat`.
- [ ] Every cosmetic is built on the client from the `Outfit` attribute; nothing is replicated.
- [ ] No cosmetic is queryable or collidable; constraint prototypes are removed before playtests.
- [ ] Skinned accessory tested on a live R6 avatar on mobile.

## Sources
- [Roblox docs: Bone](https://create.roblox.com/docs/reference/engine/classes/Bone) · [HingeConstraint](https://create.roblox.com/docs/reference/engine/classes/HingeConstraint) · [RopeConstraint](https://create.roblox.com/docs/reference/engine/classes/RopeConstraint) · [BallSocketConstraint](https://create.roblox.com/docs/reference/engine/classes/BallSocketConstraint) · [Workspace (BulkMoveTo)](https://create.roblox.com/docs/reference/engine/classes/Workspace)
- [Roblox docs: Global wind](https://create.roblox.com/docs/environment/global-wind)
- DevForum: [PhysBone](https://devforum.roblox.com/t/physbone-streamlined-bone-simulation-plugin/4969167) (root-to-tip chains, first bone fixed, damping/elasticity/stiffness/inertia/gravity settings) · [SmartBone 2](https://devforum.roblox.com/t/smartbone-2-simulated-physics-and-collision-solution-for-bones/2728928) · [Cloth physics simulation](https://devforum.roblox.com/t/cloth-physics-simulation/2620873)
- LihFolk Vault V2: Accessories and Armor That Follow Animation (accessory weld to one part, BodyBackAttachment, Massless rules); Bones and Skinned Meshes (4 influences, frozen transforms, budget by bones × instances); Ropes Chains and Soft Bodies; Idle Breathing and Secondary Motion; Springs Damping and Smoothing

Related: [[Procedural Secondary Motion on R6]] · [[Weapon Rigging on R6]] · [[R6 Silhouette and Readability]] · [[Avatar Filtering for Fair Combat]] · [[Combat Animation MOC]]

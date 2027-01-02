---
tags: [combat-animation, silhouette, readability, r6, avatar, art-direction, character-design, hurtbox, pvp]
source_confidence: medium (R6 part sizes and Highlight facts from Roblox docs; TF2 read order from the Game Developer write-up of Valve's talk; pixel sizes derived from the default camera; accessory effects on readability are rule of thumb and community reports)
updated: 2026-11-05
---
# R6 Silhouette and Readability

> [!tldr]
> - An R6 body is a **flat slab**: 4 studs wide from the front, **1 stud deep from the side**, 5 studs tall. Every R6 player has the same outline, so readability comes from five things only: **pose, held weapon, head-top shape (hair, hat), value blocks (shirt, pants, skin) and markers**.
> - With the default 70 degree camera on a 1080 px screen, an R6 body is about **3,860 / distance px tall** (Derived): ~190 px at 20 studs, ~130 px at 30, ~65 px at 60. The **face is illegible past ~25 studs**, so nothing gameplay-relevant may live in faces.
> - Combat read order (adapted from TF2): **friend or foe → state (attacking, blocking, stunned) → weapon class → identity**. Cosmetics may only win the last slot.
> - What breaks it: **back items and wings** (hide the arm swing and look like weapons), **shoulder pets** (cover the attacking arm), **huge hats** (inflate the visual box past the hurtbox), **auras and emissive items** (fake telegraph colours), **headless and thin-leg packages** (visual parts missing while the hurtbox stays), **all-black looks on dark maps**.
> - The rule: **what you see is what you can hit, within about half a stud.** Strip or limit anything outside that envelope ([[Avatar Filtering for Fair Combat]]).

Labels: **[Docs]** Roblox docs · **[Derived]** maths from documented values · **[Rule of thumb]** · **[Reported]** DevForum or community · **[Observed]** footage, unverified.

This note is about the **body and outfit** as a readable shape. For key poses and line of action, see [[Posing and Silhouette on R6]].

## 1. The R6 shape you are designing around

| Part | Size (studs) | What it can say in a fight |
|---|---|---|
| Head | 2 × 1 × 1 | Facing and identity (hair, hat, face up close) |
| Torso | 2 × 2 × 1 | Team, clan or class marker; chest detail; lean shows commitment |
| Each arm | 1 × 2 × 1 | **The main attack tell.** Swing direction, guard height, weapon hand |
| Each leg | 1 × 2 × 1 | Stance width, step direction, kicks |

Sizes from the R6 rig as used in [[Hitboxes vs Hurtboxes and Reach]]. R6 ignores body scale values: the docs say scale "doesn't affect R6 body types" **[Docs]**, so every player is the same 5-stud slab.

Consequences:
- **Same outline for everyone.** That is the fairness win of forcing R6 (equal hurtboxes, no tiny or invisible bundles). It is also the readability problem: two players differ only in pose, weapon, head-top and colour.
- **The side view is a 1-stud column.** From the side, a guard and an idle look nearly the same. Animations must push limbs out of the body's depth (see the torso yaw and joint detachment in [[Posing and Silhouette on R6]]).
- **The head-top is the only free silhouette slot.** Hair and hats are where anime identity lives on R6 (spiky hair, horns, ears). Keep it, but cap its size.
- **The arms are sacred.** Anything that covers or mimics an arm (shoulder pets, arm wraps with long ribbons, floating hands) steals the most important tell.

## 2. How big a player is on screen

Height on screen in pixels = screen height × body height ÷ (2 × distance × tan(FOV ÷ 2)). With `FieldOfView` 70 (the default) and a 1080 px tall viewport, a 5-stud body is about 3,856 ÷ distance px **[Derived]**.

| Distance (studs) | Body height (px, 1080p) | Head (px) | What still reads |
|---|---|---|---|
| 10 (melee) | ~385 | ~77 | Everything, including the face |
| 20 (mid) | ~190 | ~39 | Pose, weapon, hair shape, shirt/pants blocks, markers; face barely |
| 30 | ~130 | ~26 | Pose, weapon silhouette, big colour blocks, head-top shape |
| 60 | ~65 | ~13 | Overall pose, team colour, value contrast with the floor |
| 100 | ~39 | ~8 | Value against the background only |

On a phone the viewport is physically smaller, so divide comfortably-readable distances by about 1.5 to 2 **[Rule of thumb]**. Camera FOV punches ([[Combat Camera]]) shrink everyone further for a moment.

Design bands (adapted from the LihFolk distance bands): fights happen in the **10 to 25 stud** band, third parties and approach in the **25 to 80** band. Characters must read their state in the first band and their **team and threat** in the second.

## 3. Read order for a PvP fighter

Valve's TF2 art director described a deliberate read order: team colour first, then class silhouette, then chest-level detail such as the weapon. TF2 also darkens the lower body and lightens the upper torso, and puts fine detail (patches, bandoliers) on the chest where the weapon is **[Game Developer write-up of the 2008 talk]**. Overwatch commentary makes the related point that silhouettes should stay recognisable when partly hidden.

Adapted for an R6 anime PvP game:

| Priority | Question the player asks | Carried by | Owned by |
|---|---|---|---|
| 1 | Friend or foe? | Clan or party marker, ally outline, nameplate colour | The game ([[Character Customisation for Combat Games]]) |
| 2 | What is it doing? | Pose, telegraph VFX, status VFX | Animation and VFX ([[Status Effect VFX Language]], [[Persistent Body VFX on R6]]) |
| 3 | What weapon? | Held weapon silhouette, stance | Weapon models ([[Weapon Classes Overview]], [[Weapon Rigging on R6]]) |
| 4 | Who is it? | Hair, hat, shirt and pants, face | The player |

Rules that follow:
- A cosmetic may never answer questions 1 to 3 wrongly. **A sword accessory on the back answers question 3 with a lie.** A glowing red hat answers question 2 with a lie (it looks like hyperarmor).
- Questions 1 to 3 must survive at 30 studs; question 4 can fail there.

## 4. Value: where the eye goes

- **Upper body lighter, lower body darker** (TF2's gradient). On R6 that means shirt lighter than pants or boots. You can't force players' clothes, but you can make every game-made outfit and default template follow it ([[Character Customisation for Combat Games]]).
- **Body versus floor.** A character within about 10% of the floor's value disappears ([[Lighting for Combat Readability]]). All-black clothing plus black skin on a dark Depths-style arena is the classic failure. Options: clamp body colour value (a filter choice), keep floors mid-value, turn on the dark-region outline Highlight.
- **Saturation budget.** VFX should be the most saturated thing on screen ([[Color and Value for Readable VFX]]). Fully saturated neon outfits compete with telegraphs. You can't stop shirts being bright, but you can strip **Neon material and emitters** from accessories.

## 5. What player avatars do to readability and hitbox honesty

| Avatar element | On R6 | Readability harm | Hitbox honesty harm | Default policy (rule of thumb) |
|---|---|---|---|---|
| Hair | Rigid accessory, renders | Low; it's identity | Low if small | **Keep**, cap size |
| Hats | Rigid accessory | Medium if tall or wide | **High** if queryable: a hit on the hat counts as a body hit | Keep 1, cap size, `CanQuery = false` |
| Face accessories (glasses, masks) | Rigid | Low | Low | Keep 1 |
| Neck (scarves) | Rigid | Low to medium (long scarves trail) | Low | Keep 1, cap size |
| Shoulder (pets, pauldrons) | Rigid | **High**: covers the attacking arm | Medium | **Drop** |
| Back (wings, capes, swords, backpacks) | Rigid | **High**: hides arm swing, wings double the width, back swords mimic weapons | High | **Drop** (game-issued capes only) |
| Front and waist | Rigid | Medium (belts fine, big front items not) | Medium | Drop, or allowlist |
| Layered clothing (jackets, 3D shirts) | Generally doesn't render on R6 player avatars **[Reported]** | None, but players see "my outfit is gone" | None | Drop; say so in the loading screen |
| Packages (body part bundles) | R6 uses package meshes | **High**: headless and thin-leg packages hide parts that are still hittable | **High** | Force blocky parts |
| Auras, particles, sounds, lights in accessories | Render | **High**: fake telegraphs and status colours | None | Strip |
| Body colours | Render | Medium (black on black floors) | None | Keep, optionally clamp value |
| Classic Shirt, Pants, T-shirt | Render (R6's main outfit layer) | Low | None | Keep |

Layered clothing note: a DevForum launch post said layered clothing would not work on R6 because it relies on skinned meshes, and later threads still describe it as not compatible with R6 **[Reported]**. The current appearance docs say layered accessories can work on non-R15 models if you add a Weld yourself **[Docs]**, so this may change. Test with a real jacket before relying on either.

Community history worth knowing: a 2024 DevForum feature request described tiny and fully transparent UGC bundles that made players nearly invisible in PvP; Jailbreak responded with a minimum hitbox. Forcing blocky R6 bodies removes that whole class of problem **[Reported]**.

## 6. The honesty envelope

Define one envelope per character: the R6 body box plus padding. Anything visual outside it should be removed or shrunk, and nothing cosmetic may be queryable.

| Envelope edge | Body box (from root) | Padding (rule of thumb) | Why |
|---|---|---|---|
| Sides (X) | ±2 studs (arms) | +0.75 | Hair and small hats; no wings |
| Top | +2 studs (head top) | +1.5 | Anime hair and horns live here |
| Bottom | −3 studs (feet) | small | Nothing hangs below the feet |
| Front and back (Z) | ±0.5 | +1.0 | Hair at the back of the head, short scarves |

Inside the envelope, a sword that visibly grazes a hat and misses reads as a near miss. Outside it ("I hit his wing and nothing happened"), players stop trusting the hitboxes. The code for this is in [[Avatar Filtering for Fair Combat]].

## 7. Testing silhouettes

1. **Lineup test.** Spawn 8 filtered characters built from varied real avatars in a row at 10, 30 and 60 studs. Use `Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R6)` with each filtered description, or record live players in a playtest.
2. **Black fill.** Put a `Highlight` on each with `FillColor` black, `FillTransparency` 0, `OutlineTransparency` 1, `DepthMode` Occluded (a LihFolk command-bar trick). Can you still tell guard from idle from wind-up, and which weapon each holds? Remove the Highlights afterwards: no more than 255 render at once **[Docs]**.
3. **Greyscale.** World `ColorCorrectionEffect.Saturation = -1`. Fighters must separate from the floor by value ([[Lighting for Combat Readability]]).
4. **Worst-case avatars.** Test with: the biggest hair you can find, a tall top hat, wings, a shoulder pet, a headless package, an all-black look, a neon or particle hat. Check each is stripped, capped or still fair.
5. **Two-client check.** Strike at hats and hair from both clients. A hit should only register on the body ([[Training Dummies for Combat Testing]]).

## Common mistakes

- Treating R6 as "readability solved". It equalises hurtboxes but makes everyone the same shape, so pose, weapon and markers must carry the read.
- Putting information in faces (expressions for stun or charge). Nobody sees faces past 25 studs.
- Letting back accessories through. Wings and back swords hide the arm and lie about the weapon.
- Shoulder pets on the attacking arm.
- Accessory handles left queryable, so the hurtbox grows by the size of the hat.
- Particle or neon accessories that look like status effects or telegraphs.
- Headless and thin-leg packages on a game that claims equal hurtboxes.
- Testing silhouettes only on the default blocky dummy instead of real, messy avatars.

## Checklist

- [ ] Read order written down: friend/foe, state, weapon, identity; cosmetics only in the last slot.
- [ ] Gameplay-critical states read at 30 studs on a phone-sized viewport.
- [ ] Honesty envelope chosen (body box plus padding) and enforced by the filter.
- [ ] Back, shoulder and layered items dropped; hats and hair capped; packages forced blocky.
- [ ] All accessory parts `CanQuery`, `CanTouch` and `CanCollide` false and `Massless` true.
- [ ] Emitters, lights, sounds and Neon stripped from accessories.
- [ ] Lineup, black-fill, greyscale and worst-case avatar tests passed.

## Related

[[Combat Animation MOC]] · [[Posing and Silhouette on R6]] · [[Avatar Filtering for Fair Combat]] · [[Character Customisation for Combat Games]] · [[Avatars in Roblox Combat Games]] · [[Hitboxes vs Hurtboxes and Reach]] · [[Lighting for Combat Readability]] · [[Color and Value for Readable VFX]] · [[Cosmetic Monetisation for Combat Games]]

## Sources

- Roblox docs, Character appearance (scale "doesn't affect R6 body types"; layered accessories on non-R15 need a Weld): https://create.roblox.com/docs/characters/appearance
- Roblox docs, Highlighting (255 limit): https://create.roblox.com/docs/effects/highlighting
- Roblox docs, Players.CreateHumanoidModelFromDescriptionAsync and HumanoidDescription (creator-docs YAML, read 2026-11-05): https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/HumanoidDescription.yaml
- Game Developer, "In-Depth: How Valve Makes Art To Enhance Gameplay" (TF2 read order, value gradient, chest detail; paraphrased): https://www.gamedeveloper.com/art/in-depth-how-valve-makes-art-to-enhance-gameplay
- Valve, Illustrative Rendering in Team Fortress 2 (NPAR 2007 slides; already summarised in [[Lighting for Combat Readability]]): https://cdn.fastly.steamstatic.com/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2_Slides.pdf
- Medium, "Character Readability in Team Fortress 2 and Overwatch" (search excerpt: shape language keeps silhouettes recognisable when partly obscured): https://medium.com/@xavierck/character-readability-in-team-fortress-2-and-overwatch-68c41d454465
- DevForum, "Layered Clothing on R6 Characters" (2024; not compatible with R6 normally, workarounds): https://devforum.roblox.com/t/layered-clothing-on-r6-characters/2844228
- DevForum, "3D Layered Clothing is now available" (launch-era statement that R6 is unsupported because of skinned meshes; search excerpt): https://devforum.roblox.com/t/3d-layered-clothing-is-now-available/1517745
- DevForum, "Small & Invisible Avatars Wreaking Havoc on Games" (2024): https://devforum.roblox.com/t/small-invisible-avatars-wreaking-havoc-on-games/3172363
- LihFolk Vault V2: Shape Language and Silhouette Testing (roster test, Highlight silhouette trick); Proportion Exaggeration and Gameplay Distance (distance bands); Avatar Body Types and Scale in Gameplay

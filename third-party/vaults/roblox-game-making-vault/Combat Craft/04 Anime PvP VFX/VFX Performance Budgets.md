---
tags: [vfx, performance, budgets, mobile, overdraw, particles, culling, roblox]
source_confidence: medium-high (limits from the Roblox docs; budgets measured in the vault's reference project; mobile thresholds rule of thumb)
updated: 2026-11-05
---
# VFX Performance Budgets

> [!tldr]
> - **Overdraw scales with screen area, simulation scales with particles alive, and draw calls scale with piece count.** One 40-stud transparent puff in the camera's face can cost more than 300 small sparks.
> - Hard limits **[Docs]**: 400 particles/s per emitter on desktop and **100/s on mobile**; Lifetime capped at 20 s; flipbooks need 1024² sheets (engine warning; docs now say "exact multiple of the layout") and may be disabled on low-memory devices; 255 Highlights on screen, with the first costing up to about 1 ms of GPU on mobile.
> - Budget three things: **per cast** (what one effect contains), **per caster over a window** (spam), and **per client view** (global cap with onlooker reduction). Measured reference: about 3,200 particles per 2 s per caster, onlookers at half; at most 3 large pieces per cast; about 35% screen coverage per cast (55% for ultimates); lives at most 1.4 s **[Measured, LihFolk reference project]**.
> - Starting budgets for a 12-player anime PvP server on a mid phone: M1 hit ≤ 40 particles; skill ≤ 150; ultimate ≤ 600 for the caster; total alive on one client ≤ about 1,500-2,000 **[Rule of thumb, verify with your own profiling]**.
> - Pools instead of Clone and Destroy; no shadows on VFX lights; property writes once at load; one governor degrades decor and never gameplay telegraphs.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Where the cost goes

| Cost | Driver | Lever |
|---|---|---|
| Fill rate / overdraw | transparent screen area × stacked layers **[Docs]** | smaller sprites, fewer stacked layers, high transparency fast on large pieces, keep big pieces off the camera line |
| Simulation | particles alive (`Rate × Lifetime` + bursts) | shorter lives, fewer streams, lower counts for onlookers |
| Draw calls | distinct emitters, beams, trails, meshes, textures; particles and decals "don't batch well" **[Docs]** | fewer, richer emitters; shared textures; reused MeshIds batch **[Docs]** |
| Instance churn | Clone and Destroy per hit | pools ([[Building an Effect Library]]) |
| Property churn | scripts writing emitter properties often (the docs warn of a "dramatic" impact) | set at load, then just `Emit` |
| Lights and shadows | shadow-casting lights are expensive **[Docs]** | `Shadows = false`, small `Range`, at most about 2 per kit |
| Highlights | the first one is expensive on mobile, and mobile cost scales with screen area **[Docs]** | one persistent per character, animate properties |
| Script per frame | many tweens or RenderStepped loops | one shared stepper, idle when nothing is alive |

## 2. Budget table (starting point)

| Effect | Peak particles | Pieces (emitters + beams + trails + meshes) | Large pieces | Life | Label |
|---|---|---|---|---|---|
| M1 hit | ≤ 40 | ≤ 4 | 0 | ≤ 0.5 s | Rule of thumb |
| Heavy / finisher | ≤ 100 | ≤ 8 | 1 | ≤ 0.9 s | Rule of thumb |
| Skill | ≤ 150-250 | ≤ 12 | ≤ 2 | ≤ 1.4 s | Rule of thumb / vault life cap |
| Ultimate | ≤ 600 (caster view) | ≤ 25 | ≤ 3 + 1 floor | ≤ 2.0 s (floors 2.8 s) | vault-measured life caps |
| Aura (looping) | ≤ 80 alive | ≤ 8 | 0 | continuous | Rule of thumb |
| Crater | ≤ 20 rocks + 30 debris particles | | 0 | rocks 5-7 s | Rule of thumb |

**Worked sum:** 12 players, 8 in one fight each landing about 2 M1s per second. Own effects: 2 × 40 = 80. Seven onlookers at half detail: 7 × 2 × 20 = 280. Two auras: 160. Total about 520 alive, which is fine. Four simultaneous ultimates: 600 + 3 × 300 = 1,500 on top of that, which is at the edge for phones. So you need a **global cap**, and the governor drops onlooker decor first **[Rule of thumb arithmetic, vault method]**.

## 3. Mobile specifics

- **100 particles/s per emitter cap on mobile** **[Docs]**. A stream designed at `Rate` 300 silently becomes a third as dense, so design streams at ≤ 100/s and rely on bursts (`Emit`) for density.
- **Overdraw is the phone killer.** Full-screen glows, big smoke and domes near the camera cost more than counts. Make large pieces mostly transparent within about 0.1-0.15 s, and fade pieces near the camera.
- **Flipbook memory:** low-memory devices may disable flipbooks **[Docs]**. Your effect must still read with the first frame only, so test that.
- **Graphics quality:** test with Studio's Editor Quality Level at lowest and highest **[Docs]**. `UserGameSettings.SavedQualityLevel` often reports `Automatic`, so an in-game VFX quality option is the reliable signal (vault).

## 4. A minimal governor

```lua
--!strict
-- Decides detail for an incoming effect from a rolling particle estimate.
local Governor = {}

local GLOBAL_CAP = 1800 -- estimated particles alive on this client; tune per device tier
local estimate = 0

function Governor.request(cost: number, isGameplay: boolean): number
	-- Gameplay telegraphs and confirms are never skipped, only simplified.
	local headroom = GLOBAL_CAP - estimate
	local detail: number
	if headroom >= cost then
		detail = 1
	elseif headroom >= cost * 0.35 then
		detail = math.max(0.35, headroom / cost)
	else
		detail = if isGameplay then 0.35 else 0
	end
	if detail > 0 then
		local added = cost * detail
		estimate += added
		-- Approximate decay: release the estimate after a typical effect life.
		task.delay(1.2, function()
			estimate = math.max(0, estimate - added)
		end)
	end
	return detail
end

return Governor
```

Store each template's precomputed `cost` (sum of `EmitCount` + `Rate × Lifetime.Max` of streams) as an attribute at load. The vault's full governor adds per-caster windows, distance tiers and pieces and lights counting.

## 5. Measuring

- **MicroProfiler** (Ctrl+F6) during a scripted 8-dummy brawl; look at render and particle simulation time.
- **Render stats** (Shift+F2) for draw calls **[Docs]**.
- **Developer Console → Memory** for graphics texture and particle memory before and after a 5-minute fight. The curve should flatten, not climb.
- Test on a real mid-range Android phone. The emulator in Studio does not reproduce GPU fill-rate limits **[Rule of thumb]**.

## Common mistakes

- Budgeting particle count but ignoring overdraw from big transparent sprites.
- Streams designed above 100/s that look sparse on phones.
- Clone and Destroy per hit (GC hitches every few seconds in long fights) **[Measured, vault]**.
- Shadow-casting PointLights in hit effects.
- Culling gameplay telegraphs under load (a balance bug, not an optimisation).
- Writing emitter properties every frame for "dynamic" effects.

## Checklist

- [ ] Per-cast, per-caster and per-client budgets written; template cost attributes computed.
- [ ] Streams ≤ 100/s; density from bursts.
- [ ] Large pieces transparent within about 0.15 s; at most 3 large pieces per cast.
- [ ] Pools capped; no shadows on VFX lights; Highlights persistent.
- [ ] Governor reduces onlooker decor first; telegraphs flagged.
- [ ] Profiled in an 8-player brawl on a real phone.

## Sources

- Roblox docs, Particle emitters (rate caps, flipbook memory, fill rate): https://create.roblox.com/docs/effects/particle-emitters
- Roblox docs, Improve performance: https://create.roblox.com/docs/performance-optimization/improve
- Roblox docs, Highlighting (limits and mobile cost): https://create.roblox.com/docs/effects/highlighting
- LihFolk Vault V2: VFX Performance Budgets and Culling (measured budgets, governor), Juice on a Budget - Mobile and Low-End, ParticleEmitter - Engine Reference Card
- creator-docs ParticleEmitter.yaml (FlipbookIncompatible: "exact multiple of the flipbook layout size"; OneShot ignores FlipbookFramerate), checked 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml
- Roblox docs, Highlighting (255 simultaneous on the client), rechecked 2026-11-05: https://create.roblox.com/docs/effects/highlighting
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[Building an Effect Library]] · [[Client-side VFX Replication Pattern]] · [[VFX Forge MOC]]

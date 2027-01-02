---
tags: [roblox, vfx]
---
# Visual Effects

## Tell it in beats
1. **Before:** something gathers, light dims, dust lifts.
2. **Hit:** the brightest, biggest, shortest moment.
3. **Stillness:** a tiny pause. This is what makes it feel big.
4. **After:** smoke, embers, cracks, settling.

An effect that is all "hit" is only noise.

## Build it in layers
- **Core:** one clear shape, such as a crescent, a ring or a beam
- **Sparks:** few, fast, stretched along their path
- **Smoke or dust:** slow, soft, darker
- **Light:** a brief `PointLight` with a small range
- **Mark:** a crack or scorch that fades
- **Screen:** a small shake or colour pulse, for big moments only

Look at each layer alone. Remove any you don't miss.

## Reading comes first
- The player must still see the enemy.
- Your effects one colour family, danger another.
- Brightness on top of brightness goes white. Turn `LightEmission` down when effects stack.
- Glow on glow makes everything look the same. Dark shapes give bright ones their edge.

## Small and useful
- **Flash:** a `Highlight` on a hit target for about a tenth of a second. Only a limited number of Highlights show at once, so don't use them on everything.
- **Impact frame:** a very short `ColorCorrectionEffect` pulse with high contrast and no colour. Save it for perfect parries and boss kills, and make it optional.
- **Slash:** a thin crescent mesh or a flipbook that lasts under a quarter of a second.
- **Streaks:** particles with orientation set to follow velocity.

## No hitch on the first cast
If the game stutters the first time a spell is used, you're creating too much at once. Make effects ahead of time and reuse them.

```luau
-- syntax-check
local BurstPool = {}
BurstPool.__index = BurstPool

-- template: a BasePart holding ParticleEmitters with Enabled = false
function BurstPool.new(template: BasePart, count: number, parent: Instance)
	local self = setmetatable({ parts = {}, at = 0 }, BurstPool)
	for i = 1, count do
		local part = template:Clone()
		part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
		part.Transparency = 1
		part.Parent = parent
		self.parts[i] = part
	end
	return self
end

function BurstPool:burst(where: CFrame, amount: number)
	self.at = self.at % #self.parts + 1
	local part = self.parts[self.at]
	part.CFrame = where
	for _, child in part:GetChildren() do
		if child:IsA("ParticleEmitter") then
			child:Emit(amount)
		end
	end
end

return BurstPool
```

## Rules for a busy fight
- Play effects on clients. The server only says what happened and where.
- One owner for shake and one for screen colour, or they fight.
- Make everything from one cast belong to one folder and destroy it together. Test cancelling, dying and leaving halfway through.
- Set an `Attachment`'s `WorldPosition` **after** you parent it.
- Scale particle counts down on weak devices.
- Bright flashing can hurt people. Offer reduced flashes and avoid rapid repeats.

## Checking
Slow it down and look at still frames, then watch it at full speed. It has to work both ways.

Next: [[16 Sound]] · [[17 Performance and Streaming]]

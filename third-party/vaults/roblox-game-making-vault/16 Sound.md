---
tags: [roblox, sound]
---
# Sound

Sound is half of impact and usually gets the last hour of the project. Give it more.

## What to add first
1. The main action
2. Hit, block, hurt
3. Footsteps
4. Buttons
5. A quiet background for each area
6. Music

## Layer a hit
- **Click:** a sharp start, so it feels on time
- **Body:** a low thump for weight
- **Material:** steel, wood, stone, flesh
- **Tail:** a short ring or echo

A parry needs a sound nothing else uses. Players will time themselves by it.

## Avoid the machine-gun effect
Use three or more versions, never the same one twice in a row, and shift the speed a little each time.

```luau
-- logic-test: pick
local Pick = {}

-- Chooses an index from 1 to count, never the same as last.
function Pick.next(count: number, last: number?, random: (number, number) -> number): number
	if count <= 1 then
		return 1
	end
	if not last then
		return random(1, count)
	end
	local n = random(1, count - 1)
	return if n >= last then n + 1 else n
end

return Pick
```

This works for enemy attacks and voice lines too.

## Mixing
- Group sounds: music, effects, voice, interface. Give each a volume setting.
- Put warnings above everything else.
- Turn music down a little during big moments.
- Check how it sounds with ten things happening at once.
- Check on phone speakers. Low bass disappears there.

## Where to get it
- The Creator Store has a large audio library. Filter by who made it and read the terms.
- Audio has permissions. A sound that plays for you may be silent for others. Test on a second account.
- Only upload what you made or have a licence for. A song you like isn't free because it's online.

## Checking sounds load
`Sound.IsLoaded` and `Sound.TimeLength` tell you if a sound really arrived and how long it is. A wrong or private id is often just silent, with a warning in the console.

Roblox also has newer audio objects (`AudioPlayer`, `AudioEmitter`, `AudioListener`, joined with `Wire`), which give more control than a plain `Sound`.

A script can check levels and lengths. It can't tell you whether a sound is **right**. Someone has to listen.

Next: [[17 Performance and Streaming]]

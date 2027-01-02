---
tags: [roblox, ui]
---
# UI and HUD

## Less, bigger, clearer
- Keep the middle of the screen empty. That's where the game is.
- Show things when they matter. Hide the quest line in a fight and the stamina bar when it's full.
- One message at a time. Put the rest in a queue.
- One counter per currency, one place for each kind of news.

```luau
-- logic-test: toasts
local Toasts = {}
Toasts.__index = Toasts

-- show(text) displays a message. most: how many may wait.
function Toasts.new(show: (string) -> (), most: number)
	return setmetatable({ show = show, most = most, waiting = {}, busy = false }, Toasts)
end

function Toasts:push(text: string)
	if self.waiting[#self.waiting] == text then
		return -- the same message is already last in line
	end
	if #self.waiting >= self.most then
		table.remove(self.waiting, 1)
	end
	table.insert(self.waiting, text)
	self:next()
end

function Toasts:next()
	if self.busy or #self.waiting == 0 then
		return
	end
	self.busy = true
	self.show(table.remove(self.waiting, 1))
end

-- Call when the message has finished fading out.
function Toasts:done()
	self.busy = false
	self:next()
end

return Toasts
```

## Not looking like a template
Signs of a rushed interface: emoji as icons, a default font, neon outlines on everything, the same rounded dark panel everywhere, gradients with no reason, five competing sizes of text.

Instead:
- Two fonts, set in one module. One for titles, one for reading.
- Take the look from your world: paper, slate, tape, stitched cloth, painted metal.
- One accent colour, for the thing to press.
- A spacing step such as 8 pixels, used everywhere.
- Icons drawn in one style.

Draw a mockup first and compare it with your references. Build it after.

## Text
- Dark outline or a backing strip when text sits over the world.
- Test it on the brightest and the darkest place in the game.
- Say what happens: "Buy for 50", not "Confirm".

## Health bars
- Let lost health stay visible for a moment, then slide away.
- Don't put two bars of similar colour next to each other.
- Flash the edge of the screen for danger, but only a little.

## Every screen size
- Use Scale for position and overall size, with `UISizeConstraint` and `UIAspectRatioConstraint` to stop it stretching.
- Check a small phone in landscape, a tablet and 1920 by 1080.
- Keep clear of the notch, the Roblox buttons at the top, and the jump button and thumbstick.
- Buttons need to be thumb-sized.
- Use `UserInputService.PreferredInput` to decide which key hints to show. A touchscreen laptop is not a phone.
- Test that a controller can move through every menu.

## Common bugs
- **Two scripts own one element** and keep repainting each other. Pick one.
- **Old screens still running** underneath the new ones. Delete them, don't hide them.
- **ViewportFrames** built while hidden may show nothing. Rebuild when opened.
- **BillboardGuis** should be parented to a part, or have `Adornee` set.
- **Clicks land in the wrong place** when code forgets the top bar inset.
- **Menus over a cutscene.** Have one state that says what is allowed on screen.

## Comfort settings
Offer: less camera shake, fewer flashes, music and effects volume, bigger text. Don't rely on red against green alone.

Next: [[15 Visual Effects]] · [[02 Game Design That Holds Players]]

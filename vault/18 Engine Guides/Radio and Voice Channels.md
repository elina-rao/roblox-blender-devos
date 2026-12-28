---
title: Radio and Voice Channels
date: 2026-12-28
tags: [engine, audio, voice, radio, roleplay]
status: verified
---

# Radio and Voice Channels

A push-to-talk radio: voice goes only to people on the same channel, with a narrow radio sound, at any distance. Built from the audio API: a microphone, wires, an equaliser and one private output per listener.

## When to use it
Police, fire, ambulance and sea channels. Remember that many players have no voice: Roblox voice needs 13+ with a checked age, an allowed country and a server of 100 players or fewer. **Every radio call must also work as text or a button.**

## How
1. In the place, use the new audio API for voice (`VoiceChatService.UseAudioApi`), so that each player has an `AudioDeviceInput`.
2. The server decides who may join a channel.
3. While a player holds the talk key, wire their microphone to each listener's output. Remove the wires on release.

```lua
local radio = VoiceRadio.new()
local joins, presses = Guard.newRateLimiter(1), Guard.newRateLimiter(0.3)
joinChannel.OnServerEvent:Connect(function(player, channel)
	if joins:allow(player, os.clock()) and Guard.isOneOf(channel, allowedChannels(player)) then
		radio:join(player, channel)
	end
end)
talk.OnServerEvent:Connect(function(player, on)
	if on ~= true then
		radio:stopTalking(player) -- never limit this, or a microphone can stay open
	elseif presses:allow(player, os.clock()) then
		radio:startTalking(player)
	end
end)
```

Module: `roblox-template/src/shared/Kit/VoiceRadio.luau`.

Call `radio:leave(player)` when a player loses the job, and `forget` the limiters on `PlayerRemoving`.

## Feel
- A short click at start and end sells it more than any filter.
- One person talks at a time. If someone is already talking, play a "busy" tone.
- Show the speaker's call sign on screen, not the username.
- Quick messages as buttons: *On my way*, *On scene*, *Need backup*, *Person found*.

## Common mistakes
- One shared output for all. Everybody then hears every channel.
- Leaving the wire after release: an open microphone to the whole service.
- Copying real services' channel names or call signs. Invent your own.

## How to test
Wiring can be checked alone; sound needs two people with voice. **Tested 2026-12-28**: the output is private and wired, a lone speaker reaches 0 listeners, leaving cleans up. **Nobody has listened to it yet.**

## References
- [Voice chat](https://create.roblox.com/docs/en-us/chat/voice-chat.md) — official docs · opened 2026-12-28

See also: [[Voice Chat and Safety Features]] · [[Audio Implementation in Luau]] · [[MDT and Dispatch]]

Links: [[Engine Guides MOC]] · [[00 Home]]

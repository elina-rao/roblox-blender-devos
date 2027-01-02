---
name: sound-music
description: Use when planning Roblox sound effects and music for a scene or reviewing a gameplay clip with audio. Map each cue to a trigger, a stop condition and a listening check.
license: MIT
---
# Sound and music direction

## Inputs

- Scene mood, clip length, story limits and any sound or voice notes.
- An inventory of original or licensed recordings and stems cleared for this use.

## Steps

1. Watch the action and mark the moments that need a response. Separate background ambience, music, voice and one-shot effects.
2. For each cue, record the source, permission to use it, start event, duration or loop point, and stop or fade condition. Flag missing audio instead of inventing an asset ID.
3. Map the cues to gameplay events. Decide which sound gets priority when cues overlap and when music should drop under speech.
4. Listen to a real gameplay capture. Check the first trigger, a repeated trigger, the loop boundary and the exit. Ask another listener to record timestamps and suggested fixes under `video_audio_notes`.
5. If a clip has no audio track, mark the listening check as pending. Keep original recordings unchanged.

## Example

A faint hum hints at a locked passage. Start it when the player approaches, fade it on exit and prevent a second copy from starting on re-entry. The sound gives a clue while the door remains closed.

## Output and check

Return the cue list, implementation hooks and listening notes. Check that each loop can stop and that a player can still hear the important action over the music.

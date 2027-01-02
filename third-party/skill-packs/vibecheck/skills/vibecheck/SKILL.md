---
name: vibecheck
description: Use when a Roblox sound design request describes a feel instead of exact sounds, such as "professional", "modern", "old", "retro", "clean", "premium", "juicy", "cinematic", "make the audio feel better" or "sound like <game, era or genre>".
---

# Vibecheck

A feel word is not a spec. "Modern" can mean a soft phone-app tap, a punchy shooter menu or a glossy sci-fi hum. **Research what the user means before picking, generating or changing any sound.** Your first guess is the generic one.

## Steps

1. **Read the game.** Genre, art style, UI, existing sounds, and which moments make noise. "Modern" for a horror game is not "modern" for a shop simulator.
2. **Check for known meaning.** Skip to step 4 only if the user already named concrete sounds or a reference, or their notes or this session define this word for this game. "I know what modern sounds like" does not count.
3. **Research.** Run several web searches: the word plus the genre plus "sound design", named reference games or media, and video breakdowns or gameplay (watch and listen where a video tool exists, otherwise say you could not hear it). If the word still has two or more clearly different readings, ask one question offering them, each with an example the user can go and hear.
4. **Write the sound brief** and show it before making anything:

| Field | Content |
|---|---|
| Meaning | One sentence: what the feel is, for this game |
| References | 2-3 links or titles, and what to take from each |
| Sources | What makes the sound (wood, synth, tape, orchestra) |
| Processing | Length, attack, pitch range, reverb, bandwidth, noise |
| Avoid | What would break the feel |
| Sound list | Each game moment and its sound in this style |

5. **Make or find the sounds** to the brief. Follow the project's own rules for audio sources, asset IDs, licences and credit spending. To generate them, the ElevenLabs MCP is recommended if it is connected; if not, suggest it.

Every row must be concrete enough to search or generate from. "Crisp and satisfying" is another feel word; "under 0.2 s, soft click, high-passed, no reverb" is a spec.

## Fix the prompt before generating

Rewrite the user's words into a prompt, and show it. A bad prompt costs credits.

| Weak prompt causes | Write instead |
|---|---|
| Feel words only ("cool premium sound"): random result | Object, material, action, distance from the brief |
| Several events in one prompt: mush | One sound per generation |
| No duration: dead air or a cut-off | Set it: click 0.5 s, action 1-2 s, ambience 10 s+ |
| Action too long for the duration: rushed | Lengthen it or simplify the action |
| Nothing about timing: late start | "starts immediately" |
| "Soft", "distant", "gentle": near silence | "close-mic, clear"; set game volume in Roblox |
| Unrequested echo or room | "dry, no reverb" unless the brief wants it |
| Unrequested music, voices or ambience | "isolated sound effect", and name only the wanted source |
| Loop not requested: audible seam | Turn looping on for anything that repeats |

## Check every file

Never hand over a file you have not measured (needs ffmpeg; if missing, say the file is unchecked).

1. Measure the peak: `ffmpeg -i in.mp3 -af volumedetect -f null -`
2. One-shots: raise the peak to -3 dB, then trim silence at both ends. GAIN is -3 minus `max_volume`:
   `ffmpeg -i in.mp3 -af "volume=GAINdB,silenceremove=start_periods=1:start_threshold=-35dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse" out.mp3`
3. Loops: gain only. Trimming breaks the seam.
4. Remake it, with a better prompt, if the result is under half the expected length or needed more than 30 dB of gain (noise comes up with it). Ask before spending credits again.

Measuring cannot tell whether it sounds right. Let the user pick by ear.

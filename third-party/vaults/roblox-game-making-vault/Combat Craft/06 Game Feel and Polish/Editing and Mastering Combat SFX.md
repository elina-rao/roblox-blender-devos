---
tags: [audio, sfx, editing, mastering, audacity, reaper, loudness, lufs, normalise, roblox]
source_confidence: medium (Roblox import limits from the docs; loudness targets from broadcast/mobile guidance and one game's measurements via LihFolk; Audacity and Reaper menu names from memory, marked unverified)
updated: 2026-11-05
---
# Editing and Mastering Combat SFX

> [!tldr]
> - Edit order: **clean → trim → fade → EQ → layer → glue → normalise → export**. Do destructive work on copies; keep the session so variants can be re-rendered.
> - **Trim to the transient.** The file should start within about 1 to 5 ms of the attack, with a ~1 ms fade-in (kills clicks, keeps the punch) and a smooth fade-out of 10 to 100 ms.
> - **Normalise one-shots by peak** (about -1 dBFS true peak, or -3 dBFS if you'll layer them in-engine). LUFS integrated is meaningless on a 100 ms hit. Use **loudness (LUFS)** for long sounds: loops, music, ambience. Then level **in Roblox by measurement**, per category.
> - Mix target for the whole game: about **-16 LUFS** with peaks under **-1 dBTP** is the common mobile-friendly target (podcast and AES streaming guidance; no official game-SFX standard was found).
> - Export **mono** for 3D combat sounds, 44.1 or 48 kHz (Roblox's max is **48 kHz**), WAV or OGG, under 20 MB and 7 minutes ([[Combat Audio in Roblox - Sound vs Audio API]]).

Labels: **[Docs]** · **[Guidance]** published loudness advice · **[Measured]** one game's numbers via LihFolk · **[Rule of thumb]** · **[Unverified]** menu names, check your version.

## 1. Pipeline

| Step | What | Why |
|---|---|---|
| 1. Clean | Remove hum, clicks, room noise (noise reduction lightly, or just high-pass) | Noise stacks when 4 layers are summed |
| 2. Trim | Cut silence before the transient and after the tail | Lead-in silence = late hit ([[Combat Sound Design]]) |
| 3. Fade | 0.5 to 2 ms fade-in, 10 to 100 ms fade-out (longer for tails) | Prevents clicks at file edges |
| 4. EQ | High-pass at 30 to 40 Hz on everything except subs; carve each layer's band ([[Hit Sound Layering Recipes]]) | Rumble eats headroom and does nothing on phones |
| 5. Layer | Align transients on one sample | One hit, not a flam |
| 6. Glue | Bus compressor 2:1 to 4:1, slow-ish attack (5 to 20 ms) so the transient passes; optional saturation | Layers sound like one object |
| 7. Normalise | Peak or loudness, see section 3 | Consistent starting levels |
| 8. Export | Mono WAV/OGG, 44.1 or 48 kHz, 16 or 24 bit | Roblox import rules |
| 9. Name | `wpn_sword_hit_flesh_03` | Bank scripts ([[Weapon Class Sound Sets]]) |

## 2. Audacity workflow (free)
**[Unverified]** menu paths are from Audacity 3.x; they move between versions.

1. **Import** the raw files; one track per layer.
2. **Clean:** select a noise-only bit → Noise Reduction → Get Noise Profile, then apply gently (6 to 12 dB). Or skip and use a High-Pass Filter (Effect → EQ and Filters) at 40 Hz.
3. **Trim:** zoom in until you see the waveform's first big swing; select from the start to just before it and delete. Edit → Preferences → Tracks Behaviors: enable "Select all audio if selection required", and use **Z** (find zero crossings) before cuts to avoid clicks.
4. **Fades:** Fade In over the first ~1 ms, Fade Out over the tail end (Effect → Fading).
5. **Align layers:** Time Shift tool; snap each layer's transient to a label at the same time.
6. **Normalise:** Effect → Volume and Compression → **Normalize** (peak, e.g. -1 dB, "remove DC offset" on) for one-shots; **Loudness Normalization** (LUFS, e.g. -16 to -20) for loops and beds.
7. **Variants:** duplicate the session, swap one layer's take, re-render.
8. **Batch export:** add labels around each variant, then File → Export → **Export Multiple**, split by labels, name from label text.

## 3. Reaper workflow (cheap licence, faster for batches)
**[Unverified]** action names from Reaper 6/7.

1. One track per layer, a folder track as the bus (compressor + limiter on the folder).
2. Trim with item edges; item fade handles give click-free fades without destructive edits.
3. **Regions** around each variant; File → **Render** with "Region render matrix" or "Bounds: all regions" and a file name wildcard like `$region` → one file per variant in one pass.
4. **Item properties → Normalize** can target peak, true peak or LUFS (newer versions); use peak for one-shots.
5. Set **Render → mono** (channel count 1) for 3D sounds; keep stereo only for 2D UI or stereo-wide ultimates.
6. Save the project as a template per class ("sword hits.rpp"); new variants are a take swap and a render.

## 4. Peak vs loudness, and where levelling really happens

- **Peak normalise one-shots.** A 60 ms transient has almost no "integrated loudness"; LUFS meters average over seconds. Peaks are what clip and what the ear hears first on short sounds. LihFolk's reference project levelled one-shots by peak and beds by RMS **[Measured]**.
- **Loudness normalise long sounds** (loops, ambience, music) so beds sit consistently under combat.
- **Leave headroom if layering at runtime.** Two runtime layers at -1 dBFS sum past 0; normalise those to -3 to -6 dBFS.
- **Final levelling happens in Roblox.** Set each bank's `Volume` per category so your own hits are loudest, enemies' below, UI far below, music and ambience as a bed ([[Combat Mix and Priority]]). The LihFolk project measured every file with `AudioPlayer:GetWaveformAsync` and set `Volume = target / measured` **[Measured]**. A simpler start: normalise every file the same way offline, then tune by ear per bank.
- **Whole-game target:** about -16 LUFS integrated with true peak at or below -1 dBTP is the usual mobile-friendly target **[Guidance: Auphonic, AES streaming recommendation]**. One practitioner's mobile game targets were in-game SFX around -16 dB RMS with peaks at or below -3 dBFS **[Guidance: Audiokinetic blog]**. Measure a 2-minute recording of a real fight against these, not single files.

## 5. Roblox-specific export rules **[Docs]**
- Formats `.mp3`, `.ogg`, `.wav`, `.flac`; one track per file; under 20 MB; under 7 minutes; sample rate **48 kHz or lower**; mono, stereo, 3.0 or 5.1.
- Imports: 2,000 audio per 30 days for ID-verified accounts, 100 for unverified.
- Studio transcodes imports. Some old tools write invalid headers; a failed import usually means the transcode rejected the file. Re-export from a current tool.
- **[Rule of thumb]** OGG for small sizes, WAV if you hear artefacts on transients. MP3 adds a short silent padding at the start in many encoders, which delays the hit; check the first few ms after import or avoid MP3 for impacts.

## 6. Making variants that actually vary
- Swap **takes**, not just pitch: a different transient or body take per variant.
- Small offsets of the tail layer (±10 ms) and different tail takes.
- Runtime pitch and volume jitter on top ([[Weapon Class Sound Sets]]).
- Keep the transient's timing identical across variants so the startOffset in code stays valid.

## Common mistakes
- Fade-in longer than 2 ms, which softens the transient into mush.
- No fade-out, so files end in a click.
- LUFS-normalising 80 ms hits, which pushes some hits to clipping and leaves others quiet.
- Exporting 96 kHz files (Roblox rejects anything above 48 kHz).
- Stereo files on 3D emitters with wide stereo content, so the hit wobbles as the camera turns.
- MP3 padding adding a few ms of silence before every hit.
- Re-recording everything when one layer changes, because the session wasn't kept.

## Checklist
- [ ] Every file starts within ~5 ms of its transient, with 1 ms fade-in and a fade-out.
- [ ] High-pass on everything except subs.
- [ ] One-shots peak-normalised; loops loudness-normalised.
- [ ] Mono for 3D, 48 kHz or lower, under 20 MB.
- [ ] Sessions or Reaper templates saved per class.
- [ ] A recorded fight measured at about -16 LUFS / -1 dBTP on the master, checked on phone speakers.

## Sources
- Roblox docs, audio assets (import requirements and limits): https://create.roblox.com/docs/audio/assets
- Auphonic, loudness targets for mobile audio: https://auphonic.com/blog/2013/01/07/loudness-targets-mobile-audio-podcasts-radio-tv/
- Audiokinetic, loudness and frequency response on popular smartphones: https://audiokinetic.com/en/blog/loudness-and-frequency-response-on-popular-smart-phones
- Meta developer docs, audio loudness meter (game-app LUFS targets): https://developers.meta.com/horizon/documentation/unity/audio-loudness-meter-overview/
- Violet Recording, impact sound guide (trim dead air, layer alignment): https://violetrecording.com/how-to-make-impact-sounds/
- LihFolk Vault V2: "Spatial Audio and Mixing" (levelling by peak vs RMS, category targets), "Sound Fundamentals", "AI Audio - Voice Music and SFX" (upload table)
- YouTube "Normalize vs Loudness Normalization in Audacity" (RR7fCquUDAM): queued, refused with a bot check on 2026-11-05, not watched

Related: [[Hit Sound Layering Recipes]] · [[Free Combat SFX Sources and Licences]] · [[Combat Mix and Priority]] · [[Game Feel MOC]]

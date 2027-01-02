---
tags: [audio, sfx, licences, cc0, sonniss, freesound, kenney, copyright, roblox, assets]
source_confidence: medium (Sonniss, Pixabay, Kenney, Freesound and Roblox terms read from their own pages on 2026-11-05; Zapsplat, BBC and OpenGameArt pages blocked the fetch, so those rows come from search summaries and are marked)
updated: 2026-11-05
---
# Free Combat SFX Sources and Licences

> [!tldr]
> - **Best free raw material for combat:** the **Sonniss GDC Game Audio Bundles** (about 207 GB across 2015 to 2024, royalty free, commercial use, **no attribution**), **Kenney** audio packs (CC0), **Freesound CC0** sounds, and the **Roblox Creator Store** audio library (free to use inside Roblox experiences).
> - **Attribution needed:** Freesound CC BY, OpenGameArt CC-BY / OGA-BY, and **Zapsplat free accounts** (credit "ZapSplat"). Put a credits screen in the game and keep a manifest.
> - **Avoid in a monetised game:** Freesound **CC BY-NC** and **Sampling+**, and the **BBC Sound Effects** archive (RemArc licence: personal, educational and research use only; commercial use goes through Pro Sound Effects).
> - Almost every "free" licence (Sonniss, Pixabay, Zapsplat) **bans standalone redistribution**. Upload edited, layered sounds **privately** for your experience. Never publish the raw files to the Creator Store.
> - **No ripped sounds.** Nothing from anime, other games, Deepwoken or TSB assets, YouTube "free SFX" channels or random Toolbox uploads. Make sound-alikes by layering legal sources ([[Hit Sound Layering Recipes]]).

Labels: **[Licence page]** read on the source's own page · **[Search]** from search summaries, re-check before shipping · **[Rule of thumb]**. This is not legal advice.

## 1. Source table

| Source | What you get for combat | Licence (short) | Attribution | Re-upload to Roblox? | Gotchas |
|---|---|---|---|---|---|
| **Sonniss GDC Game Audio Bundle** (sonniss.com/gameaudiogdc) | Pro libraries: impacts, metal, whooshes, foley, magic, creatures. Years 2015 to 2024 listed (2024: 23.5 GB, 2021–23: 38.7 GB, 2020: 48.2 GB). No 2025 bundle; it folded into a GDC 2026 page | Royalty free, commercial use, lifetime, media production (games included). Editing allowed **[Licence page]** | Not required, appreciated | Yes, **inside your game**, privately. Not as a sound pack | **No redistribution** as sound effects, edited or not, alone or in a pack. **No AI/ML training.** Don't claim you recorded the originals. Each bundle is huge: download one year, grep folder names for "impact", "whoosh", "sword", "metal" |
| **Kenney audio packs** (kenney.nl, e.g. Impact Sounds, Interface Sounds, RPG Audio) | Short impacts, UI clicks, footsteps, cloth, metal | **CC0** (the support page covers all assets on the asset pages) **[Licence page]** | Not required; don't use the Kenney logo | Yes | Sounds are short and clean, a bit "indie". Great for **UI** and as transient layers. Confirm the CC0 line on each pack's page |
| **Freesound.org, CC0** | Huge variety: punches, meat hits, sword draws, whooshes, field recordings | **CC0** **[Licence page]** | Not required (but you can't claim authorship) | Yes | Quality varies a lot. Filter by licence on the search page. The FAQ's "Free Cultural Works" filter means **CC BY + CC0 together**, so pick CC0 alone if the facet is offered **[Unverified: check the UI]** |
| **Freesound.org, CC BY** | Same | Commercial use with credit **[Licence page]** | Yes: name, sound title, link, licence. Example line in the FAQ format: `"sound1" by user1 (freesound.org/s/ID/) licensed under CC BY 4.0` | Yes, with credits | See the CC-BY DRM note in section 3 |
| **Freesound.org, CC BY-NC / Sampling+** | Same | **Non-commercial** / no ads **[Licence page]** | Yes | **No** for a game with Robux purchases | A game with game passes or dev products earns money. Treat as unusable |
| **Pixabay sound effects** (pixabay.com/sound-effects) | Lots of whooshes, hits, cinematic impacts | Pixabay Content License: free, commercial or not, modify allowed. Items published before 9 Jan 2019 are CC0 **[Licence page]** | Not required | Yes, **inside a creative work** | **No standalone sale or distribution**, including "through a stock media platform". Uploads by other users may themselves be ripped: check the uploader. The terms don't mention games or Content ID |
| **Zapsplat** (zapsplat.com) | Big, well-tagged library: sword clashes, punches, body falls | Standard licence (free account) **[Search]** | **Required on free accounts**: credit ZapSplat wherever reasonably possible (credits screen or game page). Premium/Gold removes it, and files downloaded while subscribed stay attribution-free | Yes, inside the game, with credit | Free downloads are MP3 only (WAV is paid). Naming of the paid tier differs between pages. Licence page refused automated fetch: read it yourself |
| **OpenGameArt.org** | Game SFX packs, often retro | Per item: CC0, CC-BY 3.0/4.0, CC-BY-SA, GPL, OGA-BY 3.0 **[Search]** | Yes for everything except CC0. FAQ credit format: `"[asset]" by [author] licensed [licence]: [url]` | CC0 and OGA-BY: yes. CC-BY-SA / GPL: avoid (share-alike on a closed game is messy) | Read each item's licence field. OGA-BY exists because CC-BY's "technical measures" clause surprises people |
| **BBC Sound Effects** (sound-effects.bbcrewind.co.uk) | 33,000+ archival recordings, WAV | **RemArc**: personal, educational, research only **[Search]** | n/a | **No** | Commercial use needs a paid licence (the library is sold through Pro Sound Effects). "Research" doesn't include AI training. Great for listening and reference, not for shipping |
| **Roblox Creator Store audio** (Toolbox → Audio) | Over 100,000 SFX and tracks from Roblox and audio partners | Free to use in experiences **[Licence page: create.roblox.com/docs/audio/assets]** | No | Already on Roblox; copy the asset id | Clicking an asset inserts a `Sound`; copy the id into an `AudioPlayer` instead. Partner tracks are licensed for use **in Roblox**; check before using in a YouTube trailer. Community uploads in the same store can be ripped: prefer Roblox-published ones |
| **Your own recordings and synthesis** | Foley (cabbage, celery, leather, metal), synth subs, whooshes | You own it | No | Yes | The safest path for signature sounds (parry ring, kill sound) players will learn |

## 2. Workflow: from download to Roblox id

1. **Keep the licence with the file.** Save each pack's zip plus its licence text in `_audio_sources/<source>/`. Copy the licence page to PDF on the download date.
2. **Never ship a raw file.** Layer, trim and process ([[Editing and Mastering Combat SFX]]). It makes the sound yours in style, and it keeps you on the right side of the "standalone" clauses in Sonniss, Pixabay and Zapsplat.
3. **Upload to the group that owns the game**, keep it private (the default), and grant the experience permission ([[Combat Audio in Roblox - Sound vs Audio API]]).
4. **Manifest row per uploaded id**: id, file name, source pack, licence, attribution text, uploader, date. A spreadsheet is fine.
5. **Credits screen** listing every CC BY / OGA-BY / Zapsplat source, plus a line in the game description.

## 3. Licence traps worth knowing

- **"Free" isn't one licence.** Freesound alone has four licences; OpenGameArt has six. Licence is per sound, not per site.
- **Standalone redistribution.** Publishing your uploads to the Creator Store makes them available to everyone as plain sound effects. With Sonniss, Pixabay or Zapsplat sources that looks like the redistribution those licences forbid. **[Rule of thumb]** keep combat SFX private to your experience.
- **CC-BY and technical measures.** CC BY 3.0 and 4.0 contain a clause against applying technical restrictions that stop recipients exercising the licence. Roblox is a closed platform. Whether that matters for game audio is debated; it's the reason OpenGameArt wrote OGA-BY **[Search]**. Prefer CC0 when there's a choice.
- **AI training bans.** Sonniss forbids it outright, and Pixabay restricts scraping. Don't feed these libraries to a sound generator.
- **Content ID.** If you post trailers, never register game SFX with Content ID yourself, and avoid sources whose uploader might. Partner music in the Roblox library can still trigger claims off-platform.

## 4. What you can't use, even "just as a placeholder"

- Sounds ripped from anime (Naruto, Jujutsu Kaisen, Bleach, Demon Slayer), from fighting games, or from other Roblox games (Deepwoken, TSB, JJS).
- "Free sound effect" YouTube channels and compilation videos. Their rights are almost never clear.
- Toolbox audio whose uploader isn't Roblox, a known partner or you. Third-party ids often won't even play after the 2022 audio privacy change.
- AI audio from a generator whose terms you haven't read (see LihFolk "AI Audio - Voice Music and SFX").

Placeholders have a habit of shipping. Use a Kenney or Sonniss placeholder from day one, so a missed swap is still legal. Recognisable anime sounds also invite rights claims that pull the asset and silence the game mid-season.

## Common mistakes
- Grabbing a Freesound file without checking whether it is CC0, CC BY or CC BY-NC.
- Using BBC archive sounds in a game with game passes.
- Shipping Zapsplat free-tier sounds with no "ZapSplat" credit.
- Publishing your uploaded SFX publicly on the Creator Store.
- Copying ids from a rival game's sounds (often silent for you anyway, and a takedown risk).
- No manifest, so nobody knows which sounds need credits after six months.

## Checklist
- [ ] Every audio file traced to a source and licence in the manifest.
- [ ] No CC BY-NC, Sampling+, BBC RemArc or ripped audio anywhere.
- [ ] Credits screen covers CC BY, OGA-BY and Zapsplat sources.
- [ ] All uploads owned by the game's group and private.
- [ ] Signature sounds (parry, guard break, kill) designed in-house.
- [ ] Licence copies saved with the download date.

## Sources
- Sonniss GDC bundle archive and licence summary: https://sonniss.com/gameaudiogdc (full text: https://sonniss.com/gdc-bundle-license/)
- Kenney support / licence: https://kenney.nl/support
- Freesound FAQ (licences, attribution): https://freesound.org/help/faq/
- Pixabay licence summary and terms: https://pixabay.com/service/license-summary/ · https://pixabay.com/service/terms/
- Zapsplat licence (refused automated fetch; read manually): https://www.zapsplat.com/license-agreement
- BBC Sound Effects licensing (RemArc; refused automated fetch): https://sound-effects.bbcrewind.co.uk/licensing · coverage: https://musictech.com/news/music/the-bbc-sound-effects-archive-over-33000-free-samples
- OpenGameArt FAQ: https://opengameart.org/content/faq
- Roblox docs, audio assets: https://create.roblox.com/docs/audio/assets
- LihFolk Vault V2: "Music Licensing and Audio Upload Rules for 2026", "AI Audio - Voice Music and SFX"

Related: [[Free VFX Texture Sources and Licences]] · [[Hit Sound Layering Recipes]] · [[Combat Sound Design]] · [[Game Feel MOC]]

---
tags: [audio, voice, voice-acting, contracts, licensing, ai-voice, tts, audiotexttospeech, localisation, moderation, roblox, policy]
source_confidence: medium (Roblox TTS facts from the AudioTextToSpeech reference and the June 2025 DevForum beta post, read 2026-11-05; full-release details only from a secondary blog; SAG-AFTRA terms from press and law-firm summaries; indie rates from secondary articles; not legal advice)
updated: 2026-11-05
---
# Voice Sourcing Rights and AI Voices

> [!tldr]
> - **Four ways to get combat voice:** hire voice actors (community casting sites such as Casting Call Club, or paid freelancers), buy licensed vocal-effort libraries, record yourselves, or generate it (Roblox's own text-to-speech, or third-party AI voices). For signature characters, **hire people**. Use TTS for announcers, tutorials and placeholders.
> - **Get a written contract for every actor:** where the lines may be used (game, trailers, ads, sequels, other places in the universe), for how long (perpetual), payment and pickups, your right to edit and process, credit, and an **AI clause** (no cloning, no training, no new lines from their voice without separate written consent). Actors under 18 need a parent or guardian to sign.
> - **Roblox TTS is real:** `AudioTextToSpeech` (an Audio API instance, wired like an `AudioPlayer`) and an Open Cloud `generateSpeechAsset` endpoint that saves an audio asset. The beta post gives 300 characters per request, 10 preset English voices (`VoiceId` "1" to "10"), English only, filtered text and moderated output. The voices are calm and generic: fine for an announcer or tutorial, too flat for battle cries.
> - **Third-party AI voice:** commercial rights depend on the plan you used **when you generated the audio**. Never clone or imitate a real person, including a famous anime voice actor, without written consent. Roblox treats AI audio like any other upload: you need the rights, and it gets moderated.
> - **Localise text, not shouts.** Wordless efforts need no translation. Keep callouts and cries in one signature language with translated text in the cut-in banner. Swap audio per language only when a line carries meaning, using localisation-table asset keys.

Labels: **[Docs]** Roblox reference pages · **[DevForum]** official Roblox post · **[Reported]** press, law-firm or secondary summary · **[Rule of thumb]** · **[Unverified]**. This isn't legal advice.

## 1. Sourcing options

| Source | Good for | Cost (rough) | Rights risk | Notes |
|---|---|---|---|---|
| **Yourselves and friends** | Efforts, grunts, placeholder callouts | Free | Low, with a one-page release | Even friends sign a release. Record dry, about 30 cm from the mic |
| **Community casting sites** (Casting Call Club and similar) | Character voices, callouts, ult cries | Unpaid to modest paid. One paid listing seen offered about $20/hour for short NPC lines **[Reported]** | Medium: many hobbyists, some minors, contracts often missing | Post the full line list, the usage and the pay up front. Unpaid "rev-share" calls attract less reliable delivery |
| **Paid non-union freelancers** | Main cast | Per line or per hour. The Voice Acting Club "Indie Rate Guide" is a common benchmark, recommended in a Game Developer indie VO series **[Reported]** | Low with a contract | Wider usage (ads, trailers) usually costs more. Agree it now, not after the trailer exists |
| **Union (SAG-AFTRA) talent** | Rarely needed for Roblox scale | Union scale plus signatory paperwork | Low, but strict process | The 2025 Interactive Media Agreement requires informed written consent and disclosure before any digital replica is made or used **[Reported]** |
| **Licensed vocal-effort libraries** | Generic grunts, pain, death | One-off purchase | Low if the licence covers games | Read the licence for "no standalone redistribution", as with SFX ([[Free Combat SFX Sources and Licences]]). Generic packs are heard in many games |
| **Roblox TTS** | Announcer ("Round one"), tutorial narration, temporary VO | Baseline free during beta **[DevForum]** | Low: synthetic voices, not based on real people **[DevForum]** | See §3. No shouting or acting range |
| **Third-party AI voice** | Temporary VO, extra lines for a voice you've licensed | Subscription | Medium to high: plan terms, cloning, likeness | See §4 |

## 2. Voice actor contract checklist **[Rule of thumb]**

| Clause | What to write |
|---|---|
| Parties and minors | Legal names. A guardian signs for anyone under 18 (common in Roblox communities) |
| Deliverables | Line list with IDs, 3 to 5 takes per line (6+ for efforts), 48 kHz or 44.1 kHz WAV, mono, dry (no reverb or music), file names per your scheme, deadline |
| Usage | In the game and any place in the same universe, store page media, trailers, short-form social video, paid ads, devlogs. Name sequels and spin-offs if you want them |
| Term and territory | Perpetual, worldwide, so lines don't vanish from a live game |
| Editing | You may cut, layer, pitch, process and combine takes (anime cries are often layered) |
| Exclusivity | Usually none. If you want an exclusive signature voice, pay for it |
| Payment | Per line or per hour, when it's paid, and how retakes are handled |
| Pickups | One round of pickups within N months at an agreed rate. Lines always change after playtests **[Reported]** |
| Credit | Name in the in-game credits and the game description, or anonymity if they prefer |
| AI and replicas | No voice cloning, no model training, no generated lines from their voice without separate, specific written consent and payment. This mirrors the consent-and-disclosure model in the 2025 SAG-AFTRA deal **[Reported]** |
| Cosmetic voice packs | If the voice is sold as a paid pack, say so. Agree whether the actor shares revenue or gets a flat fee |
| Takedown | What happens if the actor later asks for removal (normally nothing, once paid under a perpetual licence) |

Keep the signed contract next to the files in the audio manifest ([[Free Combat SFX Sources and Licences]] §2).

### Recording direction for combat

- **Effort ladder:** record each character's light, medium, heavy and max efforts in one session so the escalation stays consistent ([[Combat Voice Lines and Barks]]).
- **Short and front-loaded:** a callout should hit its loudest syllable within 150 ms, so it can sit on the animation's wind-up marker.
- **Protect the voice:** screams burn voices out. Record ult cries and deaths last, and cap a session at about 2 hours of shouting **[Rule of thumb]**.
- **Wordless versions:** for every worded callout, also ask for a wordless effort take. It's useful for localisation and for the store video.

## 3. Roblox text-to-speech

### What exists

| Form | What it does | Facts |
|---|---|---|
| `AudioTextToSpeech` (instance) | Speaks text in real time through the Audio API graph. Nothing is saved | Members on the reference page: `Text`, `VoiceId`, `Pitch`, `Speed`, `PlaybackSpeed`, `Volume`, `Looping`, `TimePosition`, read-only `TimeLength` and `IsLoaded`, `AutoLocalize`; `LoadAsync()` (yields, returns `Enum.AssetFetchStatus`), `Play()`, `Pause()`, `Unload()`, `GetWaveformAsync`; events `Ended`, `Looped`, `WiringChanged` **[Docs]**. The page gives names only. What `AutoLocalize` does here isn't explained **[Unverified]** |
| `generateSpeechAsset` (Open Cloud) | Generates speech and saves it as an audio asset in the owner's inventory | `POST /cloud/v2/universes/{universe_id}:generateSpeechAsset`, marked Beta **[Docs, Open Cloud generative AI reference]**. Counts against the audio upload quota **[DevForum]** |

From the June 2025 beta announcement **[DevForum]**:
- **300 characters per request** for both forms. Split longer text.
- **10 preset voices**, `VoiceId` "1" to "10": British male and female, two US male, two US female, Australian male and female, and two retro voices. Pitch and speed are adjustable.
- **English only.** More languages were planned.
- **Rate limit:** about 1 + 0.05 × (concurrent users in thousands) requests per second.
- **Moderation:** text is filtered first, and violating input returns an error with no audio. For real-time TTS, creators aren't held responsible for rare bad outputs unless they deliberately cause them. For saved speech assets, moderation actions land on the **owning account**, and Roblox advises against letting players type text that becomes an asset.
- **Cost:** baseline free during beta, with paid extra usage planned. A secondary blog reports a later full release with better rate limits and dashboards **[Reported, not confirmed on Roblox's page]**. Re-check before shipping.

### How to use it in a combat game

- **Good uses:** match announcer ("Round one", "Final round"), tutorial narration ([[Combat Onboarding and Tutorials]]), placeholder callouts while you cast actors, NPC trainer lines.
- **Pre-generate fixed lines** with `generateSpeechAsset` (or record them). Real-time TTS has to generate and load first, so it's too slow for a callout tied to a wind-up frame.
- **Not for battle cries:** the presets are conversational, many games share them, and they can't shout convincingly. A TTS "Kamehameha"-style cry sounds like a GPS.
- **Never let players type TTS text** that other players hear in combat (taunts). Even filtered, it's a harassment channel, and saved assets put strikes on your account.
- Real-time TTS is an Audio API source, so it needs a `Wire` to an emitter or output and a listener, the same as `AudioPlayer` ([[Combat Audio in Roblox - Sound vs Audio API]]).

## 4. Third-party AI voices and Roblox policy

- **Plan at generation time decides rights.** LihFolk's October 2026 summary: vendors such as ElevenLabs reportedly restrict free-plan output to non-commercial use, and a later subscription doesn't license audio made earlier. Save a copy of the terms with each batch.
- **No cloning or imitating real people** without written consent. That includes "sounds like" a well-known anime seiyuu or a streamer. It can be an IP and likeness problem, and impersonation breaks Roblox's rules **[LihFolk: Roblox Policies on AI-Generated Content]**.
- **Licensed-voice extension:** if an actor has consented in writing (§2), AI can generate pickups in their voice. Pay for them and report usage to the actor, as the union model does **[Reported]**.
- **Roblox rules are origin-neutral:** you need the legal rights to uploaded audio, it's moderated like any other audio, and LihFolk found no requirement to label AI assets as of October 2026. Re-check, because Roblox revised its terms in 2026.
- **Runtime vs pre-made:** the Content Maturity questionnaire disclosure applies when **players trigger AI responses** at runtime. Pre-generated voice files are just audio assets. Real-time TTS of fixed lines you wrote isn't player-triggered generation, but if players can make it speak their own text, you're in the disclosure rules **[LihFolk; confirm on the "Games with Generative AI" page]**.

## 5. Upload rules and moderation for voice

- Same pipeline as SFX **[Docs]**: `.mp3`/`.ogg`/`.wav`/`.flac`, under 20 MB and 7 minutes, 48 kHz max, 2,000 uploads per 30 days (ID-verified) or 100. Private by default. Upload to the **group that owns the game** and grant the experience ([[Combat Audio in Roblox - Sound vs Audio API]]).
- **Content:** no slurs or profanity in callouts or taunts, and nothing sexual. Death screams should stay "game violence", not graphic gore. Whether intense screaming affects moderation or the maturity label isn't documented **[Unverified]**. Keep a milder fallback take and test early.
- **Voice-pack cosmetics:** a curated list only. Don't let players paste audio IDs ([[Cosmetic Monetisation for Combat Games]] notes the moderation and permission problems seen in TSB and JJS).
- **Takedown resilience:** each category has at least two takes from different uploads, so one removed asset only reduces variety and doesn't silence the line.
- **Marketing:** Roblox's video thumbnail rules ban spoken audio **[Docs]**. Off-platform trailers may use voice if the actor's usage clause covers it (§2).

## 6. Localisation

| Line type | Strategy |
|---|---|
| Efforts, pain, death | Wordless. No translation needed |
| Callouts and ult cries | One signature language for every locale (often Japanese-flavoured for anime fantasy, or English). Show the translated move name in the cut-in banner and captions |
| Announcer and tutorial | Translated text and subtitles. Audio per locale only if you can afford it. Roblox TTS is English-only per the beta post, so it can't cover other languages yet **[DevForum]** |
| Taunts with meaning | Text bubble or emote. Skip voiced taunts unless you voice every language |

- **Per-locale audio, if you do it:** put asset IDs in the localisation table under a key and fetch them with `LocalizationService:GetTranslatorForLocaleAsync` and `Translator:FormatByKey`. Re-apply when the translator's `LocaleId` changes, because already-loaded assets don't update on their own **[Docs: Localize with scripting]**.
- **Captions:** each callout gets a caption key, so translated text shows even when the audio stays in one language ([[Audio and Visual Cue Redundancy]]).
- **Budget:** lines × takes × languages grows fast. A 12-character roster with 8 categories and 4 takes is about 400 files per language.

## Common mistakes

- No written contract, then the actor objects when their voice appears in a trailer or a paid voice pack.
- A minor voice actor signing alone.
- Generating "a voice like [famous seiyuu]" with an AI tool.
- Free-plan AI voice in a game with game passes.
- Real-time TTS for frame-timed callouts (late), or TTS as the hero's battle cry (flat).
- Letting players type text that becomes speech.
- Translating every grunt, or recording callouts in five languages before the game has players.
- Voice lines left in the store video.

## Checklist

- [ ] Signed contract per actor with usage, term, editing, pickups, credit and an AI clause. Guardian signature for minors.
- [ ] Line list with IDs. Wordless take recorded for each worded callout.
- [ ] Files traced in the audio manifest (source, contract or licence, uploader, date).
- [ ] TTS used only for announcer, tutorial or placeholder lines. Fixed lines pre-generated. No player-typed TTS.
- [ ] AI tool terms saved for the plan used at generation time. No real-person cloning.
- [ ] Uploads owned by the game's group, private, granted. Two takes per category for takedown resilience.
- [ ] Callout names localised in text. Audio localisation only where meaning matters.

## Related

[[Combat Voice Lines and Barks]] · [[Free Combat SFX Sources and Licences]] · [[Combat Audio in Roblox - Sound vs Audio API]] · [[Cosmetic Monetisation for Combat Games]] · [[Game Feel MOC]]

## Sources

- Roblox docs, AudioTextToSpeech reference (member list): https://create.roblox.com/docs/reference/engine/classes/AudioTextToSpeech
- Roblox DevForum, "[Beta] Text-to-Speech API: From text to voice content instantly" (June 2025): https://devforum.roblox.com/t/beta-text-to-speech-api-from-text-to-voice-content-instantly/3792085
- Roblox Open Cloud, generative AI reference (generateSpeechAsset): https://create.roblox.com/docs/cloud/reference/features/generative-ai
- Full-release report (secondary, unconfirmed): https://lastlevel.pages.dev/blog/new-roblox-era-tts-makeup-and-server-authority
- Roblox docs, Localize with scripting (asset IDs via localisation tables): https://create.roblox.com/docs/production/localization/localize-with-scripting
- Roblox docs, audio assets (upload rules): https://create.roblox.com/docs/audio/assets
- SAG-AFTRA 2025 Interactive Media Agreement coverage: https://www.thewrap.com/sag-aftra-video-game-deal-details/ · https://technologylaw.fkks.com/post/102mewu/inside-the-new-sag-aftra-interactive-media-agreement-new-standards-for-ai-and-di
- Game Developer, "Getting excellent voice acting into your indie game" (rate guide, casting): https://www.gamedeveloper.com/audio/getting-excellent-voice-acting-into-your-indie-game---part-1
- Usage-rights and pickup notes (secondary): https://www.wayline.io/blog/true-cost-cheap-voice-acting-union-vs-non-union-indie-games
- LihFolk Vault V2: "AI Audio - Voice Music and SFX", "Roblox Policies on AI-Generated Content", "Music Licensing and Audio Upload Rules for 2026"

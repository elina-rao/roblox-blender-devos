---
tags: [marketing, trailer, editing, short-form, video-thumbnail, ads, slow-motion, impact-frames, honesty, roblox]
source_confidence: medium (Roblox video-thumbnail and Ads Manager rules from the docs read 2026-11-05; trailer-editing principles from Derek Lieu's blog and a Game World Observer summary of Lieu and GameDiscoverCo; structure and timings are rule of thumb)
updated: 2026-11-05
---
# Combat Trailer and Clip Editing

> [!tldr]
> - **The first 3 seconds are the trailer.** Open on the best **readable** exchange (parry → guard break → ender, or an ult landing). Never open on a logo, title card or slow establishing shot. Lieu's advice, as summarised by Game World Observer: get gameplay into the first seconds and put the hook up front.
> - **Clarity beats flash.** Lieu argues that more cuts don't make a better trailer and that a clear, simple edit beats a flashy one that hides the gameplay. Average shot length should suit the game: 1.3 s for a wall-to-wall shooter, 2.6 to 4.25 s for games that need reading. For a combat game: 0.5 to 1.5 s cuts in the hook, a full 3 to 6 s string or ult held uncut at least once.
> - **What sells a fighting game:** clean hits from the player's camera, a visible parry or counter (skill), big but readable VFX, one fight per shot, and a hero frame. Cut on beats, put impacts on downbeats, and leave a beat of silence before the biggest hit.
> - **Roblox has one free "video ad slot": the experience-page video thumbnail.** It allows 3 uploads per month, and rejected uploads still count. Footage must be authentic: no spoken audio, no lyrics, no claims, minimal text, no graphics beyond what players see **[Docs]**. Ads Manager campaigns use **16:9 thumbnails** (up to 10) on Home and search. The docs page shows **no game-promo video ad format** in Ads Manager.
> - **Honesty rules:** only moves, VFX and UI that are in the game. Graphics that match a mid-tier device's look. Impact frames and slow-mo only where the game has them, or clearly off-platform and modest. Dev-tool footage labelled or left out.

Labels: **[Docs]** Roblox creator docs · **[Lieu]** Derek Lieu's blog · **[GWO]** Game World Observer summary · **[LihFolk]** · **[Rule of thumb]**.

## 1. What shots sell a combat game

| Shot | Why it sells | Editing rule |
|---|---|---|
| **Clean hit string from the player's camera** | Shows what *you* will do. The core verb | Hold the full string at least once (3 to 5 s), with real HUD if it helps |
| **Parry / counter** | Shows skill and depth, not just button-mashing | Slow to 50% for 0.5 s around the clash, then snap back |
| **Guard break into punish** | Cause and effect in two seconds | Cut on the break, not before |
| **Ultimate, full cinematic** | The spectacle moment | Use the game's own ult camera. It's authentic and already framed ([[Ultimate Move Staging]]) |
| **KO with slow-mo** | Payoff | Only the slow-mo the game really plays ([[KO and Finishing Blow Presentation]]) |
| **Wall splat or slam** | Physicality | Low angle, debris in the foreground |
| **Team fight wide** | Scale and the social promise | 2 to 3 s, slow push-in, then cut into one duel |
| **Movement** | Freedom and speed | Between combat beats as breathing room |
| **Frozen hero frame** | End card and thumbnail source | Capture-mode freeze plus orbit ([[Capturing Combat for Trailers]]) |

**Readability rules:** one fight per shot. Attacker and victim in the centre 60% of the frame. Keep the 180° line across cuts ([[Anime Fight Cinematography]]). No full-screen white-out longer than a few frames. Flashes stay inside the limits in [[Photosensitivity and Motion Settings]], because trailers autoplay to everyone.

## 2. Structures

### Experience-page video thumbnail (20 to 30 s loop) **[Docs rules, Rule of thumb timing]**

| Time | Beat |
|---|---|
| 0 to 3 s | Best readable exchange (parry → guard break → ender) |
| 3 to 10 s | Player-camera string and a movement beat: what you do |
| 10 to 22 s | 3 to 4 variety shots: two weapon classes, one ult, a team fight |
| 22 to 30 s | KO slow-mo, then a frame that loops back to the opening |

Rules: authentic footage, no voice lines or narration, no lyrics (Roblox catalog music is allowed), text only to describe gameplay, no "best", "free" or discount claims. Logo overlays are allowed, and so are curated highlight sequences of real mechanics **[Docs]**. Not shown on Xbox, PlayStation or VR. Cut it **last**, from shots already proven off-platform, because every rejected upload burns one of the 3 monthly slots **[LihFolk]**.

### YouTube / press trailer (45 to 75 s)

| Time | Beat |
|---|---|
| 0 to 3 s | Hook: the ult landing or a clutch parry. The logo can sit small over these seconds **[Lieu]** |
| 3 to 12 s | Core verbs: M1, block, parry, dash |
| 12 to 35 s | Depth: weapon classes, combos, guard break, air combo, ults |
| 35 to 50 s | Social and progression: team fights, ranked, customisation (only what exists) |
| 50 to 60 s | Climax: biggest ult into KO slow-mo |
| End | Title card, "Play free on Roblox". Links go in the description, not in the game |

Lieu warns that trailers past about 90 s start losing viewers (secondary summary). Name the genre and the core loop early; a slow intro loses people before they learn what the game is **[GWO]**.

### Short-form (TikTok / Shorts / Reels, 9:16, 10 to 30 s)

- **Hook in 1 to 2 s:** start on the impact, not the wind-up. Rewind or replay the wind-up after the hit if you need it.
- **One idea per clip:** "This parry → full punish", "New ult", "1v3 clutch".
- **Text** in the middle 70% of the height, away from the right 15% (platform UI) **[LihFolk]**.
- **Loop:** end on a frame that matches the opening.
- **Crop:** from a 16:9 master, with the subject kept in the centre third while shooting ([[Capturing Combat for Trailers]]).
- **Share link per clip or channel** for attribution. Creator Rewards' Audience Expansion can pay for new users who arrive through your share links. Details and conditions are in LihFolk "Short-Form Video Marketing".

## 3. Editing techniques

- **Cut to music first.** Lay the track, mark the downbeats, then put impacts on downbeats and big accents **[LihFolk]**. A cut lands a few frames **before** contact, so the eye has settled when the hit lands **[Rule of thumb]**.
- **Speed ramps:** 60 fps footage on a 30 fps timeline gives clean 50% slow-mo. 120 fps gives 25%. Optical-flow interpolation smears flipbook VFX and particles, so prefer real frames.
- **Freeze frames:** use the capture-mode freeze in the game for orbiting heroes. In the edit, a 4 to 8 frame hold on the contact frame is fine off-platform.
- **Impact frames in the edit:** if the game already plays impact frames ([[Hit-Stop and Impact Frames]], [[Impact Frames and Screen Effects]]), leave them as they are. Adding inverted or flash frames that don't exist in the game is fine for an off-platform stylised edit if it stays modest. **Don't** add them to the store video, which only allows minor effects that keep the game's real look **[Docs]**. Count flashes for photosensitivity either way.
- **Shake in post:** don't add any. The game's shake is the honest version, and extra shake hurts readability.
- **Transitions:** hard cuts. Lieu points to excessive crossfades and long dips to black as a sign of an inexperienced editor **[Lieu]**.
- **Sound:** game SFX on their own track. Duck the music under impacts. Leave a beat of silence before the ult impact, as in the game ([[Combat Mix and Priority]]). Voice lines are fine off-platform if actors' contracts cover trailers ([[Voice Sourcing Rights and AI Voices]]). Strip them for the store video.
- **Music rights:** Roblox library tracks are licensed for use on Roblox. Off-platform, use music you own or have licensed for social video. The same goes for partner tracks and Content ID ([[Free Combat SFX Sources and Licences]]).
- **Text:** move names as the game's own cut-in banners, which count as authentic UI. Extra captions stay short and factual.
- **Masters:** export a 16:9 master, then derive the store video (no voice, no claims), the YouTube trailer (title card) and 9:16 crops **[LihFolk]**.

## 4. Roblox ad formats (what a game developer can buy)

| Format | What it is | Video? | Notes |
|---|---|---|---|
| **Experience-page video thumbnail** | Video on your game page, can appear on Home | Yes | Free, 3 per month, strict authenticity rules **[Docs]** |
| **Ads Manager sponsored campaign** | Sponsored tile on Home and in search | **No video documented** | Up to 10 thumbnails, shown at 16:9. Moderated (~48 h) and reviewed (~24 h). Doesn't affect Recommended ranking **[Docs, LihFolk]** |
| **Immersive / rewarded video ads** | Ad units **inside** experiences, mostly bought by brands | Yes | The earning side for publishers, not a way to promote your game. DevForum and press describe immersive video units and rewarded video up to 30 s **[Reported]** |
| **Homepage Feature** | Brand video that opens an interactive 3D experience | Yes | Announced at CES 2026 as a closed beta for brands **[Reported]** |

So for a combat game, "video ads" in practice means the **video thumbnail** on Roblox plus **organic short-form** off Roblox. Paid Ads Manager creatives are stills: use frozen hero frames and ult moments for the 16:9 thumbnails, and test them ([[Combat Moment Event Bus]] presets give you the moments to capture).

## 5. Avoiding misleading footage

| Rule | Source |
|---|---|
| No mechanics, UI or interactions that aren't in the game. Don't misrepresent the genre | **[Docs]** video thumbnails |
| No graphics enhanced beyond what players see. Minor brightness, contrast and small effects are OK | **[Docs]** |
| No real-life footage, no spoken audio, no lyrics, no ads, promos or subjective claims | **[Docs]** |
| Free camera angles and curated highlight sequences are OK if they show real mechanics | **[Docs]** |
| Capture flags may unlock or refill. They may never change damage, size, range or speed | Ours |
| Don't show cut, unreleased or reworked moves as current. Label "coming in update X" off-platform only, and only if it ships soon | Ours |
| Paid cosmetics on screen: show the default look too, so viewers know what free players get | Ours ([[Cosmetic Monetisation for Combat Games]]) |
| Staged fights between team accounts are fine. Bots presented as human PvP are not | Ours |
| Off-platform: disclose paid promotion and creator deals. No "free Robux" bait | **[LihFolk]** |

The practical test: a new player who joins after the clip on a mid-range phone should recognise the game within one minute. If they don't, the clip lied, and the bounce shows up in your D1 retention ([[First Match and New-Player Protection]]).

## Common mistakes

- Logo, studio name or a slow lore intro before any gameplay.
- Thirty quick cuts of VFX where no single hit is readable.
- Hiding the HUD in every shot, so viewers never learn what they control.
- Store video with voice lines, lyrics or "BEST ANIME GAME" text: rejected, and one of 3 monthly uploads lost.
- Freecam post-processing or edit-only flashes in the store video.
- Showing paid ult skins as if they were the base moves.
- Copyrighted anime music or Roblox library music in a YouTube trailer without checking the licence.
- Shorts with captions under the platform's buttons.

## Checklist

- [ ] Hook (readable exchange) in the first 3 s. Core verbs by 10 s.
- [ ] At least one uncut string and one full ult cinematic.
- [ ] Cuts on beats, impacts on downbeats, silence before the climax.
- [ ] Store video: authentic, no voice or lyrics, no claims, minimal text, mild grading only.
- [ ] Off-platform music and voice rights confirmed.
- [ ] 16:9 master, then store, YouTube and 9:16 derivatives. Share link per channel.
- [ ] Honesty pass: mid-graphics look, default cosmetics shown, no cut moves.
- [ ] Flash count checked against the photosensitivity limits.

## Related

[[Capturing Combat for Trailers]] · [[Combat Voice Lines and Barks]] · [[Anime Fight Cinematography]] · [[Slow Motion and Time Effects]] · [[Special Moment Feedback Tiers]] · [[Game Feel MOC]]

## Sources

- Roblox docs, experience thumbnails (video rules): https://create.roblox.com/docs/production/publishing/thumbnails
- Roblox docs, Ads Manager: https://create.roblox.com/docs/production/promotion/ads-manager
- Derek Lieu, "More trailer editing is not better trailer editing": https://derek-lieu-yrd2.squarespace.com/blog/2023/4/23/more-trailer-editing-is-not-better-trailer-editing · "I made the worst Firewatch trailer ever": https://derek-lieu-yrd2.squarespace.com/blog/2023/3/11/i-made-the-worst-firewatch-trailer-ever
- Game World Observer, common game trailer mistakes (citing Lieu and GameDiscoverCo): https://gameworldobserver.com/2022/09/22/common-game-trailer-mistkaes-indie-developers-steam
- Immersive video ads and Homepage Feature (secondary): https://devforum.roblox.com/t/immersive-ads-video-ads-launch-and-publisher-eligibility-requirements/2953428 · https://gamesbeat.com/roblox-reveals-new-homepage-feature-ad-format-at-ces/
- LihFolk Vault V2: "Game Trailers and Clean Footage - Capture, Freecam and Editing", "Short-Form Video Marketing", "Sponsored Ads and Campaign Math", "Roblox Policies on AI-Generated Content"

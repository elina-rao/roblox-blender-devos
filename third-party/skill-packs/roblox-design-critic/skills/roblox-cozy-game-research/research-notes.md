# Research notes: cozy Roblox farm / sim design

Compiled 24 Nov 2026 (America/New_York). Primary evidence is YouTube transcripts (auto or manual captions, as noted) plus official Roblox Creator Hub docs used to fill gaps. TubeAlfred search was unavailable (account had 0 credits), so videos were discovered with Tavily and yt-dlp, then transcribed with yt-dlp subtitles.

**Rules used here:** every numbered claim is tied to a named video or doc. Peak-player figures come from commentary videos, not from a first-party Roblox dashboard, and are labeled as such. Do not treat them as independently audited facts.

---

## A. Core loops and retention

### Official Roblox model of a core loop

Roblox Creators, "What's a core loop on Roblox?" (manual captions) and the matching Creator Hub page define a core loop as three parts:

1. **Minute-to-minute interaction** (what the player is always doing)
2. **Most repeated set of actions** (the defining mechanic)
3. **Progression engine** (the system that makes the next cycle feel like growth)

Their RPG example is explore → fight → upgrade. Their Roblox example is Jailbreak: explore, complete an objective, then power up (weapons and vehicles) so the next cycle is stronger. A well-designed loop is "seamless, repeatable, enjoyable." Without a progression engine, official docs say a game becomes "repetitive, boring, and shallow."

### What D1 / D7 / D30 actually diagnose

Roblox Creators, "What are retention metrics on Roblox?" (manual captions), and the Retention docs agree:

- **Day 1 low** → weak onboarding / first impression of the loop. Check the first few minutes: can players jump into the fun right away, with enough knowledge to have a good session?
- **Day 7 low** → weak progression. Players do not have a clear reason to keep advancing.
- **Day 30 low** → weak endgame or no repeatable loop after the main goals are done. Ask whether there is a reason, reward, or status to keep playing, or whether players ran out of content.

The same video's later section (and the Retention docs) add practical checks: look at what players were doing just before they left; look at whether motivation and rewards are communicated; after 30 days, look for a repeatable core loop and an endgame goal that can grant lasting items or benefits.

Retention docs also treat **performance** (crashes, frame rate, device coverage) as a D1 issue, not a polish afterthought.

### Session engagement

Roblox Creators, "What are engagement metrics on Roblox?" (manual captions): watch **DAU**, **MAU**, and **average session length**. Design content to fit the length of a typical session. Persistent low engagement often means something is missing from the core loop; a sudden drop can mean a content drought or a new friction point.

Their worked example ("Cat Police"): players were stuck because the resource needed to train a "cat cop" (fish heads) was too hard to get, which broke the loop. The fix was to lower the requirement or increase the resource, not to add more systems on top of a jammed loop.

Engagement docs add: get users into the fun within the **first five minutes**; avoid long tutorials; give starter items and currency so the loop is playable immediately; give short, mid, and long-term goals; do not gate the fun behind progression.

### FTUE / onboarding

Official onboarding docs and "Onboarding Essentials" (Roblox Creators, Level Up, manual/en-US captions) share three goals:

1. **Teach the essentials** (controls and the core loop: what to do and why)
2. **Get to the fun quickly** (progress felt early, social play if the game is social, starter items)
3. **Leave players wanting more** (visible short/mid/long goals, and a designed moment of joy at the end)

"Onboarding Essentials" says the FTUE should be short, "just a few minutes"; do not teach everything at once; early XP thresholds should be low so players feel progress "early and often"; on Roblox, isolating players from others during onboarding is a mistake because "a big part of the fun is playing with others." End on a congratulatory note that points at tomorrow's goals, and celebrate success (and even purchases) with delightful animation. Retention docs say to get users to the fun **ideally in 5 minutes or less**, and to instrument each FTUE step so you can find drop-offs.

Roblox Creators, "What are onboarding techniques on Roblox?" (manual captions) names three techniques that close the funnel:

- **Visual elements** (subtle trails, highlighted UI) — example: Hello Kitty Cafe
- **Contextual / just-in-time tutorials** triggered by natural play, not a front-loaded lecture — example: Squishmallows teaching combining only when the player is close to being able to use it
- **Timed hints** that appear only for players who are stuck, so skilled players are not annoyed

Onett (Bee Swarm Simulator), "RDC 22: Creating an Intriguing First Time User Experience" (auto captions): Bee Swarm "doesn't really have a tutorial." His three FTUE goals are: convince players to play in the first place, help them **teach themselves**, and convince them to return. First impressions matter because players are busy and competing games have "really great retention" (he cites "some stats about the top 250 games" but does not give the raw numbers in the transcribed stretch, so they are not repeated here). Success in the first moments is a "paradoxical balance" of something **familiar** and something **new**. Great gameplay "means nothing if players don't join." He argues you are trying to **intrigue** more than to explain everything up front.

GMTK, "How to Keep Players Engaged (Without Being Evil)" (manual captions): Mark Brown is explicit that he means **engaging, not addictive**, and that this is not a video about "skinner boxes, daily rewards, resource decay, loss aversion." Good engagement is fun reasons to keep playing: meaningful mid-size rewards and milestones (he uses Stardew Valley's community centre and farm buildings as examples), a difficulty sweet spot that is not so easy as to be boring or so hard as to be stressful, and a next session that will feel "markedly different." Status/show-off rewards for other players also help.

"Design for Roblox" docs: because joining and leaving is almost frictionless, long tutorials bounce users. Prefer visual teaching (also easier to translate). Genre-familiar patterns reduce how much you must explain. Users often help each other in chat. Social mechanics (parties, trading) are evergreen content. "Single-player games often find it harder to build and retain an audience on Roblox." Do not make private servers so expensive that friend groups cannot play together. Many **locals** start as **tourists**, so do not design only for deep users.

### What hit farm / pet games are actually doing

blabverse, "why 22 million people are addicted to this 'boring' roblox game" (manual captions, uploaded 12 Aug 2025): the speaker claims Grow a Garden reached "a peak concurrent play count of nearly 22 million" within five months of launch. That figure is the speaker's claim, not a first-party audit. The loop he describes is extremely short: buy seeds, plant, wait, harvest, sell. He argues the game is "ultra-retention-optimised," closer to an idle game (Egg Inc. / Adventure Capitalist) than to a skill game; gardens grow **offline**, so "not returning feels like wasting the progress the game made for you"; weather/events can mutate plants (variable rewards); many plants regrow, which encourages sharing with new players; self-expression in what you grow; a "low stress environment" that supports long sessions. He also says you can **pay to skip waits**, and that some monetization is "quite unusual." He distinguishes addictive from fun: "not fun, by the way, addictive." For a cozy game, take the offline-progress and low-stress lessons, and be careful with the FOMO / pay-to-skip half.

Neccolo, "Why Grow a Garden is SO POPULAR" (auto captions, uploaded 24 May 2025): claims the game "just did something no Roblox game has ever done before by getting 5 million players all playing at the same time" (again, the speaker's claim, and an earlier date than the 22-million claim above). His reasons: no skill gate, anyone can enter; "super general" and extremely simple to understand; runs on weak devices (he mentions a school Chromebook); progression is fast **and** easy because it continues offline.

Bedsheet Ghost, "How Is Roblox Adopt Me STILL POPULAR?" (auto captions): Adopt Me's play is "remarkably simple." The original hook is adoption roleplay (baby or adult), but the lasting hook is **pets you actually raise from an egg to adulthood**, which he contrasts with the "Pet Simulator paradigm" of collectible pets that (in his view) damaged the reputation of pet features. Raising, not just hatching, is the difference he highlights.

Eric Barone interview, PC Gamer (auto captions, 29 Apr 2025) is a long career/design conversation about Stardew Valley and Haunted Chocolatier. It is useful tone reference for cozy pacing and "designing joy," but it is not a structured lecture with a tight checklist, and it is not Roblox-specific. The tighter cozy-loop lessons in this pack come from GMTK's Stardew examples and from the official Roblox FTUE guidance.

---

## B. Monetization done right (and what gets hate)

### Official product types

Creator Hub "Monetization" and "Monetization foundations":

- **Passes** (often called game passes): one-time Robux for a lasting privilege (area access, a permanent power-up, an avatar item).
- **Developer products**: repeatable purchases (currency, consumables).
- Other tools: subscriptions, private servers, immersive / rewarded ads, paid access, catalog items, and (historically) engagement-based / Premium payouts.

Items are **durable vs consumable**, and **enhancement** (power, convenience) vs **expression** (skins, emotes, pets that personalize). Players should immediately understand why an item is relevant (their Doors flashlight example). Shops should be **integrated, contextual, and inviting** — a place to browse, not a jump-scare modal. Season passes should have a **free track and a premium track** so non-payers still earn, with attractive rewards tied to the core loop and a timeframe that matches real session length.

Wyrq, "Every Roblox Monetization Strategy Explained in 5 Minutes" (auto captions): developer products are "the now" — impulse buys dropped into the upgrade step of the loop (speed boosts, instant respawns) that sell **time**. Game passes are "the forever." Passes often sell **value perception** and **social signaling** (chat color, a crown, unique particles), not just stats.

Tizzy RBLX, "Roblox Game Monetization Explained Like You're 5" (auto captions): argues for **developer products, not passes, when the thing is a consumable**. Example: he tested 2x offline earnings as a consumable instead of a pass. He also discusses speed boosts for "whales" and warns against lazily adding an "auto collect" pass — the point for a critic is: test, and do not make convenience so mandatory that free play feels broken.

RDC 2025, "Mastering Monetization: Turning Creativity into Revenue" (auto captions, official Roblox upload): you already benefit from the **Creator Rewards** program by default; passes and developer products are how you offer "additional benefits with extra value for users who want to pay." Speakers discuss a high-value **starter pack** early on, a predictable live-ops cadence (battle pass or a four-week event) so players can plan, and rewarded ads that give a "taste" of value-added products. One example: high-value **soft currency** that can still be earned free, also grantable via ads ("free to progress with ads"). Compliance is called out explicitly.

### What official policy says players hate

This is the most important fairness block, because it is first-party:

- Users will **downvote** monetization they do not approve of.
- **Appointment mechanics and skippable timers** that cut fun short are "unpopular with Roblox users" even if they work on other mobile platforms. (This collides with Grow a Garden's pay-to-skip waits. Hit status does not make the mechanic beloved. For a cozy audience, treat skippable appointment gates as a red flag.)
- Discounts must be **genuine and fair**. An item that is always "on sale," or a countdown that restarts, is misleading.
- Never fake scarcity or "almost out of stock."
- For minors, avoid high-pressure copy. Official alternatives: "GET IT NOW" → "View Item"; "LAST CHANCE, ACT NOW" → "See Price"; "BUY BEFORE IT'S GONE!" → "Open Shop."
- Chance-based (paid random) monetization must be **transparent**: show numerical odds that sum to 100%, including indirect spends (keys, tickets bought with Robux). Use `PolicyService` because paid random items and paid trading are restricted for some users by region/age/platform.
- Premium / membership should not be a requirement to enjoy the game. Do not show a Premium modal as a **paywall on entry**. Do not give Premium members a tactical gameplay advantage (official engagement-payouts guidance: exclusive merch is fine; "ultra-powerful weapons" are not).

### Engagement payouts vs Creator Rewards (do not mix the eras)

AlvinBlox, "A NEW way to make money on Roblox... PREMIUM PAYOUTS!" (auto captions, uploaded 2 Mar 2020, ~216k views) explains the old idea: you can earn from **time Premium members spend in your game**, not only from shop purchases. That video is six years old.

Official docs now say **Engagement-Based Payouts were deprecated 24 Jul 2025** and replaced by **Creator Rewards**. Current published rules (Creator Hub, "Creator Rewards," page last_updated 24 Nov 2026 in the fetched file):

- **Daily Engagement Rewards:** 5 Robux when an **Active Spender** (at least $9.99 USD in qualifying purchases in the past 60 days) spends **10+ minutes** in your experience, and it is one of the **first three** experiences they launch that day.
- **Audience Expansion Rewards:** 35% revenue share on the first $100 of qualifying purchases in the first 60 days for attributed new or reactivated users.

So "Premium payouts" as a mental model (you get paid when the right players stay and have a real session) still matters, but the program name, eligibility, and numbers must be taken from current docs, not from 2020 videos. The 5 Robux / 10-minute / first-three-experiences figures come from the official page, not from a YouTube video.

### Ads, currencies, and P2W reputation

Roblox Creators, "How to do video ads the right way on Roblox" (auto captions): rewarded video should be optional and actually rewarding. A speaker says a **reward rate of 90%+** (people who start an ad and stay to the reward) is what they "really value." If people bail, the reward is too weak or you are spamming placements. Raising frequency only helps if people still finish the ad.

Roblox Creators, "Clip! In-Game Currencies with Mrfergie, Shawnyg, Erythia & Dspav" (auto captions): a short official conversation about in-experience currencies and economy design. Use it as a reminder that **sources and sinks** have to be designed; do not print soft currency without a place to spend it. (The clip is conversational, not a complete economy lecture.)

ViewSIM, "Is Pet Simulator 99 Free to Play or Pay to Win?" (auto captions) and Bedsheet Ghost's Adopt Me video together show the reputation problem: pet/hatch loops are often read as pay-to-win or pay-to-flex. Adopt Me is cited as the version that stayed popular by making the pet a **raised companion** and a social/trading object, not only a power stat. If a cozy game has pets, the safer pattern from these videos is care, growth, and trade, not a Robux-gated hatch table as the core loop.

---

## C. UI, UX, game feel, and juice

### Juice / game feel

Martin Jonasson & Petri Purho, "Juice it or lose it" (manual captions): juice is "a catch-all phrase for things that make the game feel good to interact with." A juicy game "feels alive and responds to everything you do." Juice is usually visual or auditory. Their slogan: **"maximum output for minimum input."** The talk then layers tweening (in-betweening of position, rotation, scale), squash and stretch, and hit reactions until a dry prototype feels good to touch.

GMTK, "Secrets of Game Feel and Juice" (manual/en-GB captions): a dry game "feels kind of limp and lifeless." A juicy one "pops and crackles." Test feel even after you "strip out" higher systems — the undercurrent should still feel good (Mario's weight and momentum). Practical list: **screen shake** as instantaneous proof you touched the world (he cites Vlambeer); animation changes; **bassy, loud sound** (a gun should not sound thin). "10 Ways to Improve Game Feel" (Design Diary, auto captions) is a later how-to in the same family (anticipation, follow-through, particles, sound, camera).

For a cozy winter farm game, the lesson is not "add shooter screen shake." It is: **every plant, harvest, sale, pet react, and UI confirm should answer the player's input immediately** with motion, sound, and a little exaggeration. Dry, instant state changes feel cheap.

### Mobile-first UI

"Mobile UI/UX for Roblox with Cindering and UndoneBuilder" (Roblox Creators, en-US captions, ~45 min):

- Ship **one universal UI that automatically scales**, not separate PC/mobile trees (UndoneBuilder: multiple versions "technically is doable, but it's just so much harder to maintain").
- Some devs have kept "as many as seven different scaled UIs" — do not do this.
- Use scale for large screens and offset to keep things legible on small ones.
- Finger touch is less precise than a mouse: **buttons must be big enough to press easily**.
- Thumbs live in the **lower corners**.
- Design **mobile-first**; a PC layout scaled down "wouldn't translate very well."
- "It's safe to say less than half your players know how to speak English fluently" — reduce text friction, prefer visual teaching. (This is the speakers' claim in the talk, not a cited census.)

"The Fundamentals Of User Experience | RDC 2021" (Roblox Creators, auto captions) is a shorter official UX talk; the usable on-caption point in the extract is that **usability means a straightforward user flow**. Pair it with the official FTUE/visual-tutorial guidance rather than stretching thin captions.

### Teaching without a wall of UI

GMTK, "Half-Life 2's Invisible Tutorial" and "Can we Improve Tutorials for Complex Games?" (manual captions): teach through directed play, not a lecture. Valve teaches mechanics "without making you read anything" and without "beating you over the head," though traditional tutorials still appear for a few tools. Bad tutorials "break the flow" or "patronise the player." Combine this with Roblox's contextual tutorials and timed hints: show the next action in the world (trails, highlights, prompts) at the moment it matters.

Onboarding Essentials also says to use delightful animations when players succeed, and that hidden world secrets (loot, unexpected interactions) create the surprise that makes people want to come back.

---

## D. Common mistakes and why Roblox games die

AlvinBlox, "Avoid These 5 Roblox Dev Mistakes (They Cost Me Thousands)" (auto captions, ~185k views):

1. **Terrible first impression** — thumbnail and title are what the algorithm shows; "games with amazing mechanics fail because their thumbnail was just a blurry screenshot."
2. **Not marketing** — publishing is not distribution; fear of being copied is not a reason to stay invisible; share updates and sneak peeks before launch.
3. **Ignoring player feedback**.
4. **Over-complicating the first game** — stacking a battle system, clan system, leveling system, and every other cool idea into v1.
5. **Giving up too soon** — you may not get 1,000 players on day one or even in the first month; quitting after a week proves nothing. (He also warns against pouring a year into one unproven idea, so this is "iterate and persist," not "never kill a project.")

SmartyRBX, "Why All Your Roblox Games Fail" (auto captions): the quietly fatal mistake is starting from a **game idea** instead of a **player fantasy** — what the player wants to feel and be.

AlvinBlox, "Here's Why Roblox Games Blow Up" and SmartyRBX, "Before You Make Your Roblox Game, Study THIS First" (auto captions) are the inverse: study what already works in the genre, keep the fantasy obvious from the first seconds, and do not skip presentation.

Coael, "Why Roblox's Biggest Game Failed Instantly" (auto captions, uploaded 4 Apr 2026): about **Garden Horizons**, hyped as a "Grow a Garden" killer. The speaker says GaG's community soured when **updates became less common and delayed**. Horizons launched **22 Feb 2026**, "almost instantly" hit the front page, and (per the speaker) pulled "over 100 to 200,000" players, with "100,000 players for the first week." It then failed because "the reasons that Grow Garden originally died… had not really been fixed." Players realized it was "the same game, it just looked better." Lesson: a prettier clone of a fatigued loop, plus promises of more updates, is not a new game. Numbers are the speaker's.

Other supporting videos (use as color, not as primary proof): TheDevKing on early-career scope mistakes; SmartyRBX "The Real Reason Roblox Devs Fail!" on progress, status, and FOMO (this one leans on pressure tactics GMTK would call "evil" — take the diagnosis that games feel dead when nothing changes, not the "you'll lose this if you don't show up tomorrow" prescription); krasili "Why Grow a Garden Is Doomed to Fail" is opinionated commentary, not a postmortem.

### Recurring death causes (only where multiple sources agree)

- **Broken or jammed core loop** (official Cat Police example; GaG-clone "same loop, prettier wrapper").
- **FTUE longer or dryer than a few minutes** (official docs, Onett, Design for Roblox).
- **No reason to return tomorrow** (D7/D30 official guidance; GMTK "next session should feel different"; offline progress in farm games).
- **Update drought** after a hype peak (Garden Horizons / GaG commentary; official live-ops: a **weekly** cadence is called "ideal," **monthly** is the "bare minimum" on the Monetization page; the Retention page separately suggests smaller updates every **2–4 weeks** and bigger ones every **2–3 months** — do not collapse those two official pages into one invented schedule).
- **Scope soup** in v1 (AlvinBlox mistake 4).
- **Predatory or high-pressure monetization**, fake urgency, pay-to-win enhancement, or membership paywalls (official policy; P2W reputation around pet sims).
- **PC-first UI that fails on phones**, tiny hit targets, text-heavy tutorials (mobile UX talk; official "visual as possible").
- **Invisible launch**: weak thumbnail/title and no marketing (AlvinBlox).
- **Single-player isolation** on a social platform (Design for Roblox).
- **Performance and crashes** treated as late polish (official D1 guidance).

---

## E. Method, gaps, and what not to over-claim

- TubeAlfred MCP could not be used: `insufficient_credits` (0 available). Discovery used Tavily (including `youtube.com` results) and yt-dlp search. Transcripts used yt-dlp subtitles. Official pages used `create.roblox.com` markdown docs fetched 24 Nov 2026.
- No English captions were available for "Why Animal Crossing and Stardew Valley Are Perfect Cozy Games" (`lfTo9cem9Ic`). "How Do Premium Payouts Work For Roblox Developers?" (`NSOu_2JWcdk`) was unavailable. A dedicated Steve Swink "Game Feel" GDC upload was not isolated; juice guidance comes from "Juice it or lose it" and GMTK instead.
- Some commentary videos are auto-captioned and occasionally repeat phrases; quotes were cleaned lightly but meaning was not invented.
- Do not reuse peak-CCU claims (5 million, 22 million, 100–200k) without naming the video they came from.
- Creator Rewards numbers (5 Robux, 10 minutes, first three experiences, $9.99 Active Spender, 35% of first $100) come from official docs current as of the fetch date, and Roblox says it may change the framework.


# Publishing and Ads Playbook

Status: `planned`. No game has been published or advertised with it yet.

Default method: LihFolk's TikTok "How to Make Roblox Games With AI (Full Guide)", posted around New Year 2027 and supplied by the user as a file. Its steps are **CREATOR CLAIM**: one developer's experience, and he also sells FolkGPT and a premium Discord. Follow his numbers until our own stats say otherwise. Roblox's rules win where they apply.

Publishing and spending money both need the user's approval (`CLAUDE.md`).

## 1. Pick the idea

1. Ask the AI for about 20 ideas with high potential, then choose yourself. The AI does not always give the best advice (CREATOR CLAIM).
2. Know the Roblox market and current trends first, so you can tell a good idea from a bad one (CREATOR CLAIM).
3. Say the idea in one sentence and draw it as one thumbnail. If that is hard, change the idea (INFERENCE).

## 2. Ready to publish

- [ ] The core loop works and the known bugs are fixed.
- [ ] Played on PC, console, tablet and phone. The UI fits a phone.
- [ ] 5 to 7 thumbnails that feel like Roblox. Learn from layouts that already work; never copy another game's art.
- [ ] Retention and the play funnel can be read in Creator Hub.

Expect several rounds. If an AI output is bad, run it again and say what was wrong. The first game is probably not the big one (CREATOR CLAIM).

## 3. Opening the game to all ages

A new game starts as 16+ only.

| Fact | Label |
|---|---|
| About 100 highly engaged players opens the game to all ages | CREATOR CLAIM, in line with the docs below |
| 100 unique plays by highly engaged, age-checked users within 60 days | DOCUMENTED CLAIM: [Kids and Select docs](https://create.roblox.com/docs/production/publishing/kids-and-select), read through web search on 2027-01-02. The page itself was not opened |
| The number fell from 500 to 250, then 100 was announced in November 2026 | DOCUMENTED CLAIM: [250](https://devforum.roblox.com/t/highly-engaged-player-threshold-drops-to-250/4820164), [100](https://devforum.roblox.com/t/making-publishing-easier-our-vision-and-whats-coming/4865780), same method |
| All ages also needs a publishing fee or subscription, and a suitable content rating | DOCUMENTED CLAIM: vault note `Publishing an Experience` |

The vault note still says 250 or 500 because it is from October 2026. The **Audience Reach dashboard in Creator Hub** shows the number that counts.

## 4. Ads

| Step | Setting |
|---|---|
| Start | $50 to $100 in total |
| Each campaign | 5 to 7 thumbnails, $5 to $12 a day |
| First target | Highly engaged players, until the game opens to all ages |
| Then | Switch the campaign to Plays |
| Spend more | When D1 and D7 retention are above about the 70th percentile |

All of the above is CREATOR CLAIM. From the vault's notes on the Roblox docs (`Sponsored Ads and Campaign Math`):

- The engagement campaign **does not stop by itself** at the threshold. Set a lifetime budget and pause it by hand.
- It costs more per play than a Plays campaign. Give it 3 to 5 days.
- Plays can take up to 48 hours to show. At $5 to $12 a day each thumbnail gets only $1 to $2, so do not judge on day one.
- Ads do not change the Recommended for You ranking. Retention has to earn that.

**Other creators** (CREATOR CLAIM, sources in `vault/02 Game Design/All-in-One Game and Model Guide.md`):

- Test thumbnails first: Plays, lifetime budget, $10 over two days. Aim for at least 2% CTR.
- Give the game 8 to 12 days of ads before calling it a flop.
- Retention from ad players is lower than from the home page (3% against 11% D1 in one game). Judge each source on its own before you use the 70th percentile rule.
- One creator skips the engagement campaign now that the threshold is 100, except for kid-focused games. LihFolk's order stays the default here. Plays first is worth a test for games aimed at older players.

No ad money: post organic TikToks of the game.

## 5. Read the numbers

| You see | Likely cause | Do |
|---|---|---|
| Low CTR (he had under 1% with seven thumbnails) | Weak idea or weak thumbnails | Try new thumbnails. Still low: change the idea |
| Good CTR, low retention | Mostly ad players, or the core loop or bugs | Check retention by source. If home page players leave too, stop scaling and fix the game |
| Good CTR, good retention | It works | Raise the budget in steps |

## 6. Brainrot and steal-a-X games

These are the fast lane: quick to build, understood from one clip, and quick to fade. The notes below come from the vault.

**Loop:** buy or hatch → place on base → earn per second → upgrade → steal and defend → rebirth.

- **One new rule.** A plain reskin of a hit disappears among the clones. Past hits changed one thing: a chase, a wave, or enemies that become income.
- **First minute:** first reward and next goal, with no tutorial before the first action.
- **Fair stealing:** base lock, protection for new players, and never lose the last item.
- **Return hook:** capped offline income and a "you earned X" screen.
- **Thumbnail:** one rare unit, income per second, a rarity label, and the danger beside the prize.
- **Updates:** about weekly, with announced events. Have the next two ready before launch.
- **Server owns** cash, rolls, steals and lock timers (`CLAUDE.md` rule 1). Cheaters automate collecting and stealing in this genre.
- **Paid luck or random items:** show the exact odds and follow the regional rules.
- **Make your own characters.** The rights to well-known brainrot characters have been [fought over in court](https://aftermath.site/brainrot-roblox-court/), and the Steal a Brainrot developers [sued a Fortnite clone](https://www.pcgamer.com/games/a-brainrot-themed-roblox-game-is-taking-a-brainrot-themed-fortnite-game-to-court-for-being-a-copy/). Use the humour and the style, not the names.

Read next, one at a time: `vault/02 Game Design/Steal and Collect Tycoon Formula.md`, `vault/03 3D Assets and Models/Voxel and Brainrot Model Style.md`, `vault/04 UI and GUI/Brainrot and Simulator UI Patterns.md`, `vault/11 LihFolk V2/59 Viral and Trend Game Teardowns/Viral Game Anatomy - Hooks, Loops and Timing.md`.

## 7. Roleplay or brainrot?

| | Roleplay | Brainrot |
|---|---|---|
| Players stay for | Other people, jobs, homes | Bigger numbers, rare units, revenge |
| First build | One job or housing loop that works with few players | One full loop, one base, a few units |
| Biggest risk | Empty servers | The trend dies before launch |
| Thumbnail shows | A life or role you can have | A prize you can own or steal |

Design judgement (INFERENCE). Keep them as separate games with separate campaigns.

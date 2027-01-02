---
tags: [game-feel, presets, hit-stop, camera-shake, fov, highlight, impact-frames, slow-motion, audio, haptics, callouts, reference, luau, roblox, pvp]
source_confidence: rule-of-thumb (a consolidation of the vault's 2026-11-05 feel values; every number comes from a linked note or is marked as ours; nothing here has been playtested; the Luau module loads and passes its checks in Lune 0.10.5, but no type checker was run)
updated: 2026-11-05
---
# Feel Preset Library

> [!tldr]
> - **One table, every move tier.** For 16 rows (M1 light to the low-HP state), it gives hit-stop, camera shake, FOV kick, flash, impact frames, slow-mo, sound, rumble, UI callout and who sees each part. The values come from the feel notes; where those notes disagree, this note uses the newest revised value and lists the conflict in section 4.
> - **Who sees what:** the attacker's screen predicts at most **60 ms** of hit-stop. The victim and onlookers play the full value from the server-confirmed hit. Outcome stops (parry, perfect parry, guard break), ult stops and KO stops are never predicted.
> - **Reserved signals hold.** The white body flash means "hit confirmed": it goes only on the victim of a confirmed hit, never on an attacker or a parrier. The **parry colour is still undecided**, so every parry row says "parry colour" and the module keeps it as an empty token.
> - **Global caps every row obeys:** at most 140 ms of hit-stop per rolling 0.6 s; FOV kicks sum to ±6° or less; at most 2 large flashes per rolling second (FlashGate); impact frames only at T4 and at most 3 rendered frames; one owner per channel; onlookers never get kicks, FOV changes, slow-mo or callouts.
> - **`FeelPresets.luau`** (section 5) holds the same table as frozen, strict, pure data, so handlers read it instead of hard-coding numbers ([[Combat Moment Event Bus]]).

Labels: values without a mark come from the linked notes. **‡ Ours**: no vault value existed, so we picked one. **† Picked**: a single value chosen inside a vault range or between conflicting notes (see section 4).

## 1. How to read the table

- **Hit-stop**: `attacker screen / victim and onlookers`, in ms. Both bodies pause on every client that plays it, and the victim shakes about 3× the attacker (visual only) ([[Hit-Stop and Impact Frames]]). "Second" means a second stop when the body arrives (slam ground impact, wall splat).
- **Shake**: trauma added on each screen (shake = trauma², [[Camera Shake]]). A **kick** is a directional spring back to zero, separate from trauma. Onlooker shake, where present, is 0.3× with distance falloff (full within 20 studs, none past 100).
- **FOV**: additive degrees through the single FOV owner ([[Combat Camera]]), clamped so all gameplay kicks sum to ±6° or less ([[Photosensitivity and Motion Settings]]).
- **Sound**: recipe, bus and priority for your own / the victim's / onlookers' copy (bank triplet `name` / `@3d` / `@far` at 1× / 0.9× / 0.7×, [[SFX Recipe Book]], [[Combat Mix and Priority]]).
- **Rumble**: `L` = large motor (weight), `S` = small motor (buzz), value 0 to 1 and duration. Build these as `HapticEffect` `Custom` waveforms, since `SetMotor` is deprecated ([[Haptics and Rumble]]).
- **Who**: A attacker, V victim, O onlookers in range. Out-of-range players get nothing ([[Special Moment Feedback Tiers]] §4).

## 2. The preset table

| Move tier | Tier | Hit-stop ms (A screen / V+O) | Camera shake | FOV kick | Flash / Highlight | Impact frame | Slow-mo | Sound (recipe, bus, priority) | Rumble | UI callout | Who sees what |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **M1 light** | T0 | 30 / 30 † (fully predicted) | None (trauma 0) | — | White hit-confirm Highlight on V, fade 0.08 s † | — | — | [[SFX Recipe - Fist Hit Light]] or [[SFX Recipe - Blade Hit]]; Combat; 4 / 3 / 2; no sub | A: S 0.25, 40 ms · V: L 0.3, 60 ms | None | A: all (predicted at the contact frame) · V: flash, flinch, sound, rumble · O: spark, `@far` sound, shared stop |
| **M1 finisher** | T0 | 60 (cap) / 70 † | 0.12 † A and V | — | White on V, fade 0.10 s (Forge `Punch_Impact_Finisher`) | — | — | [[SFX Recipe - Fist Hit Heavy]] (sub fills the stop); Combat; 4 / 3 / 2 | A: S 0.3, 40 ms · V: L 0.45, 80 ms ‡ | None | As M1 light |
| **Heavy** | T0 | 60 / 110 † | 0.2 ‡ A and V; kick 1° toward the target (A), 1.25° away (V) | −3° A | White on V, fade 0.12 s, plus a brief desaturate pulse (A, V) | — | — | Fist Hit Heavy or Blade Hit + shared sub; Combat; 4 / 3 / 2; music and ambience duck 4 dB, release 250–500 ms | A: L 0.36 + S 0.24, 100 ms ‡ · V: L 0.6 + S 0.4, 100 ms | None | A, V: all · O: spark, `@far` (no sub), shared stop |
| **Crit** (tier-3 critical) | T0 | 60 / 130 † | 0.3 † A and V; kick 1.5° / 1.75° | −4° A † | White on V, fade 0.15 s, plus a desaturate pulse | — | — | Heavy hit + a tonal, high crit sting; Combat; 4 / 3 / 2; duck 4 dB | As heavy | None (the glyph telegraph already announced it) | As heavy |
| **Skill** (ability hit) | T0 | 60 / 100 † | 0.25 A and V | — | White on V, fade 0.12 s; element spark from [[Element Themes]] | — | — | Element recipe (for example [[SFX Recipe - Lightning Crack]]); Combat; 4 / 3 / 2; duck 3 dB | As heavy | None | A, V: all · O: spark, `@far`, shared stop. Multi-hit skills: one stop per cast |
| **Counter-hit** | T1 | +25 on the move's own row, confirmed only (never added to the 60 ms predicted cap) | No trauma; kick 0.75° A | — | White hit confirm **unchanged**; the counter identity is in the spark (counter colour TBD, must avoid reserved colours and all three parry candidates) | — | — | + counter sweetener (heavier impact layer + short bright layer); Combat | The move's row | "COUNTER" small, **A only**, under 0.6 s | A: all · V: spark, sound, flash, no text · O: spark, 3D sound |
| **Parry** | T1 | 80 / 80 † (never predicted) | Kick 0.75° on both duelists; no trauma † | — | **Parry-colour** spark ring at the weapons (colour undecided); no body flash | — | — | [[SFX Recipe - Parry Ring]]; **Defensive**; 5; no jitter; other fights and music duck 4 dB, 300 ms | Parrier: S 0.7, 30 ms | None (optional "PARRIED" small for the parried player) | Both duelists: all · O: spark, 3D sound at 0.7× |
| **Perfect parry** | T2 | 150 / 150 † (never predicted) | None (the FOV pinch replaces it) | −3° both duelists | Parry-colour burst plus a short flash on the parrier's **weapon** (colour undecided); speed lines for duelists only | — | Parried attacker's tracks 0.2 s at 0.3× ‡ | [[SFX Recipe - Perfect Parry]]; Defensive; 5; sub; music duck 4 dB, 300 ms | Parrier: S 0.7, 30 ms | "PERFECT" for the parrier · "PARRIED" for the parried player | Duelists: all · O: spark, 3D sound |
| **Guard break** | T2 | 120 / 120 (never predicted) | 0.25 on V's screen + 1° kick (V) † | — | No body flash (no hit): steel crack glint, broken ring and pane ([[Forge Recipe - Guard Break]]), crack lines at the screen edge (duelists), posture bar shatter | — | — | [[SFX Recipe - Guard Break]]; Defensive; 5; sub; others and music duck 5 dB, 300 ms | V: L 0.8, 150 ms | "GUARD BREAK" for both | Duelists: all · O: spark, 3D sound |
| **Launcher** | T0 | 60 / 90 † | No trauma; up-kick 3° A † | +4° A over 0.1 s (airborne widen, back on landing); +3° V | White on V, fade 0.10 s | — | — | Fist Hit Heavy + rising whoosh; Combat; 4 / 3 / 2 | As heavy | None | A, V: all · O: spark, `@far`, shared stop; no FOV or kick |
| **Slam** (spike + ground impact) | T0 | Spike 60 / 100 †, then a second ground stop of 80 † on both (confirmed) | Ground impact 0.4 ‡ A and V; down-kick 4° A †; O 0.3× with falloff | −2° A on the ground impact | White on V at the spike hit, fade 0.12 s | — | — | [[SFX Recipe - Ground Slam and Crater]] (duck before f0, crack + sub at f0); Combat; 4 / 3 (4) / 2; roll-off 20–40 / 300–600 studs | A: as heavy · V: L 0.8 + S 0.4, 150 ms ‡ | None | A, V: all · O: distance shake, debris, `@far` |
| **Wall splat** | T0 | Second stop 90 † on both (confirmed, from the server's Blockcast) | 0.35 ‡ A and V; O 0.3× with falloff | — | White on V (the splat deals damage) + wall crack decal | — | — | Low thump + crunch layer; Combat; sub | V: L 0.6 + S 0.4, 100 ms | None | A, V: all · O: distance shake, debris, 3D sound |
| **Ult landed: cinematic film** | T4 | 200 / 200 † at the film's climax (never predicted) | 0.6 † A and V; near O 0.3× with falloff | The film owns FOV: its climax FOV is a shot, not a kick. Near O get an additive FOV punch inside the ±6° clamp | **Element-coloured card at the fist** on release (no white on the attacker); white hit confirm on V at the confirmed climax; black silhouettes on both during the impact frames | 2 rendered frames †: one dark frame + an eased return, through FlashGate | 0.5 s at 0.3× † on both fighters (camera time; knockback after) | Silence 0.2 s † before the impact, then the climax; everything else ducked to near silence; Combat; roll-off 20–40 / 300–600 | A and V: custom spike, 80 ms hold, 300 ms decay | Cut-in banner for A and V (≤ 1.2 s, inside the film); no "K.O." unless it kills | A, V: everything (taken camera, film ≤ 3.0 s) · near O (≤ 60 studs): own camera, 3D VFX, grade at 30–50%, FOV punch, distance shake, 3D boom · far O: low-detail blast, distant boom |
| **Ult landed: non-cinematic** (beam tick, zone push) | T2 | 0 / 100 ‡ on the **first** confirmed catch only; later ticks 0 (one stop per cast, flurry budget) | V: 0.05 per confirmed tick ‡ (builds through trauma²) | +3° A while channelling ‡ (additive) | White on V per confirmed tick, fade 0.08 s | — | — | [[SFX Recipe - Beam Attack]] (start, hold loop, impact loop, end); Combat; 4 / 3 (4) / 2 | V: L 0.6 + S 0.4, 100 ms on the first catch | T2 callout for A (the move name); none for V | A, V: all · O: 3D VFX, sound. Nobody's camera is taken |
| **Ult kill / KO** | T4 | 250 / 250 † freeze (never predicted) | 0.6 A and V; O 0.3× with falloff | Killer: additive push-in −5° † (inside the clamp); inside a film, the film owns it | White on V (the KO's freeze beat); black silhouettes during the impact frames | 2 rendered frames †, through FlashGate | 0.5 s at 0.3× † on the two bodies, on the killer's and victim's clients only | Silence 0.2 s, then the kill stinger; music drops out or swaps to an "after" bed | A and V: ult waveform | Killer: "K.O." (large for a match KO) · V: "DEFEATED" + the killer's name | A keeps control (camera free unless inside a film or the match is over) · V: taken death cam 1.5–2.5 s · O: world-space burst + 3D sound only · spectators: the killer's view |
| **Low-HP state** (self, a level, not a pulse) | — | None | None | None | Red-black **edge** vignette (`ImageTransparency` about 0.35 at full level), desaturate −0.3 to −0.5, very light warm tint; visual pulse ≤ 1 Hz †, steady with reduced motion | — | — | Heartbeat 2D loop (own toggle, 70→120 bpm), music and ambience low-pass 800–1,500 Hz; never on the Combat or Defensive buses | None ‡ | Health bar edge pulse + a shape or icon change (not colour alone) | **Self only.** The opponent sees only the health bar. Enter 25%, exit 35%, full at 5%; fade 0.4 s in, 1.0 s out; reset on death |

Sources by column: hit-stop [[Hit-Stop and Impact Frames]], [[Client Prediction of Combat Feedback]], [[Air Combo Camera and Feel]], [[Throw Feel and Wall Impacts]], [[KO and Finishing Blow Presentation]]; shake [[Camera Shake]], [[Special Moment Feedback Tiers]]; FOV [[Combat Camera]], [[Photosensitivity and Motion Settings]]; flash [[Screen Effects]], [[Status Effect VFX Language]], [[Forge Recipe Book]]; impact frames and slow-mo [[Ultimate Move Staging]], [[Slow Motion and Time Effects]]; sound [[SFX Recipe Book]], [[Combat Mix and Priority]]; rumble [[Haptics and Rumble]]; callouts [[Special Moment Feedback Tiers]]; low HP [[Low HP and Clutch Feedback]]; the ult rows [[Ultimate VFX Escalation]], [[Multiplayer Cinematics and Fairness]], [[Ultimate Design - Umbral Meridian]].

## 3. Rules on top of the table

| Rule | Value | From |
|---|---|---|
| Predicted hit-stop cap | 60 ms on the attacker's screen; no top-up on confirm | [[Client Prediction of Combat Feedback]] |
| Flurry budget | 140 ms of hit-stop per rolling 0.6 s; one stop per swing however many targets it hits | [[Hit-Stop and Impact Frames]] |
| Promote, don't stack | Two moments within 0.3 s play once, at the higher tier (a counter-hit that guard-breaks plays the guard-break row with the counter flavour) | [[Special Moment Feedback Tiers]], [[Combat Moment Event Bus]] |
| Big-effect budget | One camera or slow-mo cue (T3+) per player every 3.5 s | [[Combat Moment Event Bus]] |
| Group fights | With 3 or more fighters tagged in, extra hit-stop (counter-hit +25) and slow-mo go to 0; sounds and sparks stay | [[Special Moment Feedback Tiers]] |
| Flashes | Every full-screen or ≥ 20%-of-screen flash goes through FlashGate (≤ 2 per rolling second; a refused flash plays its soft fallback). Body Highlights are under the area line and not gated | [[Photosensitivity and Motion Settings]] |
| FOV | One writer; all gameplay kicks sum to ±6° or less; reduced motion sets kicks to 50% | [[Photosensitivity and Motion Settings]], [[Combat Camera]] |
| Reduced motion | Shake 0%, FOV kicks 50%, no camera punch, cinematic mode "Reduced". **Hit-stop and slow-mo stay** (they are timing, not camera motion) | [[Photosensitivity and Motion Settings]] |
| Flashes off | Impact frames become desaturation only; parry and perfect-parry flashes become colour-safe rings; sound, spark and state text stay | [[Photosensitivity and Motion Settings]], [[Special Moment Feedback Tiers]] |
| Camera owner | One shake system: the trauma module. Forge templates' `Shake` children are stripped on clients that run it | Section 4, conflict 5 |
| Server first | Everything except the attacker's own predicted contact (stop ≤ 60 ms, small spark, white flash, contact sound) waits for the server's result | [[Client Prediction of Combat Feedback]] |

## 4. Conflicts found and what this note picks

| # | Conflict | Notes involved | Pick and why |
|---|---|---|---|
| 1 | White hit flash on light M1s: "every confirmed hit" vs "belongs to the heavy and finisher tiers" | [[Screen Effects]], Top 50 #45 vs [[Forge Recipe - Punch Impact Light Variant]] | Every confirmed hit, with light M1s at the short end (0.08 s). All are dated 2026-11-05; the tie goes to Top 50 #45 ("white flash = hit confirm") |
| 2 | Normal parry hit-stop: 60–90 ms vs 90–150 ms vs "120–180 ms parry" | [[Special Moment Feedback Tiers]] (revised 2026-11-05) vs [[Hit-Stop and Impact Frames]] ladder vs [[Client Prediction of Combat Feedback]] §1a | 80 ms, from the per-moment table. The 120–180 ms in Client Prediction belongs to the perfect parry and guard break |
| 3 | Parry camera: trauma 0.25–0.35 vs "kick for both" | [[Camera Shake]] (2026-11-04) vs [[Special Moment Feedback Tiers]] (2026-11-05) | Kick only, from the newer note. A T1 moment happens every few seconds |
| 4 | Guard-break shake: "block break" 0.10–0.15 vs 0.25 on the victim | [[Camera Shake]] (2026-11-04) vs [[Special Moment Feedback Tiers]] (2026-11-05) | 0.25 on the victim's screen, from the newer note |
| 5 | Two shake systems: Forge `Shake` RayValues (perfect parry 0.6, guard break 0.8, punch 1.0, crater 1.5, ult crater 2.2 amplitude) vs one camera owner | [[Forge Recipe Book]] recipes vs [[Combat Camera]], [[Camera Shake]] | The trauma module owns shake; strip the Forge `Shake` children on clients that run it (or keep them only as onlookers' distance shake). Two writers make the camera drift and double the big moments |
| 6 | Onlooker shake: "onlookers never get camera moves" vs 0.3× with falloff | [[Special Moment Feedback Tiers]] vs [[Camera Shake]], [[Air Combo Camera and Feel]], [[Throw Feel and Wall Impacts]], [[Multiplayer Cinematics and Fairness]] | Onlookers get distance-scaled shake (and, for an ult, a clamped FOV punch) only from **world impacts**: slam, wall splat, ult. Never kicks, slow-mo or callouts |
| 7 | FOV size: kicks clamp to ±6° vs dash +5–10°, a 12° sum cap, ult climax +6–10°, KO push-in −5 to −10° | [[Photosensitivity and Motion Settings]] vs [[Combat Camera]], [[Ultimate Move Staging]], [[Slow Motion and Time Effects]] | ±6° for all gameplay kicks (the comfort rule). A FOV change inside a taken-camera film is a camera shot owned by [[Cinematic Camera for Ultimates]], not a kick. **Fixed** on 2026-11-05 in [[Combat Camera]], [[Movement Feel - Leniency Camera and Momentum]], [[Air Combo Camera and Feel]], [[Ultimate Move Staging]], [[Slow Motion and Time Effects]], [[Ultimate Design - Umbral Meridian]], [[Ultimate Design - Bedrock Hundred]] and [[Build Roadmap - From Zero to First Playable Combat]] |
| 8 | Reduced motion vs hit-stop: "stays (it's timing)" vs "halves extra hit-stop" vs "shortens or removes stops" | [[Photosensitivity and Motion Settings]] vs [[Special Moment Feedback Tiers]] §5.7 vs the [[Hit-Stop and Impact Frames]] checklist | Hit-stop stays and only the camera punch goes. The comfort note covers this case explicitly and lists turning hit-stop off as a mistake. **Fixed** on 2026-11-05 in [[Special Moment Feedback Tiers]], the [[Hit-Stop and Impact Frames]] checklist, [[Combat Moment Event Bus]] (TL;DR and code), [[Polish Checklist]] and [[Accessibility Settings Menu for Combat Games]] |
| 9 | Low-HP visual pulse: a heartbeat at 70→120 bpm (up to 2 Hz) vs vignette ≤ 1 Hz | [[Low HP and Clutch Feedback]] vs [[Photosensitivity and Motion Settings]] | Visual pulse ≤ 1 Hz (safety); the heartbeat **sound** keeps 70→120 bpm. **Fixed** on 2026-11-05 in [[Low HP and Clutch Feedback]] (table, sketch, checklist) and [[Accessibility Settings Menu for Combat Games]] |
| 10 | Wall-splat stop: 60–100 ms (tl;dr) vs 80–120 ms (body) | [[Throw Feel and Wall Impacts]] (internal) | 90 ms, which sits inside both ranges |
| 11 | T4 camera: "taken camera for killer (short) and victim" vs "the killer keeps control" | [[Special Moment Feedback Tiers]] vs [[KO and Finishing Blow Presentation]] | The killer keeps control unless inside a film or the match is over. **Fixed** in Special Moment Feedback Tiers on 2026-11-05 |
| 12 | Impact frames: 1–2 frames (KO) vs 2–4 at 30 fps (staging) vs 1–3 rendered frames | [[KO and Finishing Blow Presentation]], [[Ultimate Move Staging]], [[Hit-Stop and Impact Frames]] | 2 rendered frames (fits all three), shaped as one dark frame + an eased return per [[Photosensitivity and Motion Settings]] |
| 13 | Ult slow-mo: 0.2–0.4 s at 0.1–0.3× vs 0.3–0.6 s at 0.25–0.35× | [[Slow Motion and Time Effects]] (2026-11-04) vs [[Ultimate Move Staging]], [[KO and Finishing Blow Presentation]] (2026-11-05) | 0.5 s at 0.3×, from the newer notes; it also matches [[Ultimate Design - Bedrock Hundred]] |
| 14 | Counter-hit "victim flash tinted" vs the white flash reserved for hit confirm | [[Special Moment Feedback Tiers]] vs [[Status Effect VFX Language]] | The white flash stays white; the counter identity goes in the spark, sound and "COUNTER" text. A tinted body flash would blur the reserved signal |
| 15 | Ult and KO hit-stop: 200–300 ms (T4) vs 150–300 ms (ladder) vs 150–250 ms (KO freeze) | [[Special Moment Feedback Tiers]], [[Hit-Stop and Impact Frames]], [[KO and Finishing Blow Presentation]] | 200 ms for a landed ult, 250 ms for an ult KO: both inside every range |
| — | Parry colour (gold/yellow vs amber (255,170,40) vs blue) | the open questions | **Not picked.** It stays undecided; every parry row says "parry colour" and `PARRY_COLOUR_TOKEN` is nil |

## 5. Luau preset module (strict, pure data)

`ReplicatedStorage/Shared/FeelPresets.luau`. It contains no Roblox types and no requires, so it runs anywhere. It is deep-frozen. Times are in seconds (the vault convention, Top 50 #7), so the table's 110 ms is `0.11` here.

**Tested:** loaded in **Lune 0.10.5** with a check script (preset count; predicted stops ≤ 0.06; unpredicted stops equal to confirmed; trauma 0–1; FOV within ±6°; no white flash on an attacker; impact frames ≤ 3 and only at T4; taken camera only at T4; slow-mo only at T2+; Defensive bus at priority 5; no reward text on the victim; parry colour still nil; deep-freeze rejects writes). Result: `FeelPresets OK: 16 presets, all checks passed`. **Not run in Studio, and no type checker was run** (`luau-analyze` is not on PATH), so check the strict annotations in Studio or with luau-lsp.

```luau
--!strict
-- ReplicatedStorage/Shared/FeelPresets.luau
-- Pure data: one feedback preset per move tier ([[Feel Preset Library]]). No Roblox types, no requires,
-- so it loads in Lune. Times in seconds, angles in degrees, trauma 0-1 (shake = trauma^2), rumble 0-1.
-- Handlers (HitStop, TraumaShake, FOV owner, ScreenFx, CombatAudio, Haptics, callout lane) read it;
-- they never decide loudness themselves ([[Combat Moment Event Bus]]).

export type Viewer = "Attacker" | "Victim" | "Onlooker"
export type FlashKind =
	"None"
	| "HitConfirmWhite" -- reserved: white body Highlight on the victim of a confirmed hit
	| "ParryColour" -- colour undecided (open questions decision row); resolved by a token at load
	| "SteelCrack" -- guard-break steel (150,165,190) family, no body flash
	| "ElementCard" -- element-coloured card at the fist/blade (ult release), never on a body
	| "ImpactSilhouette" -- black Highlights on both fighters during impact frames
	| "LowHpVignette" -- edge vignette, self only
export type Bus = "Combat" | "Defensive" | "Music" | "None"
export type SlowTarget = "None" | "ParriedAttacker" | "BothFighters"
export type CameraMode = "Free" | "FilmTaken" | "VictimDeathCam"

export type HitStop = {
	attackerScreen: number, -- what the attacker's own screen plays (predicted, capped at 0.06)
	confirmed: number, -- victim and onlookers, from the server-confirmed result
	second: number, -- a second stop on body arrival (slam ground impact, wall splat); 0 = none
	predicted: boolean, -- false for outcome stops (parry, perfect parry, guard break) and ult/KO
	additive: boolean, -- true = added on top of the move's own row (counter-hit)
}
export type Shake = {
	attacker: number, -- trauma added on the attacker's screen
	victim: number, -- trauma added on the victim's screen
	onlooker: number, -- trauma for onlookers before distance falloff (0 = none)
	kickAttacker: number, -- directional kick in degrees on the attacker's screen (spring back to 0)
	kickVictim: number, -- kick on the victim's screen, pushed away from the attacker
	kickAxis: "None" | "Toward" | "Up" | "Down",
}
export type Fov = { attacker: number, victim: number } -- additive degrees through the single FOV owner
export type Flash = { victim: FlashKind, attacker: FlashKind, fade: number, colourPulse: boolean }
export type Slowmo = { target: SlowTarget, duration: number, rate: number }
export type Sound = { recipe: string, bus: Bus, priority: number, sub: boolean, duckDb: number, silenceBefore: number }
export type Rumble = { large: number, small: number, duration: number, wave: "Pulse" | "SpikeHoldDecay" }
export type Callout = { attacker: string?, victim: string? }
export type Onlookers = { spark: boolean, soundScale: number, sharedHitStop: boolean, screenLayer: boolean }

export type Preset = {
	tier: number, -- 0..4 (Special Moment Feedback Tiers)
	hitStop: HitStop,
	shake: Shake,
	fov: Fov,
	flash: Flash,
	impactFrames: number, -- rendered frames (PreRender callbacks), 0 = none; always via FlashGate
	slowmo: Slowmo,
	camera: { attacker: CameraMode, victim: CameraMode },
	sound: Sound,
	rumble: { attacker: Rumble?, victim: Rumble? },
	callout: Callout,
	onlookers: Onlookers,
}

local NO_SLOW: Slowmo = { target = "None", duration = 0, rate = 1 }
local FREE = { attacker = "Free" :: CameraMode, victim = "Free" :: CameraMode }
local NO_FOV: Fov = { attacker = 0, victim = 0 }
local NO_CALLOUT: Callout = {}

local function onl(spark: boolean, soundScale: number, sharedHitStop: boolean, screenLayer: boolean): Onlookers
	return { spark = spark, soundScale = soundScale, sharedHitStop = sharedHitStop, screenLayer = screenLayer }
end

local function pulse(large: number, small: number, duration: number): Rumble
	return { large = large, small = small, duration = duration, wave = "Pulse" }
end

local ULT_WAVE: Rumble = { large = 1, small = 0.6, duration = 0.38, wave = "SpikeHoldDecay" } -- spike, 80 ms hold, 300 ms decay

-- Global limits every handler enforces (one source of truth for the validator and the handlers).
local LIMITS = table.freeze({
	predictedHitStopCap = 0.06, -- Client Prediction of Combat Feedback 1a
	flurryBudget = 0.14, -- seconds of hit-stop per rolling 0.6 s
	flurryWindow = 0.6,
	fovKickClamp = 6, -- degrees, sum of all gameplay kicks (Photosensitivity and Motion Settings)
	onlookerFalloffFull = 20, -- studs: full onlooker trauma inside this
	onlookerFalloffZero = 100, -- studs: none beyond this
	flashGatePerSecond = 2, -- large flashes per rolling second
	impactFramesMax = 3,
	mergeWindow = 0.3,
	bigBudget = 3.5, -- seconds between Camera/Slowmo cues per player
	groupSize = 3, -- fighters nearby at which extra hit-stop and slow-mo go to 0
	lowHpEnter = 0.25,
	lowHpExit = 0.35,
	lowHpPulseMaxHz = 1,
})

local PRESETS: { [string]: Preset } = {
	M1Light = {
		tier = 0,
		hitStop = { attackerScreen = 0.03, confirmed = 0.03, second = 0, predicted = true, additive = false },
		shake = { attacker = 0, victim = 0, onlooker = 0, kickAttacker = 0, kickVictim = 0, kickAxis = "None" },
		fov = NO_FOV,
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0.08, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "FistHitLight", bus = "Combat", priority = 4, sub = false, duckDb = 0, silenceBefore = 0 },
		rumble = { attacker = pulse(0, 0.25, 0.04), victim = pulse(0.3, 0, 0.06) },
		callout = NO_CALLOUT,
		onlookers = onl(true, 0.7, true, false),
	},
	M1Finisher = {
		tier = 0,
		hitStop = { attackerScreen = 0.06, confirmed = 0.07, second = 0, predicted = true, additive = false },
		shake = { attacker = 0.12, victim = 0.12, onlooker = 0, kickAttacker = 0, kickVictim = 0, kickAxis = "None" },
		fov = NO_FOV,
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0.1, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "FistHitHeavy", bus = "Combat", priority = 4, sub = true, duckDb = 0, silenceBefore = 0 },
		rumble = { attacker = pulse(0, 0.3, 0.04), victim = pulse(0.45, 0, 0.08) },
		callout = NO_CALLOUT,
		onlookers = onl(true, 0.7, true, false),
	},
	Heavy = {
		tier = 0,
		hitStop = { attackerScreen = 0.06, confirmed = 0.11, second = 0, predicted = true, additive = false },
		shake = { attacker = 0.2, victim = 0.2, onlooker = 0, kickAttacker = 1, kickVictim = 1.25, kickAxis = "Toward" },
		fov = { attacker = -3, victim = 0 },
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0.12, colourPulse = true },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "FistHitHeavy", bus = "Combat", priority = 4, sub = true, duckDb = 4, silenceBefore = 0 },
		rumble = { attacker = pulse(0.36, 0.24, 0.1), victim = pulse(0.6, 0.4, 0.1) },
		callout = NO_CALLOUT,
		onlookers = onl(true, 0.7, true, false),
	},
	Crit = {
		tier = 0,
		hitStop = { attackerScreen = 0.06, confirmed = 0.13, second = 0, predicted = true, additive = false },
		shake = { attacker = 0.3, victim = 0.3, onlooker = 0, kickAttacker = 1.5, kickVictim = 1.75, kickAxis = "Toward" },
		fov = { attacker = -4, victim = 0 },
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0.15, colourPulse = true },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "FistHitHeavy+CritSting", bus = "Combat", priority = 4, sub = true, duckDb = 4, silenceBefore = 0 },
		rumble = { attacker = pulse(0.36, 0.24, 0.1), victim = pulse(0.6, 0.4, 0.1) },
		callout = NO_CALLOUT,
		onlookers = onl(true, 0.7, true, false),
	},
	Skill = {
		tier = 0,
		hitStop = { attackerScreen = 0.06, confirmed = 0.1, second = 0, predicted = true, additive = false },
		shake = { attacker = 0.25, victim = 0.25, onlooker = 0, kickAttacker = 0, kickVictim = 0, kickAxis = "None" },
		fov = NO_FOV,
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0.12, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "ElementRecipe", bus = "Combat", priority = 4, sub = false, duckDb = 3, silenceBefore = 0 },
		rumble = { attacker = pulse(0.36, 0.24, 0.1), victim = pulse(0.6, 0.4, 0.1) },
		callout = NO_CALLOUT,
		onlookers = onl(true, 0.7, true, false),
	},
	CounterHit = {
		tier = 1,
		hitStop = { attackerScreen = 0, confirmed = 0.025, second = 0, predicted = false, additive = true },
		shake = { attacker = 0, victim = 0, onlooker = 0, kickAttacker = 0.75, kickVictim = 0, kickAxis = "Toward" },
		fov = NO_FOV,
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "CounterSweetener", bus = "Combat", priority = 4, sub = false, duckDb = 0, silenceBefore = 0 },
		rumble = {},
		callout = { attacker = "COUNTER" },
		onlookers = onl(true, 0.7, false, false),
	},
	Parry = {
		tier = 1,
		hitStop = { attackerScreen = 0.08, confirmed = 0.08, second = 0, predicted = false, additive = false },
		shake = { attacker = 0, victim = 0, onlooker = 0, kickAttacker = 0.75, kickVictim = 0.75, kickAxis = "Toward" },
		fov = NO_FOV,
		flash = { victim = "None", attacker = "ParryColour", fade = 0.1, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "ParryRing", bus = "Defensive", priority = 5, sub = false, duckDb = 4, silenceBefore = 0 },
		rumble = { attacker = pulse(0, 0.7, 0.03) },
		callout = NO_CALLOUT,
		onlookers = onl(true, 0.7, true, false),
	},
	PerfectParry = {
		tier = 2,
		hitStop = { attackerScreen = 0.15, confirmed = 0.15, second = 0, predicted = false, additive = false },
		shake = { attacker = 0, victim = 0, onlooker = 0, kickAttacker = 0, kickVictim = 0, kickAxis = "None" },
		fov = { attacker = -3, victim = -3 },
		flash = { victim = "None", attacker = "ParryColour", fade = 0.12, colourPulse = false },
		impactFrames = 0,
		slowmo = { target = "ParriedAttacker", duration = 0.2, rate = 0.3 },
		camera = FREE,
		sound = { recipe = "PerfectParry", bus = "Defensive", priority = 5, sub = true, duckDb = 4, silenceBefore = 0 },
		rumble = { attacker = pulse(0, 0.7, 0.03) },
		callout = { attacker = "PERFECT", victim = "PARRIED" },
		onlookers = onl(true, 0.7, true, false),
	},
	GuardBreak = {
		tier = 2,
		hitStop = { attackerScreen = 0.12, confirmed = 0.12, second = 0, predicted = false, additive = false },
		shake = { attacker = 0, victim = 0.25, onlooker = 0, kickAttacker = 0, kickVictim = 1, kickAxis = "Toward" },
		fov = NO_FOV,
		flash = { victim = "SteelCrack", attacker = "None", fade = 0.4, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "GuardBreak", bus = "Defensive", priority = 5, sub = true, duckDb = 5, silenceBefore = 0 },
		rumble = { victim = pulse(0.8, 0, 0.15) },
		callout = { attacker = "GUARD BREAK", victim = "GUARD BREAK" },
		onlookers = onl(true, 0.7, true, false),
	},
	Launcher = {
		tier = 0,
		hitStop = { attackerScreen = 0.06, confirmed = 0.09, second = 0, predicted = true, additive = false },
		shake = { attacker = 0, victim = 0, onlooker = 0, kickAttacker = 3, kickVictim = 0, kickAxis = "Up" },
		fov = { attacker = 4, victim = 3 },
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0.1, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "FistHitHeavy+RisingWhoosh", bus = "Combat", priority = 4, sub = true, duckDb = 3, silenceBefore = 0 },
		rumble = { attacker = pulse(0.36, 0.24, 0.1), victim = pulse(0.6, 0.4, 0.1) },
		callout = NO_CALLOUT,
		onlookers = onl(true, 0.7, true, false),
	},
	Slam = {
		tier = 0,
		hitStop = { attackerScreen = 0.06, confirmed = 0.1, second = 0.08, predicted = true, additive = false },
		shake = { attacker = 0.4, victim = 0.4, onlooker = 0.3, kickAttacker = 4, kickVictim = 0, kickAxis = "Down" },
		fov = { attacker = -2, victim = 0 },
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0.12, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "GroundSlamCrater", bus = "Combat", priority = 4, sub = true, duckDb = 5, silenceBefore = 0 },
		rumble = { attacker = pulse(0.36, 0.24, 0.1), victim = pulse(0.8, 0.4, 0.15) },
		callout = NO_CALLOUT,
		onlookers = onl(true, 0.7, true, false),
	},
	WallSplat = {
		tier = 0,
		hitStop = { attackerScreen = 0, confirmed = 0, second = 0.09, predicted = false, additive = false },
		shake = { attacker = 0.35, victim = 0.35, onlooker = 0.3, kickAttacker = 0, kickVictim = 0, kickAxis = "None" },
		fov = NO_FOV,
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0.1, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "WallThumpCrunch", bus = "Combat", priority = 4, sub = true, duckDb = 4, silenceBefore = 0 },
		rumble = { victim = pulse(0.6, 0.4, 0.1) },
		callout = NO_CALLOUT,
		onlookers = onl(true, 0.7, true, false),
	},
	UltFilmLanded = { -- cinematic ult: values at the film's climax; the film owns camera, FOV, grade
		tier = 4,
		hitStop = { attackerScreen = 0.2, confirmed = 0.2, second = 0, predicted = false, additive = false },
		shake = { attacker = 0.6, victim = 0.6, onlooker = 0.3, kickAttacker = 0, kickVictim = 0, kickAxis = "None" },
		fov = NO_FOV, -- the film's climax FOV is a shot, not a kick (Ultimate Move Staging)
		flash = { victim = "ImpactSilhouette", attacker = "ElementCard", fade = 0, colourPulse = true },
		impactFrames = 2,
		slowmo = { target = "BothFighters", duration = 0.5, rate = 0.3 },
		camera = { attacker = "FilmTaken", victim = "FilmTaken" },
		sound = { recipe = "UltClimax", bus = "Combat", priority = 4, sub = true, duckDb = 24, silenceBefore = 0.2 },
		rumble = { attacker = ULT_WAVE, victim = ULT_WAVE },
		callout = { attacker = "CutIn", victim = "CutIn" },
		onlookers = onl(true, 0.7, false, true),
	},
	UltHitNonCinematic = { -- e.g. a beam: first confirmed catch is T2; ticks build trauma, one stop per cast
		tier = 2,
		hitStop = { attackerScreen = 0, confirmed = 0.1, second = 0, predicted = false, additive = false },
		shake = { attacker = 0, victim = 0.05, onlooker = 0, kickAttacker = 0, kickVictim = 0, kickAxis = "None" },
		fov = { attacker = 3, victim = 0 },
		flash = { victim = "HitConfirmWhite", attacker = "None", fade = 0.08, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "BeamAttack", bus = "Combat", priority = 4, sub = true, duckDb = 4, silenceBefore = 0 },
		rumble = { victim = pulse(0.6, 0.4, 0.1) },
		callout = { attacker = "MoveName" },
		onlookers = onl(true, 0.7, false, false),
	},
	UltKO = {
		tier = 4,
		hitStop = { attackerScreen = 0.25, confirmed = 0.25, second = 0, predicted = false, additive = false },
		shake = { attacker = 0.6, victim = 0.6, onlooker = 0.3, kickAttacker = 0, kickVictim = 0, kickAxis = "None" },
		fov = { attacker = -5, victim = 0 }, -- additive push-in for a killer who keeps control (clamped by the owner)
		flash = { victim = "ImpactSilhouette", attacker = "None", fade = 0, colourPulse = true },
		impactFrames = 2,
		slowmo = { target = "BothFighters", duration = 0.5, rate = 0.3 },
		camera = { attacker = "Free", victim = "VictimDeathCam" },
		sound = { recipe = "KillStinger", bus = "Combat", priority = 4, sub = true, duckDb = 24, silenceBefore = 0.2 },
		rumble = { attacker = ULT_WAVE, victim = ULT_WAVE },
		callout = { attacker = "K.O.", victim = "DEFEATED" },
		onlookers = onl(true, 0.7, true, false),
	},
	LowHp = { -- a level for the hurt player, not a pulse event
		tier = 0,
		hitStop = { attackerScreen = 0, confirmed = 0, second = 0, predicted = false, additive = false },
		shake = { attacker = 0, victim = 0, onlooker = 0, kickAttacker = 0, kickVictim = 0, kickAxis = "None" },
		fov = NO_FOV,
		flash = { victim = "LowHpVignette", attacker = "None", fade = 1, colourPulse = false },
		impactFrames = 0,
		slowmo = NO_SLOW,
		camera = FREE,
		sound = { recipe = "HeartbeatLoop+MusicLowPass", bus = "Music", priority = 1, sub = false, duckDb = 0, silenceBefore = 0 },
		rumble = {},
		callout = NO_CALLOUT,
		onlookers = onl(false, 0, false, false),
	},
}

-- Parry colour is undecided (open questions open decisions). Keep it a token so no preset
-- hard-codes gold, amber or blue; the VFX layer maps the token once the decision is made.
local PARRY_COLOUR_TOKEN: string? = nil

local function deepFreeze<T>(t: T): T
	if type(t) == "table" and not table.isfrozen(t :: any) then
		for _, v in t :: any do
			deepFreeze(v)
		end
		table.freeze(t :: any)
	end
	return t
end

return deepFreeze({
	LIMITS = LIMITS,
	PRESETS = PRESETS,
	PARRY_COLOUR_TOKEN = PARRY_COLOUR_TOKEN,
})
```

Wiring: the event bus handlers read `PRESETS[kind]` per role ([[Combat Moment Event Bus]]). `HitStop.apply(character, preset.hitStop.confirmed, …)` on victim and onlooker clients, and `attackerScreen` on the predicting attacker ([[Hit-Stop and Impact Frames]]). `TraumaShake.addTrauma(preset.shake.attacker)` plus `kick(kickAttacker)` ([[Camera Shake]]). The FOV owner adds `fov` and clamps with `LIMITS.fovKickClamp`. `ScreenFx` asks FlashGate before `impactFrames`. Rumble rows map to `HapticEffect` `Custom` keys ([[Haptics and Rumble]]). Map `"ParryColour"` to a real colour only after the decision row is closed.

## Common mistakes
- Copying a row's numbers into a handler instead of reading the module, so retuning a tier means editing five files.
- Topping up the attacker's predicted 60 ms stop when the confirm arrives. That reads as a stutter, not weight.
- A white Highlight on the attacker for an ult release or on a parrier. White on a body means "hit confirmed".
- Picking a parry colour in one preset before the decision row is closed.
- Turning hit-stop off under reduced motion. It's timing; remove the camera punch instead.
- Letting Forge template shakes and the trauma module both move the camera.
- Onlookers getting kicks, FOV kicks or slow-mo from someone else's fight. They get distance shake from world impacts only.
- Ten hit-stops on a ten-tick beam. Use one stop per cast; the ticks build trauma instead.
- Counting an impact-frame sequence as one flash when it contains several luminance reversals.

## Checklist
- [ ] `FeelPresets.luau` in `ReplicatedStorage/Shared`, loaded by the event bus; handlers hard-code no numbers.
- [ ] Check script run (Lune or Studio command bar) after every edit to the table.
- [ ] Predicted stop ≤ 60 ms; outcome, ult and KO stops come only from the server.
- [ ] Flurry budget, 0.3 s merge, 3.5 s big-effect budget and group-fight scaling are on.
- [ ] FlashGate in front of every impact frame; flashes-off and reduced-motion paths tested.
- [ ] Forge `Shake` children stripped (or onlooker-only) once the trauma module ships.
- [ ] Parry colour decided in then mapped to the token.
- [ ] Blind outcome test: testers name each row by sound alone ([[Combat Mix and Priority]]).
- [ ] Conflicts 7, 8 and 9 fixed in their source notes, or rejected.

## Sources
- Hit-stop: [[Hit-Stop and Impact Frames]], [[Client Prediction of Combat Feedback]] (§1a, the 0.06 s cap), [[Air Combo Camera and Feel]], [[Throw Feel and Wall Impacts]], [[KO and Finishing Blow Presentation]]
- Camera: [[Camera Shake]], [[Combat Camera]], [[Slow Motion and Time Effects]], [[Ultimate Move Staging]], [[Multiplayer Cinematics and Fairness]]
- Screen and colour: [[Screen Effects]], [[Status Effect VFX Language]], [[Ultimate VFX Escalation]], [[Photosensitivity and Motion Settings]], [[Low HP and Clutch Feedback]]
- Tiers and routing: [[Special Moment Feedback Tiers]], [[Combat Moment Event Bus]]
- Sound: [[SFX Recipe Book]], [[Combat Mix and Priority]], [[Hit Sound Layering Recipes]]
- VFX: [[Forge Recipe Book]], [[Forge Recipe - Block Spark and Perfect-Parry Flash]], [[Forge Recipe - Guard Break]], [[Forge Recipe - Punch Impact Light Variant]], [[Forge Recipe - Ground Crater with Rocks]]
- Touch: [[Haptics and Rumble]]
- Decisions: the open questions (parry colour), [[Top 50 Rules]] (#45, #47, #48)

Related: [[Game Feel MOC]] · [[Game Feel Principles for Combat]] · [[Ultimate Showcase]] · [[Polish Checklist]]

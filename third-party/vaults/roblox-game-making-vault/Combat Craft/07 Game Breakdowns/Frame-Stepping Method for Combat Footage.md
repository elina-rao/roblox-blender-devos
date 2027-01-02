---
tags: [method, footage, frame-data, ffmpeg, yt-dlp, measurement, breakdown, reference]
source_confidence: medium (recipe tested on 5 Nov 2026 with yt-dlp and ffmpeg on Windows; pitfalls seen in the Deepwoken pass-3 clips)
updated: 2026-11-05
---
# Frame-Stepping Method for Combat Footage

> [!tldr]
> - Measure timings from video by **counting frames between two visual events**, not by eyeballing playback. Download a **60 fps** stream with yt-dlp, **check it is really constant 60 fps**, then use ffmpeg to make **frame-numbered contact sheets** and count.
> - Accuracy: **±1 frame per event at the source fps** (±17 ms at 60 fps, so ±33 ms for an interval), **plus unknown input lag** if one end of the interval is a key press. Intervals between two on-screen events (spark to spark) avoid input lag entirely.
> - The main ways this goes wrong: 30 or 24 fps uploads (many 2026 videos are 24 fps), variable frame rate, duplicated frames from a capped game or recorder, slowed-down b-roll that isn't labelled, and old footage measured against a current patch.
> - For bright, repeatable events (parry sparks, hit flashes) a small **colour-threshold detector** finds the frames, and you then check each one by eye. In the Deepwoken pass it agreed with the manual count to within 1 frame.

Used for: [[Deepwoken Parry Feint and Posture Numbers]] · [[Deepwoken Dodge Roll and Tempo]] · [[Deepwoken Mechanics Reference]]. General breakdown workflow: [[How to Break Down a Combat Game]].

## 1. Recipe

**1. Find clips.** Use test videos, slow-motion comparisons, tutorials with key overlays, and 1v1s against a single opponent. List the candidates first and check each one's date and maximum fps:

```bash
yt-dlp --flat-playlist --print "%(id)s | %(title)s | %(duration)s" "ytsearch8:<game> parry test"
yt-dlp -j <id> | python -c "import json,sys;d=json.load(sys.stdin);print(d['upload_date'],max(f.get('fps') or 0 for f in d['formats'] if f.get('vcodec')!='none'))"
```

**2. Download only the video stream** (no audio needed, smaller file). Keep each download in its own scratch folder:

```bash
yt-dlp -f "bv*[height<=720][fps>=50][ext=mp4]/bv*[height<=720][fps>=50]" -o "%(id)s.%(ext)s" <id>
```

At 720p you can read characters and VFX. If you need to read HUD icons or cooldown text, 1080p is the minimum.

**3. Check the frame rate.** `r_frame_rate` and `avg_frame_rate` must both be 60/1:

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate,avg_frame_rate -of csv=p=0 in.mp4
```

If `avg_frame_rate` is something like 355450/5923, the file is variable frame rate. Re-time it with `-vf fps=60` and expect ±1 extra frame of error.

**4. Get an overview sheet** to find the moments worth counting (1 frame every N seconds, with timestamps burned in):

```bash
ffmpeg -i in.mp4 -vf "fps=1/5,scale=320:-1,drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='%{pts\:hms}':x=5:y=5:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=8x8" -frames:v 1 overview.png
```

**5. Make a frame-numbered sheet** of the moment: crop to the fighters, every source frame, numbered from 0:

```bash
ffmpeg -ss 181.35 -t 1.35 -i in.mp4 -vf "fps=60,crop=400:300:440:180,scale=200:-1,drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='%{eif\:n\:d}':x=3:y=3:fontsize=16:fontcolor=yellow:box=1:boxcolor=black,tile=12x7" -frames:v 1 sheet.png
```

Frame *n* is at `start + n/60` s. To label with absolute time instead, use `text='%{pts\:flt\:181.35}'`. With `-ss` before `-i`, pts restarts at 0.

**6. Count.** Pick events with a sharp first frame: the first frame of a spark or flash, the first frame a limb leaves its rest pose, the first frame of a key-overlay highlight. Interval = (frame B − frame A) / fps. Repeat on at least 3 instances and report the range, not one value.

**7. Optional detector for flashes.** Pipe small raw frames out of ffmpeg and count pixels above a colour threshold per frame. Pure Python is fast enough at 160x90 (about 19 s for 4 minutes of video):

```bash
ffmpeg -ss 0 -t 240 -i in.mp4 -vf "crop=400:300:440:180,fps=60,scale=160:90" -f rawvideo -pix_fmt rgb24 -
# per frame: count pixels with R>235, G>205, B<150 (yellow spark); onset = first frame over the threshold after 6 quiet frames
```

Then check every onset in a frame sheet. Gold floors, fire mantras and UI bars also trigger it.

**8. Write it up** with the source fps, the clip (URL, timestamp, upload date, and so the patch era), the method, the frame counts, n, and the uncertainty. In this vault the label is **Measured (pass N)**.

## 2. Worked example (Deepwoken pass 3)

| Item | Value |
|---|---|
| Clip | SpidersDW parry-trade tips video, uploaded 8 Apr 2024, 3:01–3:07 (M1-only parry trade) |
| Stream | 1280x720, 60/1 constant (ffprobe) |
| Events | First frame of each yellow parry spark |
| Counts | Sparks at frames 9, 38, 73 (start 181.35 s); a second trade at 185.57, 186.15, 186.60 s. Intervals of 29, 35, 35, 27 frames; the detector gave 28/35 for the first trade |
| Result | 0.45–0.58 s spark to spark, ±17 ms per onset. The pattern alternates (about 28 then 35 frames), which fits two weapons with different swing speeds |
| Caveat | 2024 patch era. Parry stun went up about 33% in Nov 2025, so current trades are slower |

## 3. Pitfalls

| Pitfall | What happens | Fix |
|---|---|---|
| **30 / 24 fps uploads** | Each frame is 33 or 42 ms, so a 0.2 s window is 5–6 frames and ±1 frame is ±17–20% | Filter `fps>=50`. If only 30 fps exists, report it as ±33 ms and use it only for long events (stuns over 0.5 s, cooldowns). Several 2026 Deepwoken guides are 24 fps |
| **Variable frame rate** | Frame index no longer maps to time; intervals drift | Check `avg_frame_rate`; re-time with `fps=60`; prefer clips that are CFR |
| **Game or recorder capped below the upload fps** | A 30 fps capture uploaded at 60 shows duplicate frame pairs, so it looks like 60 but has half the resolution | Step through a fast motion: if every other frame is identical, treat the clip as 30 fps (`mpdecimate` counts duplicates) |
| **Unlabelled slow motion** | Slowed b-roll inflates every interval (SpidersDW's 240 fps video slows some background footage to 1/4) | Check against something with a known duration, such as walking speed or a known 1.05 s guard-break stun, before trusting a segment |
| **YouTube re-encoding** | Compression blurs the first frame of fast VFX, and onsets can look 1 frame late | Count onsets as "first frame clearly different from the previous one", and use the same rule for every event |
| **Input lag** | Key press → server → animation includes ping, frame time and the game's input delay. None of that is visible | Only measure on-screen-to-on-screen intervals. With a key overlay, report the result as an upper bound on the game's own timing |
| **Ping compensation** | Some games (Deepwoken since 2024) stretch parry and dodge windows for high-ping players | Note the recorder's ping if the video shows it; prefer low-ping footage |
| **Patch era** | Old footage measures old numbers | Write down the upload date and check the game's patch notes for changes after it |
| **Cropped or zoomed edits** | Editors crop the HUD or zoom in, so cooldown icons are lost | Use raw gameplay or streams for HUD reads; tutorials for animations |
| **drawtext crash on Windows** | ffmpeg segfaults or fails with "Fontconfig error" if no font is given | Always pass `fontfile='C\:/Windows/Fonts/arial.ttf'` (escape the colon) |
| **YouTube rate limits** | Subtitle and format requests return HTTP 429 after a burst | Space out requests and download only what you'll count |

## Common mistakes
- Reporting one interval as "the" value. Count 3 or more instances and give the range and n.
- Treating a composite interval as a single mechanic. For example, spark to spark in a parry trade = recovery + windup, not the parry stun.
- Measuring against a key overlay without saying the result includes input and network delay.
- Forgetting to check fps and CFR before counting. A single 24 fps clip ruins the table.
- Mixing footage from different patches in one average.
- Keeping downloaded videos around. Delete them after measuring and keep only the sheets and counts.

## Checklist
- [ ] Clip URL, timestamp, upload date and patch era written down.
- [ ] `ffprobe`: 60/1 for both r_frame_rate and avg_frame_rate (or VFR noted).
- [ ] No duplicate-frame pairs in fast motion; no unlabelled slow motion.
- [ ] Events defined before counting (which frame counts as the onset).
- [ ] n ≥ 3, range reported, ±1 frame per event stated.
- [ ] Input lag and ping noted as unknown when a key press is one end.
- [ ] Each result labelled "Measured (pass N)" with confidence.
- [ ] Videos deleted after measuring.

## Sources
- Tools: yt-dlp format selection and `--print` templates; ffmpeg `fps`, `crop`, `scale`, `tile`, `drawtext` (`%{pts}`, `%{eif:n:d}`) and `rawvideo` output; ffprobe stream fields
- Clips used: SpidersDW [Parry Trade tips](https://www.youtube.com/watch?v=Fsc2AeipoJY) · SpidersDW [Feinting tips](https://www.youtube.com/watch?v=dRDYEj9Wt1A) · SpidersDW [240 vs 60 FPS](https://www.youtube.com/watch?v=7KouRKzjTj0) (the slowed b-roll pitfall) · CometSH-MING [Rollcaught](https://www.youtube.com/watch?v=vvR4aMMdNnY) (a creator's own frame count, 0.167 s written as 0.06 s) · a 2026 guide uploaded at 24 fps ([L5efTEitm28](https://www.youtube.com/watch?v=L5efTEitm28))

Related: [[How to Break Down a Combat Game]] · [[Combat Animation Timing]] · [[Game Breakdowns MOC]]

# Reel Studio — session notes (read this first)

> **MANDATORY: read `MOTION.md` (same folder) before writing any animation code.**
> It defines the motion rules every reel must follow (easing, pacing, anticipation,
> follow-through, offset, seamless transitions). It applies to every topic and style and is
> not tied to any previous video. Sections below are project notes; MOTION.md is the law.

Instagram Reels for an **Uzbek audience**, made fully with code: Claude writes the
animation (HTML canvas), renders it with headless Chromium + ffmpeg, voice via
ElevenLabs. Last updated: 2026-11-30.

---

## 1. Current project: "Toʻy yoki biznes" (wedding vs. investment)

**Status:** v-final rendered (55.5 s, 1080×1920, with music). Waiting on:
- [ ] **Contact handle** for the end card → set `"contact": "@handle"` in `poster-reel/timeline.js` (or in `build.py` output) and re-render. `P9` shows it automatically.
- [ ] User feedback on the latest render (they have not reviewed it yet).

### Script (Uzbek, new Latin alphabet with oʻ gʻ, voiced, 6 clips `audio/s1..s6.mp3`)
1. *[curious]* Kelajakdagi oilangiz bilan kambagʻal boʻlishni xohlaysizmi... yoki boy? Mana nima uchun bu muhim.
2. Aytaylik, toʻyga 50 million soʻm sarfladingiz. Hammasi — bir kunda. Lekin bundan yaxshiroq yoʻl bor edi.
3. *[warmly]* 10 millionga eng yaqin doʻstlaringiz va eng qadrli insonlaringiz uchun dasturxon yozing. Eng mazali taomlar. Eng chiroyli xotiralar.
4. Qolgan 40 million esa — investitsiya. Oʻz biznesingiz, oʻquv markazi yoki startap. Va siz shu yoʻlda davom etasiz.
5. Endi tasavvur qiling: oʻn yildan keyingi ikki versiyangiz. Biri — bir kunlik toʻyga 50 million sarflagan, qoʻlida hech narsa qolmagan. Ikkinchisi — oʻsha pulni investitsiya qilgan va bugun oʻz biznes tarmogʻini boshqaradi.
6. Qaysi birini tanlaysiz? [pause] Bu — sizning yoʻlingiz. Obuna boʻling.

"Aytaylik" (let's say) is used because the "50 mln average wedding" figure is unverified.

### Scenes (posters → `POST[]` in `index.html`, cut times in `timeline.js`)
| # | Voice | Visual | Transition in |
|---|---|---|---|
| P0 | s1 | Groom (cutout) hunched on chair, red circle, dotted orbit, QR, barcode | — |
| P1 | s2 (1–3) | Toʻyxona photo strip opening + red rects + **50 000 000** counter | slide |
| P2 | s2 (4) | Black, planets, "lekin / yaxshiroq yoʻl bor" | zoom |
| P3 | s3 | Family at dastarxon in iris circle + red circle | red circle wipe |
| P4 | s4 (1–2) | Jar of coins drops in + **40 000 000** counter | slide |
| P5 | s4 (3–6) | Barista collage, labels BIZNES / OʻQUV MARKAZI / STARTAP | whip |
| P6 | s5 | **Split screen A/B**, year rolls 2026→2036, focus switches A→B | zoom |
| P7 | s6 (1) | Black, two frames A and B, "qaysi birini tanlaysiz?" | zoom |
| P8 | s6 (2) | Fog landscape, red sun rising, "sizning yoʻlingiz" | fade |
| P9 | s6 (3) | Black end card "obuna boʻling" (+ contact) | fade |

---

## 2. What the user wants (learned the hard way — follow these)
- **Uzbek language, Uzbek people, Uzbek settings.** No people of other nationalities.
- **Style reference = "miracle studios" poster collage reel:** B&W photo cutouts on light-grey gradient, big **red circles/rectangles**, tiny Swiss labels, QR, barcode, rotating badge, giant blurred words, black interludes.
- **Real motion, not slides:** transitions (slide/zoom/whip/red-circle wipe), things enter/exit, constant drift, counters roll, text resolves from blur.
- **No "heartbeat" beat-pulse** zoom/pulsing. Smooth, normal motion. Cuts may sit on beats.
- **Nothing "crazy"** (the rock-on-head was removed for that reason).
- Topics: **emotional choice + real money logic**, big numbers, "sweet/nutritious" script. Generic "how X works" and solar were rejected as boring.
- Words: say **"xotiralar"** not "rasm", **"investitsiya"** not "kofe-shop".
- **Deliver one file with music** (no separate no-music version).
- **Study references frame-by-frame, apply their principles** (see §8). Ask the user for screen recordings; Instagram links alone are not readable.
- Keep replies short; user prefers simple English or Uzbek.
- Ask before spending credits on new paid generations unless the user already asked to generate.

---

## 3. Pipeline
```
poster-reel/
  index.html   animation engine (canvas). POST[] = scenes, TRANS[] = transitions,
               TX[] = on-screen text per voiced phrase, phrase()/words() = kinetic text
  build.py     voice timing (TEMPO 1.06), caption phrase timing via silence detection,
               POSTERS list (scene, phrase) -> cut times, writes timeline.js + audio/voice.wav
  music.py     music from START=3.09 s of the track, cuts snapped to beats, ducking
               under voice (sidechaincompress), volume 0.36, writes audio/mix.wav
  render.js    Playwright: serves folder over local HTTP (needed for images), renders
               30 fps frames -> ffmpeg; `stills` mode for checks
  assets/      B&W graded images; ai-originals/ = raw AI images
  audio/       s1..s6.mp3 voice clips
music/beats.json  beat times of the music track
```

### Rebuild & render
```bash
cd reel-studio/poster-reel
python3 -I build.py            # needs audio/s1..s6.mp3
# put the music file at ../music/silo.wav first (see §5), then:
python3 -I music.py
NODE_PATH=$(npm root -g) node render.js stills x 4 20 40    # check frames -> frames/
NODE_PATH=$(npm root -g) node render.js video raw.mp4       # ~10 min
ffmpeg -i raw.mp4 -c:v libx264 -preset slow -crf 23 -maxrate 14M -bufsize 28M \
  -pix_fmt yuv420p -c:a copy -movflags +faststart toy-yoki-biznes.mp4
```
Needs: Node + Playwright (preinstalled in cloud env), ffmpeg, Python with numpy,
`pip install librosa rembg[cpu]` (librosa for beats, rembg for cutouts; rembg downloads
its `isnet-general-use` model from GitHub on first use).

---

## 4. Tools & settings
- **Voice:** ElevenLabs `creative_generate_speech`, model `eleven_v4`,
  voice **"Akmal - Reels and Shorts"** `xYNr7ASOv9x4zO9QtMy8`, `generations_count: 1`.
  Flow `KeQRFOWYbcwfUbs7RV2R`. ~100–220 credits per clip.
- **Images:** ElevenLabs `creative_generate_image`, model `gpt-image-2.5-sunburst`,
  ~190 credits (~$0.04) each, output 1280×720. Prompt pattern: "Black and white editorial
  photograph … young Uzbek man, Central Asian features … plain light grey studio background".
  Image flow `R1Y0sk9EW5aZup2VVbwa`. Higgsfield account has **0 credits**.
- **Stock:** Pexels via CDN `https://images.pexels.com/photos/{id}/pexels-photo-{id}.jpeg?w=1400`
  (search pages are blocked from cloud; find IDs with WebSearch). Unsplash/Wikimedia blocked/rate-limited.
- **Fonts:** Inter Display (Bold/ExtraBold/SemiBold/Medium) + Inter Medium (in `fonts/`, OFL).
- **Palette:** RED `#D3170F`, INK `#111`, light bg radial `#F4F3F1 → #9F9C98`, dark `#050505`.

## 5. Assets & licensing
| File | Source |
|---|---|
| groom, hall, alone, family, barista, gens, biz | AI-generated (ElevenLabs) — imaginary people |
| rock (unused), jar 6774947, coins 11391951, fog 694458 | Pexels (free license) |
| Music | User-supplied **"Silo – meaningful love (slowed, instrumental)"** — *not stored here* (copyrighted). Re-upload it and save as `reel-studio/music/silo.wav` (`ffmpeg -i <file> -ar 44100 -ac 2 silo.wav`). Instagram may mute/limit reels with this track baked in. |

## 6. Known limits
- Claude cannot listen to audio — user must check voice pronunciation and music.
- People are still images (moved/animated as layers). Next upgrade idea: AI image-to-video
  clips for real movement (costs more credits — ask first).
- Final mp4 is ~100 MB due to film grain; lower grain alpha (16) or raise CRF to shrink.

## 7. Earlier work (for context)
Solar-panel reel (rejected as boring) and the first wedding drafts lived only in the
session scratchpad and are gone; the approach evolved: dark neon → Swiss editorial →
poster collage with stock → Uzbek AI images → motion engine → new script (current).

---

## 8. Where the motion rules came from (reference reel `DgVwS1YIUu7`, 2026-11-30)

**The actual rules live in `MOTION.md`.** This section is only the origin story and an audit.

The user shared a screen recording of a reel titled roughly **"Stop expecting professional
animations from Claude using a basic prompt"**. It explains *why AI-made motion looks amateur*,
which is exactly the feedback the user keeps giving ("it's like a presentation").
Text below is reconstructed from its captions (audio not heard) — treat wording as approximate.

**Claim of the reel:** Claude defaults to **linear** motion. It does not use different **easing
curves**, **animation pacing**, **slow-down** (slow-in/slow-out), **follow-through & overlap**,
**anticipation**, **offset** (stagger), or **seamless transitions**. Pro vs amateur = how
*detailed the prompt* is. So: always spell these out and apply them in code.

What each scene of that reel demonstrated visually (use as a checklist):
| Principle | Shown as | How to do it in `index.html` |
|---|---|---|
| Linear vs easing | straight line vs S-curves labelled ease-in, ease-out, ease-in-out, **overshoot** | Never use `t` directly. Use a bezier/ease set (see snippet). Overshoot for pops/entrances (`easeOutBack`). |
| Pacing | keyframe diamonds on a line, uneven spacing | Vary speed: fast action, then long settle. Don't give every element the same duration. |
| Slow down | dot decelerating along a line | Camera/drift moves use `easeInOutCubic`; arrive slowly. |
| Follow-through & overlap | wave line whose tail lags the dot | Secondary parts (shadow, text, rings, hair/cloth) trail the main object by 3–6 frames and keep moving after it stops. |
| Anticipation | coil compresses/winds up **before** it launches | Before a big move, go 3–6% the other way for ~0.15 s (squash, pull back), then fire. |
| Offset (stagger) | row of bars, each one starting later, amplitude decaying | `delay = i*0.06`, optional decaying amplitude. Never animate a group in unison. |
| Seamless transitions | one continuous line/dot passing through three cards, shapes morphing (circle→square→triangle) | Match-cut: the red circle of scene N becomes the red circle of scene N+1; keep one **persistent thread element** (a red dot/line) that travels across scenes. Avoid hard cuts. |
| Amateur vs professional curve | jagged line vs smooth S-curve | Smooth velocity everywhere; no sudden stops. |

Easing helpers to add/keep (JS):
```js
const easeInOutCubic=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const easeOutBack=(x,c=1.70158)=>{x-=1;return 1+x*x*((c+1)*x+c)};   // overshoot
const easeOutExpo=x=>x>=1?1:1-Math.pow(2,-10*x);
const spring=(x,k=7,w=10)=>x<=0?0:1-Math.exp(-k*x)*Math.cos(w*x);   // follow-through wobble
const stagger=(t,i,step=.06,dur=.6)=>(t-i*step)/dur;                // offset
```

Audit of the current engine vs. these rules (TODO next session):
- ✅ already: spring entrances, expo easing, blur-resolve text, stagger on some words, wipe transitions.
- ❌ missing: **anticipation** before entrances/transitions; **follow-through** on secondary layers
  (shadows, rings, QR, text lag the subject); **offset** on groups (photos, bars, labels all enter
  together); **uneven pacing** (every scene paces the same); **match-cut / shared element**
  transitions (we use generic slide/zoom/whip).
- Idea: a persistent **red dot** that travels between scenes and "becomes" the next scene's red
  circle (ties to the red-circle poster style the user likes).

Style notes of that reel (optional alternative look, *not* the user's chosen style): glowing white
neon line-art on pure black, one bright dot moving along every path as the "protagonist", tiny
lowercase sans caption bottom-left with word-by-word blur-in, small labels under each icon.
**User's chosen target style stays the "miracle studios" poster collage** (sections 2 and 7).

**Prompt checklist to reuse whenever animating (copy into the task):**
"Use easing curves (never linear), overshoot on pops, anticipation before big moves,
follow-through/overlap on secondary elements, staggered offsets on groups, uneven pacing with
slow settles, and seamless match-cut transitions with one persistent thread element."

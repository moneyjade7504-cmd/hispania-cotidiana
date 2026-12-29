---
name: history-myth-buster
description: Make a "history / myth buster cartoon video" in the flat explainer-cartoon style (thick outlines, paper date tags, stamps, maps, blueprints, posable cartoon cast), rendered on this Windows PC with the toolkit in D:/claude/history-myth-buster. Use when the user sends a script + source log (reply first with the ordered asset list), a narration + script (with [SCENE]/[MAP]/[DOCUMENT]/[TITLE CARD]/[DIAGRAM] notes) and asks for a video in this style, or asks to change/improve this style.
---

# History / Myth Buster cartoon video (Windows build)

Everything lives in `D:/claude/history-myth-buster/` (called ROOT). It was rebuilt from scratch on 2026-12-28 from the
written description of an older `houdini/` toolkit that is NOT on this PC: Houdini, Venice and their characters do not
exist here. Reference build: `episodes/viking-horns/` (19 shots, 62 s, `out/viking-horns.mp4`). Look at it first
(`node tools/stills.mjs episodes/viking-horns/index.html <dir>`) and match or beat it.
Answer the user in Vietnamese. Videos are in the language of the script.

## Step 0 - script + source log arrive: read it all, then send the asset order

Read the whole script and log before replying. All research and data work is Claude's: pull every date, place, number,
name and quote, check each against the script line, flag anything missing, mismatched or uncited. Then send **one
numbered asset order, most important first**. "Assets" = visual and research material only; never list the script, the
voice-over, the cold open or a sponsor decision. Order: 1 key documents and newspapers, 2 paintings, prints, old maps,
3 photos of people, 4 places and objects, 5 video clips (motion reference; only rights-cleared footage on screen),
6 data and chart sources.

- For each item: exact name (artist + title, paper + date, archive), where it appears, its exact place and scope (which
  city, which part, which years, which institution), and the default used if it does not come.
- Filter into 4 boxes: **Needed PD, Needed R, Nice PD, Nice R** (PD = public domain; R = on screen only if the user owns
  the rights, fine as drawing reference). One running number per item. Chart data counts as PD.
- Add up to three "make it pop" ideas, one line on what Claude builds itself, the fact-check issues with suggested
  fixes, and `[SHOT]` notes for passages that would be static. Then wait for assets + voice, or "run".
- When assets come: open each file, say kept / not used and why, save kept ones as `assets/img/<slug>`, log in `ASSETS.md`.

## Protocol

1. **Intake.** `episodes/<slug>/` with `assets/audio/`, `assets/img/`, `js/`, `out/`; clean spoken text in `script.txt`,
   one paragraph per line, bracketed notes on their own line (skipped by the aligner). Run `tools/voice.py`.
   Lines marked `??` matched poorly: compare with the "heard" text and tell the user about skipped or changed lines.
2. **Plan.** `PLAN.md`: anchor phrase -> shot -> motion beat, new cast, defaults.
3. **Preview.** Show ~10 s plus a character sheet for new cast and wait for "run". If the user already said "run", build
   straight through. A new main character: ask for art or get the sheet approved first.
4. **Build and verify.** Contact sheets of every shot at two moments, then action shots frame by frame. Fix every fault
   of the same kind, not just the first.
5. **Render, deliver** the MP4 with defaults chosen and what to check by ear. No git remote is set up here.
6. **Learn.** Add lessons below after every video.

## Commands (from ROOT, Git Bash)

```bash
venv/Scripts/python tools/voice.py episodes/X/script.txt episodes/X/assets/audio/narration.mp3 episodes/X/js/timing.js
venv/Scripts/python tools/align.py episodes/X/assets/audio/narration.mp3 episodes/X/js/timing.js episodes/X/words.json   # always run after voice.py: measures every word
node tools/plan.mjs episodes/X   # scenes.txt (place|date|picture, one line per paragraph) -> PLAN.md with times
node tools/stills.mjs episodes/X/index.html <outDir> 0.35,0.85 [shotId,shotId]   # 3x3 contact sheets
node tools/at.mjs     episodes/X/index.html <outDir> 12.4 12.6                   # full-size frames
node tools/export.mjs episodes/X/index.html episodes/X/out/X.mp4 30 [from] [to]  # picture + sound + mix
D:/claude/bang-ve-tay/venv/Scripts/python tools/tts.py script.txt out.wav bm_george   # test voice only
```
Chrome is driven directly over DevTools (`tools/chrome.mjs`): no Playwright or npm install. A 62 s film exports in about
a minute with 6 workers. Open `index.html` in Chrome to scrub with the voice (score and foley are only in the MP4).
If `venv` is missing: `python -m venv venv && venv/Scripts/python -m pip install --only-binary=:all: pocketsphinx==5.0.4 numpy`.

## Toolkit

| File | Gives |
|---|---|
| `js/toon.js` | `Toon`: 1920x1080 primitives, `P` path builders (poly, smooth, rect, ell, limb, svg), `shape`, `union` (one outline), `line`, `text`, `glow`, `grad`, `at`, `prog`, `ease`, `rng` |
| `js/common.js` | `FX`: `settle ring pendulum approach dropBounce toss`, `cam push shake blink`, `cel` (flat colour + shadow crescent), `paper dateTag caption stamp bigText bubble callout cross newspaper finish` |
| `js/chars.js` | `Chars.draw(ctx, who, pose)`: IK arms and legs, 5 outfits (`tunic suit work gown` + fur/cape), hair, beards, brows, mouths, 6 hats/helmets in `HAT` (usable as props), hands `open fist grip point none`, `walk`, `talk`. Cast: curator (host), viking, farmer, designer, singer |
| `js/sets.js` | `Sets`: sky, waves, longship, deck, museum, plinth, glass, desk, northMap (lon/lat via `ll`), pin, farm, blueprint, theatre, audience, workshop, parchment, splash |
| `js/teeth.js` | `Teeth`: tooth characters, cutaway row (full/lean/gap/none), lower jaw from above with a tongue, jawbone. Cast: iceWoman, dentist, evolution, ana, ben, chi, dev, expertA, expertB; outfit `hide` |
| `js/player.js` | `Voice(TIMING).at('phrase', after)` / `.end()` give spoken times and throw if the phrase was not said; `Film({dur, voice, shots, sfx, moods})` |
| `tools/sound.mjs` | Synthesised score: `adventure sneaky mystery grand tense still silence`; foley: `click pop boing whoosh whooshDown slide paper thud stampHit clang clank ding shine dig scratch ratchet curtain applause flutter splash sea wind bubbles creak swell` |
| `sheet.html` | character sheet |

New episode: copy `episodes/viking-horns/index.html` and the structure of `js/show.js`. Keep series-only cast and sets in
the episode's own `js/`; move them to the shared files when a second episode needs them.

## Style rules (locked)

- Flat sets, thick dark outlines, warm paper props, paper date tag top left, paper caption strip bottom right, slow
  push-ins, hard cuts, counters, stamps, newspaper slams. Fonts Fredoka + Luckiest Guy (OFL / Apache, in `assets/fonts`).
- Bright, vivid, full frames: every shot has a foreground, middle ground and background. Low vignette and grain.
- Unspoken chapter titles become a paper strip in the pause. Bracketed notes are shot orders: build exactly that shot.
- The main character keeps one face. Real people without a supplied portrait are generic cartoons: tell the user.
- No copied footage, logos or mastheads; newspapers get invented names. People only mentioned can be silhouettes.
- Every cut, stamp, sound and acting beat lands on a spoken word. Characters act out what the line says.
- Moves have a reason and believable physics: anticipation, follow-through, no jitter, eyes on what matters. Props work
  like the real thing; pins land on the true coordinates.

## Lessons

- Arms: let `elbow()` choose the bend (outer, lower). Force `bendL/bendR` only after checking a still.
- `flip: true` mirrors hands and look too. Eyes under `horned`/`winged` need the raised hat position already in `head()`.
- Shots under 1.3 s cannot hold a staggered reveal: start them on an earlier word.
- A stamp becomes visible 0.16 s before its hit: leave the previous action time to finish.
- Draw glass over props at 12% at most, or it washes them out. Labels on maps go away from pins and icons.
- Fredoka and Luckiest Guy here are the Latin subset: Vietnamese letters fall back to Segoe UI. Test other alphabets first.
- Grain is expensive to compress: CRF 22 / `fast` is about 13 Mbps; CRF 17 gave 26 Mbps with no visible gain.
- pocketsphinx knows English only. Other languages need another recogniser before this pipeline works.
- `voice.py` alone guesses the words it misses (81% measured on a 13 min voice). `align.py` forces the script onto the voice: 99.6%. Put names the dictionary lacks in `words.json` (ARPAbet).
- `S.workshop` carries costumes and horned helmets from viking-horns: use a plain set for other topics.
- Voices over 2-3 min: send the cold open (about 1 min) and PLAN.md, then build on "run".

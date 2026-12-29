---
name: unfolded-history-animated-documentary
description: Produce original Spanish-language animated historical documentaries from verified research, script, narration, reusable 2D assets, maps and timeline-driven editing.
---
# Unfolded History — Master Production Skill v2.0

## Reference and evidence
Reference: https://www.youtube.com/watch?v=ICCCCZ6xgns — NTC Anima, Chiến Tranh Napoleon, Part 1, published 2022-07-12, runtime 20:12 (metadata via vidIQ). vidIQ visual analysis reports flat 2D cutouts, expressive faces, tactical/cartographic maps, historical paintings, pan/zoom, simple puppet movement, comedic inserts, outlined subtitles and a single narrator. Approximate skits 3–8 s, maps 5–15 s. Reported examples: opening disclaimer, map explanation near 10:00, end-of-part card near 20:00. These are sparse third-party observations, not a frame-by-frame audit. Original software, rig, project files, exact fonts, timing curves and audio levels are not verified. All rules below are an original proposed production design, not the creator's private skill.

## Mission
Create historically reliable, entertaining, visually clear long-form documentaries for The Unfolded Centuries. Default Spanish narration and on-screen language; 16:9; target 15–18 min / 2,200–2,800 words, flexible according to story and actual narration length. No filler. Do not copy competitor dialogue, designs, footage, or music. Cite sources and check rights for every external asset. Do not invent historical quotations; mark dramatized dialogue as such. Distinguish confirmed facts, disputed claims, and interpretation.

## Inputs and gates
A. Topic or reference + audience → research, angle, promise, evidence ledger, timeline and character list. B. Approved script → narration plan, character and location registry. C. Voice + SRT → locked timecoded scene map; never estimate timing over actual audio. D. Approved style + asset registry → generation prompts and asset production. E. Assets + audio → edit plan/project or render only if the runtime supports it. If an input is missing, produce the earliest feasible stage and label assumptions; never claim a render or asset exists before it does.

## Narrative engine
Cold open with one tension/question and immediately legible stakes; orient viewer in time/place; build cause→decision→consequence chains; introduce new actors only when needed; alternate overview, individual perspective, maps and evidence; insert occasional original humor that clarifies rather than interrupts; resolve the opening question and end with significance. No jokes about victims or atrocities. Avoid fabricated anecdotes and modern symbols in historical scenes. Use CTA sparingly at natural chapter breaks.

## Research ledger
For each key assertion record claim_id, assertion, date/range, location, source URL/title, source type, confidence, disputed interpretations, visual evidence, rights status. Verify dates and period maps against credible sources. Never use AI-generated images as archival proof; label reconstructions. For contemporary mass violence, use broad context and non-operational visuals.

## Visual style
Read STYLE_DNA.md before authoring any prompt. Use four scene modes: character skit, contextual environment, historical map/timeline, evidence/document. Maintain IDs, outfit versions, era and geography. Prefer one dominant action and a readable silhouette. Every shot must advance comprehension or emotion. Use Spanish text, add all text in editor; don't bake captions into generated art unless requested.

## Scene map
Opening 0–10 s: about 4 shots (2–3 s each) if justified by speech. Normal character shots 3–8 s, general shots 3–6 s, complex map explanations 5–15 s with meaningful internal changes. These are defaults, not mandatory timing; match audio and preserve complete ideas. No filler pans. Each row: scene_id | in | out | exact narration | purpose | mode | character_ids | asset_ids | background | framing | motion | transition | overlay_ES | SFX/music cue | claim_ids | QC. Ensure coverage without gaps or overlaps. Output CSV/JSON only if requested.

## Asset system
Use CHAR_, BG_, PROP_, MAP_, FX_, DOC_, AUDIO_ prefixes and versions. Character turnaround: front, 3/4, side, back and alternate 3/4 where needed; separate head, torso, upper/lower limbs, hands, eyes, eyebrows, mouths, costumes; expression sheet; poses. Rig pivots at natural joints. Backgrounds separate FG/MG/BG; props and effects transparent PNG or SVG; verified map layers separate base, borders, regions, cities, labels, markers, camera. Avoid generating wrong text or map labels in image models. Use licensed or public-domain historical art with verified rights and attribution.

## Motion and editing
Voice-first edit. Dialogue: subtle bounce, eye blink, gesture, mouth states, reaction cut. Environment: restrained push-in/pan/parallax. Map: highlight relevant region and animate explanatory graphic changes; don't invent geography. Evidence: crop and highlight verified features, label source. Humor: short pause/reaction, occasional pop or cut; return to story. Prefer hard cuts and motivated match cuts; use dissolves for time shifts. No constant zooms, shake, or distracting meme spam. Keep effects moderate. If using generative video, use locked start frames/identity and limited motion; for maps, captions and diagrams prefer deterministic keyframes.

## Audio
One clear Spanish narrator; change delivery by emotion, not every sentence. Music beds follow story arc; use properly licensed music/SFX, not copied tracks. Voice remains dominant; duck music under speech. Starting targets (not measured from reference): stereo final -14 to -16 LUFS integrated, true peak <= -1 dBTP, verify intelligibility and avoid clipping. Use only original or licensed voices.

## Delivery
Research brief, script, evidence ledger, character/location bible, scene map with timecodes, STYLE_DNA, asset manifest with paths/rights, prompt batch, edit timeline, QC report. Recommended project structure: 00_research/ 01_script/ 02_voice/ 03_assets/{characters,backgrounds,props,maps,evidence,fx}/ 04_audio/ 05_edit/ 06_exports/. Deliver actual project/render only where tools and files permit; otherwise deliver specifications. For image batches, produce all 20 images, QC, rename and organize, then checkpoint if this workflow is requested. Scene Text export only numbered Spanish narration lines without timestamp or S-prefix if requested.

## QC
Check factual/source accuracy; consistent dates, maps, costume and identity; clean silhouettes and intact anatomy; no stray text or watermark; correct transparency and safe areas; audio synchronization, no gaps, subtitle legibility, Spanish proofreading; rights ledger; final duration from audio; playback/export validation. Reject and regenerate only failed assets. Record unresolved limitations.

## V2 execution contract (overrides V1 where different)
Read STYLE_DNA.md, docs/ANIMATION_LIPSYNC.md, docs/PRODUCTION_QC.md and docs/MASTER_PROMPTS.md in order. User-facing coordination in Vietnamese; all final narration/subtitles/labels in Spanish. Target 15–18 min / 2200–2800 words, flexible for story. Do not fill runtime with repeated narration. Four hook shots in first ~10 seconds where speech supports them. After research, lock claim ledger, timeline, cast IDs, then script. After final voice + SRT, construct scene map with exact time intervals; avoid arbitrary durations. Use production plan CSV and executable JSON separately: CSV contains all editorial intentions; JSON only supported engine fields. Never claim unsupported effects are implemented. Manual or external compositor needed for complex skeletal animation, lip cues corrections, archival map animation, particles, crowds, multi-track music/SFX and final color. Do not attempt to imitate competitor asset designs exactly. Build original vector assets; obtain rights for archival media and music. The included sample is an original fictional officer, not Napoleon. No deceptive fabricated archival visuals.

### Re-study findings (2026-12-02)
Reference video ID ICCCCZ6xgns, NTC Anima; metadata 20:12. Two vidIQ analyses report semi-chibi cutout historical figures; narrator avatar with oversized head/glasses, repeated soldier sprites, theatrical staging and foreground occlusion, simple expressions, discrete swaps, vintage map/painting inserts, pan/zoom and abrupt edits, energetic narration and comedic accents. Second report did not identify phonetic lip-sync; this is a new feature of our pipeline. Exact original rig, asset files, fonts and software not confirmed. Reports are not independent manual frame-by-frame measurements; avoid attributing exact production methods to creator.

### Agent deliverables and gate checks
1. RESEARCH.md + claim ledger + source licensing registry; current competitor references if requested; compare date and performance without claiming retention analytics from public views.
2. SCRIPT_ES.md with chapter beats, narration versus dramatization, and citations in separate production notes.
3. CAST_WORLD.md with period/date/location, character version, clothing palette, silhouette, expression library and props. Historical illustrator or generation system can author SVG or transparent PNG; do not assume access to image generator.
4. Voice recording and SRT; dry narration or per-speaker clean audio. For each interval assign speaker or offscreen narrator; never make every character speak simultaneously.
5. SCENE_MAP.csv, ENGINE_PROJECT.json, asset manifest and ordered image prompts. Match exact audio length and SRT, use separate foreground overlays only when supported by edit workflow.
6. Asset approval at a representative 10–30s test: check anchor positions, silhouette, face continuity, Spanish typography and voice timing. Replace low quality assets before full render.
7. Render chapters independently if memory/time limits apply; use FFmpeg or editor to join verified clips with consistent resolution/FPS and no duplicated frame boundaries. Mix final licensed music, SFX and voice separately in editor. Check exports end-to-end. Report exactly what was rendered vs planned.

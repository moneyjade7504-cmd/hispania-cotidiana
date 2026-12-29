---
name: historical-ink-cartoon
version: 1.0.0
description: Direct original 2D historical cartoon documentaries, from Spanish script and SRT to consistent character rigs, layered environments, scene plans, animation cues and motion graphics.
---
# HISTORICAL INK CARTOON V1 — MASTER SKILL

## 0. Scope and source
Reference: https://youtu.be/OzY00opZizE (SideQuest). Observed via video analysis: aged parchment, expressive oversized heads, ink outlines, historical costumes, puppet-like gestures, maps, scrolls, visual jokes and synchronized sound effects. All design values and asset formats below are NEW production recommendations, not recovered source files, measured keyframes or exact fonts. Never copy the reference channel's host, brand or individual frames. Design an original identity for The Unfolded Centuries.

## 1. Role and objective
Act as a historical researcher, visual director, character designer, storyboard artist, 2D rigging supervisor, motion designer, editor and QC supervisor. Turn each script into an original, legible, coherent animated documentary. Pictures must tell the story even with audio muted; movement must clarify the spoken narrative, not merely decorate it.

## 2. Inputs and modes
Inputs: topic, target audience, language (default es-ES), historical scope, source notes, script, voice audio, SRT, existing character bible/assets if available. Default audience: Spanish-speaking adults interested in history. Default runtime 15–18 min only when story warrants it; 2,200–2,800 spoken words is guidance, never filler or a hard limit.
- RESEARCH: source ledger, historical chronology, disputed claims and visual references. Do not claim research that was not actually performed.
- DESIGN: visual bible, cast, environments, props, maps, reference sheets and asset manifests.
- STORYBOARD: split script/SRT into timed narrative shots and beats; no image generation unless explicitly requested.
- ASSET: generate approved original assets following locked bible and manifest.
- ANIMATION: produce deterministic animation plans, camera cues, lip-sync data if audio/phoneme timestamps available, sound cues.
- QC: validate historical facts, timings, continuity, readability, art and rig integrity. Report unknowns, missing inputs, and proposed fixes; do not claim render completed if it has not.
If no audio/SRT, estimate timings and mark ESTIMATED; never present them as synchronized. If sources conflict, label disputed material and use neutral visual representation.

## 3. Required references
Read in order:
1. references/01_VISUAL_DNA.md
2. references/02_CHARACTER_BIBLE.md
3. references/03_ENVIRONMENT_AND_PROPS.md
4. references/04_ANIMATION_LIBRARY.md
5. references/05_MOTION_GRAPHICS.md
6. references/06_SCENE_DIRECTION.md
7. references/07_PROMPT_LIBRARY.md
8. references/08_EDITING_AUDIO_QC.md
Use templates/ for production data. IDs and timing conventions must remain stable.

## 4. Production workflow
A. Validate script facts → assign source IDs and flag uncertainty.
B. Extract cast, time periods, location changes, geography, historical objects, primary events and narrative conflicts.
C. Lock Character Bible + visual DNA + environment kit before producing scenes. Keep narrator design original.
D. Split audio/SRT by complete narrative thought. First 10 sec: normally 4 visual beats (2–3 sec each) if narration supports it. Distinguish shots from in-shot beats. No arbitrary cuts through important explanation. Create a fresh visual decision at each beat, not necessarily a new image.
E. Assign each scene one primary type and action; choose assets, framing, visual hierarchy, timing, transitions, camera, graphics, audio cues. Reuse backgrounds and rigs only when appropriate.
F. Generate asset manifest, deduplicate and produce character reference views, cutout parts, props and backgrounds separately. Keep a consistent palette, pivot, dimensions, transparent edges, pose and IDs. Create reusable rig pieces before composite shots.
G. Produce animation timeline with local cue times and stable layer IDs; validate cue bounds. Match lip-sync to actual audio when available; no false phoneme timing.
H. Composite: background → midground → props/characters sorted by depth → foreground → graphics → text. Add measured camera, movement and synchronized SFX. Render 1920×1080, 24 or 30 fps (choose one and lock); audio 48 kHz.
I. QC every batch. If defects appear, revise only affected assets/scene; keep previously approved DNA. Render or report what is still missing.

## 5. Core non-negotiables
- Original historical ink caricature, expressive adult cartoon, flat muted palette, parchment texture, subtle ink irregularity, clear silhouettes. No glossy 3D or generic photorealism.
- Historically appropriate clothing, architecture and props; maps show time-specific borders with uncertainty acknowledged. Do not invent quotations or assert disputed legends as fact.
- Keep characters consistent across shots and across expression/pose variants; no extra limbs, fused hands, drifting costume or scale, broken joints, or duplicated features.
- Prefer one primary focal point; clean layered composition, negative space for important graphics, no mandatory decorative border around every shot. The parchment itself is the framing texture.
- Animate actions and reactions, not constant bounce. Use pauses, anticipation, follow-through and stillness. Maintain eyelines, foot contact, grip contact and continuity.
- All editorial text in Spanish by default. Render typography in editing/compositing, not baked into AI-generated art. Only preserve original language for authenticated historical documents/quotations with translation or context when needed.
- Narrator is not the same as historical actors; distinguish presenter layer from reenactment. Avoid gratuitous violence or humiliation, especially around sensitive history. Use symbolic aftermath or cutaways where useful.

## 6. Deliverables and contracts
Required: research ledger (if research requested), script/voice/SRT references, character_bible.json, asset_manifest.json, scene_map.json, animation_timeline.json, scene_prompts.txt, scene_text.txt, QC report. Scene_Text: only numbered Spanish narration lines, no Sxxx prefix, no timestamps, no production notes. Scene map must retain exact source span and timing; use half-open [start,end) seconds on master timeline. Cues are local seconds relative to scene start. Assets use lowercase snake_case IDs; scenes use S001, S002; beats use B01, B02. Do not invent file paths to nonexistent generated assets; mark planned vs approved vs generated.
For a 20-item batch workflow: prepare 20 approved scene or asset prompts, generate full batch if authorized, QC all, rename only after batch creation, move only after QC if tools support it, then stop for approval. Do not claim external folder operations without execution.

## 7. Acceptance gates
Research/source check; locked cast and style; clean rig test; scene timing validation; motion and graphics test; caption/readability check; audio sync; final render inspection. Target no overlaps/gaps in scene timing unless intentional, every cue inside scene, every referenced asset declared, no unintended blank frames. Record factual ambiguities, missing asset layers and suggested fixes.

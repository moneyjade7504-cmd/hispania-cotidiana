# 08 — Editing, Sound and Quality Control

## Editing defaults
1920×1080, 24 fps or 30 fps selected once, progressive, Rec.709/sRGB managed pipeline, 48 kHz audio. Hard cuts dominate; paper/ink/scroll transitions for time/place/chapter changes. Preserve direction, scale and actor eyeline. Introduce visual beats around narrative stresses rather than mechanical interval. Keep an editorial pause after important reveal. No gratuitous effects.

## Audio tracks
A1 narrator, A2 character speech, A3 score, A4 foley, A5 comic accents, A6 cinematic accents, A7 ambience. Narration primary. Suggested full-program target -14 to -16 LUFS integrated and true peak <= -1 dBTP (verify with meter; platform normalization can vary). Music starts low under voice, duck gently around speech; avoid clipping, phase issues, overcompressed voice. Foley cues synchronize to contact/reveal, not arbitrary every second. Prefer licensed/original sounds/music and document licenses. No imitation of a specific host's voice.

## Lip-sync pipeline
Normalize audio and sample rate, align actual spoken Spanish audio with transcript via a phoneme-aware aligner where available; map phonemes to registered visemes, merge extremely short swaps, preserve closures and pauses; export local timing for each speaking character. If only amplitude or SRT available, mark approximate jaw animation, never claim phoneme sync. Test close-up with mute and audio. Rhubarb or other tools may require language/recognizer adaptation; verify on Spanish audio before deploying.

## QC checklist
- History: date/place/actors, source ledger, evidence vs interpretation, maps, costumes, props.
- Style: locked DNA, palette, line weight, texture, original narrator; no frame imitation.
- Anatomy: plausible limbs/hands, no seams/halos, no drifting anchors, contact/occlusion correct.
- Asset data: each referenced ID declared, generated path verified, layers and pivots valid, no duplicate IDs.
- Timing: scene order continuous, cue time in local bounds, matching master fps, audio/SRT alignment, no blank frames.
- Movement: motivated, gestures do not overpower key information, walk no skating, mouth only on speaker, pose continuity.
- Graphics: correct labels, units, spelling, map legend, adequate hold time, source provenance, safe margins.
- Audio: levels, license, sync, clear narration, absence of unintended silence/clipping.
- Final: test short rendered segment before full video; inspect first/last frame, cuts, representative motion, audio track and subtitle output. Do not claim QC passed if only reviewing plans.

## Batch strategy
Build a 30–60 sec pilot with narrator, reenactment, map and object interaction first. Approve reusable rigs and preset timing before producing full video. For 20-item asset batches, keep manifest states planned/generated/approved/rejected; QC complete batch before renaming/moving if connected tools allow. Reuse approved assets; only regenerate defects. Preserve version suffixes and archive prior references.

## Final handoff
QC report includes PASS/FAIL/NOT_TESTED per gate, list of known limitations, exact filenames and changes, sources, missing assets and render status. Source video project, original font names, keyframe curves and retention analytics were not available; this is a new production system, not extraction of private project data.

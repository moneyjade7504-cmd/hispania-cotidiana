# Stage gates and deliverables
| Gate | Action | Output | Acceptance |
|---|---|---|---|
| G0 | intake | brief.md | topic, locale, duration, mode, tool capabilities |
| G1 | research | competitor_report.csv, research_bible.md, fact_ledger.csv | source-backed angle, caveats |
| G2 | story | outline.md, script_es.txt | narrative approved, claims mapped to sources |
| G3 | audio | voice.wav, subtitles.srt OR provisional timings | actual duration verified if files exist |
| G4 | preproduction | character_bible.md, map_bible.md, style lock, asset_manifest.csv | identity, era, rights, data locked |
| G5 | scene plan | scene_map.csv, Scene_Map_DNA_Prompt.md, Scene_Text.txt, Agent.md | contiguous timeline, every scene has visual/motion/audio plan |
| G6 | asset batch | batch manifest, assets, QC notes | 20 per batch if possible; generate all, then QC/rename/move, pause for review |
| G7 | animation | scene comps or render clips + edit timeline | no morphing; maps accurate; cue sync |
| G8 | edit | master timeline, sound cue sheet, caption track | voice intelligible; no missing clips |
| G9 | QC/delivery | qc_report.md, final export if supported, SEO pack | historical, visual, audio and license checks |

## Three-file image workflow
For text-only production request deliver three documents: (1) Agent.md = concise batch execution instructions; (2) Scene_Map_DNA_Prompt.md = locked global DNA plus per-scene time, speech, asset IDs, image and motion prompts, camera, SFX; (3) Scene_Text.txt = numbered audience-language lines, no headings/timestamps/S-prefix. Additional machine-readable CSV/JSON may accompany them when requested. Do not generate images unless asked.

## Scene segmentation
Use SRT timestamps; merge adjacent subtitle cues into meaningful shots and split long cues on natural visual beats. Preserve spoken wording, avoid invented lines. With voice and SRT, verify final endpoint, no gaps/overlaps; if only script, explicitly provisional. Hook four shots in first 10 sec when duration allows. Avoid mechanical cuts every sentence: map reveals and dialogue can span multiple cues. Label any purposeful silence.

## Asset handling
Use IDs CHR_, ENV_, MAP_, PROP_, FX_, ARC_, AUD_. Source and rights fields required for downloaded assets; generated assets mark tool and date. Scene IDs S001 etc. Batch filenames `001.png`, etc. inside episode-specific folder, map filename to IDs; never overwrite library without explicit permission. Bulk rename only after the full batch exists and QC succeeds; unresolved errors remain flagged. Collection moves only if capability exists.

## Human/agent gates
If user wants only research, stop at G1. If user gives script and SRT, start at G3/G4 rather than rewriting. For image generation, pause between batches. For other stages follow requested scope and avoid unnecessary approval questions. Render only when actual editing tools and assets are present.

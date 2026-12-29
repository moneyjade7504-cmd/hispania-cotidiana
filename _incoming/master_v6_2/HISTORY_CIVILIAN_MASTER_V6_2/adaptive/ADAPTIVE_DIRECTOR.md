# V6.1 — Adaptive Scene Director + Asset Growth

## Entry point on every new project
Read the locked STYLE_DNA.md, DIRECTION_DNA.md and V6_WORLD_SYSTEM.md first. Preserve V6 assets and the 8-view working-motion reference clip. Use this document as the newest production-planning override. Do not change style or identity automatically.

### Input and timing
- Required: script TXT, voice (WAV/MP3 etc.), historical era and region; SRT is strongly recommended. If voice and script are provided without SRT, run ASR or forced alignment using an available tool, review the transcript, then use the SRT. Offline director.py can produce a rough word-weighted plan without SRT but marks it PROVISIONAL. Never treat estimated timing as final. Voice duration measured via ffprobe; audio is not modified.
- Read entire script for chronology, locations, speakers, main characters, verbs, emotional arc and historically appropriate objects. The offline lexical planner is a starting point, not semantic comprehension. Agent must correct role/location/action suggestions, verify history and lock recurring character identities before artwork.
- Four distinct beats in first ten seconds when long enough; normally 3–6 seconds thereafter. A short tail may be less than 3 seconds. Preserve subtitle text; cue-level split approximates word position; confirm against voice. For long uninterrupted ideas, cut to related action/detail/reaction, not unrelated locations. Never change the historical context solely to avoid repetition.

### Shot diversity and continuity policy
Every shot has a new composition or activity; no identical background plate reused for consecutive shots unless intentionally using a different framing, foreground and action. Avoid two consecutive identical camera types. Prefer full-body for actions, alternate wide/detail/medium/rear/over-shoulder/three-quarter as context allows. A new camera ID is not proof of a distinct image: inspect the actual frames. During dialogue preserve eyeline, screen direction and 180-degree axis unless motivated cut. Keep characters visible for actions; no gratuitous cuts every second. Stillness can be appropriate briefly; sustained shot needs an evolving visual beat.
- Main and recurring support roles maintain same ID, face, hair, clothing continuity, height and props. Do not change identity randomly. Select new extras by role/age/silhouette and low recent usage; vary gait, route, expression, speed and action. In crowds, different phases, destinations and depth lanes; do not spawn identical clones or move all in sync. Keep repeated extras only when continuity requires.
- Choose era/region-appropriate palette, light and material, not one sepia filter. Layer background, midground, character, moving props and foreground; include motion that has a narrative reason. Use 8-view assets without mirroring asymmetric clothes; per-view rigs needed for genuine locomotion.

### Asset growth (human/agent supervised)
1. Check catalog by project region, era, role, action, palette, angle. New gap -> draft request with unique ID, historical reference, expected style and rig/contact details. A missing asset is never silently substituted by an unrelated Roman item.
2. Agent expands missing character (main/support/background), hair, clothing, face/expression, pose/motion, vehicle, prop, environment and camera preset briefs as needed. Include all eight directions for recurring characters. Mark `DESIGN_REQUEST_NOT_RENDERED` until actually generated.
3. Create images only when requested and tools available; separate layers, anchors and occlusion; preview full body and all relevant directions. Test foot plant, grip, collision, fabric, facial emotion and vehicle wheels. Human/agent review; reject historical mismatch and style drift.
4. Store only approved assets in reusable library with version, reference, era, region, checks, paths and motion capabilities; never count a brief as completed artwork. Save a project history of planned/approved IDs and shots to prefer less-used extras in later projects. User may reuse named cast when a series requires continuity. History is a local file, not cloud memory or autonomous training.
5. Batch of 20 scenes; deliver scene map, numbered scene text, asset manifest, motion plan and QC. Render only when assets/tools are ready; review actual video (not just metadata). No long static scene; verify no camera-only fake motion. Update registry from reviewed assets only, version the package, never overwrite locked style without user approval.

## Offline executable
From package root (Python 3, ffprobe on PATH):
```
python adaptive/director.py --script examples/adaptive/script_es.txt --voice examples/adaptive/voice.wav --srt examples/adaptive/voice.srt --era "Roma antigua" --region "Mediterráneo" --project demo01 --output output/demo01 --history output/project_history.json --commit-plan
```
Use a unique project ID. `--main-id C01` locks a recurring actor where appropriate; omit for anthology. `--commit-plan` explicitly saves planning usage, not asset approval. Keep history file across projects, remove this flag for dry run. New scene variant identifiers are art requests, not generated backgrounds. Without SRT, drop `--srt` and review provisional plan; without voice but with SRT, last cue gives duration. Actual asset creation, ASR, semantic interpretation, new rig training, visual QC and final rendering require a separate agent/tool or manual work. No self-modifying engine or automatic background process. No API keys needed for planner.

Outputs: scene_map.json, SCENE_MAP.tsv, SCENE_TEXT.txt, asset_growth_queue.json, QC_REPORT.json. JSON has detailed suggested roles, actors, palettes, directions, effects and production status; TSV is readable. Review all `CONTEXT_REVIEW_REQUIRED`. Structural QC checks coverage, max duration, adjacent camera/variant/extra repetition and subtitle conservation. Visual QC remains NOT_TESTED until rendering. Example uses synthetic Spanish voice and is only a planner test.

### Register reviewed assets
Use `python adaptive/registry.py --queue output/demo01/asset_growth_queue.json --request-id ID --asset path/to/approved.png --registry output/approved_registry.json --reviewer NAME --qc-note "Verified style, historical fit, layers and limitations" --approve`. Repeat `--asset` for layers. This appends a version and file checksums; it does not validate art, auto-select registered assets or promote unreviewed requests. Agent consults registry before generation; no automatic engine code modification.

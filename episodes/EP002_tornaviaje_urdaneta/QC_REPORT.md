# QC report — EP002 El tornaviaje (piloto / capítulo 1)

Project: ep002_tornaviaje_urdaneta_pilot · Version: plan v1 · Date: 2026-12-03
Skill: Historical Ink Cartoon V1.0 (kit copied to `D:\claude\historical-ink-cartoon-v1`)
Mode reached: DESIGN + STORYBOARD + ANIMATION PLAN. **No images, audio or renders exist.**

| Gate | PASS / FAIL / NOT_TESTED | Evidence / fix |
|---|---|---|
| Historical sources | PARTIAL | `research_ledger.csv`: 11 claims, 7 sources. Only web-search summaries were read, not full texts. F05 (year 1559 of the royal order) and F08 (≈3 months to the Philippines) are UNVERIFIED → check SRC01/SRC04 before recording voice. Disputed detail F07 (day 19/20/21, 4 or 5 ships) is avoided in the narration. |
| Visual DNA | PASS (on paper) | Palette, STYLE_LOCK and NEGATIVE_LOCK carried into every prompt; original narrator (no top hat, no reference host). |
| Character rigs and contact | NOT_TESTED | Rig hierarchy and pivots defined in `character_bible.json`; rig test (neutral, 90° elbow, walk contact, expression, 5 s speech) still needed after batch 2. |
| Scene timing and assets | PASS (automated) | `build_production.py` validator: 27 scenes contiguous 0–125.25 s, all on 24 fps frames, 178 cues inside scene bounds, no same-property overlaps, every layer asset declared, 4 shots in first 10 s. Timings ESTIMATED. |
| Graphics and Spanish text | PASS (on paper) | All labels are separate text layers; accents checked by eye. Re-check hold times against real audio (S014 shortest label hold 1.3 s). |
| Lip sync and audio | NOT_TESTED | No voice yet → `PENDING_AUDIO` on narrator speech cues; SFX list is planned, unlicensed. |
| Render inspection | NOT_TESTED | Nothing rendered. |

Known limitations:
- Urdaneta, Legazpi and the merchant are INTERPRETIVE reconstructions (no authenticated likeness).
- Map routes are illustrative; the Pacific base map needs a supplied coastline reference.
- S025 (planning scene in the cabin with Legazpi) is interpretive staging.
- Arellano / San Lucas priority dispute (F11) is left for chapter 2.
- 20 manifest assets (back/profile views, face/hand packs, wipes) are planned for the full episode and not used in the pilot.

Next action: verify F05/F08 → record Spanish VO (or send audio) → re-time scene_map from real audio/SRT → generate batch 1 (model sheets, ~6 images) on approval.

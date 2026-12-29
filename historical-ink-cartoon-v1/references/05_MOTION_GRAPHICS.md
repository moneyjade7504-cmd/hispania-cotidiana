# 05 — Motion Graphics System

Create editable graphics from shapes, text and layers; use ink/paper textures, clean contrast, no flashy modern UI unless intentionally comedic. Each graphic answers one question and remains readable for long enough. No generated text baked into image.

| Preset ID | Graphic | Timing and behavior |
|---|---|---|
| title_scroll | Chapter ribbon | unfurl 0.55–0.85 s, text fade 0.2 s, hold ≥2 s |
| nameplate | Actor lower third | ink slide 0.3 s, name + role/date; hold 2.5–4 s |
| date_stamp | Year/date | scale 1.15→1.00 in 0.3 s, ink stamp SFX optional |
| timeline_reveal | chronology | baseline draw 0.5 s, one milestone every 0.6–1.2 s; highlight current |
| map_reveal | regional map | fade base 0.4 s, territory fills separately; hold |
| territory_change | boundary update | crossfade period-correct layers 0.6–1.2 s, year changes with layer |
| route_draw | route/path | trim path 0.8–2.0 s, arrows/pins appear sequentially |
| map_pin | location | scale 0.85→1.05→1.0 in 0.3 s; label offset avoids collision |
| map_zoom | region detail | animate geographic camera 0.8–1.3 s; retain context/inset |
| family_tree | relationships | parent nodes then connectors then children, 0.4–0.7 s per beat |
| hierarchy | power diagram | nodes/links reveal top down; label relationship type |
| flowchart | causes/effects | boxes 0.35 s, connectors 0.4 s, emphasis one node |
| compare_cards | two cases | reveal sequentially, same scale/units, no false equivalence |
| bar_compare | quantitative | baseline then bars 0.5–0.9 s; true data, clear units, scale starts at zero when appropriate |
| scorecard_editorial | qualitative comparison | explicit criteria; ordinal verbal labels, not invented precise statistics |
| document_reveal | historical record | paper slide 0.4 s; highlight actual passage; source tag |
| quote_card | historical quotation | exact authenticated quote and attribution; translation label if needed |
| object_highlight | historical object | ink outline/halo 0.4 s then hold; no obstruction |
| question_pop | question | small anticipation, scale 0.8→1.05→1.0 over 0.3–0.5 s |
| ink_cross | rejected claim | brush stroke 0.25–0.4 s; reserve for explicit narrative negation |
| coin_stack | financial explanation | reveal stacks one by one; distinguish illustration from exact values |
| counter | sourced count | 0.6–1.2 s count-up; do not fabricate precision |
| paper_wipe | chapter change | 0.4–0.7 s; use sparingly |
| ink_wipe | editorial transition | 0.3–0.6 s; use sparingly |
| focus_mask | direct attention | dim non-target region mildly; keep important context visible |

## Historical map rules
Use verified geographical reference for specific year/period; uncertain boundaries use dashed or shaded lines. Distinguish current borders (if necessary for orientation) from historical borders. Label historical names and language in Spanish as appropriate; add legend if colors encode entities. Routes illustrative if precise route unknown. Do not invent territorial changes, troop counts or military movements. Use patterns + labels, not color alone. Keep labels and legend inside safe area. No false animated geography.

## Typography and time
One title + 0–3 concise labels usually enough. Hold at least 2–3 seconds for short labels, more for complex maps or relationships. For narration, match labels to spoken facts, no verbatim paragraph on screen. Use open captions as separate overlay only if wanted. Text must be checked for Spanish accents and spelling.

## Graphic composition example
00.00 map base visible; 00.40 region fills; 01.00 location pin; 01.40 route animates; 02.60 date stamp; 03.00–05.00 hold. Use local scene time and cite factual source in production metadata. Add a subtle paper sound only if meaningful.

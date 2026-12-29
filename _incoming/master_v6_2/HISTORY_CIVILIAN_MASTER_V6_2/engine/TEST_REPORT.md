# V5 test report
- Compiled Python renderer and generated four full-body model sheets (64 records).
- Crowd planner produced 9 of 9 requested actors with three fixed lanes; this is a lane layout check, not a dynamic collision test.
- DEMO_CROWD: 6 seconds, 180 frames, 1280x720, 30 fps. DEMO_INTERACTION: 5 seconds, 150 frames, same resolution and fps. Silent video.
- Inspected preview frames, not frame-by-frame QA of every possible action. Rendered motions use procedural artwork rather than production AI rigs. Both demos use plaza plate. Some background/foreground overlap may remain; actual scene-specific collision and hand ownership still require development.
- Camera variants are design specifications except current 2D zoom; props simple attached geometry; no complete rig front/rear/3/4; run is fast gait, not anatomically validated; no real object exchange, horse gait, or dynamic crowd avoidance yet.

# HISTORY CIVILIAN MASTER V6 — World & character expansion

V6 is an incremental upgrade of V5.1. All approved reference images and 32 directional sprites are preserved. The approved AI model sheet is the art target, not the procedural rig. This file overrides older counts and engine capabilities. Keep civilian character style: angular small head, narrow body, readable limbs, clean dark-brown contours, muted period clothing, full-bleed historically plausible environment. Do not reuse identical identities, hairstyles, costumes or street plates across unrelated videos. No soldiers by default; no decorative video border, source logo or watermark.

## Actual deliverables and status
- 160 parameterized profile rigs (64 preserved IDs + 96 new). Suggested tiers: 40 main, 40 support, 80 background; tiers are casting tags, not different rig technologies. Keep each named identity consistent in a story. Main cast receives art turnaround and rig review; support cast gets distinct silhouettes; background cast gets unique colors, gait phase and activity. The generator is a prototype: select and historically validate costume, occupation, age and prop combinations before production.
- 20 hair/headwear styles, 14 costume treatments, 14 profile facial expressions, 5 gait profiles, 33 coded motion presets (11 locomotion variants + 22 gesture/pose loops). This is NOT 33 physically complete actions: running/skipping are variations of walking gait without full aerial phase; bow, rest, prayer and lift are arm-pose prototypes; no verified bilateral grasp or sitting IK. Expressions are stylized profile drawings, not lip sync or multi-view face rig.
- 23 nonempty prop variants rendered by the figure function (hand/shoulder attachment prototype), 5 cart bodies (cargo, produce, covered, timber, pottery; rotating wheels); no harness or animal locomotion. Some props are drawn in hand and may intersect fingers: approve grip per shot.
- 16 curated palette sets; applied to model color configs and usable in art prompts; no global scene recolor is implied.
- 64 environment briefs, 32 vehicle briefs, 80 prop design briefs, 48 advanced motion design briefs; these are design specs, not generated artwork or executable motions. The demo uses the inherited plaza background. Era-specific vehicles and artifacts must be validated (especially wheelbarrow, bicycle, motor vehicles). 
- Existing 4 × 8 full-body image sprites can be composited by direction via render.py actors with sprite_model, vx/vy, height, optional angle. Static poses only, no eight-direction skeletal locomotion. Select the nearest authored view; do not mirror asymmetric costume/accessories. The default procedural profile engine still flips horizontal when moving left, so reject mirrored asymmetrical production asset shots.

## Casting and emotions
Create a story-specific cast ledger: identity ID, name, social role, age, silhouette, face/hair, costume material, props, primary emotion, shot purpose, continuity. Limit repeated extras in neighboring scenes. Select main/support/background deliberately; casting tier is not rigid (promote any ID as needed). Avoid using children as scaled adult artwork; validate age-specific anatomy. Use `library/palettes.json` and choose palette by light, season, social context and location, never by identity stereotyping. Record emotion trajectory (neutral → anticipation → reaction → recovery) and use expression only when supported by voice. Use gestures and timing with expression, no frozen smile in distress.

## Motion and interaction
Select from `library/motion_presets.json`; explicit actor speed overrides multiplier. Gait period adjusts per character; foot planting is a constant-speed approximation. Review actual stepping at speed, limb length, contact and crop. For unsupported actions use advanced_motion_design.json as specification, not pretend executable. Action-specific asset plan: anticipation, contact, action, release, settle; record owner, grip socket, transform and handoff frame; preserve object identity, avoid double ownership. Heavy loads need two-hand rig, grounded center of mass, no uncontrolled arm swing. Wheel rotation follows displacement; attach carriage to harness only after rig implementation. Characters must react to each other, look toward the object/person, vary phase and pace. Depth-sort carts and actors by ground Y; author separate lanes, clearance, obstacles and occlusion masks; procedural demo does not implement dynamic avoidance. Use crowd_v6.py for deterministic lane scheduling; it reports dropped requests instead of forcing overlaps.

## Eight-view and production artwork contract
For main and recurring secondary cast, create original approved 8-view full-body sheet at 0/45/90/135/180/225/270/315°. Anchor at feet; keep handedness, costume seams, props and height. Separate head, hair front/back, near/far arm, upper/lower leg, foot, clothing layers, prop, shadows. Record pivot coordinates, occlusion order, neutral pose, contact pose, expression variants and action frames. Do not rotate a flat image to fake perspective. Build per-view walking keyframes and transition poses before declaring 8-way animation ready. Use V5.1 directional module to preview selection only.

## Workflow
1. Script, voice, SRT and historical claim ledger; do not invent timecodes. 2. Scene Map and cast continuity; 4 scenes in first 10s where appropriate, ordinary scenes 3–6s. 3. Select setting, palette, perspective, time of day, props and vehicles. 4. Generate approved background plate and transparent asset layers based on references; only when requested. 5. Assign motions, facing, contact and timing; scene-specific crowd lanes. 6. Render pilot, check every cut, then produce batches of up to 20 scenes. 7. Match voice/SRT, audio and transitions, final render and QA. Production 1920x1080 30 fps; procedural pilot 720p, 1080 option is upscaled. Avoid global sepia, anachronisms, cloned crowd, broken joints, clipping and title/prompt leakage.

## Run commands
Install Pillow and FFmpeg. From package root:
```
python engine/v6_catalog_preview.py
python engine/crowd_v6.py --count 12 --seed 620 --output engine/scene_v6_auto.json
python engine/render.py --scene engine/scene_v6_auto.json --output engine/crowd_test.mp4
python engine/render.py --scene engine/scene_v6.json --output engine/DEMO_V6_FINAL.mp4 --fps 24 --preview engine/DEMO_V6_PREVIEW.jpg
python engine/demo_directions.py
```
See `engine/TEST_REPORT_V6.md` for actual checks. 160 configs are not 160 independently drawn AI models; previews intentionally use procedural rig graphics, not the approved final artwork fidelity. V5.1 older demos are retained for comparison.
V6 includes 24 camera design briefs; only existing zoom/anchor camera implementation is executable.

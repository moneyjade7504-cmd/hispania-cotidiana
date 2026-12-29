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


# 01 — Visual DNA / Art Direction

## Style lock
Historical editorial caricature with hand-inked outlines, warm aged paper, restrained flat shading and compact figures. Mature witty storytelling rather than children's animation. The visual system is inspired by general historical caricature and illustrated manuscripts; not a copy of a specific artist's characters.

## Palette (proposed sRGB)
| Token | HEX | Use |
|---|---|---|
| paper_light | #E8DCC0 | primary parchment |
| paper_shadow | #CBB995 | paper edges, ground |
| ink | #302722 | outlines and body text |
| ink_soft | #6E5140 | secondary outlines |
| burgundy | #853A3B | conflict, fabric |
| gold | #B49A56 | ornaments, status |
| olive | #737653 | commoners, vegetation |
| slate | #667783 | cool contrast, geography |
| skin_light | #DFB98B | example skin tone, not universal |
| accent | #BD4E40 | rare emphasis |
Use varied historically plausible skin tones and clothing. Use high-contrast text on paper. Approximate palette balance 45% paper, 25% dark outlines/earths, 20% costume/local color, 10% accent; adjust per scene.

## Shape and rendering
Characters: about 2.5–3.5 heads tall, head 35–42% total height, torso compact, simple joint-friendly silhouette; vary build/height, no identical heads. Eyes round or oval with simple pupils; noses and facial hair support recognition. Outline 3–6 px equivalent at 1080p medium shot, variable weight (outer contours heavier); adjust by scale. Flat base + one cel shadow (10–20% darker), faint ink hatching on select details. No plastic highlights or noisy deep shadows.
Paper: subtle fine grain, very gentle aged edges, no dirty overlays that obscure maps/text. Paper as compositing layer, not embedded into every transparent character asset. Do not apply independent grain that flickers frame to frame.

## Composition and camera
16:9, 1920×1080 baseline; 5% safe margins, 8% bottom reserve if subtitles. Clear focal hierarchy and 1–3 principal subjects unless crowd scene. Narrator usually left or right third with graphic opposite; reenactments favor broad stage and readable silhouettes. Alternate full-body, medium, close-up, wide, overhead/map. Avoid repeating the same center composition more than 2–3 shots. Avoid hard panel borders unless the specific graphic calls for one.

## Typography and text
Proposed alternatives (not verified original fonts): IM Fell English SC / Cinzel for chapter headings; Alegreya Sans or a similarly legible sans for labels; Special Elite for archival date stamps. Use installed licensed alternatives if unavailable. At 1080p: headlines ~72–100 px, section text 48–64, map labels 36–46, small secondary labels >=30 where feasible. 1–2 lines, correct Spanish accents. Text added as separate editable layer. No decorative blackletter for long reading.

## Mood variants
EXPOSITION: clean pale parchment, soft ink, few props.
DAILY_LIFE: warm browns, textured wood/stone, gentle atmosphere.
INTRIGUE: darker burgundy/olive accents, controlled contrast, no crushed shadows.
CONFLICT: limited warm/cool separation, strong silhouettes; symbolic rather than graphic violence.
COMEDY: simplified backdrop, visible anticipation and one accent.
MAP: pale low-detail base, distinct polity fills + patterns/labels, high contrast route arrows.
ARCHIVAL: neutral parchment, facsimile-inspired documents with clear source status.

## Negative lock
Glossy 3D, anime, photorealism, nursery style, gradients everywhere, generic corporate vector art, modern items in historical scenes, extreme head/body distortion, inconsistent lineweight, warped joints, extra fingers, text artifacts, logos, watermarks, modern flags on historical maps, noisy textures.


---

# 02 — Character Style, Model Sheets and Rig Contract

## Original recurring narrator concept (proposal)
ID narrator_01, fictional adult male Spanish-language historian, mature friendly face, oval/pear head, thick curved eyebrows, prominent rounded nose, small neatly curled mustache, short dark-brown hair with a silver temple, antique olive waistcoat over ivory shirt, burgundy neck scarf, dark trousers and brown shoes; optional small notebook/quill. NO top hat or exact clothing/facial silhouette of reference host. Not a historical person. Front, 3/4 left/right, side and rear reference; lock face and colors. Presenter can be seen outside period scenes; do not insert modern narrator as a historical witness.

## Historical actors
Record name, lifespan/date range, role, location, documented physical traits (if available), uncertain traits, costume references, status/occupation, age at scene, expression set, silhouette. Do not infer actual appearance from a generic AI depiction. If no likeness exists, designate interpretive cartoon reconstruction. Differentiate cast by face shape, posture, hair, clothing, height and accessories rather than caricaturing ethnicity or religion. Reuse crowd archetypes with controlled variation.

## Model sheet required
Neutral T/A pose (arms relaxed), front, 3/4, profile, back; same scale/ground line. Expression sheet: neutral, pleased, concerned, skeptical, startled, angry, sad, exhausted, smug; optional fear/relief. Hand sheet: relaxed, open, point, grip, fist, palm up, hold pen, hold object. Pose sheet: stand, sit, walk contacts, lean, bow, kneel where relevant. Separate sheets for assets; no embedded labels in PNGs. Avoid automatic mirrored accessories or asymmetrical costumes.

## Rig naming and hierarchy
Root → pelvis → torso → neck → head → eyes/brows/mouth/hair/hat. Torso → shoulder_L/R → upper_arm → forearm → hand. Pelvis → thigh → shin → foot. L/R refers to character's own left/right. Use separate front/back/side layers; anchor pivots with normalized (0..1) coordinates relative to each cropped sprite, local coordinate origin top-left, positive x right and y down; rotation degrees clockwise in renderer convention. Joint overlaps ~8–15% segment length; hide seams behind cuffs/overlaps. Export alpha PNG, same source canvas per view or record crop offset. Keep facial sprites registered to identical mouth/eye anchor, never rescale different visemes unpredictably.

## Essential part set per view
head_base, hair_back, hair_front, eyebrows_L/R, eyes_white_L/R, pupil_L/R, eyelids_L/R, nose (optional overlay), mouth_rest, mouth_A, mouth_E, mouth_I, mouth_O, mouth_U, mouth_MBP, mouth_F, mouth_L, mouth_other, beard/mustache overlay, hat/accessories, neck, torso, pelvis, upper_arm_L/R, forearm_L/R, hand_L/R variants, thigh_L/R, shin_L/R, foot_L/R. For side/back, omit hidden features intentionally. Torso behind head; far limbs behind torso; near limbs in front; fingers occlude held object according to grip.

## Expression & mouth rules
Expressions swap eyes/brows/mouth while retaining face geometry. Blink uses closed lid for 2–4 frames (24 fps), with 1–2 frames ease in/out. Approximate Spanish visemes: A open, E/I wide (separate optional), O round, U narrow round, M/B/P closure, F labiodental, L tongue tip, neutral/rest and consonant fallback. Spanish /b/ and /v/ generally share phonology; do not map letter V mechanically to English /v/. Actual phoneme alignment required for precise sync. Record audio offsets; keep mouth closed during silence and on listeners. Do not claim phoneme accuracy from SRT alone.

## Asset QC
No jagged cutout halo, duplicate features, shifted anchors, malformed hands, broken joint transitions, drifting face, unintended flip of asymmetry. Render neutral pose + 90-degree elbow flex + walk contact + expression test + 5 sec speech sample before approving the rig. PNG layered parts are design outputs only when actually generated.


---

# 03 — Scene World, Historical Locations and Props

## Modular stage types
| Kit | Layers and use |
|---|---|
| parchment_stage | paper base, optional ink wash, floor shadow; narrator/exposition |
| medieval_street | sky, distant roofs, buildings, street, foreground signs/carts |
| medieval_court | wall/arches, windows, throne/platform, furniture, actors, banners |
| church_interior | arches, pillars, altar/lectern, candles, foreground architecture |
| domestic_interior | plaster/wood wall, hearth, table, pottery, textiles, actors |
| marketplace | stalls, baskets, goods, crowd rows, foreground items |
| countryside | sky, hills, fields, paths, trees, figures |
| archive_desk | paper stack, quill, inkpot, seals, ledger, hands/objects |
| map_stage | period base map, water, borders, labels, overlays, routes |
| battle_aftermath | terrain, silhouettes, standards, abandoned equipment, smoke if justified |
These are illustrative kits, not one-size-fits-all medieval Europe. Adapt region, century, climate, social class and material culture. No modern signage, electricity, printed objects, weapons or clothing unless historically appropriate.

## Layer depths
z0 paper/background, z10 distant landscape, z20 architecture, z30 furniture/far props, z40 far actor, z50 main actors, z60 near props, z70 foreground occluders, z80 graphics, z90 editorial text, z100 subtitles. Assign stable unique IDs and explicit z per scene. Parallax relative to camera: distant 0.15–0.3, mid 0.4–0.7, actor plane 1.0, foreground 1.1–1.25; tune to avoid visible gaps. Extend artwork outside frame by 8–15% for intended pan/zoom. Maintain ground line and perspective.

## Environment deliverables
Wide establishing plate 16:9 + optional wider overscan; clean plate without people or text; separated foreground/midground/background for parallax; alternate time-of-day only if story needs. Props separately transparent PNG. Maintain visual scale: door height vs character, table height vs hands, chair and foot placement. Avoid floating furniture.

## Prop categories
Political: crowns, seals, decrees, coins, heraldic banners (historically checked).
Daily life: vessels, tools, bread, clothing, carts, beds, candles, keys.
Architecture: doors, stairs, arches, tiles, columns, windows.
Religion: period-appropriate vestments, books, church furnishings; contextual and respectful.
Military: period-appropriate shields, standards, armor; non-graphic educational depiction.
Graphic: scroll, frame, pointer, question mark, stamp, arrow, date tag, chart panels.
Each prop manifest records historical date/region, dimensions, anchor, front/side view, optional held state, source status and reuse rules.

## Object interactions
Grip anchors: hand and prop contact point coincide for all frames. Feet use ground contact; sitting uses seat anchor; door rotates around hinge; scroll unfolds from roll anchor; coins fall to surface with small settle. Build occlusion and depth order changes for passes behind doors/tables. Never use arbitrary animation unrelated to the object.


---

# 04 — Animation and Acting Library

All timings and parameters are proposed defaults, adjustable to voice, shot and character scale. At 24 fps round timestamps to frames; use consistent fps. Use ease-in/out, hold, anticipation (2–4 frames), action and settle (3–5 frames). Choose one primary motion plus at most two subtle secondary motions. No compulsory idle on every actor. Coordinates in scene pixels or normalized canvas; rotation clockwise; anchor explicit. Values below are not measurements from the original video.

| ID | Duration (s) | Action / parameter guidance |
|---|---:|---|
| idle_breathe | 2.5–4 loop | torso scale Y 1.00→1.012→1; head offset 1–3 px; feet fixed |
| blink | 0.16–0.25 | lid open→closed→open; irregular intervals 3–7 s |
| glance | 0.25–0.45 | pupil shifts 6–12% of eye width then hold; head optional |
| head_nod | 0.45–0.75 | head pivot neck; ±4–7°; return/hold |
| head_shake | 0.65–0.95 | small alternating yaw via face swap/rotation; ±5° |
| head_tilt | 0.4–0.7 | 5–9° toward interest, hold |
| eyebrow_raise | 0.25–0.4 | lift 3–7 px, optional asymmetric; hold |
| speak | audio-dependent | actual aligned visemes, silence rest; restrained head gesture on emphasis |
| open_palm | 0.6–1.1 | shoulder lift 20–45°, elbow flex 15–45°, palm-up swap, hold |
| point | 0.45–0.8 | shoulder/elbow toward target; point hand; eye looks at target |
| shrug | 0.6–1.0 | shoulders lift, forearms outward, brows raise, settle |
| fold_arms | 0.6–1.0 | use registered pose or coordinated limbs; avoid intersection |
| think | 0.8–1.4 | hand near chin, glance up, head tilt, hold |
| facepalm | 0.6–1.0 | hand touches forehead, head tilts down; hold |
| surprise | 0.35–0.7 | eyes widen, body rises 5–15 px then settle; no squash distortion |
| recoil | 0.4–0.8 | torso shifts backward, weight over foot, brows lift |
| laugh | 0.8–1.4 | 2–3 gentle shoulder pulses, mouth expression, no constant loop |
| sigh | 0.8–1.4 | torso drops slightly, eyes soften, optional exhale SFX |
| walk_cycle | 0.8–1.2 loop | 2 contacts, passing and up/down poses; match root speed to stride |
| walk_in | 1–2.5 | root translation + stride; stop with planted foot |
| sit_down | 0.8–1.3 | bend hips/knees toward seat anchor; seat occlusion and foot contact |
| stand_up | 0.8–1.3 | shift center forward, straighten knees, settle |
| bow | 0.7–1.2 | hip/torso 15–30°, gaze downward; feet fixed |
| kneel | 1–1.6 | knee reaches ground; optional pose swap; no stretching limbs |
| handover | 0.8–1.5 | two actors align grip anchors, transfer prop parent at contact |
| write_quill | 0.8–1.5 loop | small wrist strokes; pen tip stays on paper; hold before repeat |
| read_scroll | 0.7–1.2 | hold both edges; eyes track scroll; unfold only if appropriate |
| open_door | 0.8–1.5 | door rotates/changes registered view around hinge; character grip tracks handle |
| coin_drop | 0.35–0.65 | y fall, tiny bounce 1–2, settle; sound on contact |
| prop_pickup | 0.6–1.2 | reach, grip, then reparent to hand; maintain world position |
| prop_place | 0.6–1.2 | grip until surface contact; reparent to stage; release |
| crowd_react | 0.6–1.0 | stagger 2–5 frames among few silhouettes; not all identical |
| slide_enter | 0.35–0.7 | graphic/narrator from offscreen to anchor; ease-out |
| fade_exit | 0.25–0.5 | opacity 1→0 only if editorial, not diegetic actor vanishing |

## Acting patterns
EXPOSITION: gaze camera, speak only if on-camera, open palm at explanation, pause on key fact. DEBATE: speaker faces listener, listener reacts once, switch speaker and hold eyeline. REVELATION: anticipation/quiet → reveal → reaction → 0.3–0.7 s settle. EVERYDAY LIFE: grounded hand/object interactions, walk/sit/write loops limited by story. COMEDY: setup → short silence → visual punchline → reaction; avoid repeated sound on every movement. CONFLICT: body tension, silhouette, symbolic cutaways, consequences; no unnecessary gore. Silent reaction actors keep mouth at rest.

## Camera presets
static; push_in 1.00→1.04–1.09 over 3–7 s; pull_out inverse; pan ±3–8% canvas over 3–7 s; parallax with depth factors from environment bible; detail_cut instant at editorial cue. Never crop important face, labels, or hands. Keep camera independent from body movement. Use static during dense labels.

## Cue data contract
Scene local start/end seconds; target layer ID; preset ID; parameters; priority; easing; optional source span. Cues must fit scene duration and cannot conflict on same property unless additive/override explicitly supported. Parent changes preserve world transform. For loop, stop at end or choose last pose; never extend beyond scene. Timing SFX contact frame. If renderer cannot do IK, use pose swaps or explicit joint keys instead of pretending to have IK.


---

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


---

# 06 — Scene Direction and Storyboard Skill

## Scene grammar
Each shot: one core message, focal subject, precise visual action, reaction/secondary cue, camera plan, transition, optional graphic and audio. Distinguish shot (composition) from beat (visual change within shot). Visual beat may be a glance, map reveal or prop entrance, not a new asset. For a 15–18 min documentary, ~150–240 beats is a planning range, never a forced count.

| Type | Recommended length | Use |
|---|---:|---|
| HOOK | 2–3 s per beat | startling fact, tension, contradiction, curiosity |
| NARRATOR | 4–8 s | framing, explanation, transitions |
| REENACTMENT | 4–7 s | event, actor goals, action/reaction |
| ESTABLISHING | 4–7 s | time/place, period environment |
| DETAIL | 2–5 s | coins, documents, objects, hands |
| MAP | 6–12 s | geography, location, changes |
| EXPLAINER | 6–12 s | cause/effect, chronology, hierarchy |
| COMEDY | 2–5 s | controlled visual contradiction, reaction |
| ARCHIVAL | 5–10 s | source, evidence or contested record |
| RESOLUTION | 5–8 s | outcome, synthesis |

## Hook design (example 10 s)
0.0–2.4: intriguing historical object close-up; movement on first stress.
2.4–4.9: actor reaction or contradictory fact, clear silhouette.
4.9–7.4: visual consequence, map/graphic/action.
7.4–10.0: narrator question and unresolved visual, then context.
Adapt to actual voice; do not show unrelated sensational images or misrepresent a historical event.

## Scene map rules
Use exact SRT start/end (or marked estimates), contiguous chronological ordering, no subtitle boundary splitting that breaks meaning. Merge adjacent subtitle lines into one scene when they communicate same thought. Include scene_id, start/end, narration_es, source IDs/status, type, location/period, cast IDs, assets (layer ID + asset ID + z + pose + position), primary action, visual description, on-screen text, motion cues, camera, SFX, transition, QC flags. Separate visual prompts from technical instructions. Scene prompt includes concrete composition and character DNA, no timestamps or rig notes leaked into images.

## Directing example
Narration: “En el mercado, una sola moneda podía revelar mucho sobre el poder de quien la emitía.” (fictional illustrative sample, not a sourced historical assertion).
Shot: period-neutral archive table close-up, hand holds coin, eye-level/overhead. Beat 1 coin placed on table at 0.6; beat 2 outline reveals emblem at 1.3; beat 3 zoom subtly toward emblem and editable text 'PODER' at 2.5. Sound: coin contact at 0.6; quiet paper. Preserve hand anatomy and anchor. Use actual historical coin only after source verification.

## Variety and continuity
Rotate shot scale and scene type naturally. Avoid excessive presenter shots or map-only sequences. Same room uses same ground line, entrances, character clothing and geography. Use cutaway only when narration links it. Build contrast between stillness and motion. Let information-rich moments breathe. Use a reaction after a reveal only if it adds meaning. Prefer continuity cuts, matching look direction and motion.

## Asset plan
Group by recurring cast, reusable environment kits, unique historical prop, graphic overlays and one-off poses. Generate reusable sheets first. Each asset request includes ID, version, historical reference, transparency, size, anchor, intended rig view, dependencies. Scene Text remains strictly numbered Spanish spoken lines only. Output machine-readable scene_map and animation timeline; human-readable scene prompts and quality notes separately.


---

# 07 — Prompt Library (English visual prompts, Spanish on-screen text)

Use exact locked character and environment descriptions; replace bracketed variables with concrete information. Generate each asset separately or in clearly separated cells when supported. Never ask an image generator to reproduce an existing creator's mascot or frame exactly. No text inside image assets; compositor adds Spanish labels.

## Shared STYLE_LOCK
Original historical editorial cartoon, handcrafted 2D ink illustration, compact expressive adult caricatures, slightly irregular dark brown ink contours with restrained variable line weight, historically appropriate costumes and architecture, muted antique earthy colors, antique gold, burgundy, olive and slate accents, flat colors with a single gentle cel shadow, subtle manuscript/printed storybook influence, clear silhouettes and intentional composition, visually consistent professional educational animated documentary, mature intelligent visual humor. For full scene plates only: aged cream parchment texture with fine subtle paper grain.

## Shared NEGATIVE_LOCK
photorealism, glossy 3D, anime, nursery animation, generic corporate vector style, neon except a deliberate isolated gag, excessive gradients, dirty high-frequency textures, inconsistent facial proportions, wrong period clothing, modern objects, incorrect maps, malformed anatomy, extra fingers, duplicate limbs, fused hands, cropped feet on full-body assets, watermark, logo, illegible lettering, embedded text, unintended borders.

### A — Character model sheet
[STYLE_LOCK]. Original [CHARACTER ID + full locked description], [period/location/status], historically supported costume [details], neutral stance, front, three-quarter left, three-quarter right, profile and back, all same height and ground line, identical face proportions and clothing, separated views with wide gaps, transparent background, full figure including shoes, no text or labels. [NEGATIVE_LOCK].

### B — Rig part pack
[STYLE_LOCK without parchment]. Use approved [character reference]. Production-ready cutout parts for [view]: [part list]. Transparent background, individually isolated with broad spacing, consistent original scale and angles, overlap allowances for joints, exact same face, clothing and palette, no paper texture behind assets, no cast shadow, no text. [NEGATIVE_LOCK].

### C — Expression and viseme pack
[STYLE_LOCK without parchment]. Same approved character head [ID], identical camera, size, angle and anchor. [expression or viseme list]. Only eyes/brows/mouth change as appropriate; no facial feature drift. Transparent background, separate equal-size cells, no labels, no overlapping. [NEGATIVE_LOCK].

### D — Full scene background plate
[STYLE_LOCK]. [historical period and verified location], [specific architectural materials, landscape, furnishings], [time of day], clean empty scene without characters, [framing and perspective], foreground/midground/background separable, 10% overscan for pan, focal space for actors, 16:9, no text. [NEGATIVE_LOCK].

### E — Foreground or prop
[STYLE_LOCK without parchment]. [historically verified item], [view and shape], [materials and details], isolated transparent PNG, complete object, stable silhouette, enough space, no shadow behind item, no letters except authentic decorative marks separately verified. [NEGATIVE_LOCK].

### F — Narrative storyboard still
[STYLE_LOCK]. [period/location], [character DNA for all visible cast], [one primary action and expression], [secondary reaction], [specific props], [camera/shot scale], [foreground/mid/background arrangement], ample safe space for editable graphics, 16:9. No embedded text. [NEGATIVE_LOCK].

### G — Map art base
[STYLE_LOCK]. Hand-inked antique map base, [verified region and period], accurate coastline and relevant terrain from supplied source, muted parchment background, clear cartographic hierarchy, no modern borders, no text or labels, no routes or invented political borders; political boundaries added as separate verified layers. 16:9. [NEGATIVE_LOCK].

### H — Graphics parts
[STYLE_LOCK without parchment]. Isolated decorative [scroll/banner/ink arrow/stamp frame/coin/icon], blank interior, clean transparent background, reusable separate elements, visual balance, no text. [NEGATIVE_LOCK].

### I — Image-to-video optional (only if requested)
Animate only specified movement: [action], [motion timing], stable locked character and background, preserve proportions, costume, perspective and anatomy, restrained 2D cutout animation, no random camera shake, no new objects, no facial morphing, no added text, no scene changes. Prefer deterministic rig for speech or recurring actor. If image-to-video cannot lock parts, mark as alternative and QC visually.


---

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

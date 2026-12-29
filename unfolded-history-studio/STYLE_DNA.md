# Unfolded History — Style DNA v1.0
Original proposed identity inspired by general animated history techniques, not a reproduction of NTC Anima or OverSimplified designs.

## Core design
Flat 2D vector-inspired cutout illustration, clean dark contours, moderately large heads, expressive eyes and eyebrows, restrained cel shading, uncluttered silhouettes, period-appropriate costumes and architecture. Use subtle texture only in environment or historical document contexts. 16:9 composition. Layers are separated for animation. No baked-in text, watermarks or creator logos. Use a consistent character ID and outfit version.

## Palette (adapt by scene)
Parchment #E5D2AB; sand #B99464; forest #445B45; navy #263C58; crimson #AC3C35; gold #D7AC4C; outline #443832; ivory #F5F0E5. Serious scenes: restrained saturation; comedy: brighter; maps: contrast and consistent territory legend. Do not rely on color alone for map meaning.

## Prompt template
Original 2D historical documentary cutout illustration, [era/date], [location], [character ID and outfit], [specific action and emotion], [shot scale and angle], [foreground/midground/background], [contextual palette], readable silhouettes, clean dark outlines, flat color, restrained cel shading, historically grounded props, intentional composition, animation-ready layers, [16:9 scene or transparent isolated asset], no lettering, no watermark, no unrelated details, no modern objects, no copied character designs.

## Character sheet prompt
One original character [ID, reference description, period costume]. Consistent body scale and proportions. Neutral pose, front/three-quarter/side/back views; separate expression sheet (neutral, joy, worry, anger, surprise, grief, doubt, determination); separate mouth and hand states; isolated rig parts if required. Transparent background. Wide spacing, no overlaps, no labels. Preserve anatomy and costume across views. Generate separate sheets when needed to maintain clarity.

## Background prompt
Original flat 2D historical environment, [location and date], [weather and time], verified period architecture, clean outlines, simple perspective, restrained details, clear foreground/midground/background layers for parallax, open staging area for characters, 16:9, no characters, no text.

## Map production rule
Use geospatially verified base and historically appropriate borders; separate vector layers and editor-authored Spanish labels. Image models can produce decorative paper textures or standalone icons, not authoritative borders or place names. Document uncertainty in disputed boundaries.

## Motion template
Preserve reference character identity, costume, proportions, palette and camera composition. [One main action] with subtle secondary movement [blink/gesture/cloth]. [Duration from scene map]. Controlled 2D cutout motion, no morphing, no new objects or anatomy changes, no random zoom. Hold clean endpoints. For actual rigging use separated layers and deterministic keyframes.

## Suggested editing specifications
1920x1080, 30 fps as default; choose 24/25 fps if project demands. Spanish overlays added in editor, bold sans serif high contrast with outline or backing, consistent chapter cards and date labels. Typical 3–6 s shots, 3–8 s comedic beats, 5–15 s map sequences with changing focus; actual SRT controls duration. Audio and visual rhythm are narrative-dependent.

# V2 premium art direction and rig specifications
Original brand: UNFOLDED HISTORY STUDIO. Semi-chibi rather than extremely large head: head including hair 30–40% of total height, expressive eyebrows, clean rounded geometric silhouettes, distinct nose/hair/age profiles. Flat color plus one shadow shape and one small highlight, no photorealistic lighting. At final 1920×1080 line weights approximately 2–5px depending on shot scale, narrower environmental lines. Maintain contrast and distinct faction colors; design costume from verified sources specific to year, not generic military dress. Keep expressive poses and accurate period clothing, but do not replicate NTC or OverSimplified designs. Background concept art at 1920×1080 minimum; preferred 2560×1440 or 3840×2160 for 10–20% camera moves. Character sprites ideally 1.5–2× their largest onscreen size. Color: ivory #F5F0E5, ink #443832, navy #263C58, crimson #AC3C35, muted forest #445B45, gold #D7AC4C, parchment #E5D2AB. Adjust hue/saturation by emotional context. Keep cast stable across shots; color and lighting vary with location without changing identity.

## Shot design
Wide establishing: architecture/landscape, readable silhouettes and scale. Medium dialogue: waist-up, leave gaze room, one key actor. Close-up: face, emotional beat, no distraction. Insert: letter, crown, document, seal, location label, or authentic evidence. Map/timeline: verified geography and changing time labels. Use 2D depth and occasional atmosphere; do not force zoom on every shot. Three layers (background, characters, foreground) in advanced compositor; demo supports a single backdrop plus actors. Match camera axis, eyelines, costume, time of day; avoid repeated static pose across adjacent shots. Use hard cuts, motivated dissolves only when changing time/place, and short graphic transitions. No flashy meme effect during suffering or loss. Text only Spanish; editor-added labels; white with dark stroke, mobile-readable, 2 lines max where practical. Title typography can use original licensed fonts. Maintain 5% title safe region.

## Asset construction for Python demo
The existing engine uses body, head, arm_front, arm_back, eyes_neutral/serious/surprised/closed, mouth_X and mouth_A through mouth_H. Character rig coordinates are local pixels in rig.json; anchors belong to full rig canvas; pivots belong to each sprite; face eyes/mouth are top-left coordinates within head image. All layers have transparent background. Head contains no mouth or eyes. All mouth images use identical canvas size and alignment. Left/right flipping mirrors all elements; use an explicit facing-specific rig for asymmetric insignia or directional text. Future production grade: forearm, upper arm, hand variants, hips, upper/lower legs, shoes, hats and multiple angle rigs. Current engine does not implement elbow/knee bones or walk cycles; use designed pose swaps/external skeletal software. Export SVG source and high-res PNG separately. Never bake background or captions into sprites.

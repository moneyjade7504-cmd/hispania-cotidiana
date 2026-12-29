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

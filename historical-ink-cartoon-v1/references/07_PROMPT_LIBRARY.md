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

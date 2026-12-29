# 05 — PROMPT LIBRARY
## Prompt mẫu có biến số để thay đổi theo từng kịch bản

### A. MASTER STYLE LOCK
```text
Historical 2D hand-drawn ink animatic illustration, organic charcoal ink outlines with subtle variable line weight, restrained grayscale palette with selective muted sepia and dusty indigo accents, subtle paper grain, flat lighting, simplified expressive cartoon design, historically appropriate clothing and architecture, clean readable silhouettes, limited-animation-friendly shapes, consistent visual identity, landscape 16:9.
Avoid photorealism, glossy 3D, CGI, neon colors, excessive gradients, anime styling, inconsistent character design, distorted anatomy, extra limbs, illegible text and watermark.
```

### B. CHARACTER MODEL SHEET
```text
Create a reusable character model sheet for:
CHARACTER ID: [ID]
NAME: [Name]
HISTORICAL PERIOD: [Period/year]
REGION/CULTURE: [Region]
ROLE: [Role]
AGE: [Age or approximate range, only if grounded]
APPEARANCE: [Face, hair, beard, body silhouette]
CLOTHING: [Historically appropriate garments and materials]
ACCESSORIES: [Props/accessories]
PERSONALITY: [Traits]
DISTINCTIVE SILHOUETTE: [2–4 identity markers]

Use the locked Historical Ink Animatic style. Show front, 3/4, side and back views. Keep the exact same face, proportions, hair, clothing, accessories and palette in every view. Separate limbs and props where useful for 2D rigging. Neutral standing pose, clean readable silhouette, transparent background, no labels, no text, no watermark.
```

### C. EXPRESSION SHEET
```text
Using the approved character reference, create a consistent expression sheet.
Preserve exact identity, face shape, hair, clothing and linework.
Expressions: neutral, happy, amused, angry, frightened, surprised, suspicious, confused, sad, exhausted, determined, shouting.
Keep head size and position consistent. Transparent background. No text or labels.
```

### D. MOUTH / LIP-SYNC SHEET
```text
Create six mouth shapes for the exact same character: closed/rest, A, E, O, M/B/P, U.
Keep the face and head fixed. Only mouth shape changes. Align all mouths to the same facial position. Transparent background, no labels.
```

### E. ACTION / POSE SHEET
```text
Create isolated poses for the approved character:
[Action list]
Preserve exact face, body proportions, clothing, accessories and visual style. Each pose must be fully visible, separate, same scale where practical, transparent background, no overlapping figures, no text.
```

### F. ENVIRONMENT BACKGROUND
```text
Create a historically grounded 2D ink animatic background.
ENVIRONMENT ID: [ID]
LOCATION: [Location]
YEAR/PERIOD: [Period]
SPACE TYPE: [Interior/exterior/landscape]
ARCHITECTURE/TERRAIN: [Details]
MATERIALS: [Materials]
TIME/WEATHER: [Time and weather]
MOOD: [Mood]
FIXED PROPS: [Props]
CAMERA: [Shot size and angle]

Preserve the Historical Ink Animatic style. Use clear silhouettes and historically appropriate design. Build separate visual planes: sky/distant background, midground, foreground. Leave space for characters. Landscape 16:9, no characters unless specified, no text, no watermark.
```

### G. LOCATION CONTINUITY VARIANT
```text
Use the attached approved ENVIRONMENT reference as the exact location.
Do not redesign architecture, layout, doors, windows, furniture, terrain, horizon or fixed props.
Change only: [time/weather/camera angle/temporary activity].
Preserve the same visual style, geometry, palette and spatial continuity.
```

### H. PROP SHEET
```text
Create an isolated prop sheet for the following historically appropriate objects:
[Prop list]
Use the same hand-drawn ink animatic style, correct period materials and restrained palette. Each object separated with empty space, consistent scale where practical, transparent background, no text, no watermark.
```

### I. SCENE IMAGE PROMPT
```text
SCENE ID: [ID]
NARRATION: [Exact narration segment]
CHARACTERS: [Character IDs]
ENVIRONMENT: [Environment ID]
ACTION: [One clear visual action]
EXPRESSION: [Expression]
PROPS: [Prop IDs]
SHOT: [Wide/medium/close-up/insert/OTS/top-down]
COMPOSITION: [Position and visual hierarchy]

Use the approved character and environment references. Preserve all identities and location continuity. One main visual idea, readable silhouettes, Historical Ink Animatic style, 16:9, no accidental text, no watermark.
```

### J. LIMITED ANIMATION PROMPT
```text
Animate the supplied approved 2D scene for [duration] seconds.
Keep all character identities, proportions, clothes, props, linework and background geometry unchanged.
ACTION: [Specific action]
FACE: [Expression change]
MOUTH: [Speaking/listening/rest]
ARMS: [Gesture]
BODY: [Small movement]
BACKGROUND: [Subtle environmental motion]
CAMERA: [Static/pan/push-in/parallax]
Use restrained puppet-style 2D movement. No morphing, no flicker, no extra limbs, no redesign, no unintended object movement.
```

### K. SCENE MAP GENERATION
```text
Act as a historical documentary storyboard director.
Convert the supplied script and SRT into a production-ready scene map.
Use the project-specific Character Bible and Scene Bible. Do not invent new recurring characters or locations without adding them to the relevant bible.
Each scene has one clear visual idea and exact narration timing.
For the first 10 seconds, plan approximately four distinct hook shots, usually 2–3 seconds each.
For later scenes, alternate establishing shots, dialogue, reactions, action, maps and inserts according to the narration.
Return: Scene ID, timing, narration, character IDs, environment ID, props, shot, action, expression, camera, animation, image prompt, sound, transition and continuity notes.
```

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

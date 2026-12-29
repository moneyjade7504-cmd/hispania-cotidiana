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

# Context-aware costume patch — V4
- Lock angular profile, body proportions, identity, hair and skin tone. Change clothing only when required by role, location, date, climate or story continuity.
- The cooking prototype uses an olive-gray tunic and brown work apron, a stylized design choice rather than a verified reconstruction of Roman kitchen clothing. For production, verify garments for the specific period and location.
- Match fabric colors to environmental lighting; preserve material contrast and natural skin tones. Apply one common grade, local light and matching shadows.
- Rig clothes to torso and limbs; verify hem, straps, hands and props do not intersect. Carry continuity across adjacent shots.
- Select garment by job and activity: cooking (simple work clothes), farming (practical clothing), artisan (protective clothing where period-appropriate), market (everyday attire), ceremony (period-appropriate formal clothes).
- This patch implements the kitchen side-view model only; it does not automatically update all V6.1 models.
- Render: python render.py; dependencies Pillow, numpy, opencv-python, cairosvg and FFmpeg.
- 1920x1080, 30 fps, 4 seconds, stir cycle 1.4 seconds.

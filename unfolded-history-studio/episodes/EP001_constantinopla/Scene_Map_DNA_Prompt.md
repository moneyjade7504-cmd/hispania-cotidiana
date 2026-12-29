# EP001 Pilot — Scene map + DNA + prompt
**Project:** The Unfolded Centuries — "Los barcos que cruzaron una montaña" (Constantinopla 1453) · **Language:** ES · **Duration:** 60 s · **Timing:** PROVISIONAL (chưa có voice/SRT; 152 từ ≈ 2,53 từ/giây). Khi có voice.wav + SRT phải căn lại mọi mốc thời gian.

## GLOBAL STYLE LOCK (dán vào cuối MỌI image prompt)
Original 2D historical cartoon illustration, clean hand-drawn vector look, bold charcoal outlines (#292827), simplified expressive characters with large readable heads (3–4 head proportions), flat harmonious colours with at most one soft shadow tone, palette paper #F1E5CE, earth #C7B18A, forest #39483D, sea #41647C, conflict red #A23D35, gold accent #D8AC53, sky #9BB7C5; clear silhouette, one strong focal point, layered foreground/midground/background, landscape 16:9, 1920x1080 (4K source preferred for backgrounds). Historically grounded 15th-century Ottoman and Byzantine clothing and architecture. NO text, letters, numbers, logos, watermarks, flags; no photorealism, no 3D render, no anime style; no modern objects; no extra fingers or malformed hands/feet; no gore or violence shown.

## CHARACTER LOCK (kèm ảnh tham chiếu đã duyệt khi có)
- CHR_MEHMED2: young Ottoman sultan, 21, oval face, prominent curved nose, sharp dark-brown eyes, thick brows, short neat dark beard, large white rounded turban around a red cap, long dark-green kaftan (#39483D) with gold trim, red leather shoes. Faces RIGHT by default.
- CHR_CONST11: Byzantine emperor around 48, tired eyes, long forked grey-brown beard, domed gold crown with gems, dark-red brocade cloak (#A23D35) with simple gold double-headed eagle pattern, sea-blue under-robe (#41647C). Faces LEFT by default.
- CHR_DEFENDER: generic city defender, round simple iron helmet, padded earth-coloured gambeson (#C7B18A), spear. No flag, no insignia.
- CHR_OTT_WORKER: Ottoman labourer, simple white felt cap, short brown or green tunic, baggy trousers, rolled sleeves (variants A slim / B stocky).

## GLOBAL MOTION LOCK (dán vào cuối MỌI motion prompt)
Animate the supplied approved 2D illustration only; preserve identity, line work, proportions, costume, palette and location. Limited cut-out style animation, holds between actions, 25 fps master (character cycles on twos). No morphing, no costume drift, no extra limbs, no new objects, no text generation, no 3D conversion, no random camera moves, no flicker. Maps, labels and date cards are built in the compositor, never by video AI.

## Hook check
S001–S004 = 4 cảnh khác biệt trong 10 s đầu (thành phố / lính / phản ứng + thuyền / bóng sultan).

## S001 | 0-2.5 s
Exact voice line: Abril de 1453.
Fact IDs / source status: F001 (xem fact_ledger.csv)
Visual type / camera / composition: V08 / extreme wide
Asset IDs and reuse status: ENV_CITY_WIDE;TXT_DATE_CARDS
Image prompt: Constantinople at dawn seen from the Sea of Marmara side, massive land and sea walls, Hagia Sophia dome without minarets, calm sea, pale gold sky, quiet before the storm, empty space top-left for a date label added in post. [+ GLOBAL STYLE LOCK]
Motion prompt: Slow push-in 100→106%, gentle water shimmer on sea layer only, walls static; date card 'Abril de 1453' TEXT_POP at 0.3 s (post). [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: gulls + distant waves; MUSIC: soft low drone starts | TEXT: Abril de 1453
QC status: PLANNED

## S002 | 2.5-5 s
Exact voice line: Los defensores de Constantinopla miran su puerto…
Fact IDs / source status: F004 (xem fact_ledger.csv)
Visual type / camera / composition: V03 / medium
Asset IDs and reuse status: ENV_SEAWALL_GH;CHR_DEFENDER
Image prompt: CHR_DEFENDER on top of a stone sea-wall tower of Constantinople, seen from behind-three-quarter, leaning on spear, looking down toward the Golden Horn harbour, morning haze, calm mood. [+ GLOBAL STYLE LOCK]
Motion prompt: Defender idle breath, single blink at 1.2 s, head tilts slightly down; camera static. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: wind on battlements, cloth flutter
QC status: PLANNED

## S003 | 5-7.5 s
Exact voice line: …y lo ven lleno de barcos otomanos.
Fact IDs / source status: F007;F008 (xem fact_ledger.csv)
Visual type / camera / composition: V03 / close-up reaction + insert
Asset IDs and reuse status: ENV_SEAWALL_GH;CHR_DEFENDER;PROP_FUSTA
Image prompt: Close-up of CHR_DEFENDER face in shock, eyes wide, mouth open; behind him, out of focus, the inner Golden Horn water filled with several small Ottoman light galleys with lateen sails, no flags. [+ GLOBAL STYLE LOCK]
Motion prompt: Eye-swap to surprised at 0.2 s + REACTION scale 100→120%; galleys layer slides in 40 px from left; small SHAKE on impact. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: sharp string stab + crowd gasp (low)
QC status: PLANNED

## S004 | 7.5-10 s
Exact voice line: ¿Cómo llegaron hasta allí?
Fact IDs / source status: F005 (xem fact_ledger.csv)
Visual type / camera / composition: V06 / medium silhouette
Asset IDs and reuse status: CHR_MEHMED2;ENV_OTT_CAMP_TENT
Image prompt: Mysterious silhouette of CHR_MEHMED2 in large turban standing at the opening of a tent at dusk, only outline and eyes catching light, a small wooden boat model on a table beside him. [+ GLOBAL STYLE LOCK]
Motion prompt: Very slow push 100→104%; lamp flicker on light layer only; figure static except one blink. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: MUSIC: question motif (pizzicato) | hard cut to map
QC status: PLANNED

## S005 | 10-14 s
Exact voice line: Constantinopla, la capital del Imperio bizantino, llevaba más de dos semanas sitiada.
Fact IDs / source status: F001 (xem fact_ledger.csv)
Visual type / camera / composition: V08 / wide
Asset IDs and reuse status: ENV_CITY_WIDE
Image prompt: Wide view of Constantinople's land walls with Ottoman camp tents and smoke columns outside the walls, tense afternoon light, no visible violence, no flags. [+ GLOBAL STYLE LOCK]
Motion prompt: Slow pan left→right 6% of frame; smoke layers drift slowly; walls static. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: distant drums, camp ambience; MUSIC: tension pulse
QC status: PLANNED

## S006 | 14-19.5 s
Exact voice line: Una cadena enorme cerraba la entrada del Cuerno de Oro, el puerto de la ciudad.
Fact IDs / source status: F004 (xem fact_ledger.csv)
Visual type / camera / composition: V02 / map
Asset IDs and reuse status: MAP_CONST1453_SCHEM;PROP_CHAIN
Image prompt: (MAP in vector, not generated) + insert illustration of PROP_CHAIN: giant iron chain on wooden floats stretched across calm water between two stone towers. [+ GLOBAL STYLE LOCK]
Motion prompt: Map: camera zooms 100→135% to Golden Horn mouth; chain layer draws left→right 0.8 s at 'cadena'; labels FADE in; insert PROP_CHAIN pops 1.5 s. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: heavy chain clank on draw | TEXT: labels from map
QC status: PLANNED

## S007 | 19.5-23 s
Exact voice line: La flota del joven sultán Mehmed II no podía pasar.
Fact IDs / source status: F003;F004 (xem fact_ledger.csv)
Visual type / camera / composition: V01 / medium
Asset IDs and reuse status: CHR_MEHMED2;CHR_MEHMED2_EXP;ENV_OTT_CAMP_TENT
Image prompt: CHR_MEHMED2, young sultan with short dark beard, white large turban, dark green kaftan with gold trim, standing in his tent looking frustrated at a schematic map on a table. [+ GLOBAL STYLE LOCK]
Motion prompt: Mehmed: neutral→frustrated expression swap at 1.0 s, hand gesture slams lightly on table at 2.2 s, small SHAKE; age tag added in post. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: table thump | TEXT: Mehmed II · 21 años
QC status: PLANNED

## S008 | 23-26 s
Exact voice line: Entonces Mehmed tomó una decisión increíble:
Fact IDs / source status: F005 (xem fact_ledger.csv)
Visual type / camera / composition: V01 / close-up
Asset IDs and reuse status: CHR_MEHMED2_EXP;FX_IDEA_SPARK
Image prompt: Close-up of CHR_MEHMED2 face, eyes narrowing with a clever confident smile, warm lamplight. [+ GLOBAL STYLE LOCK]
Motion prompt: Expression swap to smirk at 0.6 s; FX_IDEA_SPARK vector glint near eye at 1.0 s; PUSH 100→110%. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: soft sparkle; MUSIC: rising motif
QC status: PLANNED

## S009 | 26-29 s
Exact voice line: si no podían cruzar por agua… cruzarían por tierra.
Fact IDs / source status: F005 (xem fact_ledger.csv)
Visual type / camera / composition: V06 / medium split
Asset IDs and reuse status: CHR_MEHMED2;PROP_FUSTA
Image prompt: CHR_MEHMED2 pointing upward toward a hill; small light galley sitting on dry grass on top of a green hill, absurd but serious tone. [+ GLOBAL STYLE LOCK]
Motion prompt: Mehmed pointing gesture HEAD_TURN on 'tierra'; boat layer POP onto hill at 2.4 s; hold 0.8 s. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: comedic wooden thunk (light) on boat pop
QC status: PLANNED

## S010 | 29-33.5 s
Exact voice line: Sus hombres construyeron un camino de madera engrasada sobre la colina de Pera.
Fact IDs / source status: F005 (xem fact_ledger.csv)
Visual type / camera / composition: V04 / wide
Asset IDs and reuse status: ENV_PERA_HILL;PROP_SLIPWAY;CHR_OTT_WORKER;MAP_CONST1453_SCHEM
Image prompt: Hillside near Pera with workers laying a long track of wooden planks and logs up the slope, buckets of grease, bright day, Genoese town walls of Galata small in the distance. [+ GLOBAL STYLE LOCK]
Motion prompt: Workers on 2-pose sprite swap (lay plank / stand), track layer reveals bottom→top 2 s; then 1 s cut-in of map overland_route drawing (dashed) with label 'Ruta aproximada'. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: hammering, wood knocks | TEXT: Ruta aproximada (map)
QC status: PLANNED

## S011 | 33.5-37 s
Exact voice line: Bueyes y hombres arrastraron barcos ligeros desde el Bósforo.
Fact IDs / source status: F005;F006 (xem fact_ledger.csv)
Visual type / camera / composition: V04 / wide side view
Asset IDs and reuse status: ENV_PERA_HILL;PROP_SLIPWAY;PROP_FUSTA;PROP_OX_TEAM;CHR_OTT_WORKER_PULL
Image prompt: Side view: a light Ottoman galley on wooden rollers being pulled uphill along the greased track by a team of oxen and workers with ropes, strain and effort, sails furled. [+ GLOBAL STYLE LOCK]
Motion prompt: Oxen walk-cycle + workers pull-loop on twos; boat moves 180 px uphill linearly with small bumps; camera tracks with boat. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: creaking wood, oxen, rhythmic grunts; MUSIC: march rhythm
QC status: PLANNED

## S012 | 37-42 s
Exact voice line: Hacia el 22 de abril, unas setenta naves flotaban ya detrás de la cadena.
Fact IDs / source status: F007;F008 (xem fact_ledger.csv)
Visual type / camera / composition: V02 / map
Asset IDs and reuse status: MAP_CONST1453_SCHEM;PROP_FUSTA
Image prompt: (MAP in vector) boat icons travel along dashed route into the Golden Horn behind the red chain. [+ GLOBAL STYLE LOCK]
Motion prompt: Map: boat icons slide along overland_route 1.5 s, ottoman_fleet_goldenhorn FADE in; chain pulses once; date card 'c. 22 de abril'. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: splash x3 staggered | TEXT: c. 22 de abril · unas 70 naves
QC status: PLANNED

## S013 | 42-46.5 s
Exact voice line: Para Constantino XI, el último emperador bizantino, fue un golpe terrible:
Fact IDs / source status: F009 (xem fact_ledger.csv)
Visual type / camera / composition: V01 / medium close
Asset IDs and reuse status: CHR_CONST11;CHR_CONST11_EXP;ENV_SEAWALL_GH
Image prompt: CHR_CONST11, emperor with domed gold crown, long forked grey-brown beard, dark red brocade cloak, standing on a sea-wall walkway looking at the harbour with dismay. [+ GLOBAL STYLE LOCK]
Motion prompt: Expression worried→shocked at 1.2 s, hand to chest gesture, camera slow push 100→105%. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: MUSIC: drop to solemn cello | TEXT: Constantino XI
QC status: PLANNED

## S014 | 46.5-51 s
Exact voice line: ahora debía vigilar también las murallas del puerto… con muy pocos hombres.
Fact IDs / source status: F010 (xem fact_ledger.csv)
Visual type / camera / composition: V04 / wide
Asset IDs and reuse status: ENV_SEAWALL_GH;CHR_DEFENDER
Image prompt: Long stretch of sea walls along the Golden Horn with only a few scattered defenders spaced far apart, emphasising empty gaps, overcast light. [+ GLOBAL STYLE LOCK]
Motion prompt: Slow pan along wall 8%; defenders idle; no other motion. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: SFX: lonely wind, distant bell
QC status: PLANNED

## S015 | 51-55 s
Exact voice line: Cinco semanas después, el 29 de mayo, Constantinopla cayó.
Fact IDs / source status: F002;F011 (xem fact_ledger.csv)
Visual type / camera / composition: V07 / wide
Asset IDs and reuse status: ENV_CITY_WIDE;TXT_DATE_CARDS
Image prompt: Constantinople skyline at sunset in muted colours, smoke rising softly behind the walls, solemn and respectful, no violence, no people. [+ GLOBAL STYLE LOCK]
Motion prompt: Timeline bar 'abril → 29 mayo 1453' animates in post; slow push 100→104%; light dims 15%. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: MUSIC: solemn resolve, then silence 0.3 s | TEXT: 29 de mayo de 1453
QC status: PLANNED

## S016 | 55-60 s
Exact voice line: ¿Quieres la historia completa del asedio? Suscríbete a The Unfolded Centuries.
Fact IDs / source status: — (xem fact_ledger.csv)
Visual type / camera / composition: V06 / medium
Asset IDs and reuse status: CHR_MEHMED2;CHR_CONST11
Image prompt: Split composition: CHR_MEHMED2 on left facing right and CHR_CONST11 on right facing left, neutral background in paper colour, space in centre for subscribe text added in post. [+ GLOBAL STYLE LOCK]
Motion prompt: Both idle blink; centre text TEXT_POP in post; end hold 1 s. [+ GLOBAL MOTION LOCK]
Audio cue / on-image text: MUSIC: channel sting (licensed/original) | TEXT: Suscríbete (post)
QC status: PLANNED

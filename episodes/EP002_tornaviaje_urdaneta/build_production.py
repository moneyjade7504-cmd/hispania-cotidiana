# -*- coding: utf-8 -*-
"""EP002 — El tornaviaje de Urdaneta (pilot, chapter 1).
Historical Ink Cartoon V1.0 production data generator + validator.
Run:  python build_production.py   (writes all deliverables next to this file)
Timings are ESTIMATED (no voice/SRT yet). 24 fps, 1920x1080.
"""
import json, os, sys

OUT = os.path.dirname(os.path.abspath(__file__))
FPS = 24
PROJECT = "ep002_tornaviaje_urdaneta_pilot"

# ---------------------------------------------------------------- sources
SOURCES = [
    {"id": "SRC01", "title": "O.H.K. Spate, The Spanish Lake, ch.4 (ANU Press) — Saavedra; Grijalva & Villalobos; Legazpi & Urdaneta",
     "url": "https://press-files.anu.edu.au/downloads/press/p66561/pdf/c04.pdf", "kind": "secondary, academic",
     "access": "SEARCH_SUMMARY_ONLY — full text not yet read"},
    {"id": "SRC02", "title": "Historia Mexicana (El Colegio de México) — artículo sobre la partida de Legazpi desde la Navidad",
     "url": "https://historiamexicana.colmex.mx/index.php/RHM/article/download/1016/907/1213", "kind": "secondary, academic",
     "access": "SEARCH_SUMMARY_ONLY"},
    {"id": "SRC03", "title": "Cuadernos del Instituto de Historia y Cultura Naval nº 84, cap. 4 (Armada Española)",
     "url": "https://armada.defensa.gob.es/archivo/mardigitalrevistas/cuadernosihcn/84cuaderno/cap04.pdf", "kind": "secondary, naval history",
     "access": "SEARCH_SUMMARY_ONLY"},
    {"id": "SRC04", "title": "Blair & Robertson, The Philippine Islands 1493–1803, vol. 2 (documentos de la expedición de Legazpi)",
     "url": "https://www.gutenberg.org/cache/epub/13280/pg13280.html", "kind": "primary documents in translation",
     "access": "NOT_READ — to consult for dates and the 1559 royal order"},
    {"id": "SRC05", "title": "Andrés de Urdaneta (enciclopedia)", "url": "https://www.wikipedia.com/wiki/Andres_Urdaneta",
     "kind": "tertiary", "access": "SEARCH_SUMMARY_ONLY — orientation only"},
    {"id": "SRC06", "title": "Loaísa expedition (enciclopedia)", "url": "https://en.wikipedia.com/wiki/Loaisa_Expedition",
     "kind": "tertiary", "access": "SEARCH_SUMMARY_ONLY — orientation only"},
    {"id": "SRC07", "title": "Manila galleon (enciclopedia)", "url": "https://wikiwand.com/en/Manila_galleon",
     "kind": "tertiary", "access": "SEARCH_SUMMARY_ONLY — orientation only"},
]

FACTS = [
    ("F01", "La nao San Pedro salió de Cebú el 1 de junio de 1565 con Urdaneta a bordo.", "SRC03;SRC05", "CONFIRMED_MAJORITY",
     "Una fuente da 9 de junio; la mayoría da 1 de junio."),
    ("F02", "Llegó a Acapulco el 8 de octubre de 1565.", "SRC03;SRC05", "CONFIRMED_MAJORITY",
     "New Advent da 3 de octubre. No se dice la fecha de llegada en la narración del piloto."),
    ("F03", "Ruta: hacia el norte, cerca de la latitud de Japón, luego al este hasta la costa de California y al sur hasta Acapulco.", "SRC03;SRC05", "CONFIRMED", ""),
    ("F04", "Intentos fallidos de regreso: Trinidad 1522, Saavedra 1528 y 1529, Bernardo de la Torre 1543, Ortiz de Retes 1545.", "SRC01", "CONFIRMED", "Trinidad volvió a las Molucas (no se hundió en el intento)."),
    ("F05", "Felipe II ordenó la expedición y quiso que Urdaneta participara; Luis de Velasco, virrey, la organizó.", "SRC01;SRC04", "PARTIAL",
     "La fecha 1559 de la real cédula NO quedó confirmada en la búsqueda → narración dice 'hacia 1559'. Verificar en SRC04 antes de grabar."),
    ("F06", "Urdaneta no fue jefe; el mando lo tuvo Miguel López de Legazpi, guipuzcoano.", "SRC01;SRC05", "CONFIRMED", ""),
    ("F07", "La flota zarpó del puerto de la Navidad (actual Jalisco) en noviembre de 1564.", "SRC02", "DISPUTED_DETAIL",
     "Día 19, 20 o 21 según la fuente; nº de naves 4 o 5 (pataches). Narración evita día y número."),
    ("F08", "Llegaron a Filipinas en unos tres meses (febrero de 1565).", "SRC01", "UNVERIFIED", "Verificar fecha de llegada a Samar antes de grabar."),
    ("F09", "Urdaneta: nacido en Gipuzkoa (Ordizia) c. 1508; con la expedición de Loaísa (1525) pasó casi diez años en las Molucas; agustino en México hacia 1553.", "SRC05;SRC06", "CONFIRMED_TERTIARY",
     "Confirmar en fuente secundaria."),
    ("F10", "El comercio del Galeón de Manila duró de 1565 a 1815 (~250 años).", "SRC07", "CONFIRMED_TERTIARY", ""),
    ("F11", "Alonso de Arellano, en el patache San Lucas, llegó a Nueva España antes que Urdaneta (agosto 1565).", "SRC05", "UNVERIFIED",
     "No se menciona en el piloto; tratar en capítulo 2 como 'disputa de prioridad' con lenguaje neutral."),
]

# ---------------------------------------------------------------- characters
STYLE_LOCK = ("Original historical editorial cartoon, handcrafted 2D ink illustration, compact expressive adult caricatures, "
              "slightly irregular dark brown ink contours with restrained variable line weight, historically appropriate costumes and architecture, "
              "muted antique earthy colors, antique gold, burgundy, olive and slate accents, flat colors with a single gentle cel shadow, "
              "subtle manuscript/printed storybook influence, clear silhouettes and intentional composition, visually consistent professional "
              "educational animated documentary, mature intelligent visual humor")
PARCHMENT = "aged cream parchment texture with fine subtle paper grain"
NEG = ("photorealism, glossy 3D, anime, nursery animation, generic corporate vector style, neon, excessive gradients, dirty high-frequency textures, "
       "inconsistent facial proportions, wrong period clothing, modern objects, incorrect maps, malformed anatomy, extra fingers, duplicate limbs, "
       "fused hands, cropped feet on full-body assets, watermark, logo, illegible lettering, embedded text, unintended borders")

VIEWS5 = ["front", "three_quarter_left", "three_quarter_right", "profile", "back"]
EXPR = ["neutral", "pleased", "concerned", "skeptical", "startled", "angry", "sad", "exhausted", "smug"]
VISEMES = ["REST", "A", "E", "I", "O", "U", "MBP", "F", "L", "OTHER"]
HANDS = ["relaxed", "open", "point", "grip", "fist", "palm_up", "hold_pen", "hold_object"]
PARTS = ["head_base", "hair_back", "hair_front", "eyebrow_L", "eyebrow_R", "eye_white_L", "eye_white_R", "pupil_L", "pupil_R",
         "eyelid_L", "eyelid_R", "nose", "mouth_set", "facial_hair", "headwear", "neck", "torso", "pelvis",
         "upper_arm_L", "upper_arm_R", "forearm_L", "forearm_R", "hand_L_set", "hand_R_set",
         "thigh_L", "thigh_R", "shin_L", "shin_R", "foot_L", "foot_R"]
PIVOTS = {"head_base": [0.5, 0.92], "neck": [0.5, 0.1], "torso": [0.5, 0.12], "pelvis": [0.5, 0.2],
          "upper_arm_L": [0.5, 0.08], "upper_arm_R": [0.5, 0.08], "forearm_L": [0.5, 0.07], "forearm_R": [0.5, 0.07],
          "hand_L_set": [0.5, 0.1], "hand_R_set": [0.5, 0.1], "thigh_L": [0.5, 0.06], "thigh_R": [0.5, 0.06],
          "shin_L": [0.5, 0.06], "shin_R": [0.5, 0.06], "foot_L": [0.3, 0.2], "foot_R": [0.3, 0.2]}

def rig(parts=PARTS):
    return {"pivot_units": "normalized sprite coordinates", "coordinate_origin": "top_left", "rotation": "clockwise",
            "hierarchy": "root>pelvis>torso>neck>head>(eyes,brows,mouth,hair,headwear); torso>upper_arm>forearm>hand; pelvis>thigh>shin>foot",
            "joint_overlap": "10-12% segment length, seams hidden under cuffs/sleeves/hose",
            "parts": [{"id": p, "pivot": PIVOTS.get(p, [0.5, 0.5])} for p in parts]}

CHARACTERS = [
    {"id": "narrator_01", "name": "Narrador (Don Íñigo, presentador original del canal)", "fictional": True, "language": "es-ES",
     "role": "presenter layer only; never appears inside a reenactment as a witness",
     "dna": {"height_heads": 3.0, "head": "oval-pear head, broad lower cheeks, thick curved dark eyebrows, prominent rounded nose, warm brown eyes with simple round pupils",
             "hair": "short dark-brown hair, neat side part, one silver streak at left temple",
             "facial_hair": "small neatly curled dark mustache, clean-shaven chin",
             "costume": "antique olive waistcoat (#737653) with 5 small brass buttons over ivory shirt with rolled sleeves, burgundy neck scarf (#853A3B), dark brown trousers, brown leather shoes",
             "accessories": "small leather notebook and a goose quill tucked behind right ear (optional)",
             "palette": ["#737653", "#E8DCC0", "#853A3B", "#302722", "#6E5140", "#DFB98B"],
             "silhouette_lock": "pear head + waistcoat V + scarf knot; NO top hat, NO cape, NO glasses",
             "screen_direction_default": "faces camera or 3/4 toward the graphic side"},
     "views": VIEWS5, "expressions": EXPR, "visemes": VISEMES, "hands": HANDS, "rig": rig(),
     "evidence": "fictional original design"},
    {"id": "urdaneta_01", "name": "Fray Andrés de Urdaneta (c. 1508–1568), edad en escena ~57", "fictional": False, "language": "es-ES",
     "role": "cosmógrafo/piloto de la expedición de Legazpi (1564–65)",
     "dna": {"height_heads": 3.2, "head": "long rectangular weathered face, deep-set wise eyes, squint lines, straight strong nose, high forehead",
             "hair": "Augustinian tonsure: shaved crown with short grey fringe ring",
             "facial_hair": "short trimmed grey beard, no mustache curl",
             "costume": "black Augustinian habit (#2E2A2B) with wide sleeves, black leather belt with simple buckle, black hood resting on shoulders, plain dark leather sandals-shoes",
             "accessories": "brass nautical astrolabe on cord (ring type), rolled sea chart under arm; sometimes a cross-staff",
             "palette": ["#2E2A2B", "#6E5140", "#B49A56", "#C9A27E", "#9C9C94"],
             "silhouette_lock": "tall narrow black column + tonsured round crown + astrolabe ring at chest",
             "screen_direction_default": "looks RIGHT (east / toward America on the map)"},
     "views": VIEWS5, "expressions": EXPR + ["determined"], "visemes": VISEMES, "hands": HANDS + ["hold_astrolabe"], "rig": rig(),
     "evidence": "No authenticated contemporary portrait → INTERPRETIVE CARTOON RECONSTRUCTION. Habit = documented order dress."},
    {"id": "urdaneta_young_01", "name": "Andrés de Urdaneta joven (~18–27 años, 1525–1535, Molucas)", "fictional": False,
     "language": "es-ES", "role": "flashback variant of urdaneta_01 — same nose, eyes and face length",
     "dna": {"height_heads": 3.2, "head": "same face geometry as urdaneta_01 without wrinkles, fuller cheeks",
             "hair": "full dark-brown hair to the ears, no tonsure", "facial_hair": "light dark stubble",
             "costume": "early 16th-c. sailor/soldier: loose off-white linen shirt, short brown jerkin, knee-length slops (greguescos) in faded slate, bare feet or simple shoes, red knitted cap (bonete)",
             "accessories": "clove branch in hand (scene prop)", "palette": ["#E8DCC0", "#6E5140", "#667783", "#BD4E40", "#C9A27E"],
             "silhouette_lock": "same head as urdaneta_01 + red cap", "screen_direction_default": "looks RIGHT"},
     "views": ["three_quarter_right", "front"], "expressions": ["neutral", "pleased", "startled"], "visemes": ["REST"],
     "hands": ["relaxed", "hold_object"], "rig": rig(), "evidence": "INTERPRETIVE; clothing period-typical, needs costume reference check"},
    {"id": "legazpi_01", "name": "Miguel López de Legazpi (c. 1502–1572), edad en escena ~62", "fictional": False, "language": "es-ES",
     "role": "general de la expedición",
     "dna": {"height_heads": 3.0, "head": "broad square head, heavy-lidded calm eyes, short straight nose, firm mouth",
             "hair": "short white hair, receding", "facial_hair": "full white beard trimmed to a soft point",
             "costume": "1560s Spanish gentleman: black doublet with small white lechuguilla ruff (small, not oversized), black short cape, black trunk hose, dark hose, black shoes; gold chain at chest",
             "accessories": "baston de mando (plain dark wooden baton with gilt cap), sword at left hip (sheathed)",
             "palette": ["#262222", "#F1E9D6", "#B49A56", "#6E5140", "#DFB98B"],
             "silhouette_lock": "wide black trapezoid + white ruff disk + pointed white beard",
             "screen_direction_default": "looks LEFT toward Urdaneta in two-shots"},
     "views": ["front", "three_quarter_left", "three_quarter_right", "profile"], "expressions": ["neutral", "pleased", "concerned", "skeptical", "startled"],
     "visemes": VISEMES, "hands": HANDS + ["hold_baton"], "rig": rig(),
     "evidence": "No verified life portrait → INTERPRETIVE; costume = documented 1560s Spanish elite dress (verify ruff size)."},
    {"id": "sailor_a_01", "name": "Marinero A (arquetipo, delgado y alto)", "fictional": True, "language": "es-ES", "role": "crowd / gag actor",
     "dna": {"height_heads": 2.8, "head": "long thin face, big ears, gap tooth", "hair": "messy black hair under red knitted cap",
             "facial_hair": "thin stubble", "costume": "off-white linen shirt, brown vest, slate slops, barefoot",
             "palette": ["#E8DCC0", "#6E5140", "#667783", "#BD4E40"], "silhouette_lock": "tall + cap tip", "screen_direction_default": "any"},
     "views": ["front", "three_quarter_right", "three_quarter_left"], "expressions": ["neutral", "pleased", "startled", "exhausted", "sad"],
     "visemes": ["REST", "A", "O"], "hands": ["relaxed", "grip", "open"], "rig": rig(), "evidence": "fictional archetype"},
    {"id": "sailor_b_01", "name": "Marinero B (arquetipo, bajo y robusto)", "fictional": True, "language": "es-ES", "role": "crowd / gag actor",
     "dna": {"height_heads": 2.5, "head": "round head, bulbous nose, thick brows", "hair": "bald with short brown fringe",
             "facial_hair": "bushy brown beard", "costume": "olive wool tunic, rope belt, brown slops, simple shoes",
             "palette": ["#737653", "#6E5140", "#CBB995", "#302722"], "silhouette_lock": "round barrel body", "screen_direction_default": "any"},
     "views": ["front", "three_quarter_left", "three_quarter_right"], "expressions": ["neutral", "pleased", "startled", "exhausted", "sad"],
     "visemes": ["REST", "A", "O"], "hands": ["relaxed", "grip", "open", "fist"], "rig": rig(), "evidence": "fictional archetype"},
    {"id": "merchant_sangley_01", "name": "Mercader chino (sangley) — arquetipo para teaser del comercio", "fictional": True, "language": "es-ES",
     "role": "teaser S026 only; respectful, dignified, no ethnic caricature",
     "dna": {"height_heads": 3.0, "head": "oval face, calm intelligent eyes, neat features — caricature through posture/attitude only",
             "hair": "hair in a topknot under a black gauze net cap (Ming-era wangjin)", "facial_hair": "thin neat mustache",
             "costume": "Ming-era long robe (changshan-type, cross-collar) in muted slate blue with dark sash; cloth shoes",
             "accessories": "bolt of silk held in both hands", "palette": ["#667783", "#302722", "#E8DCC0", "#B49A56"],
             "silhouette_lock": "long robe column + net cap", "screen_direction_default": "looks LEFT toward the silver"},
     "views": ["three_quarter_left"], "expressions": ["neutral", "pleased", "smug"], "visemes": ["REST"], "hands": ["hold_object"],
     "rig": rig(), "evidence": "fictional archetype; Ming 16th-c. merchant dress — VERIFY costume refs (no Qing queue!)"},
]

# ---------------------------------------------------------------- assets
A = []
def asset(id, type, transparent=True, pivot=(0.5, 0.5), size=None, src=(), note="", reuse="", prompt_key=None):
    A.append({"id": id, "type": type, "status": "planned", "path": None, "transparent": transparent,
              "source_ids": list(src), "pivot": list(pivot), "size_px": size, "version": 1,
              "historical_note": note, "reuse": reuse, "prompt_ref": prompt_key})

# backgrounds / environments
asset("paper_01", "background", False, size=[2208, 1242], note="neutral parchment stage, 15% overscan", reuse="all narrator/gag/explainer scenes", prompt_key="D")
asset("pacific_map_base_01", "background", False, size=[2400, 1350], src=["SRC01"], note="Pacific from Moluccas/Philippines to New Spain; coastlines from a modern projection traced, NO borders, NO labels", reuse="S006-S014,S022-S023,S025-S026", prompt_key="G")
asset("cebu_shore_1565_bg_01", "background", False, size=[2304, 1296], src=["SRC01"], note="sky + distant hills + sea, early morning (dawn)", reuse="S001-S002", prompt_key="D")
asset("cebu_shore_1565_mid_01", "background", True, size=[2304, 1296], src=["SRC01"], note="beach, palisade of the first Spanish camp (wood), palm trees; nao San Pedro anchored", reuse="S001-S002,S025", prompt_key="D")
asset("cebu_shore_1565_fg_01", "foreground", True, size=[2304, 1296], note="foreground palm fronds + beached small boat, framing left", reuse="S002", prompt_key="D")
asset("ship_deck_nao_01", "background", False, size=[2304, 1296], note="main deck of a mid-16th-c. Spanish nao: mainmast base, capstan, coiled ropes, sloped deck, rail; sea behind", reuse="S001,S011", prompt_key="D")
asset("storm_sea_bg_01", "background", False, size=[2304, 1296], note="North Pacific storm sky, dark slate waves (stylized, no gore)", reuse="S011", prompt_key="D")
asset("cabin_night_01", "background", False, size=[2208, 1242], note="cramped stern cabin, oak beams, small leaded window with moonlight, table with chart; candle light", reuse="S025, chapter 2", prompt_key="D")
asset("convent_cloister_mexico_01", "background", False, size=[2208, 1242], note="simple 16th-c. Augustinian cloister in New Spain: whitewashed arches, stone, small garden; VERIFY early colonial architecture", reuse="S018-S020", prompt_key="D")
asset("moluccas_shore_flash_01", "background", False, size=[2208, 1242], note="Moluccan island shore with clove trees and volcano silhouette (Ternate/Tidore type), warm sepia flashback tint", reuse="S017", prompt_key="D")
asset("archive_desk_01", "background", False, size=[2208, 1242], note="overhead wooden desk, paper stack, inkpot", reuse="S019", prompt_key="D")
# rigs
for v in VIEWS5:
    asset(f"narrator_01_{v}", "rig", pivot=(0.5, 0.97), size=[900, 1500], reuse="all presenter shots", prompt_key="A/B")
    asset(f"urdaneta_01_{v}", "rig", pivot=(0.5, 0.97), size=[900, 1550], src=["SRC05"], note="interpretive", reuse="whole episode", prompt_key="A/B")
for v in ["front", "three_quarter_left", "three_quarter_right", "profile"]:
    asset(f"legazpi_01_{v}", "rig", pivot=(0.5, 0.97), size=[950, 1450], src=["SRC01"], note="interpretive", reuse="whole episode", prompt_key="A/B")
asset("urdaneta_young_01_three_quarter_right", "rig", pivot=(0.5, 0.97), size=[900, 1550], note="flashback variant", prompt_key="A/B")
for s in ["sailor_a_01", "sailor_b_01"]:
    for v in ["front", "three_quarter_left", "three_quarter_right"]:
        asset(f"{s}_{v}", "rig", pivot=(0.5, 0.97), size=[800, 1300], reuse="crowds, gags", prompt_key="A/B")
asset("merchant_sangley_01_three_quarter_left", "rig", pivot=(0.5, 0.97), size=[900, 1450], note="Ming dress verify", prompt_key="A/B")
for c in ["narrator_01", "urdaneta_01", "legazpi_01"]:
    asset(f"{c}_face_pack", "rig_parts", size=[600, 600], note="expressions + Spanish visemes, registered to same anchor", prompt_key="C")
    asset(f"{c}_hand_pack", "rig_parts", size=[300, 300], note="hand sheet", prompt_key="B")
# props
props = [
    ("hourglass_ampolleta_01", "ship's half-hour sand glass (ampolleta) in wooden frame", [0.5, 0.5], "S001"),
    ("logbook_urdaneta_01", "leather-bound log book, open & closed states (separate)", [0.5, 0.9], "S001,S025"),
    ("quill_01", "goose quill", [0.1, 0.9], "S025"),
    ("inkpot_01", "ceramic inkpot", [0.5, 1.0], "S019,S025"),
    ("astrolabe_nautical_01", "brass mariner's astrolabe (open ring type, 16th c.)", [0.5, 0.05], "S016,S025"),
    ("cross_staff_ballestilla_01", "wooden cross-staff (ballestilla)", [0.1, 0.5], "S016"),
    ("mooring_rope_01", "thick hemp rope coil + taut segment", [0.5, 0.5], "S001,S002"),
    ("ship_nao_side_01", "mid-16th-c. Spanish nao side view, two/three masts, square sails, no flag text", [0.5, 0.85], "S002,S026"),
    ("ship_trinidad_side_01", "Trinidad (Magellan fleet nao) side view, battered sails", [0.5, 0.85], "S010,S011"),
    ("ship_icon_map_01", "small stylized ship icon for maps (top/side mix)", [0.5, 0.7], "maps"),
    ("royal_letter_cedula_01", "folded 16th-c. royal paper letter, blank (text added in comp), with ribbon", [0.5, 0.5], "S019,S020"),
    ("wax_seal_red_01", "plain red wax seal, generic crown impression (no specific arms until verified)", [0.5, 0.5], "S019"),
    ("clove_branch_01", "clove branch with buds", [0.15, 0.85], "S017"),
    ("sailor_cap_red_01", "red knitted sailor cap (separate for swap gag)", [0.5, 0.9], "S018"),
    ("baston_mando_01", "dark wooden command baton with gilt cap", [0.5, 0.5], "S021"),
    ("candle_holder_01", "brass candlestick with lit tallow candle (flame as separate layer)", [0.5, 1.0], "S025"),
    ("sea_chart_blank_01", "16th-c. sea chart sheet with rhumb lines, coastline sketch, NO lettering", [0.5, 0.5], "S016,S025"),
    ("silver_coin_8_reales_01", "Spanish silver 8-real coin (real de a ocho) — VERIFY design for 1560s Mexico mint", [0.5, 0.5], "S026"),
    ("silk_bolt_01", "rolled bolt of red-gold silk", [0.5, 0.5], "S026"),
    ("porcelain_jar_ming_01", "blue-and-white Ming porcelain jar (Jiajing/Wanli style) — VERIFY", [0.5, 1.0], "S026"),
    ("water_barrel_01", "wooden water barrel", [0.5, 1.0], "S011,S027"),
]
for pid, desc, pv, use in props:
    asset(pid, "prop", pivot=pv, size=[512, 512], note=desc, reuse=use, prompt_key="E")
# graphics
graphics = ["title_scroll_01", "nameplate_frame_01", "date_stamp_frame_01", "question_mark_01", "ink_cross_01", "wind_arrow_01",
            "route_line_brush_01", "map_pin_01", "timeline_bar_01", "flowchart_box_01", "slope_ramp_01", "sweat_drop_01",
            "motion_lines_01", "compass_rose_01", "check_mark_01", "ink_wipe_01", "paper_wipe_01", "wind_puff_face_01",
            "dust_puff_01", "spark_star_01"]
for g in graphics:
    asset(g, "graphic", size=[1024, 512], prompt_key="H")
asset("focus_mask_proc", "procedural", note="compositor-generated vignette mask, no image needed")
asset("candle_flame_proc", "procedural", note="2-frame flicker drawn in compositor")
ASSET_IDS = {a["id"] for a in A}

# ---------------------------------------------------------------- scenes
def L(id, asset_id, z, x, y, pose=None, scale=1.0, parallax=None, flip=False):
    d = {"id": id, "asset_id": asset_id, "z": z, "position": [x, y], "scale": scale}
    if pose: d["pose"] = pose
    if parallax is not None: d["parallax"] = parallax
    if flip: d["flip_x"] = True
    return d

def T(id, text, z=90, x=0.5, y=0.2, style="label"):
    return {"id": id, "asset_id": None, "kind": "text", "text_es": text, "style": style, "z": z, "position": [x, y]}

def C(_tg, _pr, s, e, easing="ease_in_out", **p):
    return {"target": _tg, "preset": _pr, "start": s, "end": e, "easing": easing, "parameters": p}

S = []
def scene(**k):
    S.append(k)

# ---- HOOK (first ~10 s: 4 beats)
scene(id="S001", dur=2.5, type="HOOK", text="Cebú, 1 de junio de 1565.", src=["SRC03", "SRC05"], claim="CONFIRMED_MAJORITY (F01)",
      period="1565-06-01", location="Cebú, Filipinas — cubierta de la nao San Pedro", mood="INTRIGUE",
      layers=[L("bg", "ship_deck_nao_01", 0, 0.5, 0.5, parallax=0.3), L("glass", "hourglass_ampolleta_01", 60, 0.42, 0.55, scale=1.6),
              L("hand", "urdaneta_01_hand_pack", 62, 0.42, 0.36, pose="grip"), L("book", "logbook_urdaneta_01", 55, 0.66, 0.68, pose="open"),
              T("date", "CEBÚ · 1 DE JUNIO DE 1565", x=0.72, y=0.18, style="date_stamp")],
      action="Close-up: a weathered hand turns the ship's sand glass; first sand grain falls; the log book snaps shut.",
      beats=[("B01", 0.0, "sand glass already in hand, still"), ("B02", 0.4, "hand flips glass 180°"), ("B03", 1.4, "date stamp slams"), ("B04", 1.9, "log book closes")],
      camera={"preset": "push_in", "zoom_start": 1.0, "zoom_end": 1.06}, trans="hard_cut",
      cues=[C("glass", "prop_rotate", 0.4, 1.0, "ease_in_out", degrees=180, pivot=[0.5, 0.5]), C("hand", "follow_parent", 0.4, 1.0, parent="glass", grip_anchor=[0.5, 0.15]),
            C("date", "date_stamp", 1.4, 1.7, "ease_out", scale_from=1.15, scale_to=1.0), C("book", "pose_swap", 1.9, 2.1, "ease_in", to="closed")],
      sfx=[("wood_creak_small", 0.4), ("sand_trickle_loop", 1.0), ("ink_stamp_thud", 1.4), ("book_slap_leather", 2.05)],
      prompt="Extreme close-up on the deck of a mid-16th-century Spanish nao at dawn, a weathered older man's hand in a black wool sleeve turning a wooden-framed ship's sand glass, a leather log book lying open on a coil of rope, warm low sun, shallow ink-wash sea behind the rail, empty upper-right area for a date stamp.",
      qc=["hand anatomy: 5 fingers, grip contact on glass frame", "date stamp text in comp only"])

scene(id="S002", dur=2.75, type="HOOK", text="Un barco español zarpa rumbo a América.", src=["SRC03"], claim="CONFIRMED", period="1565-06", location="Costa de Cebú",
      mood="DAILY_LIFE",
      layers=[L("sky", "cebu_shore_1565_bg_01", 0, 0.5, 0.5, parallax=0.2), L("shore", "cebu_shore_1565_mid_01", 20, 0.5, 0.55, parallax=0.5),
              L("ship", "ship_nao_side_01", 40, 0.55, 0.52, scale=0.9), L("s_a", "sailor_a_01_three_quarter_right", 50, 0.2, 0.86, pose="wave"),
              L("s_b", "sailor_b_01_three_quarter_right", 51, 0.3, 0.88, pose="wave"), L("fg", "cebu_shore_1565_fg_01", 70, 0.5, 0.5, parallax=1.2)],
      action="Wide: the nao unfurls its sails and glides right; two men on the beach wave; Sailor B waves so hard his cap flies off.",
      beats=[("B01", 0.0, "wide still, sails furled"), ("B02", 0.3, "sails drop open"), ("B03", 0.8, "ship starts moving right"), ("B04", 1.7, "cap flies off Sailor B")],
      camera={"preset": "pan", "direction": "right", "amount": 0.05}, trans="hard_cut",
      cues=[C("ship", "pose_swap", 0.3, 0.5, to="sails_open"), C("ship", "translate", 0.8, 2.75, "ease_in", dx=0.08, dy=0.0),
            C("s_a", "wave_loop", 0.2, 2.6, cycles=3), C("s_b", "wave_loop", 0.3, 1.7, cycles=2), C("s_b", "surprise", 1.7, 2.2, rise_px=8),
            C("s_b", "prop_detach", 1.7, 2.5, "ease_out", prop="headwear", arc_px=[60, -120])],
      sfx=[("sail_canvas_flap", 0.3), ("seagulls_bed", 0.0), ("cartoon_pop_soft", 1.7)],
      prompt="Wide shot of a tropical bay at Cebú in 1565 at dawn, a mid-16th-century Spanish nao with square sails leaving toward the right, a wooden palisade camp and palm trees on the beach, two small Spanish sailors in linen shirts waving from the foreground sand, foreground palm fronds on the left edge.",
      qc=["no flag text or anachronistic flags on ship", "palisade = wooden, not stone fort (stone fort is later)"])

scene(id="S003", dur=2.5, type="HOOK", text="Nadie había conseguido hacer ese viaje.", src=["SRC01"], claim="CONFIRMED (F04) — true at departure date",
      period="1522–1565", location="Mapa del Pacífico", mood="MAP",
      layers=[L("map", "pacific_map_base_01", 0, 0.5, 0.5), L("r1", "route_line_brush_01", 30, 0.35, 0.40), L("r2", "route_line_brush_01", 31, 0.42, 0.33),
              L("r3", "route_line_brush_01", 32, 0.38, 0.55), L("x1", "ink_cross_01", 80, 0.47, 0.37), L("x2", "ink_cross_01", 81, 0.55, 0.30),
              L("x3", "ink_cross_01", 82, 0.50, 0.55)],
      action="Three dashed eastward routes start from Asia and each curls back; a red ink cross slams on each failure.",
      beats=[("B01", 0.0, "routes draw"), ("B02", 0.9, "cross 1"), ("B03", 1.25, "cross 2"), ("B04", 1.6, "cross 3")],
      camera={"preset": "static"}, trans="hard_cut",
      cues=[C("r1", "route_draw", 0.0, 0.9, "ease_out", style="dashed", ends="curl_back"), C("r2", "route_draw", 0.1, 1.0, "ease_out", style="dashed", ends="curl_back"),
            C("r3", "route_draw", 0.2, 1.1, "ease_out", style="dashed", ends="curl_back"),
            C("x1", "ink_cross", 0.9, 1.2, "ease_out"), C("x2", "ink_cross", 1.25, 1.55, "ease_out"), C("x3", "ink_cross", 1.6, 1.9, "ease_out")],
      sfx=[("pen_scratch_fast", 0.0), ("brush_slash", 0.9), ("brush_slash", 1.25), ("brush_slash", 1.6)],
      prompt="(Graphic scene — built in compositor on pacific_map_base_01; no storyboard still required.)",
      qc=["routes are ILLUSTRATIVE, labelled as such in metadata", "no modern borders"])

scene(id="S004", dur=2.5, type="HOOK", text="¿Por qué era tan difícil volver?", src=[], claim="rhetorical question", period="presenter", location="parchment stage", mood="COMEDY",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("host", "narrator_01_three_quarter_right", 50, 0.32, 0.68, pose="stand"),
              L("q", "question_mark_01", 80, 0.68, 0.36, scale=1.3), L("ship_i", "ship_icon_map_01", 60, 0.68, 0.58, scale=0.8)],
      action="Narrator leans in skeptically toward a tiny toy-like ship that tries to sail right and bounces back; a question mark pops.",
      beats=[("B01", 0.0, "narrator leans"), ("B02", 0.6, "tiny ship bumps right, bounces back"), ("B03", 1.5, "question mark pops")],
      camera={"preset": "push_in", "zoom_start": 1.0, "zoom_end": 1.05}, trans="paper_wipe",
      cues=[C("host", "speak", 0.0, 2.3, lip="PENDING_AUDIO"), C("host", "eyebrow_raise", 0.2, 0.55, "ease_out", lift_px=6),
            C("host", "head_tilt", 0.3, 0.8, degrees=7), C("ship_i", "bump_back", 0.6, 1.3, "ease_in_out", dx=0.05),
            C("q", "question_pop", 1.5, 1.95, "ease_out")],
      sfx=[("wood_bonk", 0.95), ("soft_pop", 1.5)],
      prompt="Original narrator from the approved character bible standing on pale aged parchment at left third, leaning forward with one raised eyebrow, looking at an empty space on the right third where a small toy-like ship will be composited.",
      qc=["narrator mouth only on speech"])

# ---- TITLE + PROBLEM
scene(id="S005", dur=3.5, type="EXPLAINER", text="Esta es la historia del tornaviaje.", src=[], claim="framing", period="title", location="parchment stage", mood="EXPOSITION",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("rose", "compass_rose_01", 20, 0.5, 0.5, scale=2.2), L("scroll", "title_scroll_01", 80, 0.5, 0.5, scale=1.3),
              T("title", "EL TORNAVIAJE", x=0.5, y=0.48, style="chapter_heading"), T("sub", "1565", x=0.5, y=0.60, style="date_stamp")],
      action="Compass rose spins slowly behind; the title ribbon unfurls; '1565' stamps underneath.",
      beats=[("B01", 0.0, "paper wipe lands"), ("B02", 0.3, "scroll unfurls"), ("B03", 1.05, "title fades in"), ("B04", 1.6, "1565 stamp")],
      camera={"preset": "push_in", "zoom_start": 1.0, "zoom_end": 1.04}, trans="hard_cut",
      cues=[C("rose", "rotate_loop", 0.0, 3.5, "linear", degrees=25), C("scroll", "title_scroll", 0.3, 1.05, "ease_out"),
            C("title", "fade_in", 1.05, 1.25), C("sub", "date_stamp", 1.6, 1.9, "ease_out", scale_from=1.15, scale_to=1.0)],
      sfx=[("paper_unroll", 0.3), ("ink_stamp_thud", 1.6), ("music_theme_sting", 1.05)],
      prompt="(Graphic scene — compositor.)", qc=["title text in Cinzel/IM Fell, Spanish accent check"])

scene(id="S006", dur=5.0, type="MAP", text="Imagina el Pacífico en el siglo XVI: el océano más grande del planeta.", src=[], claim="general geography",
      period="s. XVI", location="Mapa del Pacífico", mood="MAP",
      layers=[L("map", "pacific_map_base_01", 0, 0.5, 0.5), L("host", "narrator_01_front", 60, 0.12, 0.82, pose="stand", scale=0.55),
              L("pin_asia", "map_pin_01", 70, 0.16, 0.48), L("pin_am", "map_pin_01", 71, 0.88, 0.40),
              T("lbl_asia", "ASIA", x=0.13, y=0.40, style="map_label"), T("lbl_am", "NUEVA ESPAÑA", x=0.86, y=0.32, style="map_label"),
              T("lbl_pac", "OCÉANO PACÍFICO", x=0.52, y=0.52, style="map_label_large")],
      action="Map fades up; a tiny narrator stands in the corner and stretches his arms as wide as possible between the two pins — still not enough.",
      beats=[("B01", 0.0, "map base fades"), ("B02", 0.6, "pins Asia + New Spain"), ("B03", 1.6, "ocean label"), ("B04", 2.6, "narrator stretches arms, strains, gives up")],
      camera={"preset": "pull_out", "zoom_start": 1.08, "zoom_end": 1.0}, trans="hard_cut",
      cues=[C("map", "map_reveal", 0.0, 0.4), C("pin_asia", "map_pin", 0.6, 0.9, "ease_out"), C("pin_am", "map_pin", 0.8, 1.1, "ease_out"),
            C("lbl_asia", "fade_in", 0.75, 0.95), C("lbl_am", "fade_in", 0.95, 1.15), C("lbl_pac", "fade_in", 1.6, 1.9),
            C("host", "arms_stretch_wide", 2.6, 3.6, shoulder_deg=80), C("host", "sigh", 3.8, 4.9)],
      sfx=[("paper_soft", 0.0), ("pin_tick", 0.6), ("pin_tick", 0.8), ("strain_grunt_small", 2.9), ("deflate_whistle", 3.8)],
      prompt="(Map scene — compositor on pacific_map_base_01 + narrator rig.)",
      qc=["labels: ASIA (continent) and NUEVA ESPAÑA (period name) — no modern country borders", "narrator not inside reenactment (presenter layer on map)"])

scene(id="S007", dur=5.5, type="MAP", text="Cerca del ecuador, los vientos alisios soplan casi siempre de este a oeste.", src=["SRC01"], claim="physical geography (trade winds)",
      period="general", location="Mapa del Pacífico", mood="MAP",
      layers=[L("map", "pacific_map_base_01", 0, 0.5, 0.5), L("eq", "route_line_brush_01", 20, 0.5, 0.58), L("w1", "wind_arrow_01", 40, 0.70, 0.52),
              L("w2", "wind_arrow_01", 41, 0.55, 0.60), L("w3", "wind_arrow_01", 42, 0.40, 0.55), L("puff", "wind_puff_face_01", 45, 0.86, 0.56, scale=0.7),
              T("lbl_eq", "ECUADOR", x=0.92, y=0.62, style="map_label"), T("lbl_w", "← ALISIOS", x=0.55, y=0.47, style="map_label")],
      action="Equator line draws; a stylized wind face on the right puffs its cheeks and three wind arrows flow westward in a staggered stream.",
      beats=[("B01", 0.0, "equator dashed line"), ("B02", 1.2, "wind face inhales"), ("B03", 1.8, "arrows stream west"), ("B04", 3.6, "label holds")],
      camera={"preset": "static"}, trans="hard_cut",
      cues=[C("eq", "route_draw", 0.0, 1.0, style="dotted"), C("lbl_eq", "fade_in", 0.8, 1.0), C("puff", "inhale_exhale", 1.2, 2.4),
            C("w1", "arrow_flow_loop", 1.8, 5.5, "linear", direction="west"), C("w2", "arrow_flow_loop", 2.0, 5.5, "linear", direction="west"),
            C("w3", "arrow_flow_loop", 2.2, 5.5, "linear", direction="west"), C("lbl_w", "fade_in", 2.6, 2.9)],
      sfx=[("wind_whoosh_long", 1.8)],
      prompt="(Map scene — compositor.)", qc=["label arrow points WEST (←) ✓", "wind face is a classic cartographic motif, keep tasteful"])

scene(id="S008", dur=3.5, type="COMEDY", text="Ir de América a Asia era como bajar una cuesta.", src=[], claim="metaphor", period="gag", location="parchment stage", mood="COMEDY",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("ramp", "slope_ramp_01", 20, 0.5, 0.62, pose="downhill_to_left"),
              L("ship", "ship_icon_map_01", 50, 0.82, 0.38, scale=1.4), L("s_a", "sailor_a_01_three_quarter_left", 52, 0.82, 0.32, scale=0.35, pose="arms_up"),
              L("lines", "motion_lines_01", 55, 0.6, 0.45)],
      action="The ship sits at the top of a hill drawn on the parchment, then slides down leftwards like a sled; tiny sailor raises both arms in joy.",
      beats=[("B01", 0.0, "ship at top, still (setup)"), ("B02", 0.9, "slides down"), ("B03", 2.2, "lands, small bounce"), ("B04", 2.6, "sailor cheers")],
      camera={"preset": "static"}, trans="hard_cut",
      cues=[C("ship", "translate", 0.9, 2.2, "ease_in", dx=-0.6, dy=0.28), C("s_a", "follow_parent", 0.9, 2.2, parent="ship"),
            C("lines", "fade_in", 1.0, 1.2), C("ship", "settle_bounce", 2.2, 2.55, "ease_out", px=10), C("s_a", "laugh", 2.6, 3.4)],
      sfx=[("slide_whistle_down", 0.9), ("wood_thump_soft", 2.2), ("tiny_cheer", 2.6)],
      prompt="(Gag scene — compositor.)", qc=["direction: America (right) → Asia (left) consistent with map"])

scene(id="S009", dur=4.0, type="COMEDY", text="Volver era como subirla… con el viento en contra.", src=[], claim="metaphor", period="gag", location="parchment stage", mood="COMEDY",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("ramp", "slope_ramp_01", 20, 0.5, 0.62, pose="downhill_to_left"),
              L("ship", "ship_icon_map_01", 50, 0.22, 0.66, scale=1.4, flip=True), L("s_b", "sailor_b_01_three_quarter_right", 52, 0.16, 0.64, pose="push"),
              L("puff", "wind_puff_face_01", 45, 0.86, 0.30, scale=0.8), L("w1", "wind_arrow_01", 46, 0.6, 0.4), L("sweat", "sweat_drop_01", 60, 0.20, 0.55)],
      action="Sailor B pushes the ship uphill, gains a little, then the wind face blows hard and they slide back to the start. Sweat drop.",
      beats=[("B01", 0.0, "push effort"), ("B02", 1.3, "small gain"), ("B03", 1.9, "wind blast"), ("B04", 2.4, "slide back"), ("B05", 3.2, "exhausted slump")],
      camera={"preset": "static"}, trans="hard_cut",
      cues=[C("s_b", "push_loop", 0.0, 1.9, cycles=2), C("ship", "translate", 0.3, 1.3, "ease_out", dx=0.08, dy=-0.04),
            C("puff", "inhale_exhale", 1.5, 2.5), C("w1", "arrow_flow_loop", 1.9, 3.0, "linear", direction="west"),
            C("ship", "translate", 2.4, 3.0, "ease_in", dx=-0.08, dy=0.04), C("s_b", "recoil", 2.4, 3.0),
            C("sweat", "pop_drip", 3.2, 3.8), C("s_b", "pose_swap", 3.2, 3.4, to="exhausted")],
      sfx=[("effort_grunt", 0.2), ("wind_gust_cartoon", 1.9), ("slide_whistle_down", 2.4), ("sad_trombone_short", 3.2)],
      prompt="(Gag scene — compositor.)", qc=["one SFX per gag beat — not every motion"])

scene(id="S010", dur=5.5, type="EXPLAINER", text="En 1522, la nave Trinidad, superviviente de la expedición de Magallanes, lo intentó.", src=["SRC01"], claim="CONFIRMED (F04)",
      period="1522", location="Mapa del Pacífico + barco", mood="MAP",
      layers=[L("map", "pacific_map_base_01", 0, 0.5, 0.5), L("tl", "timeline_bar_01", 75, 0.5, 0.88), T("y1522", "1522", x=0.2, y=0.88, style="timeline_tick"),
              L("ship", "ship_trinidad_side_01", 50, 0.20, 0.55, scale=0.5), L("route", "route_line_brush_01", 30, 0.4, 0.4),
              T("name", "NAVE TRINIDAD", x=0.24, y=0.68, style="map_label")],
      action="Timeline baseline draws at bottom; 1522 milestone lights; the Trinidad leaves the Moluccas and its route arcs north-east (dashed, illustrative).",
      beats=[("B01", 0.0, "timeline draws"), ("B02", 0.6, "1522 tick"), ("B03", 1.4, "ship + nameplate"), ("B04", 2.4, "route arcs NE")],
      camera={"preset": "push_in", "zoom_start": 1.0, "zoom_end": 1.05}, trans="hard_cut",
      cues=[C("tl", "timeline_reveal", 0.0, 0.5), C("y1522", "date_stamp", 0.6, 0.9, "ease_out"), C("ship", "slide_enter", 1.4, 1.9, "ease_out", from_="left"),
            C("name", "fade_in", 1.6, 1.8), C("route", "route_draw", 2.4, 4.4, "ease_in_out", style="dashed"), C("ship", "follow_path", 2.4, 4.4, path="route")],
      sfx=[("pen_scratch", 0.0), ("ink_stamp_thud", 0.6), ("wood_creak_ship", 1.4), ("sea_wash", 2.4)],
      prompt="Side view of a battered early 16th-century Spanish nao (the Trinidad) with patched square sails, isolated, no flags with text.",
      qc=["route marked ILLUSTRATIVE (exact track uncertain)"])

scene(id="S011", dur=4.5, type="REENACTMENT", text="Tormentas, hambre y escorbuto la obligaron a dar la vuelta.", src=["SRC01"], claim="CONFIRMED (F04)",
      period="1522", location="Pacífico Norte — cubierta", mood="CONFLICT",
      layers=[L("bg", "storm_sea_bg_01", 0, 0.5, 0.5, parallax=0.25), L("deck", "ship_deck_nao_01", 20, 0.5, 0.6, parallax=0.8),
              L("s_a", "sailor_a_01_front", 50, 0.38, 0.74, pose="cling_rope"), L("s_b", "sailor_b_01_three_quarter_left", 51, 0.62, 0.76, pose="sit_exhausted"),
              L("barrel", "water_barrel_01", 55, 0.72, 0.80), L("arrow", "route_line_brush_01", 80, 0.5, 0.25, pose="u_turn_arrow")],
      action="Storm: deck tilts; Sailor A clings to a rope; Sailor B sits exhausted and tips an EMPTY water barrel (one drop falls); a big curved U-turn arrow draws over the scene.",
      beats=[("B01", 0.0, "deck tilt + rain lines"), ("B02", 1.3, "B tips empty barrel, single drop"), ("B03", 2.4, "A's knees buckle (exhausted)"), ("B04", 3.2, "U-turn arrow draws")],
      camera={"preset": "roll_sway", "degrees": 2.5, "period_s": 2.2}, trans="ink_wipe",
      cues=[C("deck", "rock_loop", 0.0, 4.5, "ease_in_out", degrees=3, period=2.2), C("s_a", "grip_hold", 0.0, 2.4, anchor="rope"),
            C("s_b", "prop_tilt", 1.3, 2.1, prop="barrel", degrees=-35), C("s_a", "sigh", 2.4, 3.4), C("arrow", "route_draw", 3.2, 4.2, "ease_out")],
      sfx=[("storm_bed", 0.0), ("wave_crash", 0.4), ("single_drip", 1.9), ("brush_slash", 3.2)],
      prompt="Stormy North Pacific in 1522, the sloped main deck of a battered Spanish nao, one thin sailor gripping a taut rope, a stout bearded sailor sitting exhausted beside a wooden water barrel, slate-grey waves and rain streaks, restrained non-graphic depiction of hardship, empty upper area for a graphic arrow.",
      qc=["scurvy shown SYMBOLICALLY (fatigue, pale tint) — no gore", "keep grip contact on rope through roll"])

scene(id="S012", dur=7.0, type="EXPLAINER", text="Siguieron más intentos: en 1528, en 1529, en 1543 y en 1545. Ninguno lo consiguió.", src=["SRC01"], claim="CONFIRMED (F04)",
      period="1528–1545", location="parchment stage — timeline", mood="EXPOSITION",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("tl", "timeline_bar_01", 40, 0.5, 0.55, scale=1.4),
              T("t1", "1522", x=0.14, y=0.62, style="timeline_tick"), T("t2", "1528", x=0.32, y=0.62, style="timeline_tick"),
              T("t3", "1529", x=0.44, y=0.62, style="timeline_tick"), T("t4", "1543", x=0.64, y=0.62, style="timeline_tick"),
              T("t5", "1545", x=0.80, y=0.62, style="timeline_tick"),
              L("sh2", "ship_icon_map_01", 50, 0.32, 0.45, scale=0.6), L("sh3", "ship_icon_map_01", 51, 0.44, 0.45, scale=0.6),
              L("sh4", "ship_icon_map_01", 52, 0.64, 0.45, scale=0.6), L("sh5", "ship_icon_map_01", 53, 0.80, 0.45, scale=0.6),
              L("x", "ink_cross_01", 80, 0.48, 0.48, scale=2.4), T("nope", "0 de 5", x=0.5, y=0.25, style="headline")],
      action="Timeline continues from 1522; each new year pops a little ship that immediately sinks/bounces back; a giant ink cross strikes the whole line; '0 de 5'.",
      beats=[("B01", 0.0, "1522 holds"), ("B02", 0.8, "1528 + ship bounce"), ("B03", 1.8, "1529"), ("B04", 2.8, "1543"), ("B05", 3.8, "1545"), ("B06", 5.0, "giant ink cross + '0 de 5'")],
      camera={"preset": "pan", "direction": "right", "amount": 0.04}, trans="hard_cut",
      cues=[C("tl", "timeline_reveal", 0.0, 0.5), C("t1", "fade_in", 0.0, 0.2),
            C("t2", "date_stamp", 0.8, 1.1), C("sh2", "bump_back", 0.9, 1.5, dx=0.03),
            C("t3", "date_stamp", 1.8, 2.1), C("sh3", "bump_back", 1.9, 2.5, dx=0.03),
            C("t4", "date_stamp", 2.8, 3.1), C("sh4", "bump_back", 2.9, 3.5, dx=0.03),
            C("t5", "date_stamp", 3.8, 4.1), C("sh5", "bump_back", 3.9, 4.5, dx=0.03),
            C("x", "ink_cross", 5.0, 5.4, "ease_out"), C("nope", "question_pop", 5.4, 5.8, "ease_out")],
      sfx=[("ink_stamp_thud", 0.8), ("wood_bonk", 1.2), ("ink_stamp_thud", 1.8), ("wood_bonk", 2.2), ("ink_stamp_thud", 2.8), ("wood_bonk", 3.2),
           ("ink_stamp_thud", 3.8), ("wood_bonk", 4.2), ("brush_slash_heavy", 5.0)],
      prompt="(Explainer — compositor.)", qc=["'0 de 5' counts 1522+1528+1529+1543+1545 = 5 attempts ✓", "Saavedra 1528/1529 = same ship two attempts — say so in metadata"])

scene(id="S013", dur=5.0, type="NARRATOR", text="España podía llegar a Asia… pero no sabía cómo volver.", src=[], claim="synthesis", period="presenter", location="parchment stage",
      mood="EXPOSITION",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("host", "narrator_01_three_quarter_left", 50, 0.70, 0.68),
              L("arrow_go", "route_line_brush_01", 40, 0.30, 0.38), L("ok", "check_mark_01", 60, 0.12, 0.38),
              L("arrow_back", "route_line_brush_01", 41, 0.30, 0.58), L("q", "question_mark_01", 61, 0.50, 0.58, scale=0.8)],
      action="Narrator on right third draws two arrows in the air: the left-pointing one earns a check; the right-pointing one fizzles into a question mark. Narrator shrugs.",
      beats=[("B01", 0.0, "narrator points"), ("B02", 0.5, "'go' arrow + check"), ("B03", 2.3, "'back' arrow fizzles"), ("B04", 2.9, "question mark"), ("B05", 3.4, "shrug")],
      camera={"preset": "static"}, trans="hard_cut",
      cues=[C("host", "speak", 0.0, 4.6, lip="PENDING_AUDIO"), C("host", "point", 0.0, 0.6, target="arrow_go"),
            C("arrow_go", "route_draw", 0.5, 1.2, direction="west"), C("ok", "question_pop", 1.2, 1.6),
            C("arrow_back", "route_draw_fail", 2.3, 2.9, direction="east", stop_at=0.6), C("q", "question_pop", 2.9, 3.3),
            C("host", "shrug", 3.4, 4.3)],
      sfx=[("pen_scratch", 0.5), ("ding_soft", 1.2), ("fizzle", 2.6), ("soft_pop", 2.9)],
      prompt="Original narrator on pale parchment at right third in three-quarter view facing left, one hand pointing at empty left area reserved for arrows, mildly amused expression.",
      qc=[])

scene(id="S014", dur=5.0, type="EXPLAINER", text="Y sin ruta de regreso no había comercio, ni refuerzos, ni noticias.", src=[], claim="reasoned consequence",
      period="1520s–1560s", location="parchment stage — flowchart", mood="EXPOSITION",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("b1", "flowchart_box_01", 40, 0.22, 0.5), L("b2", "flowchart_box_01", 41, 0.5, 0.5),
              L("b3", "flowchart_box_01", 42, 0.78, 0.5), L("i1", "silk_bolt_01", 50, 0.22, 0.46, scale=0.6), L("i2", "ship_icon_map_01", 51, 0.5, 0.46, scale=0.6),
              L("i3", "royal_letter_cedula_01", 52, 0.78, 0.46, scale=0.5), T("l1", "COMERCIO", x=0.22, y=0.64), T("l2", "REFUERZOS", x=0.5, y=0.64),
              T("l3", "NOTICIAS", x=0.78, y=0.64), L("x1", "ink_cross_01", 80, 0.22, 0.5), L("x2", "ink_cross_01", 81, 0.5, 0.5), L("x3", "ink_cross_01", 82, 0.78, 0.5)],
      action="Three cards (goods / ships / letters) appear in sync with the words, each crossed out in rhythm.",
      beats=[("B01", 1.4, "COMERCIO card + cross"), ("B02", 2.6, "REFUERZOS + cross"), ("B03", 3.6, "NOTICIAS + cross"), ("B04", 4.2, "hold")],
      camera={"preset": "static"}, trans="paper_wipe",
      cues=[C("b1", "compare_cards", 1.4, 1.75), C("i1", "fade_in", 1.5, 1.7), C("l1", "fade_in", 1.5, 1.7), C("x1", "ink_cross", 2.0, 2.3),
            C("b2", "compare_cards", 2.6, 2.95), C("i2", "fade_in", 2.7, 2.9), C("l2", "fade_in", 2.7, 2.9), C("x2", "ink_cross", 3.1, 3.4),
            C("b3", "compare_cards", 3.6, 3.95), C("i3", "fade_in", 3.7, 3.9), C("l3", "fade_in", 3.7, 3.9), C("x3", "ink_cross", 4.0, 4.3)],
      sfx=[("card_flip", 1.4), ("brush_slash", 2.0), ("card_flip", 2.6), ("brush_slash", 3.1), ("card_flip", 3.6), ("brush_slash", 4.0)],
      prompt="(Explainer — compositor.)", qc=["text hold ≥2 s for each label? l3 holds 1.3 s → acceptable as triad but verify readability with audio"])

# ---- CHAPTER: EL FRAILE NAVEGANTE
scene(id="S015", dur=3.5, type="EXPLAINER", text="Hasta que entra en escena alguien inesperado.", src=[], claim="framing", period="chapter", location="parchment stage", mood="EXPOSITION",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("scroll", "title_scroll_01", 80, 0.5, 0.45), T("ch", "EL FRAILE NAVEGANTE", x=0.5, y=0.44, style="chapter_heading"),
              L("u_sil", "urdaneta_01_front", 40, 0.5, 0.80, pose="silhouette", scale=0.8)],
      action="Chapter ribbon; below it a black silhouette (Urdaneta's tall habit + tonsure) steps up — identity still hidden.",
      beats=[("B01", 0.0, "paper wipe in"), ("B02", 0.3, "ribbon unfurls"), ("B03", 1.8, "silhouette rises from bottom")],
      camera={"preset": "static"}, trans="hard_cut",
      cues=[C("scroll", "title_scroll", 0.3, 1.0, "ease_out"), C("ch", "fade_in", 1.0, 1.2), C("u_sil", "slide_enter", 1.8, 2.4, "ease_out", from_="bottom")],
      sfx=[("paper_unroll", 0.3), ("mystery_pluck", 1.8)],
      prompt="(Graphic + silhouette — compositor; silhouette = urdaneta_01_front tinted ink.)", qc=[])

scene(id="S016", dur=6.0, type="REENACTMENT", text="Andrés de Urdaneta: marino guipuzcoano, veterano del Pacífico… y fraile agustino.", src=["SRC05"],
      claim="CONFIRMED_TERTIARY (F09)", period="c. 1560", location="parchment stage (portrait introduction)", mood="EXPOSITION",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("urd", "urdaneta_01_three_quarter_right", 50, 0.38, 0.70),
              L("astro", "astrolabe_nautical_01", 55, 0.40, 0.52, scale=0.35), L("chart", "sea_chart_blank_01", 54, 0.30, 0.60, pose="rolled", scale=0.4),
              L("plate", "nameplate_frame_01", 85, 0.72, 0.80), T("nm", "Andrés de Urdaneta", x=0.72, y=0.78, style="nameplate_name"),
              T("role", "c. 1508–1568 · marino y fraile agustino", x=0.72, y=0.84, style="nameplate_role"),
              T("tag1", "Gipuzkoa", x=0.70, y=0.30, style="label"), T("tag2", "Pacífico", x=0.70, y=0.40, style="label"), T("tag3", "agustino", x=0.70, y=0.50, style="label")],
      action="Urdaneta walks in from the left and stops; checks his astrolabe; three tags tick in sync with the three descriptors; on 'fraile agustino' he calmly raises the hood — a beat of surprise.",
      beats=[("B01", 0.0, "walk_in"), ("B02", 1.6, "stops, nameplate"), ("B03", 2.2, "tag Gipuzkoa"), ("B04", 3.2, "tag Pacífico + astrolabe glance"), ("B05", 4.6, "tag agustino + hood up")],
      camera={"preset": "push_in", "zoom_start": 1.0, "zoom_end": 1.05}, trans="hard_cut",
      cues=[C("urd", "walk_in", 0.0, 1.6, "ease_out", from_x=-0.1, to_x=0.38, stride_px=90), C("plate", "nameplate", 1.6, 1.9, "ease_out"),
            C("nm", "fade_in", 1.8, 2.0), C("role", "fade_in", 1.9, 2.1), C("tag1", "fade_in", 2.2, 2.4),
            C("urd", "glance", 3.2, 3.6, target="astro"), C("tag2", "fade_in", 3.2, 3.4),
            C("urd", "pose_swap", 4.6, 4.9, to="hood_up"), C("tag3", "fade_in", 4.6, 4.8), C("urd", "head_nod", 5.1, 5.7, degrees=5)],
      sfx=[("footsteps_sandal", 0.0), ("paper_tick", 2.2), ("brass_clink", 3.2), ("cloth_rustle", 4.6), ("choir_hm_short", 4.7)],
      prompt="Original interpretive cartoon of a tall older Augustinian friar-navigator around 1560: long weathered face, Augustinian tonsure with grey fringe, short trimmed grey beard, black habit with wide sleeves and black leather belt, brass mariner's astrolabe hanging on a cord at his chest, a rolled sea chart under one arm, full figure in three-quarter view walking right on pale parchment, empty right third for a nameplate.",
      qc=["birth year 'c. 1508' — keep 'c.'", "interpretive likeness flagged in metadata"])

scene(id="S017", dur=5.0, type="REENACTMENT", text="De joven había pasado casi diez años en las islas de las Especias.", src=["SRC06"], claim="CONFIRMED_TERTIARY (F09)",
      period="1526–1535", location="Molucas (flashback)", mood="DAILY_LIFE",
      layers=[L("bg", "moluccas_shore_flash_01", 0, 0.5, 0.5, parallax=0.3), L("young", "urdaneta_young_01_three_quarter_right", 50, 0.45, 0.72),
              L("clove", "clove_branch_01", 55, 0.50, 0.55, scale=0.5), L("old", "urdaneta_01_three_quarter_right", 60, 0.12, 0.80, scale=0.55, pose="arms_folded"),
              T("yrs", "≈ 10 AÑOS", x=0.78, y=0.22, style="headline"), L("stamp", "date_stamp_frame_01", 85, 0.78, 0.22)],
      action="Sepia flashback: young Urdaneta sniffs a clove branch and sneezes; old Urdaneta in the corner (presenter-style inset of memory) nods nostalgically. '≈ 10 AÑOS' stamp.",
      beats=[("B01", 0.0, "sepia ripple in"), ("B02", 0.8, "young sniffs clove"), ("B03", 1.8, "sneeze"), ("B04", 2.6, "old Urdaneta smiles/nods"), ("B05", 3.2, "≈10 años stamp")],
      camera={"preset": "pan", "direction": "left", "amount": 0.03}, trans="ink_wipe",
      cues=[C("young", "prop_raise_to_face", 0.8, 1.5, prop="clove"), C("young", "sneeze", 1.8, 2.4, rise_px=10),
            C("old", "head_nod", 2.6, 3.2, degrees=5), C("old", "expression_swap", 2.6, 2.8, to="pleased"),
            C("stamp", "date_stamp", 3.2, 3.5), C("yrs", "fade_in", 3.3, 3.5)],
      sfx=[("tropical_birds_bed", 0.0), ("sniff", 0.9), ("sneeze_cartoon", 1.9), ("ink_stamp_thud", 3.2)],
      prompt="Sepia-tinted flashback of a Moluccan island shore in the late 1520s: clove trees, a volcano silhouette, warm haze; a young Spanish sailor in a red knitted cap and linen shirt holding a clove branch up to his nose, same face geometry as the older Urdaneta design but young, full figure three-quarter right.",
      qc=["'casi diez años' ≈1526–1535; confirm in secondary source", "old Urdaneta inset = memory device, keep scale small"])

scene(id="S018", dur=4.0, type="COMEDY", text="Después cambió el mar por un convento en México.", src=["SRC05"], claim="CONFIRMED_TERTIARY (F09)",
      period="c. 1553", location="Claustro agustino, Ciudad de México", mood="COMEDY",
      layers=[L("bg", "convent_cloister_mexico_01", 0, 0.5, 0.5), L("urd", "urdaneta_01_front", 50, 0.5, 0.72, pose="stand"),
              L("cap", "sailor_cap_red_01", 60, 0.5, 0.34), L("dust", "dust_puff_01", 65, 0.5, 0.32)],
      action="Urdaneta (now in habit) still wears the red sailor cap; he takes it off, looks at it, sighs, and hangs it on a peg; cut-out 'pop' and he stands serene, hands folded.",
      beats=[("B01", 0.0, "cap on habit — visual contradiction"), ("B02", 0.9, "removes cap"), ("B03", 1.7, "looks at it, sigh"), ("B04", 2.8, "hangs it, hands folded, serene")],
      camera={"preset": "static"}, trans="hard_cut",
      cues=[C("urd", "prop_pickup", 0.9, 1.5, prop="cap"), C("urd", "sigh", 1.7, 2.7), C("urd", "prop_place", 2.8, 3.3, prop="cap", to=[0.80, 0.40]),
            C("dust", "fade_in", 3.2, 3.4), C("urd", "pose_swap", 3.3, 3.5, to="hands_folded")],
      sfx=[("church_bell_far", 0.0), ("cloth_rustle", 0.9), ("sigh_breath", 1.8), ("wood_tap", 3.2)],
      prompt="Simple whitewashed 16th-century Augustinian cloister in New Spain, stone arches, small garden, a wooden peg on a wall at right, calm daylight, clean empty space centre for a standing friar.",
      qc=["year of profession c. 1552–1553 not spoken; fine", "VERIFY early colonial cloister look (no later baroque)"])

scene(id="S019", dur=5.5, type="ARCHIVAL", text="Pero hacia 1559, Felipe II ordenó una nueva expedición a las islas del poniente…", src=["SRC01", "SRC04"],
      claim="PARTIAL (F05) — year to verify", period="c. 1559", location="mesa de archivo", mood="ARCHIVAL",
      layers=[L("bg", "archive_desk_01", 0, 0.5, 0.5), L("letter", "royal_letter_cedula_01", 50, 0.5, 0.52, scale=1.6), L("seal", "wax_seal_red_01", 55, 0.5, 0.74),
              L("ink", "inkpot_01", 30, 0.86, 0.30), T("doc", "Real orden de Felipe II (c. 1559)", x=0.5, y=0.12, style="source_tag"),
              T("hl", "«…islas del poniente…»", x=0.5, y=0.48, style="document_highlight")],
      action="The folded royal letter slides onto the desk, the seal cracks, the letter unfolds and one phrase is highlighted (paraphrase label, not a quote).",
      beats=[("B01", 0.0, "letter slides in"), ("B02", 1.0, "seal cracks"), ("B03", 1.6, "unfolds"), ("B04", 3.0, "highlight phrase + source tag")],
      camera={"preset": "push_in", "zoom_start": 1.0, "zoom_end": 1.08}, trans="hard_cut",
      cues=[C("letter", "document_reveal", 0.0, 0.4, "ease_out"), C("seal", "crack_split", 1.0, 1.3), C("letter", "pose_swap", 1.6, 1.9, to="unfolded"),
            C("hl", "fade_in", 3.0, 3.3), C("doc", "fade_in", 3.0, 3.2)],
      sfx=[("paper_slide", 0.0), ("wax_crack", 1.0), ("paper_unfold", 1.6), ("royal_fanfare_tiny", 3.0)],
      prompt="Overhead view of a dark oak desk with a folded 16th-century royal paper letter tied with a ribbon and a plain red wax seal, inkpot in the top-right corner, warm light, no lettering on the paper.",
      qc=["'islas del poniente' used as period paraphrase; if not in source document, change hl style to plain label without «» (do NOT fake a quote)",
          "seal = generic crown, not specific royal arms"])

scene(id="S020", dur=4.0, type="REENACTMENT", text="…y quiso que Urdaneta fuera en ella.", src=["SRC01"], claim="CONFIRMED (F05 core)", period="c. 1559–1560",
      location="Claustro agustino", mood="COMEDY",
      layers=[L("bg", "convent_cloister_mexico_01", 0, 0.5, 0.5), L("urd", "urdaneta_01_front", 50, 0.5, 0.72, pose="read_letter"),
              L("letter", "royal_letter_cedula_01", 55, 0.5, 0.52, pose="unfolded", scale=0.6), L("cap", "sailor_cap_red_01", 30, 0.80, 0.40)],
      action="Urdaneta reads the letter; eyes track down the page; at his own name his eyebrows shoot up; slowly his eyes slide to the red sailor cap still hanging on the peg.",
      beats=[("B01", 0.0, "reading"), ("B02", 1.3, "startled"), ("B03", 2.2, "glance to cap (hold)"), ("B04", 3.3, "tiny smile")],
      camera={"preset": "push_in", "zoom_start": 1.0, "zoom_end": 1.07}, trans="hard_cut",
      cues=[C("urd", "read_scroll", 0.0, 1.2, prop="letter"), C("urd", "surprise", 1.3, 1.8, rise_px=8), C("urd", "glance", 2.2, 2.6, target="cap"),
            C("urd", "expression_swap", 3.3, 3.5, to="smug")],
      sfx=[("paper_rustle", 0.0), ("violin_pluck_up", 1.3), ("seagull_far", 2.4)],
      prompt="Older Augustinian friar-navigator (locked urdaneta_01 design) standing in a whitewashed cloister reading an unfolded letter held in both hands, eyebrows raised in surprise, a red knitted sailor cap hanging on a wall peg at right.",
      qc=["grip contact both hands on letter edges"])

scene(id="S021", dur=6.5, type="REENACTMENT", text="Urdaneta aceptó, pero no como jefe. El mando fue para otro guipuzcoano: Miguel López de Legazpi.",
      src=["SRC01", "SRC05"], claim="CONFIRMED (F06)", period="1564", location="parchment stage (introduction)", mood="EXPOSITION",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("urd", "urdaneta_01_three_quarter_right", 50, 0.30, 0.70), L("leg", "legazpi_01_three_quarter_left", 51, 0.72, 0.70),
              L("baton", "baston_mando_01", 56, 0.38, 0.58, scale=0.6), L("plate", "nameplate_frame_01", 85, 0.72, 0.90),
              T("nm", "Miguel López de Legazpi", x=0.72, y=0.88, style="nameplate_name"), T("role", "c. 1502–1572 · general de la expedición", x=0.72, y=0.93, style="nameplate_role")],
      action="Urdaneta holds the command baton, shakes his head politely, and hands it across to Legazpi who walks in from the right; baton transfers at contact; Legazpi gives a short bow.",
      beats=[("B01", 0.0, "Urdaneta nods 'yes'"), ("B02", 1.3, "head shake 'not chief'"), ("B03", 2.6, "Legazpi walks in"), ("B04", 3.7, "handover"), ("B05", 4.6, "nameplate + bow")],
      camera={"preset": "static"}, trans="hard_cut",
      cues=[C("urd", "head_nod", 0.0, 0.6, degrees=5), C("urd", "head_shake", 1.3, 2.2, degrees=5), C("leg", "walk_in", 2.6, 3.7, "ease_out", from_x=1.1, to_x=0.62),
            C("urd", "handover", 3.7, 4.5, prop="baton", to="leg", contact_at=4.1), C("leg", "handover", 3.7, 4.5, prop="baton", from_="urd", contact_at=4.1),
            C("plate", "nameplate", 4.6, 4.9), C("nm", "fade_in", 4.8, 5.0), C("role", "fade_in", 4.9, 5.1), C("leg", "bow", 5.2, 6.2, degrees=18)],
      sfx=[("footsteps_boots", 2.6), ("wood_tap", 4.1), ("paper_tick", 4.6)],
      prompt="Two-shot on pale parchment: left, the older Augustinian friar-navigator (urdaneta_01) in three-quarter right, holding out a dark wooden command baton with a gilt cap; right, an older Spanish gentleman of the 1560s (legazpi_01): white pointed beard, black doublet, small white ruff, black short cape, gold chain, sword at left hip, three-quarter left, reaching for the baton.",
      qc=["handover: grip anchors coincide at 4.1 s, reparent baton", "Legazpi lifespan 'c.'", "both are guipuzcoanos ✓"])

scene(id="S022", dur=6.0, type="MAP", text="En noviembre de 1564, la flota zarpó del puerto de la Navidad, en la costa del Pacífico de Nueva España.", src=["SRC02"],
      claim="DISPUTED_DETAIL (F07) — day and ship count avoided", period="1564-11", location="Mapa del Pacífico", mood="MAP",
      layers=[L("map", "pacific_map_base_01", 0, 0.5, 0.5), L("pin", "map_pin_01", 70, 0.86, 0.42), T("lbl", "Puerto de la Navidad", x=0.84, y=0.35, style="map_label"),
              L("fleet", "ship_icon_map_01", 60, 0.86, 0.46, scale=0.7), L("route", "route_line_brush_01", 40, 0.6, 0.55),
              L("stamp", "date_stamp_frame_01", 85, 0.20, 0.15), T("date", "NOVIEMBRE 1564", x=0.20, y=0.15, style="date_stamp")],
      action="Map zooms to the Mexican Pacific coast; pin 'Puerto de la Navidad'; the fleet icon sets off west and the camera follows it out to sea.",
      beats=[("B01", 0.0, "map_zoom to New Spain coast"), ("B02", 1.0, "pin + label"), ("B03", 2.0, "date stamp"), ("B04", 2.8, "fleet departs, route draws")],
      camera={"preset": "map_zoom", "from": [0.5, 0.5, 1.0], "to": [0.8, 0.45, 1.6], "then_follow": "fleet"}, trans="hard_cut",
      cues=[C("map", "map_zoom", 0.0, 1.0, "ease_in_out"), C("pin", "map_pin", 1.0, 1.3, "ease_out"), C("lbl", "fade_in", 1.1, 1.3),
            C("stamp", "date_stamp", 2.0, 2.3), C("date", "fade_in", 2.0, 2.2),
            C("route", "route_draw", 2.8, 5.8, "ease_in_out", style="solid", direction="west"), C("fleet", "follow_path", 2.8, 5.8, path="route")],
      sfx=[("pin_tick", 1.0), ("ink_stamp_thud", 2.0), ("sails_whoosh", 2.8)],
      prompt="(Map scene — compositor.)", qc=["Navidad = Barra de Navidad, Jalisco — verify coastline position", "route ILLUSTRATIVE"])

scene(id="S023", dur=5.5, type="MAP", text="La ida fue lo fácil: los alisios los llevaron hasta Filipinas en unos tres meses.", src=["SRC01"], claim="UNVERIFIED (F08) — check before VO",
      period="1564-11 → 1565-02", location="Mapa del Pacífico", mood="MAP",
      layers=[L("map", "pacific_map_base_01", 0, 0.5, 0.5), L("route", "route_line_brush_01", 40, 0.5, 0.58), L("fleet", "ship_icon_map_01", 60, 0.7, 0.58, scale=0.7),
              L("w1", "wind_arrow_01", 45, 0.55, 0.65), L("pin", "map_pin_01", 70, 0.16, 0.50), T("lbl", "FILIPINAS", x=0.15, y=0.43, style="map_label"),
              T("days", "≈ 3 MESES", x=0.5, y=0.25, style="headline"), L("s_a", "sailor_a_01_three_quarter_left", 62, 0.7, 0.53, scale=0.25, pose="lounge")],
      action="Wind arrows push the fleet smoothly west; the tiny sailor lounges on deck with hands behind his head; Philippines pin; '≈ 3 MESES'.",
      beats=[("B01", 0.0, "fleet cruising"), ("B02", 1.2, "sailor lounges"), ("B03", 3.4, "pin Filipinas"), ("B04", 3.9, "≈3 meses")],
      camera={"preset": "pan", "direction": "left", "amount": 0.06}, trans="hard_cut",
      cues=[C("route", "route_draw", 0.0, 3.4, "linear", direction="west"), C("fleet", "follow_path", 0.0, 3.4, "linear", path="route"),
            C("s_a", "follow_parent", 0.0, 3.4, parent="fleet"), C("w1", "arrow_flow_loop", 0.0, 3.4, "linear", direction="west"),
            C("s_a", "pose_swap", 1.2, 1.4, to="lounge_hands_behind_head"), C("pin", "map_pin", 3.4, 3.7), C("lbl", "fade_in", 3.5, 3.7),
            C("days", "counter", 3.9, 4.6, from_=0, to=3, unit="meses", approx=True)],
      sfx=[("calm_sea_bed", 0.0), ("content_hum", 1.2), ("pin_tick", 3.4)],
      prompt="(Map scene — compositor.)", qc=["F08 unverified — keep 'unos' and '≈'"])

scene(id="S024", dur=3.5, type="NARRATOR", text="Lo difícil era volver.", src=[], claim="framing", period="presenter", location="parchment stage", mood="INTRIGUE",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("host", "narrator_01_front", 50, 0.5, 0.70), L("mask", "focus_mask_proc", 85, 0.5, 0.5)],
      action="Hard cut to a closer narrator; silence; he says the line flatly, then a slow ominous push-in while the paper edges darken.",
      beats=[("B01", 0.0, "stillness 0.4 s"), ("B02", 0.4, "line delivered"), ("B03", 1.6, "slow push + vignette")],
      camera={"preset": "push_in", "zoom_start": 1.0, "zoom_end": 1.09}, trans="ink_wipe",
      cues=[C("host", "speak", 0.4, 1.5, lip="PENDING_AUDIO"), C("host", "expression_swap", 1.5, 1.7, to="concerned"),
            C("mask", "focus_mask", 1.6, 3.5, "ease_in", strength=0.25)],
      sfx=[("low_drum_hit", 1.5)],
      prompt="Original narrator, medium close-up front view on parchment, serious concerned expression, centred.",
      qc=["centre composition count: S024 + S015 + S018 — ok (not consecutive)"])

scene(id="S025", dur=6.5, type="REENACTMENT", text="Y Urdaneta tenía una idea arriesgada: para ir al este… primero había que subir hacia el norte.", src=["SRC03", "SRC05"],
      claim="CONFIRMED (F03)", period="1565 (Cebú, antes de zarpar)", location="Camarote de popa, de noche", mood="INTRIGUE",
      layers=[L("bg", "cabin_night_01", 0, 0.5, 0.5), L("chart", "sea_chart_blank_01", 30, 0.5, 0.66, pose="flat", scale=1.4),
              L("candle", "candle_holder_01", 35, 0.82, 0.58), L("flame", "candle_flame_proc", 36, 0.82, 0.48),
              L("urd", "urdaneta_01_three_quarter_right", 50, 0.28, 0.72, pose="lean_table"), L("leg", "legazpi_01_three_quarter_left", 48, 0.70, 0.70),
              L("s_b", "sailor_b_01_three_quarter_left", 45, 0.88, 0.74, scale=0.9), L("route", "route_line_brush_01", 40, 0.5, 0.60, pose="hook_north_then_east"),
              L("rose", "compass_rose_01", 38, 0.15, 0.40, scale=0.5)],
      action="Candle-lit cabin: Urdaneta traces a finger on the chart — first straight up (north), the others lean in, confused; then he sweeps east; Legazpi raises an eyebrow; Sailor B looks at his own hand comparing directions and turns his head the wrong way.",
      beats=[("B01", 0.0, "candle flicker, all look at chart"), ("B02", 1.6, "finger goes NORTH"), ("B03", 2.6, "listeners recoil/skeptical"), ("B04", 4.0, "finger sweeps EAST"), ("B05", 4.8, "Sailor B confused gag")],
      camera={"preset": "push_in", "zoom_start": 1.0, "zoom_end": 1.06}, trans="hard_cut",
      cues=[C("flame", "flicker_loop", 0.0, 6.5, "linear"), C("urd", "point", 1.4, 2.0, target="chart"),
            C("route", "route_draw", 1.6, 2.6, "ease_out", segment="north"), C("leg", "eyebrow_raise", 2.6, 3.0, lift_px=6), C("s_b", "recoil", 2.6, 3.2),
            C("route", "route_draw", 4.0, 5.0, "ease_out", segment="east"), C("urd", "glance", 4.0, 4.4, target="leg"),
            C("s_b", "head_turn_wrong_way", 4.8, 5.6), C("leg", "think", 5.0, 6.4)],
      sfx=[("night_waves_hull", 0.0), ("finger_drag_paper", 1.6), ("violin_pluck_question", 2.6), ("finger_drag_paper", 4.0), ("comic_tick", 4.8)],
      prompt="Candle-lit cramped stern cabin of a 16th-century Spanish nao at night, oak beams, small leaded window with moonlight, a large sea chart without lettering spread on a table; the older Augustinian friar-navigator (urdaneta_01) leaning over the chart pointing upward on it; the older Spanish gentleman with white pointed beard and small ruff (legazpi_01) on the right raising one eyebrow; a stout bearded sailor in the background.",
      qc=["Legazpi stayed in Cebú — this is a pre-departure planning scene (interpretive staging), label INTERPRETIVE", "chart: no fake place names"])

scene(id="S026", dur=6.0, type="RESOLUTION", text="Esa idea abriría una ruta que uniría Asia y América durante 250 años.", src=["SRC07"], claim="CONFIRMED_TERTIARY (F10)",
      period="1565–1815", location="Mapa del Pacífico — teaser", mood="MAP",
      layers=[L("map", "pacific_map_base_01", 0, 0.5, 0.5), L("route", "route_line_brush_01", 40, 0.5, 0.45, pose="full_galleon_loop"),
              L("ship", "ship_nao_side_01", 60, 0.3, 0.32, scale=0.35), L("coin", "silver_coin_8_reales_01", 70, 0.82, 0.62, scale=0.4),
              L("silk", "silk_bolt_01", 71, 0.16, 0.66, scale=0.5), L("jar", "porcelain_jar_ming_01", 72, 0.24, 0.70, scale=0.4),
              L("merch", "merchant_sangley_01_three_quarter_left", 65, 0.10, 0.78, scale=0.5), T("yrs", "1565 – 1815", x=0.5, y=0.14, style="date_stamp")],
      action="The full loop route draws: west along the trade winds, back east along the north. Goods pop along it: silver coins bounce out on the American side, silk and porcelain on the Asian side; a merchant holds silk up proudly. '1565 – 1815'.",
      beats=[("B01", 0.0, "loop route draws"), ("B02", 1.8, "coins bounce"), ("B03", 2.6, "silk + porcelain"), ("B04", 3.4, "merchant smiles"), ("B05", 4.0, "date range")],
      camera={"preset": "pull_out", "zoom_start": 1.06, "zoom_end": 1.0}, trans="hard_cut",
      cues=[C("route", "route_draw", 0.0, 1.8, "ease_in_out"), C("ship", "follow_path", 0.0, 1.8, path="route"),
            C("coin", "coin_drop", 1.8, 2.3, "ease_in"), C("silk", "slide_enter", 2.6, 3.0, "ease_out", from_="left"),
            C("jar", "question_pop", 2.8, 3.2), C("merch", "expression_swap", 3.4, 3.6, to="pleased"),
            C("yrs", "date_stamp", 4.0, 4.3)],
      sfx=[("music_theme_rise", 0.0), ("coin_contact", 2.3), ("cloth_swish", 2.6), ("porcelain_clink", 3.0), ("ink_stamp_thud", 4.0)],
      prompt="Isolated props on transparent background: a Spanish silver 8-real coin, a rolled bolt of red-gold silk, a blue-and-white Ming porcelain jar; and a dignified Ming-era merchant in a slate-blue cross-collar robe and black gauze net cap holding silk, three-quarter left.",
      qc=["route = schematic loop, ILLUSTRATIVE", "coin & porcelain designs to be verified for date", "merchant: no caricature, no Qing queue"])

scene(id="S027", dur=4.5, type="NARRATOR", text="Pero antes, tenían que sobrevivir al viaje de vuelta.", src=[], claim="cliffhanger", period="presenter",
      location="parchment stage", mood="INTRIGUE",
      layers=[L("bg", "paper_01", 0, 0.5, 0.5), L("host", "narrator_01_three_quarter_right", 50, 0.30, 0.70),
              L("ship", "ship_icon_map_01", 60, 0.72, 0.52, scale=1.2), L("barrel", "water_barrel_01", 61, 0.82, 0.62, scale=0.5),
              L("glass", "hourglass_ampolleta_01", 62, 0.62, 0.62, scale=0.6)],
      action="Narrator turns the hourglass (callback to S001); behind it the tiny ship sets off; the water barrel visibly drains; narrator raises an eyebrow to camera. Hold, cut to black.",
      beats=[("B01", 0.0, "narrator reaches for hourglass"), ("B02", 0.8, "flip — callback"), ("B03", 1.8, "ship sets off, barrel level drops"), ("B04", 3.4, "eyebrow to camera, hold")],
      camera={"preset": "static"}, trans="fade_to_black",
      cues=[C("host", "speak", 0.0, 3.2, lip="PENDING_AUDIO"), C("host", "prop_pickup", 0.2, 0.8, prop="glass"), C("glass", "prop_rotate", 0.8, 1.3, degrees=180),
            C("ship", "translate", 1.8, 3.6, "ease_in", dx=0.15, dy=-0.05), C("barrel", "level_drain", 1.8, 3.6, "linear", from_=1.0, to=0.3),
            C("host", "eyebrow_raise", 3.4, 3.8, lift_px=6), C("host", "glance", 3.4, 3.8, target="camera")],
      sfx=[("wood_creak_small", 0.8), ("sand_trickle_loop", 1.3), ("drain_glug", 2.2), ("music_sting_end", 3.6)],
      prompt="Original narrator on pale parchment at left third in three-quarter right view, holding a wooden-framed sand glass, looking slyly at the camera, empty right area for a small ship and barrel.",
      qc=["callback to S001 hourglass ✓"])

# ---------------------------------------------------------------- build + validate
errors, warnings = [], []
t = 0.0
scene_map, timeline, prompts, texts = [], [], [], []
for i, s in enumerate(S, 1):
    start, end = round(t, 3), round(t + s["dur"], 3)
    t = end
    for v in (start, end):
        if abs(v * FPS - round(v * FPS)) > 1e-6:
            errors.append(f"{s['id']}: time {v} not on a {FPS} fps frame")
    layer_ids = set()
    for ly in s["layers"]:
        if ly["id"] in layer_ids: errors.append(f"{s['id']}: duplicate layer id {ly['id']}")
        layer_ids.add(ly["id"])
        if ly.get("asset_id") is not None and ly["asset_id"] not in ASSET_IDS:
            errors.append(f"{s['id']}: undeclared asset {ly['asset_id']}")
    # cues
    seen = {}
    for c in s["cues"]:
        if c["target"] not in layer_ids: errors.append(f"{s['id']}: cue target {c['target']} not a layer")
        if not (0 <= c["start"] < c["end"] <= s["dur"] + 1e-9):
            errors.append(f"{s['id']}: cue {c['target']}/{c['preset']} [{c['start']},{c['end']}) outside scene dur {s['dur']}")
        key = (c["target"], c["preset"])
        for (a, b) in seen.get(key, []):
            if c["start"] < b and a < c["end"]:
                errors.append(f"{s['id']}: overlapping cues on {key}")
        seen.setdefault(key, []).append((c["start"], c["end"]))
        c["parameters"] = {k.rstrip("_"): v for k, v in c["parameters"].items()}
    for sid, at in s["sfx"]:
        if not (0 <= at < s["dur"]): errors.append(f"{s['id']}: sfx {sid} at {at} outside scene")
    for b in s["beats"]:
        if not (0 <= b[1] < s["dur"]): errors.append(f"{s['id']}: beat {b[0]} outside scene")
    texts.append(f"{i}. {s['text']}")
    has_speaking_host = any(c["preset"] == "speak" for c in s["cues"])
    scene_map.append({
        "scene_id": s["id"], "start": start, "end": end, "timing_status": "ESTIMATED",
        "narration_es": s["text"], "scene_type": s["type"], "mood": s["mood"], "period": s["period"], "location": s["location"],
        "source_ids": s["src"], "claim_status": s["claim"],
        "layers": s["layers"],
        "beats": [{"beat_id": b[0], "at": b[1], "visual": b[2]} for b in s["beats"]],
        "primary_action": s["action"],
        "on_screen_text_es": [ly["text_es"] for ly in s["layers"] if ly.get("kind") == "text"] or None,
        "camera": s["camera"], "transition_out": s["trans"], "qc_flags": s["qc"]})
    timeline.append({"scene_id": s["id"], "duration": s["dur"], "cues": s["cues"],
                     "sfx": [{"id": a, "at": b, "status": "planned"} for a, b in s["sfx"]],
                     "lip_sync_status": "PENDING_AUDIO" if has_speaking_host else "OFFSCREEN_NARRATION"})
    prompts.append(f"{s['id']} | {s['prompt']}" + ("" if s["prompt"].startswith("(") else f" Style: {STYLE_LOCK}, {PARCHMENT}. 16:9, no embedded text. Negative: {NEG}."))

# first 10 s beat check
hook_cuts = [x for x in scene_map if x["start"] < 10.0]
if len(hook_cuts) < 4: warnings.append(f"only {len(hook_cuts)} shots in first 10 s")
# consecutive centre composition check
types = [x["scene_type"] for x in scene_map]
for i in range(len(types) - 3):
    if len(set(types[i:i + 4])) == 1 and types[i] != "HOOK": warnings.append(f"4 consecutive {types[i]} scenes at {scene_map[i]['scene_id']}")
used = {ly["asset_id"] for x in scene_map for ly in x["layers"] if ly.get("asset_id")}
unused = sorted(ASSET_IDS - used)

def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

dump("character_bible.json", {"schema_version": "1.0", "status": "planned", "project": PROJECT,
                              "style_lock": STYLE_LOCK, "negative_lock": NEG, "characters": CHARACTERS})
dump("asset_manifest.json", {"schema_version": "1.0", "project": PROJECT, "assets": A,
                             "notes": {"unused_in_pilot_but_planned_for_episode": unused, "all_status": "planned — nothing generated"}})
dump("scene_map.json", {"schema_version": "1.0", "project": PROJECT, "title_es": "El tornaviaje: el fraile que encontró el camino de vuelta",
                        "resolution": [1920, 1080], "fps": FPS, "audio_hz": 48000, "timing_status": "ESTIMATED",
                        "total_duration": round(t, 3), "scenes": scene_map})
dump("animation_timeline.json", {"schema_version": "1.0", "timing_units": "scene_local_seconds", "fps": FPS, "status": "planned", "scenes": timeline})
with open(os.path.join(OUT, "scene_text.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(texts) + "\n")
with open(os.path.join(OUT, "scene_prompts.txt"), "w", encoding="utf-8") as f:
    f.write("\n\n".join(prompts) + "\n")
with open(os.path.join(OUT, "research_ledger.csv"), "w", encoding="utf-8-sig") as f:
    f.write("fact_id;claim_es;source_ids;status;note\n")
    for r in FACTS: f.write(";".join(r) + "\n")
    f.write("\nsource_id;title;url;kind;access\n")
    for s in SOURCES: f.write(";".join([s["id"], s["title"], s["url"], s["kind"], s["access"]]) + "\n")

words = sum(len(s["text"].split()) for s in S)
n_beats = sum(len(s["beats"]) for s in S)
n_cues = sum(len(s["cues"]) for s in S)
print(f"scenes={len(S)} duration={t:.2f}s words={words} wps={words / t:.2f} beats={n_beats} cues={n_cues} assets={len(A)} unused={len(unused)}")
print("first-10s shots:", [x['scene_id'] for x in hook_cuts])
for w in warnings: print("WARN", w)
for e in errors: print("ERROR", e)
sys.exit(1 if errors else 0)

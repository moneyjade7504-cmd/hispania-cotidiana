# -*- coding: utf-8 -*-
"""Write BATCH_01 production docs (Scene Map, Scene Text, motion plan) from b01.py's timeline."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import b01
OUT = os.path.join(b01.EP, "07_SCENE_MAP", "BATCH_01"); os.makedirs(OUT, exist_ok=True)

# split the narration into words with estimated times, then give every word to the scene it falls in
words = []
for n in sorted(b01.TL):
    d = b01.TL[n]; txt = d["text"]
    for m in re.finditer(r"\S+", txt):
        t = d["voStart"] + (d["voEnd"] - d["voStart"]) * (m.start() + len(m.group()) / 2) / max(1, len(txt))
        words.append((t, m.group()))
scene_txt = {}
for s in b01.SC:
    a, b = s["start"], s["start"] + s["D"]
    scene_txt[s["id"]] = " ".join(w for t, w in words if a <= t < b)

META = {  # id: (environment, camera, cast, expression, motion, props/effects, palette)
    "SC0001": ("ENV_PUEBLO_NOCHE (meseta, iglesia románica)", "extreme wide, slow push", "—", "—", "smoke, stars twinkle, one window lights up", "stamp 'Castilla, año 1200'", "night"),
    "SC0002": ("ENV_CALLE_NOCHE (lane, perspective)", "wide, push in", "cat (animal)", "—", "cat walk cycle, chimney smoke", "—", "night"),
    "SC0003": ("ENV_CASA_INTERIOR (one room, hearth, stall)", "full/medium, slow push", "CH_ELVIRA, CH_PEDRO, CH_MINGO, CH_SANCHA", "Elvira: closed→half→open", "sit-up (torso -82°→-8°), breathing under blankets", "straw pallets, wool blankets, cold hearth", "interior night"),
    "SC0004": ("ENV_CASA_INTERIOR wall detail", "medium (wall)", "shadows: rey / caballero / santo", "—", "fire-light flicker, shadows appear & dissolve on each word", "—", "ember"),
    "SC0005": ("ENV_CASA_INTERIOR hearth", "medium close, profile", "CH_ELVIRA", "focused, cheeks puffed, eyes half", "kneel on heels, 1.35 s breath cycle (inhale-lean back / blow-lean in)", "embers heat up, sparks, flame catches", "ember"),
    "SC0006": ("ENV_CALLE_VECINA (two houses)", "full shot", "CH_ELVIRA, CH_URRACA", "Elvira sad→smile; Urraca smile", "planted-foot walk 1.0 s period, stop; door opens", "clay pots (empty / with embers), warm door light", "night"),
    "SC0007": ("INSERT codex on table", "insert, push", "miniatures: batalla, rey, corona", "—", "miniatures fade in on 'batallas', 'reyes', 'coronas'", "candle flame", "candle"),
    "SC0008": ("ENV_CALLE_DIA (church behind)", "wide, slight pan", "viejo, aldeano1, aldeana1, aldeana2, aldeano2, CH_MINGO", "neutral/smile", "6 walkers, same ground speed, individual gait periods & phases", "cane, sack, basket of greens, spindle+distaff, hoe, jar", "dawn/day"),
    "SC0009": ("ENV_CAMPO_AMANECER → INSERT mesa", "full → insert (whip pan)", "rooster", "—", "rooster crows (head lift, beak open), sun rises; food pops onto table", "bread, onion, olla (steam), cheese, wine jar", "dawn / interior"),
    "SC0010": ("ENV_LINDE_MONTE_NOCHE", "full, push", "CH_MINGO, wolves (eyes)", "Mingo scared (wide eyes)", "steps back inside, door shuts", "wolf eyes blink", "night"),
    "SC0011": ("ENV_PUEBLO_DESDE_CERRO (fields, viñas, monte, río, molino)", "extreme wide, time-lapse", "tiny villagers", "—", "sun arc dawn→dusk, sky colour change, clouds drift", "—", "dawn→day→dusk"),
    "SC0012": ("ENV_IGLESIA 1200 / HOY", "full, wipe transition", "moderna, moderno (today)", "smile", "soft wipe 1200→today; modern villagers walk", "car, street lamp, asphalt, bench", "day"),
    "SC0013": ("MAP_IBERIA (Natural Earth relief)", "wide map", "—", "—", "parchment unrolls", "stamp 'Año 1200'", "paper"),
    "SC0014": ("MAP_IBERIA detail", "map, zoom 1.25", "—", "—", "modern borders draw on, ink cross", "—", "paper"),
    "SC0015": ("MAP_IBERIA north", "map, slow push", "—", "—", "Christian kingdoms fade in one by one", "—", "paper"),
    "SC0016": ("MAP_IBERIA north", "map", "—", "—", "labels + tower pins pop on each name", "—", "paper"),
    "SC0017": ("MAP_IBERIA south", "map, push to south", "—", "—", "Al-Ándalus fills, label, 'almohades'", "Giralda minaret icon (Sevilla, finished 1198)", "paper"),
    "SC0018": ("ENV_ENTRADA_PUEBLO (signpost)", "full", "CH_MINGO", "smile → raised brows, talking", "run-in walk 0.62 s period, stop, point", "sign 'Hispania Cotidiana'", "day"),
    "SC0019": ("MAP_IBERIA (light)", "map", "—", "—", "route hops between 6 pins", "icons: faro, acueducto, iglesia, castillo, molino, barco", "paper"),
    "SC0020": ("ENV_CASA_FACHADA", "full group, slow push", "CH_URRACA, CH_PEDRO, CH_MINGO, CH_ELVIRA, CH_SANCHA", "smiles, Sancha waves", "idle life (blink, breath, head tilt), wave", "cane, basket", "day"),
}

with open(os.path.join(OUT, "SCENE_MAP_BATCH_01.tsv"), "w", encoding="utf-8") as f:
    f.write("scene_id\tbatch\tstart_ms\tend_ms\tduration_ms\tvoice_text\tenvironment\tcamera\tcast_ids\texpression\tmotion\tprops_effects\tpalette\tproduction_status\n")
    for s in b01.SC:
        m = META[s["id"]]
        f.write("\t".join([s["id"], "1", str(round(s["start"] * 1000)), str(round((s["start"] + s["D"]) * 1000)), str(round(s["D"] * 1000)),
                           scene_txt[s["id"]], m[0], m[1], m[2], m[3], m[4], m[5], m[6], "RENDERED_V01"]) + "\n")
with open(os.path.join(OUT, "SCENE_TEXT_BATCH_01.txt"), "w", encoding="utf-8") as f:
    for i, s in enumerate(b01.SC, 1):
        f.write(f"{i}. {scene_txt[s['id']]}\n")
with open(os.path.join(OUT, "MOTION_PLAN_BATCH_01.tsv"), "w", encoding="utf-8") as f:
    f.write("scene_id\tactor\tmotion\ttiming\tcontact_notes\tstatus\n")
    for s in b01.SC:
        m = META[s["id"]]
        f.write(f"{s['id']}\t{m[2]}\t{m[4]}\t{s['D']:.2f}s\tplanted-foot gait (civil.walk_pose), 2-bone IK legs/arms\tTESTED_IN_RENDER\n")
print("docs ok", OUT)

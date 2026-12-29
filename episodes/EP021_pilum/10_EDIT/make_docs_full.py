# -*- coding: utf-8 -*-
"""Write Scene Map + Scene Text for every batch of the full episode (07_SCENE_MAP/BATCH_xx)."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import b01, full

words = []
for n in sorted(b01.TL):
    d = b01.TL[n]; txt = d["text"]
    for m in re.finditer(r"\S+", txt):
        t = d["voStart"] + (d["voEnd"] - d["voStart"]) * (m.start() + len(m.group()) / 2) / max(1, len(txt))
        words.append((t, m.group()))
def text_of(s):
    a, b = s["start"], s["start"] + s["D"]
    return " ".join(w for t, w in words if a <= t < b)

names = {}
for i, (end, fn, look) in enumerate(full.PARTS):
    doc = (fn.__doc__ or "").strip() if hasattr(fn, "__doc__") else ""
    names[full.SC[20 + i]["id"]] = (getattr(fn, "__name__", "scene"), look)

root = os.path.join(b01.EP, "07_SCENE_MAP")
for b in sorted(set(s["batch"] for s in full.SC)):
    if b == 1: continue   # batch 1 docs already written by make_docs_b01.py
    out = os.path.join(root, f"BATCH_{b:02d}"); os.makedirs(out, exist_ok=True)
    sel = [s for s in full.SC if s["batch"] == b]
    with open(os.path.join(out, f"SCENE_MAP_BATCH_{b:02d}.tsv"), "w", encoding="utf-8") as f:
        f.write("scene_id\tbatch\tstart_ms\tend_ms\tduration_ms\tvoice_text\tshot_builder\tgrade\tatmosphere\tproduction_status\n")
        for s in sel:
            nm, look = names.get(s["id"], ("scene", ("", None)))
            f.write("\t".join([s["id"], str(b), str(round(s["start"] * 1000)), str(round((s["start"] + s["D"]) * 1000)), str(round(s["D"] * 1000)),
                               text_of(s), nm, look[0], str(look[1] or ""), "RENDERED_V01"]) + "\n")
    with open(os.path.join(out, f"SCENE_TEXT_BATCH_{b:02d}.txt"), "w", encoding="utf-8") as f:
        for i, s in enumerate(sel, 1): f.write(f"{i}. {text_of(s)}\n")
# whole-episode scene text (numbered, no metadata)
with open(os.path.join(root, "SCENE_TEXT_FULL.txt"), "w", encoding="utf-8") as f:
    for i, s in enumerate(full.SC, 1): f.write(f"{i}. {text_of(s)}\n")
print("docs ok", len(full.SC))

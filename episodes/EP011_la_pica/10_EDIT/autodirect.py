# -*- coding: utf-8 -*-
"""Auto-director v1 — a varied draft shot for every narration line, built from scriptact's action plan.

    python autodirect.py plan  ../02_VOICEOVER/timings.json ../07_SCENE_MAP   -> auto_shots.json (+ action_plan)
    python autodirect.py stills ../07_SCENE_MAP/auto_shots.json [n]          -> qc/auto_stills.jpg (first n shots)
In code:  shots = direct(lines, cfg);  fn = build(shot)  -> frame function (t, D) -> PIL image

Variety rules (all automatic, seeded so the result is stable):
  * background   from the line's setting hints, else rotate through the episode pool; never the same plate
                 twice in a row; exterior plates get a time-of-day from the line ("noche") or the part's day arc
  * cast         roles named in the line (romanos -> hastatus, ...) else the episode's default roles; every shot
                 draws different individuals (outfits.make(role, i) with a rolling index), 1-6 people by action
  * blocking     combat = two sides facing each other; talk/argue = pair facing; go = group crossing (sometimes
                 toward or away from camera, so 8-direction motion is used); work = small team
  * camera       shot size rotates (no two equal sizes in a row, close is followed by a wider shot); move by
                 mood (combat handheld, shout crash_zoom, calm push/pull/drift/pan); angle low for heroic acts
                 (charge/shout/salute/cheer), high for weak/mourn/surrender/collapse
cfg = dict(roles=[...], pool=[bg names], arc=[modes per part], parts=[(start, end)], seed=1)
"""
import json, math, random, sys
from pathlib import Path

SIZES = ["wide", "medium", "full", "medium_close", "extreme_wide", "close"]
HEROIC = {"charge", "shout", "salute", "cheer", "strike"}
LOW = {"weak", "mourn", "surrender", "collapse", "bow"}
COMBAT = {"strike", "block", "thrust", "throw", "sling", "charge"}
SET2BG = {"river": ["land_valle_1", "land_valle_2", "land_valle_3"], "land_sierra": ["land_sierra_1", "land_sierra_2", "land_sierra_3"],
          "land_bosque": ["land_bosque_1", "land_bosque_2"], "land_meseta": ["land_meseta_1", "land_meseta_2", "land_meseta_3", "llanura"],
          "land_costa": ["land_costa_1", "land_costa_2"], "snow": ["numancia_snow", "calle_n_snow", "campamento_snow", "llanura_snow"],
          "fire": ["numancia_burnt"]}
ZONES = {   # where people can stand on a plate: (x0, x1, g0, g1); default = whole width, ground 860-1000
    "land_costa": (1120, 1860, 760, 1000), "circun": (80, 1840, 960, 1050), "muralla": (80, 1840, 960, 1050),
    "rio_cerrado": (80, 1840, 1030, 1070), "numancia": (240, 1680, 900, 1040), "land_barranco": (700, 1220, 820, 1000),
}
AMBIENT = ["talk", "work", "look_far", "pray", "walkers", "empty", "talk", "work"]


def _zone(bg):
    base = bg.split("@")[0]
    for k, z in ZONES.items():
        if base.startswith(k): return z
    return (80, 1840, 860, 1000)


DEFAULT_ARC = ["morning", "day", "golden", "day", "overcast", "sunset", "bluehour", "night", "dawn", "noon"]


def _part_of(t, parts):
    for i, (a, b) in enumerate(parts):
        if a <= t < b: return i
    return len(parts) - 1 if parts else 0


def direct(lines, cfg):
    r = random.Random(cfg.get("seed", 1)); pool = cfg.get("pool") or ["land_meseta_1", "land_valle_1", "land_sierra_1"]
    roles_def = cfg.get("roles") or ["campesino", "mujer"]; arc = cfg.get("arc") or DEFAULT_ARC; parts = cfg.get("parts") or []
    shots, last_bg, last_size, idx = [], [], None, {}
    from stage import BG
    for n, L in enumerate(lines):
        acts = L.get("acts") or []; main = acts[0]["act"] if acts else None
        # background
        cands = [b for s in L.get("settings", []) for b in SET2BG.get(s, [])] or pool
        cands = [b for b in cands if b in BG] or pool
        fresh = [b for b in cands if b not in last_bg[-2:]] or cands
        bg = r.choice(fresh); last_bg.append(bg)
        mode = L.get("light") or arc[_part_of(L["start"], parts) % len(arc)]
        if "snow" in L.get("settings", []) and mode in ("golden", "sunset"): mode = "overcast"
        name = f"{bg}@{mode}" if f"{bg}@{mode}" in BG else bg
        key = mode if mode in ("dawn", "morning", "noon", "golden", "sunset", "bluehour", "night", "overcast", "storm", "fog") else "day"
        # cast + blocking
        roles = L.get("roles") or roles_def
        def who(role):
            import outfits
            idx[role] = idx.get(role, n * 3) + 1
            return outfits.make(role, idx[role] % 40) if role in outfits.ROLES else role
        actors = []
        zx0, zx1, zg0, zg1 = _zone(name)
        if main is None:   # no action in the line: rotate ambient beats instead of always "people walking"
            amb = AMBIENT[(n + cfg.get("seed", 1)) % len(AMBIENT)]
            main = {"talk": "talk", "work": r.choice(["hoe", "lift_stone", "carry_stone", "chop" if "bosque" in name else "hoe", "look_far"]), "look_far": "look_far", "pray": "pray",
                    "walkers": "go", "empty": "empty"}[amb]
        if main == "empty":
            pass
        elif main in COMBAT:
            a_role = roles[0]; b_role = roles[1] if len(roles) > 1 else ("guerrero_c" if a_role in ("hastatus", "veles", "centurion") else "hastatus")
            for k in range(r.randint(2, 3)):
                act = main if k == 0 else r.choice([a["act"] for a in acts] + ["block", "strike"])
                actors.append(dict(who=who(a_role), x=260 + k * 170, g=900 + (k % 2) * 70, h=330 + (k % 2) * 30, d=1, act=act))
            for k in range(r.randint(2, 3)):
                act = r.choice(["block", "strike", "thrust"]) if main != "charge" else "block"
                actors.append(dict(who=who(b_role), x=1660 - k * 170, g=900 + (k % 2) * 70, h=330 + (k % 2) * 30, d=-1, act=act))
        elif main in ("talk", "listen") and r.random() < 0.35:   # v6: one character speaks straight to the camera (close, eyes in the lens)
            actors.append(dict(who=who(roles[0]), x=960, g=1050, h=600, d=1, act="address", view="front", _face=True))
        elif main in ("talk", "argue", "listen", "salute", "bow"):
            actors.append(dict(who=who(roles[0]), x=760, g=950, h=420, d=1, act=main, view=r.choice(["side", "front34"])))
            actors.append(dict(who=who(roles[1] if len(roles) > 1 else roles[0]), x=1160, g=950, h=410, d=-1, act="listen" if main == "talk" else main, view="front34"))
        elif main == "go" or main is None:
            n_ = r.randint(2, 5) if main == "go" else r.randint(1, 3)
            style = r.choice(["cross", "cross", "toward", "away"]) if main == "go" else "cross"
            for k in range(n_):
                gy = zg0 + (zg1 - zg0) * ((k % 2) * 0.6 + 0.2)
                if style == "cross": route = [(zx0 + 40 + k * 150, gy), (zx1 + 400, gy)]   # starts inside the frame: always visible
                elif style == "toward": route = [((zx0 + zx1) / 2 - 200 + k * 140, zg0 - 80), ((zx0 + zx1) / 2 - 180 + k * 160, zg1 + 40)]
                else: route = [((zx0 + zx1) / 2 - 200 + k * 140, zg1 + 40), ((zx0 + zx1) / 2 - 120 + k * 100, zg0 - 80)]
                actors.append(dict(who=who(roles[k % len(roles)]), x=route[0][0], g=route[0][1], h=320, d=1, act="go", route=route, horizon=560,
                                   run=bool(acts and acts[0].get("run")), t0=k * 0.15))
        else:   # weak, mourn, work, look_far, shout, cheer, write, drink, climb, eat, pray...
            n_ = {"look_far": 1, "write": 1, "climb": 1, "shout": r.randint(1, 3), "cheer": r.randint(3, 5)}.get(main, r.randint(2, 3))
            for k in range(n_):
                actors.append(dict(who=who(roles[k % len(roles)]), x=520 + k * 320 + r.randint(-40, 40), g=930 + (k % 2) * 60, h=370, d=1 if k % 2 == 0 else -1,
                                   act=main if k == 0 else (main if main in ("cheer", "weak", "mourn", "lift_stone", "pray") else "idle"),
                                   view=r.choice(["side", "front34", "front"])))
        for a in actors:   # keep standing actors on walkable ground of this plate
            if a["act"] != "go":
                a["x"] = min(zx1, max(zx0, a["x"] if zx1 - zx0 > 1200 else zx0 + (a["x"] - 260) / 1500 * (zx1 - zx0)))
                a["g"] = min(zg1, max(zg0, a["g"]))
        # camera
        size = r.choice([s for s in SIZES if s != last_size and not (last_size in ("close", "medium_close") and s in ("close", "medium_close"))])
        if not actors: size = r.choice(["extreme_wide", "wide"])
        if len(actors) >= 4 and size in ("close", "medium_close"): size = "medium"
        if not actors: main = None
        move = "handheld" if main in COMBAT else ("crash_zoom" if main in ("shout", "collapse") else r.choice(["push", "pull", "drift", "pan_l", "pan_r", None]))
        angle = "low" if main in HEROIC and r.random() < 0.6 else ("high" if main in LOW and r.random() < 0.6 else (r.choice([None, None, None, "dutch"]) if main in COMBAT else None))
        if any(a.get("_face") for a in actors):
            import polish
            f_ = next(a for a in actors if a.get("_face")); size = r.choice(["close", "medium_close", "extreme_close"]); move = r.choice(["push", "drift", None]); angle = None
            shots.append(dict(id=f"A{L.get('line', n + 1):03d}", start=L["start"], end=L["end"], text=L.get("text", ""), bg=name, key=key, actors=[{k_: v for k_, v in f_.items() if k_ != "_face"}],
                              camera=dict(size=size, move=move, angle=angle, focus=polish.face_focus(f_["x"], f_["g"], f_["h"], size))))
            last_size = size; continue
        focus_x = sum(a["x"] for a in actors) / max(1, len(actors)) / 1920 if size in ("close", "medium_close", "medium") and actors else 0.5
        shots.append(dict(id=f"A{L.get('line', n + 1):03d}", start=L["start"], end=L["end"], text=L.get("text", ""), bg=name, key=key, actors=actors,
                          camera=dict(size=size, move=move, angle=angle, focus=(min(0.8, max(0.2, focus_x)), 0.62))))
        last_size = size
    return shots


def build(shot):
    from stage import SCN
    from acts import Hum
    import polish, outfits, arms
    hums = []
    for a in shot["actors"]:
        outfits.ensure(a["who"])
        kw = {k: v for k, v in a.items() if k not in ("who", "x", "g", "h", "d", "act")}
        sh, wp = outfits.KIT.get(a["who"], (None, None))
        if a["act"] in ("strike", "thrust", "throw", "charge", "guard", "shout") and wp and "weapon" not in kw: kw["weapon"] = wp
        if a["act"] == "block" and sh and "shield" not in kw: kw["shield"] = sh
        if a["act"] in ("go", "idle", "talk", "listen") and (sh or wp):
            kw["post"] = (lambda s_, w_, h_, d_: (lambda pen, o, t: arms.kit(s_, w_, h_, d_)(pen, o, t)))(sh, wp, a["h"], a["d"])
        hums.append(Hum(a["who"], a["x"], a["g"], a["h"], a["d"], a["act"], **kw))
    c = shot["camera"]
    fx = lambda img, t, D, c=c: polish.camera(img, t, D, size=c["size"], focus=tuple(c["focus"]), move=c["move"], angle=c["angle"])
    return SCN(shot["bg"], actors=hums, key=shot["key"], img_fx=fx)


def _plan(timings, out_dir, cfg=None):
    import scriptact
    T = json.loads(Path(timings).read_text(encoding="utf-8"))
    lines = []
    for L in T["lines"]:
        p = scriptact.plan_line(L["text"]); p.update(line=L["line"], start=L["start"], end=L["end"], text=L["text"]); lines.append(p)
    parts_f = Path(timings).with_name("parts.json")
    cfg = dict(cfg or {})
    if parts_f.exists() and "parts" not in cfg:
        cfg["parts"] = [(p["start"], p["end"]) for p in json.loads(parts_f.read_text(encoding="utf-8"))]
    shots = direct(lines, cfg)
    Path(out_dir, "auto_shots.json").write_text(json.dumps(shots, ensure_ascii=False, indent=1), encoding="utf-8")
    return shots


def _stills(path, n=30):
    from PIL import Image, ImageDraw, ImageFont
    shots = json.loads(Path(path).read_text(encoding="utf-8"))[:n]; cols = 5; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 384, rows * 216)); dr = ImageDraw.Draw(sheet); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 13)
    for i, s in enumerate(shots):
        D = max(0.5, s["end"] - s["start"]); im = build(s)(D * 0.6, D).resize((384, 216))
        sheet.paste(im, ((i % cols) * 384, (i // cols) * 216))
        lab = f"{s['id']} {s['bg'].split('@')[-1]} {s['camera']['size']} {s['camera']['move'] or ''} {s['camera']['angle'] or ''} | {','.join(sorted(set(a['act'] for a in s['actors'])))}"
        dr.rectangle(((i % cols) * 384, (i // cols) * 216, (i % cols) * 384 + 384, (i // cols) * 216 + 18), fill=(0, 0, 0)); dr.text(((i % cols) * 384 + 3, (i // cols) * 216 + 2), lab, font=f, fill=(255, 230, 80))
    sheet.save("qc/auto_stills.jpg", quality=84); print("qc/auto_stills.jpg")


if __name__ == "__main__":
    sys.path.insert(0, ".")
    if sys.argv[1] == "plan":
        cfg = json.loads(Path(sys.argv[4]).read_text(encoding="utf-8")) if len(sys.argv) > 4 else None
        s = _plan(sys.argv[2], sys.argv[3], cfg); print(len(s), "auto shots")
    else:
        _stills(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 30)

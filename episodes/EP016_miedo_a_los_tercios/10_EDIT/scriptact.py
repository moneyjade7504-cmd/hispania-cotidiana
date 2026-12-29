# -*- coding: utf-8 -*-
"""Script -> action planner v1 (Spanish narration).

For every narration line it suggests what the characters should DO on screen, plus light / setting hints,
so the picture acts out the script instead of showing static figures.

    python scriptact.py ../02_VOICEOVER/timings.json        -> 07_SCENE_MAP/action_plan.md (+ .json)
    plan_line("Los romanos lanzaron sus pilos y cargaron") -> {'acts': ['throw', 'charge'], 'roles': ['hastatus'], ...}

Rules are keyword stems (accent-insensitive); the first stems in a line win the main act, the others become
secondary acts for extras. Roles come from people named in the line (romanos -> hastatus, numantinos -> guerrero_c...).
"""
import json, re, sys, unicodedata
from pathlib import Path

ACT_RULES = [   # (stems, act, kw hint)
    (["march", "avanz", "camin", "recorr", "viaj", "cruz", "lleg", "entraron", "entro", "entrar", "partio", "partieron", "salio", "salieron"], "go", {}),
    (["corr", "huy", "escap", "persigu", "galop"], "go", {"run": True}),
    (["carg", "atac", "embist", "asalt", "arremet"], "charge", {"weapon": "spear"}),
    (["luch", "combat", "pele", "batall", "enfrent", "cuerpo a cuerpo", "espad"], "strike", {"weapon": "gladius"}),
    (["defend", "resisti", "resistir", "proteg", "escud"], "block", {"shield": "scutum"}),
    (["lanz", "arroj", "dispar", "jabalin", "pilo"], "throw", {"weapon": "pilum"}),
    (["honda", "hondero", "piedras"], "sling", {}),
    (["lanzas", "clav", "atraveso"], "thrust", {"weapon": "spear"}),
    (["vigil", "guard", "centinel", "acech", "espera"], "guard", {"weapon": "spear"}),
    (["grit", "arreng", "orden", "mand", "clam", "exig"], "shout", {}),
    (["celebr", "victoria", "triunf", "festej", "alegr"], "cheer", {}),
    (["salud"], "salute", {}),
    (["discut", "debat", "negoci", "protest", "senado", "acus"], "argue", {}),
    (["rindi", "rend", "capitul", "entreg", "suplic"], "surrender", {}),
    (["muri", "muert", "cayo", "cayeron", "caen", "herid", "agoni", "suicid", "perec"], "collapse", {}),
    (["llor", "lamen", "luto", "duelo", "pena", "dolor"], "mourn", {}),
    (["reveren", "inclin", "honr"], "bow", {}),
    (["hambre", "agot", "debil", "sed", "enferm", "peste", "miseria"], "weak", {}),
    (["observ", "divis", "contempl", "mir", "busc", "explor", "otear"], "look_far", {}),
    (["constru", "levantar", "levantaron", "obras", "foso", "empalizad", "ampli"], "lift_stone", {}),
    (["cav", "excav", "zanja"], "hoe", {}),
    (["escal", "trep", "subi"], "climb", {}),
    (["escrib", "registr", "anot", "cronic", "carta", "cartas", "relato"], "write", {}),
    (["bebi", "beber", "bebian"], "drink", {}),
    (["comer", "comia", "comieron", "pan", "cena", "banquet"], "eat", {}),
    (["rez", "orar", "dios", "sacrific", "ofrend"], "pray", {}),
    (["habl", "dijo", "dijeron", "conto", "explic", "pregunt", "respond", "dice", "decia"], "talk", {}),
    (["escuch", "oyo", "oyeron"], "listen", {}),
    (["trabaj", "forj", "herr", "martill"], "hammer", {}),
    (["sembr", "cultiv", "campo"], "hoe", {}),
    (["dorm", "descans", "noche en vela"], "sleep", {}),
]
ROLE_RULES = [
    (["romano", "legion", "soldados de roma", "consul", "escipion", "nobilior", "general"], "hastatus"),
    (["centurion"], "centurion"), (["tribun"], "tribuno"), (["velite", "ligera"], "veles"),
    (["numantin", "celtiber", "arevac", "guerrer", "defensor"], "guerrero_c"),
    (["honder"], "hondero"), (["noble", "jefe", "caudillo", "lider"], "noble_c"),
    (["campesin", "agricult", "labrad"], "campesino"), (["pastor", "ganado", "ovej"], "pastor"),
    (["herrer"], "herrero"), (["mercader", "comerci"], "mercader"), (["mujer", "madre", "esposa"], "mujer"),
    (["anciano", "viejo"], "anciano"), (["nino", "hijo", "nina"], "nino"),
]
LIGHT_RULES = [(["amanec", "alba", "madrug"], "dawn"), (["manana"], "morning"), (["mediodia"], "noon"), (["atardec", "ocaso", "puesta"], "sunset"),
               (["anochec", "crepusc"], "bluehour"), (["noche", "oscur", "luna"], "night"), (["tormenta", "lluvi"], "storm"), (["niebla", "bruma"], "fog"),
               (["nublad", "gris"], "overcast")]
SET_RULES = [(["invierno", "nieve", "hel", "frio"], "snow"), (["fuego", "incend", "llamas", "quem", "arder", "ardio"], "fire"), (["rio", "duero"], "river"),
             (["monte", "sierra", "montan"], "land_sierra"), (["bosque"], "land_bosque"), (["campo", "llanura", "meseta"], "land_meseta"), (["costa", "mar", "puerto"], "land_costa")]


WHOLE = {"carta", "cartas", "pan", "cena", "conto", "dice", "oyo", "cayo", "caen", "lanzas", "llamas", "foso", "obras"}


def _norm(s):
    s = unicodedata.normalize("NFD", s.lower()); return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _hits(text, rules):
    found = []
    for stems, val, *rest in rules:
        pos = min((m.start() for st in stems for m in re.finditer(r"\b" + re.escape(st) + (r"\b" if len(st) <= 5 and st.isalpha() and st in WHOLE else ""), text)), default=None)
        if pos is not None: found.append((pos, val, rest[0] if rest else None))
    return [v for _, v in sorted([(p, (v, kw)) for p, v, kw in found])]


def plan_line(text):
    t = _norm(text)
    acts = []
    for (act, kw) in _hits(t, ACT_RULES):
        if all(a["act"] != act for a in acts): acts.append(dict(act=act, **(kw or {})))
    roles = list(dict.fromkeys(v for v, _ in _hits(t, ROLE_RULES)))
    light = next((v for v, _ in _hits(t, LIGHT_RULES)), None)
    sets = list(dict.fromkeys(v for v, _ in _hits(t, SET_RULES)))
    return dict(acts=acts[:3], roles=roles, light=light, settings=sets)


def plan_file(timings_path, out_dir):
    T = json.loads(Path(timings_path).read_text(encoding="utf-8")); rows, md = [], ["# ACTION PLAN (scriptact v1)", "",
                                                                                     "| # | time | line | acts | roles | light | setting |", "|---|---|---|---|---|---|---|"]
    for L in T["lines"]:
        p = plan_line(L["text"]); p.update(line=L["line"], start=L["start"], end=L["end"], text=L["text"]); rows.append(p)
        md.append(f"| {L['line']} | {L['start']:.1f} | {L['text'][:70]} | {', '.join(a['act'] for a in p['acts']) or '—'} | {', '.join(p['roles']) or '—'} | {p['light'] or ''} | {', '.join(p['settings'])} |")
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "action_plan.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "action_plan.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    covered = sum(1 for r in rows if r["acts"])
    return len(rows), covered


if __name__ == "__main__":
    n, c = plan_file(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "../07_SCENE_MAP")
    print(f"{c}/{n} lines got at least one action")

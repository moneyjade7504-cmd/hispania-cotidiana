S = []
def add(end, fn, look=("day", None), gags=()): S.append((end, fn, look, list(gags)))
def cut(n, word, occ=1): return wt(n, word, occ) - 0.1


# =================================================================== v7 helpers (EP010)
import cast43, formation as FM
ES = (176, 40, 36); FR = (44, 72, 150)


def T(kind, n, x0, dx, g, h, d=1, act="idle", start=0, dg=24, **k):
    """troop of 1643 soldiers (cast43 kinds)"""
    out = []
    for i in range(n):
        who = cast43.make(kind, start + i)
        kk = dict(k); kk.setdefault("seed", i * 0.53); kk.setdefault("off", i * 0.41)
        if act in ("go", "charge") and "route" in k:
            kk["route"] = [(p[0] + i * dx, p[1] + (i % 2) * dg) for p in k["route"]]; kk["t0"] = k.get("t0", 0) + i * 0.07
        out.append(A(who, x0 + i * dx, g + (i % 2) * dg, h * (1 - 0.04 * (i % 2)), d, act, **kk))
    return out


def RD(kind, n, x0, dx, g, h, d, gait, speed=None, start=0, dg=30, **kw):
    out = []
    for i in range(n):
        kk = dict(kw); kk.setdefault("off", i * 0.6)
        if speed is not None: kk["speed"] = speed
        if "fall_at" in kw and isinstance(kw["fall_at"], (list, tuple)): kk["fall_at"] = kw["fall_at"][i] if i < len(kw["fall_at"]) else None
        out.append(Rider(cast43.make(kind, start + i), x0 + i * dx, g + (i % 2) * dg, h, d, gait, hcol=["bay", "black", "grey", "chestnut", "white"][(i + start) % 5], **kk))
    return out


def sq(gaps=0.0, cx=960, cy=800, w=1250, depth=320, h=190, fire=True, hold=True, side="es", key="day", fontaine=False):
    def f(pen, t, D):
        gp = gaps(t) if callable(gaps) else gaps
        FM.square(pen, t, cx, cy, w, depth, h, gaps=gp, fire=fire, hold=hold, side=side, key=key, banners=True)
        if fontaine:
            actions3.sedan_chair(pen, cx, cy + 10, h * 1.2, 1, poles=True)
            Hum("fontaine", cx, cy + 10, h * 1.2, 1, "gout_sit").draw(pen, t, D, key)
    return f


def DG(units, arrows=(), labels=(), title=None):
    return lambda t: FM.diagram(units, t, arrows, labels, title)


def face(who, bg, act="address", size="close", key="day", x=960, g=1050, h=600, **kw):
    return Shot(bg, [A(who, x, g, h, 1, act, view="front", **kw)], cam=(size, "push", None, PL.face_focus(x, g, h, size)), key=key)


def blocks(*specs):
    """[(t0, x, y, cols, rows, h, kind, d, view, march, pikes)] drawn with FM.block"""
    def f(pen, t, D):
        for sp in specs:
            x, y, c, r, h, kind, d = sp[:7]; view = sp[7] if len(sp) > 7 else "side"; march = sp[8] if len(sp) > 8 else False; pk = sp[9] if len(sp) > 9 else "up"
            dx = (t * 60 * d) if march else 0
            FM.block(pen, t, x + dx, y, c, r, h, kind, d, view, march=march, pikes=pk)
    return f


# battlefield diagram units (north = Rocroi at the top)
U_TER = dict(side="es", kind="inf", keys=[(0, 960, 420)], w=300, h=80, label="Tercios")
U_IT = dict(side="es", kind="inf", keys=[(0, 960, 330)], w=260, h=60, label="italianos")
U_AV = dict(side="es", kind="inf", keys=[(0, 960, 250)], w=260, h=60, label="alemanes y valones")
U_ISE = dict(side="es", kind="cav", keys=[(0, 560, 420)], label="Isenburg")
U_ALB = dict(side="es", kind="cav", keys=[(0, 1360, 420)], label="Alburquerque")
U_FINF = dict(side="fr", kind="inf", keys=[(0, 960, 760)], w=300, h=80, label="infantería francesa")
U_FER = dict(side="fr", kind="cav", keys=[(0, 560, 760)], label="La Ferté")
U_ENG = dict(side="fr", kind="cav", keys=[(0, 1360, 760)], label="Enghien y Gassion")
BASE_UNITS = [U_TER, U_IT, U_AV, U_ISE, U_ALB, U_FINF, U_FER, U_ENG]
def with_(base, **over):
    u = dict(base); u.update(over); return u


# =================================================================== P0 — gancho (1–29)
add(L1(1), Shot("rocroi@morning", [], cam=("extreme_wide", "push", None, (0.5, 0.55)), name="h_fecha", under=sq(cy=820, h=150, w=1100, depth=260),
                stamps=[(["19 de mayo de 1643"], L0(1) + 0.4, 960, 150, 60), (["9 de la mañana"], wt(1, "Nueve"), 960, 260, 44)]), ("day", "dust"))
add(cut(2, "varios miles"), Shot(("map", "flandes43"), [], cam=("medium", "push", None, (0.52, 0.55)), name="h_mapa", top=[pulse(988, 601, 0.4), mlabel(988, 660, "Rocroi", 0.8, 50)]), ("paper", None))
add(L1(2), Shot("rocroi", [], cam=("wide", "push", "high", (0.5, 0.62)), name="h_cuadro", under=sq()), ("day", "dust"), [("sfx", L0(2) + 1.0, "synth:steps:4.0", 0.2)])
add(cut(3, "Los mosquetes"), Shot("rocroi_llano", T("piquero43", 5, 300, 240, 1000, 440, 1, "pike", push=0.2), cam=("wide", "push", "low", (0.5, 0.55)), name="h_picas",
                                stamps=[(["las picas hacia fuera"], L0(3) + 0.2, 960, 150, 50)]), ("day", None))
add(L1(3), Shot("rocroi_llano", T("mosquetero", 3, 400, 380, 1000, 460, 1, "mosquete", per=3.2), cam=("wide", "handheld", None, (0.5, 0.55)), name="h_mosquetes",
                stamps=[(["los mosquetes en las esquinas"], wt(3, "Los mosquetes"), 960, 150, 50)]), ("day", "dust"))
add(L1(4), Shot("rocroi@morning", RD("coracero_fr", 4, -600, 520, 1010, 300, 1, "gallop", speed=320, weapon="pistol"), cam=("extreme_wide", "pull", "high", (0.5, 0.6)), name="h_enemigos",
                under=sq(cy=760, h=150, w=1000, depth=240)), ("day", "dust"))
add(L1(5), Shot("rocroi_llano@overcast", RD("coracero_es", 3, 300, 500, 1000, 380, -1, "gallop", speed=420, start=5), cam=("wide", "pan_l", None, (0.5, 0.55)), name="h_cab_derrotada"), ("day", "dust"))
add(cut(6, "Muchos"), Shot("rocroi_llano@overcast", T("artillero43", 3, 900, 220, 1000, 420, -1, "go", route=[(900, 1000), (-300, 1000)], run=True),
                         over=lambda pen, t, D: actions3.cannon(pen, 1400, 1040, 80, t, -1), cam=("wide", "push", None, (0.5, 0.55)), name="h_artilleros"), ("day", None))
add(L1(6), Shot("rocroi_llano@overcast", T("valon", 5, 700, 200, 980, 380, -1, "go", route=[(700, 980), (-500, 980)], run=True, start=10), cam=("wide", "pan_l", None, (0.5, 0.55)), name="h_valones"),
    ("day", "dust"))
add(cut(7, "está en medio"), face("fontaine", "rocroi@morning", "portrait", "close", brow="focused", tags=None) if False else
    Shot("rocroi@morning", [A("fontaine", 960, 1040, 600, 1, "portrait", view="front", brow="focused")], cam=("close", "push", None, PL.face_focus(960, 1040, 600, "close")), name="h_fontaine",
         tags=[("Conde de Fontaine", "comandante de la infantería", wt(7, "conde"), cut(7, "está en medio"))]), ("day", None))
add(L1(7), Shot("rocroi@morning", T("piquero43", 2, 500, 900, 1010, 420, 1, "pike_up", start=20), cam=("full", "push", None, (0.5, 0.55)), name="h_silla",
                under=lambda pen, t, D: (actions3.sedan_chair(pen, 960, 1010, 480, 1), Hum("fontaine", 960, 1010, 480, 1, "gout_sit").draw(pen, t, D, "morning"))), ("day", None))
add(cut(8, "Una carga"), Shot("rocroi", [], cam=("wide", "push", "low", (0.5, 0.6)), name="h_aguantan", under=sq(h=200)), ("day", "dust"), [("punch", wt(8, "aguantan"), 0.06)])
add(L1(8), Shot("rocroi", RD("coracero_fr", 3, -300, 300, 1040, 320, 1, "gallop", speed=380, weapon="pistol", start=30), cam=("wide", "handheld", None, (0.5, 0.6)), name="h_carga1",
                under=sq(h=170, cy=780)), ("day", "dust"), [("shake", wt(8, "Una carga") + 0.5, 0.4, 8)])
add(L1(9), Shot("rocroi", RD("coracero_fr", 3, 2200, -300, 1040, 320, -1, "gallop", speed=420, weapon="pistol", start=40) + RD("coracero_fr", 2, -400, 300, 1050, 300, 1, "rear", speed=0, start=45),
                cam=("wide", "handheld", "dutch", (0.5, 0.6)), name="h_otra", under=sq(h=170, cy=780)), ("day", "dust"), [("shake", L0(9) + 0.4, 0.4, 8), ("shake", wt(9, "otra más"), 0.4, 10)])
add(L1(10), Shot("land_meseta_2@golden", T("piquero43", 6, -300, 240, 980, 420, 1, "go", route=[(-300, 980), (2300, 980)], per=1.05, start=50) +
                 [A("guardia", -500, 1010, 440, 1, "go", route=[(-500, 1010), (2400, 1010)], wp="banner_borgona")], cam=("wide", "pan_r", "low", (0.5, 0.55)), name="h_temida"), ("warm", "dust"))
add(L1(11), Shot(("map", "europa43"), [], cam=("wide", "push", None, (0.5, 0.45)), name="h_victorias",
                 top=[mlabel(1201, 470, "Pavía 1525", wt(11, "Pavía") - L0(11), 34), mlabel(940, 200, "San Quintín 1557", wt(11, "San Quintín") - L0(11), 34),
                      mlabel(1300, 140, "Mühlberg 1547", wt(11, "Mühlberg") - L0(11), 34), mlabel(1330, 330, "Nördlingen 1634", wt(11, "Nördlingen") - L0(11), 34)]), ("paper", None))
add(L1(12), Shot("rocroi@sunset", [], cam=("extreme_wide", "pull", None, (0.5, 0.5)), name="h_caer", under=sq(gaps=0.3, h=150, cy=820, w=1000, depth=240, fire=False)), ("warm", None))
add(L1(13), Shot("parch", [], name="h_contado", top=big_text(["¿casi 400 años", "de leyenda?"], 0.3, 80, 520)), ("paper", None))
add(L1(14), Shot("flandes", T("piquero43", 4, 400, 300, 1000, 440, 1, "pike_up", start=60, view="front34") + T("mosquetero", 2, 1500, 220, 1010, 440, -1, "idle", start=60),
                 cam=("wide", "push", None, (0.5, 0.55)), name="tercio_unidad", stamps=[(["un tercio"], L0(14) + 0.3, 960, 150, 60)]), ("day", None))
add(cut(15, "Soldados"), Shot("campo_imp@dusk" if False else "campo_imp@sunset", T("mosquetero", 3, 500, 260, 1000, 420, 1, "idle", start=70, view="front34") +
                              [A(cast43.make("piquero43", 75), 1300, 1000, 420, -1, "drink")], cam=("full", "drift", None, (0.5, 0.55)), name="forma_vida"), ("warm", "embers"))
add(L1(15), Shot("land_sierra_2@overcast", T("piquero43", 5, -200, 260, 980, 380, 1, "go", route=[(-200, 980), (2200, 980)], start=80, per=1.15), cam=("wide", "pan_r", None, (0.5, 0.55)),
                 name="lejos_casa", stamps=[(["años, a veces décadas, lejos de casa"], wt(15, "años"), 960, 150, 44)]), ("day", None))
add(cut(16, "que sabían"), Shot("land_meseta_3", T("mosquetero", 3, -300, 240, 960, 380, 1, "go", route=[(-300, 960), (2200, 960)], start=90) +
                               T("piquero43", 3, -700, 240, 1010, 400, 1, "go", route=[(-700, 1010), (2200, 1010)], start=95), cam=("wide", "pan_r", None, (0.5, 0.55)), name="juntos"), ("day", "dust"))
add(L1(16), Shot("rocroi_llano@overcast", T("piquero43", 3, 400, 220, 1000, 440, 1, "pike", start=100, push=0.6, shout=True) + T("mosquetero", 2, 1300, 240, 1000, 440, 1, "mosquete", start=103),
                 cam=("wide", "handheld", None, (0.5, 0.55)), name="todo_se_torcia"), ("day", "dust"))
add(L1(17), face(cast43.make("piquero43", 110), "campo_imp", "portrait", "close", brow="focused"), ("day", None))
add(L1(18), Shot("rocroi@dawn", [], cam=("extreme_wide", "push", None, (0.5, 0.55)), name="a_prueba", under=sq(h=150, cy=820, w=1100, depth=260, fire=False)), ("warm", None))
add(L1(19), Shot("parch", [], name="intro_que", top=big_text(["ROCROI, 1643"], 0.2, 110, 480)), ("paper", None), [("punch", L0(19) + 0.4, 0.06)])
add(L1(20), face("enghien", "campo_fr", "portrait", "medium_close", mouth="smile", tags=None) if False else
    Shot("campo_fr", [A("enghien", 960, 1040, 600, 1, "portrait", view="front", mouth="smile", brow="focused")], cam=("medium_close", "push", None, PL.face_focus(960, 1040, 600, "medium_close")),
         name="intro_general", stamps=[(["21 años"], wt(20, "veintiún"), 960, 150, 56)]), ("day", None))
add(L1(21), Shot("rocroi@overcast", [], cam=("wide", "push", "low", (0.5, 0.6)), name="intro_luchando", under=sq(gaps=0.2, h=190)), ("day", "dust"))
add(L1(22), Shot("parch", [], name="intro_cifras", top=big_text(["¿Cuántos?"], 0.1, 100, 520)), ("paper", None))
add(L1(23), Shot("rocroi@sunset", [], cam=("extreme_wide", "pull", None, (0.5, 0.5)), name="intro_mito", under=sq(h=150, cy=820, w=1100, depth=260, fire=False),
                 top=big_text(["¿el final… o el mito?"], wt(23, "no fue") - L0(23), 70, 220)), ("warm", None))
add(L1(24), Shot("parch", [], name="cta_pausa", top=big_text(["Antes de empezar…"], 0.1, 80, 520, box=False)), ("paper", None))
add(L1(25), face("guardia", "flandes", "wave_cam", "medium_close"), ("day", None))
add(L1(26), Shot(("map", "europa43"), [], cam=("wide", "drift", None, (0.5, 0.5)), name="cta_mapas", top=big_text(["fuentes · mapas · sin prisas"], 0.3, 54, 980)), ("paper", None))
add(L1(27), Shot(("map", "europa43"), [], cam=("medium", "push", None, (0.58, 0.4)), name="cta_camino",
                 top=[route([(1201, 512), (1067, 406), (1072, 263), (996, 189)], 0.2, 3.0, ES), mlabel(1200, 330, "Camino Español", 1.0, 40)]), ("paper", None))
add(L1(28), Shot("parch", [], name="cta_sub", top=sub_card), ("paper", None), [("sun", 960, 560, L0(28) + 0.3, L1(28)), ("punch", L0(28) + 0.3, 0.06), ("sfx", L0(28) + (L1(28) - L0(28)) * 0.55, "file:ding", 0.3)])
add(L1(29), Shot("flandes", [], cam=("extreme_wide", "push", None, (0.5, 0.5)), name="vamos_flandes"), ("day", None), [("punch", L0(29) + 0.5, 0.05)])

# =================================================================== P1 — un imperio en apuros (30–49)
add(L1(30), Shot("parch", [], name="c1", top=chapter("Un imperio en apuros", "Capítulo uno")), ("paper", None), [("sfx", L0(30), "file:sting", 0.25)])
add(L1(31), Shot("parch", [], name="retro", top=calendar(1635, "AÑO", 0.2)), ("paper", None))
add(L1(32), Shot(("map", "europa43", "europa43_ov"), [], cam=("wide", "push", None, (0.5, 0.5)), name="guerra_1635",
                 top=[route([(911, 308), (996, 230)], 0.6, 1.8, FR), route([(911, 330), (820, 600), (700, 760)], 1.0, 2.4, FR)], stamps=[(["1635"], L0(32) + 0.3, 960, 980, 56)]), ("paper", None))
add(L1(33), Shot("land_valle_2@overcast", T("piquero43", 3, 400, 180, 1000, 400, 1, "pike", start=120) + T("piquero_fr", 3, 1500, -180, 1000, 400, -1, "pike", start=125),
                 cam=("wide", "handheld", None, (0.5, 0.55)), over=smoke_field(5, 720, 3, 80), name="treinta_anos", stamps=[(["Guerra de los Treinta Años · 1618–1648"], wt(33, "Guerra"), 960, 150, 44)]),
    ("day", "dust"))
add(L1(34), Shot(("map", "europa43", "europa43_ov"), [], cam=("medium", "push", None, (0.52, 0.32)), name="al_lado", top=[pulse(911, 308, 0.2, FR, 34)]), ("paper", None))
add(L1(35), Shot(("map", "europa43", "europa43_ov"), [], cam=("medium", "push", None, (0.56, 0.36)), name="rutas_cortadas",
                 top=[route([(1201, 512), (1067, 406), (1072, 263), (996, 189)], 0.0, 2.0, ES), lambda pen, t, D: cross_out(pen, 1067, 406, 40, prog(t, 3.0, 3.6))]), ("paper", None))
add(L1(36), Shot("land_sierra_1@overcast", [A(cast43.make("artillero43", 130), 500, 1000, 400, 1, "carry_stone"), A(cast43.make("mosquetero", 131), 900, 1000, 400, 1, "weak"),
                                            A(cast43.make("piquero43", 132), 1300, 1000, 400, 1, "go", route=[(1300, 1000), (1700, 1000)], per=1.6)],
                 cam=("wide", "push", None, (0.5, 0.55)), name="dificultad", under=coins(1650, 990, 12, 2, 0.5, 5.0, 2.0)), ("day", None))
add(cut(37, "Se sublevaron"), Shot("parch", [], name="1640", top=calendar(1640, "AÑO", 0.1)), ("paper", None))
add(L1(37), Shot(("map", "europa43", "europa43_ov"), [], cam=("wide", "push", None, (0.42, 0.7)), name="sublevaciones",
                 top=[pulse(904, 757, wt(37, "Cataluña") - cut(37, "Se sublevaron")), mlabel(904, 700, "Cataluña", wt(37, "Cataluña") - cut(37, "Se sublevaron"), 40),
                      pulse(424, 917, wt(37, "Portugal") - cut(37, "Se sublevaron")), mlabel(424, 860, "Portugal", wt(37, "Portugal") - cut(37, "Se sublevaron"), 40)]), ("paper", None))
add(L1(38), Shot(("map", "europa43", "europa43_ov"), [], cam=("wide", "push", None, (0.5, 0.5)), name="frentes",
                 top=[pulse(996, 220, wt(38, "Flandes") - L0(38)), pulse(1201, 512, wt(38, "Italia") - L0(38)), pulse(880, 740, wt(38, "catalana") - L0(38)), pulse(450, 880, wt(38, "portuguesa") - L0(38))]),
    ("paper", None))
add(L1(39), face("felipe4", "sala", "portrait", "close", key="interior", brow="worried"), ("warm", None))
add(L1(40), Shot("flandes", [A("melo", 960, 1040, 580, 1, "idle", view="front34", wp="baston")], cam=("medium", "push", None, (0.5, 0.5)), name="melo",
                 tags=[("Francisco de Melo", "gobernador de Flandes", wt(40, "Francisco"), L1(40))]), ("day", None))
add(L1(41), Shot(("map", "europa43", "europa43_ov"), [], cam=("medium", "push", None, (0.3, 0.75)), name="estremoz",
                 top=[pulse(460, 870, 0.3), mlabel(460, 820, "Estremoz", 0.6, 40), mlabel(470, 960, "Portugal se rebela", wt(41, "rebelado") - L0(41), 34)]), ("paper", None))
add(L1(42), Shot("sala", [A("melo", 760, 1010, 520, 1, "write" if False else "read_letter"), A(cast43.make("mosquetero", 140), 1300, 1000, 460, -1, "idle", view="front34")], key="interior",
                 cam=("full", "push", None, (0.5, 0.55)), name="interino", stamps=[(["gobernador interino"], wt(42, "interina"), 960, 150, 48)]), ("warm", None))
add(L1(43), Shot(("map", "flandes43"), [], cam=("medium", "push", None, (0.4, 0.5)), name="honnecourt", top=[pulse(683, 562, 0.4), mlabel(683, 500, "Honnecourt · 1642", 0.8, 40)]), ("paper", None))
add(L1(44), Shot("flandes@morning", [Rider("melo", 960, 1000, 460, 1, "stand", hcol="black", weapon="baston", speed=0)] + T("piquero43", 3, 300, 160, 980, 360, 1, "pike_up", start=150),
                 cam=("full", "push", "low", (0.5, 0.5)), name="al_ataque", stamps=[(["primavera de 1643"], L0(44) + 0.3, 960, 150, 52)]), ("day", None))
add(cut(45, "una plaza"), Shot(("map", "flandes43"), [], cam=("medium", "push", None, (0.5, 0.55)), name="ardenas", top=[route([(948, 270), (980, 430), (988, 590)], 0.2, 2.2, ES), pulse(988, 601, 2.2)]),
    ("paper", None))
add(L1(45), Shot("rocroi_fuerte", T("mosquetero", 3, 300, 260, 1000, 420, 1, "mosquete", start=160, per=3.4), cam=("wide", "push", None, (0.5, 0.5)), name="sitio",
                 stamps=[(["Rocroi"], wt(45, "una plaza"), 960, 150, 60)]), ("day", "dust"))
add(cut(46, "El 14"), Shot("rocroi_fuerte@golden", [], cam=("wide", "push", None, (0.5, 0.5)), name="momento_perfecto"), ("warm", None))
add(L1(46), Shot("camara_fr", [A("luis13", 1300, 690, 380, -1, "sleep" if False else "weak", eyes="closed", pose=dict(lean=60, hip=(0, 0.5)))] if False else
                 [A("ana", 700, 1000, 460, 1, "mourn"), A("mazarino", 520, 1000, 470, 1, "idle", brow="sad")], key="interior", cam=("full", "push", None, (0.55, 0.5)), name="muere_luis13",
                 stamps=[(["Luis XIII · † 14 de mayo de 1643"], wt(46, "El 14"), 960, 150, 48)]), ("candle", None))
add(L1(47), face("luis14", "camara_fr", "portrait", "close", key="interior", g=1050, h=420, x=960, tags=None) if False else
    Shot("camara_fr", [A("luis14", 960, 1040, 380, 1, "portrait", view="front")], key="interior", cam=("close", "push", None, PL.face_focus(960, 1040, 380, "close")), name="luis14",
         stamps=[(["Luis XIV · 4 años"], wt(47, "cuatro"), 960, 150, 54)]), ("warm", None))
add(L1(48), Shot("camara_fr", [A("ana", 700, 1000, 480, 1, "idle", view="front34"), A("mazarino", 1220, 1000, 490, -1, "talk", view="front34")], key="interior", cam=("full", "push", None, (0.5, 0.55)),
                 name="regencia", tags=[("Mazarino", "cardenal", wt(48, "Mazarino"), L1(48))]), ("warm", None))
add(L1(49), Shot("rocroi_fuerte@sunset", T("piquero43", 5, 200, 300, 1010, 440, 1, "pike_up", start=170, view="back34"), cam=("wide", "push", None, (0.5, 0.5)), name="a_las_puertas"), ("warm", None))

# =================================================================== P2 — un general de 21 años (50–72)
add(L1(50), Shot("parch", [], name="c2", top=chapter("Un general de veintiún años", "Capítulo dos")), ("paper", None), [("sfx", L0(50), "file:sting", 0.25)])
add(L1(51), Shot("campo_fr", [A("enghien", 960, 1040, 580, 1, "idle", view="front34", brow="focused")], cam=("medium", "push", "low", (0.5, 0.5)), name="enghien",
                 tags=[("Luis de Borbón", "duque de Enghien", wt(51, "Luis"), L1(51))]), ("day", None))
add(L1(52), Shot("parch", [], name="nac_1621", top=calendar(1621, "SEPTIEMBRE", 0.2, "París")), ("paper", None))
add(cut(53, "Con el tiempo"), face("enghien", "campo_fr", "portrait", "close", mouth="smile"), ("day", None))
add(L1(53), Shot("campo_fr@golden", [Rider("enghien", 960, 1000, 470, 1, "rear", hcol="white", weapon="rapier", speed=0)], cam=("full", "push", "low", (0.5, 0.48)), name="gran_conde",
                 top=big_text(["el Gran Condé"], wt(53, "el Gran") - cut(53, "Con el tiempo"), 84, 180)), ("warm", "dust"), [("sun", 960, 400, wt(53, "el Gran"), L1(53))])
add(L1(54), Shot("campo_fr", [A("enghien", 700, 1010, 520, 1, "point"), A("gassion", 1240, 1010, 520, -1, "listen", view="front34")], cam=("full", "push", None, (0.5, 0.55)), name="impulsivo"), ("day", None))
add(L1(55), Shot("campo_fr", [A("gassion", 960, 1040, 580, 1, "idle", view="front34", brow="angry")], cam=("medium", "push", None, (0.5, 0.5)), name="gassion",
                 tags=[("Jean de Gassion", "experto en caballería", wt(55, "Jean"), L1(55))]), ("day", None))
add(L1(56), Shot(DG([with_(U_TER), U_ISE, U_ALB, U_FINF, U_FER, U_ENG]), [], cam=("wide", "push"), name="dg_tamano"), ("paper", None))
add(L1(57), Shot(DG([with_(U_TER), U_ISE, U_ALB, U_FINF, U_FER, U_ENG], labels=[(960, 600, "≈ 20.000+ cada uno", 0.4, 54)]), [], cam=("wide", None), name="dg_cifras"), ("paper", None))
add(L1(58), Shot(DG(BASE_UNITS), [], cam=("medium", "push", None, (0.5, 0.35)), name="dg_composicion"), ("paper", None))
add(L1(59), Shot("rocroi_llano", [], cam=("wide", "push", None, (0.5, 0.55)), name="composicion",
                 under=blocks((260, 820, 4, 2, 260, "valon", 1, "front34"), (760, 860, 4, 2, 280, "italiano", 1, "front34"), (1240, 920, 4, 3, 320, "piquero43", 1, "front34")),
                 stamps=[(["españoles"], wt(59, "veteranos"), 1450, 150, 44), (["italianos"], wt(59, "italianos"), 960, 150, 44), (["alemanes y valones"], wt(59, "alemanes"), 420, 150, 44)]), ("day", None))
add(L1(60), face("enghien", "campo_fr@dusk" if False else "campo_fr@sunset", "address", "close"), ("warm", None))
add(L1(61), Shot("tienda", [A("desertor", 640, 1000, 480, 1, "talk", view="front34"), A("enghien", 1240, 1000, 500, -1, "listen", view="front34")], key="interior", cam=("full", "push", None, (0.5, 0.55)),
                 name="desertor", tags=[("Jean de Beck", "refuerzos españoles en camino", wt(61, "Jean"), L1(61))]), ("candle", None))
add(L1(62), Shot("land_meseta_1@overcast", T("piquero43", 6, -400, 230, 980, 340, 1, "go", route=[(-400, 980), (2200, 980)], start=180, per=1.1) +
                 [A("beck", -700, 1010, 380, 1, "go", route=[(-700, 1010), (2300, 1010)])], cam=("wide", "pan_r", None, (0.5, 0.55)), name="refuerzos"), ("day", "dust"))
add(cut(63, "metió"), Shot("parch", [], name="18mayo", top=calendar(18, "MAYO", 0.1, "1643")), ("paper", None))
add(L1(63), Shot("paso", T("coracero_fr", 0, 0, 0, 0, 0) + T("piquero_fr", 6, -200, 140, 900, 300, 1, "go", route=[(820, 760), (900, 1100)], start=190, per=1.1, horizon=700),
                 cam=("wide", "push", None, (0.5, 0.55)), name="paso_estrecho", stamps=[(["entre bosques y pantanos"], wt(63, "entre bosques"), 960, 150, 50)]), ("day", None))
add(L1(64), Shot("rocroi_llano", [Rider("melo", 700, 1000, 460, 1, "stand", hcol="black", weapon="baston", speed=0), A(cast43.make("mosquetero", 200), 1200, 1000, 440, -1, "look_far")],
                 cam=("full", "push", None, (0.5, 0.55)), name="lo_dejo"), ("day", None))
add(L1(65), Shot("rocroi_llano@golden", [], cam=("extreme_wide", "push", None, (0.5, 0.5)), name="campo_abierto"), ("warm", None))
add(L1(66), face("melo", "rocroi_llano", "address", "close"), ("day", None))
add(L1(67), Shot("parque@bluehour", T("mosquetero", 4, 300, 380, 1000, 420, 1, "idle", start=210, view="side") , cam=("wide", "push", None, (0.5, 0.55)), name="emboscada",
                 over=torches([(200, 800)]), stamps=[(["varios cientos de mosqueteros"], wt(67, "varios"), 960, 150, 48)]), ("night", None))
add(L1(68), Shot(DG(BASE_UNITS + [dict(side="es", kind="inf", keys=[(0, 1650, 560)], w=120, h=50, label="emboscada")]), [], cam=("medium", "push", None, (0.7, 0.55)), name="dg_emboscada"), ("paper", None))
add(L1(69), Shot("campo_fr@bluehour", [A("gassion", 760, 1000, 480, 1, "point"), A(cast43.make("coracero_fr", 220), 1240, 1000, 460, -1, "listen", view="front34")],
                 over=torches([(300, 800), (1600, 800)]), cam=("full", "push", None, (0.5, 0.55)), name="se_enteraron"), ("night", None))
add(L1(70), Shot("parque@dawn", RD("coracero_fr", 3, -300, 420, 1000, 380, 1, "gallop", speed=400, weapon="pistol", start=230) + T("mosquetero", 3, 900, 300, 1010, 420, -1, "collapse", start=235, t0=1.4),
                 cam=("wide", "handheld", None, (0.5, 0.55)), name="deshecha"), ("day", "dust"), [("shake", L0(70) + 1.4, 0.4, 10)])
add(L1(71), Shot("rocroi_llano@dawn", [], cam=("extreme_wide", "push", None, (0.5, 0.5)), name="no_empezado"), ("warm", None))
add(L1(72), face("melo", "tienda", "portrait", "close", key="interior", brow="worried", mouth="frown"), ("candle", None))

# =================================================================== P3 — amanecer en Rocroi (73–93)
add(L1(73), Shot("parch", [], name="c3", top=chapter("Amanecer en Rocroi", "Capítulo tres")), ("paper", None), [("sfx", L0(73), "file:sting", 0.25)])
add(L1(74), Shot("rocroi@dawn", T("artillero43", 2, 300, 420, 1010, 400, 1, "idle", start=240), over=cannons([(440, 1040, 80, 1, 0.6, 2.2), (860, 1050, 84, 1, 1.5, 2.2), (1280, 1040, 80, 1, 2.2, 2.2)]),
                 cam=("wide", "handheld", None, (0.5, 0.55)), name="canones", stamps=[(["4 de la mañana"], L0(74) + 0.3, 960, 150, 52)]), ("warm", "dust"),
    [("shake", L0(74) + 0.6, 0.4, 10), ("shake", L0(74) + 1.5, 0.4, 10), ("shake", L0(74) + 2.8, 0.4, 10)])
add(L1(75), Shot(DG(BASE_UNITS, labels=[(560, 900, "caballería", 0.5, 34), (960, 900, "infantería", 0.9, 34), (1360, 900, "caballería", 1.3, 34)]), [], cam=("wide", None), name="dg_formados"), ("paper", None))
add(L1(76), Shot("rocroi_llano@morning", T("piquero43", 4, 400, 260, 1000, 420, 1, "cheer", start=250), cam=("wide", "push", None, (0.5, 0.55)), name="ganaban"), ("day", None))
add(L1(77), Shot("pantano@morning", [Rider("ferte", 960, 1000, 460, 1, "stand", weapon="rapier", hcol="grey", speed=0)] + RD("coracero_fr", 2, 300, 1100, 990, 380, 1, "trot", speed=0, start=260),
                 cam=("full", "push", None, (0.5, 0.5)), name="la_ferte", tags=[("Marqués de La Ferté", "ala izquierda francesa", wt(77, "marqués"), L1(77))]), ("day", None))
add(L1(78), Shot("pantano@morning", RD("coracero_fr", 3, 200, 480, 1000, 400, 1, "walk", speed=35, start=270, weapon="pistol"), cam=("wide", "push", "dutch", (0.5, 0.6)), name="pantanoso",
                 stamps=[(["terreno pantanoso"], wt(78, "pantanoso"), 960, 150, 52)]), ("day", None))
add(L1(79), Shot("rocroi_llano@morning", [Rider("isenburg", 960, 1000, 470, -1, "stand", weapon="rapier", hcol="black", speed=0)] + RD("coracero_es", 3, 1300, 220, 980, 380, -1, "trot", speed=0, start=280),
                 cam=("full", "push", None, (0.5, 0.5)), name="isenburg", tags=[("Conde de Isenburg", "caballería alemana del rey de España", wt(79, "conde"), L1(79))]), ("day", None))
add(L1(80), Shot("pantano@morning", RD("coracero_es", 4, 2200, -380, 1000, 400, -1, "gallop", speed=520, start=290, weapon="pistol") +
                 RD("coracero_fr", 3, 500, 400, 1010, 380, 1, "gallop", speed=60, start=300, fall_at=[1.0, 1.6, 2.3]),
                 cam=("wide", "handheld", None, (0.5, 0.55)), name="destroza"), ("day", "dust"), [("shake", L0(80) + 1.0, 0.5, 12)])
add(L1(81), Shot("pantano@overcast", [A("ferte", 960, 1000, 480, 1, "kneel_up"), A(cast43.make("coracero_es", 310), 600, 1000, 470, 1, "point"), A(cast43.make("coracero_es", 311), 1400, 1000, 460, -1, "idle", wp="pistol")],
                 cam=("full", "push", None, (0.5, 0.55)), name="ferte_preso"), ("day", None))
add(L1(82), Shot("rocroi_llano@morning", T("coracero_es", 3, 400, 340, 1000, 440, 1, "cheer", start=320), over=cannons([(1300, 1040, 84, -1, None, None)]), cam=("wide", "push", None, (0.5, 0.55)),
                 name="canones_capturados", stamps=[(["¡cañones franceses capturados!"], wt(82, "capturar"), 960, 150, 48)]), ("day", None))
add(L1(83), Shot(DG([U_TER, U_IT, U_AV, with_(U_ISE, keys=[(0, 560, 680)]), U_ALB, U_FINF, with_(U_FER, fade=(0, 1))], labels=[(960, 560, "¿victoria española?", 0.4, 52)]), [], cam=("wide", "push"),
                 name="dg_victoria"), ("paper", None))
add(L1(84), Shot(DG([U_TER, U_IT, U_AV, with_(U_ISE, keys=[(0, 560, 680)]), U_ALB, U_FINF, U_ENG]), [], cam=("medium", "push", None, (0.7, 0.55)), name="dg_otro_extremo"), ("paper", None))
add(cut(85, "la que mandaba"), Shot("rocroi_llano@morning", [Rider("enghien_casco", 400, 1000, 470, 1, "gallop", weapon="rapier", hcol="white", speed=360)] +
                                   [Rider("gassion", 100, 1030, 440, 1, "gallop", weapon="pistol", hcol="bay", speed=360)] + RD("caballero_fr", 3, -400, -300, 990, 380, 1, "gallop", speed=360, start=330),
                                   cam=("wide", "handheld", None, (0.5, 0.55)), name="carga_enghien"), ("day", "dust"))
add(L1(85), Shot("rocroi_llano@morning", [Rider("alburquerque", 960, 1000, 460, -1, "rear", hcol="chestnut", weapon="rapier", speed=0)], cam=("full", "push", None, (0.5, 0.5)), name="alburquerque",
                 tags=[("Duque de Alburquerque", "caballería española, ala izquierda", wt(85, "duque"), L1(85))]), ("day", None))
add(L1(86), Shot(DG([U_TER, U_IT, U_AV, with_(U_ISE, keys=[(0, 560, 680)]), with_(U_ALB, fade=(0.2, 1.2)), U_FINF, with_(U_ENG, keys=[(0, 1360, 760), (1.2, 1360, 450)])]), [], cam=("medium", None, None, (0.7, 0.55)),
                 name="dg_deshicieron"), ("paper", None))
add(L1(87), face("enghien_casco", "rocroi_llano", "portrait", "close", brow="focused"), ("day", None))
add(L1(88), Shot(DG([U_TER, U_IT, U_AV, with_(U_ISE, keys=[(0, 560, 680)]), U_FINF, with_(U_ENG, keys=[(0, 1360, 450), (2.5, 1150, 200), (6.0, 700, 200)])],
                    arrows=[([(1360, 450), (1150, 200), (700, 200)], 0.3, 6.5, "fr")], title="por detrás de las líneas españolas"), [], cam=("wide", None), name="dg_cabalga"), ("paper", None))
add(L1(89), Shot(DG([U_TER, U_IT, U_AV, with_(U_ISE, keys=[(0, 560, 680)]), U_FINF, with_(U_ENG, keys=[(0, 700, 200), (3.5, 560, 600)])],
                    arrows=[([(700, 200), (560, 600)], 0.2, 3.5, "fr")], labels=[(560, 860, "7 de la mañana", 0.4, 40)]), [], cam=("medium", "push", None, (0.35, 0.5)), name="dg_espalda"), ("paper", None))
add(L1(90), Shot("pantano@morning", RD("coracero_fr", 3, -300, 400, 1000, 400, 1, "gallop", speed=420, weapon="pistol", start=340) +
                 RD("coracero_es", 3, 1100, 300, 1010, 400, -1, "gallop", speed=60, start=350, fall_at=[1.2, 1.8, 2.6]), cam=("wide", "handheld", "dutch", (0.5, 0.55)), name="isenburg_hundido"),
    ("day", "dust"), [("shake", L0(90) + 1.3, 0.4, 12)])
add(L1(91), Shot("pantano@overcast", [A("isenburg", 960, 1000, 520, 1, "collapse")], cam=("medium", "push", "high", (0.5, 0.55)), name="isenburg_herido"), ("day", None))
add(L1(92), Shot(DG([U_TER, U_IT, U_AV, U_FINF, with_(U_ENG, keys=[(0, 560, 600)]), with_(U_FER, keys=[(0, 560, 760)])], labels=[(960, 600, "sin caballería", 0.5, 50)]), [], cam=("wide", None),
                 name="dg_sin_cab"), ("paper", None))
add(L1(93), Shot("rocroi_llano@morning", [], cam=("extreme_wide", "push", "high", (0.5, 0.62)), name="solos", under=sq(h=160, cy=820, w=1000, depth=240, fire=False)), ("day", None))

# =================================================================== P4 — el cuadro (94–121)
add(L1(94), Shot("parch", [], name="c4", top=chapter("El cuadro", "Capítulo cuatro")), ("paper", None), [("sfx", L0(94), "file:sting", 0.25)])
add(L1(95), Shot("rocroi@morning", [], cam=("wide", "push", "high", (0.5, 0.62)), name="lo_que_vino", under=sq()), ("day", "dust"))
add(L1(96), Shot("rocroi_llano@morning", T("artillero43", 3, 900, 240, 1000, 420, -1, "go", route=[(900, 1000), (-400, 1000)], run=True, start=360),
                 over=cannons([(1400, 1040, 80, -1, None, None), (1700, 1050, 84, -1, None, None)]), cam=("wide", "push", None, (0.5, 0.55)), name="abandonan_piezas"), ("day", None))
add(L1(97), Shot("rocroi_llano@morning", T("valon", 6, 600, 200, 980, 360, -1, "go", route=[(600, 980), (-700, 980)], start=370, per=1.0), cam=("wide", "pan_l", None, (0.5, 0.55)), name="retaguardia"), ("day", "dust"))
add(L1(98), Shot("rocroi_llano@morning", [], cam=("wide", "push", None, (0.5, 0.55)), name="italianos",
                 under=blocks((1500, 900, 5, 3, 320, "italiano", -1, "back34", True, "up")), stamps=[(["los tercios italianos"], wt(98, "italianos"), 960, 150, 48)]), ("day", None))
add(cut(99, "antes de lograr"), face("melo", "rocroi_llano@morning", "address", "close", brow="sad"), ("day", None))
add(L1(99), Shot("rocroi_llano@morning", [Rider("melo", 700, 1000, 440, -1, "gallop", hcol="black", speed=500)], cam=("wide", "pan_l", None, (0.5, 0.55)), name="melo_escapa"), ("day", "dust"))
add(L1(100), Shot("rocroi@morning", [], cam=("wide", "push", "low", (0.5, 0.6)), name="no_se_movieron", under=sq(h=210, cy=820)), ("day", "dust"), [("punch", L0(100) + 0.6, 0.06)])
add(cut(101, "cerraron filas"), Shot("rocroi_llano", [A("guardia", 960, 1010, 560, 1, "idle", view="front34", wp="banner_borgona", brow="focused")] + T("piquero43", 4, 300, 440, 990, 420, 1, "pike_up", start=380),
                                     cam=("full", "push", "low", (0.5, 0.5)), name="tercios_nombres",
                                     stamps=[(["Velandia"], wt(101, "Velandia"), 480, 150, 44), (["Villalba"], wt(101, "Villalba"), 960, 150, 44), (["Garcíez"], wt(101, "Garcíez"), 1440, 150, 44)]), ("day", None))
add(L1(101), Shot("rocroi@morning", [], cam=("wide", "pull", "high", (0.5, 0.62)), name="gran_cuadro", under=sq(w=1350, depth=360, h=200)), ("day", "dust"))
add(L1(102), Shot("rocroi@morning", RD("coracero_fr", 2, 300, 600, 1060, 340, 1, "rear", speed=0, start=390), cam=("wide", "push", None, (0.5, 0.6)), name="dificil", under=sq(h=170, cy=780)), ("day", None))
add(L1(103), Shot("rocroi_llano", T("piquero43", 5, 1200, 120, 1000, 440, -1, "pike", start=400, push=0.15) + RD("coracero_fr", 1, 300, 0, 1010, 440, 1, "rear", speed=0, start=405),
                 cam=("wide", "push", "low", (0.5, 0.55)), name="muro_acero", stamps=[(["un muro de puntas de acero"], L0(103) + 0.3, 960, 150, 48)]), ("day", None))
add(L1(104), Shot("rocroi_llano", T("mosquetero", 4, 400, 300, 1000, 440, 1, "mosquete", start=410, per=2.6), cam=("wide", "handheld", None, (0.5, 0.55)), over=smoke_field(4, 700, 5, 70), name="esquinas"),
    ("day", "dust"))
add(L1(105), Shot("rocroi@morning", T("piquero43", 2, 560, 800, 1010, 420, 1, "pike_up", start=420), cam=("full", "push", None, (0.5, 0.55)), name="fontaine_centro",
                 under=lambda pen, t, D: (actions3.sedan_chair(pen, 960, 1010, 500, 1), Hum("fontaine", 960, 1010, 500, 1, "gout_sit").draw(pen, t, D, "morning")),
                 tags=[("Conde de Fontaine", "más de 60 años", wt(105, "conde"), L1(105))]), ("day", None))
add(L1(106), face("fontaine", "rocroi@morning", "portrait", "close", brow="focused", mouth="frown"), ("day", None))
add(L1(107), Shot("rocroi@overcast", T("piquero43", 2, 560, 800, 1010, 420, 1, "mourn", start=430), cam=("full", "pull", "high", (0.5, 0.55)), name="fontaine_muere",
                 under=lambda pen, t, D: (actions3.sedan_chair(pen, 960, 1010, 500, 1), Hum("fontaine", 960, 1010, 500, 1, "gout_sit", eyes="closed", pose=dict(lean=24, tilt=30, armN=(4, 10))).draw(pen, t, D, "overcast")),
                 over=smoke_field(3, 760, 7, 80)), ("day", None))
add(L1(108), face("enghien", "rocroi_llano@overcast", "address", "close", brow="sad"), ("day", None))
add(L1(109), Shot("rocroi", RD("coracero_fr", 4, -600, 420, 1050, 300, 1, "gallop", speed=360, weapon="pistol", start=440), cam=("wide", "handheld", None, (0.5, 0.6)), name="una_y_otra", under=sq(h=170, cy=780)),
    ("day", "dust"), [("shake", L0(109) + 1.4, 0.4, 8)])
add(cut(110, "Después"), Shot("rocroi", T("piquero_fr", 5, -200, 160, 1040, 300, 1, "charge", route=[(-200, 1040), (500, 1040)], start=450), cam=("wide", "push", None, (0.5, 0.6)), name="infanteria_fr",
                             under=sq(h=170, cy=780)), ("day", "dust"))
add(L1(110), Shot("rocroi", RD("coracero_fr", 3, -400, 300, 1050, 300, 1, "gallop", speed=380, weapon="pistol", start=460) + RD("coracero_fr", 3, 2300, -300, 1060, 300, -1, "gallop", speed=380, weapon="pistol", start=465),
                  cam=("wide", "handheld", None, (0.5, 0.6)), name="varios_lados", under=sq(h=170, cy=780)), ("day", "dust"))
add(L1(111), Shot("rocroi_llano", RD("coracero_fr", 3, 900, 300, 1000, 400, -1, "gallop", speed=420, weapon="pistol", start=470) + T("piquero43", 3, 300, 160, 1000, 440, 1, "pike", start=475, push=0.5),
                  cam=("wide", "handheld", "dutch", (0.5, 0.55)), name="rechazados"), ("day", "dust"))
add(L1(112), Shot("rocroi@golden", [], cam=("wide", "push", "high", (0.5, 0.62)), name="aguanto", under=sq(gaps=0.1)), ("warm", "dust"))
add(L1(113), Shot("parch", [], name="pensemos", top=big_text(["Pensemos…"], 0.1, 90, 520, box=False)), ("paper", None))
add(L1(114), Shot("rocroi@dawn", T("piquero43", 4, 400, 300, 1000, 440, 1, "weak", start=480), cam=("wide", "push", None, (0.5, 0.55)), name="en_pie"), ("warm", None))
add(L1(115), Shot("rocroi_llano@morning", T("piquero43", 3, 500, 380, 1000, 440, -1, "look_far", start=490, view="back34"), cam=("wide", "push", None, (0.5, 0.55)), name="vieron_huir"), ("day", None))
add(L1(116), Shot(("map", "flandes43"), [], cam=("medium", "push", None, (0.55, 0.55)), name="beck_lejos",
                  top=[route([(1369, 806), (1200, 700), (1080, 640)], 0.2, 3.5, ES), pulse(988, 601, 0.3), mlabel(1250, 760, "Beck: a pocas horas", 1.0, 36)]), ("paper", None))
add(L1(117), Shot("rocroi_llano", T("mosquetero", 2, 300, 300, 1000, 440, 1, "mosquete", start=500, per=3.0) + T("piquero43", 3, 1000, 200, 1000, 440, 1, "pike", start=505, push=0.4),
                  cam=("wide", "handheld", None, (0.5, 0.55)), name="mantenian"), ("day", "dust"))
add(L1(118), face("enghien_casco", "rocroi_llano", "point_cam", "close"), ("day", None))
add(L1(119), Shot("rocroi_llano", T("artillero43", 3, 300, 400, 1010, 400, 1, "idle", start=510), over=cannons([(460, 1040, 84, 1, 0.8, 2.0), (880, 1050, 88, 1, 1.6, 2.0), (1300, 1040, 84, 1, 2.4, 2.0)]),
                  cam=("wide", "handheld", None, (0.5, 0.55)), name="artilleria_cuadro", stamps=[(["también los cañones capturados"], wt(119, "también"), 960, 150, 46)]), ("day", "dust"),
    [("shake", L0(119) + 0.8, 0.4, 10), ("shake", L0(119) + 1.6, 0.4, 10), ("shake", L0(119) + 2.4, 0.4, 10)])
add(L1(120), Shot("rocroi@overcast", [], cam=("wide", "push", "high", (0.5, 0.62)), name="huecos", under=sq(gaps=lambda t: 0.1 + 0.08 * t)), ("day", "dust"), [("shake", L0(120) + 0.5, 0.3, 8)])
add(L1(121), Shot("rocroi@overcast", [], cam=("wide", "pull", "high", (0.5, 0.62)), name="no_cerrar", under=sq(gaps=0.4, fire=False)), ("day", None))

# =================================================================== P5 — la rendición (122–139)
add(L1(122), Shot("parch", [], name="c5", top=chapter("La rendición", "Capítulo cinco")), ("paper", None), [("sfx", L0(122), "file:sting", 0.25)])
add(L1(123), Shot("rocroi@overcast", [A(cast43.make("piquero43", 520), 960, 1010, 520, 1, "idle", view="front34", wp="banner_borgona", brow="sad")] + T("mosquetero", 2, 500, 900, 1000, 460, 1, "idle", start=521),
                  cam=("full", "push", None, (0.5, 0.5)), name="parlamentar", stamps=[(["9:30 de la mañana"], L0(123) + 0.3, 960, 150, 52)]), ("day", None))
add(L1(124), face("enghien", "rocroi_llano@overcast", "address", "close", mouth="smile"), ("day", None))
add(L1(125), Shot("rocroi_llano@overcast", [Rider("enghien", 300, 1000, 460, 1, "walk", weapon="rapier", hcol="white", speed=90)] + RD("caballero_fr", 2, 0, -260, 1020, 420, 1, "walk", speed=90, start=530),
                  cam=("wide", "pan_r", None, (0.5, 0.55)), name="avanza"), ("day", None))
add(L1(126), Shot("rocroi_llano@overcast", T("mosquetero", 3, 1100, 240, 1000, 440, -1, "aim", start=540, fire_at=0.8), cam=("wide", "handheld", None, (0.5, 0.55)), name="disparos"), ("day", "dust"),
    [("shake", L0(126) + 0.8, 0.4, 10)])
add(L1(127), Shot("rocroi_llano@overcast", [Rider("enghien", 700, 1000, 460, 1, "rear", weapon="rapier", hcol="white", speed=0)] + T("mosquetero", 2, 1500, 200, 1000, 440, -1, "mosquete", start=545, per=2.4),
                  cam=("wide", "handheld", None, (0.5, 0.55)), name="contra_duque"), ("day", "dust"))
add(L1(128), Shot("rocroi_llano@overcast", [A("gassion", 760, 1010, 520, 1, "shout"), A(cast43.make("coracero_fr", 550), 1200, 1000, 480, -1, "shout")], cam=("full", "push", None, (0.5, 0.55)),
                  name="traicion"), ("day", None), [("s", "anger", 800, 420, L0(128) + 0.3, L1(128))])
add(L1(129), Shot("rocroi@overcast", RD("coracero_fr", 4, -500, 420, 1050, 320, 1, "gallop", speed=420, weapon="pistol", start=560), cam=("wide", "handheld", "dutch", (0.5, 0.6)), name="sin_cuartel",
                  under=sq(gaps=0.45, h=170, cy=780)), ("day", "dust"), [("shake", L0(129) + 1.0, 0.6, 12)])
add(L1(130), Shot("parch", [], name="version", top=big_text(["la versión más conocida"], 0.1, 66, 520)), ("paper", None))
add(L1(131), Shot("parch", [], name="fuentes_es", top=letter_card(["Fuentes españolas…"], 0.1)), ("paper", None))
add(L1(132), Shot("rocroi_llano@golden", T("piquero43", 6, -200, 220, 1000, 400, 1, "go", route=[(-200, 1000), (2300, 1000)], start=570, per=1.2) +
                  [A("guardia", -600, 1010, 430, 1, "go", route=[(-600, 1010), (2400, 1010)], wp="banner_borgona")], cam=("wide", "pan_r", "low", (0.5, 0.55)), name="condiciones",
                  stamps=[(["la vida · la libertad · banderas y armas"], wt(132, "conservar"), 960, 150, 44)]), ("warm", "dust"))
add(L1(133), Shot("rocroi_llano@golden", [A(cast43.make("piquero43", 580), 700, 1010, 500, 1, "bow"), A("gassion", 1240, 1010, 500, -1, "salute")], cam=("full", "push", None, (0.5, 0.55)), name="garciez",
                  stamps=[(["tercio de Garcíez"], wt(133, "Garcíez"), 960, 150, 52)]), ("warm", None))
add(L1(134), Shot("rocroi_llano@sunset", T("piquero43", 4, 400, 300, 1000, 440, 1, "pike_up", start=590, view="front34"), cam=("wide", "push", None, (0.5, 0.55)), name="pactando"), ("warm", None))
add(L1(135), Shot("parch", [], name="albi", top=letter_card(["«…después de que todo", "estuviese perdido,", "menos su honor»"], 0.1)), ("paper", None), [("sfx", wt(135, "aquel"), "file:sting", 0.2)])
add(L1(136), Shot("rocroi@sunset", [], cam=("extreme_wide", "push", None, (0.5, 0.5)), name="frase", under=sq(gaps=0.4, h=150, cy=820, w=1000, depth=240, fire=False)), ("warm", None))
add(L1(137), Shot("rocroi_llano@sunset", [A(cast43.make("coracero_fr", 600), 700, 1010, 520, 1, "talk"), A(cast43.make("piquero43", 601), 1240, 1010, 500, -1, "listen", view="front34", brow="focused")],
                  cam=("full", "push", None, (0.5, 0.55)), name="pregunta"), ("warm", None))
add(L1(138), face(cast43.make("piquero43", 601), "rocroi_llano@sunset", "address", "extreme_close", brow="angry"), ("warm", None), [("punch", wt(138, "Contad"), 0.08)])
add(L1(139), Shot("parch", [], name="leyenda", top=big_text(["«Contad los muertos»", "— casi seguro, una leyenda"], 0.1, 60, 520)), ("paper", None))

# =================================================================== P6 — las cifras (140–153)
add(L1(140), Shot("parch", [], name="c6", top=chapter("Las cifras", "Capítulo seis")), ("paper", None), [("sfx", L0(140), "file:sting", 0.25)])
add(L1(141), Shot("parch", [], name="prudentes", top=big_text(["las cifras «bailan»"], 0.3, 80, 520)), ("paper", None))
def bars(items, at=0.2):
    """animated bar chart: [(label, lo, hi, colour)] (hi=None for a single value)"""
    def f(pen, t, D):
        mx = max((it[2] or it[1]) for it in items)
        for i, (lab, lo, hi, col) in enumerate(items):
            y = 360 + i * 200; u = ease_out(prog(t, at + i * 0.4, at + i * 0.4 + 0.9))
            L = 1100 * (lo / mx) * u; pen.poly([(560, y), (560 + L, y), (560 + L, y + 90), (560, y + 90)], fill=col, outline=OUT, w=4)
            if hi:
                L2 = 1100 * (hi / mx) * u; pen.poly([(560 + L, y + 18), (560 + L2, y + 18), (560 + L2, y + 72), (560 + L, y + 72)], fill=col + (120,), outline=OUT, w=3)
            pen.text((520, y + 45), lab, F("BOOKOSB.TTF", 40), fill=(70, 40, 28), anchor="rm")
            txt = f"{lo:,}".replace(",", ".") + (f" – {hi:,}".replace(",", ".") if hi else "")
            if u > 0.6: pen.text((560 + (1100 * ((hi or lo) / mx)) * u + 20, y + 45), txt, F("BOOKOSB.TTF", 40), fill=(70, 40, 28), anchor="lm")
    return f
add(L1(142), Shot("parch", [], name="perdidas_fr", top=bars([("Francia", 2000, 4000, FR)])), ("paper", None))
add(L1(144), Shot("parch", [], name="perdidas_es", top=bars([("Francia", 2000, 4000, FR), ("España", 4000, 8000, ES)])), ("paper", None))
add(L1(145), Shot("parch", [], name="prisioneros", top=bars([("España · muertos", 4000, 8000, ES), ("prisioneros", 3000, 5000, (120, 100, 90))], 0.0)), ("paper", None))
add(L1(146), Shot("tienda", [A("melo", 960, 1000, 540, 1, "write")], key="interior", cam=("full", "push", None, (0.5, 0.55)), name="segun_melo",
                  stamps=[(["≈ 6.000 muertos y heridos"], wt(146, "seis"), 960, 150, 46), (["≈ 4.000 capturados"], wt(146, "cuatro"), 960, 250, 46)]), ("candle", None))
add(L1(147), Shot("rocroi_llano@overcast", T("piquero43", 3, 300, 200, 1000, 420, 1, "go", route=[(300, 1000), (900, 1000)], start=610, stop_act="idle", per=1.3) +
                  T("coracero_fr", 3, 1700, -200, 1000, 420, -1, "go", route=[(1700, 1000), (1100, 1000)], start=615, stop_act="idle", per=1.3), cam=("wide", "push", None, (0.5, 0.55)), name="canje",
                  stamps=[(["canje por los presos de Honnecourt"], wt(147, "canjeados"), 960, 150, 44)]), ("day", None))
add(L1(148), Shot("campo_fr@golden", T("coracero_fr", 3, 400, 400, 1000, 440, 1, "cheer", start=620), over=cannons([(1450, 1040, 84, -1, None, None)]), cam=("wide", "push", None, (0.5, 0.55)),
                  name="banderas", under=lambda pen, t, D: [ren.banner(pen, (1000 + k * 90, 1000), 360, t + k, "borgona", -1) for k in range(4)],
                  stamps=[(["toda la artillería · ≈ 200 banderas"], wt(148, "toda"), 960, 150, 44)]), ("warm", None))
add(L1(149), Shot("rocroi_llano@overcast", [Rider("melo", 1600, 1000, 440, -1, "gallop", hcol="black", speed=520)], cam=("wide", "pan_l", None, (0.5, 0.55)), name="baston",
                  under=lambda pen, t, D: ren.baston(pen, (900, 1010), 80, 380)), ("day", "dust"))
def people(n_dark, total=12, at=0.3):
    def f(pen, t, D):
        for i in range(total):
            x = 960 + (i - (total - 1) / 2) * 120; y = 600; dark = i < n_dark and t > at + 0.8
            col = (176, 40, 36) if dark else (200, 186, 160)
            pen.ellipse(x, y - 90, 30, 30, fill=col, outline=OUT, w=4); pen.poly([(x - 40, y + 80), (x + 40, y + 80), (x + 30, y - 50), (x - 30, y - 50)], fill=col, outline=OUT, w=4)
    return f
add(L1(150), Shot("parch", [], name="uno_de_tres", top=[people(4), big_text(["1 de cada 3"], 0.6, 70, 880, box=False)]), ("paper", None))
add(L1(151), Shot("parch", [], name="mas_mitad", top=[people(7), big_text(["más de la mitad"], 0.3, 70, 880, box=False)]), ("paper", None))
add(L1(152), Shot("rocroi@sunset", [], cam=("extreme_wide", "pull", None, (0.5, 0.5)), name="grave", under=sq(gaps=0.5, h=150, cy=820, w=1000, depth=240, fire=False)), ("warm", None))
add(L1(153), Shot("parch", [], name="final_q", top=big_text(["¿el final de los tercios?"], 0.1, 76, 520)), ("paper", None))

# =================================================================== P7 — ¿el fin de una leyenda? (154–180)
add(L1(154), Shot("parch", [], name="c7", top=chapter("¿El fin de una leyenda?", "Capítulo siete")), ("paper", None), [("sfx", L0(154), "file:sting", 0.25)])
add(L1(155), face("guardia", "flandes", "present", "medium_close"), ("day", None))
add(cut(156, "pero no"), Shot("rocroi_fuerte@golden", T("piquero_fr", 4, 600, -200, 1000, 400, -1, "go", route=[(600, 1000), (-400, 1000)], start=630), cam=("wide", "push", None, (0.5, 0.5)), name="levantan"), ("warm", None))
add(L1(157), Shot(("map", "flandes43"), [], cam=("wide", "push", None, (0.6, 0.6)), name="thionville",
                  top=[lambda pen, t, D: cross_out(pen, 948, 330, 40, prog(t, 0.2, 0.8)), route([(988, 601), (1200, 720), (1369, 806)], wt(157, "Thionville") - L0(156), wt(157, "Thionville") - L0(156) + 1.5, FR),
                       mlabel(1369, 860, "Thionville · agosto", wt(157, "agosto") - L0(156), 38)]), ("paper", None))
add(L1(158), Shot("flandes", T("piquero43", 6, -200, 220, 980, 380, 1, "go", route=[(-200, 980), (2200, 980)], start=640, per=1.0), cam=("wide", "pan_r", None, (0.5, 0.55)), name="reorganizan"), ("day", "dust"))
add(L1(159), Shot("flandes@golden", [], cam=("wide", "push", None, (0.5, 0.55)), name="decenas_miles",
                  under=blocks((200, 820, 6, 2, 240, "piquero43", 1, "side", False, "up"), (700, 880, 6, 3, 280, "mosquetero", 1, "side"), (1100, 960, 6, 3, 320, "piquero43", 1, "side", False, "up")),
                  stamps=[(["diciembre de 1643"], L0(159) + 0.3, 960, 150, 50)]), ("warm", None))
add(L1(160), Shot("parch", [], name="de_donde", top=big_text(["¿de dónde sale la idea?"], 0.1, 76, 520)), ("paper", None))
add(cut(161, "que convirtió"), Shot("gazette", [A("renaudot", 900, 1000, 520, 1, "read_letter")], key="interior", cam=("full", "push", None, (0.5, 0.55)), name="gazette",
                                    tags=[("Théophraste Renaudot", "la Gazette, 1631", wt(161, "Théophraste"), cut(161, "que convirtió"))]), ("warm", None))
def newspaper(at):
    def f(pen, t, D):
        u = prog(t, at, at + 0.5)
        if u <= 0: return
        s = 0.7 + 0.3 * back_out(u); cx, cy = 960, 540; w_, h_ = 640 * s, 820 * s; a = int(255 * clamp(u * 2))
        pen.poly([(cx - w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy - h_ / 2 + 10), (cx + w_ / 2, cy + h_ / 2), (cx - w_ / 2, cy + h_ / 2 - 6)], fill=(244, 236, 214, a), outline=OUT + (a,), w=4)
        pen.text((cx, cy - h_ / 2 + 70 * s), "GAZETTE", F("BOOKOSB.TTF", 80 * s), fill=(40, 30, 24), alpha=a)
        pen.text((cx, cy - h_ / 2 + 150 * s), "Victoire de Rocroy", F("BOOKOSBI.TTF", 44 * s), fill=(90, 40, 30), alpha=a)
        for j in range(12): pen.line([(cx - w_ * 0.4, cy - h_ * 0.2 + j * 34 * s), (cx + w_ * 0.4 - (j % 3) * 30, cy - h_ * 0.2 + j * 34 * s)], (130, 110, 90, a), 5)
    return f
add(L1(161), Shot("gazette", [], key="interior", cam=("wide", None), name="gesta", top=newspaper(0.1)), ("warm", None))
add(L1(162), Shot("camara_fr", [A("luis14", 960, 1000, 380, 1, "cheer", view="front")], key="interior", cam=("full", "push", None, (0.5, 0.6)), name="triunfo_luis14"), ("warm", None))
add(L1(163), Shot("parch", [], name="mito_nace", top=big_text(["el mito de Rocroi"], 0.2, 84, 520)), ("paper", None))
add(L1(164), face("guardia", "flandes@golden", "address", "close"), ("warm", None))
add(L1(165), Shot("rocroi@sunset", [A("guardia", 960, 1040, 600, 1, "idle", view="front34", wp="banner_borgona")], cam=("full", "push", "low", (0.5, 0.5)), name="derrota_heroica"), ("warm", "dust"),
    [("sun", 960, 420, L0(165) + 0.5, L1(165))])
add(cut(166, "el viejo"), Shot("rocroi@golden", [], cam=("wide", "push", "high", (0.5, 0.62)), name="sim_cuadro", under=sq()), ("warm", None))
add(cut(166, "el prisionero"), Shot("rocroi@golden", [], cam=("full", "push", None, (0.5, 0.55)), name="sim_silla",
                                    under=lambda pen, t, D: (actions3.sedan_chair(pen, 960, 1010, 500, 1), Hum("fontaine", 960, 1010, 500, 1, "gout_sit").draw(pen, t, D, "golden"))), ("warm", None))
add(L1(166), face(cast43.make("piquero43", 601), "rocroi_llano@sunset", "portrait", "close", brow="angry"), ("warm", None))
add(L1(167), Shot("parch", [], name="simbolo", top=[lambda pen, t, D: ren.saltire(pen, (960, 480), 160 * ease_out(prog(t, 0.1, 0.8)) + 1, ES, 10), big_text(["un símbolo"], 0.8, 70, 820, box=False)]), ("paper", None))
add(L1(168), Shot("parch", [], name="16_anos", top=big_text(["1643 → 1659", "16 años más de guerra"], 0.2, 66, 520)), ("paper", None))
add(L1(169), Shot("land_valle_1", T("piquero43", 3, 400, 160, 1000, 420, 1, "pike", start=650) + T("piquero_fr", 3, 1500, -160, 1000, 420, -1, "block", start=655), cam=("wide", "handheld", None, (0.5, 0.55)),
                  over=smoke_field(4, 720, 9, 70), name="siguieron"), ("day", "dust"))
add(L1(170), Shot("valenciennes", T("piquero43", 5, 200, 260, 1000, 400, 1, "cheer", start=660), cam=("wide", "push", None, (0.5, 0.5)), name="valenciennes",
                  stamps=[(["Valenciennes · 1656"], wt(170, "Valenciennes"), 960, 150, 54)]), ("day", None))
add(L1(171), Shot("parch", [], name="ironia", top=big_text(["la mayor ironía"], 0.2, 84, 520)), ("paper", None))
add(L1(172), Shot("valenciennes@golden", [A("enghien", 960, 1040, 0, 1, "idle")][:0], cam=("wide", "push", None, (0.5, 0.5)), name="quien", top=big_text(["¿Quién?"], 0.2, 110, 300)), ("warm", None))
add(L1(173), Shot("valenciennes", [A("enghien", 960, 1040, 600, 1, "portrait", view="front", sash=None) if False else
                                   Hum("conde_es", 960, 1040, 600, 1, "portrait", view="front")], cam=("close", "push", None, PL.face_focus(960, 1040, 600, "close")), name="conde_es",
                  tags=[("el Gran Condé", "ahora, del lado español", wt(173, "el Gran"), L1(173))]), ("day", None), [("punch", wt(173, "el Gran"), 0.08)])
add(L1(174), Shot("campo_imp", [A("conde_es", 760, 1010, 520, 1, "point"), A(cast43.make("piquero43", 670), 1240, 1000, 480, -1, "salute")], cam=("full", "push", None, (0.5, 0.55)), name="fronda",
                  stamps=[(["la Fronda (1648–1653)"], wt(174, "la Fronda"), 960, 150, 48)]), ("day", None))
add(L1(175), Shot("dunas", T("piquero43", 3, 300, 200, 980, 400, 1, "pike", start=680) + RD("coracero_fr", 3, 2100, -360, 1000, 360, -1, "gallop", speed=400, weapon="pistol", start=685),
                  cam=("wide", "handheld", None, (0.5, 0.55)), name="dunas", stamps=[(["las Dunas · 1658"], wt(175, "las Dunas"), 960, 150, 54)]), ("day", "dust"))
add(L1(176), Shot("bidasoa", [], cam=("wide", "push", None, (0.5, 0.55)), name="pirineos", stamps=[(["Paz de los Pirineos · 1659"], wt(176, "1659"), 960, 150, 50)]), ("day", None))
add(L1(177), Shot(("map", "europa43"), [], cam=("wide", "push", None, (0.5, 0.45)), name="nueva_potencia", top=[pulse(911, 308, 0.3, FR, 50), mlabel(911, 400, "nueva gran potencia", 0.8, 42)]), ("paper", None))
add(L1(178), Shot("land_meseta_2@golden", T("piquero43", 5, 300, 300, 1000, 440, 1, "pike_up", start=690, view="front34"), cam=("wide", "push", "low", (0.5, 0.55)), name="no_desaparecieron"), ("warm", None))
add(L1(179), Shot("land_meseta_1", T("mosquetero", 6, -300, 240, 980, 400, 1, "go", route=[(-300, 980), (2300, 980)], start=700, per=1.0), cam=("wide", "pan_r", None, (0.5, 0.55)), name="regimientos",
                  stamps=[(["→ regimientos, siglo XVIII"], wt(179, "regimientos") - 0.8, 960, 150, 48)]), ("day", "dust"))
add(L1(180), Shot("soria9", T("soldado_hoy" if False else "piquero43", 0, 0, 0, 0, 0) + [A("soldado_hoy", 600 + i * 240, 1000, 400, 1, "salute", view="front34") for i in range(4)],
                  cam=("wide", "push", None, (0.5, 0.5)), name="soria9", stamps=[(["Tercio Sangriento"], wt(180, "Tercio"), 960, 150, 52), (["Regimiento Soria nº 9"], wt(180, "Regimiento"), 960, 250, 48)]), ("day", None))

# =================================================================== P8 — epílogo (181–191)
add(L1(181), Shot("rocroi@sunset", [], cam=("extreme_wide", "push", None, (0.5, 0.5)), name="aviso", under=sq(h=150, cy=820, w=1000, depth=240, fire=False)), ("warm", None))
add(L1(182), Shot("land_meseta_3@golden", T("piquero43", 5, -200, 260, 980, 400, 1, "go", route=[(-200, 980), (2200, 980)], start=710), cam=("wide", "pan_r", None, (0.5, 0.55)), name="no_desaparecen"), ("warm", "dust"))
add(L1(183), Shot("rocroi@golden", [A("guardia", 960, 1040, 620, 1, "idle", view="front34", wp="banner_borgona", brow="focused")], cam=("full", "push", "low", (0.5, 0.48)), name="nace_leyenda",
                  top=big_text(["el día en que nació su leyenda"], 1.2, 60, 180)), ("warm", "dust"), [("sun", 960, 420, L0(183) + 0.6, L1(183))])
add(L1(184), face("enghien", "campo_fr@golden", "portrait", "close", mouth="smile"), ("warm", None))
add(L1(185), Shot("rocroi@sunset", [], cam=("wide", "push", "high", (0.5, 0.62)), name="la_memoria", under=sq(fire=False), top=big_text(["la memoria"], wt(185, "la memoria") - L0(185), 90, 180)), ("warm", None))
add(L1(186), Shot("parch", [], name="albi2", top=letter_card(["«…sus derrotas gloriosas", "como un motivo de orgullo»"], 0.1)), ("paper", None))
add(L1(187), Shot("rocroi@sunset", [], cam=("extreme_wide", "pull", None, (0.5, 0.5)), name="tan_gloriosas", under=sq(h=150, cy=820, w=1000, depth=240, fire=False)), ("warm", None))
add(L1(188), face("guardia", "flandes", "point_cam", "close"), ("day", None))
add(L1(189), Shot("parch", [], name="comentarios", top=[lambda pen, t, D: [comment(pen, 960, 360 + k * 180, prog(t, 0.2 + k * 0.4, 0.5 + k * 0.4), k) for k in range(3)]]), ("paper", None))
add(L1(190), Shot("parch", [], name="sub_final", top=sub_card), ("paper", None), [("sun", 960, 560, L0(190) + 0.1, L1(190)), ("punch", L0(190) + 0.2, 0.06)])
add(TOTAL_VO + 1.5, face("guardia", "rocroi@sunset", "wave_cam", "medium_close"), ("warm", None))
SHOTS = S

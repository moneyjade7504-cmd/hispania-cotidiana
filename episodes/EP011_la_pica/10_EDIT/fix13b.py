from fix11h import sub, rd, wr
sub('dsl11.py', ('"recibe", "go", "argue", "point", "reload"', '"recibe", "go", "argue", "reload"'), ('"descarga": ("front34", "side", "back34", "front34"), "go"', '"descarga": ("side", "front34", "side", "back34"), "go"'))
sub('ren.py', ('''        pen.line([Q(-0.24, -0.72), Q(-0.42, -0.38)], tn(STEEL_H), lw * 1.4)
    elif head == "yelmo":''', '''        pen.line([Q(-0.24, -0.72), Q(-0.42, -0.38)], tn(STEEL_H), lw * 1.4)
        if back: pen.poly([Q(-0.60, -0.06), Q(0.60, -0.06), Q(0.72, 0.26), Q(0.0, 0.36), Q(-0.72, 0.26)], fill=shade(st, 0.86), outline=OUT, w=lw); pen.line([Q(0.0, -0.84), Q(0.0, -0.08)], shade(st, 0.72), lw * 1.2)   # neck guard + comb
    elif head == "yelmo":'''))

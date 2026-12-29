from fix11h import sub, rd, wr
sub('shots11_src.py',
 ('S_(L1(10), NOW, "parch"', 'S_(cut(10, "no es"), 1570, "land_meseta_2@golden", [N(K("coselete", 3), 960, 1040, 560, 1, "alto")], cam=C("full", "push", "low", (0.5, 0.5)), look=WDUST, stamps=[(["la pica"], wt(10, "pica"), 1400, 180, 70)], name="q_pica")\nS_(L1(10), NOW, "parch"'),
 ('[("«soldado que servía", w(82, "soldado"))', '[("Real Academia Española", w(82, "Real", dt=-0.4)), ("«soldado que servía", w(82, "soldado"))'),
 ('S_(cut(124, "sino"), NOW, "parch", cam=C("wide", "push"), top=[pole(200, 620, 1640, 560, None, 1, 13)], look=PAP, name="y_golpe")',
  'S_(cut(124, "sino"), 1695, "land_meseta_3@overcast", G("piquero99", 4, 320, 180, 1010, 430, 1, "recibe", 20, ang={"each": [16, 20, 24, 18]}), cam=C("wide", "handheld", "low"), over=bfx(30), look=DUST, name="y_golpe")'))
sub('build11.py', ("wr('ep11.py', out)\n", '''out = sub(out, '        img = PL.grade(img, {"day"', '        if mood == "paper":   # v9: no dead stills: slow push on every paper shot\\n            z = 1 + 0.045 * min(1.0, t / max(D, 0.1)); img = img.transform((W, H), Image.AFFINE, (1 / z, 0, W / 2 * (1 - 1 / z), 0, 1 / z, H / 2 * (1 - 1 / z)), Image.BICUBIC)\\n        img = PL.grade(img, {"day"')
wr('ep11.py', out)
'''))
p = rd('preview.py'); a = p.index('def job(sid):'); b = p.index('if __name__'); p = p[:a] + 'def job(sid): return ep11.render_scene(sid)   # straight into build/: the full render reuses these segments\n\n\n' + p[b:]
p = p.replace('''f"file '{s['id']}.mp4'\\n"''', '''f"file '{ep11.BUILD.replace(chr(92), '/')}/{s['id']}.mp4'\\n"'''); wr('preview.py', p)

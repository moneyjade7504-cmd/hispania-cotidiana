p='shots13_src.py'; s=open(p,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(a[:90],s.count(a)); s=s.replace(a,b)
sub('((760, 560), (960, 590), (1170, 566))','((640, 640), (960, 690), (1290, 650))')
sub('lab(560 + 250 * i, 180,','lab(620 + 220 * i, 330,')
sub('fig("alferez", 960, 1020, 540, 78, "flagfall"','fig("alferez", 900, 930, 500, 78, "flagfall"')
sub('lab(700, 985, "imperiales"','lab(700, 930, "imperiales"'); sub('route([(700, 930), (760, 760)','route([(700, 880), (760, 760)')
sub('lab(420, 920, "tercios de Alba"','lab(520, 890, "tercios de Alba"'); sub('route([(420, 840), (380, 520)','route([(460, 820), (400, 520)')
i=s.index('name="p_cargos"'); j=s.rindex('cam=C("wide", None, None, (.5, .5))',0,i)
s=s[:j]+'under=mass("ps", 14, 3, "campamento13", 420, 1500, 640, 760, 90, "idle", k=.85), '+s[j:]
open(p,'w',encoding='utf-8',newline='').write(s)

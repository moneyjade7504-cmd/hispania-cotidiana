import sys; sys.path.insert(0,'../12_QC')
from ed import ed
ed('shots17a_src.py',{"i_sin_armadura":[('1240, 640, 1440, 330','1240, 640, 1330, 330')]})
ed('shots17b_src.py',{"e_tardio":[('"franco", 1640, 520, 380','"franco", 1610, 520, 330'),('Esc("biz", 1260, 520, 500','Esc("biz", 1230, 520, 500')],"r_aislado":[('lab(1400, 420, "¿y por los lados?"','lab(1310, 400, "¿y por los lados?"')],"d_como_legion":[('Testudo(1400, 880, 210','Testudo(1340, 880, 210')]} if 0 else {"e_tardio":[('"franco", 1640, 520, 380','"franco", 1610, 520, 330'),('Esc("biz", 1260, 520, 500','Esc("biz", 1230, 520, 500')],"r_aislado":[('lab(1400, 420, "¿y por los lados?"','lab(1310, 400, "¿y por los lados?"')]})
ed('shots17c_src.py',{"c_dura_blanda":[('w(145, "blanda", dt=-.2)))','w(145, "blanda", dt=-.2)))') if 0 else ('src(*PLC, w(145, "blanda", dt=-.2))','src(*PLC, w(145, "blanda", dt=-.2), 1836, 100)')],"c_camellos":[('lab(960, 1000','lab(660, 1000')],"c_cata_armadura":[('lab(440, 250','lab(500, 330'),('lab(1430, 480','lab(1360, 480'),('lab(440, 800','lab(500, 800')]})
ed('shots17d_src.py',{"d_como_legion":[('Testudo(1400, 880, 210','Testudo(1320, 880, 210'),('lab(960, 560','lab(930, 560')]})

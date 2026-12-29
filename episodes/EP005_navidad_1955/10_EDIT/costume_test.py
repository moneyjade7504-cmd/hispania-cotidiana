import sys; sys.path.insert(0,'.')
from navidad import *
from people import draw_people
bg=parchment(); pen=Pen()
for i,(w,p) in enumerate([("diablo",pose(mouth="grin",armR=(150,-20,"fist"),t=0.3)),("miguel",pose(armR=(140,-30,"fist"))),("pastor",pose()),("pastora",pose(mouth="sing")),
    ("ermitano",pose(armR=(130,-60,"point"))),("nino",pose(blindfold=True,mouth="grin",armR=(150,-40,"fist"))),("hoy_mama",pose()),("hoy_papa",pose(mouth="laugh")),("hoy_nina",pose()),("tamalero",pose())]):
    draw_people(pen,w,p,110+i*190,1000,470 if w not in ("hoy_mama","hoy_papa","tamalero") else 560,"A")
composite(bg,pen.result()).save('qc/costumes.png'); print('ok')

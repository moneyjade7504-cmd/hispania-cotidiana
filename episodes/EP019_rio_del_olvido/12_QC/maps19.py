import json, subprocess, sys
ROOT='D:/claude/episodes/EP019_rio_del_olvido/10_EDIT/'
L=lambda t,a,b,s,st="region",sp=2: dict(text=t,lon=a,lat=b,size=s,style=st,spacing=sp)
P=lambda n,a,b,k,**q: dict(name=n,lon=a,lat=b,kind=k,**q)
R=["Tajo","Tejo","Guadiana","Guadalquivir","Duero","Douro","Ebro","Miño","Minho","Lima","Limia","Mondego"]
maps={"ib19":dict(bbox=[-10,35.6,4,44.2],relief=.9,rivers=R,labels=[L("LUSITANIA",-7.35,39.05,26,sp=1),L("TURDETANIA",-5.0,37.25,22,sp=1),L("CELTIBERIA",-2.2,41.2,26,sp=2),L("GALAICOS",-7.6,42.75,24,sp=1),L("Océano Atlántico",-11.0,38.0,20,"sea",0),L("Mar Mediterráneo",1.6,38.2,24,"sea",2)],places=[P("Gades",-6.29,36.53,"city"),P("Cartago Nova",-.98,37.6,"city"),P("Tarraco",1.25,41.12,"city"),P("Numancia",-2.44,41.81,"battle")],title=["Hispania","138-136 a. C."],compass=True),
"norte19":dict(bbox=[-10,38.3,-4,43.9],relief=.9,rivers=R,labels=[L("LUSITANOS",-7.6,40.25,26,sp=1),L("BRÁCAROS",-7.75,41.5,20,sp=0),L("GALAICOS",-7.9,43.0,26,sp=1),L("VETONES",-5.7,40.3,22,sp=1),L("Océano Atlántico",-11.9,41.0,26,"sea",1)],places=[P("Olisipo",-9.14,38.72,"city"),P("Morón",-8.55,39.38,"city"),P("Talábriga",-8.47,40.68,"city")],title=["La campaña de Bruto","138-136 a. C."],compass=True),
"hoy19":dict(bbox=[-9.6,41.3,-6.6,42.75],relief=.9,rivers=R,labels=[L("PORTUGAL",-7.75,41.52,28,sp=2),L("GALICIA",-8.15,42.52,30,sp=3),L("Océano Atlántico",-9.45,41.95,22,"sea",0)],places=[P("Ourense",-7.86,42.34,"city"),P("Braga",-8.42,41.55,"city"),P("Viana do Castelo",-8.83,41.69,"city")],title=["El río Limia","hoy"],compass=True)}
pr=[]
for k,v in maps.items(): json.dump(v,open(f'maps/{k}.json','w',encoding='utf-8'),ensure_ascii=False); pr.append(subprocess.Popen([sys.executable,'-m','engine.geomap',ROOT+f'maps/{k}.json','-o',ROOT+f'maps/{k}.png'],cwd='D:/claude/unfolded-history-studio-v2'))
print([p.wait() for p in pr])
from PIL import Image
im=Image.new('RGB',(1920,1080)); [im.paste(Image.open(f'maps/{k}.png').convert('RGB').resize((960,540)),((i%2)*960,(i//2)*540)) for i,k in enumerate(maps)]; im.save('qc/maps19.jpg')

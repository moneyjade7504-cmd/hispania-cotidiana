import json, subprocess, sys
ROOT='D:/claude/episodes/EP016_miedo_a_los_tercios/10_EDIT/'
L=lambda t,a,b,s,st="region",sp=2: dict(text=t,lon=a,lat=b,size=s,style=st,spacing=sp)
P=lambda n,a,b,k,**q: dict(name=n,lon=a,lat=b,kind=k,**q)
maps={"fl16":dict(bbox=[1.6,49.6,9.4,53.9],relief=.6,rivers=["Rhine","Meuse","Scheldt","Ems","Waal"],labels=[L("PAÍSES BAJOS",7.0,52.72,27,sp=1),L("ALEMANIA",8.6,51.6,28),L("FRANCIA",2.6,49.85,26),L("Mar del Norte",2.55,52.45,24,"sea",1)],places=[P("Jemmingen",7.39,53.27,"battle"),P("Mook",5.88,51.75,"battle"),P("Empel",5.33,51.74,"battle"),P("Amberes",4.40,51.22,"city"),P("Gante",3.72,51.05,"city"),P("Ámsterdam",4.90,52.37,"city"),P("Nieuwpoort",2.75,51.13,"battle"),P("Rocroi",4.52,49.93,"battle")],title=["Flandes y el norte","1568–1643"],compass=True),
"eu16":dict(bbox=[-10.8,35.8,21.5,55.8],relief=.8,rivers=["Rhine","Elbe","Danube","Po","Ebro","Tajo","Duero"],labels=[L("ESPAÑA",-3.8,39.4,32),L("FRANCIA",2.0,46.6,28),L("ITALIA",12.3,43.1,22),L("ALEMANIA",10.6,50.0,26),L("FLANDES",4.3,51.4,17,sp=1),L("IRLANDA",-7.9,53.1,17,sp=1),L("BORGOÑA",5.4,47.5,17,sp=1),L("MAR MEDITERRÁNEO",5.5,38.3,24,"sea",3)],places=[],title=["La Europa de los tercios","siglos XVI y XVII"],compass=True),
"es16":dict(bbox=[-10.2,35.7,4.6,44.2],relief=.85,rivers=["Ebro","Duero","Tajo","Guadiana","Guadalquivir","Miño"],labels=[L("CASTILLA",-4.2,40.9,34,sp=4),L("ANDALUCÍA",-4.9,37.5,30,sp=3),L("GALICIA",-7.9,42.75,26,sp=2),L("CATALUÑA",1.4,41.75,22,sp=1),L("PORTUGAL",-8.2,39.5,22,sp=1)],places=[],title=["España","siglo XVI"],compass=True)}
pr=[]
for k,v in maps.items(): json.dump(v,open(f'maps/{k}.json','w',encoding='utf-8'),ensure_ascii=False); pr.append(subprocess.Popen([sys.executable,'-m','engine.geomap',ROOT+f'maps/{k}.json','-o',ROOT+f'maps/{k}.png'],cwd='D:/claude/unfolded-history-studio-v2'))
[p.wait() for p in pr]
s=open('stage.py',encoding='utf-8').read()
if 'world16' not in s:
    a='_w15.register(BG, plate, over_sky)'; i=s.index(a); j=s.index('\n',i)+1; s=s[:j]+'import world16 as _w16\n_w16.register(BG, plate, over_sky)   # v16: EP016\n'+s[j:]; open('stage.py','w',encoding='utf-8',newline='').write(s)
open('qc_world16.py','w',encoding='utf-8').write(open('qc_world15.py',encoding='utf-8').read().replace('world15','world16').replace('estudio15','estudio16'))

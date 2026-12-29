import json, subprocess, sys
ROOT='D:/claude/episodes/EP021_pilum/10_EDIT/'
L=lambda t,a,b,s,st="region",sp=2: dict(text=t,lon=a,lat=b,size=s,style=st,spacing=sp)
P=lambda n,a,b,k,**q: dict(name=n,lon=a,lat=b,kind=k,**q)
R=["Ebro","Rhône","Po","Tevere","Danube","Rhine","Rhein","Loire","Saône","Seine","Duero"]
maps={"gal21":dict(bbox=[-3,43,12,52],relief=.9,rivers=R,labels=[L("GALIA",1.6,45.3,34,sp=6),L("HELVECIOS",8.0,47.35,28,sp=2),L("NERVIOS",3.9,50.4,26,sp=2),L("Océano Atlántico",-4.4,46.2,20,"sea",0)],places=[],title=["La Galia","58-54 a. C."],compass=True),
"ib21":dict(bbox=[-10,35.6,4,44.2],relief=.9,rivers=["Ebro","Duero","Tajo","Tejo","Jalón","Guadalquivir","Júcar"],labels=[L("CELTÍBEROS",-2.9,41.2,28,sp=2),L("IBEROS",-1.3,39.0,28,sp=3),L("Mar Mediterráneo",1.6,38.2,24,"sea",2),L("Océano Atlántico",-11.0,38.0,20,"sea",0)],places=[P("Cartago Nova",-.98,37.6,"city"),P("Tarraco",1.25,41.12,"city")],title=["Hispania","siglo III a. C."],compass=True),
"occ21":dict(bbox=[-9,34.6,17,51.2],relief=.9,rivers=R,labels=[L("HISPANIA",-4.2,40.0,28,sp=3),L("GALIA",2.2,46.4,30,sp=4),L("ITALIA",12.4,43.3,24,sp=2),L("Mar Mediterráneo",6.5,38.4,24,"sea",2)],places=[P("Roma",12.5,41.9,"city")],title=["El mundo del pilum","siglos IV-I a. C."],compass=False)}
pr=[]
for k,v in maps.items(): json.dump(v,open(ROOT+f'maps/{k}.json','w',encoding='utf-8'),ensure_ascii=False); pr.append(subprocess.Popen([sys.executable,'-m','engine.geomap',ROOT+f'maps/{k}.json','-o',ROOT+f'maps/{k}.png'],cwd='D:/claude/unfolded-history-studio-v2'))
print([p.wait() for p in pr])

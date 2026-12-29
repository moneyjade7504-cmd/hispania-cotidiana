import json, subprocess, sys
ROOT='D:/claude/episodes/EP022_rezagados/10_EDIT/'
L=lambda t,a,b,s,st="region",sp=2: dict(text=t,lon=a,lat=b,size=s,style=st,spacing=sp)
P=lambda n,a,b,k,**q: dict(name=n,lon=a,lat=b,kind=k,**q)
R=["Ebro","Rhône","Po","Tevere","Danube","Rhine","Rhein","Loire","Saône","Seine","Duero"]
maps={"mun22":dict(bbox=[-9,28,50,47],relief=.9,rivers=["Ebro","Rhône","Po","Danube","Euphrates","Tigris","Nile"],labels=[L("HISPANIA",-4.2,40.2,26,sp=2),L("GALIA",2.4,46.0,26,sp=3),L("ITALIA",12.6,43.2,22,sp=1),L("PARTIA",47,34.6,28,sp=3),L("Mar Mediterráneo",17.5,34.4,26,"sea",2)],places=[P("Roma",12.5,41.9,"city")],title=["Los caminos de Roma","siglos II a. C. - III d. C."],compass=False),
"or22":dict(bbox=[33,32,50,41.5],relief=.9,rivers=["Euphrates","Tigris","Aras"],labels=[L("SIRIA",37.6,35.0,28,sp=2),L("PARTIA",47.4,34.4,32,sp=4),L("ARMENIA",43.6,40.1,28,sp=3),L("MEDIA",47.6,37.0,26,sp=2)],places=[P("Zeugma",37.87,37.06,"city"),P("Antioquía",36.16,36.2,"city")],title=["La frontera de los partos","53-36 a. C."],compass=True),
"gali22":dict(bbox=[34.2,32.2,36.4,33.4],relief=.9,rivers=["Jordan"],labels=[L("GALILEA",35.38,32.86,38,sp=4)],places=[P("Ptolemaida",35.08,32.93,"city"),P("Tiberíades",35.54,32.79,"city")],title=["Galilea","67 d. C."],compass=True),
"cel22":dict(bbox=[-5.6,40.6,-.6,43.0],relief=.9,rivers=["Ebro","Duero","Douro","Pisuerga","Jalón"],labels=[L("CELTÍBEROS",-2.5,41.35,32,sp=2),L("VACCEOS",-4.9,41.55,32,sp=2)],places=[],title=["El valle del Duero","136-134 a. C."],compass=True)}
pr=[]
for k,v in maps.items(): json.dump(v,open(ROOT+f'maps/{k}.json','w',encoding='utf-8'),ensure_ascii=False); pr.append(subprocess.Popen([sys.executable,'-m','engine.geomap',ROOT+f'maps/{k}.json','-o',ROOT+f'maps/{k}.png'],cwd='D:/claude/unfolded-history-studio-v2'))
print([p.wait() for p in pr])

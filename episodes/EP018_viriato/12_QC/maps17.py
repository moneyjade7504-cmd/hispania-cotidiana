import json, subprocess, sys
ROOT='D:/claude/episodes/EP017_testudo/10_EDIT/'
L=lambda t,a,b,s,st="region",sp=2: dict(text=t,lon=a,lat=b,size=s,style=st,spacing=sp)
P=lambda n,a,b,k,**q: dict(name=n,lon=a,lat=b,kind=k,**q)
maps={"or17":dict(bbox=[31.0,30.6,54.4,43.8],relief=.9,rivers=["Euphrates","Tigris","Aras","Araks","Kızılırmak"],labels=[L("ARMENIA",43.6,40.2,30,sp=4),L("MEDIA",48.2,36.0,28,sp=3),L("IMPERIO PARTO",47.4,33.6,30,sp=3),L("SIRIA",37.6,34.6,26,sp=2),L("CAPADOCIA",35.6,38.6,24,sp=1),L("Mar Mediterráneo",32.9,34.2,20,"sea",1),L("Mar Caspio",50.6,40.6,22,"sea",1),L("Mar Negro",36.6,42.6,24,"sea",1)],places=[P("Carras",39.03,36.86,"battle"),P("Dura Europos",40.73,34.75,"city")],title=["Roma contra los partos","53 y 36 a. C."],compass=True),
"it17":dict(bbox=[6.6,39.7,19.2,46.8],relief=.9,rivers=["Po","Tevere","Tiber"],labels=[L("SAMNIO",14.75,41.45,24,sp=2),L("UMBRÍA",12.35,42.95,22,sp=1),L("GALIA CISALPINA",9.2,44.55,22,sp=1),L("Mar Adriático",15.6,43.2,22,"sea",1),L("Mar Tirreno",11.4,40.9,24,"sea",2)],places=[P("Roma",12.49,41.89,"city"),P("Aquilonia",14.35,41.90,"battle"),P("Sentino",12.85,43.42,"battle"),P("Cremona",10.02,45.13,"battle")],title=["La tortuga en Italia","295 a. C. – 69 d. C."],compass=True),
"mac17":dict(bbox=[18.4,36.6,28.6,42.35],relief=.9,rivers=["Vardar","Struma"],labels=[L("MACEDONIA",22.0,41.25,30,sp=3),L("TESALIA",22.0,39.35,22,sp=1),L("Mar Egeo",25.0,38.9,26,"sea",3),L("Mar Jónico",19.6,37.9,22,"sea",1)],places=[P("Heraclea",22.6,40.02,"battle"),P("Pela",22.52,40.56,"city")],title=["La guerra de Macedonia","169 a. C."],compass=True),
"ca17":dict(bbox=[-3.6,39.7,7.0,45.7],relief=.9,rivers=["Ebro","Rhône","Garonne","Segre"],labels=[L("REINO DE LOS FRANCOS",2.2,44.4,26,sp=2),L("AL-ÁNDALUS",-1.0,40.6,28,sp=3),L("PIRINEOS",.7,42.72,20,sp=2),L("Mar Mediterráneo",4.8,41.6,24,"sea",2)],places=[P("Barcelona",2.17,41.39,"battle"),P("Tolosa",1.44,43.6,"city"),P("Zaragoza",-.88,41.65,"city")],title=["El asedio de Barcelona","800–801"],compass=True)}
pr=[]
for k,v in maps.items(): json.dump(v,open(f'maps/{k}.json','w',encoding='utf-8'),ensure_ascii=False); pr.append(subprocess.Popen([sys.executable,'-m','engine.geomap',ROOT+f'maps/{k}.json','-o',ROOT+f'maps/{k}.png'],cwd='D:/claude/unfolded-history-studio-v2'))
print([p.wait() for p in pr])
from PIL import Image
im=Image.new('RGB',(1920,1080)); [im.paste(Image.open(f'maps/{k}.png').convert('RGB').resize((960,540)),((i%2)*960,(i//2)*540)) for i,k in enumerate(maps)]; im.save('qc/maps17.jpg')

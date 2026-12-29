import json, subprocess, sys
ROOT='D:/claude/episodes/EP020_espada_hispana/10_EDIT/'
L=lambda t,a,b,s,st="region",sp=2: dict(text=t,lon=a,lat=b,size=s,style=st,spacing=sp)
P=lambda n,a,b,k,**q: dict(name=n,lon=a,lat=b,kind=k,**q)
R=["Ebro","Duero","Douro","Tajo","Tejo","Jalón","Guadalquivir","Guadiana","Segura","Júcar"]
R2=["Ebro","Rhône","Po","Tevere","Danube","Danubio","Duero"]
maps={"ib20":dict(bbox=[-10,35.6,4,44.2],relief=.9,rivers=R,labels=[L("CELTIBERIA",-2.9,41.25,30,sp=2),L("IBEROS",-.9,39.6,28,sp=3),L("LUSITANIA",-7.35,39.2,24,sp=1),L("Océano Atlántico",-11.0,38.0,20,"sea",0),L("Mar Mediterráneo",1.6,38.2,24,"sea",2)],places=[P("Cartago Nova",-.98,37.6,"city"),P("Tarraco",1.25,41.12,"city"),P("Gades",-6.29,36.53,"city")],title=["Hispania","siglos III-II a. C."],compass=True),
"celt20":dict(bbox=[-4.6,40.4,.4,43.0],relief=.9,rivers=R,labels=[L("CELTÍBEROS",-2.75,41.32,34,sp=3)],places=[],title=["Tierra de los celtíberos","siglo III a. C."],compass=True),
"med20":dict(bbox=[-9,32,28,47],relief=.9,rivers=R2,labels=[L("HISPANIA",-4.2,40.0,28,sp=3),L("GALIA",3.5,46.0,24,sp=3),L("ITALIA",12.6,43.3,22,sp=2),L("MACEDONIA",21.6,41.4,22,sp=1),L("ÁFRICA",5.5,33.6,26,sp=4),L("Mar Mediterráneo",17.5,34.6,24,"sea",2)],places=[P("Roma",12.5,41.9,"city"),P("Cartago",10.3,36.85,"city"),P("Cartago Nova",-.98,37.6,"city")],title=["El Mediterráneo","216-168 a. C."],compass=False)}
pr=[]
for k,v in maps.items(): json.dump(v,open(f'maps/{k}.json','w',encoding='utf-8'),ensure_ascii=False); pr.append(subprocess.Popen([sys.executable,'-m','engine.geomap',ROOT+f'maps/{k}.json','-o',ROOT+f'maps/{k}.png'],cwd='D:/claude/unfolded-history-studio-v2'))
print([p.wait() for p in pr])
from PIL import Image
im=Image.new('RGB',(1920,1080)); [im.paste(Image.open(f'maps/{k}.png').convert('RGB').resize((960,540)),((i%2)*960,(i//2)*540)) for i,k in enumerate(maps)]; im.save('qc/maps20.jpg')

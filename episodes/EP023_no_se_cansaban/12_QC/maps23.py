import json, subprocess, sys, math
ROOT='D:/claude/episodes/EP023_no_se_cansaban/10_EDIT/'
L=lambda t,a,b,s,st="region",sp=2: dict(text=t,lon=a,lat=b,size=s,style=st,spacing=sp)
P=lambda n,a,b,k,**q: dict(name=n,lon=a,lat=b,kind=k,**q)
maps={"mun23":dict(bbox=[-9,28,40,53],relief=.9,rivers=["Ebro","Rhône","Po","Danube","Rhine","Rhein","Nile"],labels=[L("HISPANIA",-4.2,40.2,26,sp=2),L("GALIA",2.4,46.6,26,sp=3),L("ITALIA",12.8,43.0,22,sp=1),L("ÁFRICA",6.5,33.6,26,sp=3),L("Mar Mediterráneo",17.5,34.8,26,"sea",2)],places=[P("Roma",12.5,41.9,"city")],title=["Los soldados de Roma","siglos III a. C. - II d. C."],compass=False),
"gerg23":dict(bbox=[1.2,44.4,6.4,48.0],relief=.9,rivers=["Loire","Allier","Saône","Rhône"],labels=[L("ARVERNOS",2.9,45.15,30,sp=2),L("EDUOS",4.5,47.15,34,sp=3)],places=[],title=["La Galia central","52 a. C."],compass=True),
"afr23":dict(bbox=[0,33,14,38.6],relief=.9,rivers=[],labels=[L("NUMIDIA",6.2,36.35,30,sp=3),L("ÁFRICA",9.6,34.6,28,sp=3),L("Mar Mediterráneo",7.6,38.0,24,"sea",2)],places=[P("Cartago",10.33,36.85,"city")],title=["El África romana","128 d. C."],compass=True),
"lim23":dict(bbox=[3,43,23,54],relief=.9,rivers=["Rhine","Rhein","Danube","Donau","Elbe","Po","Rhône","Main"],labels=[L("GERMANIA",11.2,51.4,34,sp=4),L("PANONIA",17.4,46.7,30,sp=3),L("GALIA",4.6,47.4,28,sp=3)],places=[],title=["Las fronteras del norte","14 d. C."],compass=True),
"cim23":dict(bbox=[-10,36,22,58],relief=.9,rivers=["Ebro","Rhône","Po","Danube","Rhine","Rhein","Elbe"],labels=[L("HISPANIA",-4.2,40.2,28,sp=2),L("GALIA",2.4,46.6,28,sp=3),L("ITALIA",12.6,43.1,24,sp=1)],places=[P("Roma",12.5,41.9,"city")],title=["Cimbrios y teutones","113-101 a. C."],compass=True)}
pr=[]; ks=sys.argv[1:] or list(maps)
for k in maps:
    v=maps[k]; a,b,c,d=v["bbox"]; q=1.7778/math.cos(math.radians((b+d)/2)); w,h=c-a,d-b
    if h*q>w: m=(a+c)/2; w=h*q; bb=(m-w/2,b,m+w/2,d)
    else: m=(b+d)/2; h=w/q; bb=(a,m-h/2,c,m+h/2)
    print(f'"{k}": ({bb[0]:.3f}, {bb[1]:.3f}, {bb[2]:.3f}, {bb[3]:.3f}),',end=' ')
    if k in ks: json.dump(v,open(ROOT+f'maps/{k}.json','w',encoding='utf-8'),ensure_ascii=False); pr.append(subprocess.Popen([sys.executable,'-m','engine.geomap',ROOT+f'maps/{k}.json','-o',ROOT+f'maps/{k}.png'],cwd='D:/claude/unfolded-history-studio-v2'))
print([p.wait() for p in pr])

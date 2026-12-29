p='stage.py'; s=open(p,encoding='utf-8').read(); a="import tod as _tod\n"; assert s.count(a)==1
s=s.replace(a,"import world13 as _w13\n_w13.register(BG, plate, over_sky)   # v13: EP013 places\n"+a); open(p,'w',encoding='utf-8',newline='').write(s)
p='act3.py'; s=open(p,encoding='utf-8').read(); a="fw = C.f - u_ * float(np.dot(C.f, u_))"; assert s.count(a)==1; s=s.replace(a,"fw = C.f * .62 - C.l * .78; fw = fw - u_ * float(np.dot(fw, u_))"); open(p,'w',encoding='utf-8',newline='').write(s)

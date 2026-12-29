p='10_EDIT/fig3.py'; s=open(p,encoding='utf-8').read(); a='    elif tor in ("doublet", "breast", "buff", "rags"):\n'; assert s.count(a)==1
s=s.replace(a,'    elif tor == "shirt": skirt(.075, .085, .008, c1, dS, rf=.074, rl=.098, follow=.5)\n'+a); open(p,'w',encoding='utf-8',newline='').write(s)

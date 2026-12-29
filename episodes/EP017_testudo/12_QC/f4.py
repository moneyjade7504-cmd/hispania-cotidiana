import sys; sys.path.insert(0,'../12_QC')
from ed import ed
ed('shots17a_src.py',{"q_saltan":[('1.6, .4, 1.3','1.6, .3, .6'),('.8, -1.1, .2','.8, -1.1, -.3')],"q_caminar":[('.5, -.5, 1.4','.5, -.5, .9')]})
ed('shots17c_src.py',{"s_hombros":[('l, .1, 1.9','l, 1.8, .1')],"s_maquina":[('w(181, "empujar", dt=.3)','w(181, "cayera", dt=-1.1)')]})

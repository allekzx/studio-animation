# sculpte le petit nuage (union douce de boules) : nuage_<petit|gros|mini>_<univers>.json
import numpy as np,json
from skimage.measure import marching_cubes
def su(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
B={'petit':[(0,0,0,.30),(-.27,-.05,.02,.21),(.28,-.04,0,.22),(-.13,.19,-.02,.21),(.14,.16,.02,.20),(-.44,-.11,0,.12),(.46,-.11,.02,.13),(0,-.02,.16,.22),(-.2,-.03,.15,.16),(.2,-.02,.14,.17)],
'gros':[(0,.02,0,.36),(-.34,-.02,.03,.27),(.36,0,0,.28),(-.17,.27,-.02,.28),(.18,.25,.02,.27),(-.58,-.09,0,.17),(.60,-.08,.02,.18),(0,.45,0,.19),(0,-.02,.20,.27),(-.26,-.03,.18,.21),(.27,-.02,.18,.22),(-.42,.20,0,.18),(.44,.21,0,.17)],
'mini':[(0,0,0,.27),(-.20,-.05,.02,.17),(.20,-.05,.02,.18),(-.07,.16,0,.17),(.10,.13,0,.15),(0,-.02,.13,.19)]}
V={'E':(.03,1,1,1),'F':(.012,1.06,.86,.45),'G':(.022,1,1,1),'H':(.016,1,1.04,1),'I':(.05,1.0,1.06,.95),'A':(.055,1,1,1)}
for n,b in B.items():
    for v,(k,sx,sy,sz) in V.items():
        g=.018;X=np.arange(-.9,.9,g);Y=np.arange(-.45,.8,g);Z=np.arange(-.5,.55,g);P=np.meshgrid(X,Y,Z,indexing='ij');d=None
        for x,y,z,r in b:
            e=np.sqrt((P[0]-x)**2+(P[1]-y)**2+(P[2]-z)**2)-r;d=e if d is None else su(d,e,k)
        f=-.20 if n!='gros' else -.235;d=-su(-d,-(f-P[1]),.05)   # dessous presque plat
        p,i,_,_=marching_cubes(d,0,spacing=(g,)*3);p+=np.array([X[0],Y[0],Z[0]]);p*=np.array([sx,sy,sz]);json.dump(dict(p=np.round(p,4).ravel().tolist(),i=i.ravel().tolist()),open(f'nuage_{n}_{v}.json','w'))

# Nora, gardienne du phare. Formes : visage en coeur, grands yeux bas, carre court, bonnet.
from sculpt import *
from scipy.ndimage import gaussian_filter
def blend(c,w,k):w=np.clip(w,0,1)[:,None];return c*(1-w)+k*w
def drop(f,rx,ry,z0):
    z=np.full(len(rx),z0)
    for _ in range(90):z-=np.clip(f([rx,ry,z]),-.02,.02)*.8
    return np.stack([rx,ry,z],1)
def nap(f,p,e=.004):
    q=f(p.T);g=np.stack([f((p+np.eye(3)[j]*e).T)-q for j in range(3)],1);return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
def clump(p,ratio,s0,n):
    r=p[:,0];g=rng.choice(n,max(4,n//ratio),replace=False);D=((r[:,None]-r[g][None])**2).sum(2);j=g[D.argmin(1)];s=np.linspace(0,1,p.shape[1])[None,:,None];return p+(p[j]-p)*(s0*s**1.1)
# ---- variantes de style : STYLE=A (defaut), B figurine, C conte sombre, D realiste doux
ST=os.environ.get('STYLE','A')
K=dict(E=(.082,.252,.112),R=.074,kx=1.,ky=1.,hair=1.,skin='#f4bd9d',rose=1.,hs='#5f2c1a',h1='#7a3a22',h2='#a9582f',brow='#5f3020',bw=1.,hat='#d8952a',coat='#34588c',lap='#274672',knit='#efe2c8',fr=1.,ring=0.,fib=1,nose=1.,groove=1.,low=(.176,.142),chk=(.09,.17,.08,.064),chin=(.036,.028,.072),jaw=0.,hat1=1,buns=(),wave=0.,dens=1.,pt=0.,X={})
K.update({'A':{},
 'B':dict(E=(.088,.225,.128),R=.05,kx=1.06,ky=.86,skin='#f7c9ab',rose=1.5,hs='#8a3f22',bw=1.25,hat='#e2574c',coat='#f0b43c',lap='#d99a26',knit='#fff4e0',fr=0.,fib=0,nose=.8,groove=1.3),
 'C':dict(E=(.084,.262,.108),R=.071,kx=.89,ky=1.3,hair=1.75,skin='#ecdcd3',rose=.7,hs='#17171d',h1='#1f2028',h2='#3a3f50',brow='#1c1a20',bw=.7,hat='#6b2a3a',coat='#46505c',lap='#353d48',knit='#b9b2a6',fr=.4,ring=1.,nose=1.15),
 'D':dict(E=(.074,.262,.116),R=.056,kx=.9,ky=1.22,hair=1.45,skin='#e9b392',rose=.7,hs='#3d2417',h1='#55321f',h2='#8f5f38',brow='#4a2d1d',bw=.85,hat='#3f6b5e',coat='#b4643a',lap='#8f4c2b',knit='#e8dcc6',fr=.8,nose=1.1),
 # formes du style A, du plus simple au plus travaille
 **{'F1':dict(E=(.09,.232,.118),R=.068,kx=1.1,ky=.86,low=(.196,.155),chk=(.095,.165,.09,.075),chin=(.05,.02,.075),nose=.7,fib=0,groove=.4,hs='#a9522c',fr=0.,rose=1.3,bw=.9,X=dict(bx=1.12,lash=.8,mw=.04)),
 'F2':dict(E=(.08,.25,.114),R=.07,kx=.96,ky=1.06,low=(.168,.16),chk=(.08,.165,.07,.07),chin=(.06,.034,.07),nose=.85,fib=0,groove=.55,hs='#a9522c',fr=.5,hat1=0,buns=((.15,.53,-.05,.082),),X=dict(bx=1.,lash=.9)),
 'F4':dict(E=(.086,.256,.112),R=.066,kx=1.03,ky=1.08,chin=(.066,.034,.07),jaw=.052,nose=1.15,hair=.92,bw=1.7,X=dict(bx=1.2,lash=.9,mw=.054)),
 'F5':dict(E=(.081,.266,.106),R=.073,kx=.94,ky=1.15,low=(.16,.135),chk=(.095,.184,.068,.048),chin=(.026,.028,.078),nose=.95,pt=.006,hat1=0,hair=.78,buns=((0.,.6,-.11,.1),),bw=.75,X=dict(bx=.86,lash=1.35,wing=.24,mw=.037)),
 'F6':dict(E=(.082,.256,.111),R=.072,kx=.97,ky=1.12,fr=1.7,hat1=0,hair=1.6,wave=1.,dens=1.9,chk=(.092,.176,.074,.056),chin=(.032,.028,.072),h2='#c06a36',bw=.95,X=dict(bx=.95,lash=1.2,wing=.18,lips=1.2))}}[ST])
FORME=ST
if ST[0]=='F':ST='A'
E=K['E'];R=K['R'];kx,ky=K['kx'],K['ky']
LOW=E[1]-R-.004
def wy(y,k=None):
    k=ky if k is None else k;return np.where(y<LOW,LOW-(LOW-y)/k,y)
MY=float(LOW-(LOW-.117)*ky) # hauteur de la bouche
def skull(P):
    P=[P[0]/kx,wy(P[1]),P[2]];Q=sx(P)
    d=ell(P,(0,.36,-.02),(.2,.19,.2));d=su(d,ell(P,(0,.215,.015),(*K['low'],.165)),.12)
    c=K['chk'];n=K['chin'];d=su(d,ell(Q,(c[0],c[1],.09),(c[2],c[3],.075)),.09);d=su(d,ell(P,(0,n[2],.122),(n[0],n[1],.036)),.085)
    if K['jaw']:d=su(d,poly(Q,[(.05,.075,.105),(.118,.095,.05),(.148,.16,-.01)],[.034,K['jaw'],.04],.03),.045)
    return su(d,cap(P,(0,-.14,-.035),(0,.09,-.02),.052),.05)*min(kx,1)
def head(P):
    Q=sx(P);x,y,z=P;d=skull(P);a=E[1]+R
    if ST!='B':d=su(d,cap(Q,(.04,a+.006,.165),(.125,a,.125),.007,.006),.07);d=ss(d,ell(Q,(E[0],E[1]-.002,E[2]+.103),(R*1.08,R*.9,.046)),.05)
    d=su(d,L(Q[0]-E[0],Q[1]-E[1],Q[2]-E[2])-(R+.0045),.022 if ST!='B' else .012)
    P=[x,wy(y),z];Q=sx(P);k=K['nose']
    if ST=='B':d=su(d,ell(P,(0,.175,.2),(.02,.016,.016)),.012)
    else:
        o=K['pt'] if ST=='A' else .012
        n=cap(P,(0,.245,.176),(0,.196,.2+o),.008,.014*k);n=su(n,ell(P,(0,.183,.212+o),(.019*k,.0165*k,.019)),.022);n=su(n,ell(Q,(.0145*k,.1765,.2+o),(.01,.009,.011)),.012);d=su(d,n,.022)
    d=ss(d,cap(P,(0,.163,.205),(0,.142,.2),.0025),.012);d=su(d,ell(P,(0,.116,.178),(.04,.018,.014)),.03);d=ss(d,ell(P,(0,.088,.196),(.026,.006,.012)),.02)
    return d
sk=lin(K['skin']);rose=lin('#e8705c');fk=[(rng.normal(.085,.036)*rng.choice([-1,1]),rng.normal(.186,.013),rng.uniform(.0014,.0027)) for _ in range(34)]+[(rng.normal(0,.02),rng.normal(.205,.01),rng.uniform(.0013,.0022)) for _ in range(7)]
def hc(v,n):
    x,y,z=v.T;ax=abs(x);y0=y;y=wy(y);c=np.tile(sk,(len(v),1));G=lambda cx,cy,r,q=1:np.exp(-((ax-cx)**2+((y-cy)*q)**2)/r**2)*(z>0)
    c=blend(c,.4*SMO(y,.33,.42),np.clip(sk*1.25,0,1));c=blend(c,.42*K['rose']*G(.108,.172,.052,1.25),rose);c=blend(c,.34*K['rose']*np.exp(-(x**2+(y-.183)**2)/.024**2)*SMO(z,.18,.21),rose);c=blend(c,.4*SMO(ax,.185,.205)*(y>.14)*(y<.29),rose)
    c=blend(c,.16*np.exp(-((L(ax-E[0],y-E[1])-.073)/.016)**2)*(z>.08)*(y>E[1]),lin('#b8705f'))
    c=blend(c,K['ring']*.6*np.exp(-((L((ax-E[0])*.9,y0-E[1]+.02)-R*.98)/.024)**2)*(z>.05),lin('#7d5560'))
    for a,b,r in fk:c=blend(c,K['fr']*.36*(1-SMO(L(x-a,y-b),r*.4,r))*(z>.05),lin('#b9704a'))
    return blend(c,.95*(z<-.04)*(y>.1)*(ax<.185),lin('#3a1d14'))
uvs=lambda v:np.stack([v[:,0]*8+v[:,2]*3,v[:,1]*8],1)
hv,hn=build('n_head',head,(-.27,-.26,-.27),(.27,.6,.29),.004,hc,uv=uvs,ao=(.012,.03,.06,.1),aos=.6)
heightmap(head,'n_face',np.linspace(-.17,.17,101),np.linspace(-.1,.4,121),0,.34)
# ---- cheveux : volume propre (carre), puis fibres fines couchees dessus
ca,sa=np.cos(-.23),np.sin(-.23)
def til(P):
    y,z=P[1]-.452,P[2]+.035;return P[0],y*ca-z*sa,y*sa+z*ca
def shell(P):
    hy=K['hair'];P=[P[0]/(1+(kx-1)*.55),np.where(P[1]<.3,.3-(.3-P[1])/hy,P[1]),P[2]]
    Q=sx(P);x,y,z=P
    d=ell(P,(0,.35,-.035),(.226,.21,.218));d=su(d,ell(P,(0,.17,-.085),(.205,.15,.135)),.08)
    lock=poly(Q,[(.2,.34,.03),(.214,.24,.04),(.205,.14,.06),(.176,.085,.082)],[.034,.043,.045,.026],.04);d=su(d,lock,.05 if FORME in 'ABCD' else .1)
    d=ss(d,ell(P,(0,.175,.24),(.163,.195,.205)),.03);d=np.maximum(d,.05-y+.012*np.cos(x*9))
    b=poly(P,[(-.05,.465,.145),(.03,.43,.182),(.11,.38,.166),(.172,.31,.11)],[.024,.026,.023,.01],.03)   # meche de front
    b2=poly(P,[(-.075,.445,.15),(-.13,.39,.14),(-.178,.32,.095)],[.022,.022,.01],.03)
    d=su(d,np.minimum(b,b2),.018)
    if not K['hat1']:
        d=su(d,poly(P,[(-.03,.548,.02),(.05,.515,.12),(.12,.43,.155),(.18,.33,.115)],[.045,.045,.036,.014],.03),.05);d=su(d,poly(P,[(-.05,.545,.02),(-.11,.5,.105),(-.165,.41,.12),(-.195,.32,.09)],[.04,.04,.032,.014],.03),.05);d=ss(d,cap(P,(-.045,.612,-.04),(-.06,.5,.19),.003),.03)
        for bx,by,bz,br in K['buns']:
            q=[(Q if bx else P)[0]-bx,(P[1]-by),P[2]-bz];rr=L(*q);an=np.arctan2(q[1],q[0]);d=su(d,(rr-br-.006*K['groove']*np.sin(an*3+rr*70+q[2]*45))*.8,.012)
    if K['wave']:
        ph=np.arctan2(P[0],P[2]+.03);d=d+K['wave']*.014*np.sin(P[1]*46+3*np.sin(ph*2)+1.4*np.sin(ph*7))*SMO(.42-P[1],0,.15)*.8
    X,Yt,Z=til(P);d=np.maximum(d,np.where((Yt>-.012)&(K['hat1']>0),ell([X,Yt,Z],(0,-.02,0),(.224,.21,.222)),-1.))
    th=np.arctan2(x,z+.03);return d+.0022*K['groove']*np.sin(th*(31 if K['fib'] else 17)+2.2*np.sin(y*13+th*3))*SMO(.46-y,0,.06)
hcA=lin(K['hs']);HL=(-.3,.3-(.3+.02)*K['hair'],-.29);build('n_hair',shell,HL,(.3,.75,.26),.0046,lambda v,n:np.tile(hcA,(len(v),1))*(1+.12*noise(v.T,1.5))[:,None],ao=(.012,.03,.06),aos=.8)
from skimage.measure import marching_cubes
def surf(f,lo,hi,res):
    ax=[np.arange(l,h+res,res) for l,h in zip(lo,hi)];v,_,_,_=marching_cubes(f(np.meshgrid(*ax,indexing='ij')),0,spacing=(res,)*3);return v+np.array(lo)
sv=surf(shell,HL,(.3,.75,.26),.006);sn=nap(shell,sv);out=head(sv.T)>.006
def flow(p,n,s):
    x,y,z=p.T;fr=(z>.1)&(y>.3)&(y<(9 if K['hat1'] else .47));o=np.stack([-np.sign(x)*.25*SMO(.16-y,0,.1)*(K['hair']<1.2),-1+0*x,.05+0*x],1)
    o=o+np.stack([K['wave']*.7*np.sin(y*40+x*30),0*x,K['wave']*.5*np.cos(y*40+z*25)],1)
    if not K['hat1']:o=np.where(((y>.44)&(z>-.12))[:,None],np.stack([np.sign(x+.05)*1.1,-.5+0*x,.35-.5*s+0*x],1),o)
    for bx,by,bz,br in K['buns']:
        qx=x-np.sign(x)*bx;qy=y-by;m=L(qx,qy,z-bz)<br*1.25;o=np.where(m[:,None],np.stack([-qy+.4*qx,qx+.4*qy,0*x+.02],1)*12,o)
    side=np.where(x>-.075,1,-1);o=np.where(fr[:,None],np.stack([side*1.,-.45-.4*s+0*x,-.35+0*x],1),o);return o+.05*np.stack([noise(p.T+q,.8) for q in(0,3,7)],1)
HB=.3-(.3-.062)*K['hair']
i=rng.choice(np.where(out&(sv[:,1]>.3-.23*K['hair'])&(sv[:,1]<(.5 if K['hat1'] else .75)))[0],int((15000 if K['hat1'] else 21000)*K['hair']*K['dens']));r=sv[i]
p=grow(shell,r,sn[i],flow,rng.uniform(.06,.1,len(r)),k=9,lift=.0016,hug=0. if FORME=='A' else .85);p=clump(p,40,.3,len(r));p[:,:,1]=np.where(p[:,:,1]<HB,HB+(p[:,:,1]-HB)*.25,p[:,:,1])
g=noise(r.T,2.2)[:,None]*.12;c=hcol(K['h1'],len(r),.06)*(1+g);hi=rng.random(len(r))<.16;c[hi]=hcol(K['h2'],hi.sum(),.05);strands('n_fib',p,rng.uniform(.0013,.0021,len(r)),np.clip(c,0,1),sides=3,tip=.1,nb=sn[i])
i=rng.choice(np.where(out&(sv[:,1]<HB+.14))[0],60);strands('n_fly',grow(shell,sv[i],sn[i],lambda p,n,s:flow(p,n,s)+n*.35+rng.normal(0,.1,n.shape),rng.uniform(.05,.1,60),k=9),np.full(60,.0007),hcol(K['h1'],60,.1),sides=3)
# ---- sourcils
for s,nm in((-1,'n_browL'),(1,'n_browR')):
    n=620;u=rng.beta(1.1,1.2,n);Rr=drop(head,s*(E[0]-R*.62+u*R*1.32),E[1]+R+.008+.013*np.sin(u*2.3)+rng.normal(0,1,n)*(.0042-.0028*u)*K['bw']*SMO(u,-.25,.2),.32);N=nap(head,Rr)
    p=grow(head,Rr,N,lambda p,n,q:n*(.35-.3*q)+np.array([s*1.,.32-.6*q,0]),rng.uniform(.013,.021,n),k=6,lift=.004);p=clump(p,10,.35,n);p-=np.array([s*E[0],E[1]+R+.009,.165]);strands(nm,p,rng.uniform(.0008,.0013,n),hcol(K['brow'],n,.08),sides=3,nb=N)
# ---- bonnet (cotes tricotees + revers)
def beanie(P):
    x,y,z=til(P);th=np.arctan2(x,z);k=ell([x,y,z],(0,-.02,0),(.246,.232,.245));k=np.maximum(k,-(ell([x,y,z],(0,-.03,0),(.226,.215,.225))));k=np.maximum(k,-.0-y)
    k=k+.0032*np.cos(th*44)*SMO(.2-y,0,.08)+.006*np.exp(-((y-.2)/.03)**2)*np.cos(th*7)
    r=np.hypot(x,z)-.247;c=L(np.maximum(abs(r)-.004,0),np.maximum(abs(y-.028)-.031,0))-.0135+.0036*np.cos(th*44)
    return su(k,c,.008)-.0009*noise(P,2.)
bc=lin(K['hat'])
build('n_bean',beanie,(-.3,.3,-.33),(.3,.72,.29),.0044,lambda v,n:np.tile(bc,(len(v),1))*(1+.06*noise(v.T,1.2))[:,None],uv=lambda v:np.stack([np.arctan2(v[:,0],v[:,2]+.03)/np.pi*24,v[:,1]*30],1),ao=(.008,.025,.06),aos=1.2)
# ===== corps (repere monde ; tete posee a y=1.02)
def coll(P):
    x,y,z=P;th=np.arctan2(x,z+.02);r=np.hypot(x,z+.02);k=.088+.007*np.sin((y-.03*np.cos(th))*105)
    return (np.maximum(abs(r-k)-.016,abs(y-1.0-.012*np.cos(th))-.05))*.8-.012+.0026*np.cos(th*30)
build('n_coll',coll,(-.15,.9,-.17),(.15,1.1,.14),.0042,lambda v,n:np.tile(lin(K['knit']),(len(v),1)),uv=lambda v:np.stack([np.arctan2(v[:,0],v[:,2]+.02)/np.pi*13,v[:,1]*31],1),ao=(.01,.03,.05))
def coat(P):
    x,y,z=P;Q=sx(P);pr=np.interp(y,[.3,.36,.5,.68,.82,.9,.95,1.0],[.262,.258,.228,.196,.19,.165,.12,.08]);r=L(x,z/.8);d=(r-pr)*.75;d=np.maximum(d,np.maximum(.335-y,y-.985));d=su(d,ell(Q,(.155,.855,0),(.07,.075,.075)),.07)
    d=d-.006*np.sin(np.arctan2(x,z)*7+y*4)*SMO(.62-y,0,.25)-.004*np.sin((Q[0]*.8+y)*60)*np.exp(-((Q[0]-.14)**2+(y-.76)**2)/.045**2)
    d=ss(d,np.maximum(abs(x-.045-.02*(y-.6))-.003,-z)-.0005,.006)                      # bord de fermeture
    d=ss(d,cap(Q,(.0,.99,.12),(.0,.86,.2),.05,.012),.02)                                   # encolure
    return d-.0008*noise(P,2.2)
nv=lin(K['coat'])
build('n_coat',coat,(-.32,.31,-.27),(.32,1.02,.27),.005,lambda v,n:np.tile(nv,(len(v),1))*(1+.09*noise(v.T,1.3))[:,None],uv=lambda v:np.stack([v[:,0]*30+v[:,2]*30,v[:,1]*30],1),ao=(.012,.035,.08))
def lapel(P):
    Q=sx(P);x,y,z=P
    pts=[(.03,.985,-.115),(.115,.985,-.05),(.125,.955,.055),(.085,.885,.142),(.05,.82,.168)]
    d=None
    for a,b,wa,wb in zip(pts,pts[1:],(.036,.04,.045,.04),(.04,.045,.04,.012)):
        e=cap(Q,a,b,wa,wb);d=e if d is None else su(d,e,.03)
    sh=abs(coat(P)-.011)-.0065;return np.maximum(d,sh)*.8-.004
build('n_lap',lapel,(-.22,.76,-.22),(.22,1.05,.24),.0042,lambda v,n:np.tile(lin(K['lap']),(len(v),1)),uv=lambda v:np.stack([v[:,0]*30+v[:,2]*30,v[:,1]*30],1),ao=(.01,.03))

def hood(P):
    x,y,z=P;Q=sx(P);th=np.arctan2(x,z);d=ell(P,(0,1.62,-.03),(.19,.25,.215));d=su(d,ell(P,(0,1.8,-.1),(.07,.08,.1)),.1)
    pr=np.interp(y,[.0,.3,.7,1.0,1.15,1.28,1.38,1.47],[.37,.31,.25,.215,.205,.19,.15,.1]);pr=gsm(y);b=(L(x,z/.8)-pr)*.7;b=np.maximum(b,np.maximum(.02-y,y-1.5));b=su(b,ell(Q,(.15,1.27,-.01),(.09,.1,.09)),.12);d=su(d,b,.12)
    lo=SMO(1.25-y,0,.7);d=d-.016*np.cos(th*9+.5*np.sin(th*2))*lo-.006*np.cos(th*23+1)*lo
    d=ss(d,ell(P,(0,1.585,.17),(.122,.18,.2)),.03)
    rim=L(np.hypot(x/.13,(y-1.585)/.185)-1.0,(z-.105)/.13)*.12-.013;d=su(d,np.maximum(rim,-z),.03)
    d=ss(d,np.maximum(np.maximum(abs(x-.05)-.0035,-z),y-1.36)-.0005,.008)
    d=np.maximum(d,.1+.05*np.sin(th*9)*np.sin(th*4+1)-y);return d-.0022*noise(P,1.6)
from scipy.interpolate import PchipInterpolator
_pg=PchipInterpolator([-.1,.0,.3,.7,1.0,1.15,1.28,1.38,1.47,2.],[.39,.37,.31,.245,.21,.2,.185,.15,.1,.05])
gsm=lambda y:_pg(np.clip(y,-.1,2.))
wet=lin('#6d5a22')
def wc(v,n):
    y=v[:,1];g=noise(v.T,1.1)*.16+noise(v.T,3.5)*.09;c=np.tile(wet,(len(v),1))*(1+g)[:,None];w=SMO(.95-y+g*1.6,0,.95)*.92+.35*SMO(noise(v.T*np.array([[3.],[.5],[3.]]),1.2),.6,1.6)*(y<1.4)
    return np.clip(blend(c,w,lin('#16241f')),0,1)
build('c_hood',hood,(-.42,-.02,-.4),(.42,1.93,.36),.0085,wc,uv=lambda v:v[:,:2]*8,ao=(.02,.05,.12))
CE=(.066,1.6,.085)
def cface(P):
    Q=sx(P);x,y,z=P;d=ell(P,(0,1.62,.0),(.125,.16,.13));d=su(d,ell(P,(0,1.49,.03),(.07,.1,.085)),.09)
    d=ss(d,ell(Q,(CE[0],CE[1],CE[2]+.045),(.05,.053,.04)),.03);d=ss(d,ell(Q,(.075,1.5,.115),(.035,.06,.02),rz=.25),.05)
    d=su(d,cap(P,(0,1.6,.115),(0,1.53,.122),.007,.01),.03);m=poly(P,[(-.062,1.468,.09),(-.03,1.452,.118),(0,1.448,.124),(.03,1.452,.118),(.062,1.468,.09)],.0028);return ss(d,m,.01)
def cc(v,n):
    y=v[:,1];c=np.tile(lin('#7f9c9c'),(len(v),1));a=abs(v[:,0]);w=np.exp(-((L(a-CE[0],y-CE[1])-.048)/.03)**2)*.92;c=blend(c,w,lin('#0f1c22'));c=blend(c,.75*SMO(y,1.66,1.74),lin('#1b2b31'));c=blend(c,.6*SMO(a,.07,.11),lin('#1b2b31'));return blend(c,.5*SMO(1.5-y,0,.1),lin('#4e6a6c'))*(1+.07*noise(v.T,3.))[:,None]
build('c_face',cface,(-.17,1.32,-.17),(.17,1.82,.2),.0045,cc,uv=lambda v:v[:,:2]*8,ao=(.012,.03,.06))
def chand(P):
    d=ell(P,(0,-.05,0),(.034,.055,.018))
    d=su(d,cap(P,(0,.06,0),(0,-.01,0),.018),.03)
    for i,(x,l) in enumerate(((-.028,.12),(-.0095,.15),(.0095,.155),(.028,.13))):
        a=(x,-.09,0);b=(x*1.5,-.09-l*.5,.012);c=(x*1.75,-.09-l*.86,.004);e=(x*1.7,-.09-l*1.12,-.012);d=su(d,poly(P,[a,b,c,e],[.0085,.0075,.006,.0018],.004),.01);d=su(d,L(P[0]-b[0],P[1]-b[1],P[2]-b[2])-.0092,.006)
    return su(d,poly(P,[(.028,-.02,.004),(.062,-.07,.016),(.075,-.14,.016)],[.011,.0085,.0025],.006),.014)
build('c_hand',chand,(-.08,-.3,-.05),(.11,.09,.06),.0032,lambda v,n:blend(np.tile(lin('#8fa8a6'),(len(v),1)),SMO(-v[:,1],.13,.26),lin('#1b2b31')),uv=lambda v:v[:,:2]*8,ao=(.006,.015))

n=70;a=rng.choice([-1,1],n)*rng.uniform(.5,1.5,n);a[:7]=rng.uniform(-.4,.4,7);R0=np.stack([.118*np.sin(a),1.6+.165*np.cos(a),np.full(n,.135)+rng.uniform(-.02,.015,n)],1);k=14;S=np.linspace(0,1,k)[None,:,None];ln=(rng.uniform(.12,.36,n)*np.where(abs(a)<.45,.25,1))[:,None,None]
p=R0[:,None]+S*ln*np.array([0,-1,0])+np.stack([.012*np.sin(S[...,0]*7+a[:,None]*9),0*S[...,0]+0*a[:,None],.03*np.sin(S[...,0]*2.2)+.006*np.sin(S[...,0]*9+a[:,None]*5)],2)
strands('c_weed',p,rng.uniform(.0015,.0042,n),hcol('#2c4030',n,.2),sides=6)

json.dump(dict(E=E,R=R,MY=MY,ST=ST,X=K['X'],hat=K['hat1'],coat=K['coat'],lap=K['lap'],by=E[1]+R+.009,fib=K['fib']),open(MESH+'/style.json','w'))

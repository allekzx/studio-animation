# Casting « film d'animation » : trois personnages, quatre langages de formes. ST=A..D QUI=JEANNE|EMILE|GASTON MESH=mesh_x python3 casting.py
from sculpt import *
import sculpt
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes
ST=os.environ['ST'];QUI=os.environ['QUI'];J=QUI=='JEANNE';EM=QUI=='EMILE';GA=QUI=='GASTON'
def blend(c,w,k):w=np.clip(w,0,1)[:,None];return c*(1-w)+k*w
def zsurf(f,x,y,z0=.45):
    x=np.atleast_1d(np.asarray(x,float));y=np.broadcast_to(np.asarray(y,float),x.shape);z=np.full(x.shape,z0)
    for _ in range(110):z=z-np.clip(f([x,y,z]),-.02,.02)*.8
    return z
def nap(f,p,e=.004):
    q=f(p.T);g=np.stack([f((p+np.eye(3)[j]*e).T)-q for j in range(3)],1);return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
# ---------- fiches : cr crane, ja machoire, ck joue, ch menton, E ecart/hauteur des yeux, R oeil, no nez (y, rayon, saillie, ailes, arete, chute), my bouche
PE='#f3c3a3'
F={
# A. tout en rondeurs
'AJEANNE':dict(cr=(0,.31,-.01,.232,.215,.215),ja=(0,.185,.03,.20,.135,.165),ck=(.115,.165,.095,.088,.07,.075),ch=(.07,.045,.028),E=(.092,.238),R=.072,no=(.182,.021,.012,.010,.012,0),my=.112,mw=.042,ear=(.235,.21,.036),neck=.05,hs=1.0,ny=.60,hair='couettes'),
'AEMILE':dict(cr=(0,.345,-.01,.20,.215,.205),ja=(0,.175,.03,.168,.15,.155),ck=(.095,.17,.085,.07,.065,.07),ch=(.045,.055,.032),E=(.078,.268),R=.058,no=(.19,.040,.030,.018,.017,.0),my=.098,mw=.045,ear=(.205,.235,.048),neck=.045,hs=.98,ny=.80,hair='toupet'),
'AGASTON':dict(cr=(0,.30,-.01,.225,.20,.21),ja=(0,.17,.035,.262,.152,.19),ck=(.145,.16,.085,.10,.08,.085),ch=(.045,.07,.032),E=(.088,.258),R=.054,no=(.188,.050,.032,.026,.02,.0),my=.088,mw=.05,ear=(.225,.225,.045),neck=.08,hs=1.0,ny=.60,hair='couronne'),
# B. silhouettes tranchees
'BJEANNE':dict(cr=(0,.335,-.01,.20,.195,.20),ja=(0,.20,.025,.150,.135,.145),ck=(.088,.195,.085,.062,.055,.06),ch=(.062,.024,.026),E=(.076,.262),R=.060,no=(.205,.016,.040,.008,.012,-.022),my=.128,mw=.046,ear=(.19,.235,.034),neck=.034,hs=.92,ny=.98,hair='triangle'),
'BEMILE':dict(cr=(0,.44,-.015,.142,.185,.17),ja=(0,.21,.02,.108,.20,.13),ck=(.07,.235,.075,.045,.06,.05),ch=(.02,.045,.034),E=(.057,.372),R=.043,no=(.255,.030,.062,.015,.017,.035),my=.125,mw=.038,ear=(.135,.32,.055),neck=.038,hs=.92,ny=1.33,hair='houppe'),
'BGASTON':dict(cr=(0,.335,-.015,.155,.155,.165),ja=(0,.155,.03,.262,.145,.195),ck=(.145,.165,.09,.095,.075,.08),ch=(.035,.09,.034),E=(.062,.30),R=.041,no=(.215,.057,.040,.026,.02,.012),my=.085,mw=.058,ear=(.175,.275,.040),neck=.10,hs=1.0,ny=.80,hair='bouclettes'),
# C. elances, traits fins
'CJEANNE':dict(cr=(0,.335,-.015,.186,.19,.195),ja=(0,.195,.02,.132,.135,.138),ck=(.088,.205,.082,.052,.045,.055),ch=(.062,.03,.026),E=(.076,.258),R=.063,no=(.19,.0125,.022,.0075,.0095,-.006),my=.122,mw=.043,ear=(.172,.225,.034),neck=.038,hs=.82,ny=1.27,hair='tresse'),
'CEMILE':dict(cr=(0,.35,-.015,.172,.19,.19),ja=(0,.18,.02,.142,.155,.145),ck=(.095,.205,.08,.05,.05,.055),ch=(.03,.058,.036),jaw=1,E=(.066,.283),R=.043,no=(.192,.019,.040,.012,.014,.012),my=.108,mw=.045,ear=(.17,.235,.044),neck=.05,hs=.80,ny=1.40,hair='arriere'),
'CGASTON':dict(cr=(0,.33,-.015,.183,.18,.192),ja=(0,.17,.025,.185,.15,.158),ck=(.112,.185,.085,.066,.055,.062),ch=(.03,.065,.036),jaw=1,E=(.070,.268),R=.044,no=(.185,.030,.034,.018,.018,.004),my=.100,mw=.05,ear=(.188,.225,.044),neck=.078,hs=.86,ny=1.20,hair='barbe'),
# D. petites figurines : tete et corps d'un bloc, yeux rapproches
'DJEANNE':dict(cr=(0,.275,-.005,.245,.175,.205),ja=(0,.18,.02,.225,.13,.18),ck=(.13,.165,.085,.085,.06,.07),ch=(.062,.07,.026),E=(.062,.262),R=.0585,no=(.198,.026,.022,.004,.012,.0),my=.118,mw=.058,ear=(.235,.20,.034),neck=.10,hs=1.12,ny=.46,hair='casque'),
'DEMILE':dict(cr=(0,.335,-.005,.182,.20,.18),ja=(0,.17,.02,.172,.16,.16),ck=(.09,.17,.08,.07,.06,.06),ch=(.04,.07,.03),E=(.051,.312),R=.0485,no=(.222,.036,.052,.004,.016,.012),my=.112,mw=.055,ear=(.18,.24,.040),neck=.09,hs=1.06,ny=.62,hair='brosse'),
'DGASTON':dict(cr=(0,.27,-.005,.26,.165,.205),ja=(0,.16,.025,.285,.135,.20),ck=(.15,.155,.08,.09,.065,.075),ch=(.04,.09,.03),E=(.055,.258),R=.052,no=(.188,.052,.036,.004,.02,.0),my=.084,mw=.07,ear=(.255,.20,.040),neck=.14,hs=1.12,ny=.46,hair='nu'),
}[ST+QUI]
SK={'JEANNE':'#f4c4a4','EMILE':'#efbfa2','GASTON':'#eda985'}[QUI];old=not J;NIV={'D':1,'A':2,'B':3,'C':4}[ST]   # 1 simple ... 4 tres detaille
xE,yE=F['E'];R=F['R'];MY=F['my']
def skull(P):
    Q=sx(P);c=F['cr'];d=ell(P,c[:3],c[3:]);c=F['ja'];d=su(d,ell(P,c[:3],c[3:]),.12);c=F['ck'];d=su(d,ell(Q,c[:3],c[3:]),.075)
    if F.get('jaw'):j=F['ja'];d=su(d,poly(Q,[(.03,F['ch'][0]+.012,.115),(j[3]*.72,F['ch'][0]+.035,.055),(j[3]*.93,.17,-.02)],[.03,.03,.03],.03),.05)
    return d
zc=float(zsurf(skull,0.,F['ch'][0]+.02)[0]);yn,rn,pn,wn,bn,dn=F['no'];zn=float(zsurf(skull,0.,yn)[0]);zE=float(zsurf(skull,xE,yE)[0])-R+(.022 if ST!='C' else .015)
z_br=float(zsurf(skull,0.,yE)[0])
def head(P):
    Q=sx(P);x,y,z=P;d=skull(P);cy,cw,ch=F['ch'];d=su(d,ell(P,(0,cy,zc-ch*.72),(cw,ch,ch)),.055)
    d=su(d,cap(P,(0,-.2,-.03),(0,.10,-.02),F['neck']),.05)
    a=yE+R;d=su(d,cap(Q,(xE*.42,a+.004,z_br-.016),(xE+R*.62,a+.002,zE+R*.62),.007,.006),.05)          # arcade
    d=ss(d,ell(Q,(xE,yE-.002,zE+R*1.42),(R*1.05,R*.88,R*.62)),.04);d=su(d,L(Q[0]-xE,Q[1]-yE,Q[2]-zE)-(R+.0045),.018)     # orbite puis globe
    # nez : arete, bout, ailes, narines
    tip=(0,yn-dn,zn+pn-.2*rn);n=su(cap(P,(0,yE-.004,z_br-.006),tip,bn*.72,rn*.80),ell(P,tip,(rn*1.04,rn*.92,rn)),.02)
    if pn>.05 and ST=='B':n=su(n,ell(P,(0,(yE+yn)/2+.012,(z_br+tip[2])/2+.012),(bn*.8,.03,.018)),.02)
    if wn>.005:n=su(n,ell(Q,(rn*.62+wn*.55,yn-dn-rn*.22,zn+pn*.45),(wn,wn*.85,wn*1.15)),.012)
    d=su(d,n,.02 if ST!='D' else .009);d=ss(d,ell(Q,(rn*.42,tip[1]-rn*.93,tip[2]-rn*.12),(rn*.23,rn*.17,rn*.26)),.004) if ST!='D' else d
    # bouche : volume des levres, sillons
    zm=F.setdefault('zm',float(zsurf(skull,0.,MY)[0]));d=su(d,ell(P,(0,MY,zm-.012),(F['mw']*.95,.021,.018)),.03);d=ss(d,ell(P,(0,MY-.031,zm+.012),(F['mw']*.5,.007,.012)),.018)
    if old and NIV>1:
        w=np.exp(-((x/.085)**2))*(z>0)*SMO(y,yE+R+.018,yE+R+.035)*(1-SMO(y,yE+R+.10,yE+R+.13));d=d+{2:.0011,3:.0018,4:.0021}[NIV]*w*np.sin((y+.35*x*x)*2*np.pi/.024)
        d=ss(d,poly(Q,[(rn+wn*1.1+.008,yn-dn+.004,zn+.012),(F['mw']+.016,MY+.024,zm-.002),(F['mw']+.026,MY-.008,zm-.02)],[.0042,.005,.002]),.02)
        d=su(d,cap(Q,(xE-R*.55,yE-R*.98,zE+R*.42),(xE+R*.6,yE-R*.9,zE+R*.36),.006),.012)
    # oreilles
    ex,ey,er=F['ear'];sxz=ell(Q,(ex-.004,ey,-.015),(er*.42,er,er*.72),ry=-.45);sxz=su(sxz,ell(Q,(ex-.008,ey-er*.72,-.004),(er*.3,er*.34,er*.32)),.015);sxz=ss(sxz,ell(Q,(ex+er*.42,ey+er*.08,.006),(er*.3,er*.62,er*.40),ry=-.45),.012);sxz=su(sxz,ell(Q,(ex+er*.02,ey-er*.12,.012),(er*.16,er*.24,er*.2)),.01);d=su(d,sxz,.016)
    return d
sk=lin(SK);rose=lin('#e8644f');zn1=zn+pn
fk=[(rng.normal(xE,.032)*rng.choice([-1,1]),rng.normal(yn+.004,.012),rng.uniform(.0014,.0028)) for _ in range({1:0,2:12,3:30,4:64}[NIV])]+[(rng.normal(0,.016),rng.normal(yn+.022,.008),rng.uniform(.0013,.0022)) for _ in range({1:0,2:3,3:6,4:14}[NIV])] if J else []
def hc(v,n):
    x,y,z=v.T;ax=abs(x);c=np.tile(sk,(len(v),1));G=lambda cx,cy,r,q=1:np.exp(-((ax-cx)**2+((y-cy)*q)**2)/r**2)*(z>0)
    q={'JEANNE':1.15,'EMILE':.9,'GASTON':1.45}[QUI];c=blend(c,.42*q*G(F['ck'][0]*1.0,yn-.012,.05,1.2),rose);c=blend(c,.36*q*np.exp(-(x**2+(y-yn+dn)**2)/(rn*1.6+.004)**2)*SMO(z,zn-.005,zn+.02),rose);c=blend(c,.42*np.exp(-(((ax-F['ear'][0]-.012)/.02)**2+((y-F['ear'][1])/(F['ear'][2]*1.0))**2+((z+.01)/.035)**2)),rose)
    c=blend(c,.16*np.exp(-((L(ax-xE,y-yE)-R)/.014)**2)*(z>.05),lin('#b8705f'));c=blend(c,.14*np.exp(-((ax-F['mw'])**2+(y-MY+.02)**2)/.03**2)*(z>0),lin('#d08a70'))
    for a,b,r in fk:c=blend(c,.42*(1-SMO(L(x-a,y-b),r*.4,r))*(z>.05),lin('#b96a42'))
    return c
hb=1.05*max(F['cr'][3],F['ja'][3])+.10
hv,hn=build('n_head',head,(-hb,-.2,-.27),(hb,F['cr'][1]+F['cr'][4]+.05,.40),.0042,hc,uv=lambda v:np.stack([v[:,0]*8+v[:,2]*3,v[:,1]*8],1),ao=(.012,.03,.06,.1),aos=.6)
heightmap(head,'n_face',np.linspace(-.2,.2,121),np.linspace(-.1,.45,137),0,.45)
# ---------- cheveux : meches sculptees, creusees de sillons, puis fibres couchees le long des meches
cx,cy,cz,rx,ry,rz=F['cr'];top=cy+ry
class Meches:
    def __init__(s,sil=9,g=.0035):s.L=[];s.E=[];s.sil=sil;s.g=g
    def m(s,pts,r,sym=0):
        pts=np.array(pts,float);t=np.linspace(0,1,len(pts));n=max(5,len(pts)*2+2);T_=np.linspace(0,1,n);q=PchipInterpolator(t,pts)(T_);rr=PchipInterpolator(np.linspace(0,1,len(r)),r)(T_);s.L.append((q,rr))
        if sym:s.L.append((q*[-1,1,1],rr))
    def e(s,c,r,**k):s.E.append((c,r,k))
    def coupe(s,f):s.c=f
    c=None
    def __call__(s,P):
        d=None
        for c,r,k in s.E:
            q=ell(P,c,r,**k);d=q if d is None else su(d,q,.03)
        for q,r in s.L:
            lo=q.min(0)-r.max()-.03;hi=q.max(0)+r.max()+.03;p_=[np.asarray(a) for a in P];sh=np.broadcast(*p_).shape;p_=[np.broadcast_to(a,sh) for a in p_];k_=(p_[0]>lo[0])&(p_[0]<hi[0])&(p_[1]>lo[1])&(p_[1]<hi[1])&(p_[2]>lo[2])&(p_[2]<hi[2]);e=np.full(sh,.06)
            if k_.any():e[k_]=poly([a[k_] for a in p_],q,r,.012)
            d=e if d is None else su(d,e,.012)
        th=np.arctan2(P[0]-cx,P[2]-cz);d=d+s.g*np.sin(th*s.sil*3+6*P[1]/.1*.35)*.55
        return s.c(P,d) if s.c else d
    def flux(s,p):
        A=np.concatenate([q[:-1] for q,_ in s.L]);B=np.concatenate([q[1:] for q,_ in s.L]);C=(A+B)/2;D=B-A;D/=np.linalg.norm(D,axis=1,keepdims=True)+1e-9;o=np.zeros_like(p)
        for i in range(0,len(p),4000):
            w=((p[i:i+4000,None]-C[None])**2).sum(2);j=np.argsort(w,1)[:,:3];ww=1/(np.take_along_axis(w,j,1)+1e-5);o[i:i+4000]=(D[j]*ww[...,None]).sum(1)
        return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-9)
def poils(nom,S,lo,hi,h1,h2,n,lg,ep=(.0011,.0018),res=.005,vol='n_hair',mass=1,ex=None):
    c0=lin(h1);build(vol,S,lo,hi,res,lambda v,n_:np.tile(c0*(1.25 if NIV==1 else .8 if NIV==2 else .62),(len(v),1))*(1+.1*noise(v.T,1.5))[:,None],ao=(.012,.03,.06),aos=.9)
    if NIV==1:return
    n=int(n*{2:.6,3:1.,4:1.75}[NIV]);ep=tuple(np.array(ep)*{2:1.35,3:1.,4:.8}[NIV])
    ax=[np.arange(l,h+.006,.006) for l,h in zip(lo,hi)];v=marching_cubes(S(np.meshgrid(*ax,indexing='ij')),0,spacing=(.006,)*3)[0]+np.array(lo);N=nap(S,v);ok=head(v.T)>.004
    if ex is not None:ok&=ex(v)
    i=rng.choice(np.where(ok)[0],n);r=v[i];p=grow(S,r,N[i],lambda p,n_,s:S.flux(p)+.06*n_+rng.normal(0,.05,p.shape),rng.uniform(*lg,n),k=8,lift=.0015,hug=.8)
    bad=(np.abs(S(p.reshape(-1,3).T)).reshape(p.shape[:2]).max(1)>.025);p[bad]=p[bad][:,:1]+(p[bad]-p[bad][:,:1])*.02
    c=hcol(h1,n,.07)*(1+.12*noise(r.T,2.2))[:,None];w=rng.random(n)<.12;c[w]=hcol(h2,w.sum(),.05);strands(nom,p,rng.uniform(*ep,n),np.clip(c,0,1),sides=3,tip=.12,nb=N[i])
sculpt.RACINE=.55 if J else .8
S=Meches();ex,ey,er=F['ear'];capy=yE+R+{'A':.078,'B':.082,'C':.080,'D':.078}[ST]
B0=(-.42,-.35,-.42);B1=(.42,top+.12,.34)
if J:
    H1,H2={'A':('#a84d20','#cf7438'),'B':('#93401a','#b8602c'),'C':('#7f3a1b','#a85f30'),'D':('#b9562a','#cf7438')}[ST]
    S.e((cx,cy-.005,cz-.012),(rx+.016,ry+.012,rz+.016))
    z=lambda x,y:float(zsurf(skull,abs(x),y)[0])
    fr=lambda y:.9
    if F['hair']=='couettes':
        for a in(.115,.155,.19):S.m([(a*.75,top-.06,z(a*.6,yE+R+.05)-.02),(a+.03,yE+R+.02,z(a,yE+R)-.0),(rx*.93,yE-.01,.075),(rx*.98,yE-.09,.03)],[.02,.028,.026,.012],1)
        for s in(-1,1):
            S.m([(s*.215,.20,-.07),(s*.285,.165,-.05),(s*.325,.085,-.02),(s*.30,.0,.0)],[.022,.062,.066,.012]);S.m([(s*.22,.20,-.09),(s*.29,.15,-.09),(s*.315,.05,-.06),(s*.27,-.02,-.05)],[.02,.05,.055,.01]);S.m([(s*.215,.20,-.05),(s*.27,.13,-.02),(s*.29,.05,.02),(s*.335,-.0,.035)],[.02,.045,.045,.009])
    if F['hair']=='triangle':
        for k,a in enumerate(np.linspace(.62,3.14,7)):
            sx_,cz_=np.sin(a),np.cos(a)
            for s in((-1,1) if k<6 else(1,)):S.m([(s*sx_*rx*.8,top-.07,cz_*rz*.8-.01),(s*sx_*(rx+.035),yE+.02,cz_*(rz+.02)-.02),(s*sx_*(rx+.115),.11,cz_*(rz+.07)-.04),(s*sx_*(rx+.165)+s*.012*(-1)**k,.0+.012*(k%2),cz_*(rz+.09)-.05)],[.03,.05,.068,.022])
        S.m([(-.05,top-.05,.12),(.05,yE+R+.055,z(.05,yE+R+.04)),(.13,yE+R+.012,z(.12,yE+R)-.0),(.185,yE-.02,.08)],[.02,.028,.026,.008]);S.m([(-.05,top-.05,.12),(-.09,yE+R+.05,z(.08,yE+R+.04)-.004),(-.15,yE+R-.01,.095),(-.185,yE-.03,.07)],[.02,.026,.024,.008])
    if F['hair']=='tresse':
        for a in(.10,.14,.17):S.m([(a*.5,top-.04,.12),(a*.95,yE+R+.035,z(a*.8,yE+R+.02)-.01),(rx*.97,yE+.0,.055),(rx*.90,.13,-.03)],[.018,.024,.022,.012],1)
        for s in(-1,1):S.m([(s*rx*.8,yE+.03,-.08),(s*rx*.75,.13,-.10),(s*.06,.05,-.13)],[.06,.06,.05])
        S.m([(-.02,.06,-.14),(-.13,.0,-.08),(-.165,-.09,.045)],[.045,.042,.04])
        for k in range(8):
            u=k/7;y=-.09-.042*k;x=-.165+.03*u;zz=.055+.085*np.sin(min(1,u*1.3)*1.57);r=.034*(1-.35*u);s=(-1)**k;S.m([(x+s*.026,y+.026,zz),(x+s*.012,y,zz+.014),(x-s*.018,y-.026,zz+.002)],[r*.55,r,r*.6])
        S.m([(-.137,-.42,.142),(-.132,-.455,.145),(-.128,-.50,.145)],[.012,.027,.004])
    if F['hair']=='casque':
        for k,a in enumerate(np.linspace(.78,3.14,8)):
            sx_,cz_=np.sin(a),np.cos(a)
            for s in((-1,1) if k<7 else(1,)):S.m([(s*sx_*rx*.8,top-.05,cz_*rz*.8),(s*sx_*(rx+.018),yE,cz_*(rz+.018)),(s*sx_*(rx+.03),.13,cz_*(rz+.03)),(s*sx_*(rx+.055),.075+.012*(k%2),cz_*(rz+.055))],[.03,.042,.045,.010])
        for x0,x1 in((-.14,-.165),(-.07,-.10),(0.,-.03),(.07,.06),(.14,.15)):S.m([(x0*.8,top-.03,.10),(x0,yE+R+.035,z(x0,yE+R+.03)-.002),(x1,yE+R-.012,z(x1,yE+R-.01)+.006)],[.03,.034,.008])
    # la casquette couvre le haut
    def coupe(P,d):return np.maximum(d,P[1]-.07*(P[2]+.03)-(capy-.012))
    S.c=coupe;B0=(-.42,-.53,-.42)
    poils('n_fib',S,B0,B1,H1,H2,26000,(.05,.10))
else:
    yt_=lambda x0:cy+ry*np.sqrt(max(.05,1-(x0/(rx*1.02))**2))
    H1,H2=('#d9d6d0','#fffdf8') if EM else (('#5a3521','#8a5a38') if ST!='C' else ('#6b3a20','#a5653a'))
    z=lambda x,y:float(zsurf(skull,abs(x),y)[0]);h=F['hair'];back=lambda y:-(rz+.0)
    def cote(n,r,lon,y0,ev=.0):   # couronne autour des oreilles et de la nuque
        for k,a in enumerate(np.linspace(1.42,3.14,n)):
            s_,c_=np.sin(a),np.cos(a)
            for s in((-1,1) if k<n-1 else(1,)):S.m([(s*s_*(rx+.0),y0+.02,c_*rz+cz),(s*s_*(rx+.016+ev*.5),y0-lon*.5,c_*(rz+.014)+cz),(s*s_*(rx+.012+ev),y0-lon,c_*(rz+.012+ev)+cz)],[r*.7,r,r*.3])
    if h=='toupet':
        for s in(-1,1):
            for a,b,c,q in((.0,.05,.0,.046),(.018,.005,-.03,.050),(.0,-.045,-.05,.042),(-.03,.075,-.05,.044),(-.03,-.01,-.095,.050)):S.e((s*(rx+a),yE+.01+b,c),(q,q*.95,q))
        for a in(-.07,0,.07):S.e((a,yE-.0,-rz+.0),(.055,.06,.04))
        S.m([(.0,top-.01,.04),(-.03,top+.035,.05),(-.005,top+.066,.06),(.032,top+.048,.066),(.018,top+.022,.07)],[.012,.019,.018,.012,.003]);S.m([(.02,top-.012,.02),(.045,top+.03,.02),(.085,top+.028,.03)],[.010,.013,.003])
    if h=='houppe':
        cote(8,.028,.10,yE+.06,.03)
        for x0,q,l in((-.03,-.5,.10),(0,.05,.16),(.03,.6,.11)):S.m([(x0,top-.012,.0),(x0+q*.03,top+l*.55,.01),(x0+q*.09,top+l,.05),(x0+q*.13,top+l*.9,.10)],[.022,.026,.018,.002])
    if h=='arriere':
        for k,x0 in enumerate(np.linspace(-.13,.13,8)):yf=yE+R+.082-1.2*x0*x0;S.m([(x0,yf,z(x0,yf)-.016),(x0*1.02,(yf+yt_(x0))/2+.022,z(x0,yf)*.55+.03),(x0*1.04+.006,yt_(x0)+.012,.0),(x0*1.06,yt_(x0)-.045,-.13),(x0*1.0,cy-.04,-rz-.012),(x0*.9,.17,-rz+.005)],[.016,.030,.034,.034,.032,.008])
        for k,a in enumerate((1.25,1.5,1.8,2.1)):
            s_,c_=np.sin(a),np.cos(a);S.m([(s_*rx*.92,cy+.07,c_*rz+cz+.02),(s_*(rx+.01),yE+.0,c_*rz+cz-.02),(s_*(rx+.0),.17+.03*(k<1),c_*rz+cz-.03)],[.022,.028,.008],1)
    if h=='couronne':cote(9,.034,.10,yE+.045,.022)
    if h=='bouclettes':
        r_=np.random.default_rng(2)
        for a in np.linspace(1.3,4.98,15):
            for y in(yE+.0,yE+.04):
                p=np.array([np.sin(a)*(rx+.012),y+r_.normal(0,.006),np.cos(a)*(rz+.01)+cz]);t=np.linspace(0,5,7);q=p+np.stack([.016*np.cos(t+a),.018*np.sin(t),.016*np.sin(t+a)],1);S.m(q,[.018,.02,.012])
    if h=='brosse':
        r_=np.random.default_rng(3)
        for x0 in np.linspace(-.135,.135,9):
            for z0 in(.10,.03,-.05,-.12):
                yb=top-.55*x0*x0/.135*1.1-(z0-.0)**2*1.2-.012;S.m([(x0,yb,z0),(x0*1.12+r_.normal(0,.006),yb+.05,z0+.012),(x0*1.22+r_.normal(0,.008),yb+.085+r_.normal(0,.008),z0+.03)],[.03,.024,.003])
        cote(8,.03,.10,yE+.05,.01)
    if h=='barbe':
        for k,x0 in enumerate(np.linspace(-.13,.13,8)):yf=yE+R+.078-1.1*x0*x0;S.m([(x0,yf,z(x0,yf)-.014),(x0*1.02+.012,(yf+yt_(x0))/2+.034+.008*(k%2),z(x0,yf)*.55+.045),(x0*1.04+.02,yt_(x0)+.020,.0),(x0*1.06,yt_(x0)-.04,-.13),(x0*1.0,cy-.05,-rz-.012),(x0*.9,.17,-rz+.005)],[.018,.034,.036,.036,.034,.010])
        for a in(1.3,1.6,1.95):s_,c_=np.sin(a),np.cos(a);S.m([(s_*rx*.92,cy+.07,c_*rz+cz+.02),(s_*(rx+.012),yE+.0,c_*rz+cz),(s_*(rx+.01),.17,c_*rz+cz)],[.026,.03,.02],1)
    if h=='nu':cote(9,.024,.055,yE-.005,.012)
    poils('n_fib',S,(-.42,-.05,-.36),(.42,top+.22,.30),H1,H2,17000 if h in('arriere','barbe','brosse') else 11000,(.03,.07))
    # moustaches et barbe
    M_=Meches(g=.0012);zf=lambda x,y:float(zsurf(head,abs(x),y)[0]);my=MY+.022;w=F['mw']
    if GA:
        tw={'A':(1.75,.026,-.012),'B':(2.5,.022,.040),'C':(1.35,.017,-.02),'D':(1.9,.032,-.026)}[ST]
        for k,(o,q) in enumerate(((0,1),(.010,.8),(-.009,.85))):
            X=[.006,w*.55,w*tw[0]*.68,w*tw[0]];Y=[my+.012+o,my+.008+o,my-.004+tw[2]*.35+o*.6,my+tw[2]];M_.m([(a,b,zf(a,b)+tw[1]*.42*(1 if i<3 else .3)) for i,(a,b) in enumerate(zip(X,Y))],[tw[1]*.62*q,tw[1]*q,tw[1]*.72*q,.0025],1)
    if EM and ST in'AC':
        for o in(0,.008):M_.m([(a,b+o,zf(a,b)+.006) for a,b in((.004,my+.004),(w*.6,my+.0),(w*1.12,my-.012))],[.010,.012,.002],1)
    if GA and ST=='C':
        for x0 in np.linspace(-.155,.155,11):
            y0=.135-.0+.055*(abs(x0)/.155)**1.5 if abs(x0)>.06 else MY-.030;y1=-.035+.07*(abs(x0)/.155)**2;M_.m([(x0,y0,zf(x0,y0)-.006),(x0*1.0,(y0+y1)/2+.01,zf(x0*.95,max((y0+y1)/2,F['ch'][0]+.02))+.012),(x0*.78,y1,zc-.004-.25*abs(x0))],[.02,.032,.005])
    if M_.L:poils('n_bfib',M_,(-.24,-.10,-.10),(.24,.27,.40),H1,H2,9000 if ST=='C' and GA else 5200,(.022,.045),(.0009,.0014),res=.0038,vol='n_bvol')
# sourcils
bc={'JEANNE':'#7d3214','EMILE':'#f1eee8','GASTON':'#4a2a1a'}[QUI];bw={'JEANNE':1.,'EMILE':1.9,'GASTON':2.2}[QUI]*{'A':1.,'B':.9,'C':.85,'D':1.1}[ST];by=yE+R+(.012 if J else .013)
bp=[]
for s,nm in((-1,'n_browL'),(1,'n_browR')):
    if NIV==1:
        u=np.linspace(0,1,16);X=s*(xE-R*.66+u*R*1.35);Y=by+.012*np.sin(u*2.6)+.002;Z=zsurf(head,X,Y)+.004;pv=np.array([s*xE,by,zE+R*.8]);bp=pv;strands(nm,(np.stack([X,Y,Z],1)-pv)[None],np.array([.0062*bw**.6]),np.clip(lin(bc)*1.2,0,1)[None],sides=14,tip=.35,root=.8);continue
    n={2:460,3:700,4:1050}[NIV];u=rng.beta(1.1,1.2,n);X=s*(xE-R*.66+u*R*1.42);Y=by+.010*np.sin(u*2.6)-.002+rng.normal(0,1,n)*(.0043-.0026*u)*bw;Z=zsurf(head,X,Y);r=np.stack([X,Y,Z],1);N=nap(head,r);pv=np.array([s*xE,by,zE+R*.8])
    p=grow(head,r,N,lambda p,n_,q:n_*(.45-.35*q)+np.array([s*1.,.30-.6*q,0]),rng.uniform(.013,.022,n)*(1.25 if old else 1),k=6,lift=.004);p-=pv;bp=pv;strands(nm,p,rng.uniform(.0009,.0015,n),hcol(bc,n,.08),sides=3,nb=N)
# ================= corps : profils (y, demi-largeur, demi-profondeur, avancee)
HS=F['hs'];NY=F['ny']
C={
'AJEANNE':dict(p=[(.17,.235,.20,0),(.24,.232,.198,0),(.40,.178,.155,0),(.52,.138,.125,0),(.585,.10,.095,0),(.62,.05,.05,0)],leg=(.075,.052,.058),sh=(.118,.535),arm=(.125,.115,.050,.044),mh=.95),
'AEMILE':dict(p=[(.26,.165,.145,0),(.34,.172,.15,0),(.55,.158,.14,.0),(.70,.135,.12,0),(.775,.10,.09,0),(.81,.05,.05,0)],leg=(.07,.050,.055),sh=(.120,.725),arm=(.165,.155,.047,.041),mh=1.0),
'AGASTON':dict(p=[(.15,.225,.20,.0),(.22,.262,.24,.015),(.34,.275,.262,.03),(.47,.232,.215,.015),(.555,.165,.15,0),(.61,.06,.06,0)],leg=(.10,.062,.066),sh=(.178,.50),arm=(.135,.125,.060,.052),mh=1.1),
'BJEANNE':dict(p=[(.28,.285,.25,0),(.34,.272,.24,0),(.55,.185,.165,0),(.72,.108,.10,0),(.86,.115,.09,0),(.93,.085,.07,0),(.98,.03,.03,0)],leg=(.06,.032,.042),sh=(.104,.885),arm=(.185,.18,.034,.030),mh=.92),
'BEMILE':dict(p=[(.50,.128,.115,0),(.60,.130,.115,0),(.85,.112,.10,-.0),(1.10,.118,.095,-.01),(1.24,.115,.085,-.012),(1.30,.07,.065,-.005),(1.35,.03,.03,0)],leg=(.055,.036,.042),sh=(.112,1.235),arm=(.27,.265,.036,.031),mh=1.12),
'BGASTON':dict(p=[(.16,.24,.22,.02),(.24,.335,.31,.045),(.40,.395,.375,.065),(.56,.345,.325,.045),(.70,.235,.215,.01),(.785,.12,.115,0),(.82,.05,.05,0)],leg=(.12,.058,.060),sh=(.255,.665),arm=(.17,.155,.064,.050),mh=1.05),
'CJEANNE':dict(p=[(.62,.175,.145,0),(.68,.168,.14,0),(.84,.128,.108,0),(.95,.102,.088,0),(1.07,.128,.10,.004),(1.17,.13,.088,0),(1.225,.08,.066,0),(1.27,.032,.032,0)],leg=(.066,.046,.048),sh=(.125,1.165),arm=(.215,.205,.038,.033),mh=.92),
'CEMILE':dict(p=[(.60,.158,.13,0),(.75,.155,.128,0),(.95,.145,.118,0),(1.12,.168,.125,0),(1.28,.182,.112,0),(1.345,.10,.075,0),(1.39,.04,.04,0)],leg=(.078,.056,.054),sh=(.172,1.275),arm=(.245,.235,.048,.042),mh=1.08),
'CGASTON':dict(p=[(.52,.19,.165,.01),(.62,.215,.19,.022),(.78,.225,.20,.028),(.98,.248,.185,.01),(1.09,.232,.145,0),(1.155,.13,.10,0),(1.20,.05,.05,0)],leg=(.10,.074,.064),sh=(.222,1.065),arm=(.225,.21,.066,.055),mh=1.22),
'DJEANNE':dict(p=[(.12,.20,.17,0),(.18,.215,.18,0),(.32,.200,.17,0),(.42,.175,.15,0),(.48,.13,.12,0),(.51,.05,.05,0)],leg=(.09,.055,.062),sh=(.165,.395),arm=(.105,.095,.044,.042),mh=.85),
'DEMILE':dict(p=[(.12,.165,.145,0),(.20,.178,.152,0),(.42,.172,.148,0),(.56,.150,.130,0),(.62,.11,.10,0),(.66,.05,.05,0)],leg=(.075,.052,.060),sh=(.140,.535),arm=(.13,.12,.044,.041),mh=.92),
'DGASTON':dict(p=[(.10,.25,.215,.01),(.17,.285,.25,.02),(.30,.275,.24,.02),(.41,.235,.20,.0),(.48,.165,.15,0),(.52,.06,.06,0)],leg=(.115,.062,.066),sh=(.225,.375),arm=(.105,.095,.055,.050),mh=.98),
}[ST+QUI]
p=np.array(C['p']);yb,yt=p[0,0],p[-1,0];ia=[PchipInterpolator(p[:,0],p[:,i]) for i in(1,2,3)];pr=lambda y:[f(np.clip(y,yb,yt)) for f in ia]
def fo(P):
    x,y,z=P;a,b,c=pr(y);r=L(x/a,(z-c)/b);return (r-1)*np.minimum(a,b)*.85
def surfp(th,y,o=0.):a,b,c=[float(v) for v in pr(y)];return np.array([np.sin(th)*(a+o),y,np.cos(th)*(b+o)+c])
col={'JEANNE':('#1f6a55','#174f40','#c83a2a'),'EMILE':('#5b6b8c','#46546f','#d9a441'),'GASTON':('#c9822e','#a5651f','#8d2f2a')}[QUI]
lg=yt-yb;jup=J
def coat(P):
    x,y,z=P;Q=sx(P);d=fo(P);d=np.maximum(d,yb-y);d=su(d,ell(Q,(C['sh'][0],C['sh'][1]-.004,0),(C['arm'][2]*1.12,)*3),.05)
    th=np.arctan2(x,z);k=SMO(yb+lg*.55-y,0,lg*.5);d=d-((.0065 if ST=='B' else .009) if jup else .0045)*np.sin(th*(8 if jup else 6)+1.3)*k*min(1.2,p[0,1]/.2)-.0022*np.sin((Q[0]*.9+y)*62)*np.exp(-((Q[0]-C['sh'][0])**2+(y-C['sh'][1]+.05)**2)/.05**2)
    d=np.maximum(d,-(np.maximum(fo(P)+.024,-(y-yb-.045))))                                      # ourlet creux
    if not GA:d=ss(d,np.maximum(abs(x-.012)-.0022,-z)-.0004,.006)
    if GA:d=d-.0022*np.cos(th*46)*(y<yb+.05)-.0*x                                       # bord cotes
    return d-(.0007 if NIV>1 else 0)*noise(P,2.2)
def cc(v,n):
    c=np.tile(lin(col[0]),(len(v),1))
    if GA:c=np.where((((v[:,1]-yb)/(.052 if ST!='B' else .066))%1<.36)[:,None],lin('#f1e2c4'),c)
    if J:c=np.where((v[:,1]<yb+.028)[:,None],lin('#d8a448'),c)
    return c*(1+(.09 if NIV>1 else 0)*noise(v.T,1.3))[:,None]
m=max(p[:,1].max(),C['sh'][0]+C['arm'][2])+.04;mz=p[:,2].max()+p[:,3].max()+.04
uvc=lambda v:np.stack([v[:,0]*30+v[:,2]*30,v[:,1]*30],1)
build('n_coat',coat,(-m,yb-.03,-mz),(m,yt+.03,mz),.0052,cc,uv=uvc,ao=(.012,.035,.08))
# jambes et chaussures
lx,lr,sr=C['leg'];hy=yb+.06
def legs(P):Q=sx(P);x,y,z=Q;d=cap(Q,(lx,.05,0),(lx,hy+.06,0),lr*.92,lr*(1.0 if J else 1.12));d=np.maximum(d,.035-y);return d-(.0 if J else .0022*np.sin(y*110+3*np.sin(np.arctan2(x-lx,z)))*SMO(.22-y,0,.16))-.0005*noise(P,2.)
build('n_legs',legs,(-lx-lr*1.4-.02,.02,-lr*1.5),(lx+lr*1.4+.02,hy+.09,lr*1.5),.0045,lambda v,n:np.tile(lin({'JEANNE':'#2b3357','EMILE':'#3a3a44','GASTON':'#3d4a68'}[QUI]),(len(v),1)),uv=uvc,ao=(.012,.03))
def boot(P):
    Q=[abs(P[0])-lx-.004,P[1],P[2]];k=sr/.05;d=ell(Q,(0,.032*k,.042*k),(.050*k,.036*k,.070*k));d=su(d,ell(Q,(0,.036*k,-.012*k),(.043*k,.040*k,.046*k)),.03)
    if J:d=su(d,cap(Q,(0,.04*k,-.004),(0,min(hy,.05*k+.11),-.004),lr*1.16,lr*1.28),.02);d=np.maximum(d,Q[1]-min(hy,.045*k+.11))
    so=np.maximum(L(Q[0]/(.055*k),(Q[2]-.022*k)/(.092*k))-1,0)*.05;so=np.maximum(so,abs(Q[1]-.008*k)-.0085*k)*.8-.002;return np.maximum(np.minimum(su(d,so,.004),9),-Q[1]*.9)
bcx=lin({'JEANNE':'#7a3a20','EMILE':'#2a1c18','GASTON':'#5b3a26'}[QUI]);build('n_boot',boot,(-lx-.09*sr/.05,-.004,-.09*sr/.05),(lx+.09*sr/.05,max(.13,.05*sr/.05+.13),.135*sr/.05),.0042,lambda v,n:np.where((v[:,1]<.0165*sr/.05)[:,None],lin('#1a1210'),np.tile(bcx,(len(v),1))),uv=uvc,ao=(.01,.03))
# col, echarpe, noeud
ny=NY;nr=F['neck']*HS;a0,b0,c0=[float(v) for v in pr(ny-.045)]
def tour(y,r,o=0.):return [(np.sin(t)*(max(nr+.010,a0*.72)+o),y+.012*np.cos(t)*-1,np.cos(t)*(max(nr+.010,b0*.72)+o)+c0) for t in np.linspace(0,2*np.pi,15)]
zv=lambda x,y,o:float(zsurf(fo,x,y,.6)[0])+o
def col_(P):
    x,y,z=P;th=np.arctan2(x,z)
    if J:
        r=.030 if ST!='D' else .026;d=poly(P,tour(ny-.018,r),r,.02);d=su(d,poly(P,tour(ny+.012,r*.8,-.004),r*.8,.02),.008);s=[(.045,ny-.03,zv(.045,ny-.05,.022)),(.075,ny-.10,zv(.075,ny-.10,.014)),(.085,ny-.10-lg*.32,zv(.085,ny-.10-lg*.32,.014))];e=poly(P,s,[.024,.026,.030],.01);e=np.maximum(e,(ny-.10-lg*.32+.004)-y);e=np.maximum(e,abs(z-np.interp(y,[q[1] for q in s][::-1],[q[2] for q in s][::-1]))-.011);d=su(d,e,.01);return d+(.0016 if NIV>1 else 0)*np.sin(th*12+y*60)
    if EM:
        Q=sx(P);zb_=zv(0,ny-.052,.012);k=.9+.25*(NIV==1);d=poly(P,tour(ny-.012,.016),.0165,.01);w=np.maximum(np.maximum(abs(Q[1]-(ny-.050))-(.011+.36*np.clip(Q[0]-.008,0,.06))*k,Q[0]-.060*k),-(Q[0]-.003));w=np.maximum(w,abs(z-zb_+.35*Q[0]**1.2)-.009)*.75-.004;n_=ell(P,(0,ny-.050,zb_+.004),(.014,.017,.014));return np.minimum(d,su(w,n_,.006))
    d=poly(P,tour(ny-.016,.03),.028,.02);d=su(d,poly(P,tour(ny+.010,.03,-.004),.024,.02),.006);return d-(.0022 if NIV>1 else 0)*np.cos(th*34)
mm=max(a0,nr)+.09;build('n_coll',col_,(-mm,ny-.14-lg*.34 if J else ny-.10,-mm),(mm,ny+.07,mz+.05),.0042,lambda v,n:np.where((EM&(v[:,1]<ny-.0315)&(v[:,2]>0))[:,None],lin('#b5372a'),np.tile(lin({'JEANNE':'#cf3d2b','EMILE':'#f6f0e2','GASTON':'#c9822e'}[QUI]),(len(v),1))),uv=uvc,ao=(.01,.03,.05))
if J:   # sacoche et courroie
    th=1.05;yh=yb+lg*(.30 if ST!='C' else .22);q=surfp(th,yh,.045);k={'A':.92,'B':1.05,'C':.95,'D':.85}[ST];ra=th
    def sac(P):
        X,Y,Z=P[0]-q[0],P[1]-q[1],P[2]-q[2];c_,s_=np.cos(ra),np.sin(ra);u=X*c_-Z*s_;w=X*s_+Z*c_;b=lambda a,b,c,r,yo=0:L(np.maximum(abs(u)-a+r,0),np.maximum(abs(Y-yo)-b+r,0),np.maximum(abs(w)-c+r,0))-r
        d=b(.088*k,.066*k,.034*k,.02);f=np.maximum(abs(d-.004)-.0045,-(Y+.012*k+.10*(abs(u)/.088/k)**2*.12));f=np.maximum(f,-(w+.030*k));d=np.minimum(d,f*.9-.001);return np.minimum(d,b(.012*k,.017*k,.008*k,.004,-.018*k) if 0 else d)
    build('n_sac',sac,tuple(q-.14),tuple(q+.14),.0040,lambda v,n:np.tile(lin('#9a5128'),(len(v),1))*(1+.12*noise(v.T,1.))[:,None],uv=uvc,ao=(.01,.03))
    a=[surfp(t,y,.007) for t,y in zip(np.linspace(-.85,th-.12,14),np.linspace(ny-.055,yh+.066*k,14))];a=[np.array([-C['sh'][0]*.62,ny-.022,-.01])]+a
    b=[surfp(t,y,.007) for t,y in zip(np.linspace(-2.3,-2*np.pi+th+.12,12),np.linspace(ny-.06,yh+.066*k,12))];b=[a[0]]+b
    def strap(P):d=np.minimum(poly(P,a,.0125),poly(P,b,.0125));return np.maximum(d,abs(fo(P)-.007)-.0045)
    build('n_strap',strap,(-m,yb,-mz),(m,ny+.03,mz),.0045,lambda v,n:np.tile(lin('#6f3517'),(len(v),1)),uv=uvc)
bt=[surfp(.10 if ST!='D' else .08,y,.004).tolist() for y in np.linspace(yb+lg*.30,ny-.10-(.03 if J else .0),4 if ST!='D' else 3)] if not GA else []
json.dump(dict(E=[xE,yE,zE],R=R,MY=MY,mw=F['mw'],hs=HS,ny=NY-(.0),sh=C['sh'],arm=C['arm'],mh=C['mh'],brow=[xE,by,float(bp[2])],col=col,peau=SK,qui=QUI,niv=NIV,st=ST,btn=bt,cap=[capy,rx+.016,rz+.016,cz-.012],nez=[yn-dn,zn+pn,rn],sac=q.tolist() if J else None,ra=1.05,zb=z_br,ear=list(F['ear']),nb=bool(old and (GA or ST in'AC'))),open(MESH+'/style.json','w'))

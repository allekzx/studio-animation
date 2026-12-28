from sculpt import *
# ===== TÊTE (repère : cou en y=0) ; yeux ±.092,.262,z~.2
EYE=(.092,.262,.188);ER=.066
def head(P):
    Q=sx(P);x,y,z=P
    d=ell(P,(0,.33,-.02),(.225,.2,.225));d=su(d,ell(P,(0,.16,.015),(.245,.165,.215)),.14)
    d=su(d,ell(Q,(.135,.14,.12),(.1,.085,.09)),.07)      # bajoues
    d=su(d,ell(Q,(.125,.2,.17),(.068,.05,.055)),.05)     # pommettes
    d=su(d,ell(P,(0,.045,.17),(.085,.055,.06)),.06)      # menton
    d=su(d,ell(P,(0,-.01,.07),(.15,.06,.13)),.09)        # double menton
    d=su(d,cap(P,(0,-.08,0),(0,.06,0),.13),.08)
    d=su(d,cap(Q,(.02,.345,.2),(.15,.335,.155),.026,.02),.05) # arcade
    d=ss(d,ell(Q,(EYE[0],EYE[1],EYE[2]+.035),(.074,.062,.06)),.045) # orbites
    d=su(d,ell(Q,(.098,.196,.215),(.05,.018,.022),rz=-.12),.022) # poches
    d=ss(d,cap(Q,(.085,.15,.262),(.13,.085,.222),.004),.05) # sillon
    # nez
    n=cap(P,(0,.265,.215),(0,.19,.27),.026,.04);n=su(n,ell(P,(0,.17,.285),(.054,.047,.05)),.04);n=su(n,ell(Q,(.043,.158,.262),(.027,.025,.03)),.022);n=ss(n,ell(Q,(.02,.128,.288),(.012,.012,.015)),.01)
    d=su(d,n,.03)
    # oreilles
    e=ell(Q,(.258,.2,-.02),(.03,.075,.052),ry=.5,rz=-.12);e=ss(e,ell(Q,(.278,.205,-.002),(.022,.048,.028),ry=.5),.018);e=su(e,ell(Q,(.262,.138,-.005),(.02,.024,.02)),.02);e=su(e,ell(Q,(.255,.19,.018),(.014,.018,.012)),.012)
    d=su(d,e,.022)
    # rides du front + fossette
    fr=np.exp(-((x/.12)**2))*SMO(z,.08,.15)
    for yy in(.405,.432,.456):d=d+.0035*fr*np.exp(-((y-yy-.01*np.cos(x*26)-.1*x*x)/.0055)**2)
    d=d+.003*np.exp(-((abs(x)-.016)/.006)**2-((y-.335)/.024)**2)*SMO(z,.15,.2)
    for a in(-.35,0,.35):  # pattes d'oie
        px,py=abs(x)-.168,y-.262;u=px*np.cos(a)+py*np.sin(a);w=-px*np.sin(a)+py*np.cos(a);d=d+.0028*np.exp(-(w/.004)**2)*SMO(u,0,.01)*(1-SMO(u,.025,.045))*(z>0)
    return d-.0012*noise(P,2.2)
sk,red,pal,dk=lin('#e8a581'),lin('#d4583f'),lin('#f0bd9a'),lin('#a5614c')
def hc(v,n):
    x,y,z=v.T;ax=abs(x);c=np.tile(sk,(len(v),1))
    def m(w,k):
        nonlocal c;w=np.clip(w,0,1)[:,None];c=c*(1-w)+k*w
    m(.55*SMO(y,.33,.45),pal);G=lambda cx,cy,r:np.exp(-((ax-cx)**2+(y-cy)**2)/r**2)*(z>0)
    m(.62*np.exp(-((x)**2+(y-.168)**2)/.05**2)*SMO(z,.24,.28),red);m(.42*G(.14,.175,.055),red);m(.5*SMO(ax,.235,.27),red);m(.35*G(.095,.2,.035),lin('#8d5464'))
    m(.22*SMO(noise(v.T,1.1),.6,2),red);sp=noise(v.T,4.);m(.5*SMO(sp,2.3,2.8)*SMO(y,.36,.44),dk)
    m(.42*SMO(.13-y,0,.05)*SMO(z,.02,.12),lin('#8d7c78'))
    m(.45*SMO(ax,.19,.23)*(y>.1)*(y<.4)*(z<.03),lin('#6d6a72'))
    return c*(1+.035*noise(v.T,5.))[:,None]
hv,hn=build('m_head',head,(-.33,-.1,-.29),(.33,.56,.37),.0048,hc,uv=lambda v:np.stack([v[:,0]*8+v[:,2]*3,v[:,1]*8],1),ao=(.01,.025,.05,.09))
heightmap(head,'m_face',np.linspace(-.12,.12,41),np.linspace(-.02,.16,31),0,.4)
# cheveux : couronne
i=np.where((abs(hv[:,0])>.13)&(hv[:,1]>.1)&(hv[:,1]<.36)&(hv[:,2]<-.035)|(hv[:,2]<-.12)&(hv[:,1]>.02)&(hv[:,1]<.32))[0];i=rng.choice(i,2600);r,nn=hv[i],hn[i]
def dh(p,n,s):
    o=n*(.9-.7*s);o=o+np.array([0,-.25-.5*s,-.35]);o[:,1]+=.5*np.sin(noise(p.T,.9)*2);o+=.55*np.stack([noise(p.T+q,1.3) for q in(0,3,7)],1);return o
strands('m_hair',grow(head,r,nn,dh,rng.uniform(.05,.1,len(r)),k=9,wig=.0015),rng.uniform(.0016,.0029,len(r)),hcol('#a9a4a6',len(r)),sides=4)
i=rng.choice(np.where((hv[:,1]>.5)&(abs(hv[:,0])<.05))[0],9);strands('m_top',grow(head,hv[i],hn[i],lambda p,n,s:n+np.array([.3,0,-.2])*s*3+(rng.normal(0,.2,n.shape)),rng.uniform(.09,.14,9),k=9),np.full(9,.0018),hcol('#a9a4a6',9),sides=4)
# sourcils (repère local centre ±.092,.352)
for s,nm in((-1,'m_browL'),(1,'m_browR')):
    n=420;u=rng.uniform(0,1,n);rx=s*(.022+u*.14);ry=.348+.018*np.sin(u*2.6)+rng.normal(0,.0075,n)
    z=np.full(n,.33)
    for _ in range(80):z-=np.clip(head([rx,ry,z]),-.02,.02)*.8
    R=np.stack([rx,ry,z],1);N=np.tile([0,.25,.95],(n,1));p=grow(head,R,N,lambda p,n,q:n*(.9-.6*q)+np.array([s*(.75),.35-.7*q,0])+.25*np.stack([noise(p.T+w,2.) for w in(1,4,9)],1),rng.uniform(.03,.055,n),k=7,lift=.004);p-=np.array([s*.092,.352,.2]);strands(nm,p,rng.uniform(.0014,.0024,n),hcol('#8b8689',n),sides=4)
# moustache (repère 0,.115,.26)
for s,nm in((-1,'m_mouL'),(1,'m_mouR')):
    n=1500;u=rng.beta(1.1,1.9,n);rx=s*(.004+u*.085);ry=.128-.012*u+rng.normal(0,.009,n)*(1-.3*u);z=np.full(n,.37)
    for _ in range(80):z-=np.clip(head([rx,ry,z]),-.02,.02)*.8
    R=np.stack([rx,ry,z],1);N=np.tile([0,0,1.],(n,1));ln=rng.uniform(.06,.14,n)*(1.12-.35*u)
    def dm(p,n,q):
        o=n*(.75-1.1*q);dx=abs(p[:,0]);o=o+np.stack([np.full(len(p),s*1.),-.62+2.3*SMO(dx,.07,.2),np.zeros(len(p))],1)
        tgt=.088+1.1*np.maximum(dx-.1,0)**1.25*1.2;o[:,1]+=(tgt-p[:,1])*9*q;return o+.3*np.stack([noise(p.T+w,1.5) for w in(2,5,8)],1)
    p=grow(head,R,N,dm,ln,k=12,lift=.015,wig=.0012);p-=np.array([0,.115,.26]);strands(nm,p,rng.uniform(.0019,.0032,n),hcol('#9a9598',n,.22),sides=4)
# ===== CORPS
def robe(P):
    x,y,z=P;Q=sx(P);th=np.arctan2(x,z);r=np.hypot(x,z)
    prof=np.interp(y,[.12,.2,.3,.42,.5,.6,.7,.78,.84,.9],[.3,.325,.335,.335,.305,.29,.24,.18,.13,.09])
    d=(r*(1-.05*np.cos(2*th)*-1)-prof)*.75
    d=np.maximum(d,np.maximum(.16-y,y-.88));lowk=1-SMO(y,.2,.5)
    d=d+(-.011*np.sin(th*7+2.2*np.sin(th*2)+y*4)*lowk-.006*np.sin(th*13+y*9)*lowk)
    d=d-.006*np.sin((y*70+np.sin(th*3)*2))*np.exp(-((y-.56)/.05)**2)*.7
    d=su(d,ell(Q,(.2,.7,0),(.085,.085,.085)),.07)
    lap=cap(P,(.0,.18,.31),(-.02,.5,.31),.012);d=su(d,lap,.03)
    d=ss(d,ell(P,(0,.79,.2),(.085,.2,.1),rx=-.35),.03)
    return d-.0022*noise(P,2.6)
rb,rb2=lin('#7a1730'),lin('#96233d')
uvb=lambda v:np.stack([abs(np.arctan2(v[:,0],v[:,2]))/np.pi*26,v[:,1]*24],1)
build('m_robe',robe,(-.4,.14,-.4),(.4,.9,.42),.0062,lambda v,n:rb*(1+.12*noise(v.T,1.))[:,None],uv=uvb,ao=(.015,.04,.08))
Z=lambda x,y,off=0:_z(robe,x,y)+off
def _z(f,x,y,z=.5):
    for _ in range(60):z-=float(np.clip(f([np.array([x]),np.array([y]),np.array([z])])[0],-.03,.03))*.8
    return z
cp=[(.115,.875,-.04),(.125,.84,.06),(.105,.76,.165),(.07,.66,.265),(.035,.56,.3),(.0,.505,.3)]
def collar(P):
    d=None
    for s in(1,-1):
        pts=[(s*a,b,c+(.012 if s>0 else 0)) for a,b,c in cp];e=poly([P[0],P[1],P[2]],pts,[.03,.036,.042,.042,.034,.02],.02);d=e if d is None else np.minimum(d,e)
    d=su(d,cap(P,(-.115,.875,-.04),(0,.885,-.1),.03),.02);d=su(d,cap(P,(.115,.875,-.04),(0,.885,-.1),.03),.02)
    return d-.0016*noise(P,2.6)
gold=lambda v,n:lin('#c98f2c')*(1+.1*noise(v.T,1.2))[:,None]
build('m_collar',collar,(-.22,.46,-.17),(.22,.95,.4),.0055,gold,uv=lambda v:v[:,:2]*26,ao=(.01,.03))
def belt(P):
    x,y,z=P;th=np.arctan2(x,z);r=np.hypot(x,z);d=np.maximum(abs(r-.318-.004*np.sin(th*9))-.014,abs(y-.5-.01*np.cos(th))-.03)*.8;d=d-.004
    k=ell(P,(.045,.5,.345),(.042,.038,.03));d=su(d,k,.02)
    a=poly(P,[(.045,.49,.35),(.02,.42,.37),(0,.33,.37),(-.012,.27,.365)],[.016,.018,.021,.024],.02);b=poly(P,[(.05,.49,.35),(.085,.43,.365),(.1,.35,.362),(.11,.3,.355)],[.016,.018,.021,.024],.02)
    return np.minimum(d,np.minimum(a,b))-.0012*noise(P,3)
build('m_belt',belt,(-.36,.22,-.36),(.36,.57,.42),.0055,gold,uv=uvb,ao=(.01,.03))
def pocket(P):
    d=np.maximum(np.maximum(abs(P[0]+.17)-.07,abs(P[1]-.36)-.06),abs(robe(P)-.004)-.007);return d-.006
build('m_pocket',pocket,(-.28,.27,.12),(-.08,.45,.42),.0045,lambda v,n:np.where((v[:,1]>.4)[:,None],lin('#c98f2c'),rb2),uv=uvb,ao=(.01,.03))
def under(P):
    d=ell(P,(0,.72,.06),(.13,.17,.115),rx=-.3);d=su(d,poly(sx(P),[(0,.79,.155),(.05,.835,.13),(.09,.85,.06)],[.012,.02,.02]),.012);return d
def uc(v,n):
    s=(np.floor(v[:,0]*46+.5)%2)[:,None];return lin('#e9eef7')*(1-s)+lin('#6d8fc9')*s
build('m_pj',under,(-.16,.52,-.08),(.16,.9,.22),.0045,uc,ao=(.01,.03))
def legs(P):
    Q=sx(P);x,y,z=Q;th=np.arctan2(z,x-.13);r=np.hypot(x-.13,z);d=np.maximum(r-.088-.006*np.sin(th*3+y*40)-.012*(1-SMO(y,.07,.13)),np.maximum(.055-y,y-.3))*.8;return d-.004
def lc(v,n):
    s=(np.floor(np.arctan2(v[:,2],abs(v[:,0])-.13)*4)%2)[:,None];return lin('#e9eef7')*(1-s)+lin('#6d8fc9')*s
build('m_legs',legs,(-.25,.04,-.12),(.25,.3,.12),.0055,lc,ao=(.01,.03))
def slip(P):
    Q=sx(P);d=ell(Q,(.135,.045,.055),(.085,.062,.15));d=np.maximum(d,.012-Q[1]);d=su(d,ell(Q,(.135,.07,.12),(.075,.05,.08)),.03);d=ss(d,ell(Q,(.135,.13,-.02),(.062,.075,.085)),.02)
    s=np.maximum(L((Q[0]-.135)/.092,(Q[2]-.055)/.158)-1,0)*.09;s=np.maximum(L((Q[0]-.135)/.092,(Q[2]-.055)/.158)*.09-.09,abs(P[1]-.009)-.009);return np.minimum(d,s)-.0025*noise(P,3)
build('m_slip',slip,(-.25,-.004,-.13),(.25,.16,.25),.0055,lambda v,n:np.where((v[:,1]<.02)[:,None],lin('#3a2a22'),lin('#6b4a35'))*(1+.12*noise(v.T,2.))[:,None],uv=lambda v:v[:,[0,2]]*26,ao=(.01,.03))

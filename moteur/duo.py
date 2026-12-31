# Lina et M. Albin (episode 8 h 12). Usage : STYLE=LINA MESH=mesh_LINA python3 duo.py. Derive de nora.py.
from sculpt import *
import sculpt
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
K.update(tilt=-.23,scalp='#3a1d14',old=0.,ears=0.)
K.update({
 'LINA':dict(E=(.083,.254,.111),R=.073,kx=.97,ky=1.06,low=(.163,.142),chk=(.09,.18,.07,.054),chin=(.032,.03,.075),nose=.92,pt=.003,hair=.8,wave=.55,dens=1.3,hat1=0,buns=((0.,.605,-.09,.112),),skin='#cf9068',rose=.75,fr=.55,hs='#2b1811',h1='#3b2218',h2='#5a3423',brow='#22130f',bw=1.15,coat='#e2583e',lap='#cf4a33',knit='#fff1d8',
   X=dict(lash=1.3,wing=.2,mw=.047,lips=1.15,iris=['#e0a85a','#935a28','#40210f',.8,.37],lip='#b5524a',tenue='sweat')),
 'JEANNE':dict(E=(.08,.255,.113),R=.066,kx=.94,ky=1.12,low=(.16,.142),chk=(.09,.18,.068,.052),chin=(.031,.029,.074),nose=1.0,pt=.006,hair=1.0,wave=.7,dens=1.3,hat1=1,skin='#f2c3a4',rose=1.25,fr=1.1,hs='#5a1f0d',h1='#8c3214',h2='#c8602a',brow='#6e2a12',bw=1.0,hat='#e9dcc0',coat='#1f5a4a',lap='#17453a',knit='#c8452f',
   X=dict(lash=1.0,wing=.08,mw=.045,lips=1.0,iris=['#a8c8a0','#4f7f5a','#1c3a28',.78,.36],lip='#b9574c',tenue='caban')),
 'ALBIN':dict(E=(.076,.262,.112),R=.06,kx=.9,ky=1.24,low=(.165,.15),chk=(.092,.185,.062,.05),chin=(.04,.034,.07),jaw=.03,nose=1.45,pt=.012,hair=.6,dens=1.5,skin='#efbfa2',rose=.95,fr=.25,hs='#c9c6c0',h1='#d9d6cf',h2='#fffdf6',brow='#efece4',bw=2.1,hat='#7c2030',coat='#b98a55',lap='#8e6338',knit='#fbf8f0',tilt=.05,scalp='#b9b0a8',old=1.,ears=1.,
   X=dict(lash=.45,wing=0.,mw=.045,lips=.75,iris=['#a9cbe0','#5d8bab','#25435a',.78,.36],lip='#b9665c',tenue='manteau'))}[ST])
if K['old']:lin0=lin
FORME=ST
ST='A'
# ---- variantes de matiere et de forme : VAR=FILM (defaut), PATE, FEUTRE, BOIS, VINYLE, CONTE
VAR=os.environ.get('VAR','FILM');LI=ST=='A' and not K['old'];K['rid']=1.
def mul(**k):
    for a,b in k.items():K[a]=K[a]*b
if VAR=='PATE':mul(kx=1.13,ky=.86,nose=1.35,R=.95,groove=3.2,rid=1.5,rose=1.3);K.update(fib=0,fr=0.)
if VAR=='FEUTRE':mul(kx=1.1,ky=.88,nose=1.15,rid=.3,rose=1.7);K.update(fr=0.)
if VAR=='BOIS':mul(kx=.98,ky=1.06,nose=1.3,groove=3.,rid=1.5,rose=.9);K.update(fib=0,fr=0.,jaw=K['jaw']*1.3)
if VAR=='VINYLE':mul(kx=1.12,ky=.76,nose=.72,R=.98,groove=1.8,rid=.25,rose=1.5);K.update(fib=0,fr=0.,pt=0.);K['X'].update(lash=.6,wing=0.,iris=['#4a2a18','#24130b','#0d0705',1.35,.72] if LI else ['#3f6f92','#1b3a55','#0a1722',1.35,.72])
if VAR=='CONTE':
    mul(kx=.86,ky=1.24,nose=1.22,rid=1.35,rose=.55,bw=.8);K.update(ring=1.,fr=.2)
    if LI:K.update(hair=1.75,skin='#c9a78e',hs='#0f0f15',h1='#191a22',h2='#343a4c',brow='#121217',coat='#7d2b2b',lap='#642020',knit='#b9ad98',buns=((0.,.625,-.09,.085),));K['X'].update(iris=['#c9b27a','#7d6a3a','#2e2614',.62,.2],lip='#7e4348')
    else:K.update(skin='#ddcdc2',coat='#4d4a47',lap='#33302f',hat='#3d1520',h1='#b9bcc2',hs='#9a9da5',h2='#e6e8ec',knit='#cfc9bd');K['X'].update(iris=['#dfe8ee','#93a7b5','#3d4b58',.6,.2],lip='#8a5a58')
if VAR=='PEINT':   # proportions plus proches du reel : petits yeux, visage taille, pour la peinture et la camera de surveillance
    mul(kx=.93,ky=1.17,nose=1.2,rid=1.2,rose=.9,bw=.85);K.update(fr=.5,E=(.071,.262,.121) if LI else (.068,.266,.124),R=.052 if LI else .046,chk=(.09,.18,.066,.05))
    if FORME=='JEANNE':pass
    elif LI:K.update(hair=1.15,wave=.9,hs='#1d100d',h1='#2c1913',h2='#5b3322',coat='#c7452b',lap='#a83722');K['X'].update(lash=1.0,wing=.12,mw=.043)
    else:K.update(coat='#a87a45',lap='#6f4a28',hat='#7a1a28')
if VAR!='FILM':
    from scipy.spatial import cKDTree
    _sd=np.random.default_rng(8).uniform((-.42,-.3,-.42),(.42,1.05,.42),(9500,3));_kd=cKDTree(_sd)
def CH(P,visage=0):
    x,y,z=P
    if VAR=='BOIS':
        sh=np.shape(x);r1=_kd.query(np.stack([np.ravel(x),np.ravel(y)*.8,np.ravel(z)],1),distance_upper_bound=.06,workers=2)[0].reshape(sh);d=.0042*(1-np.clip(r1/.03,0,1)**2)
    elif VAR=='PATE':d=.0024*noise(P,1.3)+.0011*noise(P,3.2)
    elif VAR=='FEUTRE':d=.0016*noise(P,2.)
    else:return 0.
    if visage:
        X=abs(x);d=d*SMO(L(X-K['E'][0],y-K['E'][1]),K['R']*1.05,K['R']*1.5)*(1-(L(x/.075,(y-MY)/.045)<1)*(z>.08))
    return d
_build=build
def build(name,f,*a,**k):return _build(name,(lambda P:f(P)+CH(P)) if name not in('n_head','n_hair') and VAR!='FILM' else f,*a,**k)
_str=strands;GROS={'PATE':{'n_brow':(11,.0062),'n_mous':(30,.0046),'n_barb':(46,.005),'n_plum':(70,.0032)},'BOIS':{'n_brow':(16,.0048),'n_mous':(44,.0036),'n_barb':(64,.0042),'n_plum':(90,.0026)},'VINYLE':{'n_brow':(70,.005),'n_mous':(130,.0042),'n_barb':(220,.0048),'n_plum':(160,.0026)},'FEUTRE':{'n_fib':(2100,.0048),'n_brow':(34,.0036),'n_mous':(80,.0032),'n_barb':(120,.0036),'n_fly_':(1,.001)}}
def strands(name,p,r0,c,**k):
    if VAR in('PATE','BOIS','VINYLE') and name in('n_mous','n_barbe'):return
    g=next((v for q,v in GROS.get(VAR,{}).items() if name.startswith(q)),None)
    if g is None or name=='n_fly':return _str(name,p,r0,c,**k)
    j=np.random.default_rng(3).choice(len(p),min(g[0],len(p)),replace=False);k.update(sides=8,tip=.75,root=.9);k.pop('nb',None) if VAR!='FEUTRE' or name!='n_fib' else None
    if k.get('nb') is not None:k['nb']=k['nb'][j]
    _str(name,p[j],np.full(len(j),g[1])*np.random.default_rng(4).uniform(.8,1.2,len(j)),np.asarray(c)[j],**k)
def duvet(nom,v,n,col,N,l,ok):
    i=rng.choice(np.where(ok)[0],N);k=5;S=np.linspace(0,1,k)[None,:,None];t=rng.normal(0,.75,(N,3));t[:,1]-=.25;p=v[i][:,None]+S*l*(n[i][:,None]*.8+S*t[:,None]);_str(nom,p,np.full(N,.00042),np.clip(col[i]*rng.uniform(.95,1.35,(N,1)),0,1),sides=3,tip=.3,nb=n[i])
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
    return su(d,cap(P,(0,-.17,-.035),(0,.09,-.02),.066 if K['X']['tenue']=='sweat' else .056),.05)*min(kx,1)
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
    if K['old']:
        P0=[x,y,z];Q0=sx(P0)
        X_,Y_=Q0[0],Q0[1];av=SMO(z,.03,.09)
        def gv(pts,w,dep):                                  # pli : creux dessine de face, suit la peau
            m=None
            for (a0,b0),(a1,b1) in zip(pts,pts[1:]):
                q=np.clip(((X_-a0)*(a1-a0)+(Y_-b0)*(b1-b0))/((a1-a0)**2+(b1-b0)**2),0,1);e=L(X_-a0-q*(a1-a0),Y_-b0-q*(b1-b0));m=e if m is None else np.minimum(m,e)
            A=np.array(pts);c_=(A.min(0)+A.max(0))/2;h_=np.linalg.norm(A.max(0)-A.min(0))/2+.004;w=w*1.55;fd=1-SMO(L(X_-c_[0],Y_-c_[1])/h_,.45,1.1)
            return .46*K['rid']*dep*av*fd*(np.exp(-(m/w)**2)-.5*np.exp(-((m-w*1.8)/w)**2))
        d=d+gv([(-.092,.372),(-.045,.38),(0,.374),(.045,.38),(.092,.372)],.0036,.0042)+gv([(-.1,.392),(-.05,.402),(0,.396),(.05,.402),(.1,.392)],.0036,.004)+gv([(-.08,.416),(-.04,.423),(0,.418),(.04,.423),(.08,.416)],.0034,.003)+gv([(.011,.318),(.014,.343)],.003,.003)
        d=d+gv([(.031,.166),(.05,.146),(.06,.122),(.061,.104)],.0042,.0052)+gv([(.045,.178),(.075,.17),(.108,.181)],.0036,.0036)+gv([(.052,.19),(.078,.183),(.104,.192)],.003,.002)
        for k_ in(-1,0,1):d=d+gv([(.142,.258+k_*.007),(.166,.256+k_*.02)],.0028,.0038)
        d=su(d,ell(P0,(0,.222,.192),(.0125,.026,.014)),.02)                                                                                          # bosse du nez
    if K['ears']:
        Q0=sx([x,y,z]);e=ell(Q0,(.187,.235,-.012),(.021,.056,.036),ry=-.35);e=su(e,ell(Q0,(.181,.187,.002),(.014,.02,.016)),.02);e=ss(e,ell(Q0,(.209,.242,.004),(.015,.033,.019),ry=-.35),.012);e=su(e,ell(Q0,(.19,.225,.012),(.008,.012,.008)),.012);d=su(d,e,.018)
    return d
_head=head
if VAR!='FILM':head=lambda P:_head(P)+CH(P,1)
sk=lin(K['skin']);rose=lin('#e8705c');fk=[(rng.normal(.085,.036)*rng.choice([-1,1]),rng.normal(.186,.013),rng.uniform(.0014,.0027)) for _ in range(34)]+[(rng.normal(0,.02),rng.normal(.205,.01),rng.uniform(.0013,.0022)) for _ in range(7)]
def hc(v,n):
    x,y,z=v.T;ax=abs(x);y0=y;y=wy(y);c=np.tile(sk,(len(v),1));G=lambda cx,cy,r,q=1:np.exp(-((ax-cx)**2+((y-cy)*q)**2)/r**2)*(z>0)
    c=blend(c,.4*SMO(y,.33,.42),np.clip(sk*1.25,0,1));c=blend(c,.42*K['rose']*G(.108,.172,.052,1.25),rose);c=blend(c,.34*K['rose']*np.exp(-(x**2+(y-.183)**2)/.024**2)*SMO(z,.18,.21),rose);c=blend(c,.4*SMO(ax,.185,.205)*(y>.14)*(y<.29),rose)
    c=blend(c,.16*np.exp(-((L(ax-E[0],y-E[1])-.073)/.016)**2)*(z>.08)*(y>E[1]),lin('#b8705f'))
    c=blend(c,K['ring']*.6*np.exp(-((L((ax-E[0])*.9,y0-E[1]+.02)-R*.98)/.024)**2)*(z>.05),lin('#7d5560'))
    for a,b,r in fk:c=blend(c,K['fr']*.36*(1-SMO(L(x-a,y-b),r*.4,r))*(z>.05),lin('#b9704a'))
    return blend(c,.95*(z<-.04)*(y>.1)*(ax<.185),lin(K['scalp']))
uvs=lambda v:np.stack([v[:,0]*8+v[:,2]*3,v[:,1]*8],1)
hv,hn=build('n_head',head,(-.27,-.28,-.27),(.27,.6,.29),.004,hc,uv=uvs,ao=(.012,.03,.06,.1),aos=.6)
heightmap(head,'n_face',np.linspace(-.17,.17,101),np.linspace(-.1,.4,121),0,.34)
sculpt.RACINE=.74 if K['old'] else .5
if VAR=='FEUTRE':
    _x,_y,_z=hv.T;_ok=~((L(abs(_x)-E[0],_y-E[1])<R*1.12)&(_z>0))&~((abs(_x)<.075)&(abs(_y-MY)<.04)&(_z>.05))&(_y>-.1);duvet('n_duvet',hv,hn,hc(hv,hn),30000,.0042,_ok)
# ---- cheveux : volume propre (carre), puis fibres fines couchees dessus
ca,sa=np.cos(K['tilt']),np.sin(K['tilt'])
def til(P):
    y,z=P[1]-.452,P[2]+.035;return P[0],y*ca-z*sa,y*sa+z*ca
def shell(P):
    if K['old']:
        Q=sx(P);x,y,z=P;d=ell(P,(0,.35,-.035),(.205,.2,.208));d=su(d,ell(P,(0,.2,-.075),(.176,.12,.135)),.08);d=su(d,ell(Q,(.172,.33,.015),(.03,.07,.06)),.04)
        d=ss(d,ell(P,(0,.22,.27),(.3,.4,.235)),.025);d=ss(d,ell(Q,(.2,.232,.0),(.045,.062,.05)),.02);d=np.maximum(d,.12-y+.01*np.cos(x*40))
        X,Yt,Z=til(P);d=np.maximum(d,np.where(Yt>-.004,.02,-1.));th=np.arctan2(x,z+.03);return d+.0025*np.sin(th*24+2*np.sin(y*20))
    hy=K['hair'];P=[P[0]/(1+(kx-1)*.55),np.where(P[1]<.3,.3-(.3-P[1])/hy,P[1]),P[2]]
    Q=sx(P);x,y,z=P
    d=ell(P,(0,.35,-.035),(.226,.21,.218));d=su(d,ell(P,(0,.17,-.085),(.205,.15,.135)),.08)
    lock=poly(Q,[(.2,.34,.03),(.214,.24,.04),(.205,.14,.06),(.176,.085,.082)],[.034,.043,.045,.026],.04);d=su(d,lock,.05 if FORME in 'ABCD' else .1)
    d=ss(d,ell(P,(0,.175,.24),(.163,.195,.205)),.03);d=np.maximum(d,.05-y+.012*np.cos(x*9))
    b=poly(P,[(-.05,.465,.145),(.03,.43,.182),(.11,.38,.166),(.172,.31,.11)],[.024,.026,.023,.01],.03)   # meche de front
    b2=poly(P,[(-.075,.445,.15),(-.13,.39,.14),(-.178,.32,.095)],[.022,.022,.01],.03)
    d=su(d,np.minimum(b,b2),.018)
    if not K['hat1']:
        d=su(d,poly(P,[(-.03,.542,.02),(.04,.512,.115),(.115,.435,.15),(.178,.33,.112)],[.036,.036,.03,.012],.03),.05);d=su(d,poly(P,[(-.05,.545,.02),(-.11,.5,.105),(-.165,.41,.12),(-.195,.32,.09)],[.034,.034,.028,.012],.03),.05);d=ss(d,cap(P,(-.045,.612,-.04),(-.06,.5,.19),.003),.03)
        for bx,by,bz,br in K['buns']:
            q=[(Q if bx else P)[0]-bx,(P[1]-by),P[2]-bz];rr=L(*q);an=np.arctan2(q[1],q[0]);d=su(d,(rr-br-.006*K['groove']*np.sin(an*3+rr*70+q[2]*45))*.8,.012)
    if not K['hat1']:d=np.maximum(d,np.minimum(np.minimum(.1-abs(P[0]),P[2]+.03),.12-y))
    if not K['hat1']:d=ss(d,ell(P,(-.02,.318,.215),(.135,.125,.1)),.022)
    if K['wave']:
        ph=np.arctan2(P[0],P[2]+.03);d=d+K['wave']*.014*np.sin(P[1]*46+3*np.sin(ph*2)+1.4*np.sin(ph*7))*SMO(.42-P[1],0,.15)*.8
    X,Yt,Z=til(P);d=np.maximum(d,np.where((Yt>-.012)&(K['hat1']>0),ell([X,Yt,Z],(0,-.02,0),(.224,.21,.222)),-1.))
    th=np.arctan2(x,z+.03);return d+.0022*K['groove']*np.sin(th*(31 if K['fib'] else 17)+2.2*np.sin(y*13+th*3))*SMO(.46-y,0,.06)
_shell=shell
if VAR!='FILM':shell=lambda P:_shell(P)+CH(P)*1.3
hcA=lin(K['h1'] if not K['fib'] else K['hs']);HL=(-.3,.3-(.3+.02)*K['hair'],-.29);build('n_hair',shell,HL,(.3,.75,.26),.0046,lambda v,n:np.tile(hcA,(len(v),1))*(1+.12*noise(v.T,1.5))[:,None],ao=(.012,.03,.06),aos=.8)
from skimage.measure import marching_cubes
def surf(f,lo,hi,res):
    ax=[np.arange(l,h+res,res) for l,h in zip(lo,hi)];v,_,_,_=marching_cubes(f(np.meshgrid(*ax,indexing='ij')),0,spacing=(res,)*3);return v+np.array(lo)
sv=surf(shell,HL,(.3,.75,.26),.006);sn=nap(shell,sv);out=head(sv.T)>.006
def flow(p,n,s):
    x,y,z=p.T;fr=(K['old']==0)&(z>.1)&(y>.3)&(y<(9 if K['hat1'] else .47));o=np.stack([-np.sign(x)*.25*SMO(.16-y,0,.1)*(K['hair']<1.2),-1+0*x,.05+0*x],1)
    o=o+np.stack([K['wave']*.7*np.sin(y*40+x*30),0*x,K['wave']*.5*np.cos(y*40+z*25)],1)
    if not K['hat1']:o=np.where(((y>.44)&(z>-.12))[:,None],np.stack([np.sign(x+.05)*1.1,-.5+0*x,.35-.5*s+0*x],1),o)
    for bx,by,bz,br in K['buns']:
        qx=x-np.sign(x)*bx;qy=y-by;m=L(qx,qy,z-bz)<br*1.25;o=np.where(m[:,None],np.stack([-qy+.4*qx,qx+.4*qy,0*x+.02],1)*12,o)
    side=np.where(x>-.075,1,-1);o=np.where(fr[:,None],np.stack([side*1.,-.45-.4*s+0*x,-.35+0*x],1),o);return o+.05*np.stack([noise(p.T+q,.8) for q in(0,3,7)],1)
HB=.3-(.3-.062)*K['hair']-.02*K['old']
i=rng.choice(np.where(out&(sv[:,1]>.3-.23*K['hair'])&(sv[:,1]<(.5 if K['hat1'] else .75)))[0],int((15000 if K['hat1'] else 21000)*K['hair']*K['dens']));r=sv[i]
p=grow(shell,r,sn[i],flow,rng.uniform(.06,.1,len(r)),k=9,lift=.0016,hug=.85);p=clump(p,40,.3,len(r));bad=(np.abs(shell(p.reshape(-1,3).T)).reshape(p.shape[:2]).max(1)>.03)|(np.linalg.norm(p[:,-1]-p[:,0],axis=1)>.16);p[bad]=p[bad][:,:1]+(p[bad]-p[bad][:,:1])*.02;p[:,:,1]=np.where(p[:,:,1]<HB,HB+(p[:,:,1]-HB)*.25,p[:,:,1])
g=noise(r.T,2.2)[:,None]*.12;c=hcol(K['h1'],len(r),.06)*(1+g);hi=rng.random(len(r))<.16;c[hi]=hcol(K['h2'],hi.sum(),.05);strands('n_fib',p,rng.uniform(.0013,.0021,len(r)),np.clip(c,0,1),sides=3,tip=.1,nb=sn[i])
i=rng.choice(np.where(out&(sv[:,1]<HB+.14))[0],60);strands('n_fly',grow(shell,sv[i],sn[i],lambda p,n,s:flow(p,n,s)+n*.35+rng.normal(0,.1,n.shape),rng.uniform(.018,.04,60),k=9),np.full(60,.0006),hcol(K['h1'],60,.1),sides=3)
# ---- sourcils
for s,nm in((-1,'n_browL'),(1,'n_browR')):
    if VAR not in('FILM','CONTE','PEINT'):
        nb_=5 if VAR=='FEUTRE' else 1;q_=[];w_=1.35 if K['old'] else .95
        for j_ in range(nb_):
            u=np.linspace(0,1,18);o_=(j_-(nb_-1)/2)*.0042
            pp=drop(head,s*(E[0]-R*.62+u*max(R,.066)*1.32),E[1]+R+.011+.015*np.sin(u*2.3)+o_*(1-.5*u),.32);pp[:,2]+=.003;q_.append(pp-np.array([s*E[0],E[1]+R+.009,.165]))
        q_=np.array(q_);rr=(.0034 if nb_>1 else .0082)*w_;_str(nm,q_,np.full(nb_,rr),np.tile(np.clip(lin(K['brow'])*1.15,0,1),(nb_,1)),sides=14,tip=.3,root=.75);continue
    n=620;u=rng.beta(1.1,1.2,n);Rr=drop(head,s*(E[0]-R*.62+u*R*1.32),E[1]+R+.008+.013*np.sin(u*2.3)+rng.normal(0,1,n)*(.0042-.0028*u)*K['bw']*SMO(u,-.25,.2),.32);N=nap(head,Rr)
    p=grow(head,Rr,N,lambda p,n,q:n*(.35-.3*q)+np.array([s*1.,.32-.6*q,0]),rng.uniform(.013,.021,n),k=6,lift=.004);p=clump(p,10,.35,n);p-=np.array([s*E[0],E[1]+R+.009,.165]);strands(nm,p,rng.uniform(.0008,.0013,n),hcol(K['brow'],n,.08),sides=3,nb=N)
# ---- bonnet (cotes tricotees + revers)
if K['old']:
    def crown(P):
        x,y,z=til(P);Q=sx([x,y,z]);r=np.hypot(x,z*.95);pr=np.interp(y,[-.02,.06,.13,.19,.26],[.232,.226,.214,.196,.15]);d=np.maximum((r-pr)*.92,-.0-y);e=y-.2+.12*(z+.02)*(z<0)-.02;k=.05;h=np.maximum(k-abs(d-e),0)/k;d=np.maximum(d,e)+h*h*k*.25
        d=ss(d,cap([x,y,z],(0,.262,.17),(0,.245,-.14),.05,.038),.05);return ss(d,ell(Q,(.155,.19,.165),(.055,.085,.05),ry=.6),.06)
    def hat(P):
        x,y,z=til(P);r=np.hypot(x,z*.95);th=np.arctan2(x,z);q=np.clip((r-.225)/.1,0,1.4);yb=.004+q**2*(.05*np.sin(th)**2+.045*SMO(-np.cos(th),0,1)-.012*SMO(np.cos(th),.2,1))
        b=L(np.maximum(r-.318,0),np.maximum(abs(y-yb)-.0015,0))*.75-.0055;b=np.maximum(b,.15-r);return su(crown(P),b,.012)-.0006*noise(P,3.)
    bc=lin(K['hat']);build('n_bean',hat,(-.37,.38,-.4),(.37,.75,.38),.0046,lambda v,n:np.tile(bc,(len(v),1))*(1+.1*noise(v.T,1.2))[:,None],uv=lambda v:v[:,[0,2]]*30,ao=(.01,.03,.07),aos=1.1)
    def band(P):
        x,y,z=til(P);d=np.maximum(abs(crown(P)-.0025)-.0035,abs(y-.034)-.024)*.8-.0015
        nq=ell([x,y,z],(-.236,.036,.02),(.012,.026,.038));nq=np.minimum(nq,ell([x,y,z],(-.24,.036,.02),(.015,.029,.01)));return np.minimum(d,nq)
    build('n_band',band,(-.29,.42,-.3),(.29,.56,.3),.0042,lambda v,n:np.tile(lin('#1c1518'),(len(v),1)),uv=lambda v:v[:,:2]*30,ao=(.01,.03))
    n=420;u=rng.random(n);sg=rng.choice([-1,1],n);b0=np.array([-.243,.495,.03]);ax_=np.array([-.10,.95,-.3]);ax_/=np.linalg.norm(ax_);sd=np.array([0,.3,.95]);sd=sd-ax_*(sd@ax_);sd/=np.linalg.norm(sd);R0=b0+u[:,None]*.13*ax_
    ln=.024*np.sin(np.pi*np.clip(u*.88+.12,0,1))**.7;k=7;S=np.linspace(0,1,k)[None,:,None];p=R0[:,None]+S*ln[:,None,None]*(sg[:,None,None]*sd+ax_*.75)+S**2*np.array([-.004,0,0]);fc=np.where((u>.78)[:,None],hcol('#e8b04a',n,.1),hcol('#2f6a66',n,.12));strands('n_plume',p,np.full(n,.0011),fc,sides=3,nb=np.tile([-1.,0,.2],(n,1)))
    if VAR in('PATE','BOIS','VINYLE'):
        wb=lambda v,n:np.tile(lin('#efece4'),(len(v),1));z0=float(drop(head,np.array([0.]),np.array([MY+.024]),.3)[0,2]);zc=float(drop(head,np.array([0.]),np.array([MY-.034]),.3)[0,2]);g_={'VINYLE':.0006,'PATE':.0022,'BOIS':.002}[VAR]
        def mou(P):
            Q=sx(P);d=poly(Q,[(.004,MY+.027,z0+.004),(.026,MY+.024,z0+.002),(.05,MY+.017,z0-.012),(.066,MY+.029,z0-.026)],[.0088,.0105,.0072,.0024],.008);return d+g_*np.sin((Q[1]*.9-Q[0]*.35)*520)
        _build('n_mous',mou,(-.09,MY-.02,z0-.06),(.09,MY+.06,z0+.03),.0026,wb,uv=lambda v:v[:,:2]*8,ao=(.006,.015))
        def bar(P):
            x,y,z=P;d=poly(P,[(0,MY-.036,zc-.012),(0,MY-.075,zc-.004),(0,MY-.135,zc+.012)],[.031,.024,.0035],.02);d=np.maximum(d,abs(x)*.25+y-(MY-.027));return d+g_*1.4*np.sin(x*(420-900*np.clip(MY-.03-y,0,.1))+y*14)
        _build('n_barbe',bar,(-.06,MY-.16,zc-.07),(.06,MY,zc+.05),.0027,wb,uv=lambda v:v[:,:2]*8,ao=(.006,.015))
    # moustache et barbiche
    n=1500;u=rng.uniform(-1,1,n);Rr=drop(head,u*.036,MY+.026+.005*np.cos(u*2)+rng.normal(0,.0032,n),.3);N=nap(head,Rr);s_=np.sign(u)
    p1=grow(head,Rr,N,lambda p,n_,q:n_*(.3-.25*q)+np.stack([s_*1.,-.42+1.25*q*(abs(p[:,0])>.03),0*s_],1),rng.uniform(.026,.046,n)*(.65+.5*abs(u)),k=9,lift=.006);p1=clump(p1,24,.45,n);c1=hcol('#e9e6de',n,.07);strands('n_mous',p1,rng.uniform(.0009,.0014,n),c1,sides=3,nb=N)
    n=2300;a=rng.normal(0,.021,n);b=rng.uniform(0,1,n);Rr=drop(head,a*(1-.3*b),MY-.027-b*.034,.3);N=nap(head,Rr);tip=np.array([0,MY-.128,.205])
    p2=grow(head,Rr,N,lambda p,n_,q:n_*(.45-.4*q)+(tip-p)*(6+10*q)+np.array([0,-.55,.1]),rng.uniform(.045,.078,n)*(1-.25*b),k=10,lift=.004);p2=clump(p2,34,.4,n);strands('n_barbe',p2,rng.uniform(.001,.0015,n),hcol('#e9e6de',n,.07),sides=3,nb=N)
# ===== corps (repere monde ; tete posee a y=1.02)
def coll(P):
    x,y,z=P;Q=sx(P)
    if K['old']:
        r=np.hypot(x,z+.015);d=np.maximum(abs(r-.079-.05*np.clip(1.0-y,0,.1))-.004,abs(y-.985)-.052)*.85-.002
        d=np.minimum(d,np.maximum(np.maximum((L(x,z/.8)-np.interp(y,[.68,.82,.9,.95,1.0],[.196,.19,.165,.122,.1]))*.75+.006,np.maximum(Q[0]-.03-.34*np.clip(y-.8,0,1),np.maximum(y-1.0,.77-y))),-z)+.0025*np.exp(-((Q[0]-.0)/.003)**2))                       # plastron
        w=np.maximum(np.maximum(abs(np.hypot(x,z+.015)-.094-.22*np.clip(1.02-y,0,.1))-.0035,np.maximum(y-1.03,.958+.9*np.clip(.05-Q[0],0,1)-y)),np.maximum(.012-Q[0]+.0*y,-z+.01))*.8-.0015;return np.minimum(d,w)
    return np.minimum(poly(Q,[(.045,.905,.166),(.05,.86,.173),(.046,.80,.176),(.049,.735,.181)],.0052),ell(Q,(.049,.728,.181),(.0078,.014,.0078)))
build('n_coll',coll,(-.17,.7,-.17),(.17,1.1,.21),.0034,lambda v,n:np.tile(lin(K['knit']),(len(v),1)),uv=lambda v:np.stack([np.arctan2(v[:,0],v[:,2]+.02)/np.pi*13,v[:,1]*31],1),ao=(.01,.03,.05))
def coat(P):
    x,y,z=P;Q=sx(P);pr=np.interp(y,[.3,.36,.5,.68,.82,.9,.95,1.0],[.262,.258,.228,.196,.19,.165,.12,.08]);r=L(x,z/.8);d=(r-pr)*.75;d=np.maximum(d,np.maximum(.335-y,y-.985));d=su(d,ell(Q,(.155,.855,0),(.07,.075,.075)),.07)
    d=d-.006*np.sin(np.arctan2(x,z)*7+y*4)*SMO(.62-y,0,.25)-.004*np.sin((Q[0]*.8+y)*60)*np.exp(-((Q[0]-.14)**2+(y-.76)**2)/.045**2)
    if K['X']['tenue']=='sweat':
        pk=np.maximum(np.maximum(abs(x)-.125+.35*np.clip(y-.47,0,1),abs(y-.485)-.075),-z);sh=abs(d-.006)-.006;d=su(d,np.maximum(sh,pk),.006)
        return d-.0008*noise(P,2.2)
    d=ss(d,np.maximum(abs(x-.045-.02*(y-.6))-.003,-z)-.0005,.006)                      # bord de fermeture
    d=ss(d,cap(Q,(.0,.99,.12),(.0,.80,.2),.062,.012),.02)                                   # encolure
    return d-.0008*noise(P,2.2)
nv=lin(K['coat'])
cv,cn=build('n_coat',coat,(-.32,.31,-.27),(.32,1.02,.27),.005,lambda v,n:np.tile(nv,(len(v),1))*(1+.09*noise(v.T,1.3))[:,None],uv=lambda v:np.stack([v[:,0]*30+v[:,2]*30,v[:,1]*30],1),ao=(.012,.035,.08))
if VAR=='FEUTRE':duvet('n_duvetc',cv,cn,np.tile(nv,(len(cv),1)),26000,.011,cv[:,1]<.95)
def lapel(P):
    Q=sx(P);x,y,z=P
    if K['X']['tenue']=='sweat':
        d=poly(Q,[(0,.985,-.165),(.085,.99,-.135),(.142,.975,-.04),(.128,.95,.06),(.078,.915,.128),(.02,.88,.16)],[.052,.052,.046,.038,.03,.02],.03);d=su(d,ell(P,(0,.93,-.185),(.12,.085,.05)),.05)
        d=ss(d,poly(Q,[(0,1.02,-.125),(.075,1.025,-.095),(.113,1.0,-.02),(.098,.975,.065),(.05,.93,.13)],[.026,.026,.022,.018,.008],.02),.02);return d-.0007*np.sin(np.arctan2(x,z)*9+y*22)-.0008*noise(P,2.2)
    pts=[(.03,.985,-.115),(.115,.985,-.05),(.125,.955,.055),(.085,.885,.142),(.05,.82,.168)]
    d=None
    for a,b,wa,wb in zip(pts,pts[1:],(.036,.04,.045,.04),(.04,.045,.04,.012)):
        e=cap(Q,a,b,wa,wb);d=e if d is None else su(d,e,.03)
    sh=abs(coat(P)-.011)-.0065;return np.maximum(d,sh)*.8-.004
build('n_lap',lapel,(-.24,.76,-.26),(.24,1.08,.24),.0042,lambda v,n:np.tile(lin(K['lap']),(len(v),1)),uv=lambda v:np.stack([v[:,0]*30+v[:,2]*30,v[:,1]*30],1),ao=(.01,.03))

if K['old']:
    def bow(P):
        Q=sx(P);x,y,z=P;d=ell(P,(0,.944,.127),(.016,.019,.014));w=np.maximum(np.maximum(abs(Q[1]-.944)-(.012+.34*np.clip(Q[0]-.008,0,.07)),Q[0]-.07),-(Q[0]-.004));w=np.maximum(w,abs(z-.122+.5*Q[0]**1.3)-.007-.003*np.cos((y-.944)*230)*SMO(.05-Q[0],0,.04))*.75-.004;return su(d,w,.008)
    build('n_bow',bow,(-.1,.9,.03),(.1,1.01,.16),.003,lambda v,n:np.tile(lin('#7c2030'),(len(v),1)),uv=lambda v:v[:,:2]*30,ao=(.008,.02))
json.dump(dict(E=E,R=R,MY=MY,ST=ST,X=K['X'],hat=K['hat1'],coat=K['coat'],lap=K['lap'],by=E[1]+R+.009,fib=K['fib'],V=VAR,kx=kx,ky=ky,peau=K['skin']),open(MESH+'/style.json','w'))

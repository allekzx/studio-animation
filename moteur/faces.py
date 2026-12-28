from sculpt import *
def blend(c,w,k):w=np.clip(w,0,1)[:,None];return c*(1-w)+k*w
def drop(f,rx,ry,z0):
    z=np.full(len(rx),z0)
    for _ in range(90):z-=np.clip(f([rx,ry,z]),-.02,.02)*.8
    return np.stack([rx,ry,z],1)
def nap(f,p,e=.004):
    q=f(p.T);g=np.stack([f((p+np.eye(3)[j]*e).T)-q for j in range(3)],1);return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
def clump(p,ratio,s0,n):
    r=p[:,0];g=rng.choice(n,max(4,n//ratio),replace=False);D=((r[:,None]-r[g][None])**2).sum(2);j=g[D.argmin(1)];s=np.linspace(0,1,p.shape[1])[None,:,None];return p+(p[j]-p)*(s0*s**1.1)
# =================== MARCEL
ME=(.09,.278,.137);MR=.082
def m_base(P):
    Q=sx(P);x,y,z=P
    d=ell(P,(0,.335,-.02),(.228,.198,.222));d=su(d,ell(P,(0,.165,.01),(.25,.165,.215)),.16)
    d=su(d,ell(Q,(.14,.155,.125),(.105,.09,.092)),.09);d=su(d,ell(P,(0,.05,.155),(.085,.05,.065)),.08)
    d=su(d,cap(P,(0,-.08,0),(0,.06,0),.13),.09);return d
def m_head(P):
    Q=sx(P);x,y,z=P;d=m_base(P)
    d=su(d,cap(Q,(.03,.375,.185),(.15,.365,.14),.022,.016),.06)
    d=ss(d,ell(Q,(ME[0],ME[1]-.004,.245),(.085,.07,.05)),.06)
    d=su(d,L(Q[0]-ME[0],Q[1]-ME[1],Q[2]-ME[2])-(MR+.0055),.026)
    n=cap(P,(0,.27,.2),(0,.205,.255),.022,.04);n=su(n,ell(P,(0,.182,.275),(.062,.054,.056)),.045);n=su(n,ell(Q,(.05,.166,.25),(.028,.026,.03)),.03);d=su(d,n,.035)
    e=ell(Q,(.262,.21,-.02),(.032,.074,.054),ry=.5,rz=-.12);e=ss(e,ell(Q,(.283,.215,0),(.021,.046,.029),ry=.5),.02);e=su(e,ell(Q,(.264,.148,-.005),(.021,.024,.021)),.022);e=su(e,ell(Q,(.256,.2,.018),(.014,.018,.013)),.014);d=su(d,e,.025)
    f=np.exp(-((x/.11)**2))*SMO(z,.06,.14)
    for yy in(.425,.452):d=d+.0016*f*np.exp(-((y-yy-.008*np.cos(x*22)-.1*x*x)/.008)**2)
    return d
skM,red=lin('#eeab86'),lin('#e0634a')
def mc(v,n):
    x,y,z=v.T;ax=abs(x);c=np.tile(skM,(len(v),1));G=lambda cx,cy,r:np.exp(-((ax-cx)**2+(y-cy)**2)/r**2)*(z>0)
    c=blend(c,.4*SMO(y,.36,.5),lin('#f6c8a6'));c=blend(c,.55*np.exp(-(x**2+(y-.18)**2)/.055**2)*SMO(z,.22,.27),red);c=blend(c,.42*G(.155,.17,.07),red);c=blend(c,.45*SMO(ax,.24,.275),red)
    c=blend(c,.22*np.exp(-((L(ax-ME[0],y-ME[1])-.075)/.02)**2)*(z>.1)*(y<ME[1]+.02),lin('#c9705f'));c=blend(c,.2*SMO(.12-y,0,.06)*SMO(z,.02,.12),lin('#a08a86'));c=blend(c,.4*SMO(ax,.2,.235)*(y>.1)*(y<.38)*(z<.02),lin('#8a8488'));return c
uvs=lambda v:np.stack([v[:,0]*8+v[:,2]*3,v[:,1]*8],1)
hv,hn=build('m_head',m_head,(-.34,-.1,-.29),(.34,.57,.37),.0044,mc,uv=uvs,ao=(.012,.03,.06,.1),aos=.75)
heightmap(m_head,'m_face',np.linspace(-.2,.2,101),np.linspace(-.02,.42,111),0,.42)
i=np.where((abs(hv[:,0])>.13)&(hv[:,1]>.1)&(hv[:,1]<.35)&(hv[:,2]<-.035)|(hv[:,2]<-.12)&(hv[:,1]>.02)&(hv[:,1]<.32))[0];i=rng.choice(i,4200);r,nn=hv[i],hn[i]
def dh(p,n,s):
    o=n*(.75-.6*s)+np.array([0,-.35-.5*s,-.4]);return o+.5*np.stack([noise(p.T+q,1.1) for q in(0,3,7)],1)
p=clump(grow(m_head,r,nn,dh,rng.uniform(.05,.095,len(r)),k=9),14,.6,len(r));strands('m_hair',p,rng.uniform(.0011,.0019,len(r)),hcol('#c9c4c6',len(r),.1),sides=3)
i=rng.choice(np.where((hv[:,1]>.51)&(abs(hv[:,0])<.05))[0],7);strands('m_top',grow(m_head,hv[i],hn[i],lambda p,n,s:n+np.array([.35,0,-.3])*s*3+rng.normal(0,.12,n.shape),rng.uniform(.1,.15,7),k=11),np.full(7,.0016),hcol('#c9c4c6',7,.05),sides=5)
for s,nm in((-1,'m_browL'),(1,'m_browR')):
    n=1100;u=rng.uniform(0,1,n);R=drop(m_head,s*(.024+u*.135),.378+.02*np.sin(u*2.8)+rng.normal(0,1,n)*(.0095-.004*u),.36);N=nap(m_head,R)
    p=grow(m_head,R,N,lambda p,n,q:n*(.55-.45*q)+np.array([s*.95,.45-.75*q,0])+.16*np.stack([noise(p.T+w,1.6) for w in(1,4,9)],1),rng.uniform(.03,.052,n),k=8,lift=.009);p=clump(p,12,.45,n);p-=np.array([s*.09,.38,.2]);strands(nm,p,rng.uniform(.0010,.0017,n),hcol('#a39da1',n,.12),sides=3)
for s,nm in((-1,'m_mouL'),(1,'m_mouR')):
    n=3000;u=rng.beta(1.05,1.7,n);R=drop(m_head,s*(.002+u*.088),.132-.014*u+rng.normal(0,.0105,n)*(1-.35*u),.4);N=nap(m_head,R)
    def dm(p,n,q):
        dx=abs(p[:,0]);o=n*(.8-1.1*q)+np.stack([np.full(len(p),s*1.),-.7+2.4*SMO(dx,.07,.19),np.zeros(len(p))],1);tg=.09+1.25*np.maximum(dx-.1,0)**1.25;o[:,1]+=(tg-p[:,1])*9*q;return o+.13*np.stack([noise(p.T+w,1.3) for w in(2,5,8)],1)
    p=grow(m_head,R,N,dm,rng.uniform(.075,.14,n)*(1.12-.35*u),k=10,lift=.024);p=clump(p,16,.5,n);p-=np.array([0,.115,.26]);strands(nm,p,rng.uniform(.0012,.0021,n),hcol('#b5afb2',n,.13),sides=3)
# =================== LEO
LE=(.08,.338,.098);LR=.074
def l_skull(P):
    Q=sx(P);d=ell(P,(0,.4,-.01),(.2,.187,.197));d=su(d,ell(P,(0,.255,.012),(.186,.175,.176)),.13);d=su(d,ell(Q,(.1,.205,.085),(.085,.08,.085)),.09);d=su(d,ell(P,(0,.095,.105),(.066,.045,.058)),.1);return su(d,cap(P,(0,-.1,-.02),(0,.12,-.01),.074),.06)
def l_head(P):
    Q=sx(P);x,y,z=P;d=l_skull(P)
    d=su(d,cap(Q,(.03,.428,.165),(.125,.425,.125),.016,.011),.05)
    d=ss(d,ell(Q,(LE[0],LE[1]-.004,.2),(.076,.064,.046)),.055)
    d=su(d,L(Q[0]-LE[0],Q[1]-LE[1],Q[2]-LE[2])-(LR+.005),.024)
    n=cap(P,(0,.33,.165),(0,.268,.215),.014,.024);n=su(n,ell(P,(0,.252,.232),(.036,.032,.036)),.028);n=su(n,ell(Q,(.028,.242,.212),(.017,.016,.019)),.018);d=su(d,n,.03)
    e=ell(Q,(.22,.27,-.02),(.022,.074,.054),ry=.7,rz=-.2);e=ss(e,ell(Q,(.234,.276,.004),(.019,.05,.031),ry=.7,rz=-.2),.017);e=su(e,ell(Q,(.208,.208,0),(.016,.02,.017)),.02);e=su(e,ell(Q,(.214,.262,.016),(.011,.016,.011)),.012);return su(d,e,.022)
skL=lin('#f3b693');fk=[(rng.normal(.1,.035)*rng.choice([-1,1]),rng.normal(.25,.016),rng.uniform(.002,.0036)) for _ in range(30)]
def lc(v,n):
    x,y,z=v.T;ax=abs(x);c=np.tile(skL,(len(v),1));G=lambda cx,cy,r:np.exp(-((ax-cx)**2+(y-cy)**2)/r**2)*(z>0)
    c=blend(c,.4*SMO(y,.4,.5),lin('#fbd3b4'));c=blend(c,.42*np.exp(-(x**2+(y-.25)**2)/.036**2)*SMO(z,.19,.23),red);c=blend(c,.4*G(.125,.225,.055),lin('#ea7258'));c=blend(c,.42*SMO(ax,.2,.225)*(y>.16),red)
    c=blend(c,.2*np.exp(-((L(ax-LE[0],y-LE[1])-.068)/.018)**2)*(z>.08)*(y<LE[1]+.02),lin('#cf7a63'))
    for a,b,r in fk:c=blend(c,.4*(1-SMO(L(x-a,y-b),r*.5,r))*(z>.05),lin('#c47848'))
    return blend(c,.85*SMO(ax,.175,.2)*(y>.3)*(z<.03)*(ax<.212)+.95*SMO(y,.515,.545)+.95*(z<-.06)*SMO(y,.13,.2)*(ax<.212),lin('#a4431a'))
hv,hn=build('l_head',l_head,(-.29,-.12,-.26),(.29,.63,.32),.0043,lc,uv=uvs,ao=(.012,.03,.06,.1),aos=.75)
heightmap(l_head,'l_face',np.linspace(-.18,.18,101),np.linspace(.05,.46,103),0,.36)
x,y,z=hv.T;ax=abs(x);hl=.497+.016*np.cos(x*20)
side=(ax>.155)&(y>.3)&(y<.5)&(z<.04)&(ax<.212);back=(z<-.07)&(y>.12)&(y<.5);top=y>hl
def field(k):
    def f(p,n,s):
        X,Y,Z=p.T;w=np.stack([noise(p.T+q,.6) for q in(0,3,7)],1)
        if k=='s':o=np.stack([np.sign(X)*.1,-.35+0*X,-1+0*X],1)+n*.25
        elif k=='b':o=np.stack([X*.6,-1+0*X,-.1+0*X],1)+n*.15
        else:
            fr=SMO(Z,-.02,.12)[:,None];up=np.stack([.35+0*X,1.15-1.9*s+0*X,.38-1.6*s+0*X],1);o=up*fr+np.stack([.3+X*.8,.2-.55*s+0*X,-1+0*X],1)*(1-fr)+n*.35*(1-s)
        return o+w*.2
    return f
for nm,mk,n,l0,l1,lf in(('l_side',side,2400,.05,.08,.012),('l_back',back,3200,.07,.115,.013),('l_topf',top&(z>.03),3800,.15,.235,.05),('l_topb',top&(z<=.03),2800,.1,.17,.028)):
    i=rng.choice(np.where(mk)[0],n);r=hv[i];k={'l_side':'s','l_back':'b'}.get(nm,'t');p=grow(l_skull,r,hn[i],field(k),rng.uniform(l0,l1,n),k=11,lift=lf);p=clump(p,20 if k=='t' else 12,.7 if k=='t' else .45,n)
    if k=='t':p[:,:,1]+=.055*np.sin(np.linspace(0,np.pi*.75,11))[None]*SMO(r[:,2],0,.12)[:,None]
    g=noise(r.T,3.)[:,None]*.1;strands(nm,p,rng.uniform(.0014,.0025,n),np.clip(hcol('#d0602a',n,.09)*(1+g),0,1),sides=3)
for s,nm in((-1,'l_browL'),(1,'l_browR')):
    n=800;u=rng.uniform(0,1,n);R=drop(l_head,s*(.024+u*.105),.428+.015*np.sin(u*2.7)+rng.normal(0,1,n)*(.0062-.0032*u),.3);N=nap(l_head,R);p=grow(l_head,R,N,lambda p,n,q:n*(.4-.35*q)+np.array([s*1.,.3-.55*q,0]),rng.uniform(.022,.036,n),k=7,lift=.006);p=clump(p,12,.4,n);p-=np.array([s*.08,.43,.165]);strands(nm,p,rng.uniform(.0009,.0015,n),hcol('#b9521f',n,.08),sides=3)

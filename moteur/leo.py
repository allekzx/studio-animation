from sculpt import *
EYE=(.08,.318,.158)
def skull(P):
    Q=sx(P);x,y,z=P
    d=ell(P,(0,.4,-.01),(.195,.185,.195));d=su(d,ell(P,(0,.22,.015),(.172,.2,.17)),.12)
    d=su(d,ell(P,(0,.045,.105),(.075,.05,.062)),.09);d=su(d,cap(Q,(.05,.05,.1),(.145,.16,-.01),.035,.03),.07)
    d=su(d,cap(P,(0,-.1,-.02),(0,.1,-.01),.078),.05)
    return d
def head(P):
    Q=sx(P);x,y,z=P;d=skull(P)
    d=su(d,ell(Q,(.105,.225,.125),(.05,.042,.045)),.05)
    d=su(d,cap(Q,(.025,.392,.17),(.125,.392,.13),.022,.016),.045)
    d=ss(d,ell(Q,(EYE[0],EYE[1],EYE[2]+.035),(.066,.058,.055)),.04)
    d=su(d,ell(Q,(.08,.257,.175),(.04,.008,.01),rz=-.1),.03)
    d=ss(d,cap(Q,(.052,.21,.212),(.09,.15,.182),.003),.045)
    d=ss(d,ell(P,(0,.082,.19),(.045,.008,.02)),.025)
    n=cap(P,(0,.33,.175),(0,.245,.235),.017,.025);n=su(n,ell(P,(0,.232,.245),(.033,.03,.036)),.025);n=su(n,ell(Q,(.026,.222,.224),(.018,.017,.021)),.014);n=ss(n,ell(Q,(.013,.2,.245),(.008,.008,.011)),.008)
    d=su(d,n,.024);d=ss(d,cap(P,(0,.195,.215),(0,.165,.2),.004),.012)
    e=ell(Q,(.225,.25,-.02),(.022,.085,.06),ry=.75,rz=-.2);e=ss(e,ell(Q,(.238,.258,.006),(.02,.058,.034),ry=.75,rz=-.2),.016);e=su(e,ell(Q,(.212,.18,-.0),(.017,.022,.018)),.02);e=su(e,cap(Q,(.222,.235,-.005),(.232,.285,.0),.008),.012)
    d=su(d,e,.02)
    d=su(d,ell(P,(0,-.035,.07),(.016,.022,.02)),.03)
    return d-.0008*noise(P,2.4)
sk,red,pal=lin('#eeb08c'),lin('#dc6248'),lin('#f6cba9')
fk=[(rng.normal(.085,.038)*rng.choice([-1,1]),rng.normal(.232,.02),rng.uniform(.0022,.0042)) for _ in range(46)]
def hc(v,n):
    x,y,z=v.T;ax=abs(x);c=np.tile(sk,(len(v),1))
    def m(w,k):
        nonlocal c;w=np.clip(w,0,1)[:,None];c=c*(1-w)+k*w
    G=lambda cx,cy,r:np.exp(-((ax-cx)**2+(y-cy)**2)/r**2)*(z>0)
    m(.5*SMO(y,.36,.46),pal);m(.5*np.exp(-(x**2+(y-.23)**2)/.032**2)*SMO(z,.2,.24),red);m(.4*G(.11,.215,.05),red);m(.5*SMO(ax,.2,.23)*(y>.13),red);m(.1*G(.08,.258,.028),lin('#a05a66'))
    for a,b,r in fk:m(.6*(1-SMO(L(x-a,y-b),r*.6,r))*(z>.05),lin('#b8693f'))
    m(.85*SMO(ax,.17,.2)*(y>.28)*(z<.04)*(ax<.215)+.95*SMO(y,.5,.53)+.95*(z<-.06)*SMO(y,.13,.2)*(ax<.215),lin('#a4431a'))
    return c*(1+.03*noise(v.T,5.))[:,None]
hv,hn=build('l_head',head,(-.29,-.12,-.26),(.29,.62,.32),.0046,hc,uv=lambda v:np.stack([v[:,0]*8+v[:,2]*3,v[:,1]*8],1),ao=(.01,.025,.05,.09))
heightmap(head,'l_face',np.linspace(-.13,.13,41),np.linspace(.02,.22,31),0,.35)
x,y,z=hv.T;ax=abs(x)
def hair(P): # volume que les mèches épousent
    d=skull(P)-.012;q=poly(P,[(-.09,.55,.1),(0,.6,.11),(.1,.6,.06)],[.06,.085,.07],.08);q=su(q,ell(P,(0,.56,-.06),(.17,.075,.15)),.08);return su(d,q,.06)
hl=.485+.02*np.cos(x*22)
side=(ax>.15)&(y>.27)&(y<.5)&(z<.045)&(ax<.215);back=(z<-.07)&(y>.12)&(y<.5);top=(y>hl)
def field(k):
    def f(p,n,s):
        X,Y,Z=p.T;w=np.stack([noise(p.T+q,.75) for q in(0,3,7)],1)
        if k=='s':o=np.stack([np.sign(X)*.1,-.35+0*X,-1+0*X],1)+n*.25
        elif k=='b':o=np.stack([X*.6,-1+0*X,-.1+0*X],1)+n*.15
        else:
            fr=SMO(Z,-.02,.12)[:,None];up=np.stack([.35+0*X,1.15-1.9*s+0*X,.38-1.6*s+0*X],1);o=up*fr+np.stack([.3+X*.8,.2-.55*s+0*X,-1+0*X],1)*(1-fr)+n*.35*(1-s)
        return o+w*.24
    return f
for nm,mk,n,l0,l1,lf in(('l_side',side,1500,.05,.085,.013),('l_back',back,2200,.07,.12,.013),('l_topf',top&(z>.03),2300,.15,.235,.05),('l_topb',top&(z<=.03),1700,.1,.17,.028)):
    i=rng.choice(np.where(mk)[0],n);k={'l_side':'s','l_back':'b'}.get(nm,'t')
    if k=='t': # regroupe en mèches
        r=hv[i].copy()
    else:r=hv[i]
    p=grow(skull,r,hn[i],field(k),rng.uniform(l0,l1,n),k=13,lift=lf if k!='t' else lf*1.);
    if k=='t':
        g=rng.choice(n,n//16,replace=False);D=((r[:,None]-r[g][None])**2).sum(2);j=g[D.argmin(1)];s=np.linspace(0,1,13)[None,:,None];p=p+(p[j]-p)*(.72*s**1.2);
        p[:,:,1]+=.055*np.sin(np.linspace(0,np.pi*.75,13))[None]*SMO(r[:,2],0,.12)[:,None]
    c=hcol('#c4541c',n,.2);hi=rng.random(n)<.2;c[hi]=hcol('#ea8436',hi.sum(),.12);strands(nm,p,rng.uniform(.0021,.0036,n),c,sides=4)
for s,nm in((-1,'l_browL'),(1,'l_browR')):
    n=300;u=rng.uniform(0,1,n);rx=s*(.022+u*.115);ry=.4+.014*np.sin(u*2.4)+rng.normal(0,.0045,n);zz=np.full(n,.3)
    for _ in range(80):zz-=np.clip(head([rx,ry,zz]),-.02,.02)*.8
    p=grow(head,np.stack([rx,ry,zz],1),np.tile([0,.2,.98],(n,1)),lambda p,n,q:n*(.6-.5*q)+np.array([s*1.,.25-.5*q,0]),rng.uniform(.025,.04,n),k=6,lift=.005);p-=np.array([s*.08,.402,.165]);strands(nm,p,rng.uniform(.0013,.0021,n),hcol('#b04a18',n),sides=4)
# ===== corps (repère monde)
def sweater(P):
    x,y,z=P;Q=sx(P);th=np.arctan2(x,z);r=L(x,z/.78);pr=np.interp(y,[.62,.68,.72,.76,.85,.98,1.1,1.18,1.24,1.3],[.178,.182,.186,.205,.205,.2,.215,.205,.14,.085])
    d=(r-pr)*.72;d=np.maximum(d,np.maximum(.665-y,y-1.29));d=su(d,ell(Q,(.185,1.125,0),(.075,.08,.075)),.07)
    d=d-.007*np.sin(y*62+np.sin(th*2+1)*2.6)*np.exp(-((y-.8)/.055)**2)-.005*np.sin((Q[0]*.7+y)*55)*np.exp(-((Q[0]-.17)**2+(y-1.03)**2)/.05**2)
    d=d+.0014*np.cos(th*56)*(1-SMO(y,.725,.735))
    return d-.0012*noise(P,2.)
yl,tl=lin('#d9930f'),lin('#1d6f70')
def swc(v,n):
    y=v[:,1];b=((abs(y-.925)<.021)|(abs(y-.99)<.021))[:,None];w=(abs(y-.9575)<.0085)[:,None];return np.where(b,tl,np.where(w,lin('#f1e6cf'),yl))*(1+.07*noise(v.T,1.1))[:,None]
uvb=lambda v:np.stack([abs(np.arctan2(v[:,0],v[:,2]))/np.pi*22,v[:,1]*31],1)
build('l_sweat',sweater,(-.31,.64,-.24),(.31,1.33,.24),.0055,swc,uv=uvb,ao=(.012,.035,.08))
def coll(P):
    x,y,z=P;th=np.arctan2(x,z);r=np.hypot(x,z+.0);d=np.maximum(abs(r-.098-.006*np.sin(y*60))-.012,abs(y-1.305)-.036)*.8;return d-.011+.0022*np.cos(th*34)
build('l_coll',coll,(-.15,1.24,-.15),(.15,1.38,.15),.0045,lambda v,n:np.tile(yl,(len(v),1)),uv=uvb,ao=(.01,.03))
def jeans(P):
    Q=sx(P);x,y,z=Q;d=ell(P,(0,.68,0),(.182,.11,.145));lg=[]
    c=.105;th=np.arctan2(z,x-c);r=np.hypot(x-c,z);pr=np.interp(y,[.06,.1,.3,.45,.66],[.086,.08,.078,.084,.098]);d2=np.maximum(r-pr,np.maximum(.075-y,y-.7))*.85
    d2=d2-.006*np.sin(y*95+np.sin(th*2)*1.6)*np.exp(-((y-.12)/.05)**2)-.005*np.sin(y*70+th*1.5)*np.exp(-((y-.39)/.045)**2)
    d=su(d,d2,.05);d=d+.003*np.exp(-((abs(th-.15))/.035)**2)*(y<.62)
    return d-.001*noise(P,2)
def jc(v,n):
    y=v[:,1];w=np.exp(-((y-.4)/.1)**2)*SMO(n[:,2],.2,.9)*.5+.25*SMO(noise(v.T,1.3),.3,2);c=lin('#27437a')*(1-w[:,None])+lin('#6f8fc0')*w[:,None];return np.where((y<.098)[:,None],lin('#6d88b5'),c)
build('l_jean',jeans,(-.22,.06,-.18),(.22,.8,.18),.0055,jc,uv=lambda v:np.stack([v[:,0]*44+v[:,1]*44,v[:,1]*44-v[:,0]*44],1),ao=(.012,.035,.08))
def shoe(P):
    Q=sx(P);x,y,z=Q;c=.105
    d=su(ell(Q,(c,.065,-.035),(.068,.062,.07)),ell(Q,(c,.05,.105),(.075,.05,.09)),.07);d=su(d,cap(Q,(c,.1,-.03),(c,.13,-.035),.06),.04);d=np.maximum(d,.03-y)
    e=np.maximum(np.minimum(L((x-c)/.082,(z+.035)/.085)*.08-.08,np.minimum(L((x-c)/.09,(z-.1)/.105)*.09-.09,np.maximum(abs(x-c)-.076,abs(z-.03)-.09))),abs(y-.018)-.016)-.003
    for k in range(4):d=np.minimum(d,cap(Q,(c-.035,.112-k*.012,.03+k*.022),(c+.035,.112-k*.012,.03+k*.022),.007))
    return np.minimum(d,e)
def shc(v,n):
    ax=abs(v[:,0]);c=np.where((v[:,1]<.036)[:,None],lin('#efe9dc'),lin('#b5322b'));z=v[:,2]
    lace=np.zeros(len(v),bool)
    for k in range(4):lace|=(L(v[:,1]-(.112-k*.012),z-(.03+k*.022))<.0085)&(abs(ax-.105)<.043)
    return np.where((lace|((z>.155)&(v[:,1]>=.036)&(v[:,1]<.062)))[:,None],lin('#f4efe4'),c)
build('l_shoe',shoe,(-.22,-.004,-.14),(.22,.2,.23),.0045,shc,uv=lambda v:v[:,[0,2]]*30,ao=(.01,.03))
# ===== main (poignet en 0, doigts vers -y, pouce côté +x, paume +z)
def hand(P):
    d=ell(P,(0,-.045,0),(.04,.05,.022));d=su(d,cap(P,(0,.03,0),(0,-.01,0),.025),.03)
    for i,(x,l) in enumerate(((-.031,.036),(-.0105,.047),(.0105,.05),(.031,.043))):
        a=(x,-.083,0);b=(x*1.25,-.083-l*.55,.006);c=(x*1.3,-.083-l,.019);d=su(d,poly(P,[a,b,c],[.0118,.0112,.0098],.006),.011)
    th=poly(P,[(.03,-.025,.006),(.056,-.052,.016),(.062,-.085,.024)],[.015,.0128,.011],.008);d=su(d,th,.016)
    return ss(d,cap(P,(-.03,-.055,.024),(.025,-.06,.024),.002),.01)
def hac(v,n):
    c=np.tile(lin('#eba888'),(len(v),1));w=SMO(-v[:,1],.1,.135)*.35;c=c*(1-w[:,None])+lin('#dc6a50')*w[:,None];return c
build('hand',hand,(-.065,-.16,-.04),(.09,.05,.05),.0027,hac,uv=lambda v:v[:,:2]*8,ao=(.006,.015,.03))

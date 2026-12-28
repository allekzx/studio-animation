from sculpt import *
# corps y 0.. ; tête séparée (pivot 0,.4,.2)
W,OR=lin('#f4f1e8'),lin('#ee7d14')
def body(P):
    x,y,z=P;Q=sx(P)
    d=ell(P,(0,.32,.02),(.185,.17,.25));d=su(d,ell(P,(0,.35,.13),(.14,.15,.13)),.08);d=su(d,ell(P,(0,.4,-.22),(.1,.075,.16),rx=.45),.1);d=su(d,cap(P,(0,.38,.17),(0,.47,.215),.09,.062),.09)
    d=su(d,cap(Q,(.085,.24,.02),(.085,.16,.015),.05,.022),.05)
    return d-.004*noise(P,1.6)
def bodyc(v,n):
    w=SMO(-n[:,1],.1,.9)*.35;return W*(1-w[:,None])+lin('#c9bfae')*w[:,None]
def feet(P):
    Q=sx(P);d=cap(Q,(.085,.19,.012),(.085,.03,.005),.0125,.0135);d=su(d,ell(Q,(.085,.105,.008),(.018,.016,.018)),.012)
    for a in(-.42,0,.42):
        e=(.085+np.sin(a)*.115,.011,.005+np.cos(a)*.115);d=su(d,cap(Q,(.085,.02,.005),e,.0115,.009),.014)
    ang=np.arctan2(Q[0]-.085,Q[2]-.005);r=np.hypot(Q[0]-.085,Q[2]-.005);web=np.maximum(np.maximum(r-(.1-.016*np.cos(ang*7.5)),abs(ang)*r-.42*r),abs(P[1]-.009)-.004)*.8;d=su(d,web,.008);return su(d,cap(Q,(.085,.02,.0),(.085,.01,-.035),.009,.006),.01)
def leaf(n,pos,d,up,ln,wd,curv,cols):
    """plumes : feuille courbe 6x3"""
    V=[];N=[];C=[];T=[];k=0;ps=np.linspace(0,1,7)
    for i in range(n):
        D=d[i]/np.linalg.norm(d[i]);U=up[i]-D*(up[i]@D);U/=np.linalg.norm(U);S=np.cross(D,U)
        for a in ps:
            w=wd[i]*np.sqrt(max(0,1-(2*max(a,.5)-1)**2.6))*(.55+.45*min(1,a*3))
            c=pos[i]+D*ln[i]*a-U*curv[i]*a*a
            for q in(-1,-.5,0,.5,1):V.append(c+S*w*q-U*.12*w*q*q+U*(.0022 if q==0 else 0));N.append(U+S*q*.4+D*.25*a);C.append(cols[i]*(1.0-.3*(1-a)-(.1 if abs(q)==.5 else 0)+(.0 if q else -.06)))
        for a in range(6):
            for b in range(4):q=k+a*5+b;T+=[[q,q+1,q+5],[q+1,q+6,q+5]]
        k+=35
    N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True);return np.array(V),N,np.array(C),np.array(T)
def proj(f,p,off=.004):
    p=p.copy()
    for _ in range(40):
        q=f(p.T);g=np.stack([f((p+np.eye(3)[j]*.004).T)-q for j in range(3)],1);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9;p-=g*np.clip(q,-.03,.03)[:,None]
    return p+g*off,g
def merged(name,parts):
    V,N,C,U,T=[],[],[],[],[];o=0
    for v,n,c,t in parts:V.append(v);N.append(n);C.append(c);U.append(v[:,[2,1]]*20);T.append(t+o);o+=len(v)
    save(name,np.concatenate(V),np.concatenate(N),np.concatenate(C),np.concatenate(U),np.concatenate(T))
def read(nm):
    b=open(f'mesh/{nm}.bin','rb').read();n,m=struct.unpack('<II',b[:8]);a=np.frombuffer(b,'<f4',n*11,8);v=a[:n*3].reshape(-1,3);nn=a[n*3:n*6].reshape(-1,3);c=a[n*6:n*9].reshape(-1,3);t=np.frombuffer(b,'<u4',m,8+n*44).reshape(-1,3);return v,nn,c,t
def make(sfx,rb,nf,down):
    build('_b',body,(-.24,.1,-.42),(.24,.56,.32),rb,bodyc,ao=(.02,.05));build('_f',feet,(-.17,-.004,-.05),(.17,.22,.14),rb*.62,lambda v,n:OR*(1+.12*noise(v.T,2.5))[:,None],ao=(.01,.03))
    P=[read('_b'),read('_f')]
    # plumes couchées sur le corps, d'avant en arrière
    n=nf;u=rng.uniform(-1,1,n);a=rng.uniform(-.5*np.pi,1.5*np.pi,n);z=.2-.56*rng.random(n);p=np.stack([np.cos(a)*.2,.34+np.sin(a)*.2,z],1);p,g=proj(body,p,.003);o=np.argsort(-p[:,2]);p,g=p[o],g[o]
    d=np.tile([0,.12,-1.],(n,1))+rng.normal(0,.1,(n,3))+g*.03;s=SMO(-p[:,2],-.2,.25)
    P.append(leaf(n,p,d,g,.05+.05*s,.018+.012*s,np.full(n,.004),W*(rng.uniform(.95,1.04,(n,1)))))
    n=9;p=np.stack([np.linspace(-.05,.05,n),np.full(n,.42),np.full(n,-.3)],1);d=np.stack([np.linspace(-.45,.45,n),np.full(n,.55),np.full(n,-1.)],1);P.append(leaf(n,p,d,np.tile([0,1,.4],(n,1)),np.full(n,.13),np.full(n,.024),np.full(n,-.02),np.tile(W*.97,(n,1))))
    merged('g_body'+sfx,P)
    # aile gauche/droite (pivot épaule), repère : x dehors
    for s,nm in((-1,'L'),(1,'R')):
        def wing(P):return ell(P,(s*.012,-.01,-.07),(.03,.095,.17),rx=.1)-.002*noise(P,2)
        build('_w',wing,(-.06,-.14,-.27),(.06,.12,.13),rb,bodyc,ao=(.02,));Q=[read('_w')]
        for ln,wd,cnt,z0,z1,y0,y1 in((.2,.021,9,-.1,-.17,-.075,.06),(.13,.021,10,-.02,-.07,-.085,.075),(.085,.019,10,.045,.0,-.08,.07),(.06,.016,8,.085,.06,-.055,.05)):
            t=np.linspace(0,1,cnt);p=np.stack([np.full(cnt,s*.05),y0+(y1-y0)*t,z0+(z1-z0)*t],1);
            for _ in range(20):p[:,0]-=s*np.clip(wing(p.T),-.02,.02)
            p[:,0]+=s*.004;d=np.stack([np.full(cnt,-s*.05),.12-.28*(1-t)+.1,np.full(cnt,-1.)],1);Q.append(leaf(cnt,p,d,np.tile([s*1.,.15,0],(cnt,1)),np.full(cnt,ln)*rng.uniform(.94,1.06,cnt),np.full(cnt,wd),np.full(cnt,.012),np.tile(W,(cnt,1))*rng.uniform(.88,1.02,(cnt,1))))
        merged(f'g_wing{nm}{sfx}',Q)
    # cou + tête
    def neck(P):
        x,y,z=P;Q=sx(P);d=poly(P,[(0,-.09,-.04),(0,.02,.03),(0,.14,.055),(0,.26,.035),(0,.36,.03)],[.1,.068,.052,.045,.05],.05);h=ell(P,(0,.405,.055),(.066,.066,.088));h=su(h,ell(Q,(.038,.385,.09),(.034,.032,.036)),.03);h=ss(h,ell(Q,(.072,.42,.085),(.018,.02,.02)),.014);d=su(d,h,.045)
        th=np.arctan2(x,z);return d+.0022*np.sin(th*11+y*38)*SMO(y,-.02,.05)*(1-SMO(y,.27,.33))-.0014*noise(P,3)
    def nc(v,n):return bodyc(v,n*np.array([1,.5,1]))
    nv,nn=build('_n',neck,(-.13,-.2,-.16),(.13,.5,.17),rb*.8,nc,ao=(.012,.03))
    def beak(P):
        Q=sx(P);d=su(ell(P,(0,.4,.145),(.036,.026,.06)),ell(P,(0,.387,.2),(.031,.0125,.034)),.03);d=su(d,ell(P,(0,.432,.125),(.026,.025,.03)),.022);d=np.maximum(d,.378-P[1]);return ss(d,cap(Q,(.019,.405,.168),(.017,.4,.184),.003),.006)
    def bc(v,n):
        w=SMO(v[:,2],.212,.226)[:,None];return (OR*(1-w)+lin('#f6c98a')*w)*(1+.1*noise(v.T,3.))[:,None]
    build('_k',beak,(-.05,.365,.07),(.05,.47,.245),rb*.5,bc,ao=(.008,.02))
    Q=[read('_n'),read('_k')]
    for q in(-1,1):
        for c,r,k in(((.0605,.42,.087),.0215,lin('#e88a2a')),((.0665,.4205,.0885),.0185,np.array([.006,.005,.008])),((.0815,.4275,.0965),.0045,np.array([2.2,2.2,2.2]))):
            build('_e%d%d'%(q+1,len(Q)),lambda P,c=c,r=r:ell(P,(q*c[0],c[1],c[2]),(r*.95,r,r)),(q*c[0]-r-.004,c[1]-r-.004,c[2]-r-.004),(q*c[0]+r+.004,c[1]+r+.004,c[2]+r+.004),r*.22,lambda v,n,k=k:np.tile(k,(len(v),1)),ao=(),aos=0);Q.append(read('_e%d%d'%(q+1,len(Q))))
    if down:
        i=rng.choice(np.where(nv[:,1]>-.12)[0],down);r,g=nv[i],nn[i];k=(~((r[:,2]>.105)&(r[:,1]>.36)))&(L(abs(r[:,0])-.066,r[:,1]-.42,r[:,2]-.085)>.026);r,g=r[k],g[k]
        p=grow(neck,r,g,lambda p,n,s:n*(.22-.2*s)+np.array([0,-1,-.35])+.3*np.stack([noise(p.T+w,2.) for w in(1,4,9)],1),rng.uniform(.01,.019,len(r)),k=4,lift=.0025);strands('_d',p,rng.uniform(.0011,.002,len(r)),np.clip(W*rng.uniform(.95,1.12,(len(r),1)),0,1),sides=3,root=.9);Q.append(read('_d'))
    merged('g_head'+sfx,Q)
    def jaw(P):d=su(ell(P,(0,0,.03),(.029,.011,.055)),ell(P,(0,-.002,.075),(.025,.008,.026)),.02);return np.maximum(d,P[1]-.004)
    build('g_jaw'+sfx,jaw,(-.04,-.02,-.04),(.04,.012,.11),rb*.5,lambda v,n:np.where((n[:,1]>.7)[:,None],lin('#d9566a'),OR*.92),ao=(.01,))
if __name__=='__main__':
  make('',.006,900,4200);make('_lo',.0125,150,0)
  os.system('rm mesh/_*.bin; du -sh mesh')

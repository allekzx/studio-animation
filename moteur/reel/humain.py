# Humain réaliste (corps, réglages et squelette MakeHuman, CC0) : formes, expression, pose, puis maillages prêts pour Blender
import numpy as np,json,os
D='/home/claude/humains/makehuman/makehuman/data/'
def obj(f):
    v,t,F,g=[],[],{}, ''
    for l in open(f):
        a=l.split()
        if not a:continue
        if a[0]=='v':v.append([float(x) for x in a[1:4]])
        elif a[0]=='vt':t.append([float(x) for x in a[1:3]])
        elif a[0]=='g':g=a[1]
        elif a[0]=='f':F.setdefault(g,[]).append([tuple(int(x or 0)-1 for x in (p.split('/')+['0'])[:2]) for p in a[1:]])
    return np.array(v),np.array(t),F
V0,UV,FA=obj(D+'3dobjs/base.obj');_c={}
def cible(n):
    if n not in _c:
        q=[l.split() for l in open(D+'targets/'+n+'.target') if l[0]!='#' and l.strip()];_c[n]=(np.array([int(a[0]) for a in q],int),np.array([[float(x) for x in a[1:4]] for a in q],float).reshape(-1,3))
    return _c[n]
SK=json.load(open(D+'rigs/default.mhskel'));WG=json.load(open(D+'rigs/default_weights.mhw'))['weights']
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);a=np.radians(a);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
class Humain:
    def __init__(s,base,traits,expr={}):
        v=V0.copy()
        for n,k in list(base.items())+list(traits.items())+[('expression/units/caucasian/'+a,b) for a,b in expr.items()]:
            for m in ([n.replace('@',c) for c in 'lr'] if '@' in n else [n.replace('%',c) for c in('left','right')] if '%' in n else [n]):i,d=cible(m);v[i]+=d*k
        s.v0=v;s.J={k:v[i].mean(0) for k,i in SK['joints'].items()}
    def os(s,b):B=SK['bones'][b];return s.J[B['head']],s.J[B['tail']]
    def pose(s,P={}):   # P : {os: [(axe monde, degrés), ...]} ; l'enfant suit son parent
        M={}
        def m(b):
            if b in M:return M[b]
            B=SK['bones'][b];p=m(B['parent']) if B['parent'] else np.eye(4);R=np.eye(3)
            
            q=P.get(b,[])
            if isinstance(q,np.ndarray):R=q
            else:
                for ax,a in q:R=rot(ax,a)@R
            if 1:pass
            h=s.J[B['head']];L=np.eye(4);L[:3,:3]=R;L[:3,3]=h-R@h;M[b]=p@L;return M[b]
        A=np.zeros((len(V0),4,4));W=np.zeros(len(V0))
        for b,w in WG.items():
            i=np.array([a[0] for a in w],int);k=np.array([a[1] for a in w])
            if len(i):A[i]+=k[:,None,None]*m(b);W[i]+=k
        z=W<1e-6;A[z]=m('head');W[z]=1;A/=W[:,None,None];s.v=np.einsum('nij,nj->ni',A[:,:3,:3],s.v0)+A[:,:3,3];s.M=M;s.m=m;return s
    def point(s,b,bout='head'):p=s.os(b)[0 if bout=='head' else 1];return s.m(b)[:3,:3]@p+s.m(b)[:3,3]
    def saisir(s,P,c,rim,doigts,paume,coude,plis=(35,50,35),pouce=20,ecart=.30,av=.86):
        # pose un bras : rim = point tenu, doigts/paume = directions du monde, coude = direction du coude ; renvoie P complété
        u=lambda a:np.array(a,float)/np.linalg.norm(a);s.pose(P);d=u(doigts);n=np.array(paume,float);n=u(n-d*(n@d));cible_=np.array(rim,float)-d*av-n*ecart
        b=lambda k:s.os(k+'.'+c);S=s.point('upperarm01.'+c);s0=b('upperarm01')[0];e0=b('lowerarm01')[0];w0=b('wrist')[0];l1=np.linalg.norm(e0-s0);l2=np.linalg.norm(w0-e0);D_=cible_-S;L=min(np.linalg.norm(D_),(l1+l2)*.995);D_=u(D_);a=(l1*l1-l2*l2+L*L)/(2*L);hh=np.sqrt(max(l1*l1-a*a,0));co=np.array(coude,float);co=u(co-D_*(co@D_));E=S+D_*a+co*hh;W=S+D_*L
        def rep(x,y):x=u(x);y=np.array(y,float);y=u(y-x*(x@y));return np.stack([x,y,np.cross(x,y)],1)
        pl0=np.cross(e0-s0,w0-e0);pl=np.cross(E-S,W-E);G=s.m(SK['bones']['upperarm01.'+c]['parent'])[:3,:3];R1=rep(E-S,pl)@rep(e0-s0,pl0).T;R2=rep(W-E,pl)@rep(w0-e0,pl0).T;P=dict(P);P['upperarm01.'+c]=G.T@R1;P['lowerarm01.'+c]=R1.T@R2
        f3=b('finger3-1')[0];cote=b('finger2-1')[0]-b('finger5-1')[0];sg=1 if c=='L' else -1;p0=np.cross(cote,f3-w0)*sg
        pc=b('finger1-1')[0]-f3
        if p0@(b('finger3-3')[1]-b('finger3-1')[1])<0:p0=-p0
        R3=rep(d,n)@rep(f3-w0,p0).T
        # la torsion du poignet se répartit sur l'avant-bras
        P['wrist.'+c]=R2.T@R3;ax=np.cross(u(f3-w0),u(p0))
        for f in range(2,6):
            for j,k in enumerate(plis):P[f'finger{f}-{j+1}.'+c]=[(ax,k+(f-3)*3)]
        P[f'finger1-2.'+c]=[(ax,pouce*.6)];P[f'finger1-3.'+c]=[(ax,pouce)];return P
    def yeux(s):   # oeil haute définition ajusté au crâne
        v,t,F=obj(D+'eyes/high-poly/high-poly.obj');L=open(D+'eyes/high-poly/high-poly.mhclo').read().split('verts 0')[1].split('\n');o=[];sc={}
        for l in open(D+'eyes/high-poly/high-poly.mhclo'):
            a=l.split()
            if a and a[0][1:]=='_scale':ax='xyz'.index(a[0][0]);sc[ax]=abs(s.v0[int(a[1])][ax]-s.v0[int(a[2])][ax])/float(a[3])
        S=np.array([sc[0],sc[1],sc[2]])
        for l in L:
            a=l.split()
            if len(a)==9:i=[int(x) for x in a[:3]];w=np.array([float(x) for x in a[3:6]]);o.append((w[:,None]*s.v0[i]).sum(0)+np.array([float(x) for x in a[6:9]])*S)
            elif len(a)==1:o.append(s.v0[int(a[0])])
            elif len(o)>=len(v):break
        return np.array(o)[:len(v)],t,[f for g in F.values() for f in g]
bl=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1)*.1   # dm, Y haut -> m, Z haut
HOMME={'macrodetails/caucasian-male-young':1.,'macrodetails/universal-male-young-averagemuscle-averageweight':1.}
FEMME={'macrodetails/caucasian-female-young':1.,'macrodetails/universal-female-young-averagemuscle-averageweight':1.}

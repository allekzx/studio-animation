from humain import *
from scipy.spatial import cKDTree
def _attrs(H,mas):
    v=H.v0;n=len(v);ex=H.v0[SK['joints']['eye.L____head']].mean(0);lev=np.clip(masque('mouth/mouth-lowerlip-volume-incr','mouth/mouth-upperlip-volume-incr')*1.9-.25,0,1);ce=np.clip(masque('eyes/l-eye-bag-incr','eyes/r-eye-bag-incr')*1.2-.1,0,1);jo=np.clip(masque('cheek/l-cheek-volume-incr','cheek/r-cheek-volume-incr')*1.1-.2,0,1)*.55;ne=np.clip(masque('nose/nose-point-width-incr')*1.3-.1,0,1)
    L=lambda p,r:np.exp(-((v-p)**2).sum(1)/r**2);orl=np.clip(masque('ears/l-ear-scale-incr','ears/r-ear-scale-incr')*1.0,0,1)*.6
    x,y,z=v.T;dy=y-ex[1];bb=np.clip((-.36-dy)/.10,0,1)*np.clip((z-(ex[2]-1.02))/.25,0,1)*np.clip((dy+1.25)/.18,0,1);bb*=1-np.exp(-(((abs(x)-.0)/.42)**2+((dy+.25)/.20)**2));bb*=1-lev
    az=np.arctan2(x,(z-(ex[2]-.85)));hh=np.interp(np.abs(az),[0,.45,.75,.95,1.15,1.35,1.50,1.62,1.9,2.4,3.15],[.060,.061,.050,.034,.008,-.018,-.026,-.006,-.020,-.055,-.068]);cr=np.clip((dy*.1-hh)/.006+.3,0,1)*(1-orl/.6)*(y>ex[1]-.8)
    return dict(crane=cr,levre=lev,cerne=ce*(1. if mas else .6),rouge=np.clip(jo+ne*.45+orl,0,1),barbe=bb*(1 if mas else 0),gras=np.clip(ne+L(ex*[0,1,1]+[0,.55,.0],.5),0,1))
def corps(H,mp,mas,garde=lambda f,H:True,sub=2):
    i=[k for k,g in enumerate(BG) if g=='body' and garde(BF[k],H)];return maille('peau',B3(H.v),[BF[k] for k in i],[BT[k] for k in i],mp,sub,True,_attrs(H,mas))
def yeux(H,iris=(.10,.055,.03),vise=None,r=1.):
    # globe : sclère + iris en relief creux + cornée, orientés vers un point
    out=[]
    for c in 'LR':
        i=sorted({a for k,g in enumerate(BG) if g==f'helper-{c.lower()}-eye' for a in BF[k]});p=B3(H.v[i]);ctr=(p.max(0)+p.min(0))/2;R=float(np.max(p.max(0)-p.min(0)))/2*1.0
        d=Vector(vise)-Vector(ctr) if vise is not None else Vector((0,-1,0));q=d.to_track_quat('Z','Y')
        nl=96;nt=72;th=np.concatenate([np.linspace(0,.62,40),np.linspace(.62,np.pi,nt-39)[1:]]);ph=np.linspace(0,2*np.pi,nl,endpoint=False);ir=.50
        def boule(f):
            V=np.array([[f(t)*np.sin(t)*np.cos(a),f(t)*np.sin(t)*np.sin(a),f(t)*np.cos(t)] for t in th for a in ph]);F=[[a*nl+b,a*nl+(b+1)%nl,(a+1)*nl+(b+1)%nl,(a+1)*nl+b] for a in range(len(th)-1) for b in range(nl)];return V,F
        f1=lambda t:R*(1-.085*(1-(t/ir)**2)) if t<ir else R;f2=lambda t:R*1.012+R*.075*max(0,1-(t/(ir*1.08))**2)
        for k,f in enumerate((f1,f2)):
            V,F=boule(f);V=np.array([list(q@Vector(a)) for a in V])+ctr;o=maille('oeil',V,F,mat=(M_OEIL(iris) if k==0 else M_CORNEE()));
            if k==0:
                T=np.repeat(th,nl)/ir;A=np.tile(ph,len(th));m=o.data;a=m.attributes.new('t','FLOAT','POINT');a.data.foreach_set('value',T.astype(np.float32));a=m.attributes.new('an','FLOAT','POINT');a.data.foreach_set('value',(A/6.2832).astype(np.float32))
            out.append(o)
    return out
_m={}
def M_CORNEE():
    if 'c' not in _m:
        m,t=noeuds('cornee');g=N(t,'BsdfGlossy');g.inputs['Roughness'].default_value=.02;tr=N(t,'BsdfTransparent');f=N(t,'Fresnel');f.inputs['IOR'].default_value=1.40;x=N(t,'MixShader');t.links.new(f.outputs[0],x.inputs[0]);t.links.new(tr.outputs[0],x.inputs[1]);t.links.new(g.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],t.nodes[0].inputs[0]);_m['c']=m
    return _m['c']
def M_OEIL(col):
    if col not in _m:
        m,t=noeuds('iris');p=N(t,'BsdfPrincipled');t.links.new(p.outputs[0],t.nodes[0].inputs[0]);a=N(t,'Attribute',attribute_name='t').outputs['Fac'];an=N(t,'Attribute',attribute_name='an').outputs['Fac']
        cb=N(t,'CombineXYZ');t.links.new(math_(t,'MULTIPLY',an,46.),cb.inputs[0]);t.links.new(math_(t,'MULTIPLY',a,1.6),cb.inputs[1]);n=N(t,'TexNoise');n.inputs['Scale'].default_value=1.5;n.inputs['Detail'].default_value=4;t.links.new(cb.outputs[0],n.inputs['Vector']);fi=mix_(t,tuple(c*.45 for c in col),tuple(min(1,c*2.6) for c in col),n.outputs[0])
        def mr(x,u,v):q=N(t,'MapRange');q.interpolation_type='SMOOTHSTEP';q.inputs['From Min'].default_value=u;q.inputs['From Max'].default_value=v;t.links.new(x,q.inputs['Value']);return q.outputs[0]
        fi=mix_(t,fi,(.012,.008,.007),mr(a,.78,1.0));fi=mix_(t,(.002,.002,.002),fi,mr(a,.40,.45));co=N(t,'TexCoord').outputs['Object'];w=N(t,'TexNoise');w.inputs['Scale'].default_value=260;w.inputs['Detail'].default_value=5;t.links.new(co,w.inputs['Vector']);bl=mix_(t,(.62,.57,.53),(.55,.24,.20),math_(t,'MULTIPLY',mr(w.outputs[0],.56,.72),mr(a,1.3,3.2)));t.links.new(mix_(t,fi,bl,mr(a,.96,1.06)),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.30;p.inputs['Subsurface Weight'].default_value=.15;p.inputs['Subsurface Scale'].default_value=.002;_m[col]=m
    return _m[col]
def surface(H):
    i=[k for k,g in enumerate(BG) if g=='body'];V=B3(H.v);return BVHTree.FromPolygons([Vector(a) for a in V],[BF[k] for k in i])
def cils(H,mat,s=1.,seed=1):
    r=np.random.default_rng(seed);P=[];V=B3(H.v)
    for c in 'lr':
        for k_ in('1','2'):
            i=[k for k,g in enumerate(BG) if g==f'helper-{c}-eyelashes-{k_}'];
            if not i:continue
            cen=V[sorted({a for k,g in enumerate(BG) if g==f'helper-{c}-eye' for a in BF[k]})].mean(0);vs=sorted({a for k in i for a in BF[k]});d=np.linalg.norm(V[vs]-cen,axis=1);md=np.median(d);D_=dict(zip(vs,d))
            for k in i:
                f=sorted(BF[k],key=lambda a:D_[a]);
                if len(f)<4:continue
                a,b,e,g=f[0],f[1],f[2],f[3]
                if np.linalg.norm(V[a]-V[e])>np.linalg.norm(V[a]-V[g]):e,g=g,e
                for _ in range(int(16*s)):
                    u=r.random();p0=V[a]*(1-u)+V[b]*u;p1=V[e]*(1-u)+V[g]*u;d_=(p1-p0)*r.uniform(.45,.85);t=np.linspace(0,1,6)[:,None];P.append(p0+d_*t+np.array([0,0,1])*(.0016 if k_=='1' else -.0008)*t**2+r.normal(0,.0003,3)*t)
    P=np.array(P);return courbes('cils',P,np.full(len(P),.000055),mat)
def sourcils(H,T,mat,n=520,ep=1.,haut=.0215,seed=2):
    r=np.random.default_rng(seed);V=B3(H.v);P=[]
    for c,s in(('l',1),('r',-1)):
        e=V[sorted({a for k,g in enumerate(BG) if g==f'helper-{c}-eye' for a in BF[k]})].mean(0);br=cible(f'expression/units/caucasian/eyebrows-{"left" if c=="l" else "right"}-up');w=np.linalg.norm(br,axis=1);w=np.where(w>w.max()*.45,w,0);mid=(V*w[:,None]).sum(0)/w.sum()
        for _ in range(n):
            u=r.beta(1.1,1.25);x=e[0]+s*(-.0200+.0445*u);lar=.0052*ep*(1-.72*u)*(.75+.25*min(1,u*6));z=mid[2]-.0035+haut*0+.0052*math.sin(min(1,u*1.25)*2.4)-.0030*u+r.normal(0,.36)*lar+.5*s*0
            h=T.ray_cast(Vector((x,e[1]-.25,z)),Vector((0,1,0)))
            if h[0] is None:continue
            nn=np.array(h[1]);d=np.array([s*(.35+.75*u),-.10,.95-1.45*u])+r.normal(0,.14,3);d-=nn*(d@nn)*.9;d/=np.linalg.norm(d);L=r.uniform(.0055,.0095);t=np.linspace(0,1,6)[:,None];P.append(np.array(h[0])+nn*.0002+d*L*t+nn*.0011*np.sin(t*2.6)+np.array([s*.0012,0,-.0010])*t**2)
    P=np.array(P);return courbes('sourcils',P,r.uniform(.000045,.00008,len(P)),mat)
def scalp(H,n,hl,seed=3):   # racines sur le crâne au-dessus de la ligne hl(angle) exprimée en m au-dessus des yeux
    r=np.random.default_rng(seed);V=B3(H.v);F=[BF[k] for k,g in enumerate(BG) if g=='body'];e=(V[SK['joints']['eye.L____head']].mean(0)+V[SK['joints']['eye.R____head']].mean(0))/2;c=e+np.array([0,.085,.030]);T=np.array([[f[0],f[1],f[2]] for f in F]+[[f[0],f[2],f[3]] for f in F if len(f)>3]);A,B_,C=V[T[:,0]],V[T[:,1]],V[T[:,2]];m=(A+B_+C)/3;k=(m[:,2]>e[2]-.10)&(np.linalg.norm(m-c,axis=1)<.17);A,B_,C=A[k],B_[k],C[k];nn=np.cross(B_-A,C-A);ar=np.linalg.norm(nn,axis=1);i=r.choice(len(ar),n*3,p=ar/ar.sum());u=r.random((n*3,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);p=A[i]+(B_[i]-A[i])*u[:,:1]+(C[i]-A[i])*u[:,1:];q=nn[i]/ar[i][:,None];an=np.arctan2(p[:,0]-c[0],-(p[:,1]-c[1]));h=p[:,2]-e[2];ok=(h>hl(an)+r.normal(0,.0022,len(an)))&((q*(p-c)).sum(1)>.2*np.linalg.norm(p-c,axis=1));return p[ok][:n],q[ok][:n],an[ok][:n],h[ok][:n],c,e
def dehors(P,T,marge,de=1):
    n,k=P.shape[:2];marge=np.broadcast_to(marge,(n,))
    for i in range(de,k):
        for a in range(n):
            f=T.find_nearest(Vector(P[a,i]),.05)
            if f[0] is None:continue
            w=np.array(f[0]);m=np.array(f[1]);s=(P[a,i]-w)@m;e=marge[a]*min(1,i/2)
            if s<e:P[a,i]=P[a,i]+m*(e-s)
    return P
def cheveux_longs(H,T,mat,n=30000,bas=-.115,raie=.018,seed=5,T2=None):
    # carré : raie sur le côté, longueur égalisée à la hauteur « bas » (m sous les yeux), mèches
    r=np.random.default_rng(seed);hl=lambda a:np.interp(np.abs(a),[0,.45,.80,1.05,1.30,1.45,1.62,1.9,2.4,3.15],[.064,.063,.052,.034,.008,-.014,-.006,-.024,-.055,-.066]);p,nn,an,h,c,e=scalp(H,n,hl);N_=len(p);s=np.where(p[:,0]>raie+r.normal(0,.0012,N_),1.,-1.);top=np.clip((h-.03)/.07,0,1)
    g=r.choice(N_,620,replace=False);_,cl=cKDTree(p[g]+np.stack([s[g]*.2,0*h[g],0*h[g]],1)).query(p+np.stack([s*.2,0*h,0*h],1));rg=r.normal(0,1,(len(g),3))
    k=24;L=(h-bas+.030+.045*top+r.normal(0,.006,N_)+rg[cl][:,0]*.004);dL=L/(k-1);P=np.zeros((N_,k,3));P[:,0]=p-nn*.0008;av=np.clip(np.cos(an),0,1)
    d=nn*.45+np.stack([s*(.55+.2*av),.30*av+.05,.15*top],1)+rg[cl]*.07;d/=np.linalg.norm(d,axis=1)[:,None];ep=.0035+.013*top+.004*r.random(N_)
    for i in range(1,k):
        u=i/k;d=d+np.stack([s*.06*top*(1-u)-s*.05*(u>.62),0*h+.030*av*(1-u)-.030*(u>.7)*(1-av),0*h-.30-.20*u],1)+rg[cl]*.012;d/=np.linalg.norm(d,axis=1)[:,None];q=P[:,i-1]+d*dL[:,None]
        for a in range(N_):
            for TT,mg in((T,ep[a]*min(1,i/3)),(T2,.004)):
                if TT is None:continue
                f=TT.find_nearest(Vector(q[a]),.05)
                if f[0] is None:continue
                w=np.array(f[0]);m=np.array(f[1]);x=(q[a]-w)@m
                if x<mg:q[a]=w+m*mg if x>-.02 else q[a]+m*(mg-x)
        v=q-P[:,i-1];l=np.linalg.norm(v,axis=1)[:,None];d=v/np.maximum(l,1e-6);P[:,i]=P[:,i-1]+d*dL[:,None]
    t=np.linspace(0,1,k);w=(.10+.45*t**1.5)[None,:,None];ce=P[g][cl];P=P*(1-w)+(ce+(P[:,:1]-ce[:,:1])*.55)*w;P+=(r.normal(0,1,(N_,1,3))*.0022*(t**2)[None,:,None]);return courbes('cheveux',P,r.uniform(.00005,.000075,N_)*1.2,mat)
def coiffure_courte(H,T,mat,n=26000,mouille=.6,seed=4):
    r=np.random.default_rng(seed);hl=lambda a:np.interp(np.abs(a),[0,.45,.75,.95,1.15,1.35,1.50,1.62,1.9,2.4,3.15],[.060,.061,.050,.034,.008,-.018,-.026,-.006,-.020,-.055,-.068]);p,nn,an,h,c,e=scalp(H,n,hl);N_=len(p);top=np.clip((h-.055)/.05,0,1);L=.021+.043*top**1.2*r.uniform(.75,1.15,N_);
    # mèches : on tire chaque cheveu vers le centre de sa touffe
    g=r.choice(N_,420,replace=False);_,j=cKDTree(p).query(p,k=1);_,cl=cKDTree(p[g]).query(p);rg=r.normal(0,1,(len(g),3));dirs=np.stack([.45+0*an,-.62*np.cos(an/2)-.10,0*an],1);dirs=np.where((top>.15)[:,None],dirs,np.stack([.25*np.sin(an),.35+.1*abs(an),-1.0+0*an],1));dirs+=rg[cl]*.22+r.normal(0,.10,(N_,3));dirs-=nn*(dirs*nn).sum(1)[:,None];dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    k=9;t=np.linspace(0,1,k);P=np.zeros((N_,k,3));P[:,0]=p-nn*.0008;lev=(.55*top+.12)*(1-.35*mouille)
    d=nn*lev[:,None]+dirs*(1-.3*lev)[:,None]
    for i in range(1,k):
        d=d+dirs*.10-np.array([0,0,1])*(.10+.10*top)[:,None]*(i/k);d/=np.linalg.norm(d,axis=1)[:,None];q=P[:,i-1]+d*(L/(k-1))[:,None]
        for a in range(N_) if i%2==0 else []:
            f=T.find_nearest(Vector(q[a]));w=np.array(f[0]);m=np.array(f[1]);s=(q[a]-w)@m
            if s<.0012+.004*top[a]*i/k:q[a]=w+m*(.0012+.004*top[a]*i/k)
        P[:,i]=q
    w=(t**1.4*(.35+.40*mouille))[None,:,None];ce=P[g][cl];P=P*(1-w)+(ce+ (P[:,:1]-ce[:,:1])*.35)*w;P=dehors(P,T,.0010+.0035*top);return courbes('cheveux',P,r.uniform(.00005,.000075,N_)*1.35,mat)

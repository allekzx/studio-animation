# Hugo et Claire : traits, peau, cheveux, barbe, vêtements
from scene import *
HUGO=dict(base=HOMME,traits={'head/head-oval':.35,'head/head-scale-horiz-decr':.25,'chin/chin-width-incr':.25,'chin/chin-jaw-drop-incr':.25,'nose/nose-hump-incr':.35,'nose/nose-point-width-decr':.3,'nose/nose-scale-horiz-decr':.3,'eyes/@-eye-bag-incr':.55,'cheek/@-cheek-inner-decr':.45,'cheek/@-cheek-bones-incr':.3,'mouth/mouth-upperlip-volume-decr':.3,'mouth/mouth-scale-horiz-incr':.25,'eyebrows/eyebrows-trans-down':.3,'neck/neck-scale-horiz-incr':.2,'eyes/@-eye-scale-decr':.15,'head/head-age-incr':.22})
SM=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
_Z=None
def zones():
    global _Z
    if _Z is None:_Z=masque(['lips','ears','eyelids','face'])
    return _Z
dy_=lambda h:h.os('head')[0][1]-7.83
def corps(h,barbe=1.,mouille=0.,teint=None,crane=.85):
    Z=zones();F=FA['body'];i,G=garde(F,h.v);p=h.v0;n=h.J['head____head'] if 'head____head' in h.J else h.os('head')[0];nez=p[:,2]
    b=p[i];zt=b[:,2];x,y=b[:,0],b[:,1]-dy_(h);ny=7.90;jo=np.exp(-(((abs(x)-.40)/.20)**2+((y-7.86)/.17)**2))*(zt>.9);bo=np.exp(-((x/.14)**2+((y-7.83)/.12)**2))*(zt>1.5);R=np.clip(.40*jo+.42*bo+.55*Z['ears'][i]+.16*Z['eyelids'][i],0,1)
    B=barbe*SM(-y,-7.78,-7.55)*SM(zt,.55,.95)*(1-SM(-y,-7.02,-6.85))*(1-Z['lips'][i]);B=np.maximum(B,barbe*np.exp(-(((y-7.66)/.07)**2+(x/.30)**2))*(zt>1.4)*(1-Z['lips'][i]));h.B=np.zeros(len(h.v));h.B[i]=B
    col=np.stack([R,Z['lips'][i]*.62,np.maximum(B*.30,poids_ch(h)[i]*crane),np.ones(len(i))],1);return maille('corps',bl(h.v[i]),G,peau(mouille=mouille,**(dict(teint=teint) if teint else {})),[UV[a[1]] for f in G for a in f],sub=2,cols=dict(zones=col))
def semis(h,poids,n,rng,F=None):   # racines au hasard sur la peau, selon un poids par sommet
    F=F or FA['body'];T=np.array([[f[0][0],f[a][0],f[a+1][0]] for f in F for a in range(1,len(f)-1)]);w=poids[T].mean(1);T=T[w>.02];w=w[w>.02];v=h.v;v0=h.v0;ar=np.linalg.norm(np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]),axis=1);q=ar*w;k=rng.choice(len(T),n,p=q/q.sum());u=rng.random((n,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);c=np.stack([1-u.sum(1),u[:,0],u[:,1]],1)
    N=normales(v,FA['body']);return (v[T[k]]*c[...,None]).sum(1),(lambda a:a/np.linalg.norm(a,axis=1,keepdims=True))((N[T[k]]*c[...,None]).sum(1)),(v0[T[k]]*c[...,None]).sum(1)
def pousse(r,N,dirf,lg,k,rng,crane=None,gr=0.):
    P=[r+N*.004];d=None
    for j in range(k-1):
        t=j/(k-1);D_=dirf(P[-1],N,t);D_/=np.linalg.norm(D_,axis=1,keepdims=True)+1e-9;d=D_ if d is None else d*.55+D_*.45;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;q=P[-1]+d*(lg/(k-1))[:,None]
        if crane is not None:q=crane(q,t)
        P.append(q)
    return np.stack(P,1)
def poids_ch(h):
    x,y,z=h.v0.T;y=y-dy_(h);ya=8.84-.16*(abs(x)/.5)**2+.03*np.sin(x*19);lig=np.where(z>.35,ya-.55*SM(abs(x),.50,.66),0);w=np.where(z>.35,SM(y-lig,-.03,.07),SM(y-(7.55+.55*SM(z,-.9,.35)),0,.12));w*=(1-SM(zones()['ears'],.05,.3));pat=(abs(x)>.58)*(z>.25)*(z<.72)*SM(y,7.95,8.05)*(y<8.9);return np.maximum(w*(y>7.4),pat*.9)*(y<9.6)
def coiffe_h(h,rng,coul='#2a1a12',n=26000,epi=1.):
    w=poids_ch(h);r,N,r0=semis(h,w,n,rng);c0=h.point('head')+h.m('head')[:3,:3]@np.array([0,.55,-.05]);M=h.m('head')[:3,:3]
    i=np.unique([a[0] for f in FA['body'] for a in f]);i=i[h.v0[i,1]>7.2];T=cKDTree(h.v[i]);NN=normales(h.v,FA['body'])[i]
    m=rng.choice(n,260);K=cKDTree(r[m]).query(r)[1];cl=rng.normal(0,1,(260,3))[K]
    def dirf(P,N_,t):
        loc=np.zeros_like(P);haut=SM(r0[:,1],8.45,8.95);av=SM(r0[:,2],-.2,.9);loc[:,0]=haut*(.75+.2*av)+(1-haut)*np.sign(r0[:,0])*.05;loc[:,1]=haut*(.25*av*(1-2.4*t)*epi)-(1-haut)*.9;loc[:,2]=haut*(-.45+1.15*av*(1-.3*t))-(1-haut)*.45;g=(loc+cl*.26*(.4+t)+rng.normal(0,.05,P.shape))@M.T;g-=N_*np.minimum((g*N_).sum(1),0)[:,None];return g+N_*((.10+.55*av*haut)*(1-1.5*t))[:,None]
    def hors(q,t):d,j=T.query(q);s=((q-h.v[i[j]])*NN[j]).sum(1);mi=.010+epais*(.35+.65*t);return q+NN[j]*(np.maximum(mi-s,0)-np.maximum(s-mi-.10*(1+haut_),0))[:,None]
    haut_=SM(r0[:,1],8.45,8.95);epais=rng.uniform(.0,1,n)**.7*(.035+.10*haut_);lg=(.13+.42*haut_)*rng.uniform(.72,1.12,n);P=pousse(r,N,dirf,lg,9,rng,hors);return brins('cheveux',bl(P),rng.uniform(.00006,.0001,n),cheveu(coul))
def poils_h(h,rng,coul='#2a1a12',barbe=9000,bas=0.,fin=1.,lo=1.,nb=1500):
    M=h.m('head')[:3,:3];m=cheveu(coul,.4);p=h.v0;x,y,z=p.T;y=y-dy_(h);o=[]
    sx=abs(x);arc=8.435-bas+.055*np.sin(np.clip((sx-.12)/.46,0,1)*2.5)-.05*SM(sx,.42,.60);w=np.exp(-((y-arc)/(.032*fin))**2)*SM(sx,.085,.13)*(1-SM(sx,.52,.60))*(z>1.1);r,N,r0=semis(h,w,nb,rng);s=np.sign(r0[:,0]);d=np.stack([s*(.35+.9*SM(abs(r0[:,0]),.12,.3)),.75-1.25*SM(abs(r0[:,0]),.12,.42)-(1-lo)*.5,0*s],1)@M.T;P=pousse(r,N,lambda q,n_,t:d+n_*(.35-.3*t)+rng.normal(0,.10,q.shape),lo*rng.uniform(.055,.10,len(r)),5,rng);o.append(brins('sourcils',bl(P),rng.uniform(.00004,.00007,len(r)),m))
    if barbe:r,N,r0=semis(h,h.B,barbe,rng);P=pousse(r,N,lambda q,n_,t:n_*.7+np.array([0,-.6,.1])@M.T+rng.normal(0,.25,q.shape),rng.uniform(.012,.030,len(r)),3,rng);o.append(brins('barbe',bl(P),rng.uniform(.00003,.00005,len(r)),m,.6))
    for g,lg in(('1',.085),('2',.045)):   # cils : du bord de la paupière vers l'extérieur
        for c in 'lr':
            i=np.unique([a[0] for f in FA[f'helper-{c}-eyelashes-{g}'] for a in f]);q=h.v0[i];e=h.os('eye.'+c.upper())[0];
            T=np.array([[f[0][0],f[a][0],f[a+1][0]] for f in FA[f'helper-{c}-eyelashes-{g}'] for a in range(1,len(f)-1)]);n=150 if g=='1' else 150;k=rng.choice(len(T),n);u=rng.dirichlet((1,1,1),n);r=(h.v[T[k]]*u[...,None]).sum(1);ce=h.m('head')[:3,:3]@e+h.m('head')[:3,3];d=r-ce;d/=np.linalg.norm(d,axis=1,keepdims=True);R=.0;r=r-d*.03
            up=rng.uniform(.2,.5,n)*(1 if (r@M)[:,1].mean()>(ce@M)[1] else -1);P=pousse(r,d,lambda q_,n_,t:n_+M[:,1]*(up*(.2+1.6*t))[:,None]+rng.normal(0,.06,q_.shape),rng.uniform(.6,1.,n)*lg,5,rng);o.append(brins('cils',bl(P),np.full(n,.00005),m))
    return o
CLAIRE=dict(base=FEMME,traits={'head/head-oval':.45,'chin/chin-width-decr':.25,'nose/nose-scale-horiz-decr':.25,'nose/nose-point-up':.2,'cheek/@-cheek-bones-incr':.25,'eyes/@-eye-scale-incr':.15,'mouth/mouth-scale-horiz-incr':.25,'mouth/mouth-lowerlip-volume-incr':.2,'eyes/@-eye-bag-decr':.2,'torso/torso-scale-horiz-decr':.45})
def coiffe_f(h,rng,coul='#3a2113',n=42000):   # cheveux tirés vers un chignon bas, quelques mèches libres autour du visage
    x,y,z=h.v0.T;hc=h.os('head')[0];dy=hc[1]-7.83;y=y-dy;w=np.where(z>.35,SM(y-np.where(z>.35,8.80-.30*(abs(x)/.55)**2-.35*SM(abs(x),.5,.68),0),-.02,.07),SM(y-(7.62+.45*SM(z,-.9,.35)),0,.1))*(1-SM(zones()['ears'],.05,.3))*(y>7.4)*(y<9.6)
    r,N,r0=semis(h,w,n,rng);M=h.m('head')[:3,:3];noeud=h.point('head')+M@np.array([0,.62,-1.28]);i=np.unique([a[0] for f in FA['body'] for a in f]);i=i[h.v0[i,1]>7.0];T=cKDTree(h.v[i]);NN=normales(h.v,FA['body'])[i];lg=np.linalg.norm(r-noeud,axis=1)*1.12+.05;K=cKDTree(r[rng.choice(n,300)]).query(r)[1];cl=rng.normal(0,1,(300,3))[K];ep=rng.uniform(0,1,n)**.8*.07
    def dirf(P,N_,t):
        d,j=T.query(P);g=noeud-P;g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-6;nn=NN[j];a=(g*nn).sum(1);g=g-nn*np.minimum(a,0)[:,None]*(1-t**3);av=(1-t)*SM(r0[:,2],.2,1.);return g+M@np.array([0,0,0])+np.stack([.35*av,.35*av,0*av],1)@M.T+cl*.05*(1-t)+rng.normal(0,.02,P.shape)
    def hors(q,t):d,j=T.query(q);s=((q-h.v[i[j]])*NN[j]).sum(1);mi=.012+ep*(.4+.6*np.sin(np.pi*min(1,t*1.1)));return q+NN[j]*(np.maximum(mi-s,0)-np.maximum(s-mi-.02,0)*(1-t**2))[:,None]
    m=cheveu(coul,.28);o=[brins('chev',bl(pousse(r,N*.3,dirf,lg,16,rng,hors)),rng.uniform(.00005,.00009,n),m,.8)]
    k=7000;a=rng.uniform(0,6.283,k);R0=.30*np.sqrt(rng.random(k));a2=rng.uniform(0,6.283,k);tt=np.linspace(0,4.2,26);P=[]   # chignon : torsade roulée
    for t in tt:
        u=a+t*1.0;q=np.stack([(.30+R0*np.cos(a2+t*1.7))*np.cos(u),(.27+R0*np.cos(a2+t*1.7))*np.sin(u),R0*np.sin(a2+t*1.7)*1.0-.12],1);P.append(noeud+(q+rng.normal(0,.004,q.shape))@M.T)
    o.append(brins('chignon',bl(np.stack(P,1)),rng.uniform(.00005,.00009,k),m,.9))
    k=900;s=np.where(rng.random(k)<.5,-1,1);q0=np.stack([s*(.56+rng.normal(0,.025,k)),8.50+dy+rng.normal(0,.05,k),.95+rng.normal(0,.05,k)],1);pos=(q0-hc)@M.T+h.point('head');P=[];l=rng.uniform(.75,1.25,k);g=rng.integers(0,5,k)
    for t in np.linspace(0,1,14):P.append(pos+np.stack([s*(.16*np.sin(t*2.6)+.03*g*t),-l*t,.10*np.sin(t*5+g)+.12*t],1)@M.T)
    d,j=T.query(pos);PP=np.stack(P,1)
    for a_ in range(14):
        q=PP[:,a_];d,j=T.query(q);ss=((q-h.v[i[j]])*NN[j]).sum(1);PP[:,a_]=q+NN[j]*np.maximum(.03-ss,0)[:,None]
    o.append(brins('meches',bl(PP),rng.uniform(.00004,.00007,k),m));return o

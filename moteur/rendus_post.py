# Styles de films d'animation tires des memes couches (rendus.js) : bd, peinture, carnet, lumiere, marionnettes, anime
import cv2,numpy as np,sys
from scipy.ndimage import map_coordinates
G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)/255
SM=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,t:a*(1-t)+b*t
def rd(v,n):return cv2.imread(f'r_{v}_{n}.png').astype(np.float32)/255
class C:pass
def charge(v):
    c=C();c.alb=rd(v,'coul');c.lis=rd(v,'lisse');c.bea=rd(v,'beaute');n=rd(v,'nor')[...,::-1]*2-1;c.nor=n;p=cv2.imread(f'r_{v}_pro.png').astype(np.float32);c.dep=(p[...,2]+p[...,1]/255)/255*16;c.per=(p[...,0]>127).astype(np.float32);o=rd(v,'obj');c.obj=o;c.lum=(o[...,0]>.5).astype(np.float32);c.ciel=(o.sum(2)<.01).astype(np.float32);c.k=rd(v,'cle')[...,0]*1.;c.r=rd(v,'contre')[...,0]*(1-c.lum);c.H,c.W=c.k.shape;c.u=c.W/1440;c.y,c.x=np.mgrid[0:c.H,0:c.W].astype(np.float32);c.dep=np.where(c.ciel>0,16,c.dep);c.R=np.random.default_rng(3);return c
def bruit(c,s,sd=None):
    n=G((sd or c.R).standard_normal((c.H,c.W)),s*c.u);return n/n.std()
def bords(c,k,dn=.42,dp=.02):   # contours : objet, profondeur, orientation
    k=max(1,int(round(k*c.u)));n=G(c.nor,1.4*c.u);e=np.zeros((c.H,c.W),np.float32);ei=e.copy()
    for dx,dy in((1,0),(0,1),(1,1),(1,-1)):
        s=lambda a,q:np.roll(a,(dy*k*q,dx*k*q),(0,1));a,b=s(c.dep,1),s(c.dep,-1);e=np.maximum(e,np.clip(np.abs(a+b-2*c.dep)/(c.dep*dp)-1,0,1));e=np.maximum(e,(np.abs(s(c.obj,1)-c.obj).max(2)>.02)*1.);m=(s(n,1)*s(n,-1)).sum(2)/(np.linalg.norm(s(n,1),axis=2)*np.linalg.norm(s(n,-1),axis=2)+1e-6);ei=np.maximum(ei,np.clip((1-m-dn)*2.5,0,1))
    return e,ei
def degrade(c,*h):   # ciel
    t=np.clip(c.y/c.H/.62,0,1);n=len(h)-1;out=np.zeros((c.H,c.W,3),np.float32)
    for i in range(n):w=np.clip(t*n-i,0,1)[...,None];m=((t*n>=i)&((t*n<i+1)|(i==n-1)))[...,None];out=np.where(m,hx(h[i])*(1-w)+hx(h[i+1])*w,out)
    return out
def flocons(c,n,r0,r1,flou=.6,devant=.5):
    f=np.zeros((c.H,c.W),np.float32)
    for _ in range(n):cv2.circle(f,(int(c.R.integers(0,c.W)*8),int(c.R.integers(0,c.H)*8)),int((r0+(r1-r0)*c.R.random()**3)*c.u*8),float(c.R.uniform(.55,1)),-1,cv2.LINE_AA,3)
    return G(f,flou*c.u)
def sat(I,k):L=I.mean(2,keepdims=True);return L+(I-L)*k
def ecrit(v,n,I):cv2.imwrite(f's_{n}_{v}.png',(np.clip(I,0,1)*255).astype(np.uint8))
def remap(a,dx,dy,c):return cv2.remap(a.astype(np.float32),c.x+dx.astype(np.float32),c.y+dy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# --------------- 1. bande dessinee imprimee : aplats en paliers, trame de points, hachures, encre, couleurs decalees
def bd(v):
    c=charge(v);u=c.u;alb=np.where(c.ciel[...,None]>0,degrade(c,'#27156b','#7a2a9a','#ff4f79','#ffb03a'),c.alb);alb=np.clip(sat(alb,1.42)*1.06,0,1);k=G(c.k,1.6*u);k=np.where(c.lum+c.ciel>0,1,k)
    omb=np.clip(alb*np.array([1.0,.42,.50])*.72+hx('#2a0f5e')*.20,0,1);noir=hx('#1a0b33')
    pas=11*u;a=np.radians(22);U=(c.x*np.cos(a)+c.y*np.sin(a))/pas;Vv=(-c.x*np.sin(a)+c.y*np.cos(a))/pas;d=np.hypot(U%1-.5,Vv%1-.5);aa=1/pas
    lit=SM(k,.30-.02,.30+.02);demi=np.clip((.62-k)/.34,0,1);pt=np.clip((np.sqrt(demi)*.62-d)/aa+.5,0,1)*(k<.63)
    I=omb*(1-lit[...,None])+alb*lit[...,None];I=mix(I,omb,(pt*lit)[...,None])
    cl=np.clip((k-.86)/.12,0,1);pc=np.clip((np.sqrt(cl)*.5-d)/aa+.5,0,1)*c.per;I=mix(I,np.clip(alb*1.05+.28,0,1),pc[...,None]*.75)
    h=np.abs(((c.x*.72+c.y*.72+3*bruit(c,30))/(9*u))%1-.5)*2;pro_=np.clip((.13-k)/.13,0,1)*c.per;I=mix(I,noir,(np.clip((pro_*.62-h)*4*u+.5,0,1)*(pro_>.05))[...,None])
    # contre-jour : deux encres vives posees en aplat
    rm=SM(G(c.r,1.2*u),.42,.50)*c.per;I=mix(I,hx('#25e0e6'),rm[...,None]*.92)
    pd=np.clip((np.sqrt(np.clip(c.y/c.H/.6,0,1)*.55)*.62-d)/aa+.5,0,1)*c.ciel;I=mix(I,hx('#ff7a5a'),pd[...,None]*.6)
    # le fond est imprime avec un decalage de couleurs qui augmente avec la distance
    q=np.clip((c.dep-6.0)/3,0,1)*(1-c.per);J=I.copy()
    for i,s in((0,1),(2,-1)):J[...,i]=remap(I[...,i],q*0+s*7*u,q*0+s*2*u,c)
    f=G(q,2*u)[...,None];I=mix(I,J,f)
    e,ei=bords(c,1.5);var=1+.5*bruit(c,16);E=G(np.maximum(e,ei*.9),1.35*u*1)*np.clip(var,.55,1.7);sil=np.abs(G(c.per,2.4*u)-.5);E=np.maximum(E*2.1-.35,np.clip(1.25-sil*3.4,0,1));I=mix(I,noir,np.clip(E,0,1)[...,None])
    I=mix(I,np.array([1,1,1.]),np.clip(flocons(c,95,2,8,.5),0,1)[...,None]);n=bruit(c,.8);I=I*(1+.03*n[...,None])*.97+hx('#fff0d8')*.03;ecrit(v,'bd',I)
# --------------- 2. carnet de croquis : feutres, stylo tremble, gribouillis de lumiere
def carnet(v):
    c=charge(v);u=c.u;alb=np.where(c.ciel[...,None]>0,degrade(c,'#1b2a6b','#4a3d9a','#d8568a'),c.alb);w1,w2=bruit(c,38)*3.2*u+bruit(c,9)*1.1*u,bruit(c,38)*3.2*u+bruit(c,9)*1.1*u
    k=np.where(c.lum+c.ciel>0,1,G(c.k,2.4*u));al=np.clip(sat(remap(alb,w1*1.6+3*u,w2*1.6-2*u,c),1.28),0,1);K=remap(k,w1*2.5,w2*2.5,c)
    # coups de feutre : bandes larges legerement superposees
    a=np.radians(-28);t=(c.x*np.sin(a)+c.y*np.cos(a)+w1*.9)/(34*u);b=np.abs((t%1)-.5)*2;feu=.985+.028*np.sin(np.floor(t)*2.4)-.075*np.clip((b-.86)*7,0,1);st=np.abs(((c.x*np.cos(a)-c.y*np.sin(a))/(2.2*u)+bruit(c,3)*2)%1-.5)*.07;al=np.clip(al*(feu-st)[...,None],0,1)
    s1=SM(K,.40,.36);s2=SM(K,.17,.13);om=np.clip(al*np.array([.95,.55,.62])*.74+hx('#3a1f6a')*.13,0,1);I=mix(al,om,s1[...,None]*.9);I=mix(I,om*.66,s2[...,None]*.75)
    def stylo(an,pas,ep,m,on=2.2,gr=0):
        t=(-c.x*np.sin(an)+c.y*np.cos(an)+on*u*bruit(c,14)*2.2+5*u*np.sin((c.x*np.cos(an)+c.y*np.sin(an))/(46*u)))/(pas*u);return np.clip((ep-np.abs(t%1-.5)*pas)*u+.5,0,1)*m*np.clip(.75+.5*bruit(c,5),.2,1)
    pen=hx('#1a1440');h=stylo(-.75,10,1.1,s1*c.per)+stylo(.5,11,1.0,s2*c.per)+stylo(-.6,17,1.1,s1*(1-c.per)*.7);I=mix(I,pen,np.clip(h,0,1)[...,None]*.80)
    rm=remap(SM(G(c.r,2*u),.30,.40)*c.per,w1*3,w2*3,c);I=mix(I,hx('#c8ff3a'),(rm*(.55+.45*stylo(.9,8,2.4,1,3)))[...,None]*.95)
    hl=remap(SM(k,.90,.95)*c.per,w2*3,w1*3,c)*stylo(-1.0,9,1.7,1);I=mix(I,np.array([.92,.98,1.]),hl[...,None]*.75)
    # fenetres et ciel gribouilles
    I=mix(I,hx('#fff27a'),(c.lum*stylo(-.9,8,2.0,1,3))[...,None]*.8);I=mix(I,hx('#8f7bff'),(c.ciel*stylo(-.35,17,2.4,1,2.6))[...,None]*.55);I=mix(I,hx('#ffffff'),(c.ciel*stylo(.5,60,1.2,1,3))[...,None]*.4)
    e,ei=bords(c,1.2);E=np.maximum(e,ei*.75);T=np.zeros_like(k)
    for amp,ep,o in((1.6,1.0,1.),(3.6,.8,.72),(6.0,.7,.45)):q,z=bruit(c,26)*amp*u+bruit(c,7)*.7*u,bruit(c,26)*amp*u+bruit(c,7)*.7*u;T=np.maximum(T,np.clip(G(remap(E,q,z,c),ep*u)*2.0-.25,0,1)*o*np.clip(.85+.45*bruit(c,12),.25,1))
    I=mix(I,pen,np.clip(T,0,1)[...,None]*.95);I=mix(I,np.array([1,1,1.]),(remap(flocons(c,75,2.5,9,.3),w1*2,w2*2,c)*.95)[...,None])
    pa=1+.022*bruit(c,.9)+.02*bruit(c,2.5);I=np.clip(I*.97+.02,0,1)*pa[...,None];ecrit(v,'carnet',I)
# --------------- 3. dessin 2D eclaire : formes a plat, lumiere douce peinte par-dessus, grain, brume
def lumiere(v):
    c=charge(v);u=c.u;alb=np.where(c.ciel[...,None]>0,degrade(c,'#0f1b45','#26407f','#6a62a8','#d98f86'),c.alb);alb=cv2.bilateralFilter(alb.astype(np.float32),0,.09,5*u);alb=cv2.bilateralFilter(alb,0,.09,5*u);alb=sat(alb,1.16)
    # terminateur doux, propre a chaque objet : on lisse la lumiere sans traverser les silhouettes
    k=np.where(c.lum+c.ciel>0,1,c.k);gd=np.clip(c.obj+np.stack([c.dep/16]*3,2)*2,0,3).astype(np.float32);ke=cv2.ximgproc.jointBilateralFilter(gd,k.astype(np.float32),0,.06,7*u) if hasattr(cv2,'ximgproc') else G(k,3.2*u)*.6+cv2.bilateralFilter(k.astype(np.float32),0,.35,6*u)*.4
    S=SM(ke,.12,.62);S2=SM(ke,.66,.98);froid=np.array([.92,.56,.46])*.70;chaud=np.array([.90,1.0,1.10]);tr=np.exp(-((ke-.34)/.15)**2)*c.per
    L=mix(np.ones(3)*froid,chaud*1.02,S[...,None])+S2[...,None]*np.array([.03,.09,.13]);I=alb*L+tr[...,None]*alb*np.array([-.05,.02,.16])
    n=G(c.nor,4*u);ao=np.clip(.80+.32*n[...,1],.62,1.04);I*=mix(ao,1,S)[...,None]
    rm=SM(G(c.r,2.6*u),.10,.60)*c.per;I=1-(1-np.clip(I,0,1))*(1-rm[...,None]*np.array([.36,.68,1.0])*.9)
    # brume et halos
    br=np.clip((c.dep-6.4)/7.5,0,.32)*(1-c.per)*(1-c.lum*.6);I=mix(I,hx('#5560a8'),br[...,None]);hal=G(c.lum*(c.dep<16),34*u)*1.0+G(c.lum,9*u)*.6;I=1-(1-np.clip(I,0,1))*(1-np.clip(hal,0,1)[...,None]*np.array([.30,.66,1.])*.85)
    ray=np.clip(1-np.abs((c.x/c.W-.18)-(c.y/c.H)*.42+.0)/.17,0,1)**1.6*np.clip(1.05-c.y/c.H,0,1)*.20;I=1-(1-np.clip(I,0,1))*(1-ray[...,None]*np.array([.55,.80,1.]))
    I=np.clip(I,0,1);I=mix(I,I*I*(3-2*I),.45)
    # fond un peu eteint pour detacher les personnages
    I=I*mix(np.array([.92,.80,.76]),1,np.clip(G(c.per,1.2*u)+G(c.lum,14*u)*1.6,0,1)[...,None])
    # leger trait de couleur (plus fonce que l'aplat), grain de brosse dans les ombres
    e,ei=bords(c,1.0,.6);t=np.clip(G(np.maximum(e*c.per,ei*.5*c.per),1.1*u)*1.3-.1,0,1)*.55;I=I*(1-t[...,None])+I*np.array([.42,.34,.40])*t[...,None]
    gr=(bruit(c,1.1)*.6+bruit(c,3)*.5);I*=1+(.016+.032*(1-S))[...,None]*gr[...,None];f=flocons(c,80,1.6,5,.8)*.9+G(flocons(c,16,8,20,.1),6*u)*.7;I=mix(I,np.array([.97,.96,1.]),np.clip(f,0,.92)[...,None])
    vg=1.04-.42*np.clip(((c.x/c.W-.5)/.78)**2+((c.y/c.H-.55)/.80)**2-.2,0,1);ecrit(v,'lumiere',I*vg[...,None])
# --------------- 4. anime : deux tons nets, trait fin, decor a l'aquarelle
def anime(v):
    c=charge(v);u=c.u;alb=cv2.bilateralFilter(c.alb.astype(np.float32),0,.10,4*u);alb=cv2.bilateralFilter(alb,0,.10,4*u);alb=np.clip(sat(alb,1.16)*1.08+.03,0,1);k=G(c.k,3.4*u)
    # personnages : ombre d'un seul ton, reflet unique
    om=np.clip(alb*np.array([.96,.68,.74])*.93,0,1);s=SM(k,.36,.375);P=mix(om,alb,s[...,None]);s2=SM(k,.10,.115);P=mix(P*np.array([.93,.80,.84]),P,s2[...,None]);n=G(c.nor,3*u);hv=SM(n[...,1]*.8-n[...,0]*.35+n[...,2]*.25,.80,.82)*(alb[...,2]>alb[...,1]*1.5)*(alb.max(2)<.72)*s;P=mix(P,np.clip(alb*1.35+.08,0,1),hv[...,None]*.6);rm=SM(G(c.r,1.6*u),.55,.58);P=mix(P,np.clip(alb*1.15+np.array([.05,.16,.22]),0,1),rm[...,None]*.9)
    # decor : lavis, aureoles, papier
    w1,w2=bruit(c,20)*2.4*u,bruit(c,20)*2.4*u;D=remap(alb,w1,w2,c);kd=remap(np.where(c.lum>0,1,G(c.k,3*u)),w1,w2,c);D=D*mix(np.array([.93,.74,.66]),np.array([.98,1.0,1.02]),SM(kd,.15,.5)[...,None]);D=mix(D,hx('#b9c6ea'),np.clip((c.dep-6)/9,0,.38)[...,None]);la=bruit(c,34)*.018+bruit(c,8)*.018+bruit(c,90)*.022;D=D*(1+la[...,None]);e,ei=bords(c,1.2);au=np.clip(remap(G(np.maximum(e,ei*.6),1.6*u),w1,w2,c)*1.1,0,1)*.42;D=D*(1-au[...,None]*np.array([.45,.6,.65]))
    ci=degrade(c,'#23418f','#4c7cc6','#f0a9b0','#ffd9a0');nu=np.zeros_like(k);r=np.random.default_rng(8)
    for x0,y0,L in((.34,.115,.20),(.70,.075,.17),(.60,.21,.12)):
        t=np.zeros_like(k)
        for i in range(70):q=r.uniform(-1,1);z=1-q*q;cv2.circle(t,(int((x0+q*L)*c.W),int((y0-.6*z*L*.42*r.random())*c.H)),int((.012+.045*z*r.uniform(.5,1))*c.W),1.,-1,cv2.LINE_AA)
        t*=(c.y<(y0+.012)*c.H+4*u*np.sin(c.x/(60*u)));nu=np.maximum(nu,t)
    nu=G(nu,2.2*u);oc=G(nu,16*u);cn=mix(hx('#b9b6dc')*np.ones((c.H,c.W,3),np.float32),hx('#ffe9dc')*np.ones((c.H,c.W,3),np.float32),SM(nu-np.roll(oc,(int(16*u),int(9*u)),(0,1))*.75,.05,.35)[...,None]);ci=mix(ci,cn,nu[...,None]*.96)*(1+(bruit(c,40)*.025)[...,None]);D=np.where(c.ciel[...,None]>0,ci,D);D=mix(D,np.clip(D*1.1+np.array([.0,.1,.12]),0,1),c.lum[...,None]);m=G(c.per,.6*u)[...,None];I=mix(D,P,m)
    t=np.clip(G(np.maximum(e,ei*.8),.75*u)*1.7-.35,0,1)*c.per;t=np.maximum(t,np.clip(1.1-np.abs(G(c.per,1.2*u)-.5)*3.2,0,1));tr=np.clip(alb*np.array([.30,.22,.34]),0,1);I=mix(I,tr*.75,t[...,None]*.92)
    h=G(c.lum,26*u)*.8+G(c.lum,7*u)*.4;I=1-(1-np.clip(I,0,1))*(1-np.clip(h,0,1)[...,None]*np.array([.40,.75,1.])*.55);I=mix(I,np.ones(3),np.clip(flocons(c,60,2,6,.5),0,1)[...,None]*.95);b=G(np.clip(I-.8,0,1),22*u);I=I+b*.35;ecrit(v,'anime',I)
# --------------- 5. marionnettes image par image : vraies matieres, petit plateau, mise au point courte
def stop(v):
    c=charge(v);u=c.u;I=rd(v,'stop_beaute');p=cv2.imread(f'r_{v}_stop_pro.png').astype(np.float32);d=(p[...,2]+p[...,1]/255)/255*16;ci=(d<.01);d=np.where(ci,14,d);sk=degrade(c,'#1c2c5e','#38508c','#a0708e','#e89a78')*(1+.03*bruit(c,1.2)+.05*bruit(c,30))[...,None]
    for _ in range(26):cv2.circle(sk,(int(c.R.integers(0,c.W)),int(c.R.integers(0,int(c.H*.4)))),int(c.R.uniform(2,4.5)*u),(.75,.93,1.),-1,cv2.LINE_AA)
    I=np.where(ci[...,None],sk,I);li=np.clip(I,0,1)**2.2;f0=5.55 if v=='scene' else 2.9;cc=np.clip((d-f0-.25)/(4.2 if v=='scene' else 2.),0,1);out=li.copy();niv=[0,3,6.5,11,16];B=[li]
    po=(1+2.0*(li.max(2)>.75)).astype(np.float32)
    for r in niv[1:]:r=int(r*u);K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2).astype(np.float32);m=(cc>.02).astype(np.float32)*po;A=cv2.filter2D((li*m[...,None]).astype(np.float32),-1,K);N=cv2.filter2D(m,-1,K);B.append(np.where(N[...,None]>.5,1.0*(A/np.maximum(N,1e-3)[...,None]),li))
    q=cc*4;out=sum(b*np.clip(1-np.abs(q-i),0,1)[...,None] for i,b in enumerate(B));m=G((cc<=.02).astype(np.float32),1.0*u)[...,None];out=out*(1-m)+li*m;I=np.clip(out,0,1.4)**(1/2.2)
    b=G(np.clip(I-.82,0,1),26*u);I=I+b*.5;f=np.zeros_like(cc)
    for _ in range(70):x,y=c.R.integers(0,c.W),c.R.integers(0,c.H);a=c.R.uniform(0,3);r=c.R.uniform(1.6,5)*u;cv2.ellipse(f,((float(x),float(y)),(float(r*2.4),float(r*1.5)),float(a*57)),float(c.R.uniform(.7,1)),-1,cv2.LINE_AA)
    f=G(f,.9*u)+.35*G(np.roll(f,(3,2),(0,1)),2*u);I=mix(I,np.array([.95,.95,.97]),np.clip(f,0,.95)[...,None]);L=I.mean(2,keepdims=True);I=L+(I-L)*1.05;I=I*(1.05-.5*np.clip(((c.x/c.W-.48)/.74)**2+((c.y/c.H-.55)/.76)**2-.22,0,1))[...,None]+.010*bruit(c,.7)[...,None];ecrit(v,'stop',I)
# --------------- 6. peinture en mouvement : la matiere et la lumiere sont faites de coups de brosse
def peinture(v):
    c=charge(v);W,H,u=c.W,c.H,c.u;r=c.R;sk=degrade(c,'#141f4f','#3a4a94','#b0608c','#ffab62');I=np.where(c.ciel[...,None]>0,sk,c.bea);M=c.per;L=I.mean(2,keepdims=True);I=np.clip(sat(I,1.32),0,1);I=I+np.array([.10,.03,-.02])*(1-L)**3+np.array([-.05,.015,.07])*L**2*.6;h=G(c.lum,30*u)[...,None];I=1-(1-np.clip(I,0,1))*(1-h*np.array([.25,.6,1.])*.8)
    vis=G((c.obj[...,2]>=0)*M,1);g=cv2.cvtColor(I.astype(np.float32),cv2.COLOR_BGR2GRAY)+.45*G(c.nor[...,0],2*u)+.4*G(c.nor[...,1],2*u);gx=cv2.Sobel(g.astype(np.float32),cv2.CV_32F,1,0);gy=cv2.Sobel(g.astype(np.float32),cv2.CV_32F,0,1);s=9*u;a=G(gx*gx,s);b=G(gy*gy,s);d=G(gx*gy,s);an=.5*np.arctan2(2*d,a-b)+np.pi/2;fo=np.sqrt((a-b)**2+4*d*d);fl=bruit(c,100)*.8+.5;k=np.clip(fo/(np.percentile(fo,55)+1e-9),0,1);an=np.arctan2(np.sin(an)*k+np.sin(fl)*(1-k),np.cos(an)*k+np.cos(fl)*(1-k))
    T=np.clip(G(I,14*u)*.75+hx('#3a2a5a')*.2,0,1).astype(np.float32).copy();Rl=np.zeros((H,W),np.float32)
    for q,(rad,lon,pas,se) in enumerate(((46*u,5,30*u,0),(23*u,7,15*u,.028),(10.5*u,7,7.6*u,.040),(4.6*u,6,3.9*u,.046))):
        B=G(I,rad*.45);er=np.abs(B-T).mean(2);ys,xs=np.mgrid[0:H:pas,0:W:pas];p=np.stack([xs.ravel(),ys.ravel()],1)+r.uniform(-.5,.5,(xs.size,2))*pas;p=np.clip(p,0,[W-1,H-1]);r.shuffle(p)
        for x,y in p:
            i,j=int(y),int(x);per=M[i,j]>.5
            if er[i,j]<se*(1. if per else 1.7) or (q==3 and not per and r.random()<.75):continue
            w=rad*r.uniform(.65,1.2);col=np.clip(B[i,j]*r.uniform(.92,1.09)+r.normal(0,.014,3),0,1.1);pts=[(x,y)];px,py=x,y;d0=None
            for _ in range(int(lon+3)):
                t=an[min(H-1,max(0,int(py))),min(W-1,max(0,int(px)))];dd=np.array([np.cos(t),np.sin(t)])
                if d0 is not None and dd@d0<0:dd=-dd
                if d0 is None and r.random()<.5:dd=-dd
                d0=dd;px+=dd[0]*w*.7;py+=dd[1]*w*.7
                if not(0<=px<W and 0<=py<H) or np.abs(I[int(py),int(px)]-col).mean()>.115 or (M[int(py),int(px)]>.5)!=per:break
                pts.append((px,py))
            if len(pts)<2:pts.append((x+w*.4,y+.5))
            pts=np.array(pts);tt=np.gradient(pts,axis=0);tt/=np.linalg.norm(tt,axis=1,keepdims=True)+1e-6;nr=np.stack([-tt[:,1],tt[:,0]],1);m=max(2,int(w/(3.4*u)));cv2.polylines(T,[np.int32(pts*8)],False,tuple(map(float,col)),max(1,int(w*.85)),cv2.LINE_AA,3)
            for e in range(m):
                o=(e/(m-1)-.5)*w*.95;cc=np.clip(col*(1+r.normal(0,.075)),0,1.15);n=max(2,len(pts)-int(r.integers(0,2)));z=np.int32((pts[:n]+nr[:n]*o)*8);ep=max(1,int(w/m*.95));cv2.polylines(T,[z],False,tuple(map(float,cc)),ep,cv2.LINE_AA,3);cv2.polylines(Rl,[z],False,float(r.uniform(.2,1)),ep,cv2.LINE_AA,3)
    # yeux, bouches, lunettes : repris au pinceau fin
    det=np.clip(np.abs(I-G(I,5*u)).mean(2)*13,0,1)*M;det=G(det,1.2*u)[...,None]*.62;T=T*(1-det)+I*det;Rl=G(Rl,.8*u);ex=cv2.Sobel(Rl,cv2.CV_32F,1,0)*.7+cv2.Sobel(Rl,cv2.CV_32F,0,1)*.7;T=T*(1+np.clip(ex*.07,-.13,.18)[...,None])
    for _ in range(85):x,y=r.integers(0,W),r.integers(0,H);q=r.uniform(2,7.5)*u;a=r.uniform(.8,2.);cv2.line(T,(int(x),int(y)),(int(x+np.cos(a)*q*1.3),int(y+np.sin(a)*q*1.3)),(1.,.97,.93),max(1,int(q)),cv2.LINE_AA)
    to=(np.sin(c.x*np.pi/2.3)*np.sin(c.y*np.pi/2.3))*.012;T=T*(1+to[...,None])*(1.05-.35*np.clip(((c.x/W-.5)/.78)**2+((c.y/H-.55)/.8)**2-.25,0,1))[...,None];ecrit(v,'peinture',T)
if __name__=='__main__':
    for n in sys.argv[2:]:globals()[n](sys.argv[1])

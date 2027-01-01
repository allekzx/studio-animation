# six directions artistiques de nuit pour « Le GPS a peur » : python3 gps_post.py univers style  (lit g_*, écrit d_<style>_<plan>.png)
import rendus_post as Z,numpy as np,cv2,sys,inspect
from rendus_post import G,hx,SM,mix,bruit,bords,degrade,sat,remap,disque,etoile
X3=lambda a:a[...,None]
def charge(v,n):
    c=Z.C();rd=lambda q:cv2.imread(f'g_{v}_{n}_{q}.png').astype(np.float32)/255
    c.n=n;c.alb=rd('coul');c.bea=rd('beaute');c.lis=c.bea;c.nor=rd('nor')[...,::-1]*2-1;p=cv2.imread(f'g_{v}_{n}_pro.png').astype(np.float32);c.dep=(p[...,2]+p[...,1]/255)/255*16;c.per=(p[...,0]>127).astype(np.float32);o=rd('obj');c.obj=o;c.lum=(o[...,0]>.9).astype(np.float32);c.ch=((o[...,0]>.3)&(o[...,0]<.9)).astype(np.float32);c.ciel=(o.sum(2)<.01).astype(np.float32);c.H,c.W=c.ciel.shape;c.u=c.W/1100;c.y,c.x=np.mgrid[0:c.H,0:c.W].astype(np.float32);c.dep=np.where(c.ciel>0,16,c.dep);c.R=np.random.default_rng(3)
    c.k=np.where(c.lum+c.ciel>0,1,rd('cle')[...,0]);c.r=rd('contre')[...,0]*(1-c.lum)*(1-c.ciel);c.int_=np.clip(c.ch+c.per,0,1) if n=='maison' else np.zeros_like(c.k);c.dehors=(c.dep>1.0)*1. if n=='maison' else np.ones_like(c.k)
    return c
LU={'volant':('#93d2f4',1.14,'#39458c',.78,'#ff6a3c'),'maison':('#93a8e6',.92,'#2b3678',.80,'#bcd4ff'),'cuisine':('#fff0d6',1.05,'#a77aa0',.88,'#e2f2ff')}
def eclaire(c,A,s,ton=None):
    L=ton or LU;a,ka,b,kb,rm=L[c.n];l=mix(hx(b)*kb,hx(a)*ka,X3(s))
    if c.n=='maison':a2,k2,b2,q2,_=L['cuisine'];l=mix(l,mix(hx(b2)*q2,hx(a2)*k2,X3(s)),X3(c.int_))
    l=np.where(X3(c.lum+c.ciel)>0,1,l);return np.clip(A*l,0,1.2),hx(rm)
def ciel(c,*h):
    s=degrade(c,*h).astype(np.float32).copy();return s
def bokeh(c,I,n,r0,r1,m,co=('#ff8a4a','#ffd27a','#6ac8ff','#ff5a6a'),sd=7,net=.8):
    r=np.random.default_rng(sd);o=np.zeros((c.H,c.W,3),np.float32)
    for _ in range(n):
        t=np.zeros((c.H,c.W),np.float32);q=r.uniform(r0,r1)*c.u;x,y=r.uniform(0,c.W),r.uniform(.12,.42)*c.H;cv2.circle(t,(int(x),int(y)),int(q),1.,-1,cv2.LINE_AA);cv2.circle(t,(int(x),int(y)),int(q),1.6,max(1,int(q*.10)),cv2.LINE_AA);o+=X3(G(t,net*c.u))*hx(co[r.integers(len(co))])*r.uniform(.35,.8)
    return 1-(1-np.clip(I,0,1))*(1-np.clip(o*X3(m),0,1))
def gouttes(c,n=150,r0=3,r1=13,sd=5,tr=.35):   # gouttes sur le pare-brise : masque, normales, coulures
    r=np.random.default_rng(sd);m=np.zeros((c.H,c.W),np.float32);hy=m.copy();hx_=m.copy()
    for _ in range(n):
        x,y=r.uniform(0,c.W),r.uniform(0,c.H);q=(r0+(r1-r0)*r.random()**2.6)*c.u
        if c.n=='volant' and (x/c.W-.5)**2/.07+(y/c.H-.36)**2/.045<1 and q>5*c.u:continue
        L=q*r.uniform(4,14) if r.random()<tr*(q>6*c.u) else 0
        a,b=int(max(0,y-L-2*q)),int(min(c.H,y+2*q));d,e=int(max(0,x-2*q)),int(min(c.W,x+2*q))
        if b<=a or e<=d:continue
        yy,xx=np.mgrid[a:b,d:e].astype(np.float32);u_=(xx-x)/q;w=(yy-y)/(q*1.15);k=np.sqrt(u_**2+w**2);z=k<1;hx_[a:b,d:e]=np.where(z,u_,hx_[a:b,d:e]);hy[a:b,d:e]=np.where(z,w,hy[a:b,d:e]);M=np.clip((1-k)*q,0,1)
        if L:t=np.clip((y-yy)/L,0,1);ww=q*.42*(1-t*.7);z2=(yy<y)*np.clip(ww-np.abs(xx-x-np.sin(yy/(18*c.u))*1.6*c.u),0,1);hx_[a:b,d:e]=np.where((z2>0)&~z,(xx-x)/np.maximum(ww,.5),hx_[a:b,d:e]);M=np.maximum(M,z2*.75)
        m[a:b,d:e]=np.maximum(m[a:b,d:e],M)
    return m*(c.dehors if c.n=='maison' else 1),hx_,hy
def eau(c,I,force=1.,**k):
    m,a,b=gouttes(c,**k);J=np.stack([remap(I[...,i],-a*34*c.u,-b*34*c.u,c) for i in range(3)],2);J=J*(1-X3(np.clip(-b,0,1))*.35)+X3(np.clip(b-.35,0,1))*.35;h=np.clip(1-np.hypot(a+.35,b+.40)/.26,0,1);J=1-(1-np.clip(J,0,1))*(1-X3(h)*.95);return mix(I,J,X3(m*force))
def pluie(c,n,L,ep,an=.14,sd=2,flou=.5):
    r=np.random.default_rng(sd);f=np.zeros((c.H,c.W),np.float32)
    for _ in range(n):x,y=r.uniform(-.1,1.1)*c.W,r.uniform(-.1,1)*c.H;l=L*c.u*r.uniform(.5,1.3);cv2.line(f,(int(x*8),int(y*8)),(int((x-an*l)*8),int((y+l)*8)),float(r.uniform(.35,1)),max(1,int(ep*c.u)),cv2.LINE_AA,3)
    return G(f,flou*c.u)*(1-c.int_*.9)
CA=None
def reflet(c,I,g=.42,net=2.):   # la carte se reflète dans le pare-brise, avec les deux points
    if c.n!='volant':return I
    q=cv2.imread('carte.png').astype(np.float32)/255;q=q[:770,::-1];h,w=q.shape[:2];x0,y0=-.06*c.W,.655*c.H;W,H=.66*c.W,.36*c.H;M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32([[x0+.06*W,y0],[x0+W*.98,y0+.05*H],[x0+W*1.06,y0+H],[x0,y0+H]]));o=cv2.warpPerspective(q,M,(c.W,c.H),flags=cv2.INTER_AREA);o=np.clip((o-hx('#16233f'))*1.35,0,1);o=G(o,net*c.u)+G(o,16*c.u)*.5;return 1-(1-np.clip(I,0,1))*(1-np.clip(o*g*2,0,1)*X3(1-.55*c.per))
def halo(c,I,s1=34,s2=9,g=.9,co='#ffc27a'):
    if c.n=='volant':
        d=np.exp(-(((c.x/c.W+.02)/.42)**2+((c.y/c.H-.84)/.20)**2));return 1-(1-np.clip(I,0,1))*(1-X3(d)*hx('#3aa8ff')*.45*g)
    l=c.lum*(c.dep>1.0) if c.n=='maison' else c.lum;w=np.clip(l+c.ch*.35,0,1);h=G(w,s1*c.u)+G(w,s2*c.u)*.5;I=1-(1-np.clip(I,0,1))*(1-np.clip(X3(h),0,1)*hx(co)*.75*g)
    if c.n=='maison':p=G(c.lum*(c.dep<1.0),30*c.u);I=1-(1-I)*(1-X3(np.clip(p,0,1))*hx('#3a9cff')*.28*g)
    return I
vign=lambda c,a=.42:X3(1.03-a*np.clip(((c.x/c.W-.5)/.72)**2+((c.y/c.H-.5)/.74)**2-.22,0,1))
def fin(c,I,net=1):
    if c.n=='maison' and net:m=X3(G(c.lum*(c.dep<1.0),.5*c.u));I=I*(1-m)+np.clip(c.alb*1.12,0,1)*m
    if c.n=='cuisine':
        p=G(pluie(c,420,60,1.5,.10,sd=8)*c.ciel,.3);I=mix(I,hx('#a9c2ff'),X3(p)*.55);l=c.lum*(c.dep>.5*(c.dep[c.lum>0].min()+c.dep[c.lum>0].max()));g=G(l,46*c.u)*2.2+G(l,16*c.u)*1.2+G(l,5*c.u)*.8;I=1-(1-np.clip(I,0,1))*(1-X3(np.clip(g,0,1))*hx('#fff1c4'))
    return I
def sombre(c,I,f=.58):
    if c.n!='volant':return I
    d=np.exp(-(((c.x/c.W+.05)/.75)**2+((c.y/c.H-.80)/.42)**2));return I*X3(np.where(c.per>0,1,f+(1.05-f)*d*(1-c.ciel)))
ec=lambda c,s,I:cv2.imwrite(f'd_{s}_{c.n}.png',(np.clip(I,0,1)*255).astype(np.uint8))
def yeux(c,I,A,g=.5):return I   # réservé
# 1. dessin animé télé, version nuit
def tele(c):
    u=c.u;A=np.clip(sat(cv2.bilateralFilter(c.alb,0,.05,2.4*u),1.18)*1.10+.04,0,1);A=np.where(X3(c.ciel)>0,ciel(c,'#1a1550','#33308a','#6a4aa8'),A);k=G(c.k,2.6*u);I,rm=eclaire(c,A,SM(k,.25,.29));I=mix(I,np.clip(I*1.14+.03,0,1),X3(SM(k,.80,.83)*c.per)*.8);I=mix(I,np.clip(A*.55+rm*.62,0,1),X3(SM(G(c.r,1.4*u),.42,.47))*.92)
    I=sombre(c,I);I=halo(c,I,40,10,.8);e,ei=bords(c,1.3,.42);tp=np.clip(G(e*c.per,1.3*u)*3.1-.6,0,1);ti=np.clip(G(ei*c.per*(1-e),.8*u)*1.8-.5,0,1)*.6;sil=np.clip(1.5-np.abs(G(c.per,2.5*u)-.42)*4.2,0,1);tf=np.clip(G(np.maximum(e,ei*.7)*(1-c.per),.95*u)*1.9-.35,0,1);I=mix(I,I*.45,X3(ti));I=mix(I,hx('#140d33'),X3(tf)*.85);I=mix(I,hx('#140a2e'),X3(np.clip(np.maximum(tp,sil),0,1)));I=reflet(c,I)
    if c.n!='cuisine':
        m,a,b=gouttes(c,95,5,15);I=mix(I,np.clip(I*.6+hx('#9fd0ff')*.45,0,1),X3(SM(m,.3,.7))*.75);I=mix(I,np.ones(3),X3(np.clip(1.3-np.hypot(a+.3,b+.35)/.20,0,1)*(m>.4))*.95)
    return fin(c,I)*vign(c,.25)
# 2. graphisme années 50 : papier découpé, palette courte, pluie en traits droits
def cinquante(c):
    u=c.u;pal=np.stack([hx(h) for h in('#f6e7c8','#f0a73a','#e4573a','#1e7a78','#14304c','#9cc9b6','#f2bd9e','#6a2440','#3a2230','#4a78a8')]);a=cv2.bilateralFilter(c.alb,0,.10,5*u);a=cv2.medianBlur((np.clip(a,0,1)*255).astype(np.uint8),2*int(2*u)+1).astype(np.float32)/255;d=((a[:,:,None]-pal[None,None])**2*np.array([.8,1,1.1])).sum(3);w=np.exp(-d/.010);w/=w.sum(2,keepdims=True)+1e-9;P=(w@pal).astype(np.float32);det=np.clip(np.abs(a-P).mean(2)*6-.35,0,1)*c.per;P=mix(P,a,X3(.15+.7*det))
    ci=np.ones((c.H,c.W,3),np.float32)*hx('#16264a')
    for x,y,q,h in((.1,.06,.42,'#1c3462'),(.72,.20,.46,'#223f74')):ci=mix(ci,hx(h),disque(c,x,y,q))
    if c.n=='maison':ci=mix(ci,hx('#f6e0a8'),disque(c,.86,.085,.075))
    P=np.where(X3(c.ciel)>0,ci,P);k=G(c.k,4*u);se=(bruit(c,1.5)*.09+bruit(c,5)*.06)*(1-.62*c.per);T={'volant':('#a8dfe6',1.10,'#2c4a86',.86,'#ff7a3a'),'maison':('#8fb0d8',.95,'#2a4684',.82,'#cfe0ff'),'cuisine':('#fff3da',1.06,'#b06a72',.90,'#dff4ee')};I,rm=eclaire(c,P,SM(k+se,.28,.35),T);I=mix(I,rm*np.ones_like(I),X3(SM(G(c.r,2.2*u)+se*.6,.50,.56)*(c.per if c.n=='maison' else 1))*.80);I=sombre(c,I,.72)
    if c.n!='cuisine':t=pluie(c,70,150,3.2,.16,flou=.3);I=mix(I,hx('#cfe6ea'),X3(t*(c.dehors if c.n=='maison' else .55+.45*(1-c.per)))*.80)
    I=reflet(c,I,.5,.8);e,_=bords(c,1.1,.7);I=mix(I,I*.60,X3(np.clip(G(e*c.per,.9*u)*1.5-.3,0,1))*.55);J=I.copy();J[...,2]=remap(I[...,2],np.full_like(k,2*u),np.full_like(k,-1.3*u),c);I=J*(1+X3(bruit(c,1.)*.032+bruit(c,2.6)*.026+bruit(c,60)*.02));return mix(fin(c,I),hx('#f6e7c8'),X3(SM(bruit(c,1.3)+bruit(c,14)*.7,3.1,3.5))*.40)
# 3. anime de nuit : trait fin, lumières floues, éclats
def anime(c):
    u=c.u;A=cv2.bilateralFilter(c.alb,0,.10,3*u);A=np.clip(sat(A,1.25)*1.10+.03,0,1);A=np.where(X3(c.ciel)>0,ciel(c,'#0a1038','#1c2a78','#5a3a9a','#b0509a'),A);k=G(c.k,2.8*u);T={'volant':('#86ccff',1.20,'#3a3a9c',.80,'#ff5a8a'),'maison':('#8c9cf4',.95,'#2e2c86',.85,'#ff9ad0'),'cuisine':('#fff2dc',1.08,'#9a78b8',.90,'#bfe8ff')};I,rm=eclaire(c,A,SM(k,.33,.35),T);I=mix(I*.0+I,I*np.array([.90,.82,.88]),X3((1-SM(k,.09,.11))*c.per));gr=np.clip(c.y/c.H,0,1);I=np.where(X3(c.per)>0,I,I*X3(1.08-.30*gr));I=mix(I,np.clip(A*.5+rm*.75,0,1),X3(SM(G(c.r,1.2*u),.52,.55))*.95)
    hv=SM(c.nor[...,1]*.8+c.nor[...,2]*.3,.88,.90)*(c.alb.max(2)<.42)*c.per*SM(k,.3,.4);I=mix(I,np.clip(I*1.6+.10,0,1),X3(G(hv,.8*u))*.55)
    I=sombre(c,I,.52)
    if c.n=='volant':I=bokeh(c,I,16,14,46,c.ciel)
    if c.n=='maison':I=bokeh(c,I,10,8,30,c.ciel,sd=9)
    I=halo(c,I,60,14,1.15,'#ffb07a');e,ei=bords(c,.9);t=np.clip(G(np.maximum(e,ei*.8),.75*u)*1.8-.35,0,1);I=mix(I,np.clip(A*np.array([.34,.18,.24]),0,1)*.7,X3(t)*(.55+.37*X3(c.per)));I=reflet(c,I,.55,1.4)
    if c.n!='cuisine':I=eau(c,I,.95,n=170,r0=3,r1=15);I=1-(1-np.clip(I,0,1))*(1-X3(pluie(c,110,90,1.4)*(c.dehors if c.n=='maison' else .4))*hx('#a8c8ff')*.5)
    b=G(np.clip(I-.72,0,1),26*u);I=I+b*.9;return fin(c,I)*vign(c,.30)
# 4. conte gothique image par image
def stop(c):
    u=c.u;I=np.where(X3(c.ciel)>0,ciel(c,'#0c1a22','#1c3a40','#4a6a62'),c.bea);li=np.clip(I,0,1)**2.2;d=c.dep;f0={'volant':float(np.median(d[c.per>0])),'maison':.72,'cuisine':float(np.median(d[c.per>0]))}[c.n];cc=np.clip((d-f0-(.30 if c.n!='maison' else 7))/(1.6 if c.n!='maison' else 9),0,1);out=li*1.;po=(1+2*(li.max(2)>.7)).astype(np.float32);B=[li];
    for r in(4,9,15):q=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(r*u)+1,)*2).astype(np.float32);m=(cc>.02).astype(np.float32)*po;a=cv2.filter2D((li*X3(m)).astype(np.float32),-1,q);N=cv2.filter2D(m,-1,q);B.append(np.where(X3(N)>.5,a/np.maximum(X3(N),1e-3),li))
    out=sum(b*X3(np.clip(1-np.abs(cc*3-i),0,1)) for i,b in enumerate(B));I=np.clip(out,0,1.5)**(1/2.2);L=I.mean(2,keepdims=True);ws=np.clip(c.int_+c.ch,0,1) if c.n=='maison' else np.zeros_like(c.k);co={'volant':np.array([.86,1.04,.80]),'maison':np.array([.90,1.02,.78]),'cuisine':np.array([.70,.98,1.04])}[c.n];J=mix(L,I,.60)*co;J=mix(J,I*np.array([.72,.96,1.08]),X3(G(ws,1*u)));J=mix(J,J*J*(3-2*J),.55);J=halo(c,J,46,10,.9,'#f0b060');J=reflet(c,J,.45,2.6)
    if c.n=='maison':bm=np.clip((c.y/c.H-.40)/.25,0,1)*np.clip((d-2)/4,0,.7)*(1+.3*bruit(c,60));J=mix(J,hx('#6f9490'),X3(np.clip(bm,0,.75)))
    if c.n!='cuisine':J=eau(c,J,1.,n=230,r0=3,r1=17)
    J=fin(c,J,0)
    return J*vign(c,.62)*1.06+X3(.014*bruit(c,.7))
# 5. comics noir : masses d'encre, deux couleurs par lieu
def bd(c):
    u=c.u;g=(c.alb*np.array([.15,.50,.35])).sum(2);R_=np.clip((c.alb[...,2]-np.maximum(c.alb[...,1],c.alb[...,0]))*4.4-1.05,0,1);k=G(c.k,1.4*u);k=np.where(c.per>0,np.clip(k*1.22,0,1),k);F_=np.clip((c.alb[...,0]-c.alb[...,2])*5-.1,0,1)*c.per;pas=8.5*u;a=np.radians(25);U=(c.x*np.cos(a)+c.y*np.sin(a))/pas;W_=(-c.x*np.sin(a)+c.y*np.cos(a))/pas;dd=np.hypot(U%1-.5,W_%1-.5);aa=1/pas
    def duo(cl,mo,fo,ac):t=np.clip(g*1.25,0,1);b=mix(hx(mo),hx(cl),X3(SM(t,.28,.72)));b=mix(hx(fo),b,X3(SM(t,.06,.30)));return mix(b,hx(ac),X3(R_)*.92)
    bl=duo('#e8f6fa','#58b4d8','#1c4f86','#f0442c');am=mix(duo('#fff2cc','#f6b23a','#b8481e','#e8301c'),mix(hx('#12324a'),hx('#2f8ea6'),X3(SM(g,.10,.40))),X3(F_));bl=mix(bl,duo('#8cc6e4','#3a86b8','#123a6c','#d8402f'),X3((1-c.int_)*(1-c.lum))) if c.n=='maison' else sombre(c,bl,.50);I=am if c.n=='cuisine' else mix(bl,am,X3(c.int_));en=hx('#0a0a18')
    demi=np.clip((.66-k)/.30,0,1)*(k<.66);pt=np.clip((np.sqrt(demi)*.66-dd)/aa+.5,0,1);I=mix(I,I*.34+en*.3,X3(pt)*.85);seu=.24 if c.n!='maison' else .17;nr=1-SM(k,seu,seu+.02);nr=np.maximum(nr,(1-SM(g,.27,.31))*c.per*(c.alb.max(2)<.46));nr*=(1-c.lum)*(1-c.ciel);h=np.abs(((c.x*.55+c.y*.84+2.5*bruit(c,26)*u)/(8.5*u))%1-.5)*2;ha=(h<.42)*(1-SM(k,seu+.02,seu+.16))*(1-c.lum)*(1-c.ciel);I=mix(I,en,X3(np.clip(nr+ha*.95,0,1)))
    I=np.where(X3(c.ciel)>0,mix(hx('#0a0f2c'),hx('#1c4f86'),X3(np.clip((np.sqrt(np.clip(c.y/c.H*1.3-.1,0,1))*.55-dd)/aa+.5,0,1))),I);I=mix(I,hx('#ff5a2a' if c.n=='volant' else '#ffffff'),X3(SM(G(c.r,1.1*u),.42,.47)*(c.per+.4*(1-c.per)))*.95);e,ei=bords(c,1.5,.36);E=np.clip(G(np.maximum(e,ei*.85),1.25*u)*2.4*np.clip(1+.5*bruit(c,16),.6,1.6)-.4,0,1);E=np.maximum(E,np.clip(1.4-np.abs(G(c.per,2.4*u)-.5)*3.6,0,1));E*=1-nr*.0;I=mix(I,en,X3(E));
    bo=np.clip(G(e*nr,1.0*u)*1.8-.35,0,1)*c.per;I=mix(I,hx('#58b4d8' if c.n!='cuisine' else '#f6b23a'),X3(bo)*.75);I=reflet(c,I,.55,.8)
    if c.n!='cuisine':t=pluie(c,120,170,2.6,.20,flou=.25);I=mix(I,hx('#eaf8ff'),X3(SM(t,.3,.5)*(c.dehors if c.n=='maison' else 1-.6*c.per))*.85)
    return fin(c,I)*(1+X3(.025*bruit(c,.8)))
# 6. film peint : formes rondes, lumière faite de coups de brosse
src=inspect.getsource(Z.peinture).replace('c=charge(v)','c=v').replace("ecrit(v,'peinture',T)",'return T').replace('a=r.uniform(.8,2.);','a=1.70;').replace('np.cos(a)*q*1.3','np.cos(a)*q*7').replace('np.sin(a)*q*1.3','np.sin(a)*q*7').replace('max(1,int(q))','max(1,int(q*.22))').replace("degrade(c,'#141f4f','#3a4a94','#b0608c','#ffab62')","degrade(c,'#0c1840','#22347c','#5a4a94')").replace('range(85)',"range(0 if c.n=='cuisine' else 130)")
NS=dict(Z.__dict__);exec(src,NS)
def peinture(c):
    c.bea=np.clip(c.bea*(1.02 if c.n=='volant' else 1.25 if c.n=='maison' else 1.0)+.01,0,1);c.bea=reflet(c,halo(c,np.where(X3(c.ciel)>0,degrade(c,'#0c1840','#22347c','#5a4a94'),c.bea),50,12,1.),.55,1.5)
    if c.n=='volant':c.bea=bokeh(c,c.bea,10,16,40,c.ciel).astype(np.float32)
    c.bea=sombre(c,c.bea,.62)
    u0=c.u;c.u=u0*.80;T=NS['peinture'](c);c.u=u0;lm=c.lum*(c.dep<1.0) if c.n=='maison' else 0*c.k;m=X3(G(lm.astype(np.float32),.8*u0));return fin(c,T*(1-m)+c.bea*m,0)
ST={'E':tele,'F':cinquante,'H':anime,'I':stop,'K':bd,'A':peinture}
if __name__=='__main__':
    for n in sys.argv[2:] or('volant','maison','cuisine'):c=charge(sys.argv[1],n);ec(c,sys.argv[1],ST[sys.argv[1]](c))

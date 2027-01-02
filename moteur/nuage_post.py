# six directions artistiques de jour pour « Le nuage » : python3 nuage_post.py univers plans...  (lit n_*, écrit u_<univers>_<plan>.png)
import gps_post as P,numpy as np,cv2,sys
from rendus_post import G,hx,SM,mix,bruit,bords,degrade,sat,remap,disque
import rendus_post as Z
X3=P.X3
def charge(v,n):
    c=Z.C();rd=lambda q:cv2.imread(f'n_{v}_{n}_{q}.png').astype(np.float32)/255
    c.n='x';c.pl=n;c.alb=rd('coul');c.bea=rd('beaute');c.lis=c.bea;c.nor=rd('nor')[...,::-1]*2-1;p=cv2.imread(f'n_{v}_{n}_pro.png').astype(np.float32);c.dep=(p[...,2]+p[...,1]/255)/255*16;c.per=(p[...,0]>127).astype(np.float32);o=rd('obj');c.obj=o;c.lum=(o[...,0]>.9).astype(np.float32);c.nua=((o[...,0]>.3)&(o[...,0]<.9)).astype(np.float32);c.ciel=(o.sum(2)<.01).astype(np.float32);c.H,c.W=c.ciel.shape;c.u=c.W/1100;c.y,c.x=np.mgrid[0:c.H,0:c.W].astype(np.float32);c.R=np.random.default_rng(3)
    c.f0=float(np.median(c.dep[c.per>0]));c.ori=c.dep.copy();c.dep=np.where(c.ciel>0,16,c.dep);c.av=np.maximum(c.per,c.nua);c.fond=(1-c.av)*(1-c.lum)*(c.dep>c.f0*1.16);c.k=np.where(c.lum+c.ciel>0,1,rd('cle')[...,0]);c.r=rd('contre')[...,0]*(1-c.lum)*(1-c.ciel);c.sombre=.80 if n=='colere' else 1.;return c
def soleil(c,I,co,q=.085,x=.86,y=.075,h=.0):
    if c.pl=='colere':return I
    m=disque(c,x,y,q)*X3(c.ciel);return mix(I,hx(co),m)
def lumiere(c,A,s,cl,ka,om,kb):return np.clip(np.where(X3(c.lum+c.ciel)>0,A,A*mix(hx(om)*kb,hx(cl)*ka,X3(s))),0,1.2)
def eau(c,A,co='#4fb4f2',cl='#dff4ff'):   # gouttes et éclairs : couleur franche, cœur clair
    jaune=(c.alb[...,2]>c.alb[...,0]+.15);d=G(c.lum*(1-jaune),3.0*c.u);o=mix(hx(co),hx(cl),X3(SM(d,.55,.85)));return np.where(X3(c.lum*(1-jaune)*(c.alb[...,0]<.999))>0,o,A)
vign=P.vign
def contour(c,ep,co,I,fond=.6,int_=.55,et=1.5):
    u=c.u;e,ei=bords(c,et,.40);a=np.maximum(c.av,0);tp=np.clip(G(e*a,ep*u)*3.0-.55,0,1);ti=np.clip(G(ei*a*(1-e),.85*u)*1.8-.45,0,1);sil=np.clip(1.5-np.abs(G(a,2.4*u)-.42)*4.2,0,1)*(1-c.lum);tf=np.clip(G(np.maximum(e,ei*.6)*(1-a),.95*u)*1.9-.35,0,1);I=mix(I,I*.5,X3(ti)*int_);I=mix(I,hx(co),X3(tf)*fond);return mix(I,hx(co),X3(np.clip(np.maximum(tp,sil),0,1)))
# 1. dessin animé télé : bonbon, aplats, gros trait
def tele(c):
    u=c.u;A=np.clip(sat(cv2.bilateralFilter(c.alb,0,.05,2.4*u),1.22)*1.10+.05,0,1);A=mix(A,np.clip(mix(A,hx('#bfe6ff'),.34)+.03,0,1),X3(c.fond));A=np.where(X3(c.ciel)>0,degrade(c,'#3fa9f2','#86d2fb','#d8f4ff'),A);A=soleil(c,A,'#fff0a0',.15);A=soleil(c,A,'#ffdc3c',.11);A=eau(c,A);k=G(c.k,2.8*u);I=lumiere(c,A,SM(k,.26,.30),'#fff8e8',1.05,'#b0a0e0',.86)*c.sombre**.6;I=mix(I,np.clip(I*1.12+.04,0,1),X3(SM(G(c.r,1.5*u),.45,.5)*c.av)*.9);return contour(c,1.35,'#2a1744',I,.55)*vign(c,.12)
# 2. graphisme années 50 : papier découpé, palette courte
def cinquante(c):
    u=c.u;pal=np.stack([hx(h) for h in('#f6e7c8','#f2ab3c','#e4573a','#1e7a78','#173a58','#9fd0c0','#f2bd9e','#7a2a40','#3a2230','#7fb2c4','#8fae4a')]);a=cv2.bilateralFilter(c.alb,0,.10,5*u);a=cv2.medianBlur((np.clip(a,0,1)*255).astype(np.uint8),2*int(2*u)+1).astype(np.float32)/255;d=((a[:,:,None]-pal[None,None])**2*np.array([.8,1,1.1])).sum(3);w=np.exp(-d/.010);w/=w.sum(2,keepdims=True)+1e-9;Q=(w@pal).astype(np.float32);det=np.clip(np.abs(a-Q).mean(2)*6-.35,0,1)*c.per;Q=mix(Q,a,X3(.15+.7*det));nu={'arret':'#c4cfd0','colere':'#4a5a72','mignon':'#fbf4e2'}[c.pl];Q=np.where(X3(c.nua)>0,np.where(X3(a.mean(2)<.24)>0,hx('#3a2230'),np.where(X3(a[...,2]-a[...,0]>.14)>0,hx('#e88a7a'),hx(nu))),Q);Q=mix(Q,mix(Q,hx('#f6e7c8'),.30),X3(c.fond))
    ci=np.ones((c.H,c.W,3),np.float32)*hx('#f3dfae' if c.pl!='colere' else '#9fb8b0')
    for x,y,q,h in((.86,.09,.50,'#f6d891'),(.86,.09,.33,'#f4c868')):
        if c.pl!='colere':ci=mix(ci,hx(h),disque(c,x,y,q))
    if c.pl!='colere':ci=mix(ci,hx('#e4573a'),disque(c,.86,.09,.14))
    Q=np.where(X3(c.ciel)>0,ci,Q);Q=eau(c,Q,'#1e7a78','#1e7a78');k=G(c.k,4*u);se=(bruit(c,1.5)*.09+bruit(c,5)*.06)*(1-.62*c.av);I=lumiere(c,Q,SM(k+se,.28,.35),'#fffaf0',1.04,'#a88a94',.84);e,_=bords(c,1.1,.7);I=mix(I,I*.55,X3(np.clip(G(e*c.av,.9*u)*1.5-.3,0,1))*.6);J=I.copy();J[...,2]=remap(I[...,2],np.full_like(k,2*u),np.full_like(k,-1.3*u),c);I=J*(1+X3(bruit(c,1.)*.030+bruit(c,2.6)*.024+bruit(c,60)*.018));return mix(I,hx('#f6e7c8'),X3(SM(bruit(c,1.3)+bruit(c,14)*.7,3.0,3.4))*.45)
# 3. BD gros nez : encre au pinceau, couleurs franches
def gros(c):
    u=c.u;A=cv2.bilateralFilter(c.alb,0,.10,4*u);A=np.clip(sat(A,1.45)*1.10+.03,0,1);F_={'arret':'#a8dcf4','colere':'#8f9fe0','mignon':'#ffe08a'}[c.pl];g=A.mean(2,keepdims=True);A=mix(A,mix(A,hx(F_),.55),X3(c.fond*(1 if c.pl!='arret' else .7)));A=np.where(X3(c.ciel)>0,mix(hx({'arret':'#5cc0f0','colere':'#5a62b8','mignon':'#ffcf4a'}[c.pl]),hx('#ffffff'),X3(np.clip(c.y/c.H*1.1-.05,0,.55))),A);A=soleil(c,A,'#ffe23a',.10) if c.pl=='arret' else A;A=eau(c,A,'#3a9cf0','#e6f6ff');k=G(c.k,2.6*u);I=lumiere(c,A,SM(k,.25,.27),'#ffffff',1.0,'#c08a9c',.90)
    if c.pl=='colere':   # lignes de vitesse
        a=np.arctan2(c.y-.50*c.H,c.x-.5*c.W);r=np.random.default_rng(5);t=r.random(90)**2;q=t[((a/(2*np.pi)+.5)*90).astype(int)%90];I=mix(I,np.ones(3),X3((q>.45)*(c.ciel+c.fond*.5)*np.clip(np.hypot((c.x/c.W-.5)*1.1,(c.y/c.H-.5)*1.3)*2.2-.55,0,1))*.5)
    vr=np.clip(1+.38*bruit(c,26),.6,1.55);e,ei=bords(c,1.6,.32);a=c.av;t=np.clip(G(np.maximum(e,ei*.85)*a,1.35*u)*2.7*vr-.5,0,1);sil=np.clip(1.55-np.abs(G(a,3.0*u)-.44)*3.7,0,1)*(1-c.lum);tf=np.clip(G(np.maximum(e,ei*.6)*(1-a),.95*u)*2.0-.35,0,1);I=mix(I,hx('#141026'),X3(tf)*.80);return mix(I,hx('#0d0a16'),X3(np.clip(np.maximum(t,sil),0,1)))
# 4. anime d'été : trait fin, ciel profond, lumière qui déborde
def anime(c):
    u=c.u;A=cv2.bilateralFilter(c.alb,0,.10,3*u);A=np.clip(sat(A,1.20)*1.10+.03,0,1);ci=degrade(c,'#1f6fe0','#4fa8f6','#a8e0ff','#eafaff');A=np.where(X3(c.ciel)>0,ci,mix(A,A*np.array([1.06,1.02,.94])+np.array([.05,.03,0]),X3(c.fond)));A=eau(c,A,'#8fd4ff','#ffffff');k=G(c.k,2.2*u);I=lumiere(c,A,SM(k,.33,.35),'#fff6e0',1.08,'#8a86d8',.88);I=mix(I,np.clip(A*.6+hx('#fff3c8')*.6,0,1),X3(SM(G(c.r,1.2*u),.50,.53)*c.av)*.9);ds=np.hypot(c.x/c.W-.92,(c.y/c.H-.02)*1.6);s_=np.exp(-(ds/.34)**2)*.85+np.exp(-(ds/.9)**2)*.14;s_=s_ if c.pl!='colere' else s_*.25
    ex=(1-c.av)*SM(c.dep,c.f0*1.25,c.f0*1.8)*(1-c.ciel);I=mix(I,np.stack([G(I[...,i],3.2*u) for i in range(3)],2),X3(G(ex,2*u)));e,ei=bords(c,.9);t=np.clip(G(np.maximum(e,ei*.8),.75*u)*1.8-.35,0,1)*(1-ex*.7);I=mix(I,np.clip(A*np.array([.40,.24,.26]),0,1)*.75,X3(t)*(.50+.42*X3(c.av)));I=1-(1-np.clip(I,0,1))*(1-X3(np.clip(s_,0,1))*hx('#fff0c0'));b=np.stack([G(np.clip(I[...,i]-.78,0,1),24*u) for i in range(3)],2)
    return np.clip((I+b*.8)*(1 if c.pl!='colere' else np.array([.95,.88,.86])),0,1)*vign(c,.15)
def bokeh(c,li,f,force,rs=(4,9,15)):
    cc=np.clip((c.dep-f*1.10)/(f*.9),0,1)*(1-c.av)*force;B=[li]
    for r in rs:
        q=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(r*c.u)+1,)*2).astype(np.float32);m=((cc>.02)*1.).astype(np.float32);a=cv2.filter2D((li*X3(m)).astype(np.float32),-1,q);N=cv2.filter2D(m,-1,q);B.append(np.where(X3(N)>.5,a/np.maximum(X3(N),1e-3),li))
    return sum(b*X3(np.clip(1-np.abs(cc*3-i),0,1)) for i,b in enumerate(B))
# 5. marionnettes en feutre, décor en carton peint
def stop(c):
    u=c.u;ci=degrade(c,'#4f9cc4','#96cbd4','#f2e2b4')*(1+X3(bruit(c,2)*.02+bruit(c,60)*.022));ci=soleil(c,ci,'#f6e2a0',.13);ci=soleil(c,ci,'#eeb848',.10);I=np.where(X3(c.ciel)>0,ci,c.bea);I=eau(c,I,'#8ac4dc','#eefaff');fe=X3(c.nua)*(bruit(c,1.2)*.016+bruit(c,4)*.014)[...,None];I=np.clip(I+fe,0,1);out=bokeh(c,np.clip(I,0,1)**2.2,c.f0,1.)
    I=np.clip(out,0,1)**(1/2.2);J=mix(I.mean(2,keepdims=True),I,.86)*np.array([.84,.99,1.08]);J=mix(J,J*J*(3-2*J),.5);l=c.x/c.W*.7+(1-c.y/c.H)*.5;J=J*(.86+.26*X3(np.clip(l,0,1)));return np.clip(J*1.06*c.sombre**.5,0,1)*vign(c,.42)+X3(.013*bruit(c,.7))
# 6. grand film d'animation 3D
def film(c):
    u=c.u;I=np.where(X3(c.ciel)>0,degrade(c,'#3f9cf0','#8fd0fb','#e4f6ff'),c.bea);I=eau(c,I,'#9fdcff','#ffffff');li=np.clip(I,0,1)**2.2;li=bokeh(c,li,c.f0,1.,(5,12,20));I=np.clip(li,0,1)**(1/2.2);I=sat(I,1.14);I=mix(I,I*I*(3-2*I),.25);b=np.stack([G(np.clip(I[...,i]-.70,0,1),30*u) for i in range(3)],2);ds=np.hypot(c.x/c.W-.95,(c.y/c.H+.02)*1.6);s_=np.exp(-(ds/.34)**2)*(.70 if c.pl!='colere' else .15);I=1-(1-np.clip(I,0,1))*(1-np.clip(b*.9,0,1));I=1-(1-I)*(1-X3(s_)*hx('#fff0c4'));return I*(1 if c.pl!='colere' else np.array([.98,.90,.86]))*vign(c,.22)
ST={'E':tele,'F':cinquante,'G':gros,'H':anime,'I':stop,'A':film}
if __name__=='__main__':
    for n in sys.argv[2:] or('arret','colere','mignon'):c=charge(sys.argv[1],n);cv2.imwrite(f'u_{sys.argv[1]}_{n}.png',(np.clip(ST[sys.argv[1]](c),0,1)*255).astype(np.uint8))

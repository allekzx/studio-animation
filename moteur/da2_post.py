# Finitions des styles : peinture (coups de pinceau), gravure (hachures qui suivent la forme), camera (bande video)
import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
rd=lambda n:cv2.imread(n).astype(np.float32)/255
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def peinture(W=1800):
    I=rd('d2_peinture_img.png');N=rd('d2_peinture_nor.png');M=rd('d2_peinture_mas.png');H=I.shape[0];tete=G(M[...,2],W/300);corps=np.clip(M[...,1]+M[...,2],0,1)
    # couleurs : ombres froides, lumieres chaudes, saturation
    L=I.mean(2,keepdims=True);I=np.clip(L+(I-L)*1.22,0,1);I=I+np.array([.075,.03,-.01])*(1-L)**3*.9+np.array([-.05,.01,.06])*L**2*.5;I=np.clip(I,0,1);I+=.35*G(np.clip(I-.72,0,1),W/45)
    g=cv2.cvtColor(I.astype(np.float32),cv2.COLOR_BGR2GRAY)+.35*N[...,0]+.3*N[...,1]
    gx=cv2.Sobel(g,cv2.CV_32F,1,0);gy=cv2.Sobel(g,cv2.CV_32F,0,1);s=W/150;a=G(gx*gx,s);b=G(gy*gy,s);c=G(gx*gy,s);ang=.5*np.arctan2(2*c,a-b)+np.pi/2;fo=np.sqrt((a-b)**2+4*c*c);r=np.random.default_rng(5)
    fl=G(r.standard_normal((H,W)).astype(np.float32),W/14);fl=fl/fl.std()*.7+.9;k=np.clip(fo/(np.percentile(fo,60)+1e-9),0,1);vx=np.cos(ang)*k+np.cos(fl)*(1-k);vy=np.sin(ang)*k+np.sin(fl)*(1-k);ang=np.arctan2(vy,vx)
    T=G(I,W/90)*.8+np.array([.10,.14,.20])*.2;T=T.astype(np.float32);R=np.zeros((H,W),np.float32)
    for q,(rad,lon,pas,seuil,al) in enumerate(((W/26,3.6,W/44,0,.95),(W/54,4.6,W/96,.03,.95),(W/120,5,W/200,.05,.93),(W/300,5,W/400,.058,.9))):
        B=G(I,rad*.55).astype(np.float32);er=np.abs(B-T).mean(2);xs,ys=np.meshgrid(np.arange(0,W,pas),np.arange(0,H,pas));p=np.stack([xs.ravel(),ys.ravel()],1)+r.uniform(-.5,.5,(xs.size,2))*pas;p=np.clip(p,0,[W-1,H-1]);r.shuffle(p)
        for x,y in p:
            i,j=int(y),int(x);te=tete[i,j]
            if q==3 and te<.3 and r.random()<.55:continue
            if q==0 and te>.5:continue
            if er[i,j]<seuil*(1-.5*te):continue
            w=rad*r.uniform(.7,1.2)*(1-.25*te);n=int(4+lon);C=B[i,j]*r.uniform(.93,1.08)+r.normal(0,.012,3);pts=[(x,y)];px,py=x,y;d0=None
            for _ in range(n):
                t=ang[min(H-1,max(0,int(py))),min(W-1,max(0,int(px)))];d=np.array([np.cos(t),np.sin(t)])
                if d0 is not None and d@d0<0:d=-d
                if d0 is None and r.random()<.5:d=-d
                d0=d;px+=d[0]*w*.75;py+=d[1]*w*.75
                if not(0<=px<W and 0<=py<H) or np.abs(I[int(py),int(px)]-C).mean()>.13:break
                pts.append((px,py))
            if len(pts)<2:pts.append((x+w*.5,y+.5))
            pts=np.array(pts);t=np.gradient(pts,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-6;nr=np.stack([-t[:,1],t[:,0]],1);m=max(2,int(w/2.6));cv2.polylines(T,[np.int32(pts*8)],False,tuple(float(v) for v in C),max(1,int(w*.82)),cv2.LINE_AA,3)
            for e in range(m):
                o=(e/(m-1)-.5)*w*.92;v=C*(1+r.normal(0,.055));u=max(2,len(pts)-int(r.integers(0,2)));z=np.int32((pts[:u]+nr[:u]*o)*8);ep=max(1,int(w/m*1.0));cv2.polylines(T,[z],False,tuple(float(k) for k in np.clip(v,0,1.2)),ep,cv2.LINE_AA,3);cv2.polylines(R,[z],False,float(r.uniform(.2,1)),ep,cv2.LINE_AA,3)
    # yeux et bouches repris au pinceau fin
    d=G(tete*np.clip(np.abs(I-G(I,W/200)).mean(2)*16,0,1),W/900)[...,None]*.72;T=T*(1-d)+I*d
    # empatement : la matiere accroche la lumiere
    R=G(R,W/1800);ex=cv2.Sobel(R,cv2.CV_32F,1,1)*0+cv2.Sobel(R,cv2.CV_32F,1,0)*.7+cv2.Sobel(R,cv2.CV_32F,0,1)*.7;T=T*(1+np.clip(ex*.055,-.12,.16)[...,None]);y=np.arange(H)[:,None];x=np.arange(W)[None];to=(np.sin(x*np.pi/2.2)*np.sin(y*np.pi/2.2))*.012;T=T*(1+to[...,None])
    yy=(y/H-.47)/.75;xx=(x/W-.5)/.72;T*=(1-.55*np.clip(xx**2+yy**2-.25,0,1))[...,None];cv2.imwrite('d2_peinture.png',np.clip(T,0,1)*255)
def gravure(W=1800):
    I=rd('d2_gravure_img.png');N=rd('d2_gravure_nor.png')[...,::-1]*2-1;P=cv2.imread('d2_gravure_pro.png').astype(np.float32);P=(P[...,2]+P[...,1]/255)/255*9;M=rd('d2_gravure_mas.png');H=I.shape[0];rouge=M[...,2]>.5;corps=(M[...,1]>.5)|rouge
    L=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY);L=np.clip(L,0,1)**(1/1.25);L=G(L,W/1500);loc=G(L,W/22);L=np.clip(L+.35*(L-loc),0,1);L=np.where(corps,L,L*.86)
    y,x=np.mgrid[0:H,0:W].astype(np.float32);u=W/1800;n=G(N,3*u);ro=np.random.default_rng(3);ji=G(ro.standard_normal((H,W)).astype(np.float32),14*u);ji/=ji.std();fi=G(ro.standard_normal((H,W)).astype(np.float32),2.2*u);fi/=fi.std();tex=G(ro.standard_normal((H,W)).astype(np.float32),.8*u);tex/=tex.std()
    def tr(a,per,bomb,D,lo,hi):   # traits : l'epaisseur suit l'ombre, la courbe suit la forme
        ph=(x*np.sin(a)+y*np.cos(a))/(per*u)+bomb*(n[...,0]*np.sin(a+.5)-n[...,1]*np.cos(a))+.13*ji;d=np.abs((ph%1)-.5)*2;w=np.clip((D-lo)/(hi-lo),0,1);w=w*(1+.12*fi);return 1-np.clip((d-(1-w*.93))*per*u*.5+.5,0,1)
    D=1-L;enc=np.ones((H,W),np.float32);enc*=tr(.12,8.6,2.6,D,.24,.95);enc*=tr(1.05,8.6,2.2,D,.5,1.05);enc*=tr(-.75,8.6,2.,D,.68,1.12);enc*=tr(1.6,7.4,1.5,D,.84,1.2)
    # noirs profonds entailles de blanc
    nb=1-tr(.12,8.6,2.6,1-D,.03,.8);enc=np.where(D>.93,np.minimum(enc,1-nb*.0),enc)
    # contours : profondeur, orientation, objets
    e=np.zeros((H,W),np.float32)
    for dx,dy in((1,0),(0,1),(1,1),(1,-1)):
        k=int(round(1.6*u));a=np.roll(P,(dy*k,dx*k),(0,1));b=np.roll(P,(-dy*k,-dx*k),(0,1));e=np.maximum(e,np.clip(np.abs(a+b-2*P)/(P*.018)-1,0,1));na=np.roll(N,(dy*k,dx*k),(0,1));e=np.maximum(e,.85*np.clip((1-(na*N).sum(2)/(np.linalg.norm(na,axis=2)*np.linalg.norm(N,axis=2)+1e-6)-.42)*3,0,1))
    m_=corps.astype(np.float32);e=np.maximum(e,(np.abs(G(m_,1.5*u)-.5)<.3)*1.);e=G(e,1.0*u);ep=np.clip(e*(1.5+.3*ji)*1.25-.1,0,1)
    gl=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY);ed=np.clip((np.abs(gl-G(gl,3.2*u))-.03)*11,0,1)*(M[...,1]>.5);sombre=(gl<G(gl,2.4*u));ep=np.maximum(ep,ed*sombre*1.)
    enc=enc*(1-ep);enc=np.clip((enc+.05*tex-.5)*2.4+.5,0,1);pap=np.array([.80,.90,.945],np.float32)*(1+.018*G(ro.standard_normal((H,W)).astype(np.float32),30*u)[...,None]*30*u*.2+.014*tex[...,None]);en=np.array([.085,.065,.07],np.float32);fond=pap.copy();fond[rouge]=np.array([.16,.13,.74])*(.94+.05*tex[rouge][:,None]);O=en*(1-enc[...,None])+fond*enc[...,None]
    # marge de planche et titre
    m=int(W*.045);C=pap.copy();C[m:H-m,m:W-m]=O[m:H-m,m:W-m];C=np.clip(C*255,0,255).astype(np.uint8);cv2.rectangle(C,(m,m),(W-m,H-m),(22,17,20),int(5*u));cv2.rectangle(C,(m-int(11*u),)*2,(W-m+int(11*u),H-m+int(11*u)),(22,17,20),max(1,int(2*u)));cv2.imwrite('d2_gravure.png',C)
def camera(W=1800):
    I=rd('d2_camera_img.png');H0,W0=I.shape[:2];w,h=540,675;r=np.random.default_rng(2);a=cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA)
    y,x=np.mgrid[0:h,0:w].astype(np.float32);X=(x/w-.5)*2;Y=(y/h-.5)*2;q=X*X*.8+Y*Y;f=1+.055*q;a=cv2.remap(a,((X*f/1.05)/2+.5)*w,((Y*f/1.05)/2+.5)*h,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    yc=cv2.cvtColor(a,cv2.COLOR_BGR2YCrCb);Yc=yc[...,0];cr=cv2.GaussianBlur(np.roll(yc[...,1:],5,1),(31,3),0);Yc=np.clip(Yc*1.22-.035,0,1)**.92;Yc=Yc+.5*(Yc-cv2.GaussianBlur(Yc,(0,0),1.6));Yc=cv2.GaussianBlur(Yc,(3,1),0);bl=cv2.GaussianBlur(np.clip(Yc-.8,0,1),(0,0),9);Yc=Yc+bl*.9
    # le bug : dans la cabine, une bande d'image vient d'une autre minute
    def dec(z,y0,y1,s,k):z[y0:y1]=np.roll(z[y0:y1],s,1)*k+z[y0:y1]*(1-k)
    for z in(Yc,):
        for y0,y1,s in((206,216,26),(216,233,-15),(252,257,38),(300,307,-22)):dec(z,y0,y1,s,.92)
    yy=np.arange(h)[:,None];band=np.exp(-((yy-566)/11.)**2);sh=(np.sin(yy*.9)*2+r.normal(0,1.1,(h,1)))*(.35+9*band);ix=np.clip(x+sh.astype(np.float32),0,w-1).astype(np.float32);Yc=cv2.remap(Yc.astype(np.float32),ix,y,cv2.INTER_LINEAR);Yc=Yc+band*(r.random((h,w))>.8)*.55
    no=r.normal(0,1,(h,w)).astype(np.float32);no=cv2.GaussianBlur(no,(5,1),0);Yc=np.clip(Yc+no*.052,0,1);yc[...,0]=Yc;yc[...,1:]=.5+(cr-.5)*.5;a=cv2.cvtColor(yc.astype(np.float32),cv2.COLOR_YCrCb2BGR);a=a*np.array([.93,1.05,.93])+np.array([.012,.028,.012]);H=int(W*1.25);O=cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);Y2=np.arange(H)[:,None];O*=(1-.17*(.5+.5*np.cos(Y2*2*np.pi/(H/(h/1.0)))))[...,None]
    yy=(np.arange(H)[:,None]/H-.5)*2;xx=(np.arange(W)[None]/W-.5)*2;O*=(1-.6*np.clip((xx**2+yy**2)/2-.18,0,1))[...,None]
    im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);import glob;fp=(glob.glob('/usr/share/fonts/**/DejaVuSansMono-Bold.ttf',recursive=True) or glob.glob('/usr/share/fonts/**/*Mono*Bold*.ttf',recursive=True))[0];F=ImageFont.truetype(fp,25);d.text((26,24),'CAM 04  4E ETAGE',font=F,fill=235);d.text((26,h-62),'30-12-2026',font=F,fill=235);d.text((w-26,h-62),'08:12:00',font=F,fill=235,anchor='ra');d.text((w-26,24),'REC',font=F,fill=235,anchor='ra');t=np.asarray(im).astype(np.float32)/255;om=cv2.GaussianBlur(np.roll(t,(2,2),(0,1)),(0,0),1.6);t=cv2.GaussianBlur(t,(3,1),0);T=cv2.resize(t,(W,H),interpolation=cv2.INTER_CUBIC)[...,None];Om=cv2.resize(om,(W,H))[...,None];O=O*(1-.75*np.clip(Om,0,1));O=O*(1-T)+np.array([.9,1.,.92])*T;cv2.circle(O,(int((w-92)*W/w),int(38*W/w)),int(7*W/w),(.12,.1,.95),-1,cv2.LINE_AA);cv2.imwrite('d2_camera.png',np.clip(O,0,1)*255)
def anime(W=1800):
    I=rd('d2_anime_img.png');H=I.shape[0];y,x=np.mgrid[0:H,0:W].astype(np.float32);X=x/W;Y=y/H;r=np.random.default_rng(4)
    # rais de lumiere depuis la cabine, halo, poussieres, etalonnage bleu et or
    cx,cy=.72*W,.30*H;a=np.arctan2(y-cy,x-cx);d=np.sqrt((x-cx)**2+(y-cy)**2)/W;ra=G(r.standard_normal((1,720)).astype(np.float32),5);ra=(ra-ra.min())/(ra.max()-ra.min());sh=ra[0][((a/(2*np.pi)%1)*719).astype(int)];sh=np.clip(sh-.42,0,1)*1.7*np.exp(-d*1.7)*np.clip(d*5,0,1);I=1-(1-I)*(1-(sh*.42)[...,None]*np.array([.35,.68,1.]))
    b=G(np.clip(I-.68,0,1),W/60)*1.1+G(np.clip(I-.74,0,1),W/18)*.9;I=1-(1-np.clip(I,0,1))*(1-np.clip(b,0,1)*.75)
    P=np.zeros((H,W),np.float32)
    for _ in range(150):
        q=r.random();cv2.circle(P,(int(r.integers(0,W)),int(r.integers(0,H))),int((1+q**5*13)*W/900),float((.9 if q<.8 else .28)*r.uniform(.3,1)),-1,cv2.LINE_AA)
    P=G(P,W/900);I=1-(1-I)*(1-P[...,None]*np.array([.45,.78,1.])*.62)
    L=I.mean(2,keepdims=True);I=I+np.array([.055,.008,-.015])*(1-L)**2+np.array([-.045,.0,.03])*L**2;g=np.clip((Y-.62)/.5,0,1)[...,None];I=I*(1-g*.38)+np.array([.32,.09,.12])*g*.2;I*=(1-.42*np.clip(((X-.5)/.75)**2+((Y-.48)/.72)**2-.28,0,1))[...,None];I+=r.normal(0,.008,(H,W,1));cv2.imwrite('d2_anime.png',np.clip(I,0,1)*255)
def maison(W=1800):
    I=rd('d2_maison_img.png');H=I.shape[0];Y=(np.arange(H)[:,None]/H).astype(np.float32);X=(np.arange(W)[None]/W).astype(np.float32);r=np.random.default_rng(4)
    b=G(np.clip(I-.7,0,1),W/70)*1.3+G(np.clip(I-.62,0,1),W/22)*.7;I=1-(1-np.clip(I,0,1))*(1-np.clip(b,0,1)*.7)
    # profondeur de champ de maquette : net au centre, flou en haut et en bas
    k=np.clip((np.abs(Y-.5)-.43)/.10,0,1)**1.4*np.ones((1,W),np.float32);k=np.maximum(k,np.clip((np.abs(X-.5)-.44)/.08,0,1)*.55*np.ones((H,1),np.float32));B1=G(I,W/420);B2=G(I,W/170);k=k[...,None];I=np.where(k<.5,I*(1-2*k)+B1*2*k,B1*(2-2*k)+B2*(2*k-1))
    L=I.mean(2,keepdims=True);I=L+(I-L)*1.14;I+=np.array([.03,.008,.0])*(1-L)**3;I*=(1-.5*np.clip(((X-.5)/.72)**2+((Y-.47)/.7)**2-.3,0,1))[...,None];I+=r.normal(0,.009,(H,W,1));cv2.imwrite('d2_maison.png',np.clip(I,0,1)*255)
if __name__=='__main__':
    for n in sys.argv[1:]:globals()[n](rd(f'd2_{n}_img.png').shape[1])

# finition du film : python3 f5_post.py dossier largeur i,i,i   (couches brutes de film5_shot.js)
import sys,os,json,cv2,numpy as np
sys.path.insert(0,'.');import rendus_post as Z
from rendus_post import G,hx,SM,mix,sat,C,etoile
from PIL import Image,ImageDraw,ImageFont
D,W_=sys.argv[1],int(sys.argv[2]);H_=round(W_*16/9);TL=json.load(open('tf5.json'));EV=TL['ev'];LI={l['id']:l for l in TL['lines']};cv2.setNumThreads(1)
P=ImageFont.truetype('Poppins-Bold.ttf',66);P2=ImageFont.truetype('Poppins-Bold.ttf',60);P1=ImageFont.truetype('Poppins-Bold.ttf',78);PB=ImageFont.truetype('Poppins-Bold.ttf',190)
def bloc(l,y,f=P,co=(255,255,255,255),bo=(48,22,54,255),ep=9,rot=0):
    im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im)
    for k,t in enumerate(l.split('|')):d.text((540,y+k*f.size*1.18),t,font=f,fill=co,anchor='mm',stroke_width=ep,stroke_fill=bo)
    if rot:im=im.rotate(rot,center=(540,y),resample=Image.BICUBIC)
    a=np.array(im).astype(np.float32)/255;return a[...,[2,1,0]],a[...,3:]
S=[('d0',"Il me demande|pardon…",0,1),('k0',"Quoi ?!",0,.36),('k0',"Elle m'aimait ?!",.36,1),('j1',"Oh… Il y a quelqu'un ?",0,1),('j2',"Les lettres|qu'on écrit…",0,1),('j3',"et qu'on n'ose pas|envoyer.",0,1),('j4',"Allez !",0,.30),('j4',"Ce soir, vous partez !",.30,1),('j5',"« Pour maman »…",0,1),('j6',"C'est mon écriture.",0,1),('j7',"Non.",0,.42),('j7',"Pas celle-là.",.42,1),('m0',"Jeanne ?",0,1),('j8',"J'ai…",0,.34),('j8',"du courrier pour toi.",.34,1)]
CA={}
def pose(I,t):
    def met(k,*a,g=1.,**q):
        if k not in CA:CA[k]=bloc(*a,**q)
        c,a_=CA[k];return I*(1-a_*g)+c*a_*g
    for id,tx,a,b in S:
        l=LI[id];d=l['end']-l['start'];u,v=l['start']+a*d-.03,(max(l['end'],l.get('sfin',0))+.28 if b==1 else l['start']+b*d);v=min([v]+[q['start']-.03 for q in LI.values() if q['start']>l['start']])
        if u<=t<v:I=met(tx,tx,1440)
    J_=(255,222,92,255)
    if EV['ville']+.35<=t<EV['veille']-.05:I=met('Q',"Qui envoie|ces lettres ?",300,f=P1,co=J_,g=min(1,(t-EV['ville']-.35)/.15))
    if EV['veille']<=t<EV['veille']+1.7:I=met('N',"La nuit d'avant…",250,f=P1,co=J_)
    if t>=EV['fin1']+1.45:I=met('F',"Et toi, tu l'enverrais|à qui ?",225,f=P1,co=J_,g=min(1,(t-EV['fin1']-1.45)/.2))
    if EV['planche']+.95<=t<EV['planche']+1.12:I=met('C',"CRAC !",1330,f=PB,co=(255,232,96,255),bo=(196,40,52,255),ep=20,rot=8)
    if EV['toque']-.40<=t<EV['toque']-.05:I=met('T',"toc toc",1660,f=P1,co=(255,255,255,255),rot=6)
    return I
r0=np.random.default_rng(12);FL=np.stack([r0.uniform(0,1,150),r0.uniform(0,1,150),r0.uniform(.35,1,150)**1.6,r0.uniform(0,6.28,150)],1);ET=r0.uniform(0,1,(34,3))
grain=None
def image(i):
    global grain
    t=i/15;fr=f'{D}/{i:04d}.raw';R4=np.fromfile(fr,np.uint8).reshape(4,H_,W_,4)[:,::-1].astype(np.float32)/255;c=C();c.alb=R4[0][...,2::-1].copy();c.nor=R4[1][...,:3]*2-1;c.r=R4[1][...,3].copy();b_=R4[2]*255;c.dep=(b_[...,0]+b_[...,1]/255)/255*16;c.per=(b_[...,2]>127).astype(np.float32);c.k=R4[2][...,3].copy();c.obj=R4[3][...,2::-1].copy();lu=c.obj[...,0];c.lum=(lu>.9).astype(np.float32);chaud=((lu>.6)&(lu<.9)).astype(np.float32);c.ciel=(c.obj.sum(2)<.001).astype(np.float32);c.r=c.r*(1-(lu>.6))*np.clip((c.per+.35),0,1);c.H,c.W=c.k.shape;u=c.u=c.W/1080;c.y,c.x=np.mgrid[0:c.H,0:c.W].astype(np.float32);c.dep=np.where(c.ciel>0,16,c.dep)
    A0=cv2.bilateralFilter(c.alb,0,.045,2.2*u);per=c.per[...,None];alb=np.clip(sat(A0,1.12)*1.10+.05,0,1)
    fo=mix(alb,hx('#a8c8f0'),.17);fo=np.clip(sat(fo,1.10)+.03,0,1);int_=G(chaud,10*u)>.15
    ci=Z.degrade(c,'#3a56b8','#7488e0','#f2b2d8','#ffe0c4').astype(np.float32).copy()
    for x,y,q in ET:etoile(ci,x*c.W,y*c.H*.45,(4+8*q)*u*(1+.25*np.sin(t*5+q*40)),(1,1,1),2,3*u)
    A=np.where(per>0,alb,np.where(c.ciel[...,None]>0,ci,fo));k=np.where((lu>.6)|(c.ciel>0),1,G(c.k,2.8*u))
    # deux tons d'ombre, bord adouci, lumière chaude au passage
    om=np.clip(A*np.array([.98,.74,.82]),0,1);o2=np.clip(A*np.array([.86,.58,.68]),0,1);s1=SM(k,.26,.30)[...,None];s2=SM(k,.045,.085)[...,None];I=mix(mix(o2,om,s2),A,s1);tr=np.exp(-((k-.31)/.035)**2)[...,None]*per;I=np.clip(I+tr*np.array([-.02,.02,.09])*.8,0,1)
    n=G(c.nor,3.6*u);hl=SM(n[...,1]*.55-n[...,0]*.5+n[...,2]*.45,.90,.915)*c.per*(k>.3)*(alb.max(2)<.985);I=mix(I,np.clip(A*1.06+.09,0,1),hl[...,None]*.45)
    rm=SM(G(c.r,1.4*u),.34,.40)*c.per;I=mix(I,np.clip(A*.9+np.array([.30,.24,.16]),0,1),rm[...,None]*.75)
    bas=np.clip(-n[...,1],0,1)*c.per;I=np.clip(I+bas[...,None]*np.array([.10,.05,.02])*.55,0,1)
    # chaleur de l'intérieur et halos des fenêtres
    w=int_*(1-c.per)*(1-c.lum);I=mix(I,np.clip(I*np.array([.86,.98,1.06]),0,1),w[...,None]*.8);g=G(cv2.resize(c.lum+chaud*.35,None,fx=.25,fy=.25),16*u);g=cv2.resize(g,(c.W,c.H));I=1-(1-I)*(1-np.clip(g,0,1)[...,None]*np.array([.18,.52,.95])*.42)
    # traits : gros contour, détails fins, plis et mèches
    e,ei=Z.bords(c,1.25,.42);tp=np.clip(G(e*c.per,1.35*u)*3.2-.62,0,1);ti=np.clip(G(ei*c.per*(1-e),.8*u)*1.9-.55,0,1)*.62;sil=np.clip(1.5-np.abs(G(c.per,2.5*u)-.42)*4.2,0,1);te=np.maximum(e,ei*.75)*(1-c.per);tf=np.clip(G(te,.95*u)*1.9-.35,0,1)
    I=mix(I,np.clip(A*np.array([.58,.34,.42]),0,1),ti[...,None]);I=mix(I,np.clip(fo*np.array([.60,.38,.46]),0,1),tf[...,None]*.85);I=mix(I,hx('#36183a'),np.clip(np.maximum(tp,sil),0,1)[...,None])
    # reflets de neige
    nei=(c.per<1)*(A0.min(2)>.86)*(c.k>.5);
    if grain is None or grain.shape!=c.k.shape:q=np.random.default_rng(3).standard_normal(c.k.shape);grain=G(q,1.1*u);grain/=grain.std()
    I=mix(I,np.ones(3),(SM(grain,2.5,2.9)*nei)[...,None]);I=I*(1+.010*grain[...,None])
    if True:
        fl=np.zeros((c.H,c.W),np.float32)
        for x,y,q,a in FL:X=((x+.05*np.sin(t*1.3+a)+.03*t*q)%1.06-.03)*c.W;Y=((y+t*(.05+.13*q))%1.08-.04)*c.H;cv2.circle(fl,(int(X*8),int(Y*8)),int((1.8+6.5*q)*u*8),1.,-1,cv2.LINE_AA,3)
        I=mix(I,np.ones(3),(G(fl,.7*u)*.95)[...,None])
    I=np.clip(I*(1.02-.16*np.clip(((c.x/c.W-.5)/.8)**2+((c.y/c.H-.5)/.8)**2-.2,0,1))[...,None],0,1)
    if c.W!=1080:I=cv2.resize(I.astype(np.float32),(1080,1920),interpolation=cv2.INTER_CUBIC)
    o=f'{D}/{i:04d}_ok.png';cv2.imwrite(o+'.tmp.png',np.clip(pose(I,t)*255,0,255).astype(np.uint8));os.replace(o+'.tmp.png',o);os.remove(fr)
for i in map(int,sys.argv[3].split(',')):image(i)

# finition « dessin animé télé » détaillée : python3 x5_post.py dossier i0 i1 [images i,i,i]
import sys,os,json,cv2,numpy as np
sys.path.insert(0,'.');import rendus_post as Z
from rendus_post import G,hx,SM,mix,sat,C,etoile
from PIL import Image,ImageDraw,ImageFont
D,i0,i1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);TL=json.load(open('tx5.json'));EV=TL['ev'];LI={l['id']:l for l in TL['lines']};cv2.setNumThreads(1)
P=ImageFont.truetype('Poppins-Bold.ttf',66);P2=ImageFont.truetype('Poppins-Bold.ttf',60);PB=ImageFont.truetype('Poppins-Bold.ttf',190)
def bloc(l,y,f=P,co=(255,255,255,255),bo=(48,22,54,255),ep=9,rot=0):
    im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im)
    for k,t in enumerate(l.split('|')):d.text((540,y+k*f.size*1.18),t,font=f,fill=co,anchor='mm',stroke_width=ep,stroke_fill=bo)
    if rot:im=im.rotate(rot,center=(540,y),resample=Image.BICUBIC)
    a=np.array(im).astype(np.float32)/255;return a[...,[2,1,0]],a[...,3:]
S=[('g0',"Émile !",0,.36),('g0',"Ouvre cette porte !",.36,1),('g1',"C'est toi qui m'as|écrit ça ?!",0,1),('e1',"Oui, c'est moi.",0,.47),('e1',"Il y a vingt ans.",.47,1),('e2',"Mais je ne l'ai|jamais postée !",0,1),('g2',"Mais alors…",0,.42),('g2',"qui l'a envoyée ?",.42,1),('j0',"Oups !",0,1)]
CA={}
def pose(I,t):
    def met(k,*a,g=1.,**q):
        if k not in CA:CA[k]=bloc(*a,**q)
        c,a_=CA[k];return I*(1-a_*g)+c*a_*g
    for id,tx,a,b in S:
        l=LI[id];d=l['end']-l['start'];u,v=l['start']+a*d-.03,(max(l['end'],l.get('sfin',0))+.28 if b==1 else l['start']+b*d);v=min([v]+[q['start']-.03 for q in LI.values() if q['start']>l['start']])
        if u<=t<v:I=met(tx,tx,1440)
    if t<EV['ouvre']-.05:I=met('H',"Il reçoit une lettre|écrite il y a 20 ans.",250,f=P2,co=(255,222,92,255))
    F=LI['g0']['end']
    for c in(.10,.27,.44,F+.08,F+.24):
        if 0<=t-c<.13:k=int(c*100)%3;I=met('B%d'%k,"BAM !",[1330,1290,1370][k],f=PB,co=(255,232,96,255),bo=(196,40,52,255),ep=20,rot=[9,-7,4][k])
    return I
r0=np.random.default_rng(12);FL=np.stack([r0.uniform(0,1,150),r0.uniform(0,1,150),r0.uniform(.35,1,150)**1.6,r0.uniform(0,6.28,150)],1);ET=r0.uniform(0,1,(34,3))
grain=None
def image(i):
    global grain
    t=i/15;f=lambda n:f'{D}/{i:04d}_{n}.png';c=C();rd=lambda n:cv2.imread(f(n)).astype(np.float32)/255
    c.alb=rd('coul');c.nor=rd('nor')[...,::-1]*2-1;p=cv2.imread(f('pro')).astype(np.float32);c.dep=(p[...,2]+p[...,1]/255)/255*16;c.per=(p[...,0]>127).astype(np.float32);c.obj=rd('obj');lu=c.obj[...,0];c.lum=(lu>.9).astype(np.float32);chaud=((lu>.6)&(lu<.9)).astype(np.float32);c.ciel=(c.obj.sum(2)<.001).astype(np.float32);c.k=rd('cle')[...,0];c.r=rd('contre')[...,0]*(1-(lu>.6));c.H,c.W=c.k.shape;u=c.u=c.W/1080;c.y,c.x=np.mgrid[0:c.H,0:c.W].astype(np.float32);c.dep=np.where(c.ciel>0,16,c.dep)
    A0=cv2.bilateralFilter(c.alb,0,.045,2.2*u);per=c.per[...,None];alb=np.clip(sat(A0,1.12)*1.10+.05,0,1)
    fo=mix(alb,hx('#a8c8f0'),.17);fo=np.clip(sat(fo,1.10)+.03,0,1);int_=(c.dep>4.55)*1. if t>=EV['ouvre'] and t<EV['jeanne'] else np.zeros_like(c.k)
    ci=Z.degrade(c,'#3a56b8','#7488e0','#f2b2d8','#ffe0c4').astype(np.float32).copy()
    for x,y,q in ET:etoile(ci,x*c.W,y*c.H*.45,(4+8*q)*u*(1+.25*np.sin(t*5+q*40)),(1,1,1),2,3*u)
    A=np.where(per>0,alb,np.where(c.ciel[...,None]>0,ci,fo));k=np.where((lu>.6)|(c.ciel>0),1,G(c.k,2.8*u))
    # deux tons d'ombre, bord adouci, lumière chaude au passage
    om=np.clip(A*np.array([.98,.74,.82]),0,1);o2=np.clip(A*np.array([.86,.58,.68]),0,1);s1=SM(k,.26,.30)[...,None];s2=SM(k,.045,.085)[...,None];I=mix(mix(o2,om,s2),A,s1);tr=np.exp(-((k-.31)/.035)**2)[...,None]*per;I=np.clip(I+tr*np.array([-.02,.02,.09])*.8,0,1)
    n=G(c.nor,3.6*u);hl=SM(n[...,1]*.55-n[...,0]*.5+n[...,2]*.45,.90,.915)*c.per*(k>.3)*(alb.max(2)<.985);I=mix(I,np.clip(A*1.06+.09,0,1),hl[...,None]*.45)
    rm=SM(G(c.r,1.4*u),.34,.40)*c.per;I=mix(I,np.clip(A*.9+np.array([.30,.24,.16]),0,1),rm[...,None]*.75)
    bas=np.clip(-n[...,1],0,1)*c.per;I=np.clip(I+bas[...,None]*np.array([.10,.05,.02])*.55,0,1)
    # chaleur de l'intérieur et halos des fenêtres
    w=int_*(1-c.per);I=mix(I,np.clip(I*np.array([.86,.98,1.06]),0,1),w[...,None]*.8);g=G(cv2.resize(c.lum+chaud*.35,None,fx=.25,fy=.25),16*u);g=cv2.resize(g,(c.W,c.H));I=1-(1-I)*(1-np.clip(g,0,1)[...,None]*np.array([.18,.52,.95])*.42)
    # traits : gros contour, détails fins, plis et mèches
    e,ei=Z.bords(c,1.25,.42);tp=np.clip(G(e*c.per,1.35*u)*3.2-.62,0,1);ti=np.clip(G(ei*c.per*(1-e),.8*u)*1.9-.55,0,1)*.62;sil=np.clip(1.5-np.abs(G(c.per,2.5*u)-.42)*4.2,0,1);te=np.maximum(e,ei*.75)*(1-c.per);tf=np.clip(G(te,.95*u)*1.9-.35,0,1)
    I=mix(I,np.clip(A*np.array([.58,.34,.42]),0,1),ti[...,None]);I=mix(I,np.clip(fo*np.array([.60,.38,.46]),0,1),tf[...,None]*.85);I=mix(I,hx('#36183a'),np.clip(np.maximum(tp,sil),0,1)[...,None])
    # reflets de neige
    nei=(c.per<1)*(A0.min(2)>.86)*(c.k>.5);
    if grain is None or grain.shape!=c.k.shape:q=np.random.default_rng(3).standard_normal(c.k.shape);grain=G(q,1.1*u);grain/=grain.std()
    I=mix(I,np.ones(3),(SM(grain,2.5,2.9)*nei)[...,None]);I=I*(1+.010*grain[...,None])
    if not(EV['lit']<=t<EV['deux']):
        fl=np.zeros((c.H,c.W),np.float32)
        for x,y,q,a in FL:X=((x+.05*np.sin(t*1.3+a)+.03*t*q)%1.06-.03)*c.W;Y=((y+t*(.05+.13*q))%1.08-.04)*c.H;cv2.circle(fl,(int(X*8),int(Y*8)),int((1.8+6.5*q)*u*8),1.,-1,cv2.LINE_AA,3)
        I=mix(I,np.ones(3),(G(fl,.7*u)*.95)[...,None])
    I=np.clip(I*(1.02-.16*np.clip(((c.x/c.W-.5)/.8)**2+((c.y/c.H-.5)/.8)**2-.2,0,1))[...,None],0,1)
    if c.W!=1080:I=cv2.resize(I.astype(np.float32),(1080,1920),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(f('ok')+'.tmp.png',np.clip(pose(I,t)*255,0,255).astype(np.uint8));os.replace(f('ok')+'.tmp.png',f('ok'))
L=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(i0,i1)
import time
for i in L:
    if os.path.exists(f'{D}/{i:04d}_ok.png'):continue
    while not os.path.exists(f'{D}/{i:04d}_fin.png'):time.sleep(1)
    image(i)
    if len(sys.argv)<=4:
        for n in('coul','nor','pro','obj','cle','contre'):os.remove(f'{D}/{i:04d}_{n}.png')

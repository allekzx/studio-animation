# finition « film 3D » : flou de profondeur, halo, soleil, sous-titres. python3 f7_post.py dossier W i,i,i
import sys,json,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
D,W=sys.argv[1],int(sys.argv[2]);H=round(W*16/9);TL=json.load(open('tx7.json'));EV=TL['ev'];LI={l['id']:l for l in TL['lines']};cv2.setNumThreads(1);u=W/1080;X3=lambda a:a[...,None]
P=ImageFont.truetype('Poppins-Bold.ttf',68);P2=ImageFont.truetype('Poppins-Bold.ttf',76);PB=ImageFont.truetype('Poppins-Bold.ttf',150)
def bloc(l,y,f=P,co=(255,255,255,255),bo=(24,34,66,255),ep=10,rot=0):
    im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im)
    for k,t in enumerate(l.split('|')):d.text((540,y+k*f.size*1.16),t,font=f,fill=co,anchor='mm',stroke_width=ep,stroke_fill=bo)
    if rot:im=im.rotate(rot,center=(540,y),resample=Image.BICUBIC)
    if W!=1080:im=im.resize((W,H),Image.LANCZOS)
    a=np.array(im).astype(np.float32)/255;return a[...,[2,1,0]],a[...,3:]
JA=(255,222,92,255);S=[('o1','Vous vous êtes|plaint, vous.',0,1),('n1','Moi ? Jamais.',0,.34),('n1',"C'est ce bus qui est",.34,.66),('n1','toujours en retard !',.66,1),('n2','Et en plus|je suis mouillé !',0,1),('o2','Arrêtez de parler !',0,1),('n3','On peut plus|rien dire !',0,1)];CA={}
def textes(I,t):
    def met(k,*a,g=1.,**q):
        if k not in CA:CA[k]=bloc(*a,**q)
        c,a_=CA[k];return I*(1-a_*g)+c*a_*g
    for id,tx,a,b in S:
        l=LI[id];d=l['end']-l['start'];p,q=l['start']+a*d-.03,(l['end']+.25 if b==1 else l['start']+b*d)
        if p<=t<q:I=met(tx,tx,1470)
    if t<LI['o1']['start']-.25:I=met('H','Il pleut.|Mais que sur lui.',1500,f=P2,co=JA,g=min(1,.35+t*6))
    return I
y,x=np.mgrid[0:H,0:W].astype(np.float32);ds=np.hypot(x/W-.95,(y/H+.02)*1.6);SO=X3(np.exp(-(ds/.34)**2)*.70)*np.array([192,240,255],np.float32)/255;VI=X3(1.02-.22*np.clip(((x/W-.5)/.75)**2+((y/H-.5)/.75)**2-.22,0,1))
def G(a,s):   # flou gaussien rapide sur image réduite
    k=max(1,int(s/3));b=cv2.resize(a,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),s/k);return cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)
def image(i):
    t=i/30;f=f'{D}/{i:04d}';b=np.fromfile(f+'.raw',np.uint8).reshape(2,H,W,4)[:,::-1];I=b[0][...,2::-1].astype(np.float32)/255;p=b[1].astype(np.float32);dep=(p[...,0]+p[...,1]/255)/255*16;fa=p[...,2]/255;ciel=(fa<.15);av=((fa>.55)*1.).astype(np.float32);dep=np.where(ciel,16,dep);f0=float(np.median(dep[(fa>.58)&(fa<.75)])) if ((fa>.58)&(fa<.75)).any() else 4.
    cc=np.clip((dep-f0*1.10)/(f0*.9),0,1)*(1-av);h=2;li=cv2.resize(I,(W//h,H//h),interpolation=cv2.INTER_AREA)**2.2;m=cv2.resize(((cc>.02)*1.).astype(np.float32),(W//h,H//h),interpolation=cv2.INTER_AREA);B=[I**2.2]
    for r in(5,11,19):
        q=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*max(1,int(r*u/h))+1,)*2).astype(np.float32);a=cv2.filter2D(li*X3(m),-1,q);n=cv2.filter2D(m,-1,q);B.append(cv2.resize(np.where(X3(n)>.5,a/np.maximum(X3(n),1e-3),li),(W,H),interpolation=cv2.INTER_LINEAR))
    I=np.clip(sum(q*X3(np.clip(1-np.abs(cc*3-k),0,1)) for k,q in enumerate(B)),0,1)**(1/2.2);L=I.mean(2,keepdims=True);I=L+(I-L)*1.14;I=I+(I*I*(3-2*I)-I)*.25;g=G(np.clip(I-.72,0,1).astype(np.float32),30*u);gr=np.clip((t-EV['double'])/.5,0,1);I=1-(1-np.clip(I,0,1))*(1-np.clip(g*.8,0,1));I=1-(1-I)*(1-SO*(1-.75*gr));z=t-EV['eclair']
    I=I*(1+(np.array([1.0,.93,.88])-1)*gr)
    if 0<=z<.07 or .13<=z<.19:I=1-(1-np.clip(I,0,1))*.62
    I=textes(np.clip(I*VI,0,1),t);cv2.imwrite(f+'_tmp.png',(np.clip(I,0,1)*255+.5).astype(np.uint8),[16,1]);os.replace(f+'_tmp.png',f+'_ok.png');os.remove(f+'.raw')
for i in sys.argv[3].split(','):image(int(i))

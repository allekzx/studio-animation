# images 12 i/s -> 24 i/s (flux optique), finition cinéma, sous-titres, vidéo
import cv2,numpy as np,json,glob,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
TX=json.load(open('tx6.json'));R=sys.argv[1];f=sorted(glob.glob(R+'/?????.png'));W,H=720,1280;k=W/1080;F=ImageFont.truetype('Poppins-Bold.ttf',46)
I=[cv2.resize(cv2.imread(x),(W,H),interpolation=cv2.INTER_LANCZOS4) for x in f];dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);S=[]
for a,b in zip(I,I[1:]+[I[-1]]):
    S.append(a);ga,gb=cv2.cvtColor(a,6),cv2.cvtColor(b,6);u=dis.calc(ga,gb,None);v=dis.calc(gb,ga,None);A=cv2.remap(a,xx-u[...,0]*.5,yy-u[...,1]*.5,1);B=cv2.remap(b,xx-v[...,0]*.5,yy-v[...,1]*.5,1);S.append(((A.astype(np.float32)+B)/2).astype(np.uint8))
vi=1-.34*np.clip(((xx/W-.5)/.75)**2+((yy/H-.47)/.72)**2,0,1)**1.3;vi=vi[...,None];rg=np.random.default_rng(1);TE={}
def texte(l,co):
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);d.text((W/2,int(H*.775)),l,font=F,fill=co,anchor='mm',stroke_width=5,stroke_fill=(6,10,18,255));a=np.array(im).astype(np.float32)/255;return a[...,[2,1,0]],a[...,3:]
pl=rg.random((170,4));p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i','xmix6.wav','-map','0:v','-map','1:a','-shortest','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-af','loudnorm=I=-15:TP=-1.5:LRA=14','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart','envoi/gps-realiste-extrait.mp4'],stdin=subprocess.PIPE)
for n,a in enumerate(S):
    t=n/24;a=a.astype(np.float32)/255;h=np.clip(a-.55,0,1);g=sum(cv2.resize(cv2.GaussianBlur(cv2.resize(h,(W//4,H//4)),(0,0),s*k/4+.01),(W,H))*w for s,w in((8,.35),(28,.35),(80,.45)));a=1-(1-a)*(1-np.clip(g,0,1));a*=vi
    # pluie dehors, devant la vitre : traits fins et flous
    r=np.zeros((H,W),np.float32)
    for x,y,z,q in pl:Y=((y+t*(1.9+1.3*z))%1.15-.07)*H;X=(x+.02*np.sin(q*9)+.03*((y+t*(1.9+1.3*z))%1.15))*W;cv2.line(r,(int(X),int(Y)),(int(X+3),int(Y+(22+44*z))),.10+.16*z*q,1,cv2.LINE_AA)
    a=a+cv2.GaussianBlur(r,(0,0),.9)[...,None]*np.array([.30,.27,.24],np.float32);l=a.mean(2,keepdims=True);a=a+(1-np.clip(l,0,1))**6*np.array([.014,.008,0],np.float32);gr=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),.6)*1.4;a+=gr[...,None]*.013*(.5+1.2*np.sqrt(np.clip(l,0,1)))
    for q in TX['lines']:
        if q['a']-.03<=t<q['b']+.22:
            if q['t'] not in TE:TE[q['t']]=texte(q['t'],(255,255,255,255) if q['w']=='h' else (150,222,255,255))
            c,m=TE[q['t']];a=a*(1-m)+c*m
    if t<.12:a*=t/.12
    p.stdin.write((np.clip(a,0,1)*255+.5).astype(np.uint8).tobytes())
p.stdin.close();p.wait();print('ok',len(S)/24)

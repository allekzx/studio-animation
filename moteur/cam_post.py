# Effet cassette + incrustations + montage de l'extrait « cameras »
import cv2,numpy as np,json,subprocess,sys,glob
from PIL import Image,ImageDraw,ImageFont
TL=json.load(open('cam_tl.json'));e=TL['ev'];L=TL['lines'];D=sys.argv[1];OUT=sys.argv[2];w,h=432,768;W,H=1080,1920;r=np.random.default_rng(3)
fp=glob.glob('/usr/share/fonts/**/DejaVuSansMono-Bold.ttf',recursive=True)[0];F=ImageFont.truetype(fp,19);P=ImageFont.truetype('Poppins-Bold.ttf',62)
y,x=np.mgrid[0:h,0:w].astype(np.float32);X=(x/w-.5)*2;Y=(y/h-.5)*2
def lens(k):q=X*X*.55+Y*Y;f=(1+k*q)/(1+k*.95);return ((X*f)/2+.5)*w,((Y*f)/2+.5)*h
LE=lens(.24);LH=lens(.055);sc=(1-.15*(.5+.5*np.cos(np.arange(H)*2*np.pi/(H/h))))[:,None,None].astype(np.float32);YY=(np.arange(H)[:,None]/H-.5)*2;XX=(np.arange(W)[None]/W-.5)*2
VI=(1-.55*np.clip((XX**2+YY**2)/2-.2,0,1))[...,None].astype(np.float32);VE=(1-np.clip((np.sqrt((XX*.93)**2+(YY*.93)**2*1.0)-1.02)*9,0,1))[...,None].astype(np.float32)
def osd(tx,t,rec=1):
    im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im)
    for (px,py),s,a in tx:d.text((px,py),s,font=F,fill=240,anchor=a)
    q=np.asarray(im).astype(np.float32)/255;om=cv2.GaussianBlur(np.roll(q,(2,2),(0,1)),(0,0),1.3);q=cv2.GaussianBlur(q,(3,1),0);return q,om
def sous(l):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);mots=l.split(' ');lg=[];c=''
    for m in mots:
        if d.textlength((c+' '+m).strip(),P)>820:lg.append(c);c=m
        else:c=(c+' '+m).strip()
    lg.append(c)
    for i,s in enumerate(lg):d.text((W/2,1300+i*78),s,font=P,fill=(255,255,255,255),anchor='mm',stroke_width=7,stroke_fill=(8,8,10,235))
    a=np.asarray(im).astype(np.float32)/255;return a[...,2::-1],a[...,3:]
S={'a1':[("Demain, 8 h 12.",0,.45),("Ne prenez pas l'ascenseur !",.45,1)],'a2':[("Vous montez ?",0,1)],'l1':[("Non… Attendez,",0,.52),("sortez de là !",.52,1)]};C={}
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','23','-maxrate','14M','-bufsize','28M','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',OUT],stdin=subprocess.PIPE)
coupes=[e['hall'],e['cabine']];N=TL['N']
for n in range(N):
    t=n/30;i=min(int(t*15+1e-6),len(glob.glob(D+'/*.png'))-1);pl='A' if t<e['hall'] else 'B' if t<e['cabine'] else 'C';bug=e['ferme']+3.15<t<e['ferme']+3.62;cp=min(abs(t-c) for c in coupes)<.075
    a=cv2.imread(f'{D}/{i:04d}.png').astype(np.float32)/255;a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);m=LE if pl=='A' else LH;a=cv2.remap(a,m[0].astype(np.float32),m[1].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    yc=cv2.cvtColor(a,cv2.COLOR_BGR2YCrCb);Q=yc[...,0];cr=cv2.GaussianBlur(np.roll(yc[...,1:],4,1),(25,3),0);Q=np.clip(Q*1.2-.03,0,1)**.92;Q=Q+.45*(Q-cv2.GaussianBlur(Q,(0,0),1.5));Q=Q+cv2.GaussianBlur(np.clip(Q-.78,0,1),(0,0),8)*.9
    # sauts d'image : rares au debut, serres sur M. Albin, francs pendant le bug
    k=np.random.default_rng(int(t*15)*7+1);nb=0
    if pl=='B' and k.random()<.16+.25*(t>e['ferme']+1.9):nb=2
    if pl=='A' and k.random()<.10:nb=1
    if bug or cp:nb=9
    for _ in range(nb):
        y0=int(k.integers(int(h*.2),int(h*.62)) if not(bug or cp) else k.integers(0,h-60));dy=int(k.integers(5,20)*(2.4 if bug else 1));s=int(k.integers(-34,34)*(1.7 if bug else 1));Q[y0:y0+dy]=np.roll(Q[y0:y0+dy],s,1);cr[y0:y0+dy]=np.roll(cr[y0:y0+dy],s*2,1)
    by=(h*1.15-(t*62)%(h*1.6));yy=np.arange(h)[:,None];band=np.exp(-((yy-by)/9.)**2)+(.9 if cp else 0);sh=(np.sin(yy*.9+n)*2+r.normal(0,1.,(h,1)))*(.28+8*band+(3 if bug else 0));Q=cv2.remap(Q.astype(np.float32),np.clip(x+sh,0,w-1).astype(np.float32),y,cv2.INTER_LINEAR)+band*(r.random((h,w))>.8)*.5
    no=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(5,1),0);Q=Q+no*(.05 if pl!='C' else .075)
    if cp:Q=Q*.45+r.random((h,w))*.5
    sat={'A':.62,'B':.55,'C':.5}[pl];yc[...,0]=np.clip(Q,0,1);yc[...,1:]=.5+(cr-.5)*sat;a=cv2.cvtColor(yc.astype(np.float32),cv2.COLOR_YCrCb2BGR);tn={'A':[1.06,1.0,.93],'B':[.93,1.05,.93],'C':[.9,1.02,.97]}[pl];a=a*np.array(tn,np.float32)+np.array([.014,.024,.012],np.float32)
    f=t-e['hall'];hh='20:12:%02d'%(6+int(t)) if pl=='A' else '08:12:00' if t>=e['ferme']-.02 else '08:11:%02d'%(60-int(np.ceil(e['ferme']-.02-t)));et=-4-int(max(0,t-e['cabine'])*2.3);rec='REC' if (t*1.6)%1<.62 or pl=='A' else ''
    tx={'A':[((20,62),'INTERPHONE','la'),((w-20,62),'PORTE 12','ra'),((20,h-150),'29-12-2026','la'),((w-20,h-150),hh,'ra')],'B':[((20,62),'CAM 04 4E ETAGE','la'),((w-20,62),rec,'ra'),((20,h-150),'30-12-2026','la'),((w-20,h-150),hh,'ra')],'C':[((20,62),'CAM 06 CABINE','la'),((w-20,62),rec,'ra'),((20,h-176),'ETAGE %d'%max(-9,et),'la'),((20,h-150),'30-12-2026','la'),((w-20,h-150),'08:12:00','ra')]}[pl]
    q,om=osd(tx,t);O=cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*sc*VI
    if pl=='A':O*=VE
    q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)[...,None];om=cv2.resize(om,(W,H))[...,None];O=O*(1-.75*np.clip(om,0,1));O=O*(1-q)+np.array([.9,1.,.93],np.float32)*q
    if pl!='A' and rec:cv2.circle(O,(int((w-68)*2.5),int(73*2.5)),13,(.12,.1,.95),-1,cv2.LINE_AA)
    for l in L:
        if l['start']-.05<=t<l['end']+.3:
            u=(t-l['start'])/(l['end']-l['start'])
            for s,a0,b0 in S[l['id']]:
                if a0<=max(0,u)<b0 or (b0==1 and u>=a0):
                    if s not in C:C[s]=sous(s)
                    O=O*(1-C[s][1])+C[s][0]*C[s][1];break
    if t>N/30-.12:O*=0
    ff.stdin.write((np.clip(O,0,1)*255).astype(np.uint8).tobytes())
ff.stdin.close();ff.wait()

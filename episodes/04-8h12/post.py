# 04 — effet cassette, incrustations, sous-titres. Usage : python3 post8.py dossier_images sortie.mp4 [debut fin en secondes]
import cv2,numpy as np,json,subprocess,sys,glob
from PIL import Image,ImageDraw,ImageFont
TL=json.load(open('tl8.json'));e=TL['ev'];L=TL['lines'];D=sys.argv[1];OUT=sys.argv[2];w,h=432,768;W,H=1080,1920;r=np.random.default_rng(3)
fp=glob.glob('/usr/share/fonts/**/DejaVuSansMono-Bold.ttf',recursive=True)[0];F=ImageFont.truetype(fp,19);P=ImageFont.truetype('Poppins-Bold.ttf',62)
y,x=np.mgrid[0:h,0:w].astype(np.float32);X=(x/w-.5)*2;Y=(y/h-.5)*2
def lens(k):q=X*X*.55+Y*Y;f=(1+k*q)/(1+k*.95);return ((X*f)/2+.5)*w,((Y*f)/2+.5)*h
LE=lens(.24);LH=lens(.055);sc=(1-.15*(.5+.5*np.cos(np.arange(H)*2*np.pi/(H/h))))[:,None,None].astype(np.float32);YY=(np.arange(H)[:,None]/H-.5)*2;XX=(np.arange(W)[None]/W-.5)*2
VI=(1-.55*np.clip((XX**2+YY**2)/2-.2,0,1))[...,None].astype(np.float32);VE=(1-np.clip((np.sqrt((XX*.93)**2+(YY*.93)**2*1.0)-1.02)*9,0,1))[...,None].astype(np.float32)
def osd(tx,t,rec=1):
    im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im)
    for (px,py),s,a in tx:d.text((px,py),s,font=F,fill=240,anchor=a)
    q=np.asarray(im).astype(np.float32)/255;om=cv2.GaussianBlur(np.roll(q,(2,2),(0,1)),(0,0),1.3);q=cv2.GaussianBlur(q,(3,1),0);return q,om
def sous(l,y0=1300,co=(255,255,255,255)):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);mots=l.split(' ');lg=[];c=''
    for m in mots:
        if d.textlength((c+' '+m).strip(),P)>820:lg.append(c);c=m
        else:c=(c+' '+m).strip()
    lg.append(c)
    for i,s in enumerate(lg):d.text((W/2,y0+i*78),s,font=P,fill=co,anchor='mm',stroke_width=7,stroke_fill=(8,8,10,235))
    a=np.asarray(im).astype(np.float32)/255;return a[...,2::-1],a[...,3:]
S={'a1':[("Demain, à 8 h 12…",0,.55),("Ne prenez pas l'ascenseur !",.55,1)],'l0':[("Euh… on se connaît ?",0,1)],'a2':[("Je vous en supplie !",0,1)],'a3':[("Bonjour !",0,.32),("Vous êtes nouvelle ?",.32,1)],'l1':[("Mais… vous pleuriez",0,.42),("devant chez moi,",.42,.68),("hier soir.",.68,1)],'a4':[("Moi ?",0,.34),("Je ne vous ai jamais vue !",.34,1)],'a5':[("Vous montez ?",0,1)],'l2':[("Non… Attendez !",0,.55),("Sortez de là !",.55,1)],'l3':[("Il n'y a pas",0,.45),("de sous-sol, ici.",.45,1)],'l4':[("Demain, à 8 h 12…",0,.55),("Ne prenez pas l'ascenseur !",.55,1)],'a6':[("Euh… on se connaît ?",0,1)]};C={}
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','23','-maxrate','9M','-bufsize','18M','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',OUT],stdin=subprocess.PIPE)
coupes=json.load(open('coupes8.json'))+[e['fin']-.1];g0,g1=e['ferme']+3.3,e['ferme']+3.66;nu=e['nuit'];NB=len(glob.glob(D+'/*.png'));N=TL['N']
DE,FI=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (0,1e9)
for n in range(N):
    if not DE<=n/30<FI:continue
    t=n/30;i=min(int(t*15+1e-6),NB-1);vue='I1' if t<e['matin'] else 'H' if t<e['face'] else 'F' if t<e['ding']+.9 else 'H' if t<e['cabine'] else 'C' if t<e['seule'] else 'F' if t<e['remonte'] else 'H' if t<nu-1.1 else 'F' if t<e['porte'] else 'I2';pl={'I':'A','H':'B','F':'B','C':'C'}[vue[0]];bug=g0<t<g1 or nu-.08<t<nu+.32;cp=min(abs(t-c) for c in coupes)<.075
    a=cv2.imread(f'{D}/{i:04d}.png').astype(np.float32)/255;a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)*(.78 if pl=='C' else .72 if vue=='F' and t<e['ding']+.9 else 1);m=LE if pl=='A' else LH;a=cv2.remap(a,m[0].astype(np.float32),m[1].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    yc=cv2.cvtColor(a,cv2.COLOR_BGR2YCrCb);Q=yc[...,0];cr=cv2.GaussianBlur(np.roll(yc[...,1:],4,1),(25,3),0);Q=np.clip(Q*1.2-.03,0,1)**.92;Q=Q+.45*(Q-cv2.GaussianBlur(Q,(0,0),1.5));Q=Q+cv2.GaussianBlur(np.clip(Q-.78,0,1),(0,0),8)*.9
    # sauts d'image : rares au debut, serres sur M. Albin, francs pendant le bug
    k=np.random.default_rng(int(t*15)*7+1);nb=0
    if pl=='B' and k.random()<.10+.22*(t>e['ferme']+1.9):nb=2
    if pl=='A' and k.random()<.10:nb=1
    if bug or cp:nb=9
    for _ in range(nb):
        y0=int(k.integers(int(h*.2),int(h*.62)) if not(bug or cp) else k.integers(0,h-60));dy=int(k.integers(5,20)*(2.4 if bug else 1));s=int(k.integers(-34,34)*(1.7 if bug else 1));Q[y0:y0+dy]=np.roll(Q[y0:y0+dy],s,1);cr[y0:y0+dy]=np.roll(cr[y0:y0+dy],s*2,1)
    by=(h*1.15-(t*62)%(h*1.6));yy=np.arange(h)[:,None];band=np.exp(-((yy-by)/9.)**2)+(.9 if cp else 0);sh=(np.sin(yy*.9+n)*2+r.normal(0,1.,(h,1)))*(.28+8*band+(3 if bug else 0));Q=cv2.remap(Q.astype(np.float32),np.clip(x+sh,0,w-1).astype(np.float32),y,cv2.INTER_LINEAR)+band*(r.random((h,w))>.8)*.5
    no=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(5,1),0);Q=Q+no*(.05 if pl!='C' else .075)
    if cp:Q=Q*.45+r.random((h,w))*.5
    sat={'A':.62,'B':.55,'C':.5}[pl];yc[...,0]=np.clip(Q,0,1);yc[...,1:]=.5+(cr-.5)*sat;a=cv2.cvtColor(yc.astype(np.float32),cv2.COLOR_YCrCb2BGR);tn={'A':[1.06,1.0,.93],'B':[.93,1.05,.93],'C':[.9,1.02,.97]}[pl];a=a*np.array(tn,np.float32)+np.array([.014,.024,.012],np.float32)
    hms=lambda h0,x:'%02d:%02d:%02d'%((h0*3600+12*60+int(x))//3600,(12*60+int(x))//60%60,(12*60+int(x))%60);nuit=t>=nu+.3;fou=nu-.12<t<nu+.3
    if vue=='I1':hh,dt=hms(20,6+t),'29-12-2026'
    elif vue=='I2':hh,dt=hms(20,6+t-e['porte']),'29-12-2026'
    elif nuit:hh,dt='20:12:%02d'%int((t-nu-.3)*1.3),'29-12-2026'
    elif fou:hh,dt='%02d:%02d:%02d'%tuple(k.integers(0,60,3)),'%02d-%02d-20%02d'%tuple(k.integers(1,99,3))
    elif t>=e['ferme']:hh,dt='08:12:00','30-12-2026'
    else:hh,dt='08:11:%02d'%(60-int(np.ceil(e['ferme']-t))),'30-12-2026'
    kc=t-e['cabine'];et=[3,2,1,0,-1,-2,-3,-5,-7,-9][min(9,max(0,int(kc/.5)))];rec='REC' if (t*1.6)%1<.62 else ''
    bas=[((20,h-150),dt,'la'),((w-20,h-150),hh,'ra')];hr=[((w-20,62),rec,'ra')]
    tx={'I1':[((20,62),'INTERPHONE','la'),((w-20,62),'PORTE 12','ra')],'I2':[((20,62),'INTERPHONE','la'),((w-20,62),'PORTE 11','ra')],'H':[((20,62),'CAM 04 4E ETAGE','la')]+hr,'F':[((20,62),'CAM 05 PALIER','la')]+hr,'C':[((20,62),'CAM 06 CABINE','la'),((20,h-176),'ETAGE %d'%et,'la')]+hr}[vue]+bas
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
    if .12<t<2.5:
        if 'HOOK' not in C:C['HOOK']=sous("Regarde bien l'heure.",330,(255,214,64,255))
        q=min(1,(t-.12)/.1,(2.5-t)/.15);O=O*(1-C['HOOK'][1]*q)+C['HOOK'][0]*C['HOOK'][1]*q
    if t>N/30-.1:O*=0
    ff.stdin.write((np.clip(O,0,1)*255).astype(np.uint8).tobytes())
ff.stdin.close();ff.wait()

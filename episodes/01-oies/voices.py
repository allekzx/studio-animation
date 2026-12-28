import numpy as np,json,soundfile as sf
from kokoro_onnx import Kokoro
from vtest import asr,f0
from scipy.signal import resample
k=Kokoro('voix/k.onnx','voix/voices.bin');V=k.voices;fr=V['ff_siwis']
VO={'M':((fr*.2+V['im_nicola']*.8).astype(np.float32),.93),'L':((fr*.4+V['pm_alex']*.6).astype(np.float32),1.03)}
SR=24000;FPS=30
# (type, id, ...) ; '+' = pause
SC=[('+',.25),('v','m1','M',"Léo. T'as menti combien de fois ce matin ?",.96),('+',.3),('v','l1','L',"Zéro !",.95),('+',.45),
('e','pop1'),('+',3.9),
('v','m2','M',"T'as dit quoi, à ta femme ?",.98),('+',.25),('v','l2','L',"Que j'adorais son gratin.",.95),('+',.55),
('v','m3','M',"Et à ton patron ?",.95),('+',.25),('v','l3','L',"Que j'étais coincé dans les bouchons.",.96),('+',.6),
('v','m4','M',"Et tu étais où ?",.88),('+',1.0),('v','l4','L',"Coincé dans le gratin.",.88),('+',1.9),
('e','ring'),('+',1.7),('v','m5','M',"Non. Réponds pas !",1.05),('+',.35),('e','pick'),('+',.35),
('v','l5','L',"Allô maman ?",.9),('+',.55),('v','l6','L',"Oui, je mange bien.",.92),('+',.1),('e','p1'),('+',.85),
('v','l7','L',"Oui, des légumes.",.92),('+',.1),('e','p2'),('+',.9),
('v','l7b','L',"Oui, j'adore ton pule.",.9),('+',.1),('e','p2b'),('+',1.0),
('v','l8','L',"Non, tu me déranges pas.",.92),('+',.1),('e','p3'),('+',.4),('e','p4'),('+',.4),('e','p5'),('+',.7),('v','l8b','L',"Bisous, maman.",.92),('+',.6),
('e','buried'),('+',2.5),('v','m6','M',"Promets-moi que tu vas arrêter.",.92),('+',.7),('v','l9','L',"Promis !",.8),('+',.35),
('e','hope'),('+',1.9),('e','giant'),('+',2.6),('v','m6b','M',"Je te déteste.",.85),('+',1.5),
('e','turn'),('+',1.3),('e','open'),('+',3.3),('e','rev'),('+',.5),
('v','l10','L',"Marcel. T'as menti combien de fois ?",.86),('+',.7),('v','m7','M',"Moi ?",.95),('+',.3),('v','m8','M',"Jamais.",.92),('+',.55),
('e','last'),('+',2.6)]
t=0;L=[];E={};buf=[]
for s in SC:
    if s[0]=='+':t+=s[1]
    elif s[0]=='e':E[s[1]]=round(t,3)
    else:
        _,i,w,tx,sp=s;v,p=VO[w]
        a,sr=k.create(tx,voice=v,speed=sp/p if p<1 else sp,lang='fr-fr');a=resample(a,int(len(a)/p))
        ix=np.where(abs(a)>.012)[0];a=a[max(0,ix[0]-300):ix[-1]+1500];a=a/np.sqrt((a[abs(a)>.02]**2).mean())*.14
        print(i,w,round(t,2),round(len(a)/sr,2),'f0',round(f0(a,sr)),'|',tx,'|',asr(a,sr))
        L.append(dict(id=i,who=w,text=tx.replace('pule','pull'),start=round(t,3),end=round(t+len(a)/sr,3)));buf.append((t,a));t+=len(a)/sr
N=round(t*FPS);A=np.zeros(int(N/FPS*SR)+SR)
for u,a in buf:j=int(u*SR);A[j:j+len(a)]+=a
A=A[:int(N/FPS*SR)];sf.write('voice.wav',A,SR)
# enveloppes de bouche par image
def env(who):
    e=[]
    M=np.zeros_like(A)
    for l in L:
        if l['who']==who:M[int(l['start']*SR):int(l['end']*SR)]=1
    for f in range(N):
        c=int(f/FPS*SR);w=(A*M)[max(0,c-500):c+700];r=np.sqrt((w**2).mean())/.17
        s=abs(np.fft.rfft(w*np.hanning(len(w)))) if len(w)>10 else np.zeros(9);fr=np.fft.rfftfreq(len(w),1/SR) if len(w)>10 else np.zeros(9)
        c2=(s*fr).sum()/(s.sum()+1e-6)
        e.append([round(float(min(1,r)),3),round(float(np.clip((c2-900)/1600,0,1)),3)])
    return e
json.dump(dict(fps=FPS,N=N,dur=N/FPS,lines=L,ev=E,M=env('M'),L=env('L')),open('tl.json','w'),ensure_ascii=False)
print(N,N/FPS,E)

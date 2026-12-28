import numpy as np,json,soundfile as sf
from kokoro_onnx import Kokoro
from vtest import asr,f0
from scipy.signal import resample
k=Kokoro('voix/k.onnx','voix/voices.bin');V=k.voices;fr=V['ff_siwis']
VO={'M':((fr*.2+V['im_nicola']*.8).astype(np.float32),.93),'L':((fr*.4+V['pm_alex']*.6).astype(np.float32),1.03)}
SR=24000;FPS=30
# (type, id, ...) ; '+' = pause
SC=[('+',.35),('v','m1','M',"J'ai trouvé la solution. Une vérité, une oie en moins.",.88),('+',.9),
('v','l1','L',"N'importe quoi.",.88),('+',.7),('v','m2','M',"Essaie, pour voir.",.88),('+',1.0),
('v','l2','L',"Ta moustache me fait peur.",.88),('+',.35),('e','o1'),('+',2.9),('v','m3','M',"Continue.",.82),('+',.8),
('v','l2b','L',"Ton gâteau de Noël ? À la poubelle.",.88),('+',.3),('e','o2'),('+',1.1),('v','m3b','M',"À la poubelle ?",.88),('+',.9),
('v','l3','L',"C'est moi qui prends ton journal.",.9),('+',.2),('e','o3'),('+',1.0),
('v','l3b','L',"La nuit, c'est moi qui chante.",.9),('+',.2),('e','o4'),('+',1.2),
('v','l5','L',"C'est moi qui ai pris ton vélo.",.84),('+',.9),('v','m4','M',"C'était toi, le vélo ?",.86),('+',.6),
('e','mass'),('+',.4),('e','o5'),('+',.4),('e','o6'),('+',.45),('e','o7'),('+',3.3),
('v','l6','L',"Allez, la dernière. C'est à toi !",.9),('+',1.0),
('v','m5','M',"Non, pas elle. Elle s'appelle Brigitte.",.88),('+',1.3),('v','l7','L',"Tu l'aimes bien, Brigitte ?",.88),('+',1.2),
('v','m6','M',"Oui, beaucoup.",.84),('+',.45),('e','gone'),('+',4.8),
('v','m7','M',"Léo ? Dis-moi un mensonge.",.86),('+',1.1),('v','l8','L',"Tu n'as pas vieilli.",.86),('+',.45),
('e','back'),('+',3.8),('v','m8','M',"Attends. Quoi ?",.86),('e','fin'),('+',3.5)]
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

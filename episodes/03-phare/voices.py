import numpy as np,json,soundfile as sf
from kokoro_onnx import Kokoro
from vtest import asr,f0
from scipy.signal import resample
k=Kokoro('voix/k.onnx','voix/voices.bin');V=k.voices;fr=V['ff_siwis']
VO={'N':((fr*.94+V['af_heart']*.06).astype(np.float32),1.),'R':((fr*.35+V['im_nicola']*.65).astype(np.float32),.84)}
TOUR=2.5 # durée d'un tour de lumière
SR=24000;FPS=30
# (type, id, ...) ; '+' = pause
# 'c' = attendre la prochaine lumière (calage sur le tour, + décalage)
SC=[('+',.95),('e','flash'),('+',1.35),('v','r1','R',"Allô, le phare ? Ici le bateau. Éteignez la lumière.",.88),('+',1.1),
('v','n1','N',"Sans elle, vous allez droit sur les rochers.",.9),('+',.9),
('v','r2','R',"Les rochers ne sont pas le problème. Éteignez.",.84),('+',1.4),
('v','n2','N',"Pourquoi ?",.86),('+',1.6),
('v','r3','R',"Il y a quelqu'un dans votre escalier.",.82),('+',1.3),('e','pas1'),('+',2.3),
('v','n3','N',"La porte est fermée à clé.",.9),('c',1.3),('e','esc'),('+',7.5),('e','escfin'),('+',.5),
('v','r4','R',"Il monte quand la lumière tourne.",.82),('+',1.5),
('v','r5','R',"Ce n'est pas nous que la lumière guide.",.82),('+',1.2),('v','n5','N',"Alors, c'est qui ?",.86),('+',.9),('c',0),('e','porte'),('+',2.1),
('e','levier'),('+',.9),('e','noir'),('+',4.6),
('v','n4','N',"C'est bon ? Il est parti ?",.84),('+',2.6),('e','yeux'),('+',2.4),
('v','r6','R',"Merci, Nora.",.74),('+',1.0),('e','carton'),('+',4.4)]
t=0;L=[];E={};buf=[]
for s in SC:
    if s[0]=='+':t+=s[1]
    elif s[0]=='c':t=E['pas1']+np.ceil((t-E['pas1']-s[1])/TOUR)*TOUR+s[1]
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
json.dump(dict(fps=FPS,N=N,dur=N/FPS,lines=L,ev={k:float(v) for k,v in E.items()},tour=TOUR,EN={w:env(w) for w in VO}),open('tl.json','w'),ensure_ascii=False)
print(N,N/FPS,E)

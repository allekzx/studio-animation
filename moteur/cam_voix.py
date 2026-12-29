# Voix de l'extrait « cameras » : plusieurs voix d'homme essayees, on garde la plus agee et la mieux comprise
import numpy as np,json,soundfile as sf
from st import say
from jeu import jeu
from audition import score
from vtest import asr
from scipy.signal import resample_poly
SR=24000;wd=lambda q:set(''.join(c if c.isalnum() else ' ' for c in q.lower()).split())
def prise(i,tx,voix,sp,g,j,n=5):
    best=None;cl=tx.replace('<breath> ','')
    for v in voix:
        for k in range(n):
            a,sr=say(tx,v,sp*(1+.025*(k-1)));m=score(a,sr);tr=asr(resample_poly(a,160,441).astype(np.float32),16000);ok=len(wd(cl)&wd(tr))/len(wd(cl));q=m[1]+16*ok
            print(i,v,k,'med/ampl',[round(float(x),1) for x in m],tr,flush=True)
            if best is None or q>best[0]:best=(q,a,sr,tr,v)
    a=jeu(best[1],best[2],**j);a=resample_poly(a,80,147);ix=np.where(abs(a)>.003)[0];a=a[max(0,ix[0]-300):ix[-1]+1500];a=a/np.sqrt((a[abs(a)>.02]**2).mean())*.14*g;print('=>',i,best[4],best[3],len(a)/SR);return a
A=[('a1','Z',.75,prise('a1',"<breath> Demain, huit heures douze ! Ne prenez pas l'ascenseur !",(9,),1.02,1.1,dict(peur=.9,souffle=.35,cri=.4),2)),]
t=.75+len(A[0][3])/SR+.7;T1=t;A.append(('a2','Z',t+.8,prise('a2',"Vous montez ?",(9,),.95,.95,{},5)));u=t+.8+len(A[1][3])/SR+.45;A.append(('l1','L',u,prise('l1',"Non... Attendez, sortez de là !",(2,),1.1,1.1,dict(peur=.6,cri=.35,souffle=.2),3)));u+=len(A[2][3])/SR
E=dict(hall=T1,ferme=u-.75,cabine=u+3.1,fin=u+6.0);N=round(E['fin']*30);W=np.zeros(int(N/30*SR)+SR);L=[]
M={}
for i,w,t0,a in A:
    j=int(t0*SR);W[j:j+len(a)]+=a;L.append(dict(id=i,who=w,start=t0,end=t0+len(a)/SR));M.setdefault(w,np.zeros_like(W))[j:j+len(a)]+=a
W=W[:int(N/30*SR)];sf.write('cam_voix.wav',W,SR)
def env(m):
    e=[]
    for f in range(N):
        c=int(f/30*SR);w=m[max(0,c-500):c+700];r=np.sqrt((w**2).mean())/.17;s=abs(np.fft.rfft(w*np.hanning(len(w))));q=np.fft.rfftfreq(len(w),1/SR);c2=(s*q).sum()/(s.sum()+1e-6);e.append([round(float(min(1,r)),3),round(float(np.clip((c2-900)/1600,0,1)),3)])
    return e
json.dump(dict(N=N,ev=E,lines=L,EN={k:env(m) for k,m in M.items()}),open('cam_tl.json','w'));print(E,L)

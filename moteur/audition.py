from st import say
from vtest import asr
import numpy as np,json,soundfile as sf,pickle
from scipy.signal import resample_poly
def pitch(a,sr):
    x=resample_poly(a,1,4);r=sr//4;w=int(.045*r);o=[]
    for i in range(0,len(x)-w,int(.015*r)):
        q=x[i:i+w]*np.hanning(w)
        if np.sqrt((q**2).mean())<.012:continue
        c=np.fft.irfft(abs(np.fft.rfft(q,4*w))**2)[:w];lo,hi=int(r/480),int(r/110);k=lo+np.argmax(c[lo:hi])
        if c[k]>.45*c[0]:o.append(r/k)
    return np.array(o)
def score(a,sr):
    p=pitch(a,sr)
    if len(p)<6:return 0,0,0
    s=12*np.log2(p/np.median(p));e=np.array([np.sqrt((a[i:i+1024]**2).mean()) for i in range(0,len(a)-1024,1024)]);e=e[e>.01];return float(np.median(p)),float(np.percentile(s,92)-np.percentile(s,8)),float(20*np.log10(np.percentile(e,95)/np.percentile(e,30)))
L=[('n1',"Quoi ? Non ! Sans elle, vous allez droit sur les rochers !",1.08),('n2',"<breath> Pourquoi ?",.92),('n3',"Non... Non, la porte est fermée à clé !",1.12),('n5',"Mais alors... c'est qui ?!",1.05),('n4',"<breath> C'est bon ?... Il est parti ?",.85)]
if __name__=='__main__':
    R={}
    for sid in range(5):
        tot=[]
        for i,tx,sp in L:
            best=None
            for k in range(3):
                a,sr=say(tx,sid,sp*(1+.02*(k-1)),16);m=score(a,sr);t=asr(resample_poly(a,160,441).astype(np.float32),16000)
                if best is None or m[1]>best[1][1]:best=(a,m,t)
            R[sid,i]=best;tot.append(best[1][1]);print(sid,i,[round(q,1) for q in best[1]],round(len(best[0])/sr,2),'|',best[2],flush=True)
        print('== voix',sid,'amplitude moyenne',round(np.mean(tot),1))
    pickle.dump(R,open('aud.pkl','wb'))

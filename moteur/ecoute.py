# découpe une prise aux silences et transcrit chaque morceau : python3 ecoute.py fichier.wav
import sys,soundfile as sf,numpy as np
from vtest import asr
from dirige import melodie
from scipy.signal import resample_poly
a,sr=sf.read(sys.argv[1],dtype='float32');h=int(.01*sr);e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)]);on=e>max(.004,.03*e.max());S=[];i=0
while i<len(on):
    if on[i]:
        j=k=i
        while j<len(on) and j-k<22:
            if on[j]:k=j
            j+=1
        if k-i>8:S.append((i*.01,k*.01+.01))
        i=j
    else:i+=1
print('duree %.1f crete %.2f |'%(len(a)/sr,abs(a).max()),asr(resample_poly(a,160,441).astype(np.float32),16000))
for u,v in S:
    x=a[max(0,int((u-.05)*sr)):int((v+.08)*sr)];f,t,w=melodie(x,sr);print('%.2f-%.2f | %s | %d Hz | rms %.3f'%(u,v,asr(resample_poly(x,160,441).astype(np.float32),16000),np.median(f[w]) if w.sum() else 0,np.sqrt((x**2).mean())))

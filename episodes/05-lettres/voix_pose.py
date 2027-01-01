# pose les répliques dirigées (dv_*.wav) sans toucher au minutage : f5.wav, x5.wav, enveloppes des bouches, et liste des images à refaire
import json,shutil,os,numpy as np,soundfile as sf
from scipy.signal import resample_poly
SR=24000
for f in('tf5.json','tx5.json'):
    if not os.path.exists(f+'.v2'):shutil.copy(f,f+'.v2')
F=json.load(open('tf5.json.v2'));X=json.load(open('tx5.json.v2'));LI={l['id']:l for l in F['lines']}
ST={'j3':29.68,'j1':25.62,'j7':42.66,'e2':8.55,'g2':10.60,'j8':51.90,'k0':18.85,'g1':3.66}
N=F['N'];W=np.zeros(int(N/30*SR)+SR*2);M={k:np.zeros_like(W) for k in 'GEJDKM'};FIN={}
for l in F['lines']:
    i=l['id']
    if i=='j2':continue
    a,_=sf.read(f'dv_{i}.wav',dtype='float32');a=resample_poly(a,80,147);a=a/max(1,abs(a).max()/.95);t=ST.get(i,l['start']);j=int(t*SR);W[j:j+len(a)]+=a;M[l['who']][j:j+len(a)]+=a;FIN[i]=t+len(a)/SR
FIN['j2']=30.95
def env(m,n):
    e=[]
    for f in range(n):c=int(f/30*SR);w=m[max(0,c-500):c+700];e.append(round(float(min(1,np.sqrt((w**2).mean())/.17)),3))
    return e
P=set()
def maj(D,nom):
    n=D['N'];old=D['EN'];new={k:env(M[k],n) for k in old}
    for i in range(int(n/2)):
        if any(abs(old[k][q]-new[k][q])>.04 for k in old for q in range(max(0,2*i-2),min(n,2*i+3))):P.add(i)
    D['EN']=new
    for l in D['lines']:l.pop('sfin',None)
    for l in D['lines']:
        if l['id'] in FIN:
            v=round(max(l['end'],FIN[l['id']]),3)
            if v>l['end']+.02:P.update(range(int(l['start']*15),int((v+.3)*15)+1))
            l['sfin']=v
    json.dump(D,open(nom,'w'),ensure_ascii=False)
maj(X,'tx5.json');P={i for i in P if i<232};maj(F,'tf5.json');P={i for i in P if i<935}
sf.write('f5.wav',W[:int(N/30*SR)],SR);n0=int(X['N']/30*SR);w=W[:n0].copy();sf.write('x5.wav',w,SR)
json.dump(sorted(P),open('a_refaire.json','w'));print(len(P),'images dont extrait',sum(i<232 for i in P),{k:round(v,2) for k,v in FIN.items()})

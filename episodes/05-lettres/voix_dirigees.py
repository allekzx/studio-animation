# voix dirigées du film : complète les prises validées par Alex le 31/12 (dv_*.wav), garde la plus claire de plusieurs essais
import numpy as np,soundfile as sf,sys
from dirige import replique,wd
from vtest import asr
from scipy.signal import resample_poly
c=lambda **k:k
R={'g0':(5,"émile ouvre cette porte",1.95,[("Émile !",.92,c(h=2,fin=1,k=1.15,vol=1.25,jj=c(cri=.3))),.16,("Ouvre cette porte !",1.1,c(h=1.5,pente=-3,k=1.2,vol=1.2,jj=c(cri=.3)))]),
'g1':(5,"c'est toi qui m'as écrit ça",1.85,[("C'est toi qui m'as écrit ça ?!",1.05,c(k=1.35,h=1.5,fin=3,vol=1.15,jj=c(cri=.2)))]),
'e1':(8,"oui c'est moi il y a vingt ans",2.25,[("Oui... c'est moi.",.92,c(h=-.5,pente=-2,vol=.9)),.25,("Il y a vingt ans.",.95,c(k=1.35,pente=-2,vol=.85))]),
'g2':(5,"mais alors qui l'a envoyée",2.05,[("Mais alors...",.95,c(k=1.35,fin=2)),.25,("qui l'a envoyée ?",1.0,c(k=1.35,h=1,fin=3))]),
'j0':(0,"oups",.60,[("Oups !",1.0,c(h=2,k=1.2))]),
'd0':(4,"il me demande pardon",1.75,[("Il me demande pardon...",.9,c(k=1.4,pente=-1.5,vol=.9,jj=c(peur=.25)))]),
'k0':(7,"quoi elle m'aimait",1.50,[("Quoi ?!",.95,c(h=2,fin=3,k=1.1,vol=1.15)),.25,("Elle m'aimait ?!",.9,c(k=1.15,h=2,fin=3,vol=1.15))]),
'j4':(0,"allez ce soir vous partez",1.95,[("Allez !",.95,c(h=2,k=1.1,vol=1.15)),.15,("Ce soir, vous partez !",1.05,c(k=1.3,h=1.5,vol=1.1))]),
'j6':(0,"c'est mon écriture",1.40,[("C'est mon écriture.",.85,c(k=1.4,pente=-2,vol=.8,jj=c(peur=.25,souffle=.1)))])}
R["k0"]=(7,"quoi elle m'aimait",1.60,[("Quoi ?!",.92,c(h=1,fin=2,k=1.05,vol=1.15)),.25,("Elle m'aimait ?!",.84,c(k=1.0,h=.8,fin=2,vol=1.15))])
R["j4"]=(0,"allez ce soir vous partez",2.05,[("Allez !",.84,c(h=.8,k=1.0,vol=1.12)),.12,("Ce soir, vous partez !",1.03,c(k=1.25,h=1,vol=1.1))])
for i in sys.argv[1:] or R:
    s,cl,mx,ms=R[i];b=None
    for e in range(3):
        ms2=[m if isinstance(m,float) else (m[0],m[1],dict(m[2],n=7)) for m in ms];a=replique(ms2,s);tr=asr(resample_poly(a,160,441).astype(np.float32),16000);ok=len(wd(cl)&wd(tr))/len(wd(cl));q=ok-max(0,len(a)/44100-mx)
        if b is None or q>b[0]:b=(q,a,tr,ok)
        if ok>.99 and len(a)/44100<=mx:break
    sf.write(f'dv_{i}.wav',b[1],44100);print('>>',i,'%.2f s (max %.2f) %.0f%% | %s'%(len(b[1])/44100,mx,b[3]*100,b[2]),flush=True)

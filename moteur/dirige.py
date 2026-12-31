# voix dirigées : une réplique = morceaux joués séparément ; on garde la prise la plus vivante, puis on amplifie sa mélodie (WORLD)
import numpy as np,pyworld as pw
from scipy.signal import resample_poly
from st import say
from vtest import asr
from jeu import jeu
wd=lambda q:set(''.join(c if c.isalnum() else ' ' for c in q.lower()).split())
def coupe(a,sr):
    ix=np.where(abs(a)>.006*max(1,abs(a).max()/.3))[0];return a[max(0,ix[0]-int(.02*sr)):ix[-1]+int(.05*sr)]
def melodie(a,sr):
    f,t=pw.harvest(a.astype(np.float64),sr,f0_floor=65,f0_ceil=700);v=f>0;return f,t,v
def morceau(tx,sid,sp,n=16,k=1.35,h=0.,pente=0.,fin=0.,vol=1.,jj={},dit=None):
    """k amplifie l'intonation ; h hauteur, pente du début à la fin, fin = dernière syllabe (demi-tons)"""
    import re;cl=dit or re.sub('<[^>]*>','',tx);best=None
    for i in range(n):
        a,sr=say(tx,sid,sp*(1+.02*((i%7)-3)));a=coupe(a,sr);f,t,v=melodie(a,sr)
        if v.sum()<8:continue
        s=12*np.log2(f[v]);et=np.percentile(s,92)-np.percentile(s,8);e=np.sqrt(np.convolve(a**2,np.ones(1200)/1200,'same'))+1e-6;dy=np.std(np.log(e[e>.01]));ok=len(wd(cl)&wd(asr(resample_poly(a,160,441).astype(np.float32),16000)))/len(wd(cl))
        q=30*ok+min(et,13)+3*min(dy,1.2)
        if best is None or q>best[0]:best=(q,a,sr,ok,et)
    _,a,sr,ok,et=best;x=a.astype(np.float64);f,t,v=melodie(a,sr);sp_=pw.cheaptrick(x,f,t,sr);ap=pw.d4c(x,f,t,sr);lg=np.zeros_like(f);m=np.median(np.log2(f[v]));u=np.linspace(0,1,len(f));lg[v]=np.log2(f[v])-m
    d=np.clip(lg*k,-.75,.95)+(h+pente*(u-.5)+fin*np.clip((u-.72)/.28,0,1)**1.5)/12;f2=np.where(v,2**(m+d),0);y=pw.synthesize(f2,sp_,ap,sr)[:len(a)].astype(np.float32);y=jeu(y,sr,**jj);y=y/np.sqrt((y[abs(y)>.02]**2).mean())*.14*vol
    print('   %-34s mots %3.0f%%  ampleur %.1f demi-tons'%(tx,ok*100,et*k),flush=True);return y,sr
def replique(ms,sid):
    S=[]
    for m in ms:
        if isinstance(m,(int,float)):S.append(np.zeros(int(m*44100),np.float32))
        else:S.append(morceau(m[0],sid,m[1],**(m[2] if len(m)>2 else {}))[0])
    return np.concatenate(S)

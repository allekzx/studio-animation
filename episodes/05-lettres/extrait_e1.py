import numpy as np,json,soundfile as sf
from st import say
from jeu import jeu
from audition import score
from vtest import asr
from scipy.signal import resample_poly
SR=24000;TL=json.load(open('tx5.json'));l=next(q for q in TL['lines'] if q['id']=='e1');D=TL['ev']['deux']-.2-l['start'];best=None
for tx in("Oui... Il y a vingt ans.","Oui ! Mais il y a vingt ans.","C'était il y a vingt ans.","Oui, c'est moi. Il y a vingt ans."):
    for k in range(5):
        a,sr=say(tx,8,.96+.03*k);a=resample_poly(a,80,147);ix=np.where(abs(a)>.003)[0];a=a[max(0,ix[0]-300):ix[-1]+1500];d=len(a)/SR
        b=np.random.default_rng(1).normal(0,.012,len(a));tr=asr(resample_poly(a/np.sqrt((a**2).mean())*.08+b,2,3).astype(np.float32),16000);ok=('20' in tr or 'vingt' in tr.lower())+('oui' in tr.lower())*.5+('ans' in tr.lower())*.5;p=score(a,SR)[1]
        print(tx,round(d,2),tr,round(p,1),flush=True)
        if d<D+.15 and (best is None or ok*20+min(p,12)>best[0]):best=(ok*20+min(p,12),a,tx,d,tr)
_,a,tx,d,tr=best;a=jeu(a,SR,peur=.12);a=a/np.sqrt((a[abs(a)>.02]**2).mean())*.14*1.25;print('CHOIX',tx,d,tr)
w,_=sf.read('x5.wav');i=int(l['start']*SR);j=int(l['end']*SR)+200;w[i:j]=0;w[i:i+len(a)]+=a;sf.write('x5.wav',w,SR);l['text']=tx;l['end']=round(l['start']+d,3);m=np.zeros(len(w)+SR);m[i:i+len(a)]=a
for f in range(int(l['start']*30)-2,int(TL['ev']['deux']*30)):c=int(f/30*SR);TL['EN']['E'][f]=round(float(min(1,np.sqrt((m[max(0,c-500):c+700]**2).mean())/.17)),3)
json.dump(TL,open('tx5.json','w'),ensure_ascii=False);print(l,D)

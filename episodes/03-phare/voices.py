import numpy as np,json,soundfile as sf,sys
from st import say
from jeu import jeu
from audition import score
from vtest import asr,f0
from scipy.signal import resample,resample_poly
SR=24000;FPS=30;TOUR=2.5 # durée d'un tour de lumière
NORA=int(sys.argv[1]) if len(sys.argv)>1 else 1;RADIO=6
# 'c' = attendre la prochaine lumière ; ('v',id,qui,texte dit,vitesse,volume,jeu)
SC=[('+',.95),('e','flash'),('+',1.35),('v','r1','R',"Allô, le phare ? Ici le bateau. Éteignez la lumière.",.98,1,{}),('+',1.0),
('v','n1','N',"Quoi ? Non ! Sans elle, vous allez droit sur les rochers !",1.08,1.05,dict(cri=.35)),('+',.8),
('v','r2','R',"Les rochers ne sont pas le problème. Éteignez.",.92,1,{}),('+',1.2),
('v','n2','N',"<breath> Pourquoi ?",.88,1.05,dict(souffle=.2)),('+',1.4),
('v','r3','R',"Il y a quelqu'un dans votre escalier.",.9,1,{}),('+',1.2),('e','pas1'),('+',2.1),
('v','n3','N',"Non... Non, la porte est fermée à clé !",1.12,.95,dict(peur=.8,souffle=.35)),('c',1.3),('e','esc'),('+',7.5),('e','escfin'),('+',.4),
('v','r4','R',"Il monte quand la lumière tourne.",.9,1,{}),('+',1.2),
('v','r5','R',"Ce n'est pas nous que la lumière guide.",.88,1,{}),('+',1.0),('v','n5','N',"Mais alors... c'est qui ?!",1.05,1.2,dict(peur=.6,cri=.55)),('+',.7),('c',0),('e','porte'),('+',2.1),
('e','levier'),('+',.9),('e','noir'),('+',3.9),
('v','n4','N',"<breath> C'est bon ?... Il est parti ?",.85,.7,dict(peur=1.,chuchote=.35,souffle=.3)),('+',1.5),('e','yeux'),('+',3.0),
('v','r6','R',"Merci, Nora.",.78,1.05,{}),('+',.8),('e','carton'),('+',2.9),('c',-.45),('e','retour'),('+',3.1)]
t=0;L=[];E={};buf=[]
for s in SC:
    if s[0]=='+':t+=s[1]
    elif s[0]=='c':t=E['pas1']+np.ceil((t-E['pas1']-s[1])/TOUR)*TOUR+s[1]
    elif s[0]=='e':E[s[1]]=round(float(t),3)
    else:
        _,i,w,tx,sp,g,j=s;best=None;clean=tx.replace('<breath> ','')
        for k in range(5): # plusieurs prises : on garde la plus jouée parmi celles qui se comprennent
            a,sr=say(tx,NORA if w=='N' else RADIO,sp*(1+.02*(k-2)));m=score(a,sr);tr=asr(resample_poly(a,160,441).astype(np.float32),16000)
            wd=lambda q:set(''.join(c if c.isalnum() else ' ' for c in q.lower()).split());ok=len(wd(clean)&wd(tr))/len(wd(clean));q=(m[1] if w=='N' else -abs(m[1]-6))+14*ok
            if best is None or q>best[0]:best=(q,a,tr,m)
        a=jeu(best[1],sr,**j);a=resample_poly(a,80,147);sr=SR
        ix=np.where(abs(a)>.003)[0];a=a[max(0,ix[0]-300):ix[-1]+1500];a=a/np.sqrt((a[abs(a)>.02]**2).mean())*.14*g
        print(i,w,round(t,2),round(len(a)/sr,2),'amplitude',round(best[3][1],1),'|',clean,'|',best[2],flush=True)
        L.append(dict(id=i,who=w,text=clean,start=round(float(t),3),end=round(float(t+len(a)/sr),3)));buf.append((t,a));t+=len(a)/sr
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
json.dump(dict(fps=FPS,N=N,dur=N/FPS,lines=L,ev={k:float(v) for k,v in E.items()},tour=TOUR,EN={w:env(w) for w in 'NR'}),open('tl.json','w'),ensure_ascii=False)
print(N,N/FPS,E)

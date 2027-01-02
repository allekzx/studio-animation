# minutage de l'extrait (sans voix : durées estimées ; avec voix : lit nv_<id>.wav s'ils existent)
import json,re,os,numpy as np,soundfile as sf
L0=[('+',2.35),('o1','O',"Vous vous êtes plaint, vous.",1.45),('+',.45),('n1','N',"Moi ? Jamais. C'est ce bus qui est toujours en retard !",3.3),('+',.12),('e','averse'),('+',1.0),('n2','N',"Et en plus je suis mouillé !",1.55),('+',.15),('e','double'),('+',1.25),('o2','O',"Arrêtez de parler !",1.05),('+',.45),('n3','N',"On peut plus rien dire !",1.45),('+',.12),('e','eclair'),('+',1.75),('e','fin')]
t=0;L=[];E={};W={}
for s in L0:
    if s[0]=='+':t+=s[1]
    elif s[0]=='e':E[s[1]]=round(t,3)
    else:
        i,w,tx,d=s;f=f'nv_{i}.wav'
        if os.path.exists(f):a,sr=sf.read(f);d=len(a)/sr;W[i]=(a,sr)
        L.append(dict(id=i,who=w,text=tx,start=round(t,3),end=round(t+d,3)));t+=d
N=int(np.ceil(t*30));EN={k:np.zeros(N) for k in 'NO'}
for l in L:
    a,b=l['start'],l['end']
    if l['id'] in W:
        x,sr=W[l['id']]
        for k in range(int(a*30),min(N,int(b*30)+1)):c=int((k/30-a)*sr);w=x[max(0,c-int(.02*sr)):c+int(.03*sr)];EN[l['who']][k]=min(1,np.sqrt((w**2).mean())/.17) if len(w) else 0
    else:
        mots=l['text'].split();n=[max(1,len(re.findall('[aeiouyéèêà]+',m.lower()))) for m in mots];poids=[q+(.9 if m[-1] in '.?!,' else .12) for q,m in zip(n,mots)];T=a;u=(b-a)/sum(poids)
        for m,q,p in zip(mots,n,poids):
            for j in range(q):
                c=T+(j+.45)*u;h=.55+.4*((len(m)*7+j*3)%5)/4
                for k in range(N):EN[l['who']][k]=max(EN[l['who']][k],h*np.exp(-((k/30-c)/(.34*u))**2))
            T+=p*u
json.dump(dict(N=N,ev=E,lines=L,EN={k:np.round(v,3).tolist() for k,v in EN.items()}),open('tx7.json','w'),ensure_ascii=False);print(N/30,E,[(l['id'],l['start'],l['end']) for l in L])

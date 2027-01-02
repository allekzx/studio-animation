# extrait réaliste : voix de Hugo et du GPS (prises ZONOS3), minutage, enveloppe de bouche -> travail/tx6.json, x6v.wav
import numpy as np,soundfile as sf,subprocess,json
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;S={}
for n in('hugo','gps'):subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'../episodes/06-gps/zonos_{n}.wav','-ac','1','-ar','44100','/tmp/_s.wav'],check=True);S[n]=sf.read('/tmp/_s.wav',dtype='float32')[0]
def c(n,u,v,g=1):
    x=S[n][max(0,int((u-.06)*sr)):int((v+.14)*sr)].copy();r=np.sqrt((x[abs(x)>.012]**2).mean());x*=.12/r*g;p=int(.015*sr);m=int(.08*sr);x[:p]*=np.linspace(0,1,p);x[-m:]*=np.linspace(1,0,m);return x
D=10.5;L=[('g','Non.',.40,c('gps',4.84,5.05)),('g','Je vous vois…',1.15,c('gps',6.26,6.80)),('g','deux fois.',2.15,c('gps',7.28,7.66)),('h',"C'est qui… l'autre ?",3.75,c('hugo',15.49,16.13,1.25)),('g',"C'est vous.",5.25,c('gps',8.31,9.27)),('g','Vous êtes déjà rentré.',6.80,c('gps',9.81,10.64,1.05))]
H=np.zeros(int(D*sr));G=H.copy()
for w,_,t,x in L:i=int(t*sr);(H if w=='h' else G)[i:i+len(x)]+=x
sf.write('x6h.wav',H,sr);sf.write('x6g.wav',G,sr);e=[]
for k in range(int(D*24)):a=int(k/24*sr);w=H[max(0,a-800):a+1200];e.append(round(float(min(1,np.sqrt((w**2).mean())/.13)),3))
json.dump(dict(D=D,env=e,lines=[dict(w=w,t=tx,a=t,b=round(t+len(x)/sr,3)) for w,tx,t,x in L]),open('tx6.json','w'),ensure_ascii=False);print([(l['t'],l['a'],l['b']) for l in json.load(open('tx6.json'))['lines']])

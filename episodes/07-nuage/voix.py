# découpe les prises ZONOS3 (Norbert seed 5, Odette seed 1) en nv_<id>.wav ; à lancer dans travail/
import numpy as np,soundfile as sf,subprocess
sr=44100;S={}
for n in('norbert','odette'):subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'../episodes/07-nuage/zonos_{n}.wav','-ac','1','-ar','44100','/tmp/_s.wav'],check=True);S[n]=sf.read('/tmp/_s.wav',dtype='float32')[0]
def c(n,u,v,g=1):
    x=S[n][max(0,int((u-.05)*sr)):int((v+.12)*sr)].copy();r=np.sqrt((x[abs(x)>.015]**2).mean());x*=.135/r*(r/.09)**.25*g;p=int(.012*sr);m=int(.07*sr);x[:p]*=np.linspace(0,1,p);x[-m:]*=np.linspace(1,0,m);return x
z=lambda d:np.zeros(int(d*sr),np.float32);N,O='norbert','odette'
D=dict(n1=[c(N,.12,.46,.85),z(.20),c(N,.92,1.25),z(.16),c(N,1.58,2.10),z(.10),c(N,2.50,3.23)],n2=[c(N,4.33,5.24,1.05)],n3=[c(N,6.48,7.25,1.2)],n4=[c(N,8.12,9.39)],n5=[c(N,11.23,11.91)],n6=[c(N,12.49,13.31)],n7=[c(N,14.41,15.35)],o1=[c(O,.21,1.23)],o2=[c(O,1.78,2.68,1.1)],o3=[c(O,3.62,5.02)],o4=[c(O,5.33,7.16)],o5=[c(O,7.52,8.51,.9)])
for k,p in D.items():x=np.concatenate(p);x=np.tanh(x/.8)*.8;sf.write(f'nv_{k}.wav',x,sr);print(k,round(len(x)/sr,2),end=' | ')

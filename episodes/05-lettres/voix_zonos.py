# découpe les prises ZONOS3 et fabrique dv_*.wav (à lancer dans travail/, puis f5_vp.py)
import soundfile as sf,numpy as np,subprocess
from scipy.signal import resample_poly
E='../episodes/05-lettres/';C={}
def src(n):
    if n not in C:subprocess.run(['ffmpeg','-y','-loglevel','error','-i',E+n+'.wav','-ac','1','-ar','44100','/tmp/_s.wav'],check=True);C[n]=sf.read('/tmp/_s.wav',dtype='float32')[0]
    return C[n]
sr=44100;z=lambda d:np.zeros(int(d*sr),np.float32);rms=lambda x:np.sqrt((x[abs(x)>.02]**2).mean())
def c(n,u,v):
    a=src(n);x=a[max(0,int((u-.04)*sr)):int((v+.10)*sr)].copy();p=int(.012*sr);m=int(.05*sr);x[:p]*=np.linspace(0,1,p);x[-m:]*=np.linspace(1,0,m);return x*.14/rms(x)
A='zonos_autres';G='g5';J='zonos_jeanne2'
D={'g0':([c(G,.29,1.65)],1.2),'g1':([c(G,2.87,3.90)],1.12),'g2':([c(G,4.90,5.69)],1.),'e1':([c(A,8.76,9.37),z(.25),c(A,9.95,10.50)],.95),'e2':([c(A,11.32,12.32)],1.),'k0':([c(A,16.87,17.20),z(.05),c(A,17.42,18.01)],1.1),
'm0':([c(A,18.57,19.33)],.95),'d0':([c('zonos_dame',.25,1.69)],.95),'j0':([c(J,.04,.37)],1.),'j7':([c(J,1.33,1.61),z(.40),c(J,2.32,2.77)],.9)}
for k,(p,v) in D.items():x=np.tanh(np.concatenate(p)*v/.95)*.95;sf.write(f'dv_{k}.wav',x,sr);print(k,round(len(x)/sr,2),end=' | ')

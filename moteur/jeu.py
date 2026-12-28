# Jeu d'acteur ajouté après la synthèse : tremblement, souffle, montée en puissance
import numpy as np
from scipy.signal import butter,sosfilt
def jeu(a,sr,peur=0.,souffle=0.,cri=0.,chuchote=0.):
    n=len(a);t=np.arange(n)/sr;rg=np.random.default_rng(int(n)%997)
    if peur: # voix qui tremble : hauteur et volume, irréguliers
        w=np.cumsum(5.6+1.1*np.sin(2*np.pi*.9*t)+.8*np.sin(2*np.pi*2.3*t+1))/sr;d=peur*.00042*sr*np.sin(2*np.pi*w);a=np.interp(np.arange(n)+d,np.arange(n),a);a=a*(1-peur*.22*(.5+.5*np.sin(2*np.pi*w+.9)))
    e=np.sqrt(np.maximum(sosfilt(butter(2,18,'low',fs=sr,output='sos'),a**2),0))
    if souffle or chuchote:
        b=sosfilt(butter(2,[1100,7800],'band',fs=sr,output='sos'),rg.standard_normal(n))*e;a=a*(1-chuchote*.55)+b*(souffle*.45+chuchote*.9)
    if cri: # attaque plus dure : saturation douce et présence
        p=sosfilt(butter(2,[1800,4600],'band',fs=sr,output='sos'),a);a=np.tanh((a+cri*.6*p)*(1+2.2*cri)/ (abs(a).max()+1e-6)*.9)*abs(a).max()
    return a.astype(np.float32)

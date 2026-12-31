import numpy as np,soundfile as sf
from dirige import replique
from scipy.signal import resample_poly
L=[('g0',5,[("Émile !",1.0,dict(h=2,fin=3,vol=1.25,jj=dict(cri=.35))),.18,("Ouvre cette porte !",1.12,dict(h=1.5,pente=-3,vol=1.2,jj=dict(cri=.35)))]),
('e2',8,[("Mais...",.8,dict(h=-1)),.12,("je ne l'ai jamais postée !",1.05,dict(k=1.5,h=1.5,fin=2))]),
('k0',7,[("Quoi ?!",1.0,dict(h=3,fin=5,vol=1.15)),.35,("Elle m'aimait ?!",.98,dict(k=1.5,h=2.5,fin=5,vol=1.15))]),
('j1',0,[("<breath> Oh !",.9,dict(h=2,fin=2,dit='oh')),.3,("Il y a quelqu'un ?",.95,dict(k=1.5,fin=4,vol=.85))]),
('j3',0,[("Les lettres qu'on écrit...",.9,dict(k=1.5,fin=1.5)),.4,("et qu'on n'ose pas envoyer.",.86,dict(k=1.4,h=-1,pente=-3,vol=.85,jj=dict(souffle=.15)))]),
('j4',0,[("Allez !",1.05,dict(h=3,fin=2,vol=1.15)),.15,("Ce soir, vous partez !",1.08,dict(k=1.6,h=2,fin=2,vol=1.1))]),
('j5',0,[("Pour maman...",.82,dict(k=1.4,h=-.5,pente=-2,vol=.75,jj=dict(souffle=.2)))]),
('j7',0,[("Non.",.85,dict(h=1,fin=-3,vol=.85)),.5,("Pas celle-là.",.85,dict(k=1.4,pente=-3,vol=.75,jj=dict(peur=.2)))]),
('m0',3,[("Jeanne ?",.88,dict(k=1.5,h=1,fin=4))]),
('j8',0,[("J'ai...",.8,dict(h=1,vol=.75,jj=dict(peur=.25))),.45,("du courrier pour toi.",.86,dict(k=1.5,h=1,pente=-1,fin=1.5,vol=.85,jj=dict(peur=.2)))])]
B=[];z=np.zeros(int(.7*44100),np.float32)
for i,s,m in L:
    print(i);a=replique(m,s);sf.write(f'dv_{i}.wav',a,44100);B+=[a,z]
A=np.concatenate(B);sf.write('/tmp/dv.wav',A/abs(A).max()*.85,44100);print(len(A)/44100)

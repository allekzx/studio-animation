# finition cinéma : halo, grain, vignette, léger virage
import numpy as np,cv2,sys
a=cv2.imread(sys.argv[1]).astype(np.float32)/255;W,H=(int(x) for x in sys.argv[3].split('x')) if len(sys.argv)>3 else (1080,1920);a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4);k=W/1080
h=np.clip(a-.55,0,1);g=sum(cv2.GaussianBlur(h,(0,0),s*k)*w for s,w in((8,.35),(28,.35),(80,.45)));a=1-(1-np.clip(a,0,1))*(1-np.clip(g,0,1))
y,x=np.mgrid[0:H,0:W];v=1-.34*np.clip(((x/W-.5)/.75)**2+((y/H-.47)/.72)**2,0,1)**1.3;a*=v[...,None];l=a.mean(2,keepdims=True);a=a+(1-l)**6*np.array([.014,.008,.0],np.float32)
r=np.random.default_rng(1);n=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),.7)*1.6;a+=n[...,None]*.014*(.5+1.2*np.sqrt(np.clip(l,0,1)))
cv2.imwrite(sys.argv[2],(np.clip(a,0,1)*255+.5).astype(np.uint8),[1,94])

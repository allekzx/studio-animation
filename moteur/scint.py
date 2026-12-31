import cv2,numpy as np,json,sys
from concurrent.futures import ThreadPoolExecutor as P
f=lambda i:cv2.resize(cv2.imread(f'f5/{i:04d}_ok.png'),(54,96),interpolation=cv2.INTER_AREA).astype(np.float32)
with P(2) as p:A=list(p.map(f,range(935)))
o=[]
for i in range(1,934):
    a,b,c=A[i-1],A[i],A[i+1];d=np.minimum(abs(b-a).max(2),abs(b-c).max(2));e=abs(a-c).max(2);s=((d>28)&(e<20)).mean()
    if s>.012:o.append((i,round(float(s),3)))
print(o)

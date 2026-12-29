import numpy as np,struct,json,sys,os
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter,map_coordinates
rng=np.random.default_rng(4);MESH=os.environ.get('MESH','mesh');os.makedirs(MESH,exist_ok=True)
# ---- SDF
L=lambda *a:np.sqrt(sum(x*x for x in a))
def ell(P,c,r,rx=0,ry=0,rz=0):
    x,y,z=P[0]-c[0],P[1]-c[1],P[2]-c[2]
    if rz:cs,sn=np.cos(-rz),np.sin(-rz);x,y=x*cs-y*sn,x*sn+y*cs
    if ry:cs,sn=np.cos(-ry),np.sin(-ry);x,z=x*cs+z*sn,-x*sn+z*cs
    if rx:cs,sn=np.cos(-rx),np.sin(-rx);y,z=y*cs-z*sn,y*sn+z*cs
    k0=L(x/r[0],y/r[1],z/r[2]);k1=L(x/r[0]**2,y/r[1]**2,z/r[2]**2);return k0*(k0-1)/(k1+1e-9)
def cap(P,a,b,ra,rb=None):
    rb=ra if rb is None else rb;a=np.array(a,float);b=np.array(b,float);d=b-a
    h=np.clip(((P[0]-a[0])*d[0]+(P[1]-a[1])*d[1]+(P[2]-a[2])*d[2])/(d@d),0,1)
    return L(P[0]-a[0]-h*d[0],P[1]-a[1]-h*d[1],P[2]-a[2]-h*d[2])-(ra+(rb-ra)*h)
def su(a,b,k):h=np.maximum(k-abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def ss(a,b,k):h=np.maximum(k-abs(-b-a),0)/k;return np.maximum(a,-b)+h*h*k*.25
def poly(P,pts,r,k=None):
    d=None
    r=np.broadcast_to(r,len(pts))
    for i in range(len(pts)-1):
        e=cap(P,pts[i],pts[i+1],r[i],r[i+1]);d=e if d is None else (np.minimum(d,e) if k is None else su(d,e,k))
    return d
_n=gaussian_filter(rng.standard_normal((64,64,64)),1.3,mode='wrap');_n/=_n.std()
def noise(P,f):return map_coordinates(_n,[np.asarray(p)*f*8 for p in P],order=1,mode='grid-wrap')
SMO=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lin(h):
    c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def build(name,f,lo,hi,res,color,uv=None,ao=(.012,.03,.07,.13),aos=1.0,keep=None):
    ax=[np.arange(l,h+res,res,dtype=np.float32) for l,h in zip(lo,hi)];P=np.meshgrid(*ax,indexing='ij')
    D=f(P).astype(np.float32);v,t,_,_=marching_cubes(D,0,spacing=(res,)*3);v=v+np.array(lo)
    e=res*.6;V=[v[:,i] for i in range(3)]
    def F(q):return f([q[:,0],q[:,1],q[:,2]])
    d0=F(v);n=np.stack([F(v+np.eye(3)[i]*e)-F(v-np.eye(3)[i]*e) for i in range(3)],1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    v=v-n*np.clip(d0,-res,res)[:,None]
    a=np.ones(len(v))
    for d in ao:a*=np.clip(.35+.65*F(v+n*d)/d,.3,1)**(.55*aos)
    c=color(v,n)*(a[:,None]**np.array([.8,1.05,1.1]))
    t=t[:,::-1] if np.einsum('ij,ij->i',np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),n[t[:,0]]).mean()<0 else t
    save(name,v,n,c,uv(v) if uv else np.zeros((len(v),2)),t);return v,n
def save(name,v,n,c,u,t):
    with open(f'{MESH}/{name}.bin','wb') as f:
        f.write(struct.pack('<II',len(v),len(t)*3))
        for a in(v,n,c,u):f.write(np.asarray(a,'<f4').tobytes())
        f.write(np.asarray(t,'<u4').tobytes())
    print(name,len(v),len(t))
RACINE=.42 # assombrissement des racines
def strands(name,paths,r0,cols,sides=5,tip=.15,root=.8,nb=None):
    """paths: (n,k,3)"""
    n,k,_=paths.shape;T=np.gradient(paths,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9
    up=np.where(abs(T[...,1:2])>.9,np.array([1.,0,0]),np.array([0,1.,0]));A=np.cross(T,up);A/=np.linalg.norm(A,axis=2,keepdims=True)+1e-9;B=np.cross(T,A)
    s=np.linspace(0,1,k);pr=(root+(1-root)*np.sin(np.pi*np.minimum(s*1.5,.5)))*(1-(1-tip)*SMO(s,.45,1.));r=np.asarray(r0).reshape(-1,1)*pr[None]
    th=np.arange(sides)/sides*2*np.pi;ct,st=np.cos(th),np.sin(th)
    N=A[:,:,None]*ct[:,None]+B[:,:,None]*st[:,None];Vv=paths[:,:,None]+N*r[:,:,None,None]
    sh=(RACINE+(1-RACINE)*SMO(s,0,.55))[None,:,None,None];C=np.broadcast_to(np.asarray(cols)[:,None,None,:]*sh,Vv.shape)
    base=np.arange(n)[:,None,None]*k*sides+np.arange(k-1)[None,:,None]*sides;j=np.arange(sides);j2=(j+1)%sides
    q=np.stack([base+j,base+j2,base+j+sides,base+j2,base+j2+sides,base+j+sides],-1).reshape(-1,3)
    a,b,c=[Vv.reshape(-1,3)[q[:,i]] for i in range(3)]
    if np.einsum('ij,ij->i',np.cross(b-a,c-a),N.reshape(-1,3)[q[:,0]]).mean()<0:q=q[:,::-1]
    if nb is not None: # normales pliees vers la surface : pas de scintillement
        N=N*.3+nb[:,None,None,:];N=N/np.linalg.norm(N,axis=3,keepdims=True)
    save(name,Vv.reshape(-1,3),N.reshape(-1,3),C.reshape(-1,3),np.zeros((n*k*sides,2)),q)
def grow(f,roots,normals,dirf,length,k=11,lift=.012,wig=.0,hug=0.):
    p=roots.copy();out=[p.copy()];st=(length/(k-1)).reshape(-1,1)
    for i in range(k-1):
        s=i/(k-1);d=dirf(p,normals,s);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;p=p+d*st
        if wig:p=p+rng.normal(0,wig,p.shape)
        for _ in range(2):
            q=f([p[:,0],p[:,1],p[:,2]]);e=.004;g=np.stack([f([p[:,0]+e*(j==0),p[:,1]+e*(j==1),p[:,2]+e*(j==2)])-q for j in range(3)],1);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
            want=lift*min(1,s*3+.15);p=p+g*(np.maximum(want-q,0)-hug*np.maximum(q-want-.002,0))[:,None]
        out.append(p.copy())
    return np.stack(out,1)
def hcol(h,n,var=.18):
    c=lin(h);return np.clip(c*(1+rng.normal(0,var,(n,1)))+rng.normal(0,.006,(n,3)),0,1)
def heightmap(f,name,x,y,z0,z1):
    X,Y=np.meshgrid(x,y,indexing='xy');z=np.full(X.shape,z1);
    for _ in range(90):z=z-np.clip(f([X,Y,z]),-.02,.02)*.8
    json.dump(dict(x0=float(x[0]),x1=float(x[-1]),y0=float(y[0]),y1=float(y[-1]),n=len(x),m=len(y),z=[round(float(q),4) for q in z.ravel()]),open(f'{MESH}/{name}.json','w'))
sx=lambda P:[abs(P[0]),P[1],P[2]]

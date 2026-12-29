# Textures de matières répétables, 1024². R = relief, G = brillance locale (rugosité), B = usure/saleté, A non utilisé.
# Les trois canaux sortent de la même cause physique : une rayure creuse, brille et use au même endroit.
import numpy as np,cv2,os
os.makedirs('tx',exist_ok=True);N=1024;rg=np.random.default_rng(12)
fx=np.fft.fftfreq(N)[None]*N;fy=np.fft.fftfreq(N)[:,None]*N
def noi(lo,hi,ax=1.,ay=1.,p=1.):
    r=np.sqrt((fx/ax)**2+(fy/ay)**2);w=np.where((r>=lo)&(r<=hi),1/np.maximum(r,1)**p,0);f=np.fft.ifft2(np.fft.fft2(rg.standard_normal((N,N)))*w).real;return f/f.std()
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
nrm=lambda x:(x-np.percentile(x,.5))/(np.percentile(x,99.5)-np.percentile(x,.5))
def out(n,h,r,w):cv2.imwrite(f'tx/m_{n}.png',(np.clip(np.stack([w,r,h],-1),0,1)*255).astype(np.uint8));print(n)
def lines(n,L,ang,w0,w1,soft=0,curve=.0):
    im=np.zeros((N*2,N*2),np.float32)
    for _ in range(n):
        x,y=rg.uniform(0,N,2)+N/2;a=ang+rg.normal(0,.25) if ang is not None else rg.uniform(0,np.pi);l=rg.uniform(.2,1)*L;k=rg.normal(0,curve);pts=[(x+np.cos(a+k*s)*l*s,y+np.sin(a+k*s)*l*s) for s in np.linspace(0,1,14)]
        cv2.polylines(im,[np.int32(np.array(pts)*8)],False,float(rg.uniform(.3,1)),int(rg.integers(w0,w1+1)),cv2.LINE_AA,3)
    t=sum(im[a:a+N,b:b+N] for a in(0,N) for b in(0,N));q=np.zeros((N,N),np.float32)
    for a in range(0,2*N,N):
        for b in range(0,2*N,N):q=np.maximum(q,im[a:a+N,b:b+N])
    return cv2.GaussianBlur(q,(0,0),soft,borderType=cv2.BORDER_WRAP if 0 else cv2.BORDER_REFLECT) if soft else q
def cells(n,seed=0):
    r=np.random.default_rng(seed);p=r.uniform(0,N,(n,2));P=np.concatenate([p+[a,b] for a in(-N,0,N) for b in(-N,0,N)]);P=P[(P>-120).all(1)&(P<N+120).all(1)]
    from scipy.spatial import cKDTree
    yy,xx=np.mgrid[0:N,0:N];d,i=cKDTree(P).query(np.stack([xx.ravel(),yy.ravel()],1),k=2);return d[:,0].reshape(N,N),d[:,1].reshape(N,N)
# BOIS verni : veines étirées, pores, rayures, vernis parti par plaques
warp=noi(1,7,.45,1,1.3)*.55;g=np.sin((np.arange(N)[:,None]/N*2*np.pi*11)+warp*3.2+noi(2,20,.12,1,1)*1.1);fib=noi(20,420,.035,1,.35);pore=S(noi(60,480,.05,1,.0),1.5,2.6);scr=lines(120,360,0,1,2,0,.2)
v=S(noi(2,24,.5,1,1.1),.35,1.2);out('bois',.55+.13*nrm(g)-.1+.12*(nrm(fib)-.5)-.33*pore-.3*scr,.34+.4*v+.12*nrm(fib)+.35*scr-.1*g*.5,.62*nrm(g)*.55+.3*nrm(fib)+.35*pore)
# PEINTURE écaillée sur métal : éclats nets, rayures, peau d'orange, coulures de crasse
c=noi(3,130,1,1,.95);chip=S(c,1.75,1.86);rimc=S(c,1.6,1.75)-chip;op=noi(90,300,1,1,.2);sc=lines(90,300,None,1,2,0,.4);gr=nrm(noi(1,30,1,.25,1.2))
out('peinture',.62+.035*op-.34*chip+.12*rimc-.12*sc,.36+.28*gr*.7+.36*chip+.25*sc+.02*op,np.maximum(chip,sc*.55))
# LAITON : brossé, patine, piqûres
br=noi(40,500,.03,1,.0);pt=S(noi(2,40,1,1,1.1),.3,1.5);pit=S(noi(120,400,1,1,0),2.5,3.1);out('laiton',.6+.07*br-.3*pit,.3+.07*br+.4*pt+.3*pit,pt*.85+.4*pit)
# PIERRE mouillée : grain, trous, fissures ; l'eau s'accumule dans les creux et brille
h=nrm(noi(2,300,1,1,1.05));d1,d2=cells(26,3);cr=1-S(d2-d1+noi(8,120,1,1,.7)*5,1.5,8);hole=S(noi(50,260,1,1,.2),2.0,2.7);H=.35+.55*h-.35*cr*S(noi(1,8),-.2,.8)-.3*hole;wet=1-S(H+.1*noi(1,10,1,1,1),.42,.62);out('pierre',H,.86-.66*wet+.1*(nrm(noi(80,400,1,1,0))-.5),wet)
# LAINE : armure sergé, fils tordus, peluches
x=np.arange(N)[None]/N;y=np.arange(N)[:,None]/N;n=64;u=(x*n+y*n)%1;tw=np.sin(np.pi*u)**.7;yn=(.5+.5*np.sin(2*np.pi*(x*n*3-y*n*3)))*.35;fz=lines(5200,34,None,1,1,0,1.2);out('laine',.12+.55*tw+.18*yn+.3*fz+.05*noi(100,400,1,1,0)*.5,.8+.15*fz,.5*nrm(noi(2,40))+.5*fz)
# FIL de tricot : fibres torsadées le long du brin + duvet
f=noi(60,500,1,.12,.1);out('fil',.45+.16*f+.35*lines(4200,46,np.pi/2,1,1,0,1.4),.85+.1*nrm(f),.4*nrm(f)+.6*nrm(noi(3,60)))
# CIRÉ mouillé : plis fins, craquelures, gouttes
cre=noi(4,60,1,1,1.0);fold=1-abs(cre)/1.2;d1,d2=cells(900,5);ck=(1-S(d2-d1,.6,2.6))*S(noi(2,16),.1,1.1);dr=np.zeros((N,N),np.float32)
for _ in range(520):
    a,b=rg.integers(14,N-14,2);r=int(rg.integers(2,11));yy,xx=np.mgrid[-r:r+1,-r:r+1];q=np.sqrt(np.clip(1-(xx**2+yy**2)/r**2,0,1));p=dr[b-r:b+r+1,a-r:a+r+1];p[:]=np.maximum(p,q)
out('cire',.35+.2*np.clip(fold,0,1)-.25*ck+.45*dr,.34+.3*ck+.16*nrm(noi(2,40))-.26*(dr>0),ck*.8+.25*nrm(noi(1,20)))
# PEAU : pores en creux, sillons très fins, rougeurs
d1,d2=cells(6200,9);po=np.exp(-(d1/2.6)**2);fur=1-S(d2-d1,0,2.2);out('peau',.62-.34*po-.12*fur+.04*noi(20,120),.46+.12*po+.1*nrm(noi(3,60)),nrm(noi(2,26,1,1,1.0)))
# CRÉPI/bois peint des murs + rouille de tour
c=noi(2,90,1,.4,1.0);pe=S(c,1.45,1.58);out('mur',.6+.1*nrm(noi(20,300,1,.1,.3))-.3*pe+.1*(S(c,1.3,1.45)-pe),.55+.25*pe+.15*nrm(noi(2,30)),pe)
# EAU : houle fine
w=noi(6,160,1,.55,1.25);out('eau',nrm(w),.2+.0*w,S(noi(3,90,1,.5,1.0),1.0,2.0))
# PATE A MODELER : empreintes de doigts, coups d'ebauchoir, bosses douces
em=np.zeros((N,N));yy,xx=np.mgrid[0:N,0:N]
for _ in range(26):
    a,b=rg.uniform(0,N,2);dx=(xx-a+N/2)%N-N/2;dy=(yy-b+N/2)%N-N/2;t=rg.uniform(0,np.pi);u=dx*np.cos(t)+dy*np.sin(t);v=-dx*np.sin(t)+dy*np.cos(t);q=np.sqrt((u/1.)**2+(v/1.45)**2);w=noi(1,5,1,1,1.)*5;em=np.maximum(em,(.5+.5*np.sin((q+w)/6.2*2))*S(q,95,45)*rg.uniform(.35,1))
bo=nrm(noi(1,14,1,1,1.4));gr=lines(150,190,None,3,9,2.5,.5);out('pate',.45+.4*bo+.2*em-.22*gr,.45+.25*em+.15*bo,.5*nrm(noi(2,20)))
# LAINE FEUTREE : fibres emmelees, petites boules
f1=lines(9000,70,None,1,2,0,2.2);out('feutre',.3+.42*f1+.3*nrm(noi(3,60,1,1,.8)),.9+.08*f1,.5*nrm(noi(6,90))+.4*f1)

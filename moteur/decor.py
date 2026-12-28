from sculpt import *
import cv2
from PIL import Image,ImageDraw,ImageFont
DR=.92;DH=1.98
box=lambda P,c,h,r:L(*[np.maximum(abs(P[i]-c[i])-h[i]+r,0) for i in range(3)])-r+np.minimum(np.maximum(np.maximum(abs(P[0]-c[0])-h[0]+r,abs(P[1]-c[1])-h[1]+r),abs(P[2]-c[2])-h[2]+r),0)
r2=lambda x,y,cx,cy,hx,hy:np.maximum(abs(x-cx)-hx,abs(y-cy)-hy)
def wd(P,f=1.):return .0016*noise([P[0]*3.2,P[1]*.35,P[2]*3.2],f*1.6)+.001*noise(P,3.)
def grain(c,var=.2):
    c=np.asarray(c)
    def f(v,n):
        g=noise([v[:,0]*4+.3*noise(v.T,.4),v[:,1]*.3,v[:,2]*4],2.2);w=SMO(noise(v.T,.9),1.4,2.2)[:,None]*.25;k=c*(1+var*.5*g)[:,None];return k*(1-w)+np.array([.75,.62,.42])*w*c.max()
    return f
# --- porte (x centré)
def door(P):
    x,y,z=P;d=box(P,(0,DH/2,0),(DR/2-.006,DH/2-.008,.024),.012)
    for cy,hy in((.44,.3),(1.36,.44)):
        for cx in(-.2,.2):
            q=r2(x,y,cx,cy,.155,hy);d=np.maximum(d,-np.maximum(np.maximum(q,-q-.05),.013-abs(z)));d=np.minimum(d,np.maximum(q+.05-.0,abs(z)-.021)) ;d=su(d,np.maximum(abs(q)-.008,abs(z)-.029),.01)
    return d-wd(P)
white=np.array([.82,.82,.82])
uvw=lambda v:np.stack([v[:,0]*1.6+v[:,2]*1.6,v[:,1]*.7],1)
build('d_door',door,(-.49,-.02,-.06),(.49,2.02,.06),.0085,grain(white),uv=uvw,ao=(.008,.02,.04),aos=1.5)
def casing(P):
    x,y,z=P;d=None;W=DR/2+.055
    for s in(-1,1):
        e=box(P,(s*W,1.0,0),(.058,1.02,.05),.014);
        for g in(-.022,0,.022):e=ss(e,cap(P,(s*W+g,.22,.056),(s*W+g,1.86,.056),.0085),.008)
        e=su(e,box(P,(s*W,.09,.008),(.067,.09,.056),.014),.01);d=e if d is None else np.minimum(d,e)
    h=box(P,(0,DH+.085,.0),(W+.07,.075,.056),.016);h=su(h,box(P,(0,DH+.165,.012),(W+.1,.022,.075),.018),.02);h=ss(h,cap(P,(-W+.06,DH+.085,.064),(W-.06,DH+.085,.064),.012),.012)
    for s in(-1,1):h=su(h,ell(P,(s*W,DH+.085,.058),(.034,.034,.018)),.008);h=ss(h,ell(P,(s*W,DH+.085,.08),(.014,.014,.012)),.006)
    h=su(h,ell(P,(0,DH+.09,.06),(.07,.04,.03)),.02);d=su(d,h,.012);d=np.minimum(d,box(P,(0,.012,0),(DR/2+.02,.014,.075),.01))
    return d-wd(P)
cream=lin('#e9d6b0')
build('d_case',casing,(-.72,-.01,-.07),(.72,2.2,.11),.0095,grain(cream,.12),uv=uvw,ao=(.01,.03,.06),aos=1.4)
def wains(a,b):
    n=max(1,round((b-a)/.46));w=(b-a)/n
    def f(P):
        x,y,z=P;d=box(P,((a+b)/2,.41,-.01),((b-a)/2+.02,.42,.022),.008);u=(np.clip((x-a)//w,0,n-1)+.5)*w+a;q=r2(x,y,u,.46,w/2-.055,.25)
        d=np.maximum(d,-np.maximum(np.maximum(q,-q-.04),.0-z));d=su(d,np.maximum(abs(q)-.009,abs(z-.012)-.012),.012)
        d=su(d,box(P,((a+b)/2,.835,.012),((b-a)/2+.02,.03,.045),.016),.012);d=su(d,box(P,((a+b)/2,.79,.008),((b-a)/2+.02,.012,.03),.01),.01);d=su(d,box(P,((a+b)/2,.075,.012),((b-a)/2+.02,.08,.034),.014),.012);return d-wd(P)
    return f
X0=[-3.0,-.78-DR/2-.115];X1=[-.78+DR/2+.115,.78-DR/2-.115];X2=[.78+DR/2+.115,3.0]
for i,(a,b) in enumerate((X0,X1,X2)):build(f'd_wains{i}',wains(a,b),(a,-.01,-.04),(b,.89,.08),.0105,grain(cream,.12),uv=uvw,ao=(.01,.03,.06),aos=1.5)
def crown(P):
    x,y,z=P;d=box(P,(0,2.97,0),(3.1,.035,.09),.02);d=su(d,box(P,(0,2.89,-.01),(3.1,.05,.05),.02),.03);t=(x/.12+.5)%1-.5;d=su(d,L(t*.12,(y-2.86),(z-.035))-.026,.012);return d-wd(P)
build('d_crown',crown,(-3,2.78,-.06),(3,3.03,.12),.0125,grain(cream,.1),ao=(.01,.03))
# --- laiton
brass=lambda v,n:lin('#c8922e')*(1+.12*noise(v.T,3))[:,None]
def knob(P):
    d=ell(P,(0,0,.062),(.036,.036,.031));d=su(d,cap(P,(0,0,0),(0,0,.05),.014),.012);r=L(P[0],P[1]);d=su(d,np.maximum(r-.036,abs(P[2]-.005)-.006),.008);d=su(d,np.maximum(abs(r-.03)-.004,abs(P[2]-.01)-.006),.004);d=np.minimum(d,np.maximum(L(P[0],P[1]+.1)-.022,abs(P[2]-.004)-.004));return ss(d,cap(P,(0,-.092,.012),(0,-.112,.012),.005),.003)
build('d_knob',knob,(-.05,-.14,-.01),(.05,.05,.1),.0035,brass,ao=(.006,.015))
def plaque(P):d=box(P,(0,0,0),(.135,.052,.007),.006);q=r2(P[0],P[1],0,0,.122,.04);return su(d,np.maximum(abs(q)-.004,abs(P[2]-.006)-.005),.005)
build('d_plaque',plaque,(-.15,-.07,-.015),(.15,.07,.02),.0036,brass,ao=(.006,.015))
def bell(P):
    r=L(P[0],P[1]);d=np.maximum(r-.034,abs(P[2])-.008)-.004;d=su(d,np.maximum(abs(r-.026)-.003,abs(P[2]-.01)-.006),.004);return d
def bellc(v,n):return np.where((L(v[:,0],v[:,1])<.0165)[:,None],lin('#efe5d0'),brass(v,n))
build('d_bell',lambda P:np.minimum(bell(P),ell(P,(0,0,.012),(.016,.016,.012))),(-.05,-.05,-.02),(.05,.05,.04),.0032,bellc,ao=(.005,))
# --- applique
def arm(P):d=np.maximum(L(P[0]/.05,P[1]/.085)*.05-.05,abs(P[2])-.012);d=su(d,poly(P,[(0,-.02,.01),(0,-.06,.05),(0,-.02,.1),(0,.05,.1)],.0085,.01),.012);d=su(d,ell(P,(0,.055,.1),(.026,.012,.026)),.01);return su(d,ell(P,(0,-.055,.05),(.013,.013,.013)),.008)
build('d_arm',arm,(-.08,-.12,-.03),(.08,.1,.15),.0038,brass,ao=(.006,.015))
def shade(P):
    y=P[1];r=L(P[0],P[2]);th=np.arctan2(P[0],P[2]);R=.075+(.24-y)*.33+.006*np.cos(th*30);d=np.maximum(abs(r-R)-.004,np.maximum(.06-y,y-.24))*.7
    for yy in(.064,.238):d=np.minimum(d,L(r-(.075+(.24-yy)*.33),y-yy)-.0095)
    return d
def shc(v,n):t=((v[:,1]<.075)|(v[:,1]>.228))[:,None];return np.where(t,lin('#b5322b'),lin('#ffe3ae')*(.8+.2*np.cos(np.arctan2(v[:,0],v[:,2])*30))[:,None])
build('d_shade',shade,(-.16,.04,-.16),(.16,.26,.16),.0042,shc,ao=(.006,))
# --- pot, plante
def pot(P):
    y=P[1];r=L(P[0],P[2]);th=np.arctan2(P[0],P[2]);R=np.interp(y,[0,.03,.13,.22,.26,.3],[.09,.105,.15,.155,.135,.15]);d=(r-R)*.8;d=np.maximum(d,np.maximum(-y,y-.29));d=d+.004*np.cos(th*16)*np.exp(-((y-.13)/.05)**2);d=ss(d,np.maximum(r-.125,.262-y),.012);return d-.0015*noise(P,2)
def potc(v,n):
    c=np.tile(lin('#2f5f9a'),(len(v),1));b=((abs(v[:,1]-.21)<.012)|(abs(v[:,1]-.045)<.01))[:,None];c=np.where(b,lin('#f0e2c4'),c);return np.where(((v[:,1]<.275)&(L(v[:,0],v[:,2])<.126)&(v[:,1]>.2))[:,None],lin('#3b2417'),c)*(1+.1*noise(v.T,1.5))[:,None]
build('d_pot',pot,(-.18,-.01,-.18),(.18,.31,.18),.0055,potc,ao=(.01,.03))
V=[];N=[];C=[];T=[];k=0
for i in range(22):
    a=i*2.4;h=.42+.55*rng.random();ou=.12+.2*rng.random();b0=np.array([0,.27,0.]);tp=np.array([np.cos(a)*ou,h,np.sin(a)*ou*.8]);D=np.array([np.cos(a),-.25-.5*rng.random(),np.sin(a)]);D/=np.linalg.norm(D);S_=np.cross(D,[0,1,0]);S_/=np.linalg.norm(S_);U=np.cross(S_,D);ln=.2+.09*rng.random();g0=lin('#2c7a3c')*(.75+.6*rng.random())
    for j in range(9):
        t=j/8;p=b0*(1-t)**2+2*t*(1-t)*np.array([tp[0]*.3,h*.9,tp[2]*.3])+tp*t*t
        for q in range(5):an=q/5*6.283;nn=np.array([np.cos(an),0,np.sin(an)]);V.append(p+nn*.0055);N.append(nn);C.append(lin('#4d8a3a'))
    for j in range(8):
        for q in range(5):x=k+j*5+q;y=k+j*5+(q+1)%5;T+=[[x,y,x+5],[y,y+5,x+5]]
    k+=45;m1,m2=17,13
    for j in range(m1):
        t=j/(m1-1);w=.36*ln*np.sin(np.pi*t**.75)**.8
        for q in range(m2):
            s=(q/(m2-1)*2-1);vn=abs(np.sin((t*9-abs(s)*2.2)*np.pi));c=tp+D*ln*t+S_*w*s-np.array([0,1,0])*(.35*ln*t*t)+U*(abs(s)*w*.35-.004*(1-vn)-.006*(abs(s)<.05));V.append(c);N.append(U+S_*(-s*.5)+D*(.3*np.cos((t*9-abs(s)*2.2)*np.pi)*np.sign(np.sin((t*9-abs(s)*2.2)*np.pi))));C.append(g0*(.65+.5*vn) if abs(s)>.06 else lin('#a9cf7a'))
    for j in range(m1-1):
        for q in range(m2-1):x=k+j*m2+q;T+=[[x,x+1,x+m2],[x+1,x+m2+1,x+m2]]
    k+=m1*m2
N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True);save('d_plant',np.array(V),N,np.array(C),np.zeros((len(V),2)),np.array(T))
# --- paillassons en fibres
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',s)
def mat(nm,lines,b,ed_,fg):
    im=Image.new('RGB',(800,420),b);d=ImageDraw.Draw(im);d.rounded_rectangle((26,26,774,394),24,outline=ed_,width=16)
    for i,(t,s,y) in enumerate(lines):d.text((400,y),t,font=F(s),fill=fg,anchor='mm')
    A=(np.asarray(im)/255.)**2.2;n=9000;x=rng.uniform(-.4,.4,n);z=rng.uniform(-.21,.21,n);px=np.clip(((x+.4)*1000).astype(int),0,799);py=np.clip(((z+.21)*1000).astype(int),0,419);p=np.stack([np.stack([x+rng.normal(0,.006,n)*s,np.full(n,.004+.022*s),z+rng.normal(0,.006,n)*s],1) for s in(0,.5,1.)],1);strands(nm,p,np.full(n,.0033),A[py,px]*rng.uniform(.75,1.2,(n,1)),sides=3,tip=.75,root=1)
mat('d_mat0',[('PAS',120,140),("AUJOURD'HUI",104,272)],'#3d3f4e','#8c8fa4','#f3e6cb');mat('d_mat1',[('BIENVENUE',126,212)],'#8a5a30','#d3a262','#f7ecd4')
# --- cadre, fauteuil, étagère, porte-parapluie, lampadaire
def pic(P):
    q=r2(P[0],P[1],0,0,.26,.33);d=np.maximum(abs(q)-.045,abs(P[2])-.022);d=d-.006;d=ss(d,np.maximum(abs(q-.012)-.006,.02-P[2]),.008);t=(np.where(abs(P[1])/.33>abs(P[0])/.26,P[0],P[1])/.052+.5)%1-.5;d=su(d,L(t*.052,q-.03,P[2]-.024)-.014,.008)
    for a in(-1,1):
        for b in(-1,1):d=su(d,ell(P,(a*.27,b*.34,.02),(.055,.055,.026)),.02);d=ss(d,ell(P,(a*.27,b*.34,.05),(.022,.022,.014)),.012)
    return d
build('d_pic',pic,(-.36,-.43,-.04),(.36,.43,.07),.0062,lambda v,n:lin('#a8752a')*(1+.15*noise(v.T,2))[:,None],ao=(.01,.03),aos=1.5)
def chair(P):
    Q=sx(P);d=box(P,(0,.3,.02),(.33,.11,.3),.07);d=su(d,box(P,(0,.68,-.24),(.32,.4,.1),.09),.06);d=su(d,box(Q,(.37,.42,.02),(.085,.21,.32),.08),.04);d=np.minimum(d,box(P,(0,.46,.05),(.27,.085,.27),.07));
    for a in(-.16,0,.16):
        for b in(.66,.86):d=ss(d,ell(P,(a,b,-.12),(.02,.02,.03)),.05)
    for a in(-.22,.24):d=np.minimum(d,cap(Q,(.34,.2,a),(.36,.0,a*1.1),.03,.018))
    return d-.003*noise(P,1.5)
build('d_chair',chair,(-.5,-.02,-.4),(.5,1.12,.4),.012,lambda v,n:np.where((v[:,1]<.17)[:,None],lin('#5b3520'),lin('#2f7c86'))*(1+.1*noise(v.T,2))[:,None],uv=lambda v:np.stack([v[:,0]+v[:,2],v[:,1]],1)*9,ao=(.015,.05,.1))
bk=[];xx=-.42
while xx<.4:w=rng.uniform(.02,.05);bk.append((xx+w/2,w/2,rng.uniform(.09,.14),lin(['#b5322b','#1d6f70','#d9930f','#efe2c4','#35538f','#6b3d7a'][rng.integers(6)]),rng.integers(0,2)));xx+=w+.004
def shelf(P):
    d=None
    for y in(0,.38):
        e=box(P,(0,y,0),(.47,.018,.1),.008);d=e if d is None else np.minimum(d,e)
        for s in(-1,1):d=su(d,cap(P,(s*.36,y-.1,-.08),(s*.36,y-.01,.06),.012),.015)
    for i,(x,w,h,c,r) in enumerate(bk):d=np.minimum(d,box(P,(x,(0.02 if r else .4)+h,-.01),(w,h,.075),.006))
    return d-.0006*noise(P,3)
def shec(v,n):
    c=grain(lin('#8a5530'))(v,n)
    for x,w,h,k,r in bk:
        m=(abs(v[:,0]-x)<w+.002)&(v[:,1]>(.021 if r else .401))&((v[:,1]<.34)==bool(r));c[m]=k
        c[m&(abs(v[:,1]-(.02 if r else .4)-h*1.6)<.008)]=lin('#e8c35a')
    return c
build('d_shelf',shelf,(-.5,-.13,-.12),(.5,.72,.12),.0085,shec,ao=(.01,.03))
def umb(P):
    y=P[1];r=L(P[0],P[2]);th=np.arctan2(P[0],P[2]);d=np.maximum(abs(r-.1-.012*(y/.42)**2)-.006,np.maximum(-y,y-.42))*.9;d=np.minimum(d,np.maximum(r-.1,y-.02));d=su(d,L(r-.113,y-.42)-.011,.006);d=d+.003*np.cos(th*12)
    a=P[0]+.02-(y-.4)*.12;b=P[2]-(y-.4)*.05;t2=np.arctan2(a,b);u=np.maximum(L(a,b)-np.interp(y,[.1,.3,.62,.74],[.02,.045,.05,.015])-.006*np.cos(t2*8+y*9),np.maximum(.05-y,y-.75))*.7
    h=poly(P,[(.02,.72,.017),(.042,.88,.024),(.05,.93,.027),(.085,.955,.03),(.115,.93,.03),(.115,.895,.03)],[.009,.009,.012,.013,.013,.012],.01);return np.minimum(np.minimum(d,u),h)
def uc(v,n):
    y=v[:,1];r=L(v[:,0],v[:,2]);c=np.tile(lin('#b0832f'),(len(v),1));m=(r<.09)&(y>.05)|(y>.45);c[m]=lin('#7a2350');c[y>.755]=lin('#7a4a26');return c*(1+.12*noise(v.T,2))[:,None]
build('d_umb',umb,(-.14,-.01,-.14),(.16,.99,.14),.0062,uc,ao=(.01,.03))
def win(P):
    q=r2(P[0],P[1],0,0,.42,.55);d=np.maximum(abs(q)-.05,abs(P[2])-.035)-.008;d=np.minimum(d,box(P,(0,0,0),(.022,.56,.028),.008));d=np.minimum(d,box(P,(0,.08,0),(.42,.02,.026),.008));d=su(d,box(P,(0,-.63,.05),(.55,.03,.1),.02),.02);return d-wd(P)
build('d_win',win,(-.6,-.7,-.06),(.6,.64,.18),.01,grain(cream,.1),uv=uvw,ao=(.01,.04))
def curt(P):
    x,y,z=P;w=.018*np.sin(x*62+np.sin(y*3)*.8)+.008*np.sin(x*140+y*2);d=np.maximum(abs(z-w)-.007,np.maximum(abs(x)-.17+.03*np.cos(y*3),abs(y)-.75))*.6;return d
build('d_curt',curt,(-.22,-.77,-.06),(.22,.77,.06),.008,lambda v,n:lin('#c9512f')*(1+.08*noise(v.T,2))[:,None],uv=lambda v:v[:,:2]*14,ao=(.015,.03),aos=1.4)
def puff(P):
    d=ell(P,(0,0,0),(.55,.52,.5))
    for i in range(16):
        a=rng2[i];d=su(d,L(P[0]-a[0]*.5,P[1]-a[1]*.45,P[2]-a[2]*.45)-a[3],.18)
    return d-.03*noise(P,.55)
rng2=[(*(lambda q:q/np.linalg.norm(q))(rng.normal(size=3)),rng.uniform(.22,.36)) for _ in range(16)]
build('puff',puff,(-1,-1,-1),(1,1,1),.05,lambda v,n:np.tile([.93,.9,.84],(len(v),1)),ao=(.08,.2))
# plume volante
from goose import leaf
V_,N_,C_,T_=leaf(1,np.array([[0,0,0.]]),np.array([[0,1.,0]]),np.array([[0,0,1.]]),np.array([.1]),np.array([.019]),np.array([.02]),np.array([[.9,.88,.83]]));save('feather',V_,N_,C_,np.zeros((len(V_),2)),T_)
# ===== textures couleur + relief
os.makedirs('tx',exist_ok=True)
def nz(n,s,wrap=True):return (lambda q:(q-q.mean())/q.std())(gaussian_filter(rng.standard_normal((n,n)),s,mode='wrap'))
def out(nm,c,h):cv2.imwrite(f'tx/{nm}.jpg',np.clip(c[...,::-1],0,255).astype(np.uint8),[1,93]);cv2.imwrite(f'tx/{nm}_h.png',np.clip(h*255,0,255).astype(np.uint8))
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def paper(nm,base,mid,acc,n=1024):
    from cairocffi import ImageSurface,Context,FORMAT_A8
    def mask(f):
        s=ImageSurface(FORMAT_A8,n,n);c=Context(s);
        for ox in(-1,0,1):
            for oy in(-1,0,1):
                for sh in((0,0),(.5,.5)):c.save();c.scale(n,n);c.translate(ox+sh[0]+.25,oy+sh[1]+.25);f(c);c.restore()
        return np.frombuffer(s.get_data(),np.uint8).reshape(n,-1)[:,:n]/255.
    def leafp(c,x,y,a,l,w):c.save();c.translate(x,y);c.rotate(a);c.move_to(0,0);c.curve_to(w,-l*.3,w*.8,-l*.8,0,-l);c.curve_to(-w*.8,-l*.8,-w,-l*.3,0,0);c.fill();c.restore()
    def A(c):
        for s in(-1,1):
            for y,a,l in((.15,.5,.13),(.08,.75,.15),(0,.95,.15),(-.07,.7,.12)):leafp(c,0,y,s*a,l,.034)
            c.set_line_width(.011);c.move_to(0,.2);c.curve_to(s*.16,.2,s*.2,.08,s*.13,.03);c.stroke();c.arc(s*.13,.05,.018,0,7);c.fill()
        leafp(c,0,-.08,0,.15,.05)
    def B(c):
        c.arc(0,.2,.02,0,7);c.fill()
        for s in(-1,1):c.arc(s*.055,-.185,.011,0,7);c.fill();c.arc(s*.13,.05,.0085,0,7);c.fill()
        leafp(c,0,-.1,0,.09,.022)
    a,b=mask(A),mask(B);fib=nz(n,.8);bl=nz(n,60);c=hx(base)[None,None]*(1-a[...,None])+hx(mid)*a[...,None];c=c*(1-b[...,None])+hx(acc)*b[...,None];c=c*(1+.02*fib+.045*bl)[...,None];h=.3+.45*gaussian_filter(a,2.2,mode='wrap')+.2*gaussian_filter(b,2,mode='wrap')+.03*fib;out(nm,c,h)
paper('wall','#2b827d','#43a59d','#e9bd55');paper('ap0','#dba03a','#ecc06a','#b9552f');paper('ap1','#5f4f92','#7d6cb3','#e6c7e0')
def floor(n=2048,t=14):
    s=n/t;Y,X=np.mgrid[0:n,0:n];i=(X//s).astype(int);j=(Y//s).astype(int);x=X%s/s;y=Y%s/s;e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))+.0022*nz(n,3);ti=SMO(e,.014,.032);r=rng.uniform(-1,1,(t,t));tx,ty=rng.uniform(-1,1,(2,t,t));c=np.where(((i+j)%2)[...,None],hx('#efdfc0'),hx('#b64c30'));mb=nz(n,14);v=np.exp(-(nz(n,22)/.09)**2);c=c*(1+.07*r[j,i]+.04*mb-.1*v*((i+j)%2))[...,None];ch=SMO(nz(n,5),2.1,2.5)*(1-SMO(e,.05,.13));c=c*(1-.45*ch[...,None]);c=c*ti[...,None]+hx('#5c3b30')*(1-ti[...,None]);wr=nz(n,90);c=c*(1-.05*np.maximum(wr,0))[...,None];out('floor',c,(.35+.45*SMO(e,.015,.075)-.25*ch+.06*(tx[j,i]*(x-.5)+ty[j,i]*(y-.5))*2+.008*nz(n,1.5)))
floor()
def parquet(n=1024):
    c=np.zeros((n,n,3));h=np.zeros((n,n));w=n//8
    for k in range(8):
        o=rng.integers(0,n);ln=n//2
        for m in range(2):
            v=rng.uniform(.8,1.15);g=gaussian_filter(rng.standard_normal((ln,w)),(40,1.2));g/=g.std();col=hx('#9a5d31')*v*(1+.07*g)[...,None];hh=np.full((ln,w),.7)+.05*g;hh[:3]=hh[-3:]=.1;hh[:,:3]=hh[:,-3:]=.1;col[:3]*=.4;col[:,:3]*=.4;ys=(np.arange(ln)+o+m*ln)%n;c[ys,k*w:(k+1)*w]=col;h[ys,k*w:(k+1)*w]=hh
    out('parq',c,h)
parquet()
sky=np.linspace(0,1,256)[:,None,None]*(hx('#fbe6c8')-hx('#8fc4e6'))+hx('#8fc4e6');cv2.imwrite('tx/sky.jpg',np.repeat(sky,256,1)[...,::-1].astype(np.uint8))

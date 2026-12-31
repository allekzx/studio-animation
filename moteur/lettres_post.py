# Finitions des styles de « Les lettres jamais envoyées » : broderie, timbres graves, monde ecrit a la main, flou de la boite
import cv2,numpy as np,json,sys
from PIL import Image,ImageDraw,ImageFont
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
rd=lambda n:cv2.imread(n).astype(np.float32)/255
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)/255
R=np.random.default_rng(4)
def couches(n,k):
    c=cv2.imread(f'l_{n}_col.png',-1);t=cv2.imread(f'l_{n}_ton.png',0);d=cv2.imread(f'l_{n}_dir.png',-1);H,W=t.shape;S=(int(W*k),int(H*k))
    L=json.load(open(f'l_{n}_lig.json'));[l.update(p=[[x*k,y*k] for x,y in l['p']],w=l['w']*k) for l in L]
    dd=d;out=[]
    for l in L:
        if 'id' not in l:out.append(l);continue
        seg=[]
        for q in l['p']:
            i,j=int(q[1]/k),int(q[0]/k);ok=0<=i<H and 0<=j<W and dd[i,j,1]==l['id']%256
            if ok:seg.append(q)
            if (not ok or q is l['p'][-1]) and len(seg)>1:out.append({**l,'p':seg})
            if not ok:seg=[]
    L=out
    return cv2.resize(c,S,interpolation=cv2.INTER_CUBIC),cv2.resize(t,S,interpolation=cv2.INTER_LINEAR).astype(np.float32)/255,cv2.resize(d,S,interpolation=cv2.INTER_NEAREST),L
def fil(O,Hm,p,c,w):   # un brin : ombre, corps, torsion, reflet
    q=np.int32(np.array(p)*16);c=np.clip(c,0,1);f=lambda im,v,ep,o=(0,0):cv2.polylines(im,[q+np.int32(np.array(o)*16)],False,v,max(1,int(round(ep))),cv2.LINE_AA,4)
    f(O,tuple(map(float,c*.52)),w+1.6,(.7,.9));f(O,tuple(map(float,c)),w);f(O,tuple(map(float,np.clip(c*1.13+.055,0,1))),max(1,w*.36),(-w*.14,-w*.18));f(Hm,1.,w+1)
def toile(H,W,c,k):
    y,x=np.mgrid[0:H,0:W].astype(np.float32);p=5.0*k;jx=G(R.standard_normal((H,W)).astype(np.float32),9)*9;a=np.repeat(G(R.standard_normal((H//int(p)+2,W//40+2)).astype(np.float32),.8),int(p),0);a=cv2.resize(a,(W,H));b=cv2.resize(G(R.standard_normal((H//40+2,W//int(p)+2)).astype(np.float32),.8),(W,H))
    u=(x+jx*.55)/p;v=(y+jx*.55)/p;ch=(np.floor(u)+np.floor(v))%2;tr=np.where(ch>0,np.sin((u%1)*np.pi)**.7,np.sin((v%1)*np.pi)**.7);l=.62+.38*tr+.10*np.where(ch>0,b,a)+.02*R.standard_normal((H,W));return np.clip(c*l[...,None],0,1).astype(np.float32),x,y
def broderie():
    k=1.25;C,T,D,L=couches('broderie',k);H,W=T.shape;O,x,y=toile(H,W,hx('#e6d6b4')*1.06,k)
    # la dechirure
    ys=np.arange(H);ax=W*(.612)+np.cumsum(R.normal(0,1.6,H))*.5+14*np.sin(ys/63)+9*np.sin(ys/23);larg=np.interp(ys/H,[0,.17,.30,.45,.62,.8,1],[0,0,5,26,66,120,175])*k;b1=larg/2+3*np.sin(ys/5.)+5*G(R.standard_normal((H,1)).astype(np.float32),2)[:,0]*2;g=ax-b1;d=ax+b1
    trou=((x>g[:,None])&(x<d[:,None])&(larg[:,None]>1)).astype(np.float32);trou=G(trou,.8)
    Hm=np.zeros((H,W),np.float32);E=O.copy();al=C[...,3]>150;ids=D[...,1].astype(int)+256*(D[...,0].astype(int)-1);sat=al&(D[...,3]>250)
    # ombre portee de la broderie
    om=G(np.roll(sat.astype(np.float32),(5,4),(0,1)),5);E*=(1-.34*om*(1-sat))[...,None]
    for i in np.unique(ids[sat]):
        m=(ids==i)&sat;n=m.sum()
        if n<60:continue
        yy,xx=np.where(m);y0,y1,x0,x1=yy.min(),yy.max(),xx.min(),xx.max();me=cv2.erode(m[max(0,y0-3):y1+4,max(0,x0-3):x1+4].astype(np.uint8),np.ones((2,2)));oy,ox=max(0,y0-3),max(0,x0-3)
        dd=D[...,2][m];a=np.bincount(dd).argmax()/255*np.pi;col=np.median(C[m][:,:3],0)/255;col=col.astype(np.float32);ca,sa=np.cos(a),np.sin(a);cx,cy=(x0+x1)/2,(y0+y1)/2;r=np.hypot(x1-x0,y1-y0)/2+6;w=3.3*k;Ln=(17 if n<2500 else 27)*k
        va=np.array([.0,.0,.0])
        for j,q in enumerate(np.arange(-r,r,w*.82)):
            u=np.arange(-r,r,2.);px=cx+u*ca-q*sa;py=cy+u*sa+q*ca;ii=np.round(py-oy).astype(int);jj=np.round(px-ox).astype(int);ok=(ii>=0)&(jj>=0)&(ii<me.shape[0])&(jj<me.shape[1]);ok[ok]=me[ii[ok],jj[ok]]>0
            if not ok.any():continue
            e=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0]));br=.5*np.sin(j*.37+i)+R.normal(0,.5)
            for s,f in zip(e[::2],e[1::2]):
                s0=s*2-r;f0=(f-1)*2-r
                if f0-s0<2.5:f0=s0+2.5
                cut=[s0]
                if f0-s0>Ln*1.7:
                    z=s0+Ln*(.35+.65*((j*.618)%1))
                    while z<f0-Ln*.45:cut.append(z+R.normal(0,2));z+=Ln*R.uniform(.85,1.15)
                cut.append(f0)
                for A,B in zip(cut,cut[1:]):
                    A-=1.2;B+=1.2;c=col*(1+.05*br+R.normal(0,.035))+R.normal(0,.008,3);o=R.normal(0,.35,2);fil(E,Hm,[(cx+A*ca-(q+o[0])*sa,cy+A*sa+(q+o[0])*ca),(cx+B*ca-(q+o[1])*sa,cy+B*sa+(q+o[1])*ca)],c,w)
    def tige(l,Lq=15):
        p=np.array(l['p']);c=hx(l['c']);w=l['w'];n=max(1,int(round(Lq*k/3/k/1.)));w1=min(w,4.6*k);nb=max(1,int(round(w/w1)))
        t=np.gradient(p,axis=0) if len(p)>1 else np.array([[1,0]]);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-6;N=np.stack([-t[:,1],t[:,0]],1)
        for e in range(nb):
            q=p+N*(e-(nb-1)/2)*w1*.9;s=0
            while s<len(q)-1:
                f=min(len(q)-1,s+n);z=q[s:f+1].copy();z[0]-=N[s]*w1*.22;z[-1]+=N[f]*w1*.22;fil(E,Hm,z,c*(1+R.normal(0,.05)),w1);s=max(s+1,f-1) if f<len(q)-1 else f
    for l in L:tige(l)
    # la dechirure ouvre la toile par-dessus le bas de la broderie : fond sombre, bords effiloches
    prof=np.clip((x-g[:,None])/(np.maximum(d-g,1))[:,None],0,1);nuit=np.stack([.20*np.ones_like(x),.105*np.ones_like(x),.085*np.ones_like(x)],2)*(.35+.65*prof)[...,None];E=E*(1-trou[...,None])+nuit.astype(np.float32)*trou[...,None];E=E.astype(np.float32).copy()
    li=hx('#e6d6b4')
    for i in range(int(H*.3),H,3):
        for bord,s in((g,1),(d,-1)):
            if R.random()<.75:
                l0=R.uniform(4,16)*k*np.interp(larg[i],[0,60],[.3,1.2]);a=R.normal(0,.5);fil(E,Hm,[(bord[i]-s*5,i),(bord[i]+s*l0*.5,i+l0*.2*a),(bord[i]+s*l0,i+l0*(a+.35))],li*R.uniform(.78,1.05),1.4*k)
    # points de croix rouges qui referment, du haut vers l'aiguille
    ro=hx('#d0301f');yp=[];yy=int(H*.095);fin=int(H*.585)
    while yy<fin:yp.append(yy);yy+=int(31*k)
    e=lambda i:larg[i]/2+17*k
    sh=np.zeros((H,W),np.float32)
    for i in yp:
        q=min(H-1,i+int(25*k));
        for A,B in(((ax[i]-e(i),i),(ax[q]+e(q),q)),((ax[i]+e(i),i),(ax[q]-e(q),q))):cv2.line(sh,(int(A[0]+3),int(A[1]+5)),(int(B[0]+3),int(B[1]+5)),1.,int(6*k),cv2.LINE_AA)
    E*=(1-.4*G(sh,3))[...,None]
    for i in yp:
        q=min(H-1,i+int(25*k))
        for A,B in(((ax[i]-e(i),i),(ax[q]+e(q),q)),((ax[i]+e(i),i),(ax[q]-e(q),q))):fil(E,Hm,[A,B],ro*R.uniform(.94,1.06),6*k)
    # le fil libre : du dernier point au chas de l'aiguille, puis une boucle
    def libre(P,w):
        P=np.array(P,float);t=np.linspace(0,1,len(P));T_=np.linspace(0,1,260);from scipy.interpolate import CubicSpline;z=np.stack([CubicSpline(t,P[:,0])(T_),CubicSpline(t,P[:,1])(T_)],1);s=np.zeros((H,W),np.float32);cv2.polylines(s,[np.int32(z+[7,12])],False,1.,int(w),cv2.LINE_AA);E[:]=E*(1-.42*G(s,5))[...,None];fil(E,Hm,z,ro,w)
        for u in range(0,259,3):
            v=z[u];tt=z[u+1]-z[u];tt/=np.linalg.norm(tt)+1e-6;nn=np.array([-tt[1],tt[0]]);cv2.line(E,tuple(np.int32((v-nn*w*.38-tt*w*.3)*16)),tuple(np.int32((v+nn*w*.38+tt*w*.3)*16)),tuple(map(float,ro*.72)),1,cv2.LINE_AA,4)
    ch=np.array([806+25.3,1010-252])*k;i=yp[-1]+int(25*k);libre([(ax[i]+e(i),i),(ax[i]+e(i)+34*k,i-40*k),(ch[0]+70*k,ch[1]+120*k),(ch[0]+58*k,ch[1]-38*k),tuple(ch)],6*k)
    # lumiere rasante sur le relief et vignettage
    h=G(Hm,1.2);lu=(cv2.Sobel(G(cv2.cvtColor(E,cv2.COLOR_BGR2GRAY),1),cv2.CV_32F,1,0)*0);E*=(1+np.clip((G(sat.astype(np.float32),7)-G(np.roll(sat.astype(np.float32),(7,6),(0,1)),7))*.16,-.12,.12))[...,None]
    E*=(1.06-.30*np.clip(((x/W-.42)/.8)**2+((y/H-.40)/.8)**2-.08,0,1))[...,None];cv2.imwrite('d_broderie.png',np.clip(E,0,1)*255)
def graver(n,k,per=6.2):
    C,T,D,L=couches(n,k);H,W=T.shape;y,x=np.mgrid[0:H,0:W].astype(np.float32);c=C[...,:3].astype(np.float32)/255;a=D[...,2].astype(np.float32)/255*np.pi;nz=G(R.standard_normal((H,W)).astype(np.float32),7);nz/=nz.std();T=np.clip(T+.012*nz,0,1)
    f=G(T,5)*5.5   # la taille se courbe avec le modele
    def tr(an,pe,lo,hi):
        ph=(-x*np.sin(an)+y*np.cos(an))/pe+f+.05*nz;d=np.abs((ph%1)-.5)*2;w=np.clip((hi-T)/(hi-lo),0,1);return np.clip((d-(1-w*.86))*pe*.5+.5,0,1)*(w>.02)
    t1=tr(a,per,.1,1.02);t2=tr(a+1.05,per,.1,.62);som=c*.36+hx('#0e2f30')*.12;cl=np.clip(c*1.06+.02,0,1);O=cl*(1-t1[...,None])+som*t1[...,None];O=O*(1-t2[...,None]*.85)+som*t2[...,None]*.85
    idd=D[...,1].astype(np.float32)+D[...,0]*7.;b=((np.abs(idd-np.roll(idd,1,0))>0)|(np.abs(idd-np.roll(idd,1,1))>0)).astype(np.float32);gr=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY);st=np.clip(np.sqrt(cv2.Sobel(gr,cv2.CV_32F,1,0)**2+cv2.Sobel(gr,cv2.CV_32F,0,1)**2)*3,0,1);b=np.clip(G(cv2.dilate(b*(G(st,2)>.12),np.ones((3,3))),.8)*1.25,0,1)[...,None];O=O*(1-b*.9)+hx('#0c2526')*b*.9
    O=O.astype(np.float32).copy()
    for l in L:cv2.polylines(O,[np.int32(np.array(l['p'])*16)],False,tuple(map(float,hx(l['c']))),max(1,int(round(l['w']))),cv2.LINE_AA,4)
    return O
def F(n,s):return ImageFont.truetype(f'pol/{n}.ttf',s)
def timbre(img,titre,val,fond,enc,larg):
    # image + cadre + dentelure ; rend BGRA
    h,w=img.shape[:2];m=int(w*.075);bas=int(w*.17);W,H=w+2*m,h+2*m+bas;P=Image.new('RGB',(W,H),fond);d=ImageDraw.Draw(P);P.paste(Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)[...,::-1]),(m,m));e=max(2,w//230);d.rectangle((m-2*e,m-2*e,W-m+2*e,m+h+2*e),outline=enc,width=e)
    f=F('limelight',int(w*.066));f2=F('limelight',int(w*.115));y=m+h+(bas+m*.6)/2;tw=d.textlength(titre,font=f);vw=d.textlength(val,font=f2);mx=W-2*m-vw-w*.05
    if tw>mx:f=F('limelight',int(w*.066*mx/tw))
    d.text((m,y),titre,font=f,fill=enc,anchor='lm');d.text((W-m,y),val,font=f2,fill='#cf3f2a',anchor='rm')
    a=np.array(P)[...,::-1].astype(np.float32)/255;A=Image.new('L',(W*2,H*2),255);q=ImageDraw.Draw(A);n=max(12,round(W/larg));r=W/n*.31*2
    for i in range(n+1):
        X=i*W/n*2
        for Y in(0,H*2):q.ellipse((X-r,Y-r,X+r,Y+r),fill=0)
    nn=round(H/(W/n))
    for i in range(nn+1):
        Y=i*H/nn*2
        for X in(0,W*2):q.ellipse((X-r,Y-r,X+r,Y+r),fill=0)
    al=np.array(A.resize((W,H),Image.LANCZOS)).astype(np.float32)/255;return np.dstack([a,al])
def poser(O,S,cx,cy,ang,k,omb=.5):
    H,W=O.shape[:2];h,w=S.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),ang,k);M[:,2]+=[cx-w/2,cy-h/2];Q=S.copy();Q[...,:3]*=Q[...,3:];q=cv2.warpAffine(Q,M,(W,H),flags=cv2.INTER_AREA if k<.6 else cv2.INTER_LINEAR);a=q[...,3:];s=G(np.roll(a[...,0],(14,9),(0,1)),14)*.7+G(np.roll(a[...,0],(4,3),(0,1)),3)*.5;O=O*(1-omb*np.clip(s,0,1)[...,None]);return O*(1-a)+q[...,:3]
def timbres():
    W,H=1800,2250;y,x=np.mgrid[0:H,0:W].astype(np.float32);fi=G(R.standard_normal((H,W)).astype(np.float32),1.2);fi/=fi.std();fl=G(R.standard_normal((H,W)).astype(np.float32),60);fl/=fl.std();O=hx('#ead9b6')*(1+.018*fi+.022*fl)[...,None]
    # liseré par avion
    b=64;ph=((x+y)/150)%1;bord=(np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y))<b);O=np.where((bord&(ph<.36))[...,None],hx('#cf3f2a')*(1+.03*fi)[...,None],O);O=np.where((bord&(ph>.5)&(ph<.86))[...,None],hx('#1d4a5c')*(1+.03*fi)[...,None],O)
    O=O.astype(np.float32);P=Image.fromarray((np.clip(O,0,1)*255).astype(np.uint8)[...,::-1]);d=ImageDraw.Draw(P);f=F('homemade-apple',62);
    for i,t in enumerate(['À mon frère Gaston,','la maison d\'en face']):d.text((140,1900+i*120),t,font=f,fill='#22346b')
    O=np.array(P)[...,::-1].astype(np.float32)/255
    a=timbre(graver('timbre2',1.0),'LA BOÎTE CONDAMNÉE','0 F','#f5ead0','#123b3a',46);c=timbre(graver('timbre3',1.0),'LA CHAISE VIDE','20 ANS','#f5ead0','#123b3a',46);g=timbre(graver('timbre',1.12),'LETTRES JAMAIS ENVOYÉES','1','#f5ead0','#123b3a',52)
    O=poser(O,a,1462,500,4,.50);O=poser(O,c,1455,1245,-3.5,.52);O=poser(O,g,650,925,1.3,.70,.6)
    # cachet de la poste
    K=Image.new('L',(W,H),0);d=ImageDraw.Draw(K);cx,cy,r=1330,1790,190
    for q,e in((r,9),(r-62,5)):d.ellipse((cx-q,cy-q,cx+q,cy+q),outline=255,width=e)
    def arc(t,rr,a0,a1,s,inv=0):
        ff=F('limelight',s);n=len(t)
        for i,ch in enumerate(t):
            an=np.radians(a0+(a1-a0)*i/(n-1));z=Image.new('L',(120,120),0);ImageDraw.Draw(z).text((60,60),ch,font=ff,fill=255,anchor='mm');z=z.rotate(-np.degrees(an)-90+(180 if inv else 0),resample=Image.BICUBIC);K.paste(255,(int(cx+rr*np.cos(an))-60,int(cy+rr*np.sin(an))-60),z)
    arc('POSTES DE NUIT',r-32,-165,-15,40);arc('VINGT ANS APRÈS',r-32,160,20,34,1);d.text((cx,cy-34),'31 · 12',font=F('limelight',56),fill=255,anchor='mm');d.text((cx,cy+34),'MINUIT',font=F('limelight',46),fill=255,anchor='mm')
    for i in range(6):d.line([(cx+r+4+u,cy-120+i*48+15*np.sin(u/42)) for u in range(0,185,4)],fill=255,width=9,joint='curve')
    k=np.array(K.rotate(9,center=(cx,cy),resample=Image.BICUBIC)).astype(np.float32)/255;us=np.clip(1.0+.33*G(R.standard_normal((H,W)).astype(np.float32),2)*5+.25*fl,.15,1);k=(k*us*.86)[...,None];O=O*(1-k)+O*hx('#1b2233')*1.1*k
    O*=(1.03-.22*np.clip(((x/W-.45)/.8)**2+((y/H-.45)/.8)**2-.1,0,1))[...,None];cv2.imwrite('d_timbre.png',np.clip(O,0,1)*255)
TX="mon cher gaston vingt ans que je recommence cette lettre et vingt ans que je la range dans le tiroir du buffet tu avais raison pour la barque et j'avais tort pour tout le reste la maison est grande le soir je garde ta chaise près du poêle personne ne s'y assoit je connais encore ton pas dans l'escalier si tu lis ces mots c'est que quelqu'un aura été plus courageux que moi reviens quand tu veux la clé est toujours sous la pierre ton frère émile "
def ecrit():
    I=cv2.cvtColor(rd('l_ecrit_img.png'),cv2.COLOR_BGR2GRAY);N=rd('l_ecrit_nor.png')[...,::-1]*2-1;M=rd('l_ecrit_mas.png');W,H=2160,2700;z=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);I,N,M=z(I),z(N),z(M);let=G((M[...,2]>.5).astype(np.float32),1.2);per=G(np.clip((M[...,1]>.5)+(M[...,2]>.5),0,1).astype(np.float32),1.2)
    col=rd('l_ecrit_img.png');col=z(col)
    # decor : la ville et la lune, peintes en valeurs
    F_=Image.new('L',(W,H),142);d=ImageDraw.Draw(F_);d.ellipse((1500,170,1900,570),fill=246);r=np.random.default_rng(6)
    for y0,v,hh in((1500,112,560),(1950,84,520)):
        X=-60
        while X<W:
            w=int(r.uniform(230,380));h=int(hh*r.uniform(.6,1.1));d.rectangle((X,y0-h,X+w,H),fill=v);d.polygon([(X-14,y0-h),(X+w/2,y0-h-r.uniform(110,220)),(X+w+14,y0-h)],fill=v-26)
            for a in range(int(X+36),int(X+w-60),88):
                for b in range(int(y0-h+50),H,135):
                    if r.random()<.62:d.rectangle((a,b,a+44,b+66),fill=240)
            X+=w
    fo=G(np.array(F_).astype(np.float32)/255,1.5);y,x=np.mgrid[0:H,0:W].astype(np.float32);hal=np.exp(-(np.hypot(x-1700,y-370)/420)**2);fo=np.clip(fo+.28*hal*(fo<.5),0,1)
    aur=np.clip(G(per,16)*1.9,0,1)*(1-per);L=I.clip(0,1)**(1/1.5);L=np.clip((L-.05)*1.15,0,1);rx=cv2.cvtColor(np.clip(col,0,1),cv2.COLOR_BGR2HSV);L=L+.17*((rx[...,1]>.62)&((rx[...,0]<24)|(rx[...,0]>345)));L=np.clip(L+.9*(L-G(L,14)),0,1);V=fo*(1-per)+L*per;V=np.clip(V+aur*.62,0,1);V=np.where(let>.5,1,V)
    # lignes d'ecriture : l'epaisseur des lettres suit l'ombre, les lignes suivent les volumes
    def champ(s,pas,dec,graine):
        f=F('cedarville-cursive',s);im=Image.new('L',(W+400,H+400),0);d=ImageDraw.Draw(im);o=graine
        for j,yy in enumerate(range(0,H+400,pas)):
            o=(o+137)%len(TX);t=(TX[o:]+TX*6)
            n=int((W+500)/ (d.textlength(TX,font=f)/len(TX)));d.text((-R.integers(0,60),yy),t[:n],font=f,fill=255)
        a=np.array(im);di=cv2.distanceTransform((a<128).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform((a>=128).astype(np.uint8),cv2.DIST_L2,5);dy=dec*(N[...,1]*per+.0);dx=dec*N[...,0]*per*.6;return cv2.remap(di.astype(np.float32),x+200+dx,y+200+dy+10*np.sin(x/330),cv2.INTER_LINEAR)
    fin=champ(27,17,46,0);gros=champ(40,26,0,300);di=np.where(per>.5,fin,gros);D_=1-V;pmax=np.where(per>.5,4.6,6.6);ep=np.interp(D_,[0,.08,.3,.6,.85,1],[-9,-1.0,-.02,.22,.42,.8])*pmax;enc=np.clip(ep-di+.5,0,1);lin2=np.clip((D_-.80)*5,0,1)*per;enc=np.maximum(enc,lin2*np.clip(3.2-fin*.55,0,1))
    # traits de plume pour les yeux, le nez, les contours
    ct=np.abs(G(per,1.6)-.5);ct=np.clip(1-ct*3,0,1)*(let<.5);g=I;ed=np.clip((G(g,7)-G(g,1.6)-.03)*11,0,1)*per*(let<.5);enc=np.clip(np.maximum(np.maximum(enc,ct*.95),ed),0,1)
    pap=hx('#f6ecd2');fi=G(R.standard_normal((H,W)).astype(np.float32),1.);fi/=fi.std();gr=G(R.standard_normal((H,W)).astype(np.float32),40);gr/=gr.std();P=np.ones((H,W,3),np.float32)*pap*(1+.012*fi+.014*gr)[...,None]
    hs=cv2.cvtColor(np.clip(col,0,1),cv2.COLOR_BGR2HSV);roux=(((hs[...,0]<24)|(hs[...,0]>345))&(hs[...,1]>.62)&(per>.5)).astype(np.float32);roux=G(roux,2.2);bl=hx('#1b2f6e');rg=hx('#b9361f');va=(1+.12*G(R.standard_normal((H,W)).astype(np.float32),18)*18)[...,None];V0=0;en=(bl*(1-roux[...,None])+rg*roux[...,None])*va
    O=P*(1-enc[...,None]*.96)+en*enc[...,None]*.96
    # la lettre elle-meme, blanche et chaude, avec les seuls mots qu'on peut vraiment lire
    ha=G(let,55)*(1-let);O=O*(1-.0*ha[...,None])+hx('#ffcf70')*0;O=np.clip(O+ha[...,None]*np.array([.0,.10,.16])*.8,0,1);O=O*(1-let[...,None])+hx('#fffbf0')*let[...,None]
    c=cv2.findContours((let>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0];c=max(c,key=cv2.contourArea);b=cv2.boxPoints(cv2.minAreaRect(c));q=cv2.approxPolyDP(c,40,True)[:,0].astype(float);b=np.array(sorted(b.tolist(),key=lambda p:p[1]));hg,hd=sorted(b[:2].tolist());bg,bd=sorted(b[2:].tolist())
    Z=Image.new('L',(1000,600),0);d=ImageDraw.Draw(Z);f=F('homemade-apple',58)
    for i,t in enumerate(['Mon cher Gaston,','j\'aurais dû te l\'écrire','il y a vingt ans…']):d.text((85,75+i*135),t,font=f,fill=255)
    Q=cv2.warpPerspective(np.array(Z).astype(np.float32)/255,cv2.getPerspectiveTransform(np.float32([[0,0],[1000,0],[1000,600],[0,600]]),np.float32([hg,hd,bd,bg])),(W,H))*let;O=O*(1-Q[...,None])+hx('#b9361f')*Q[...,None]
    cl=np.clip(1-np.abs(G(let,1.5)-.5)*3,0,1)[...,None];O=O*(1-cl)+rg*cl;O*=(1.02-.14*np.clip(((x/W-.5)/.8)**2+((y/H-.5)/.8)**2-.1,0,1))[...,None];cv2.imwrite('d_ecrit.png',np.clip(O,0,1)*255)
def boite():
    I=rd('l_boite_img.png');P=cv2.imread('l_boite_pro.png').astype(np.float32);P=(P[...,2]+P[...,1]/255)/255*9;H,W=P.shape;y,x=np.mgrid[0:H,0:W].astype(np.float32)
    # la rue est loin : lumieres en ronds de flou ; les lettres trop proches aussi
    li=np.clip(I,0,1)**2.2;loin=(P>1.95).astype(np.float32);r=int(W/62);K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2).astype(np.float32);A=cv2.filter2D((li*(1+3.*(li.max(2,keepdims=True)>.62)))*loin[...,None],-1,K);B=cv2.filter2D(loin,-1,K);f=(A/np.maximum(B,1e-3)[...,None]);f=1-np.exp(-f*1.25)
    m=G(loin,1.3)[...,None];li=li*(1-m)+f*m;pr=G(np.clip((.62-P)/.25,0,1),9)[...,None];li=li*(1-pr)+cv2.GaussianBlur(li,(0,0),W/170)*pr
    b=G(np.clip(li-.45,0,3),W/40)*.55+G(np.clip(li-.6,0,3),W/130)*.35;li=1-(1-np.clip(li,0,1))*(1-np.clip(b,0,1));O=np.clip(li,0,1)**(1/2.2)
    # rayon froid qui entre par la fente, poussieres d'or
    xx=(x/W-.5);t=np.clip((y/H-.60)/.4,0,1);ra=np.exp(-((xx-.02)/(.24+.2*t))**4)*(y/H>.60)*(1-t)**.8*.15;O=1-(1-O)*(1-ra[...,None]*np.array([1.,.8,.55]))
    q=np.zeros((H,W),np.float32)
    for _ in range(90):
        a=R.uniform(.55,.98);cv2.circle(q,(int(R.uniform(.05,.95)*W),int(a*H)),int(R.uniform(1,3.4)*W/900),float(R.uniform(.25,1)),-1,cv2.LINE_AA)
    q=G(q,W/900)+.6*G(q,W/200);O=1-(1-O)*(1-np.clip(q,0,1)[...,None]*np.array([.38,.72,1.])*.75)
    Lm=O.mean(2,keepdims=True);O=Lm+(O-Lm)*1.06;O=O+np.array([.04,.012,.02])*(1-Lm)**4;O*=(1.03-.40*np.clip(((x/W-.5)/.75)**2+((y/H-.45)/.75)**2-.25,0,1))[...,None];O+=R.normal(0,.008,(H,W,1));cv2.imwrite('d_boite.png',np.clip(O,0,1)*255)
def popup():
    I=rd('l_popup_img.png');H,W=I.shape[:2];y,x=np.mgrid[0:H,0:W].astype(np.float32);b=G(np.clip(I-.72,0,1),W/45)*1.1+G(np.clip(I-.8,0,1),W/140)*.6;O=1-(1-I)*(1-np.clip(b,0,1)*.8);k=np.clip((np.abs(y/H-.52)-.36)/.14,0,1)[...,None]**1.4;O=O*(1-k)+G(O.astype(np.float32),W/230)*k;L=O.mean(2,keepdims=True);O=L+(O-L)*1.05;O*=(1.03-.45*np.clip(((x/W-.5)/.72)**2+((y/H-.48)/.72)**2-.28,0,1))[...,None];O+=R.normal(0,.007,(H,W,1));cv2.imwrite('d_popup.png',np.clip(O,0,1)*255)
if __name__=='__main__':
    for n in sys.argv[1:]:globals()[n]()

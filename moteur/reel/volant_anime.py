# Hugo au volant, animé : python3 volant_anime.py dossier largeur échantillons instants|a:b:ips   (lit travail/tx6.json)
import sys,os,json,time;sys.path.insert(0,'/home/claude/studio-animation/moteur/reel')
import personnes,scene as SC
REC=[];_b=SC.brins
def brins(nom,P,r,m,r1=.25):o=_b(nom,P,r,m,r1);REC.append((o,np.array(P)));return o
import numpy as np;personnes.brins=brins
import volant as VO
from volant import *
from PIL import Image,ImageDraw,ImageFont
TR='/home/claude/studio-animation/travail/';TX=json.load(open(TR+'tx6.json'));D=TX['D'];LI=TX['lines'];t2,tq,tv,tr_=LI[2]['a'],LI[3]['a'],LI[4]['a'],LI[5]['a']
OUT,W,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);os.makedirs(OUT,exist_ok=True);cartes=f'/tmp/cartes_{os.getpid()}';os.makedirs(cartes,exist_ok=True)
# ---- carte du GPS, animée
base=Image.open(TR+'carte.png').convert('RGB');F_=ImageFont.truetype(TR+'Poppins-Bold.ttf',66);F2=ImageFont.truetype(TR+'Poppins-Bold.ttf',46)
fond=base.copy();d=ImageDraw.Draw(fond);d.rectangle((0,770,640,1000),fill='#0b1426')
def route(im,c,f=1.):
    d=ImageDraw.Draw(im);P=[(320,770),(330,670),(316,480),(300,300),(455,268)]
    d.line(P,fill=c,width=40,joint='curve');d.ellipse((300-20,300-20,300+20,300+20),fill=c)
d.ellipse((385,198,525,338),fill='#16233f');d.ellipse((255,530,396,670),fill='#16233f')
for p in([(-20,330),(660,250)],[(470,-20),(430,420),(520,1020)],[(-20,640),(660,700)]):d.line(p,fill='#2f4570',width=30,joint='curve')
d.rectangle((0,770,640,1000),fill='#0b1426')
def carte(t,f):
    im=fond.copy();a=np.clip((t2+.1-t)/.5,0,1)   # l'itinéraire s'efface quand le second point apparaît
    c=tuple(int(47+(63-47)*a) if i==0 else int(69+(98-69)*a) if i==1 else int(112+(168-112)*a) for i in range(3));route(im,c);im=im.convert('RGBA');h=Image.new('RGBA',im.size);d=ImageDraw.Draw(h)
    def pt(x,y,t0,g=1):
        if t<t0:return
        u=(t-t0)*.75%1;r=40+70*u;d.ellipse((x-r,y-r,x+r,y+r),fill=(45,140,235,int(120*(1-u)*g)));s=min(1,(t-t0)/.15)*(1+.35*np.exp(-(t-t0)*7));d.ellipse((x-33*s,y-33*s,x+33*s,y+33*s),fill=(255,255,255,255));d.ellipse((x-24*s,y-24*s,x+24*s,y+24*s),fill=(30,144,255,255))
    pt(326,600-6*t,-9);pt(455,268,t2)
    if t<t2:tx,f_=['Faites','demi-tour.'],F_
    elif t<tr_:tx,f_=['2 positions','pour vous'],F_
    else:tx,f_=['Vous êtes','déjà rentré.'],F_
    for i,l in enumerate(tx):d.text((320,838+i*80),l,font=f_,fill=(255,255,255,255),anchor='mm')
    im=Image.alpha_composite(im,h).convert('RGB');im.save(f)
carte(0,cartes+'/0.png')
# ---- pistes : clés puis ressorts
def piste(cl,f=1.6,z=.85):
    n=int((D+1)*240);w=2*np.pi*f;o=np.zeros(n);x=cl[0][1];v=0.;i=0
    for k in range(n):
        while i+1<len(cl) and cl[i+1][0]<=k/240:i+=1
        v+=(w*w*(cl[i][1]-x)-2*z*w*v)/240;x+=v/240;o[k]=x
    return lambda t:float(np.interp(t,np.arange(n)/240,o))
PX=piste([(0,-6),(.25,-16),(1.1,-15),(1.5,-2),(1.95,-4),(t2+.1,-17),(tq-.45,-15),(tq+.9,-17),(tr_+1.35,-4),(tr_+1.75,3),(tr_+2.5,5)],5);PY=piste([(0,-1),(.25,-9),(1.5,0),(1.95,-4),(t2+.1,-11),(tq+.9,-9),(tr_+1.35,-3),(tr_+1.75,2)],5)
HY=piste([(0,-4),(.45,-8),(1.7,-3),(t2+.25,-10),(tq,-8),(tq+.5,-9),(tv+.4,-10),(tr_+1.5,-3),(tr_+2.1,1)],1.1);HX=piste([(0,2),(.5,4),(1.7,2),(t2+.25,5),(t2+.9,6),(tq,3),(tv+.3,4),(tr_+.5,2.5),(tr_+1.5,0)],1.2);HZ=piste([(0,0),(.7,2),(t2+.4,-2),(tq+.1,2.5),(tv+.4,0),(tr_+1.6,-1.5)],.9)
IN=piste([(0,.05),(.5,.15),(1.3,.35),(t2+.2,.55),(tq,.7),(tr_+.3,.95),(tr_+1.6,1.)],2.);DN=piste([(0,.25),(.5,.45),(t2+.15,.0)],2.2);UP=piste([(0,.0),(t2+.15,.35),(tq,.15),(tr_+.25,.55)],2.5);OU=piste([(0,.05),(t2+.12,.45),(tq,.25),(tr_+.25,.70),(tr_+1.7,.85)],3.);PA=piste([(0,.0),(t2+.3,.10),(tv,.04),(tr_+.5,.16),(tr_+1.2,.10),(tr_+2.2,.24)],1.5)
CL=[.95,t2+1.0,tq-.35,tv+.55,tr_+1.38]
env=lambda t:float(np.interp(t-.01,np.arange(len(TX['env']))/24,TX['env']))
SW=tr_+.95   # il avale sa salive
def expr(t):
    b=max([0]+[np.clip(1-abs(t-c)/.11,0,1) for c in CL])**.7;e=env(t);ro=e*np.clip((t-tq-.30)/.12,0,1);sw=np.exp(-((t-SW)/.13)**2)
    return {'eyebrows-%-inner-up':IN(t),'eyebrows-%-down':DN(t),'eyebrows-%-up':UP(t),'eye-%-opened-up':OU(t)*(1-b),'eye-%-closure':b*.98,'mouth-open':.50*e*(1-.35*ro),'mouth-protusion':.40*ro,'mouth-part-later':PA(t)*(1-min(1,e*1.5))*(1-sw),'mouth-compression':.45*sw}
# ---- scène construite une fois
VO.REFLET=.55;s,h=scene(expr(0.),tete=(0,0),regard=(0,0),carte=cartes+'/0.png');h0=h
ob=bpy.data.objects;co=ob['corps'];iy=ob['yeux'];haut_=ob['haut'];hv=np.array([v.co for v in haut_.data.vertices]);ci,_=garde(FA['body'],h.v)
import inspect
# mains et buste : mêmes angles que la scène fixe
Wc=np.array([0,3.75,4.75]);tt=np.radians(27);e1=np.array([1.,0,0]);e2=np.array([0,np.cos(tt),np.sin(tt)]);PO={'spine03':[((1,0,0),4)],'neck01':[((1,0,0),6)]}
for c,a in(('L',np.radians(38)),('R',np.radians(146))):
    g=1 if c=='L' else -1;q=Wc+1.85*(np.cos(a)*e1+np.sin(a)*e2);ra=(q-Wc)/1.85;n=np.cross(e1,e2);PO=h.saisir(PO,c,q,n*.9+ra*.25,-ra,(g*.7,-1,-.1),plis=(42,58,38),pouce=25)
h.pose({**PO,'head':[((1,0,0),0),((0,1,0),0)]});M0=h.m('head').copy();V00=h.v.copy()
# peau : motif attaché à la peau, pas à l'espace
at=co.data.attributes.new('repos','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',bl(h.v0[ci]).reshape(-1).astype(np.float32));nt=co.data.materials[0].node_tree;an=nt.nodes.new('ShaderNodeAttribute');an.attribute_name='repos'
for l in list(nt.links):
    if l.from_node.type=='TEX_COORD':nt.links.new(an.outputs['Vector'],l.to_socket)
# iris plus clair, blanc légèrement cassé
mo=iy.data.materials[0];nt=mo.node_tree;lk=[l for l in nt.links if l.to_socket.name=='Base Color'][0];hs=nt.nodes.new('ShaderNodeHueSaturation');hs.inputs['Hue'].default_value=.525;hs.inputs['Saturation'].default_value=.55;hs.inputs['Value'].default_value=1.9;src=lk.from_socket;nt.links.new(src,hs.inputs['Color']);nt.links.new(hs.outputs[0],lk.to_socket)
# dents et langue
for g,coul,ru in(('helper-upper-teeth','#d8cdb8',.25),('helper-lower-teeth','#cfc3ae',.25),('helper-tongue','#8c4a46',.4)):
    if g in FA:i,G=garde(FA[g],h.v);o=maille(g,bl(h.v[i]),G,mat(g,Base_Color=lin(coul),Roughness=ru,Subsurface_Weight=.2,Subsurface_Scale=.003),sub=1);REC.append((o,i))
inv=lambda P:np.stack([P[...,0]*10,P[...,2]*10,-P[...,1]*10],-1)
ai=np.unique(np.concatenate([ci]+[np.unique([a[0] for f in FA[k] for a in f]) for k in FA if 'eyelashes' in k]));ai=ai[h.v0[ai,1]>6.9];KT=cKDTree(h0.v[ai]);BR=[]
# les brins ont été posés avec l'expression de départ : même ancrage
for o,P in REC:
    if P.ndim==3:
        p=inv(P);ds,j=KT.query(p[:,0],k=4);w=1/(ds+.004)**2;w/=w.sum(1,keepdims=True);BR.append((o,p,ai[j],w))
    else:BR.append((o,P,None,None))
ho=lambda p:np.concatenate([p,np.ones(p.shape[:-1]+(1,))],-1)
# gouttes qui naissent et qui coulent
A0=np.array([0,4.9,9.6]);A1=np.array([0,11.,3.4]);ev=(A1-A0);Lg=np.linalg.norm(ev);ev/=Lg;nv=np.cross(e1,ev);nv*=np.sign(nv[2]);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);o=bpy.context.object;Sv=np.array([v.co for v in o.data.vertices]);Sf=np.array([f.vertices[:] for f in o.data.polygons]);bpy.data.objects.remove(o);rg=np.random.default_rng(21);NB=420;nu=rg.uniform(-4,4.6,NB);nw=rg.uniform(.1,Lg,NB);nr=.0125*(1/rg.uniform(.08,1,NB))**.6;nt0=rg.uniform(-1,D,NB);NC=13;cu_=rg.choice([-1,1],NC)*rg.uniform(1.5,3.9,NC)+.25;cw_=rg.uniform(3.,Lg+2,NC);cr=rg.uniform(.035,.06,NC);cv_=rg.uniform(.35,1.1,NC);cp=rg.uniform(0,6,NC)
te=h.point('head')+np.array([0,.35,.9])
def dans(u,w):   # pas de grosse goutte devant le visage
    k=((A0-te)@nv)/((CAM-te)@nv);im=te+(CAM-te)*k;return ((u-im[0])/.85)**2+((w-(im-A0)@ev)/1.05)**2<1
def mobiles(t):
    G=[]
    for u,w,r,a in zip(nu,nw,nr,nt0):
        k=np.clip((t-a)/.10,0,1)*(1+.5*np.exp(-max(0,t-a)*9));k=k*(0 if dans(u,w) else 1);G.append((Sv*[r*k+1e-6,r*1.15*k+1e-6,r*.26*k+1e-6]))
        G[-1]=G[-1]@np.array([e1,ev,nv])+A0+ev*w+e1*u
    for u,w,r,v,p in zip(cu_,cw_,cr,cv_,cp):
        y=w-v*(t+.35*np.sin(t*1.7+p)+.12*np.sin(t*5.1+p));x=u+.05*np.sin(y*3+p);r=r*(.5 if dans(x,y) else 1)
        G.append((Sv*[r,r*1.5,r*.34])@np.array([e1,ev,nv])+A0+ev*y+e1*x);l=.30;G.append((Sv*[r*.16,l,r*.05])@np.array([e1,ev,nv])+A0+ev*(y+l)+e1*(x-.01))
    return np.concatenate(G)
g0=mobiles(0);mob=maille('mobiles',bl(g0),np.concatenate([Sf+i*len(Sv) for i in range(len(g0)//len(Sv))]).tolist(),bpy.data.materials['eau'])
feux=[(o,np.array(o.location)) for o in ob if o.name.startswith(('Sphere','Icosphere')) and o.data.materials and o.data.materials[0].name.startswith('l')];lp_,l2=ob['lamp'],ob['lamp2'];cam=s.camera;c0=np.array(cam.location)
e,et,eF=h.yeux();Ey=e.copy();im_=next(n.image for n in bpy.data.materials['reflet'].node_tree.nodes if n.type=='TEX_IMAGE')
col_=[(o,np.array([p.co[:3] for sp in o.data.splines for p in sp.points])) for o in ob if o.name.startswith('col') and o.type=='CURVE'];cei=ob['ruban'];cev=np.array([v.co for v in cei.data.vertices])
def maj(o,P):o.data.vertices.foreach_set('co',P.reshape(-1).astype(np.float32));o.data.update()
def pose(t):
    h=Humain(expr=expr(t),**HUGO);em=env(t-.04);h.J=h0.J;h.pose({**PO,'neck01':[((1,0,0),6+HX(t)*.3),((0,1,0),HY(t)*.3),((0,0,1),HZ(t)*.3)],'head':[((1,0,0),HX(t)*.7-2.2*em+.35*np.sin(t*2.1)),((0,1,0),HY(t)*.7+.5*np.sin(t*1.3+1)),((0,0,1),HZ(t)*.7+.3*np.sin(t*1.7))]})
    re=np.sin(2*np.pi*t*(.28 if t<t2 else .42))*(.030 if t<tr_+.3 else .050);zo=lambda P:np.exp(-((P[:,2]-.56)/.16)**2)*np.clip(1-abs(P[:,0])/.28,0,1)
    def souffle(P):P=P.copy();w=zo(P);P[:,1]-=re*.1*w;P[:,2]+=re*.06*w;return P
    B_=bl(h.v[ci]);bas=h.v0[ci,1]<6.8;B2=souffle(B_);B_[bas]=B2[bas];maj(co,B_);maj(haut_,souffle(hv));maj(cei,souffle(cev))
    for o,P in col_:
        Q=souffle(P)
        for p,q in zip([p for sp in o.data.splines for p in sp.points],Q):p.co=(*q,1)
    M=h.m('head');R=M@np.linalg.inv(M0);ri=lambda p:(ho(p)@R.T)[...,:3]
    for o,p,j,w in BR:
        if j is None:maj(o,bl(h.v[p]));continue
        re_=((h.v[j]-ri(h0.v[j]))*w[...,None]).sum(1);o.data.points.foreach_set('position',bl(ri(p)+re_[:,None]).reshape(-1).astype(np.float32));o.data.update_tag()
    E=Ey.copy();mi=.5*np.sin(t*31)*np.exp(-((t*1.3)%1)*5)
    for sg in(1,-1):
        i=np.where(Ey[:,0]*sg>0)[0];c=(Ey[i].min(0)+Ey[i].max(0))/2;E[i]=(Ey[i]-c)@(rot([0,1,0],PX(t)+mi)@rot([1,0,0],-PY(t))).T+c
    maj(iy,bl(E@M[:3,:3].T+M[:3,3]))
    maj(mob,bl(mobiles(t)));n_=next(n for n in bpy.data.materials['reflet'].node_tree.nodes if n.type=='TEX_IMAGE');vi_=n_.image;fc=f'{cartes}/c{int(t*1000)}.png';carte(t,fc);n_.image=bpy.data.images.load(fc);bpy.data.images.remove(vi_);os.remove(fc) if 0 else None
    fl=1+.5*np.exp(-max(0,t-t2)*5)*(t>=t2)+.35*np.exp(-max(0,t-tr_)*4)*(t>=tr_);bpy.data.lights['ecran'].energy=2.2*fl*(1+.03*np.sin(t*40));bpy.data.lights['ecran2'].energy=.25*fl
    # les lampadaires passent au-dessus de la voiture
    u=(t/2.5+.35)%1;lp_.location=B(12,15,26-52*u);lp_.data.energy=54*np.sin(np.pi*u)**2+4;vise(lp_,bl(te));u=(t/2.5+.80)%1;l2.location=B(-16,13,22-52*u);l2.data.energy=38*np.sin(np.pi*u)**2+6;vise(l2,bl(te))
    for o,p in feux:o.scale=(.62,)*3;z=-p[1]*10;z2=-(70+((-z-70)+62*t)%200);o.location=(p[0]*(1. if -z2>0 else 1),-z2*.1,p[2]+(.0))
    vi=np.array([.0009*np.sin(t*23),0,.0011*np.sin(t*29+1)+.0006*np.sin(t*51)]);a=np.clip(t/D,0,1);a=a*a*(3-2*a);ci_=bl(te+np.array([0,0,.3]));P=c0+(ci_-c0)*.09*a+vi;cam.location=P;vise(cam,bl(VIS)*(1-.22*a)+bl(te+np.array([-.75,-.75,0]))*.22*a+vi*.4);cam.data.dof.focus_distance=float(np.linalg.norm(P-ci_));bpy.context.view_layer.update()
q=sys.argv[4]
if ':' in q:a,b,ips=(float(x) for x in q.split(':'));L=[(k,k/ips) for k in range(int(a*ips),int(b*ips))]
else:L=[(int(float(x)*1000),float(x)) for x in q.split(',')]
for k,t in L:
    f=f'{OUT}/{k:05d}.png'
    if os.path.exists(f):continue
    t0=time.time();pose(t);t1=time.time();rendu(s,f+'.tmp.png',W,W*16//9,N,expo=.45);os.replace(f+'.tmp.png',f);print('IMG',k,'pose %.1f rendu %.1f'%(t1-t0,time.time()-t1),flush=True)

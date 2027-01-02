# Hugo au volant, de nuit, sous la pluie : vu à travers le pare-brise
import sys;sys.path.insert(0,'/home/claude/studio-animation/moteur/reel')
from personnes import *
B=lambda *p:bl(np.array(p,float))
def tissu(nom,c,ech=900,force=.5,rug=.9):
    m=mat(nom,Base_Color=lin(c),Roughness=rug);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Sheen Weight'].default_value=.25;b.inputs['Sheen Roughness'].default_value=.4;co=nd(m,'ShaderNodeTexCoord');w=nd(m,'ShaderNodeTexVoronoi',Scale=float(ech));ln(m,co.outputs['Object'],w.inputs['Vector']);n=nd(m,'ShaderNodeTexNoise',Scale=60.,Detail=5.);ln(m,co.outputs['Object'],n.inputs['Vector']);a=nd(m,'ShaderNodeMath',operation='ADD');ln(m,w.outputs['Distance'],a.inputs[0]);ln(m,n.outputs['Fac'],a.inputs[1]);u=nd(m,'ShaderNodeBump',Strength=force,Distance=.0012);ln(m,a.outputs[0],u.inputs['Height']);ln(m,u.outputs[0],b.inputs['Normal']);return m
def haut(h,m,gros=.10,cou=6.72,bas=-.2,pli=.10,seed=3):   # vêtement : peau des collants gonflée, plissée, avec un col
    from mathutils import noise,Vector
    F=FA['helper-tights'];p=h.v0;ok=lambda q:all(p[a[0],1]>bas and (p[a[0],1]<cou+.0*abs(p[a[0],0])) and h.v0[a[0],1]-(-1.05*abs(p[a[0],0])+7.55)>-.02+0*1 or (p[a[0],1]>bas and abs(p[a[0],0])<5.0 and p[a[0],1]<cou) for a in q)
    G=[f for f in F if ok(f)];N=normales(h.v,F);i,K=garde(G,h.v);v=h.v[i]+N[i]*gros
    q=p[i];d=np.array([noise.noise(Vector((a[0]*1.6+seed,a[1]*1.1,a[2]*1.6)))*.9+noise.noise(Vector((a[0]*3.3,a[1]*2.4+a[0]*2.,a[2]*3.)))*.5 for a in q]);e=abs(q[:,0]);coude=np.exp(-((e-3.5)/.55)**2)+.7*np.exp(-((e-2.)/.6)**2);d+=coude*np.sin(e*17+q[:,2]*3)*.45;v=v+N[i]*(pli*d)[:,None]
    o=maille('haut',bl(v),K,m,sub=2);s=o.modifiers.new('e','SOLIDIFY');s.thickness=.004;s.offset=-1;return o
def col(h,coul='#20252c'):
    ib=np.unique([a_[0] for f in FA['body'] for a_ in f]);ib=ib[(h.v0[ib,1]>6.2+dy_(h))&(h.v0[ib,1]<7.5+dy_(h))&(abs(h.v0[ib,0])<1.1)];cn=h.point('neck01');q=h.v[ib]-cn;an=np.arctan2(q[:,2],q[:,0]);ra_=np.hypot(q[:,0],q[:,2]);aa=np.linspace(0,2*np.pi,49)[:-1];niv=.10-.20*np.sin(aa);rr=[]
    for a_,y_ in zip(aa,niv):
        k=(abs(q[:,1]-y_)<.14)&(np.cos(an-a_)>.95);rr.append(ra_[k].max() if k.any() else np.nan)
    rr=np.array(rr);rr[np.isnan(rr)]=np.nanmedian(rr)
    for _ in range(4):rr=(np.roll(rr,1)+2*rr+np.roll(rr,-1))/4
    for dy,dr,ep_ in((-.05,.055,.0085),(.06,.02,.008)):tube('col',[bl(cn+np.array([np.cos(a_)*(r_+dr),y_+dy,np.sin(a_)*(r_+dr)])) for a_,r_,y_ in zip(aa,rr,niv)],ep_,tissu('cote',coul,1100,.7),8,True)
def tube(nom,P,r,m,res=12,ferme=False):
    c=bpy.data.curves.new(nom,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=res;s=c.splines.new('NURBS' if not ferme else 'POLY');s.points.add(len(P)-1)
    for a,b in zip(s.points,P):a.co=(*b,1)
    s.use_cyclic_u=ferme;s.use_endpoint_u=True;s.order_u=3
    if ferme:s.use_smooth=True
    o=bpy.data.objects.new(nom,c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
def ruban(P,N,l,ep,m,nom='ruban'):   # bande (ceinture)
    P=np.array(P);N=np.array(N);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);S=np.cross(T,N);S/=np.linalg.norm(S,axis=1,keepdims=True);v=np.concatenate([P-S*l/2,P+S*l/2]);n=len(P);o=maille(nom,v,[[i,i+1,n+i+1,n+i] for i in range(n-1)],m);q=o.modifiers.new('e','SOLIDIFY');q.thickness=ep;return o
def boite(nom,c,t,m,bis=.02,rotx=0.):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(rotx,0,0));o=bpy.context.object;o.scale=t;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=bis;b.segments=5;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=1;return o
def lumi(nom,c,e):
    m=bpy.data.materials.new(nom);m.use_nodes=True;t=m.node_tree;t.nodes.clear();x=t.nodes.new('ShaderNodeEmission');x.inputs[0].default_value=(*lin(c),1);x.inputs[1].default_value=e;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(x.outputs[0],o.inputs[0]);return m
CAM=np.array([1.5,8.35,15.5]);VIS=np.array([-.05,6.1,1.5]);REFLET=.55
def scene(expr,tete=(0,0),regard=(0,0),carte='/home/claude/studio-animation/travail/carte.png',graine=4):
    s=vide();rng=np.random.default_rng(graine);h=Humain(expr=expr,**HUGO)
    Wc=np.array([0,3.75,4.75]);t=np.radians(27);ax=np.array([0,np.cos(t),-np.sin(t)*-1*-1]);ax=np.array([0,np.cos(t),-np.sin(t)*-1]);e1=np.array([1.,0,0]);e2=np.array([0,np.cos(t),np.sin(t)]);R=1.85;rim=lambda a:Wc+R*(np.cos(a)*e1+np.sin(a)*e2)
    P={'spine03':[((1,0,0),4)],'neck01':[((1,0,0),6)],'head':[((1,0,0),tete[1]),((0,1,0),tete[0])]}
    for c,a in(('L',np.radians(38)),('R',np.radians(146))):
        g=1 if c=='L' else -1;q=rim(a);ra=(q-Wc)/R;n=np.cross(e1,e2);P=h.saisir(P,c,q,n*.9+ra*.25,-ra,(g*.7,-1,-.1),plis=(42,58,38),pouce=25)
    h.pose(P);corps(h,mouille=.1);yeux(h,regard=regard);coiffe_h(h,rng,'#150d09',n=42000);poils_h(h,rng,'#150d09')
    haut(h,tissu('pull','#2b3038',700,.55),gros=.10,cou=6.98,pli=.17)
    # col côtelé
    col(h)
    cuir=mat('cuir',Base_Color=lin('#15171a'),Roughness=.42);b=cuir.node_tree.nodes['Principled BSDF'];co=nd(cuir,'ShaderNodeTexCoord');vo=nd(cuir,'ShaderNodeTexVoronoi',Scale=420.);ln(cuir,co.outputs['Object'],vo.inputs['Vector']);bu=nd(cuir,'ShaderNodeBump',Strength=.3,Distance=.0006);ln(cuir,vo.outputs['Distance'],bu.inputs['Height']);ln(cuir,bu.outputs[0],b.inputs['Normal'])
    plast=mat('plast',Base_Color=lin('#101215'),Roughness=.55);siege=tissu('siege','#1b1e23',520,.6)
    tube('jante',[bl(rim(a)) for a in np.linspace(0,2*np.pi,97)[:-1]],.0155,cuir,8,True);boite('moyeu',bl(Wc-np.cross(e1,e2)*.0),(.17,.045,.13),cuir,.03,-t)
    for a in(0,np.pi,-np.pi/2):tube('branche',[bl(Wc+(rim(a)-Wc)*k) for k in(.25,.6,1.)],.013,plast)
    # siège, appui-tête, ceinture
    boite('dos',B(0,3.3,-1.75),(.50,.13,.78),siege,.06,-.12);boite('tete',B(0,8.05,-1.95),(.27,.09,.19),siege,.045,-.1)
    for x in(-.6,.6):tube('tige',[B(x,6.6,-1.9),B(x,8,-1.95)],.006,mat('chrome',Base_Color=(.6,.6,.62),Metallic=1.,Roughness=.25))
    import mathutils;dep=bpy.context.evaluated_depsgraph_get();bv=mathutils.bvhtree.BVHTree.FromObject(bpy.data.objects['haut'],dep);pts=[];nn=[]
    for k in np.linspace(0,1,40):
        p=np.array([2.0,7.0,-1.3])*(1-k)+np.array([-1.7,1.2,1.2])*k;o_=B(p[0],p[1],6.);r=bv.ray_cast(o_,mathutils.Vector((0,1,0)));y=r[0][1] if r[0] else p[2]*-.1;pts.append([p[0]*.1,y-.004,p[1]*.1]);nn.append([0,-1,.15])
    pts=np.array(pts);
    for _ in range(6):pts[1:-1]=(pts[:-2]+pts[1:-1]*2+pts[2:])/4
    pts[:,1]-=.004;ruban(pts,nn,.047,.0015,tissu('sangle','#24272c',1500,.8,.5))
    # habitacle
    boite('planche',B(-2,2.9,8.2),(1.9,.42,.16),mat('pl',Base_Color=lin('#08090b'),Roughness=.7),.06)
    tube('montant',[B(6.4,4.2,8.4),B(5.9,7.6,5.6),B(5.1,10.6,2.3)],.034,plast);tube('toit',[B(-9,11.1,1.8),B(5.3,11.1,2.0)],.05,plast);tube('pied',[B(5.4,10.6,-2.6),B(6.2,7,-3.4),B(6.4,3,-3.4)],.05,siege);boite('porte',B(6.9,3.4,1.5),(.12,1.3,.42),cuir,.04);boite('ciel',B(-1,11.5,-3),(1.5,1.1,.05),siege,.02);boite('banquette',B(-2,3.5,-9.5),(1.5,.2,.62),siege,.08)
    for x in(-5.5,1.2):boite('tete2',B(x,7.1,-9.6),(.25,.1,.16),siege,.045)
    # téléphone (dos vers nous), son écran éclaire le visage
    T=np.array([-2.75,5.45,6.5]);te=h.point('head')+np.array([0,.35,.9]);d=(te-T)/np.linalg.norm(te-T)
    bpy.ops.mesh.primitive_cube_add(size=1,location=bl(T));o=bpy.context.object;o.scale=(.075,.155,.008);vise(o,B(*(T-d)));bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);v=o.modifiers.new('b','BEVEL');v.width=.004;v.segments=3;o.data.materials.append(mat('tel',Base_Color=(.02,.02,.025),Metallic=.6,Roughness=.25));tube('bras',[bl(T-d*.1),B(-2.75,4.9,7.1),B(-2.75,4.4,7.3)],.008,plast)
    zone('ecran',bl(T+d*.09),(.07,.15),'#d2f0ff',2.2,bl(te));zone('ecran2',bl(T+d*.09),(.07,.15),'#8fe6ff',.25,B(0,3.5,2))
    # dehors : lampadaire orangé côté portière, lueur froide du ciel, feux flous au loin
    zone('lamp',B(12,15,-5),(.5,.5),'#ffb478',46,bl(te));zone('lamp2',B(-16,13,-16),(.6,.6),'#ffb070',40,bl(te));zone('ciel',B(2,26,18),(2.5,2.5),'#7fa2e0',9,bl(te))
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.0035,.0055,.011,1)
    for k in range(80):
        z=-rng.uniform(70,260);x=rng.uniform(-.42,.42)*(-z+15);y=8.6+rng.uniform(-.10,.20)*(-z)*rng.random();c=rng.choice(['#ff8a3c','#ffb469','#ff4030','#dfe9ff','#ffc98c'],p=[.4,.25,.13,.1,.12]);bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=rng.uniform(.02,.055)*(-z)/60,location=B(x,y,z));bpy.context.object.data.materials.append(lumi('l',c,rng.uniform(3,14)))
    bruine=None
    # pare-brise : gouttes et coulures
    A0=np.array([0,4.9,9.6]);A1=np.array([0,11.,3.4]);ev=(A1-A0);Lg=np.linalg.norm(ev);ev/=Lg;nv=np.cross(np.array([1.,0,0]),ev);nv*=np.sign(nv[2]);eau=mat('eau',Roughness=0.,IOR=1.33,Transmission_Weight=1.,Base_Color=(1,1,1))
    te_=te;vers=CAM-te_;k=((A0-te_)@nv)/(vers@nv);im=te_+vers*k;uc=im[0];vc=(im-A0)@ev
    def coin(p):k=((A0-p)@nv)/((CAM-p)@nv);q=p+(CAM-p)*k;return q[0],(q-A0)@ev
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1);o=bpy.context.object;Sv=np.array([v.co for v in o.data.vertices]);Sf=np.array([f.vertices for f in o.data.polygons]);bpy.data.objects.remove(o);GO=[];n=0
    while n<2600:
        u=rng.uniform(-4.,4.6);w=rng.uniform(.1,Lg);r=.0135*(1/rng.uniform(.05,1))**.66*rng.uniform(.6,1.1);d2=((u-uc)/1.0)**2+((w-vc)/1.25)**2
        if d2<.8 or d2<1.2 and (r>.022 or rng.random()<.72):continue
        p=A0+ev*w+np.array([u,0,0]);GO.append((Sv*[r*rng.uniform(.85,1.1),r*rng.uniform(.95,1.35),r*.26])@np.array([[1.,0,0],ev,nv])+p);n+=1
    Gv=np.concatenate(GO);Gf=np.concatenate([Sf+i*len(Sv) for i in range(len(GO))]);o=maille('gouttes',bl(Gv),Gf.tolist(),eau)
    for k in range(9):
        u=rng.choice([-1,1])*rng.uniform(1.3,4)+uc;w0=rng.uniform(2.5,Lg);l=rng.uniform(1,3);tube('coul',[bl(A0+ev*(w0-l*j/9)+np.array([u+.10*np.sin(j*1.3+k)+rng.normal(0,.03),0,0])) for j in range(10)],.0011,eau,3)
    # reflet de la carte dans la vitre
    if carte:
        im_=bpy.data.images.load(carte);m=bpy.data.materials.new('reflet');m.use_nodes=True;tr=m.node_tree;tr.nodes.clear();x=tr.nodes.new('ShaderNodeTexImage');x.image=im_;e=tr.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=REFLET;tt=tr.nodes.new('ShaderNodeBsdfTransparent');ad=tr.nodes.new('ShaderNodeAddShader');ou=tr.nodes.new('ShaderNodeOutputMaterial');g1=tr.nodes.new('ShaderNodeTexCoord');sx=tr.nodes.new('ShaderNodeSeparateXYZ');tr.links.new(g1.outputs['UV'],sx.inputs[0]);pr=None
        for o_ in(0,1):
            f=tr.nodes.new('ShaderNodeMath');f.operation='PINGPONG';f.inputs[1].default_value=.5;tr.links.new(sx.outputs[o_],f.inputs[0]);r_=tr.nodes.new('ShaderNodeMapRange');r_.interpolation_type='SMOOTHSTEP';r_.inputs[2].default_value=.16;tr.links.new(f.outputs[0],r_.inputs[0])
            if pr:m2=tr.nodes.new('ShaderNodeMath');m2.operation='MULTIPLY';tr.links.new(pr,m2.inputs[0]);tr.links.new(r_.outputs[0],m2.inputs[1]);pr=m2.outputs[0]
            else:pr=r_.outputs[0]
        m3=tr.nodes.new('ShaderNodeMath');m3.operation='MULTIPLY';m3.inputs[1].default_value=REFLET;tr.links.new(pr,m3.inputs[0]);tr.links.new(m3.outputs[0],e.inputs[1]);tr.links.new(x.outputs[0],e.inputs[0]);tr.links.new(e.outputs[0],ad.inputs[0]);tr.links.new(tt.outputs[0],ad.inputs[1]);tr.links.new(ad.outputs[0],ou.inputs[0])
        a=im_.size[1]/im_.size[0];l=1.15;cu,cw=coin(np.array([-1.45,5.7,0]));q=[A0-nv*.05+ev*(cw+j*l*a/2)+np.array([cu+i*l/2,0,0]) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];o=maille('reflet',np.array([bl(p) for p in q]),[[0,1,2,3]],m,[(0,0),(1,0),(1,1),(0,1)]);o.visible_diffuse=o.visible_glossy=o.visible_shadow=False
    camera(s,bl(CAM),bl(VIS),68,bl(te+np.array([0,0,.3])),8.);return s,h
if __name__=='__main__':
    W=int(sys.argv[1]);n=int(sys.argv[2]);s,h=scene({'eyebrows-%-inner-up':.55,'eyebrows-%-up':.15,'eye-%-opened-up':.55,'mouth-part-later':.10},tete=(-9,3),regard=(-16,-10));rendu(s,sys.argv[3],W,W*16//9,n,expo=.3)

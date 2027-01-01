# La maison vue de la voiture, et Claire dans la cuisine (vue par Hugo)
from volant import *
def tasse(c,inc=0.,coul='#b5402f'):   # c = centre du fond (dm)
    m=mat('tasse',Base_Color=lin(coul),Roughness=.18);p=[(0,.0),(.34,.0),(.40,.05),(.42,.5),(.42,.98),(.39,1.0),(.365,.96),(.365,.5),(.34,.12),(0,.1)];n=48;v=[];F=[]
    for k,(r,y) in enumerate(p):
        for j in range(n):a=j/n*2*np.pi;v.append([r*np.cos(a),y,r*np.sin(a)])
    for k in range(len(p)-1):F+=[[k*n+j,(k+1)*n+j,(k+1)*n+(j+1)%n,k*n+(j+1)%n] for j in range(n)]
    o=maille('tasse',bl(np.array(v)+c),F,m,sub=1);t=np.linspace(-1.25,1.25,14);return m,c
def anse(m,c,a):
    u=np.array([np.cos(a),0,np.sin(a)]);tube('anse',[bl(c+u*(.38+.30*np.cos(t))+np.array([0,.52+.30*np.sin(t),0])) for t in np.linspace(-1.6,1.6,12)],.0055,m)
def cafe(c):
    bpy.ops.mesh.primitive_circle_add(vertices=40,radius=.0365,fill_type='NGON',location=bl(c+np.array([0,.84,0])));bpy.context.object.data.materials.append(mat('cafe',Base_Color=lin('#1c0d06'),Roughness=.05))
def vapeur(c,f=1.):
    m=bpy.data.materials.new('vap');m.use_nodes=True;t=m.node_tree;t.nodes.clear();v=t.nodes.new('ShaderNodeVolumePrincipled');o=t.nodes.new('ShaderNodeOutputMaterial');co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(34,34,11);n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.;n.inputs['Detail'].default_value=3;n.inputs['Distortion'].default_value=1.6;r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.52;r.inputs[2].default_value=.72;r.inputs[4].default_value=9*f;t.links.new(co.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs['Vector']);t.links.new(n.outputs['Fac'],r.inputs[0]);t.links.new(r.outputs[0],v.inputs['Density']);t.links.new(v.outputs[0],o.inputs['Volume']);bpy.ops.mesh.primitive_cone_add(radius1=.030,radius2=.045,depth=.17,location=bl(c+np.array([0,1.75,0])));bpy.context.object.data.materials.append(m)
def cuisine():
    s=vide();rng=np.random.default_rng(6);h=Humain(expr={'mouth-corner-puller':.45,'eye-%-opened-up':.12,'eyebrows-%-inner-up':.15},**CLAIRE);h.pose();ht=h.os('head')[0]
    c=np.array([-.12,4.55+ht[1]-7.83,4.5]);P={'head':[((1,0,0),5),((0,0,1),-4)],'spine01':[((1,0,0),4)]}
    P=h.saisir(P,'R',c+np.array([-.44,.45,0]),(.25,.12,1),(1,0,.15),(-.5,-1,-.3),plis=(48,42,25),pouce=18,ecart=.16,av=.95);P=h.saisir(P,'L',c+np.array([.44,.40,0]),(-.25,.12,1),(-1,0,.15),(.5,-1,-.3),plis=(48,42,25),pouce=18,ecart=.16,av=.95)
    h.pose(P);corps(h,barbe=0,teint=('#cfa48e','#bb7565','#96695a'));yeux(h,regard=(0,3));coiffe_f(h,rng);poils_h(h,rng,'#1c100a',0,.108,.58,.62,1050);haut(h,tissu('gilet','#5d6a62',420,.9),gros=.09,cou=6.86+ht[1]-7.83,pli=.16,bas=-2.);col(h,'#5d6a62')
    m,_=tasse(c);anse(m,c,2.0);cafe(c);vapeur(c)
    # la pièce : profonde, peu éclairée, une suspension chaude et la fenêtre noire
    mur=tissu('mur','#8a7c68',90,.15);boite('mur',B(0,8,-26),(6,.1,3),mur,.001);meu=mat('meuble',Base_Color=lin('#3c4a45'),Roughness=.5);boite('bas',B(3,0,-22),(3.6,.6,.95),meu,.01);boite('plan',B(3,4.9,-21.8),(3.7,.66,.045),mat('bois',Base_Color=lin('#7a5230'),Roughness=.35),.008);boite('sol',B(0,-9.5,0),(9,9,.1),mat('sol',Base_Color=lin('#4a3626'),Roughness=.4),.001)
    boite('h1',B(12,13.5,-24),(1.1,.36,.75),meu,.01);boite('h2',B(-9.5,1,-21),(.75,.7,2.3),mat('frigo',Base_Color=lin('#b9b7b0'),Roughness=.3),.03)
    boite('fen',B(1.5,10.3,-25.3),(1.25,.04,1.15),mat('nuit',Base_Color=(.004,.006,.012),Roughness=.04),.002);bl_=mat('cadre',Base_Color=lin('#c9c1b2'),Roughness=.5)
    for x,w,y,z in((-4.9,.07,10.3,1.3),(7.9,.07,10.3,1.3),(1.5,.05,10.3,1.2)):boite('c',B(x,y,-25),(w,.07,z),bl_,.005)
    for y in(4.5,16.2):boite('c',B(1.5,y,-25),(1.35,.07,.07),bl_,.005)
    boite('etag',B(-2,13.9,-23.6),(.01,.01,.01),bl_,.001)
    for k,(x,r,ht_,co) in enumerate(((6.5,.55,1.4,'#c9a36a'),(8.2,.5,1.1,'#6d7f6a'),(9.8,.6,1.7,'#a8503a'),(-3.,.7,1.0,'#cfc8ba'))):
        bpy.ops.mesh.primitive_cylinder_add(radius=r*.1,depth=ht_*.1,location=B(x,5.15+ht_/2,-21.5));bpy.context.object.data.materials.append(mat('pot',Base_Color=lin(co),Roughness=.3));bpy.context.object.data.polygons.foreach_set('use_smooth',[True]*len(bpy.context.object.data.polygons))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.13,location=B(-5.2,14.0,-15));bpy.context.object.data.materials.append(lumi('globe','#ffcf8f',14));tube('fil',[B(-5.2,15,-15),B(-5.2,24,-15)],.004,mat('fil',Base_Color=(.01,.01,.01)))
    te=h.point('head')+np.array([0,.4,.9]);zone('chaud',B(-7,15,-3),(.5,.5),'#ffcf9a',15,bl(te));zone('face',B(7,12,13),(.9,.9),'#ffe2c4',11,bl(te));zone('froid',B(13,9,-9),(.6,1.2),'#86aee8',16,bl(te));zone('mur_',B(2,20,-17),(1.5,.3),'#ffbe78',14,B(2,6,-26))
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.012,.010,.009,1);CA=te+np.array([.9,.55,11.5]);camera(s,bl(CA),bl(te+np.array([-.05,-1.55,0])),62,bl(te+np.array([0,0,.5])),2.8);return s
def maison():
    s=vide();rng=np.random.default_rng(9);h=Humain(expr={},**HUGO);c=np.array([.55,4.9,3.1]);P=h.saisir({},'R',c+np.array([-.44,.45,0]),(.35,.2,1),(1,0,.1),(-.6,-1,-.2),plis=(48,42,25),pouce=18,ecart=.16,av=.95);P=dict(P);P['upperarm01.L']=[((0,0,1),-32)]
    h.pose(P);corps(h);yeux(h);coiffe_h(h,rng,'#150d09');haut(h,tissu('pull','#2b3038',700,.55),gros=.10,cou=6.98,pli=.17,bas=-3.);col(h);m,_=tasse(c);anse(m,c,2.4)
    # façade (z = 7), fenêtre de la cuisine, porte, lampe ; dm
    crep=tissu('crepi','#8b8578',70,.9,.95);crep.node_tree.nodes['Bump'].inputs['Distance'].default_value=.006;Z=7.
    fx0,fx1,fy0,fy1=-6.5,7.5,-.3,12.;L=46
    for x0,x1,y0,y1 in((-L,fx0,-14,22),(fx1,L,-14,22),(fx0,fx1,-14,fy0),(fx0,fx1,fy1,22)):boite('fac',B((x0+x1)/2,(y0+y1)/2,Z-1),((x1-x0)*.1,.2,(y1-y0)*.1),crep,.002)
    bo=mat('volet',Base_Color=lin('#2f4f52'),Roughness=.55);bl_=mat('cadre',Base_Color=lin('#d8d2c4'),Roughness=.45)
    for x,w in((fx0,.07),(fx1,.07),(3.4,.05)):boite('c',B(x,(fy0+fy1)/2,Z-.3),(w,.08,1.25),bl_,.006)
    for y,e in((fy0,.07),(fy1,.07),(10.05,.04)):boite('c',B(.5,y,Z-.3),(1.45,.08,e),bl_,.006)
    boite('appui',B(.5,-1.0,Z+.5),(1.65,.24,.06),mat('pierre',Base_Color=lin('#77726a'),Roughness=.8),.008)
    for g,x in((-1,fx0-3.9),(1,fx1+3.9)):
        boite('v',B(x,5.85,Z+.25),(.70,.045,1.27),bo,.006)
        for k in range(13):boite('l',B(x,.9+k*.83,Z+.55),(.52,.02,.055),bo,.004,.5)
    # porte
    px=-25;boite('porte',B(px,1.5,Z+.05),(.95,.06,2.1),mat('porte',Base_Color=lin('#5a2a20'),Roughness=.4),.01);
    for x in(px-5.2,px+5.2):boite('c',B(x,1.5,Z+.2),(.1,.1,2.2),bl_,.006)
    boite('c',B(px,12.4,Z+.2),(1.14,.1,.1),bl_,.006);boite('marche',B(px,-9.3,Z+3),(1.6,.8,.16),mat('pierre2',Base_Color=lin('#77726a'),Roughness=.5),.01)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.07,location=B(px+9,10.5,Z+1.5));bpy.context.object.data.materials.append(lumi('appl','#ffb060',26));zone('applique',B(px+9,10.2,Z+2.6),(.12,.12),'#ffab5e',16,B(px+4,0,Z))
    boite('gout',B(0,22.6,Z+1.2),(9.5,.34,.18),mat('zinc',Base_Color=lin('#4a4d50'),Metallic=.7,Roughness=.4),.02);tuile=tissu('tuile','#4a2a20',30,.8);
    for k in range(6):boite('toit',B(0,24+k*1.5,Z+.8-k*2.2),(9.6,.30,.06),tuile,.02,.6)
    sol=mat('sol',Base_Color=lin('#1b1d1e'),Roughness=.16);n=nd(sol,'ShaderNodeTexNoise',Scale=5.,Detail=8.);bu=nd(sol,'ShaderNodeBump',Strength=.35,Distance=.02);ln(sol,n.outputs['Fac'],bu.inputs['Height']);ln(sol,bu.outputs[0],sol.node_tree.nodes['Principled BSDF'].inputs['Normal']);boite('sol',B(0,-10.8,60),(14,13,.1),sol,.001)
    hm=mat('haie',Base_Color=lin('#16241a'),Roughness=.8)
    n=26000;c0=np.stack([rng.uniform(-16,20,n),np.zeros(n),Z+rng.normal(3.2,.7,n)],1);hh=-5.3+.7*np.sin(c0[:,0]*.7)+.4*np.sin(c0[:,0]*2.3);c0[:,1]=hh-5*rng.random(n)**2.2+rng.normal(0,.25,n);e=rng.normal(0,1,(n,3));e/=np.linalg.norm(e,axis=1,keepdims=True);g=np.cross(e,rng.normal(0,1,(n,3)));g/=np.linalg.norm(g,axis=1,keepdims=True);q=np.stack([c0-e*.34,c0+g*.15,c0+e*.34,c0-g*.15],1).reshape(-1,3);hm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35;maille('haie',bl(q),np.arange(4*n).reshape(-1,4).tolist(),hm,lisse=False)
    # intérieur
    mur=tissu('murc','#c9a877',90,.15);boite('fond',B(0,6,-34),(6,.1,4),mur,.001);boite('pl',B(0,20,-14),(6,4.4,.1),mur,.001)
    for x in(-24,24):boite('cote',B(x,6,-14),(.1,4.4,4),mur,.001)
    boite('hau',B(7,13,-32),(1.6,.35,.8),mat('meuble',Base_Color=lin('#3c4a45'),Roughness=.5),.01);boite('fri',B(-12,2,-31),(.75,.7,2.2),mat('frigo',Base_Color=lin('#b9b7b0'),Roughness=.3),.03)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.14,location=B(4.8,13.2,-16));bpy.context.object.data.materials.append(lumi('globe','#ffcf8f',11));zone('int',B(4.8,11.5,-16),(.5,.5),'#ffbd76',75,B(0,6,-34));zone('int2',B(5,17,-8),(.6,.6),'#ffc384',26,B(0,7,0))
    vit=mat('vitre',Base_Color=(1,1,1),Roughness=.0,Transmission_Weight=1.,IOR=1.1);o=boite('vitre',B(.5,5.9,Z-.3),(1.4,.006,1.2),vit,.0005);o.visible_shadow=False
    zone('phares',B(-6,-4,150),(1.4,.3),'#fff0d8',130,B(-8,4,Z));zone('lune',B(-60,80,120),(6,6),'#6f95e0',520,B(0,0,Z))
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.004,.006,.012,1)
    CA=np.array([-5.,3.5,118]);cib=np.array([-1.6,5.9,Z]);d=cib-CA;d/=np.linalg.norm(d);rt=np.cross(d,[0,1,0]);rt/=np.linalg.norm(rt);up=np.cross(rt,d)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1);o=bpy.context.object;Sv=np.array([v.co for v in o.data.vertices]);Sf=np.array([f.vertices for f in o.data.polygons]);bpy.data.objects.remove(o);GO=[];DG=16.
    while len(GO)<1500:
        u,w=rng.uniform(-2.6,2.6),rng.uniform(-4.4,4.4);r=.016*(1/rng.uniform(.05,1))**.66*rng.uniform(.6,1.1)
        if (u/1.25-.15)**2+((w-.1)/1.6)**2<1 and rng.random()<.85:continue
        GO.append((Sv*[r,r*1.15,r*.3])@np.array([rt,up,d])+CA+d*DG+rt*u+up*w)
    maille('gouttes',bl(np.concatenate(GO)),np.concatenate([Sf+i*len(Sv) for i in range(len(GO))]).tolist(),mat('eau',Roughness=0.,IOR=1.33,Transmission_Weight=1.,Base_Color=(1,1,1)))
    camera(s,bl(CA),bl(cib),112,bl(cib),9.);return s
if __name__=='__main__':W=int(sys.argv[2]);s=globals()[sys.argv[1]]();rendu(s,sys.argv[4],W,W*16//9,int(sys.argv[3]),expo=.3 if sys.argv[1]=='maison' else .45)

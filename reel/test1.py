import sys,time;sys.path.insert(0,'.')
bpy=__import__('bpy');bpy.ops.wm.read_factory_settings(use_empty=True)
from hugo import *
H=Humain('male',{'head/head-oval':.5,'nose/nose-scale-horiz-decr':.25,'nose/nose-hump-incr':.25,'chin/chin-width-incr':.2,'cheek/*cheek-bones-incr':.25,'cheek/*cheek-volume-decr':.35,'eyes/*eye-scale-incr':.25,'eyes/*eye-bag-incr':.45,'mouth/mouth-scale-horiz-incr':.1},age=.22)
H.expr({'eyebrows-#-inner-up':.7,'eye-#-opened-up':.35 if 0 else 0,'mouth-open':.18} if 0 else {'eyebrows-#-inner-up':.7,'mouth-open':.15})
S=bpy.context.scene;mp=peau('peau',(.56,.34,.25),(.42,.16,.14),1.);corps(H,mp,True);T=surface(H);e=(B3(H.v[SK['joints']['eye.L____head']]).mean(0)+B3(H.v[SK['joints']['eye.R____head']]).mean(0))/2;print('yeux',e);yeux(H,vise=(e[0]-.3,e[1]-1,e[2]-.15));mc=poil('ch',(.018,.011,.008));t=time.time();cils(H,mc);sourcils(H,T,mc);coiffure_courte(H,T,mc);print('cheveux',time.time()-t)
c=bpy.data.cameras.new('c');c.lens=85;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=(.25,e[1]-1.15,e[2]+.0);o.rotation_euler=(Vector((0,e[1]+.05,e[2]-.03))-o.location).to_track_quat('-Z','Y').to_euler();S.camera=o
def zone(p,c_,en,t,co):l=bpy.data.lights.new('l','AREA');l.energy=en;l.size=t;l.color=co;q=bpy.data.objects.new('l',l);q.location=p;q.rotation_euler=(Vector(e)-Vector(p)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(q)
zone((-.6,e[1]-.9,e[2]+.5),0,9,.6,(1,.93,.85));zone((.9,e[1]+.5,e[2]+.3),0,12,.4,(.6,.75,1));S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.05,.06,.08,1)
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=540;S.render.resolution_y=720;S.render.filepath='/tmp/t1.png';S.view_settings.view_transform='AgX';t=time.time();bpy.ops.render.render(write_still=True);print('rendu',time.time()-t)

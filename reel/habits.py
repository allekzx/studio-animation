from hugo import *
from hugo import _m,_attrs
TORSE=['spine01','spine02','spine03','spine04','spine05','breast.L','breast.R','clavicle.L','clavicle.R','shoulder01.L','shoulder01.R','pelvis.L','pelvis.R','root'];BRAS=['upperarm01.L','upperarm01.R','upperarm02.L','upperarm02.R','lowerarm01.L','lowerarm01.R','lowerarm02.L','lowerarm02.R']
def poids(noms):
    w=np.zeros(len(BV))
    for b in noms:
        for i,q in WG.get(b,[]):w[i]+=q
    return w
def normales(V,F):
    n=np.zeros_like(V)
    for f in F:
        a,b,c=V[f[0]],V[f[1]],V[f[2]];m=np.cross(b-a,c-a)
        for i in f:n[i]+=m
    return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
def habit(H,nom,garde,ep,mat,ample=.06,pas=22,corps_=None,solide=.0022,sub=1,raide=8.,epingle=None,grav=1.,jupe=0):
    # vêtement = surface du corps décalée, puis simulation de tissu légèrement trop grand : vrais plis
    F=[BF[k] for k,g in enumerate(BG) if g=='body' and garde(BF[k])];V=B3(H.v);n=normales(V,F);V2=V+n*(ep if np.isscalar(ep) else ep[:,None]);o=maille(nom,V2,F,None,mat,0);S=bpy.context.scene
    bpy.context.view_layer.objects.active=o;q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=1;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.modifier_apply(modifier='s')
    if corps_ is not None and not any(m.type=='COLLISION' for m in corps_.modifiers):c=corps_.modifiers.new('col','COLLISION');corps_.collision.thickness_outer=.002;corps_.collision.cloth_friction=12
    if pas:
        me=o.data;vg=o.vertex_groups.new(name='p');co=np.array([v.co for v in me.vertices]);w=epingle(co,me) if epingle else np.zeros(len(co))
        for i in np.nonzero(w>0)[0]:vg.add([int(i)],float(w[i]),'REPLACE')
        c=o.modifiers.new('c','CLOTH');s=c.settings;s.quality=7;s.mass=.25;s.tension_stiffness=s.compression_stiffness=raide;s.shear_stiffness=raide*.6;s.bending_stiffness=.25;s.air_damping=3;s.shrink_min=-ample;s.shrink_max=-ample;s.vertex_group_mass='p';s.pin_stiffness=1;s.effector_weights.gravity=grav;c.collision_settings.distance_min=.003;c.collision_settings.use_self_collision=False;c.collision_settings.collision_quality=3;c.point_cache.frame_start=1;c.point_cache.frame_end=pas+1
        for f in range(1,pas+1):S.frame_set(f)
        bpy.ops.object.modifier_apply(modifier='c') if 0 else None
        d=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(d);o.modifiers.clear();o.data=m;S.frame_set(1)
    q=o.modifiers.new('l','SMOOTH');q.factor=.5;q.iterations=2
    if solide:q=o.modifiers.new('e','SOLIDIFY');q.thickness=solide;q.offset=1
    q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o
def tissu(nom,col,rough=.85,ech=900,force=.25,dist=.0006,brillant=.3,tache=.25,maille_=None):
    m,t=noeuds(nom);p=N(t,'BsdfPrincipled');t.links.new(p.outputs[0],t.nodes[0].inputs[0]);co=N(t,'TexCoord').outputs['Object'];n=N(t,'TexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=5;t.links.new(co,n.inputs['Vector']);c=mix_(t,tuple(a*(1-tache) for a in col),tuple(a*(1+tache) for a in col),n.outputs[0]);t.links.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Sheen Weight'].default_value=brillant;p.inputs['Sheen Roughness'].default_value=.45
    if maille_:
        w=N(t,'TexWave');w.bands_direction='X';w.inputs['Scale'].default_value=maille_;w.inputs['Distortion'].default_value=1.2;w.inputs['Detail'].default_value=1;w.inputs['Detail Scale'].default_value=3.;t.links.new(co,w.inputs['Vector']);w2=N(t,'TexWave');w2.bands_direction='Z';w2.inputs['Scale'].default_value=maille_*1.1;t.links.new(co,w2.inputs['Vector']);h=math_(t,'ADD',w.outputs['Fac'],math_(t,'MULTIPLY',w2.outputs['Fac'],.55));no=N(t,'TexNoise');no.inputs['Scale'].default_value=700;t.links.new(co,no.inputs['Vector']);h=math_(t,'ADD',h,math_(t,'MULTIPLY',no.outputs[0],.8))
    else:
        no=N(t,'TexNoise');no.inputs['Scale'].default_value=ech;no.inputs['Detail'].default_value=3;t.links.new(co,no.inputs['Vector']);h=no.outputs[0]
    b=N(t,'Bump');b.inputs['Strength'].default_value=force;b.inputs['Distance'].default_value=dist;t.links.new(h,b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal']);return m
def sol_cam(loc,vers,lens,f=None,ouv=2.8):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_width=36;c.sensor_fit='VERTICAL';c.sensor_height=36;o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(vers)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o;c.clip_start=.01
    if f is not None:c.dof.use_dof=True;c.dof.focus_distance=f;c.dof.aperture_fstop=ouv
    return o
def zone(p,vers,en,t,co,ty='AREA'):
    l=bpy.data.lights.new('l',ty);l.energy=en;l.color=co
    if ty=='AREA':l.size=t
    else:l.shadow_soft_size=t
    q=bpy.data.objects.new('l',l);q.location=p;q.rotation_euler=(Vector(vers)-Vector(p)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(q);return q
def reglages(w,h,spl,sortie,expo=0.,fond=(.01,.012,.02)):
    S=bpy.context.scene;S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(*fond,1);S.render.engine='CYCLES';S.cycles.samples=spl;S.cycles.use_denoising=True;S.cycles.adaptive_threshold=.03;S.cycles.caustics_reflective=S.cycles.caustics_refractive=False;S.cycles.sample_clamp_indirect=4;S.render.resolution_x=w;S.render.resolution_y=h;S.view_settings.view_transform='AgX';S.view_settings.exposure=expo;S.render.filepath=sortie
def neuf():
    bpy.ops.wm.read_factory_settings(use_empty=True);_m.clear()

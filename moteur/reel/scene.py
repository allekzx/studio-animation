# outils Blender (Cycles) : peau, yeux, cheveux, tissu, rendu
import bpy,numpy as np,sys,math
sys.path.insert(0,'/home/claude/studio-animation/moteur/reel');from humain import *
from scipy.spatial import cKDTree
TX='/home/claude/humains/mpfb2/src/mpfb/data/textures/'
def vide():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;return s
def mat(n,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 else v
    return m
def lin(h):c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c)
def nd(m,t,loc=None,**k):
    n=m.node_tree.nodes.new(t)
    for a,v in k.items():
        if hasattr(n,a) and a not in('scale',):setattr(n,a,v)
        else:n.inputs[a.replace('_',' ')].default_value=v
    return n
def ln(m,a,b):m.node_tree.links.new(a,b)
def maille(nom,v,F,m=None,uv=None,lisse=True,sub=0,cols=None):
    F=[[a[0] if isinstance(a,tuple) else a for a in f] for f in F];U=None
    me=bpy.data.meshes.new(nom);me.from_pydata([tuple(p) for p in v],[],F);me.update()
    if lisse:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None:l=me.uv_layers.new(name='u');l.data.foreach_set('uv',np.array(uv,float).reshape(-1))
    for n,c in(cols or {}).items():a=me.color_attributes.new(n,'FLOAT_COLOR','POINT');a.data.foreach_set('color',np.array(c,float).reshape(-1))
    o=bpy.data.objects.new(nom,me);bpy.context.scene.collection.objects.link(o)
    if m:me.materials.append(m)
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    return o
def garde(F,v):   # ne conserve que les sommets utiles
    i=np.unique([a[0] for f in F for a in f]);k=-np.ones(len(v),int);k[i]=np.arange(len(i));return i,[[(k[a[0]],a[1]) for a in f] for f in F]
def normales(v,F):
    n=np.zeros_like(v)
    for f in F:
        q=[a[0] for a in f];c=np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])+(np.cross(v[q[2]]-v[q[0]],v[q[3]]-v[q[0]]) if len(q)>3 else 0);n[q]+=c
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def masque(noms):   # masques de zones lus par les UV, moyennés par sommet
    from PIL import Image
    o={}
    for n in noms:
        im=np.array(Image.open(TX+f'mpfb_{n}.jpg').convert('L'),float)/255;s=np.zeros(len(V0));c=np.zeros(len(V0))
        for f in FA['body']:
            for a,t in f:u=UV[t];s[a]+=im[min(2047,int((1-u[1])*2047)),min(2047,int(u[0]*2047))];c[a]+=1
        o[n]=s/np.maximum(c,1)
    return o
def brins(nom,P,r,m,r1=.25):   # P (n, k, 3)
    n,k,_=P.shape;c=bpy.data.hair_curves.new(nom);c.add_curves([k]*n);c.points.foreach_set('position',P.reshape(-1).astype(np.float32));R=(np.array(r).reshape(-1,1)*np.linspace(1,r1,k)[None]).reshape(-1);a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',R.astype(np.float32));o=bpy.data.objects.new(nom,c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
def cheveu(h,rough=.32,ale=.12):
    m=bpy.data.materials.new('chev');m.use_nodes=True;t=m.node_tree;t.nodes.clear();b=t.nodes.new('ShaderNodeBsdfHairPrincipled');o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(b.outputs[0],o.inputs[0]);b.parametrization='COLOR';b.inputs['Color'].default_value=(*lin(h),1);b.inputs['Roughness'].default_value=rough
    for n,v in(('Radial Roughness',.4),('Random Roughness',.3)):
        if n in b.inputs:b.inputs[n].default_value=v
    return m
def peau(teint=('#c69a82','#b06a58','#85574a'),barbe=.0,mouille=0.):
    m=mat('peau',Roughness=.46);t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.22;b.inputs['Subsurface Radius'].default_value=(1.,.32,.16);b.inputs['Subsurface Scale'].default_value=.0055;b.inputs['Specular IOR Level'].default_value=.42
    A=nd(m,'ShaderNodeAttribute',attribute_name='zones');S=nd(m,'ShaderNodeSeparateColor');ln(m,A.outputs['Color'],S.inputs[0])
    co=nd(m,'ShaderNodeTexCoord');n1=nd(m,'ShaderNodeTexNoise',Scale=42.,Detail=6.,Roughness=.65);n2=nd(m,'ShaderNodeTexNoise',Scale=230.,Detail=3.);ln(m,co.outputs['Object'],n1.inputs['Vector']);ln(m,co.outputs['Object'],n2.inputs['Vector'])
    def mx(a,c,f):q=nd(m,'ShaderNodeMix',data_type='RGBA');q.inputs[6].default_value=a if isinstance(a,tuple) else (0,0,0,1);(ln(m,a,q.inputs[6]) if not isinstance(a,tuple) else None);q.inputs[7].default_value=c;ln(m,f,q.inputs[0]);return q.outputs[2]
    def rp(s,a,c,hi=1.):r=nd(m,'ShaderNodeMapRange');r.inputs[1].default_value=a;r.inputs[2].default_value=c;r.inputs[4].default_value=hi;ln(m,s,r.inputs[0]);return r.outputs[0]
    c=mx((*lin(teint[0]),1),(*lin(teint[1]),1),rp(n1.outputs['Fac'],.42,.78,.45));c=mx(c,(*lin(teint[1]),1),S.outputs[0]);c=mx(c,(*lin('#a2514a'),1),S.outputs[1]);c=mx(c,(*lin('#33241e'),1),S.outputs[2]);sp=mx(c,(*lin(teint[2]),1),rp(n2.outputs['Fac'],.66,.74,.30));ln(m,sp,b.inputs['Base Color'])
    v=nd(m,'ShaderNodeTexVoronoi',Scale=900.);ln(m,co.outputs['Object'],v.inputs['Vector']);w=nd(m,'ShaderNodeTexNoise',Scale=520.,Detail=4.);ln(m,co.outputs['Object'],w.inputs['Vector']);ad=nd(m,'ShaderNodeMath',operation='MULTIPLY_ADD');ln(m,v.outputs['Distance'],ad.inputs[0]);ad.inputs[1].default_value=.8;ln(m,w.outputs['Fac'],ad.inputs[2]);bu=nd(m,'ShaderNodeBump',Strength=.45,Distance=.0006);ln(m,ad.outputs[0],bu.inputs['Height']);ln(m,bu.outputs[0],b.inputs['Normal'])
    ro=nd(m,'ShaderNodeMapRange');ro.inputs[3].default_value=.44-.1*mouille;ro.inputs[4].default_value=.66-.15*mouille;ln(m,n1.outputs['Fac'],ro.inputs[0]);ln(m,ro.outputs[0],b.inputs['Roughness']);b.inputs['Coat Weight'].default_value=.03+.3*mouille;b.inputs['Coat Roughness'].default_value=.28;return m
def yeux(h,iris='brown_eye',regard=(0,0)):
    e,t,F=h.yeux();E=e.copy()
    for s,b in((1,'eye.L'),(-1,'eye.R')):
        i=np.where(e[:,0]*s>0)[0];c=(e[i].min(0)+e[i].max(0))/2;c[2]-=.0;R=rot([0,1,0],regard[0])@rot([1,0,0],-regard[1]);E[i]=(e[i]-c)@R.T+c
    M=h.m('head');E=E@M[:3,:3].T+M[:3,3];m=mat('oeil',Roughness=.12);im=nd(m,'ShaderNodeTexImage');im.image=bpy.data.images.load(D+'eyes/materials/'+iris+'.png');b=m.node_tree.nodes['Principled BSDF'];ln(m,im.outputs[0],b.inputs['Base Color']);ln(m,im.outputs[1],b.inputs['Alpha']);b.inputs['Coat Weight'].default_value=1.;b.inputs['Coat Roughness'].default_value=.02;b.inputs['Subsurface Weight'].default_value=.1;b.inputs['Subsurface Scale'].default_value=.002
    return maille('yeux',bl(E),F,m,[t[a[1]] for f in F for a in f],sub=1)
def rendu(s,f,W,H,n=48,expo=0.,look='AgX - Medium High Contrast'):
    s.render.resolution_x=W;s.render.resolution_y=H;s.cycles.samples=n;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_adaptive_sampling=True;s.cycles.max_bounces=8;s.cycles.transparent_max_bounces=16;s.cycles.caustics_refractive=False;s.cycles.caustics_reflective=False;s.cycles.sample_clamp_indirect=4.;s.view_settings.view_transform='AgX'
    try:s.view_settings.look=look
    except Exception as x:print(x)
    s.view_settings.exposure=expo;s.render.image_settings.file_format='PNG';s.render.filepath=f;s.render.use_persistent_data=True;bpy.ops.render.render(write_still=True)
def zone(nom,c,t,co,en,fo=None):
    l=bpy.data.lights.new(nom,'AREA');l.shape='RECTANGLE';l.size,l.size_y=t;l.color=lin(co);l.energy=en;o=bpy.data.objects.new(nom,l);bpy.context.scene.collection.objects.link(o);o.location=c;vise(o,fo);return o
def vise(o,p):
    from mathutils import Vector
    o.rotation_euler=(Vector(p)-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
def camera(s,p,v,mm=85,f=None,ouv=2.):
    c=bpy.data.cameras.new('c');c.lens=mm;c.sensor_width=36;c.sensor_fit='VERTICAL';c.sensor_height=36;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=p;vise(o,v);s.camera=o
    if f is not None:c.dof.use_dof=True;c.dof.focus_distance=float(np.linalg.norm(np.array(p)-np.array(f)));c.dof.aperture_fstop=ouv
    return o

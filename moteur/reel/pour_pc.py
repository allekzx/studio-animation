# prépare l'essai pour le PC d'Alex : hugo.blend + mouvements.npz + rendu_pc.py + LANCER.bat   (python3 pour_pc.py dossier "t0,t1,...")
import sys,os
O,TS=sys.argv[1],sys.argv[2];os.makedirs(O,exist_ok=True);src=open('/home/claude/studio-animation/moteur/reel/volant_anime.py').read();cut=src.index("q=sys.argv[4]");sys.argv=['x','/tmp/pc_tmp','1080','64',TS];exec(src[:cut])
T_=[float(x) for x in TS.split(',')];R_={};noms=[co.name,haut_.name,cei.name,iy.name,mob.name]+[o.name for o,p,j,w in BR if j is None];poil=[(o,p,j,w) for o,p,j,w in BR if j is not None]
for n,(o,p,j,w) in enumerate(poil):o.name=f'poil{n}';R_[f'p_{n}']=np.zeros(0)
for k,t in enumerate(T_):
    pose(t)
    for n in noms:m=ob[n].data;a=np.zeros(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',a);R_[f'{k}|m|{n}']=a
    for n,(o,p,j,w) in enumerate(poil):a=np.zeros(p.shape[0]*p.shape[1]*3,np.float32);o.data.points.foreach_get('position',a);R_[f'{k}|h|poil{n}']=a.astype(np.float32)
    for o,P in col_:R_[f'{k}|c|{o.name}']=np.array([p.co[:] for sp in o.data.splines for p in sp.points],np.float32)
    L=[cam,lp_,l2]+[o for o,_ in feux];R_[f'{k}|o']=np.array([list(o.location)+list(o.rotation_euler) for o in L],np.float32);R_[f'{k}|e']=np.array([bpy.data.lights[n].energy for n in('ecran','ecran2')]+[lp_.data.energy,l2.data.energy,cam.data.dof.focus_distance],np.float32);carte(t,f'{O}/carte_{k}.png')
L=[cam,lp_,l2]+[o for o,_ in feux];R_={a:b for a,b in R_.items() if '|' in a};np.savez_compressed(O+'/mouvements.npz',n=len(T_),objets=np.array([o.name for o in L]),lampes=np.array(['ecran','ecran2',lp_.data.name,l2.data.name]),**R_)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=O+'/hugo.blend',compress=True)
open(O+'/rendu_pc.py','w').write('''import bpy,numpy as np,os,time
D=os.path.dirname(bpy.data.filepath);Z=np.load(os.path.join(D,"mouvements.npz"));s=bpy.context.scene;ob=bpy.data.objects;c=s.cycles
p=bpy.context.preferences.addons["cycles"].preferences;mode="processeur"
for ty in("OPTIX","CUDA"):
    try:
        p.compute_device_type=ty;p.get_devices();g=[d for d in p.devices if d.type==ty]
        if g:
            for d in p.devices:d.use=d.type==ty
            c.device="GPU";mode=ty+" "+g[0].name;break
    except Exception as x:print(x)
s.render.resolution_x,s.render.resolution_y=1080,1920;s.render.resolution_percentage=100;c.samples=64;c.use_denoising=True;c.denoiser="OPENIMAGEDENOISE";c.use_adaptive_sampling=True;c.max_bounces=8;c.transparent_max_bounces=16;c.sample_clamp_indirect=4;c.caustics_refractive=c.caustics_reflective=False;s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast";s.view_settings.exposure=.45;s.render.image_settings.file_format="PNG";s.render.use_persistent_data=True
os.makedirs(os.path.join(D,"images"),exist_ok=True);L=[];im=next(n for n in bpy.data.materials["reflet"].node_tree.nodes if n.type=="TEX_IMAGE")
for k in range(int(Z["n"])):
    for a in Z.files:
        q=a.split("|")
        if q[0]!=str(k) or len(q)<2:continue
        v=Z[a]
        if q[1]=="m":m=ob[q[2]].data;m.vertices.foreach_set("co",v);m.update()
        elif q[1]=="h":d=ob[q[2]].data;d.points.foreach_set("position",v);d.update_tag()
        elif q[1]=="c":
            for x,y in zip([x for sp in ob[q[2]].data.splines for x in sp.points],v):x.co=y
        elif q[1]=="o":
            for n,y in zip(Z["objets"],v):ob[str(n)].location=y[:3];ob[str(n)].rotation_euler=y[3:]
        elif q[1]=="e":
            for n,y in zip(Z["lampes"],v):bpy.data.lights[str(n)].energy=float(y)
            s.camera.data.dof.focus_distance=float(v[4])
    im.image=bpy.data.images.load(os.path.join(D,"carte_%d.png"%k));s.render.filepath=os.path.join(D,"images","hugo_%02d.png"%k);t=time.time();bpy.ops.render.render(write_still=True);L.append(time.time()-t);print("IMAGE",k+1,"sur",int(Z["n"]),": %.1f secondes"%L[-1],flush=True)
r="Calcul sur : %s\\nSecondes par image : %s\\nMoyenne sans la premiere : %.1f secondes\\n"%(mode,", ".join("%.1f"%x for x in L),sum(L[1:])/max(1,len(L)-1));open(os.path.join(D,"RESULTAT.txt"),"w").write(r);print(r)
''')
open(O+'/LANCER.bat','w',newline='\r\n').write(r'''@echo off
cd /d "%~dp0"
set "B="
for /d %%d in ("%ProgramFiles%\Blender Foundation\Blender*") do set "B=%%d\blender.exe"
if not defined B (echo Blender n'est pas installe. Installe-le depuis blender.org puis relance ce fichier. & pause & exit /b)
"%B%" -b hugo.blend -P rendu_pc.py
echo.
echo Termine. Envoie a Claude le contenu de RESULTAT.txt
pause
''')

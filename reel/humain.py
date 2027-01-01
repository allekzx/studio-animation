# Personnages réalistes : corps MakeHuman (CC0) déformé, posé, habillé, coiffé, pour Blender (bpy)
import bpy,numpy as np,json,os,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D='/home/claude/mh/mh/makehuman/data/'
def _obj(p):
    V=[];UV=[];F=[];FT=[];G=[];g=''
    for l in open(p):
        if l[:2]=='v ':V.append([float(a) for a in l.split()[1:4]])
        elif l[:3]=='vt ':UV.append([float(a) for a in l.split()[1:3]])
        elif l[:2]=='g ':g=l.split()[1]
        elif l[:2]=='f ':
            q=[a.split('/') for a in l.split()[1:]];F.append([int(a[0])-1 for a in q]);FT.append([int(a[1])-1 for a in q] if len(q[0])>1 and q[0][1] else None);G.append(g)
    return np.array(V),np.array(UV),F,FT,G
BV,BU,BF,BT,BG=_obj(D+'3dobjs/base.obj');_T={}
def cible(n):
    if n not in _T:
        i=[];d=[]
        for l in open(D+'targets/'+n+'.target'):
            if l.strip() and l[0]!='#':q=l.split();i.append(int(q[0]));d.append([float(a) for a in q[1:4]])
        o=np.zeros_like(BV)
        if i:o[i]=d
        _T[n]=o
    return _T[n]
masque=lambda *n:(lambda m:m/m.max())(sum(np.linalg.norm(cible(a),axis=1) for a in n))
SK=json.load(open(D+'rigs/default.mhskel'));WG=json.load(open(D+'rigs/default_weights.mhw'))['weights']
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def axe(u,a):u=np.array(u,float);u/=np.linalg.norm(u);K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
B3=lambda v:np.stack([v[...,0],-v[...,2],v[...,1]],-1)*.1      # MakeHuman (dm, y en haut) -> Blender (m, z en haut)
class Humain:
    def __init__(s,genre,traits,age=.15,tete=1.,yeux=1.):
        s.g=genre;v=BV.copy()
        for a,w in(('young',1-age),('old',age)):v+=w*(cible(f'macrodetails/universal-{genre}-{a}-averagemuscle-averageweight')+cible(f'macrodetails/caucasian-{genre}-{a}'))
        for n,w in traits.items():
            for q in([n.replace('*','l-'),n.replace('*','r-')] if '*' in n else [n.replace('#','left'),n.replace('#','right')] if '#' in n else [n]):v+=w*cible(q)
        s.v0=v.copy();s.v=v;s.J=lambda n:v[SK['joints'][n]].mean(0);s.M=None
        if tete!=1:
            w=np.zeros(len(v));
            for b in s._desc('neck03')+['neck03']:
                for i,q in WG.get(b,[]):w[i]+=q
            c=v[SK['joints'][SK['bones']['head']['head']]].mean(0);s.v=v=c+(v-c)*(1+(tete-1)*np.clip(w,0,1))[:,None];s._jt(c,tete)
        s.P={b:s.v0j(SK['bones'][b]['head']) for b in SK['bones']}
    def _jt(s,c,t):s.tj=(c,t)
    def v0j(s,n):return s.v[SK['joints'][n]].mean(0)
    def _desc(s,b):
        o=[]
        for k,q in SK['bones'].items():
            if q['parent']==b:o+=[k]+s._desc(k)
        return o
    def expr(s,d):
        for n,w in d.items():
            for q in([n.replace('#','left'),n.replace('#','right')] if '#' in n else [n]):s.v=s.v+w*cible('expression/units/caucasian/'+q)
        return s
    def pose(s,R):   # R : os -> matrice (axes MakeHuman, pivot tête de l'os), enchaînées
        M={}
        def m(b):
            if b in M:return M[b]
            p=SK['bones'][b]['parent'];A,t=m(p) if p else (np.eye(3),np.zeros(3));
            if b in R:h=s.P[b];A2=A@R[b];t2=A@(h-R[b]@h)+t;A,t=A2,t2
            M[b]=(A,t);return M[b]
        o=np.zeros_like(s.v);W=np.zeros(len(s.v))
        for b in SK['bones']:
            w=WG.get(b)
            if not w:continue
            A,t=m(b);i=np.array([a[0] for a in w]);q=np.array([a[1] for a in w]);o[i]+=q[:,None]*(s.v[i]@A.T+t);W[i]+=q
        k=W>1e-6;u=s.v.copy();u[k]=o[k]/W[k][:,None];
        # aides (yeux, cils, dents) : suivent la tête
        A,t=m('head');h=~k;u[h]=s.v[h]@A.T+t;s.M=M;s.v=u;s.mb=m;return s
    def bras(s,R,c,cible,coude,doigts,paume,serre=.9,pouce=.5,ecart=0.):
        # c='L'/'R' ; cible poignet (Blender) ; coude : direction où pointe le coude ; doigts/paume : directions de la main
        I=lambda v:np.array([v[0],v[2],-v[1]])*10.;u=lambda v:v/np.linalg.norm(v)
        def chaine(b):
            p=SK['bones'][b]['parent'];A,t=chaine(p) if p else (np.eye(3),np.zeros(3))
            if b in R:h=s.P[b];return A@R[b],A@(h-R[b]@h)+t
            return A,t
        bu,bl,bw='upperarm01.'+c,'lowerarm01.'+c,'wrist.'+c;A,t=chaine(SK['bones'][bu]['parent']);S,E,W=s.P[bu],s.P[bl],s.P[bw];S_=A@S+t;X=I(cible);a,b=np.linalg.norm(E-S),np.linalg.norm(W-E);d=X-S_;l=min(np.linalg.norm(d),(a+b)*.995);d=u(d);po=u(np.array([coude[0],coude[2],-coude[1]],float));po=u(po-d*(po@d));ca=(a*a+l*l-b*b)/(2*a*l);E_=S_+d*a*ca+po*a*math.sqrt(max(0,1-ca*ca));W_=S_+d*l
        def base(x,y):x=u(x);y=u(y-x*(x@y));return np.stack([x,y,np.cross(x,y)],1)
        n0=np.cross(E-S,W-E);n0=n0 if np.linalg.norm(n0)>.05 else np.array([0,1.,0]);n1=np.cross(E_-S_,W_-E_);
        Gu=base(E_-S_,n1)@base(E-S,n0).T;Gl=base(W_-E_,n1)@base(W-E,n0).T
        J=lambda n:s.P[n+'.'+c];f0=u((J('finger2-1')+J('finger3-1')+J('finger4-1')+J('finger5-1'))/4-W);sg=1 if c=='L' else -1;p0=u(np.cross(J('finger2-1')-W,J('finger5-1')-W))*sg;p0=p0 if p0[1]<.3 else -p0
        Gh=base(np.array([doigts[0],doigts[2],-doigts[1]],float),np.array([paume[0],paume[2],-paume[1]],float))@base(f0,p0).T
        # torsion de l'avant-bras répartie
        ax=u(W_-E_);Q=Gh@Gl.T;q=np.array([Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1]]);tw=2*math.atan2(q@ax/2/max(1e-6,math.sqrt(max(1e-9,1+np.trace(Q)))),math.sqrt(max(1e-9,1+np.trace(Q)))/2)
        tw=(tw+math.pi)%(2*math.pi)-math.pi;Gt=axe(ax,tw*.55)@Gl;R[bu]=A.T@Gu;R[bl]=Gu.T@Gl;R['lowerarm02.'+c]=Gl.T@Gt;R[bw]=Gt.T@Gh
        for f in range(2,6):
            fd=u(J(f'finger{f}-2')-J(f'finger{f}-1'));x=u(np.cross(fd,p0))
            for k,q in((1,.75),(2,1.15),(3,.8)):R[f'finger{f}-{k}.{c}']=axe(x,serre*q*(1+.05*(f-3)))@(axe(p0,ecart*(f-3.5)*sg) if k==1 else np.eye(3))
        fd=u(J('finger1-3')-J('finger1-2'));x=u(np.cross(fd,p0))
        for k,q in((1,.35),(2,.55),(3,.6)):R[f'finger1-{k}.{c}']=axe(x,pouce*q)
        return R
    def faces(s,f):
        i=[k for k,g in enumerate(BG) if f(g,BF[k])];return i
def maille(nom,V,F,UVi=None,mat=None,sub=0,lisse=True,attrs={}):
    u=sorted({a for f in F for a in f});r={a:i for i,a in enumerate(u)};m=bpy.data.meshes.new(nom);m.from_pydata(V[u].tolist(),[],[[r[a] for a in f] for f in F]);
    if UVi is not None:
        l=m.uv_layers.new(name='UV');l.data.foreach_set('uv',np.array([BU[a] for f in UVi for a in f],np.float32).ravel())
    for n,w in attrs.items():a=m.attributes.new(n,'FLOAT','POINT');a.data.foreach_set('value',w[u].astype(np.float32))
    if lisse:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    m.update();o=bpy.data.objects.new(nom,m);bpy.context.scene.collection.objects.link(o)
    if mat:m.materials.append(mat)
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    return o
def noeuds(nom):
    m=bpy.data.materials.new(nom);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');return m,t
def N(t,ty,**k):
    n=t.nodes.new('ShaderNode'+ty)
    for a,b in k.items():
        if a[0]=='_':n.inputs[a[1:].replace('_',' ')].default_value=b
        else:setattr(n,a,b)
    return n
def princ(nom,col,rough=.5,bump=None,**k):
    m,t=noeuds(nom);p=N(t,'BsdfPrincipled');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough
    for a,b in k.items():p.inputs[a.replace('_',' ')].default_value=b
    t.links.new(p.outputs[0],t.nodes['Material Output'].inputs[0]) if 'Material Output' in t.nodes else t.links.new(p.outputs[0],t.nodes[0].inputs[0])
    if bump:
        co=N(t,'TexCoord');n=N(t,'TexNoise');n.inputs['Scale'].default_value=bump[0];n.inputs['Detail'].default_value=6;b=N(t,'Bump');b.inputs['Strength'].default_value=bump[1];b.inputs['Distance'].default_value=bump[2];t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
    return m
def mix_(t,a,b,f,mode='MIX'):
    n=N(t,'Mix');n.data_type='RGBA';n.blend_type=mode;c=[i for i in n.inputs if i.type=='RGBA'];fa=n.inputs[0]
    for s,x in((c[0],a),(c[1],b),(fa,f)):
        if hasattr(x,'is_output'):t.links.new(x,s)
        else:s.default_value=(*x,1) if isinstance(x,tuple) and len(x)==3 else x
    return [o for o in n.outputs if o.type=='RGBA'][0]
def math_(t,op,a,b=0.,c=None):
    n=N(t,'Math');n.operation=op
    for i,x in enumerate((a,b) if c is None else (a,b,c)):
        if hasattr(x,'is_output'):t.links.new(x,n.inputs[i])
        else:n.inputs[i].default_value=x
    return n.outputs[0]
def peau(nom,base,levre,barbe=0.,mouille=0.,crane=(.03,.02,.016)):
    m,t=noeuds(nom);out=t.nodes[0];p=N(t,'BsdfPrincipled');t.links.new(p.outputs[0],out.inputs[0]);A=lambda n:(lambda q:(setattr(q,'attribute_name',n),q.outputs['Fac'])[1])(N(t,'Attribute'));co=N(t,'TexCoord').outputs['Object']
    def no(s,d=4,r=.5):n=N(t,'TexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;t.links.new(co,n.inputs['Vector']);return n.outputs[0]
    def ramp(x,a,b):n=N(t,'MapRange');n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;t.links.new(x,n.inputs['Value']);return n.outputs[0]
    c=mix_(t,base,tuple(a*b for a,b in zip(base,(.80,.62,.55))),math_(t,'MULTIPLY',ramp(no(34,5,.6),.42,.72),.55));c=mix_(t,c,tuple(a*b for a,b in zip(base,(1.02,.58,.52))),math_(t,'MULTIPLY',A('rouge'),.62));c=mix_(t,c,tuple(a*b for a,b in zip(base,(.62,.46,.50))),math_(t,'MULTIPLY',A('cerne'),.60))
    gr=N(t,'TexVoronoi');gr.inputs['Scale'].default_value=95;t.links.new(co,gr.inputs['Vector']);c=mix_(t,c,tuple(a*b for a,b in zip(base,(.48,.30,.22))),math_(t,'MULTIPLY',math_(t,'LESS_THAN',gr.outputs['Distance'],.10),math_(t,'MULTIPLY',ramp(no(22,2),.55,.7),.45)))
    if barbe:
        vo=N(t,'TexVoronoi');vo.inputs['Scale'].default_value=1150;t.links.new(co,vo.inputs['Vector']);pt=ramp(vo.outputs['Distance'],.42,.20);b=A('barbe');c=mix_(t,c,(.30,.27,.27),math_(t,'MULTIPLY',b,.30*barbe));c=mix_(t,c,(.035,.025,.022),math_(t,'MULTIPLY',math_(t,'MULTIPLY',b,pt),.80*barbe))
    c=mix_(t,c,crane,math_(t,'MULTIPLY',A('crane'),.85))
    l=A('levre');c=mix_(t,c,levre,math_(t,'MULTIPLY',l,.82));t.links.new(c,p.inputs['Base Color'])
    p.inputs['Subsurface Weight'].default_value=.75;p.inputs['Subsurface Radius'].default_value=(1.,.32,.16);p.inputs['Subsurface Scale'].default_value=.0042
    r=math_(t,'ADD',math_(t,'MULTIPLY',no(260,3),.22),.34-.13*mouille);r=math_(t,'SUBTRACT',r,math_(t,'MULTIPLY',A('gras'),.10));r=math_(t,'SUBTRACT',r,math_(t,'MULTIPLY',l,.10));t.links.new(r,p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.45
    v1=N(t,'TexVoronoi');v1.inputs['Scale'].default_value=620;t.links.new(co,v1.inputs['Vector']);h=math_(t,'ADD',math_(t,'MULTIPLY',v1.outputs['Distance'],.55),math_(t,'MULTIPLY',no(900,2),.35));h=math_(t,'ADD',h,math_(t,'MULTIPLY',no(120,5,.65),.8));bu=N(t,'Bump');bu.inputs['Strength'].default_value=.30;bu.inputs['Distance'].default_value=.0011;t.links.new(h,bu.inputs['Height']);t.links.new(bu.outputs[0],p.inputs['Normal']);return m
def poil(nom,col,rough=.32,r2=.12):
    m,t=noeuds(nom);p=N(t,'BsdfPrincipled');hi=N(t,'HairInfo');c=mix_(t,tuple(a*.55 for a in col),tuple(min(1,a*1.7) for a in col),hi.outputs['Random']);t.links.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.5;t.links.new(p.outputs[0],t.nodes[0].inputs[0]);return m
def courbes(nom,P,R,mat):   # P (n,k,3) Blender, R rayon racine (n)
    n,k=P.shape[:2];h=bpy.data.hair_curves.new(nom);h.add_curves([k]*n);h.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel());r=(R[:,None]*np.clip(1.12-np.linspace(0,1,k)**2.2,.10,1)).astype(np.float32);a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',r.ravel());h.materials.append(mat);o=bpy.data.objects.new(nom,h);bpy.context.scene.collection.objects.link(o);return o

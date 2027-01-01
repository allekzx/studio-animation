from habits import *
def COL(H,z0):
    # le haut du vêtement tient : épingles au-dessus de la base du cou, plus souples sur les épaules
    e=B3(H.v[SK['joints']['eye.L____head']]).mean(0);n=B3(H.v[SK['joints'][SK['bones']['neck01']['head']]]).mean(0)
    def f(co,me):
        d=np.linalg.norm(co[:,:2]-n[:2],axis=1);return np.where((co[:,2]>n[2]-.035)&(d<.105),1.,np.where((co[:,2]>n[2]-.06)&(d<.13),.5,0.))
    return f
def HUGO(expr,R,bras=(),cible=None,mouille=.8,yeux_=(.10,.055,.03),simul=22,cheveux=26000,corps_plein=True):
    H=Humain('male',{'head/head-oval':.45,'nose/nose-scale-horiz-decr':.25,'nose/nose-hump-incr':.2,'chin/chin-width-incr':.35,'chin/chin-prominent-incr':.2,'cheek/*cheek-bones-incr':.25,'cheek/*cheek-volume-decr':.25,'eyes/*eye-scale-incr':.30,'eyes/*eye-bag-incr':.45,'eyebrows/eyebrows-trans-down':.2},age=.20)
    H.expr(expr);
    for b in bras:H.bras(R,*b)
    H.pose(R);mp=peau('peauH',(.56,.34,.25),(.42,.16,.14),1.,.5*mouille);c=corps(H,mp,True);T=surface(H);yeux(H,yeux_,cible);mc=poil('chH',(.020,.012,.008),.32-.12*mouille);cils(H,mc);sourcils(H,T,mc);coiffure_courte(H,T,mc,cheveux,mouille)
    tb=poids(TORSE+BRAS);co=poids(['neck01','neck02','neck03']);v=H.v0;m=tissu('veste',(.022,.030,.045),.62,1400,.35,.0005,.25)
    ex=v[SK['joints']['eye.L____head']].mean(0);haut=ex[1]-1.42;ep=.010+.007*np.clip((v[:,1]-haut+.55)/.45,0,1)
    g=lambda f:all(tb[i]+co[i]>.5 and v[i][1]<haut+.16*max(0,-(v[i][2]-.2)) for i in f) and min(tb[i]+co[i] for i in f)>.5
    o=habit(H,'veste',g,ep,m,.07,simul,c,.005,1,10.,COL(H,-.155));o['H']=1
    return H,c,o
def CLAIRE(expr,R,bras=(),cible=None,yeux_=(.16,.13,.07),simul=22,cheveux=30000):
    H=Humain('female',{'head/head-oval':.6,'nose/nose-scale-horiz-decr':.45,'nose/nose-point-up':.2,'nose/nose-scale-depth-decr':.2,'chin/chin-width-decr':.15,'cheek/*cheek-bones-incr':.2,'eyes/*eye-scale-incr':.35,'mouth/mouth-upperlip-volume-incr':.35,'mouth/mouth-lowerlip-volume-incr':.3,'eyes/*eye-bag-incr':.15},age=.12)
    H.expr(expr)
    for b in bras:H.bras(R,*b)
    H.pose(R);mp=peau('peauC',(.64,.42,.33),(.50,.17,.16),0.,.15,(.10,.055,.03));c=corps(H,mp,False);T=surface(H);yeux(H,yeux_,cible);mc=poil('chC',(.085,.042,.020),.34);ms=poil('suC',(.045,.024,.014));cils(H,ms,1.3);sourcils(H,T,ms,380,.75)
    tb=poids(TORSE+BRAS);co=poids(['neck01','neck02','neck03']);v=H.v0;ex=v[SK['joints']['eye.L____head']].mean(0)
    haut=ex[1]-1.95;ep=np.full(len(v),.011)
    g=lambda f:all(tb[i]+co[i]>.5 and v[i][1]<haut-.42*np.clip(v[i][2]+.1,-.4,1.) for i in f)
    o=habit(H,'pull',g,ep,tissu('pull',(.60,.33,.05),.9,900,.6,.0016,.5,.12,150),.09,simul,c,.005,1,6.,COL(H,-.2))
    dg=bpy.context.evaluated_depsgraph_get();T2=BVHTree.FromObject(o,dg);cheveux_longs(H,T,mc,cheveux,T2=T2);return H,c,o

def PANTALON(H,c,col=(.03,.035,.05)):
    j=poids([b for b in SK['bones'] if b.startswith(('upperleg','lowerleg','pelvis','root','spine05'))]);return habit(H,'pantalon',lambda f:all(j[i]>.5 for i in f),.012,tissu('pant',col,.8),.05,0,None,.003,1)

# Casting « film d'animation » : trois personnages, quatre langages de formes. ST=A..D QUI=JEANNE|EMILE|GASTON MESH=mesh_x python3 casting.py
from sculpt import *
import sculpt
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes
FAM=ST=os.environ['ST'];ST={'E':'D','F':'B','G':'A','H':'C','I':'B','K':'C'}.get(FAM,FAM);QUI=os.environ['QUI'];BASE={'MAMAN':'JEANNE','DAME':'JEANNE','JEUNE':'EMILE','HUGO':'EMILE','CLAIRE':'JEANNE','NORBERT':'EMILE','ODETTE':'JEANNE'}.get(QUI,QUI);J=BASE=='JEANNE';EM=BASE=='EMILE';GA=BASE=='GASTON';CAP=QUI=='JEANNE';EMC=QUI in('EMILE','NORBERT')
# roles secondaires : memes bases, autres couleurs
OV={'NORBERT':dict(sk='#f0b394',h=('#3b2c28','#5a4640'),bc='#2c1f1c',col=('#5f7188','#4a5a70','#c8382c'),co='#f7f3e6',jb='#39425a',bo='#2a1c18'),'ODETTE':dict(sk='#f4c3a2',h=('#dcd8e4','#fbf8ff'),bc='#b9b2c4',col=('#f0a92c','#d98a1c','#2f9c95'),co='#2f9c95',ou='#fff0cf',jb='#b5544a',bo='#8a3a3a'),'MAMAN':dict(sk='#f4c4a4',h=('#a85a34','#c98a5e'),bc='#8a4a2c',col=('#7a4a86','#5f3870','#c83a2a'),co='#f6ead2',ou='#e8c37a',jb='#6b4a52',bo='#5a3a4a'),'DAME':dict(sk='#f0c0a0',h=('#cfd0da','#f4f4fa'),bc='#c9c9d4',col=('#c8607a','#a84a64','#c83a2a'),co='#fbf0dc',ou='#fbe0c0',jb='#7a5a6a',bo='#8a4a5a'),'JEUNE':dict(sk='#b87a52',h=('#2a1c1c','#4a3230'),bc='#241818',col=('#3f8f8a','#2f6f6c','#f0c050'),co='#f0c050',jb='#3a4468',bo='#d2583c'),'HUGO':dict(sk='#eab894',h=('#3a2620','#5f4034'),bc='#2c1b16',col=('#3c5a78','#2c4560','#e0913a'),co='#e0913a',jb='#2b3040',bo='#3a2a26'),'CLAIRE':dict(sk='#f2c3a2',h=('#5b2f22','#8a5036'),bc='#4a241a',col=('#d8a23c','#b9822a','#7a2f3a'),co='#f3e6cf',ou='#f3e6cf',jb='#4a4f78',bo='#7a3a34')}.get(QUI,{})
def blend(c,w,k):w=np.clip(w,0,1)[:,None];return c*(1-w)+k*w
def zsurf(f,x,y,z0=.45):
    x=np.atleast_1d(np.asarray(x,float));y=np.broadcast_to(np.asarray(y,float),x.shape);z=np.full(x.shape,z0)
    for _ in range(110):z=z-np.clip(f([x,y,z]),-.02,.02)*.8
    return z
def nap(f,p,e=.004):
    q=f(p.T);g=np.stack([f((p+np.eye(3)[j]*e).T)-q for j in range(3)],1);return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
# ---------- fiches : cr crane, ja machoire, ck joue, ch menton, E ecart/hauteur des yeux, R oeil, no nez (y, rayon, saillie, ailes, arete, chute), my bouche
PE='#f3c3a3'
# pf : profil de tete (y, demi-largeur, demi-profondeur) ; ex : exposant (2 rond, 5 carre) ; plat : yeux et bouche dessines ; lin : angles vifs
F={
# E. dessin anime tele : haricots, membres en spaghetti, yeux en points
'EJEANNE':dict(cr=(0,.29,0,.245,.21,.22),pf=[(.02,.05,.05),(.05,.145,.13),(.13,.228,.20),(.25,.25,.222),(.37,.225,.205),(.46,.14,.13),(.50,.04,.04)],plat='point',ew=(.030,.044),E=(.098,.232),R=.044,no=(.178,.017,.010,.004,.010,0),my=.128,mw=.062,ear=(.205,.21,.010),neck=.035,hs=1.06,ny=.60,hair='couettes',cap=.335,niv=1),
'EMAMAN':dict(cr=(0,.30,0,.225,.195,.205),pf=[(.02,.05,.05),(.05,.135,.125),(.13,.212,.19),(.25,.232,.21),(.33,.222,.202)],dome=.150,plat='point',ew=(.027,.038),E=(.090,.240),R=.044,no=(.185,.018,.012,.004,.010,0),my=.128,mw=.055,ear=(.190,.20,.010),neck=.035,hs=1.04,ny=.80,hair='chignon',cap=9,niv=1),
'EDAME':dict(cr=(0,.27,0,.225,.18,.205),pf=[(.0,.07,.07),(.03,.165,.15),(.11,.235,.205),(.21,.240,.212),(.29,.225,.20)],dome=.150,plat='point',ew=(.019,.026),E=(.072,.232),R=.046,no=(.176,.030,.022,.004,.012,0),my=.100,mw=.052,ear=(.235,.19,.036),neck=.05,hs=1.0,ny=.66,hair='nuage',cap=9,niv=1),
'EJEUNE':dict(cr=(0,.33,0,.165,.17,.16),pf=[(.0,.04,.04),(.03,.105,.10),(.11,.152,.142),(.22,.168,.155),(.36,.166,.154)],dome=.135,plat='point',ew=(.022,.032),E=(.066,.275),R=.044,no=(.205,.026,.028,.004,.014,.004),my=.120,mw=.052,ear=(.166,.235,.042),neck=.036,hs=1.0,ny=.86,hair='pics',niv=1),
'EEMILE':dict(cr=(0,.40,0,.150,.16,.145),pf=[(.0,.05,.05),(.03,.125,.115),(.12,.152,.14),(.30,.150,.14),(.46,.150,.14)],dome=.125,plat='point',ew=(.018,.028),E=(.062,.345),R=.046,no=(.262,.034,.055,.004,.018,.022),my=.125,mw=.050,ear=(.150,.30,.038),neck=.035,hs=1.0,ny=.93,hair='houppe',niv=1),
'EGASTON':dict(cr=(0,.27,0,.235,.19,.21),pf=[(-.02,.10,.09),(.02,.22,.19),(.10,.278,.235),(.20,.268,.232),(.31,.215,.192)],dome=.155,plat='point',ew=(.017,.026),E=(.068,.285),R=.040,no=(.205,.060,.048,.004,.02,.0),my=.080,mw=.07,ear=(.255,.21,.038),neck=.12,hs=1.0,ny=.60,hair='nu',niv=1),
# F. cartoon des annees 50 : triangle, rectangle, cercle ; aretes vives
'FJEANNE':dict(cr=(0,.35,0,.235,.13,.17),pf=[(.02,.022,.03),(.36,.262,.165),(.46,.215,.14),(.50,.06,.05)],ex=2.6,lin=1,plat='cinq',ew=(.042,.040),E=(.080,.262),R=.040,no=(.200,.012,.052,.003,.010,-.028),my=.128,mw=.048,ear=(.205,.27,.030),neck=.022,hs=.98,ny=1.02,hair='triangle',cap=.365,niv=1),
'FEMILE':dict(cr=(0,.42,0,.120,.18,.12),pf=[(.0,.10,.09),(.015,.122,.115),(.58,.128,.12),(.60,.10,.10)],ex=5.,lin=1,plat='cinq',ew=(.034,.030),E=(.056,.405),R=.040,no=(.255,.016,.115,.003,.014,.035),my=.125,mw=.040,ear=(.122,.36,.040),neck=.026,hs=1.0,ny=1.22,hair='brosse50',niv=1),
'FGASTON':dict(cr=(0,.26,0,.17,.17,.17),pf=[(-.03,.24,.18),(-.01,.275,.205),(.05,.272,.205),(.38,.115,.11),(.42,.03,.03)],ex=2.4,lin=1,plat='cinq',ew=(.032,.028),E=(.052,.255),R=.036,no=(.165,.048,.052,.003,.02,.0),my=.050,mw=.06,ear=(.195,.20,.036),neck=.14,hs=1.02,ny=.76,hair='rien',niv=1),
# G. bande dessinee gros nez : nez enormes, yeux ovales colles, grandes chaussures
'GJEANNE':dict(cr=(0,.31,-.005,.205,.19,.20),ja=(0,.17,.03,.172,.13,.155),ck=(.10,.155,.085,.07,.055,.06),ch=(.06,.04,.026),plat='bd',ew=(.038,.052),E=(.038,.262),R=.050,no=(.172,.038,.040,.004,.016,-.004),my=.088,mw=.062,ear=(.200,.215,.042),neck=.036,hs=.98,ny=.82,hair='couettes',cap=.352,niv=2),
'GEMILE':dict(cr=(0,.40,-.005,.150,.17,.155),ja=(0,.17,.025,.125,.165,.135),ck=(.075,.18,.08,.05,.06,.05),ch=(.03,.045,.032),plat='bd',ew=(.032,.050),E=(.032,.365),R=.044,no=(.255,.052,.085,.004,.020,.030),my=.115,mw=.05,ear=(.150,.27,.060),neck=.036,hs=.98,ny=1.10,hair='houppe',niv=2),
'GGASTON':dict(cr=(0,.30,-.005,.185,.165,.18),ja=(0,.15,.03,.235,.15,.18),ck=(.135,.145,.08,.09,.07,.075),ch=(.03,.08,.030),plat='bd',ew=(.031,.046),E=(.031,.305),R=.040,no=(.195,.082,.055,.004,.024,.0),my=.070,mw=.065,ear=(.205,.225,.055),neck=.10,hs=1.0,ny=.74,hair='couronne',niv=2),
# H. anime : grands yeux, menton pointu, nez minuscule, meches en pointe
'HJEANNE':dict(cr=(0,.335,-.012,.202,.195,.205),pf=[(.030,.020,.045),(.050,.052,.085),(.095,.108,.135),(.165,.163,.178),(.25,.192,.198),(.34,.202,.203),(.44,.170,.172),(.525,.05,.05)],plat='anime',ew=(.058,.068),E=(.092,.222),R=.066,no=(.150,.007,.013,.002,.006,-.004),my=.098,mw=.036,ear=(.182,.215,.034),neck=.034,hs=.90,ny=1.08,hair='anime',cap=.335,niv=2),
'HEMILE':dict(cr=(0,.345,-.012,.168,.18,.185),pf=[(.010,.028,.05),(.035,.060,.085),(.10,.105,.125),(.19,.142,.155),(.29,.162,.172),(.40,.158,.165),(.50,.09,.09),(.53,.03,.03)],plat='anime',ew=(.042,.030),E=(.070,.262),R=.040,no=(.182,.010,.030,.003,.009,.004),my=.105,mw=.036,ear=(.155,.235,.042),neck=.040,hs=.90,ny=1.34,hair='arriere',niv=2),
'HGASTON':dict(cr=(0,.33,-.012,.188,.175,.19),pf=[(-.005,.065,.07),(.025,.120,.115),(.10,.172,.155),(.20,.190,.178),(.30,.190,.188),(.41,.170,.17),(.49,.05,.05)],plat='anime',ew=(.036,.030),E=(.070,.262),R=.036,no=(.180,.020,.028,.006,.013,.002),my=.098,mw=.048,ear=(.186,.225,.042),neck=.080,hs=.94,ny=1.12,hair='pics',niv=2),
# I. conte gothique : cous d'oiseau, yeux immenses et cernes, silhouettes tordues
'IJEANNE':dict(cr=(0,.36,-.012,.212,.20,.205),pf=[(.035,.018,.035),(.060,.044,.07),(.12,.078,.105),(.20,.150,.150),(.30,.205,.188),(.40,.212,.198),(.50,.150,.145),(.56,.04,.04)],E=(.080,.288),R=.066,pupille=1,no=(.178,.008,.020,.002,.007,-.004),my=.105,mw=.030,ear=(.165,.24,.034),neck=.017,hs=.92,ny=1.06,hair='rideau',cap=.405,niv=3),
'IEMILE':dict(cr=(0,.47,-.012,.150,.175,.165),pf=[(.0,.030,.045),(.03,.050,.065),(.12,.056,.085),(.24,.078,.108),(.34,.130,.138),(.44,.152,.160),(.56,.128,.135),(.64,.04,.04)],E=(.066,.415),R=.060,pupille=1,no=(.262,.016,.072,.007,.012,.050),my=.100,mw=.034,ear=(.120,.36,.050),neck=.019,hs=.92,ny=1.56,hair='houppe',niv=3),
'IGASTON':dict(cr=(0,.30,-.012,.150,.15,.155),pf=[(-.01,.13,.11),(.02,.185,.155),(.09,.205,.175),(.17,.180,.165),(.28,.152,.155),(.38,.125,.125),(.44,.04,.04)],E=(.064,.268),R=.052,pupille=1,no=(.172,.030,.040,.010,.016,.016),my=.062,mw=.06,ear=(.180,.215,.040),neck=.07,hs=.86,ny=.98,hair='couronne',niv=3),
# K. comics : visages tailles, epaules et jambes de heros
'KJEANNE':dict(cr=(0,.335,-.012,.180,.18,.19),pf=[(.022,.030,.05),(.040,.062,.085),(.100,.105,.125),(.175,.158,.155),(.24,.166,.176),(.34,.180,.190),(.44,.150,.155),(.52,.04,.04)],ex=2.35,E=(.071,.250),R=.050,no=(.175,.011,.030,.006,.011,-.002),my=.108,mw=.044,ear=(.164,.225,.034),neck=.036,hs=.76,ny=1.40,hair='vent',cap=.345,niv=3),
'KEMILE':dict(cr=(0,.35,-.012,.155,.185,.18),pf=[(.0,.045,.055),(.025,.082,.085),(.09,.098,.115),(.19,.138,.140),(.25,.140,.155),(.36,.155,.170),(.46,.125,.13),(.535,.04,.04)],ex=2.7,E=(.062,.275),R=.038,no=(.178,.017,.062,.008,.016,.014),my=.100,mw=.044,ear=(.145,.24,.042),neck=.044,hs=.76,ny=1.56,hair='arriere',niv=3),
'KGASTON':dict(cr=(0,.32,-.012,.165,.165,.18),pf=[(-.01,.10,.095),(.015,.150,.130),(.10,.182,.155),(.19,.178,.165),(.30,.166,.178),(.40,.140,.145),(.485,.04,.04)],ex=3.0,E=(.064,.255),R=.036,no=(.170,.030,.042,.013,.022,.004),my=.082,mw=.054,ear=(.176,.215,.040),neck=.105,hs=.80,ny=1.36,hair='ras',niv=3),
# A. tout en rondeurs
'AJEANNE':dict(cr=(0,.31,-.01,.232,.215,.215),ja=(0,.185,.03,.20,.135,.165),ck=(.115,.165,.095,.088,.07,.075),ch=(.07,.045,.028),E=(.092,.238),R=.072,no=(.182,.021,.012,.010,.012,0),my=.112,mw=.042,ear=(.235,.21,.036),neck=.05,hs=1.0,ny=.60,hair='couettes'),
'AEMILE':dict(cr=(0,.345,-.01,.20,.215,.205),ja=(0,.175,.03,.168,.15,.155),ck=(.095,.17,.085,.07,.065,.07),ch=(.045,.055,.032),E=(.078,.268),R=.058,no=(.19,.040,.030,.018,.017,.0),my=.098,mw=.045,ear=(.205,.235,.048),neck=.045,hs=.98,ny=.80,hair='toupet'),
'AGASTON':dict(cr=(0,.30,-.01,.225,.20,.21),ja=(0,.17,.035,.262,.152,.19),ck=(.145,.16,.085,.10,.08,.085),ch=(.045,.07,.032),E=(.088,.258),R=.054,no=(.188,.050,.032,.026,.02,.0),my=.088,mw=.05,ear=(.225,.225,.045),neck=.08,hs=1.0,ny=.60,hair='couronne'),
# B. silhouettes tranchees
'BJEANNE':dict(cr=(0,.335,-.01,.20,.195,.20),ja=(0,.20,.025,.150,.135,.145),ck=(.088,.195,.085,.062,.055,.06),ch=(.062,.024,.026),E=(.076,.262),R=.060,no=(.205,.016,.040,.008,.012,-.022),my=.128,mw=.046,ear=(.19,.235,.034),neck=.034,hs=.92,ny=.98,hair='triangle'),
'BEMILE':dict(cr=(0,.44,-.015,.142,.185,.17),ja=(0,.21,.02,.108,.20,.13),ck=(.07,.235,.075,.045,.06,.05),ch=(.02,.045,.034),E=(.057,.372),R=.043,no=(.255,.030,.062,.015,.017,.035),my=.125,mw=.038,ear=(.135,.32,.055),neck=.038,hs=.92,ny=1.33,hair='houppe'),
'BGASTON':dict(cr=(0,.335,-.015,.155,.155,.165),ja=(0,.155,.03,.262,.145,.195),ck=(.145,.165,.09,.095,.075,.08),ch=(.035,.09,.034),E=(.062,.30),R=.041,no=(.215,.057,.040,.026,.02,.012),my=.085,mw=.058,ear=(.175,.275,.040),neck=.10,hs=1.0,ny=.80,hair='bouclettes'),
# C. elances, traits fins
'CJEANNE':dict(cr=(0,.335,-.015,.186,.19,.195),ja=(0,.195,.02,.132,.135,.138),ck=(.088,.205,.082,.052,.045,.055),ch=(.062,.03,.026),E=(.076,.258),R=.063,no=(.19,.0125,.022,.0075,.0095,-.006),my=.122,mw=.043,ear=(.172,.225,.034),neck=.038,hs=.82,ny=1.27,hair='tresse'),
'CEMILE':dict(cr=(0,.35,-.015,.172,.19,.19),ja=(0,.18,.02,.142,.155,.145),ck=(.095,.205,.08,.05,.05,.055),ch=(.03,.058,.036),jaw=1,E=(.066,.283),R=.043,no=(.192,.019,.040,.012,.014,.012),my=.108,mw=.045,ear=(.17,.235,.044),neck=.05,hs=.80,ny=1.40,hair='arriere'),
'CGASTON':dict(cr=(0,.33,-.015,.183,.18,.192),ja=(0,.17,.025,.185,.15,.158),ck=(.112,.185,.085,.066,.055,.062),ch=(.03,.065,.036),jaw=1,E=(.070,.268),R=.044,no=(.185,.030,.034,.018,.018,.004),my=.100,mw=.05,ear=(.188,.225,.044),neck=.078,hs=.86,ny=1.20,hair='barbe'),
# D. petites figurines : tete et corps d'un bloc, yeux rapproches
'DJEANNE':dict(cr=(0,.275,-.005,.245,.175,.205),ja=(0,.18,.02,.225,.13,.18),ck=(.13,.165,.085,.085,.06,.07),ch=(.062,.07,.026),E=(.062,.262),R=.0585,no=(.198,.026,.022,.004,.012,.0),my=.118,mw=.058,ear=(.235,.20,.034),neck=.10,hs=1.12,ny=.46,hair='casque'),
'DEMILE':dict(cr=(0,.335,-.005,.182,.20,.18),ja=(0,.17,.02,.172,.16,.16),ck=(.09,.17,.08,.07,.06,.06),ch=(.04,.07,.03),E=(.051,.312),R=.0485,no=(.222,.036,.052,.004,.016,.012),my=.112,mw=.055,ear=(.18,.24,.040),neck=.09,hs=1.06,ny=.62,hair='brosse'),
'DGASTON':dict(cr=(0,.27,-.005,.26,.165,.205),ja=(0,.16,.025,.285,.135,.20),ck=(.15,.155,.08,.09,.065,.075),ch=(.04,.09,.03),E=(.055,.258),R=.052,no=(.188,.052,.036,.004,.02,.0),my=.084,mw=.07,ear=(.255,.20,.040),neck=.14,hs=1.12,ny=.46,hair='nu'),
}
_F=F;F=dict(_F.get(FAM+QUI) or _F[{'NORBERT':FAM+'EMILE','ODETTE':'EDAME' if FAM=='E' else FAM+'JEANNE','HUGO':'EJEUNE' if FAM=='E' else FAM+'EMILE','CLAIRE':'EMAMAN' if FAM=='E' else FAM+'JEANNE'}[QUI]])
if QUI=='CLAIRE':F['cap']=F.get('cap',.345) if FAM in 'HIKF' else 9
if QUI=='CLAIRE' and FAM=='C':F.pop('cap')
if QUI=='CLAIRE' and FAM=='A':F['hair']='casque'
if QUI=='HUGO':F.update({'E':dict(no=(.200,.022,.024,.004,.014,.004)),'F':dict(ny=1.12),'H':dict(ny=1.22),'I':dict(ny=1.34,no=(.262,.013,.050,.005,.010,.030)),'K':dict(ny=1.48),'C':{},'A':dict(no=(.19,.030,.026,.014,.015,.0))}[FAM]);F['hair']='court'
if QUI=='NORBERT':F['hair']='couronne';F['my']-=.014;F['mw']*=1.18
if QUI=='ODETTE':F['hair']='nuage';F['cap']=9
PLAT=F.get('plat');F.setdefault('ja',(0,.18,.02,F['cr'][3],.13,.15));F.setdefault('ck',(F['cr'][3]*.55,F['no'][0]-.01,.09,.05,.05,.05));F.setdefault('ch',(max(.02,F['my']-.055),.03,.03))
SK={'JEANNE':'#f4c4a4','EMILE':'#efbfa2','GASTON':'#eda985'}[BASE] if FAM!='I' else {'JEANNE':'#dcc9c4','EMILE':'#cfc3bd','GASTON':'#d3b5a6'}[BASE];SK=OV.get('sk',SK);old=not J and QUI!='HUGO';NIV=F.get('niv') or {'D':1,'A':2,'B':3,'C':4}[ST]   # 1 simple ... 4 tres detaille
xE,yE=F['E'];R=F['R'];MY=F['my']
if 'pf' in F:
    pq=np.array(F['pf'],float)
    if 'dome' in F:h_=F['dome'];l_=pq[-1];a_=np.linspace(0,np.pi/2,9)[1:]*.995;pq=np.vstack([pq,np.stack([l_[0]+h_*np.sin(a_),l_[1]*np.cos(a_),l_[2]*np.cos(a_)],1)])
    _fi=(lambda i:(lambda y:np.interp(y,pq[:,0],pq[:,i]))) if F.get('lin') else (lambda i:PchipInterpolator(pq[:,0],pq[:,i]));pfa,pfb=_fi(1),_fi(2);EX=F.get('ex',2.)
def skull(P):
    if 'pf' in F:
        x,y,z=P;yy=np.clip(y,pq[0,0],pq[-1,0]);a,b=pfa(yy),pfb(yy);r_=((np.abs(x)/a)**EX+(np.abs(z)/b)**EX)**(1/EX);d=(r_-1)*np.minimum(a,b)*(.6 if F.get('lin') else .75);return np.maximum(d,np.maximum(pq[0,0]-y,y-pq[-1,0])*.9)-(.008 if F.get('lin') else .004)
    Q=sx(P);c=F['cr'];d=ell(P,c[:3],c[3:]);c=F['ja'];d=su(d,ell(P,c[:3],c[3:]),.12);c=F['ck'];d=su(d,ell(Q,c[:3],c[3:]),.075)
    if F.get('jaw'):j=F['ja'];d=su(d,poly(Q,[(.03,F['ch'][0]+.012,.115),(j[3]*.72,F['ch'][0]+.035,.055),(j[3]*.93,.17,-.02)],[.03,.03,.03],.03),.05)
    return d
zc=float(zsurf(skull,0.,F['ch'][0]+.02)[0]);yn,rn,pn,wn,bn,dn=F['no'];zn=float(zsurf(skull,0.,yn)[0]);zE=float(zsurf(skull,xE,yE)[0])-R+(.022 if ST!='C' else .015)
z_br=float(zsurf(skull,0.,yE)[0])
def head(P):
    Q=sx(P);x,y,z=P;d=skull(P);cy,cw,ch=F['ch'];d=d if 'pf' in F else su(d,ell(P,(0,cy,zc-ch*.72),(cw,ch,ch)),.055)
    d=su(d,cap(P,(0,-.2,-.03),(0,.10,-.02),F['neck']),.05)
    a=yE+R
    if not PLAT:d=su(d,cap(Q,(xE*.42,a+.004,z_br-.016),(xE+R*.62,a+.002,zE+R*.62),.007,.006),.05)          # arcade
    if not PLAT:d=ss(d,ell(Q,(xE,yE-.002,zE+R*1.42),(R*1.05,R*.88,R*.62)),.04);d=su(d,L(Q[0]-xE,Q[1]-yE,Q[2]-zE)-(R+.0045),.018)     # orbite puis globe
    # nez : arete, bout, ailes, narines
    tip=(0,yn-dn,zn+pn-.2*rn);n=su(cap(P,(0,yn+rn*.9+.012,float(zsurf(skull,0.,yn+rn*.9+.012)[0])-.006) if PLAT and F['no'][2]<.05 else (0,yE-.004,z_br-.006),tip,bn*.72,rn*.80),ell(P,tip,(rn*1.04,rn*.92,rn)),.02)
    if pn>.05 and ST=='B':n=su(n,ell(P,(0,(yE+yn)/2+.012,(z_br+tip[2])/2+.012),(bn*.8,.03,.018)),.02)
    if wn>.005:n=su(n,ell(Q,(rn*.62+wn*.55,yn-dn-rn*.22,zn+pn*.45),(wn,wn*.85,wn*1.15)),.012)
    d=su(d,n,.02 if ST!='D' else .009);d=ss(d,ell(Q,(rn*.42,tip[1]-rn*.93,tip[2]-rn*.12),(rn*.23,rn*.17,rn*.26)),.004) if ST!='D' else d
    # bouche : volume des levres, sillons
    if PLAT:pass
    zm=F.setdefault('zm',float(zsurf(skull,0.,MY)[0]));d=d if PLAT else ss(su(d,ell(P,(0,MY,zm-.012),(F['mw']*.95,.021,.018)),.03),ell(P,(0,MY-.031,zm+.012),(F['mw']*.5,.007,.012)),.018)
    if old and NIV>1 and not PLAT:
        w=np.exp(-((x/.085)**2))*(z>0)*SMO(y,yE+R+.018,yE+R+.035)*(1-SMO(y,yE+R+.10,yE+R+.13));d=d+{2:.0011,3:.0018,4:.0021}[NIV]*w*np.sin((y+.35*x*x)*2*np.pi/.024)
        d=ss(d,poly(Q,[(rn+wn*1.1+.008,yn-dn+.004,zn+.012),(F['mw']+.016,MY+.024,zm-.002),(F['mw']+.026,MY-.008,zm-.02)],[.0042,.005,.002]),.02)
        d=su(d,cap(Q,(xE-R*.55,yE-R*.98,zE+R*.42),(xE+R*.6,yE-R*.9,zE+R*.36),.006),.012)
    if CAP and 'pf' in F:d=np.maximum(d,y-(F['cap']+.045))
    # oreilles
    ex,ey,er=F['ear'];sxz=ell(Q,(ex-.004,ey,-.015),(er*.42,er,er*.72),ry=-.45);sxz=su(sxz,ell(Q,(ex-.008,ey-er*.72,-.004),(er*.3,er*.34,er*.32)),.015);sxz=ss(sxz,ell(Q,(ex+er*.42,ey+er*.08,.006),(er*.3,er*.62,er*.40),ry=-.45),.012);sxz=su(sxz,ell(Q,(ex+er*.02,ey-er*.12,.012),(er*.16,er*.24,er*.2)),.01);d=su(d,sxz,.016)
    return d
sk=lin(SK);rose=lin('#e8644f');zn1=zn+pn
fk=[(rng.normal(xE,.032)*rng.choice([-1,1]),rng.normal(yn+.004,.012),rng.uniform(.0014,.0028)*(1.7 if FAM=='E' else 1)) for _ in range(16 if FAM=='E' else {1:0,2:12,3:30,4:64}[NIV])]+[(rng.normal(0,.016),rng.normal(yn+.022,.008),rng.uniform(.0013,.0022)) for _ in range({1:0,2:3,3:6,4:14}[NIV])] if J else []
def hc(v,n):
    x,y,z=v.T;ax=abs(x);c=np.tile(sk,(len(v),1));G=lambda cx,cy,r,q=1:np.exp(-((ax-cx)**2+((y-cy)*q)**2)/r**2)*(z>0)
    q={'JEANNE':1.15,'EMILE':.9,'GASTON':1.45}[BASE];c=blend(c,.42*q*G(F['ck'][0]*1.0,yn-.012,.05,1.2),rose);c=blend(c,.36*q*np.exp(-(x**2+(y-yn+dn)**2)/(rn*1.6+.004)**2)*SMO(z,zn-.005,zn+.02),rose);c=blend(c,.42*np.exp(-(((ax-F['ear'][0]-.012)/.02)**2+((y-F['ear'][1])/(F['ear'][2]*1.0))**2+((z+.01)/.035)**2)),rose)
    c=blend(c,(0*x if PLAT else .75*np.exp(-((L(ax-xE,(y-yE)*.95)/(R*1.15))**4))*(z>.03) if FAM=='I' else .16*np.exp(-((L(ax-xE,y-yE)-R)/.014)**2)*(z>.05)),lin('#5a4458' if FAM=='I' else '#b8705f'));c=blend(c,.14*np.exp(-((ax-F['mw'])**2+(y-MY+.02)**2)/.03**2)*(z>0),lin('#d08a70'))
    if FAM=='E' and QUI in('JEANNE','MAMAN'):c=blend(c,((z<.055)&(y>(.13 if QUI=='JEANNE' else yE-.03))|(QUI=='MAMAN')&((y>yE+.135)|(z<.13)&(y>yE+.045)))*1.,lin('#a85a34' if QUI=='MAMAN' else '#d9632c'))
    for a,b,r in fk:c=blend(c,.42*(1-SMO(L(x-a,y-b),r*.4,r))*(z>.05),lin('#b96a42'))
    return c
hb=1.05*max(F['cr'][3],F['ja'][3])+.10
hv,hn=build('n_head',head,(-hb,-.2,-.27),(hb,F['cr'][1]+F['cr'][4]+.05,.40),.0042,hc,uv=lambda v:np.stack([v[:,0]*8+v[:,2]*3,v[:,1]*8],1),ao=(.012,.03,.06,.1),aos=.6)
heightmap(head,'n_face',np.linspace(-.2,.2,121),np.linspace(-.1,.45,137),0,.45)
# ---------- cheveux : meches sculptees, creusees de sillons, puis fibres couchees le long des meches
cx,cy,cz,rx,ry,rz=F['cr'];top=cy+ry
def hp(a,y,o=0.):
    if 'pf' in F:A_,B_=float(pfa(y)),float(pfb(y));z0=0
    else:w=np.sqrt(max(.03,1-max(0,(y-cy)/ry)**2));A_,B_=rx*w,rz*w;z0=cz
    return (np.sin(a)*(A_+o),y,np.cos(a)*(B_+o)+z0)
TOPY=(pq[-1,0] if 'pf' in F else cy+ry)
class Meches:
    def __init__(s,sil=9,g=.0035):s.L=[];s.E=[];s.sil=sil;s.g=g
    def m(s,pts,r,sym=0):
        pts=np.array(pts,float);t=np.linspace(0,1,len(pts));n=max(5,len(pts)*2+2);T_=np.linspace(0,1,n);q=PchipInterpolator(t,pts)(T_);rr=PchipInterpolator(np.linspace(0,1,len(r)),r)(T_);s.L.append((q,rr))
        if sym:s.L.append((q*[-1,1,1],rr))
    def e(s,c,r,**k):s.E.append((c,r,k))
    def coupe(s,f):s.c=f
    c=None
    def __call__(s,P):
        d=None
        for c,r,k in s.E:
            q=ell(P,c,r,**k);d=q if d is None else su(d,q,.03)
        for q,r in s.L:
            lo=q.min(0)-r.max()-.03;hi=q.max(0)+r.max()+.03;p_=[np.asarray(a) for a in P];sh=np.broadcast(*p_).shape;p_=[np.broadcast_to(a,sh) for a in p_];k_=(p_[0]>lo[0])&(p_[0]<hi[0])&(p_[1]>lo[1])&(p_[1]<hi[1])&(p_[2]>lo[2])&(p_[2]<hi[2]);e=np.full(sh,.06)
            if k_.any():e[k_]=poly([a[k_] for a in p_],q,r,.012)
            d=e if d is None else su(d,e,.012)
        th=np.arctan2(P[0]-cx,P[2]-cz);d=d+s.g*np.sin(th*s.sil*3+6*P[1]/.1*.35)*.55
        return s.c(P,d) if s.c else d
    def flux(s,p):
        if not s.L:return np.tile([.15,.25,-1.],(len(p),1))
        A=np.concatenate([q[:-1] for q,_ in s.L]);B=np.concatenate([q[1:] for q,_ in s.L]);C=(A+B)/2;D=B-A;D/=np.linalg.norm(D,axis=1,keepdims=True)+1e-9;o=np.zeros_like(p)
        for i in range(0,len(p),4000):
            w=((p[i:i+4000,None]-C[None])**2).sum(2);j=np.argsort(w,1)[:,:3];ww=1/(np.take_along_axis(w,j,1)+1e-5);o[i:i+4000]=(D[j]*ww[...,None]).sum(1)
        return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-9)
def poils(nom,S,lo,hi,h1,h2,n,lg,ep=(.0011,.0018),res=.005,vol='n_hair',mass=1,ex=None):
    c0=lin(h1)
    if FAM=='E' and S.L:
        def ch(v,n_):
            f=S.flux(v);sd=np.cross(f,n_);sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9;A=np.concatenate([(q[:-1]+q[1:])/2 for q,_ in S.L]);w=np.empty(len(v))
            for i in range(0,len(v),4000):j=((v[i:i+4000,None]-A[None])**2).sum(2).argmin(1);w[i:i+4000]=((v[i:i+4000]-A[j])*sd[i:i+4000]).sum(1)
            q=np.sin(w*2*np.pi/.0165+.9*noise(v.T,1.1));k=(1-.42*SMO(q,.62,.90)+.30*SMO(-q,.80,.95));return np.tile(c0*1.22,(len(v),1))*k[:,None]
        build(vol,S,lo,hi,.0036,ch,ao=(.012,.03,.06),aos=.9);return
    build(vol,S,lo,hi,res,lambda v,n_:np.tile(c0*(1.22 if NIV==1 or FAM in 'EFGHIK' else .8 if NIV==2 else .62),(len(v),1))*(1+.1*noise(v.T,1.5))[:,None],ao=(.012,.03,.06),aos=.9)
    if NIV==1:return
    n=int(n*{2:.6,3:1.,4:1.75}[NIV]);ep=tuple(np.array(ep)*{2:1.35,3:1.,4:.8}[NIV])
    ax=[np.arange(l,h+.006,.006) for l,h in zip(lo,hi)];v=marching_cubes(S(np.meshgrid(*ax,indexing='ij')),0,spacing=(.006,)*3)[0]+np.array(lo);N=nap(S,v);ok=head(v.T)>.004
    if ex is not None:ok&=ex(v)
    i=rng.choice(np.where(ok)[0],n);r=v[i];p=grow(S,r,N[i],lambda p,n_,s:S.flux(p)+.06*n_+rng.normal(0,.05,p.shape),rng.uniform(*lg,n),k=8,lift=.0015,hug=.8)
    bad=(np.abs(S(p.reshape(-1,3).T)).reshape(p.shape[:2]).max(1)>.025);p[bad]=p[bad][:,:1]+(p[bad]-p[bad][:,:1])*.02
    c=hcol(h1,n,.07)*(1+.12*noise(r.T,2.2))[:,None];w=rng.random(n)<.12;c[w]=hcol(h2,w.sum(),.05);strands(nom,p,rng.uniform(*ep,n),np.clip(c,0,1),sides=3,tip=.12,nb=N[i])
sculpt.RACINE=.55 if J else .8
S=Meches();ex,ey,er=F['ear'];capy=F.get('cap') or yE+R+{'A':.078,'B':.082,'C':.080,'D':.078}[ST]
B0=(-.42,-.35,-.42);B1=(.42,top+.12,.34)
if J:
    H1,H2={'A':('#a84d20','#cf7438'),'B':('#93401a','#b8602c'),'C':('#7f3a1b','#a85f30'),'D':('#b9562a','#cf7438')}[ST]
    S.e((cx,cy-.005,cz-.012),(rx+.016,ry+.012,rz+.016))
    H1,H2=OV.get('h',(H1,H2))
    z=lambda x,y:float(zsurf(skull,abs(x),y)[0])
    fr=lambda y:.9
    if F['hair']=='couettes':
        if FAM=='E':
            for s_ in(-1,1):S.e((s_*(rx-.036),.255,-.015),(.052,.080,.095))
            for k,a in enumerate(np.linspace(1.62,2*np.pi-1.62,13)):s_,c_=np.sin(a),np.cos(a);w_=.02*abs(np.cos((a-np.pi)*1.0));S.m([(s_*rx*.92,top-.10,c_*rz*.92),(s_*(rx+.008),.27,c_*(rz+.010)),(s_*(rx-.004),.16,c_*(rz+.012)),(s_*(rx-.055),.065+w_*.5,c_*(rz-.030))],[.036,.044,.044,.018])
        for a in(.115,.155,.19):S.m([(a*.75,top-.06,z(a*.6,yE+R+.05)-.02),(a+.03,yE+R+.02,z(a,yE+R)-.0),(rx*.93,yE-.01,.075),(rx*.98,yE-.09,.03)],[.02,.028,.026,.012],1)
        for s in(-1,1):
            S.m([(s*.215,.20,-.07),(s*.285,.165,-.05),(s*.325,.085,-.02),(s*.30,.0,.0)],[.022,.062,.066,.012]);S.m([(s*.22,.20,-.09),(s*.29,.15,-.09),(s*.315,.05,-.06),(s*.27,-.02,-.05)],[.02,.05,.055,.01]);S.m([(s*.215,.20,-.05),(s*.27,.13,-.02),(s*.29,.05,.02),(s*.335,-.0,.035)],[.02,.045,.045,.009])
    if not CAP:S.g=.0009
    if F['hair']=='chignon':
        for s_,l_ in((-1,.115),(1,.150)):S.m([(.035,yE+.142,z(.035,yE+.14)-.004),(.035+s_*.055,yE+.128,z(.09,yE+.125)-.002),(.02+s_*.125,yE+.088,z(.14,yE+.085)-.002),(s_*(rx-.012),yE+.02,.095)],[.022,.032,.030,.016])
        for a0_ in(-.150,-.095,-.035,.03,.09,.145):q_=yE+.115-1.5*a0_**2;S.m([(a0_,q_,z(a0_,q_)-.012),(a0_*1.02,(q_+top)/2+.03,z(a0_,q_)*.55+.02),(a0_*.7,top+.02,-.02),(a0_*.3,top+.012,-.10)],[.016,.034,.036,.03])
        for s_ in(-1,1):S.m([(s_*rx*.80,yE+.09,.09),(s_*(rx+.004),yE+.01,.055),(s_*(rx-.002),yE-.05,-.02),(s_*rx*.6,yE+.02,-.14)],[.022,.034,.034,.03]);S.m([(s_*rx*.8,cy+.06,.03),(s_*(rx+.004),cy-.02,-.05),(s_*rx*.7,cy-.06,-.17)],[.03,.04,.04])
        for k in range(3):t_=np.linspace(0,4.6,8)+k*2.1;S.m(np.stack([(.075-.012*k)*np.cos(t_),top+.045+.030*k+0*t_,-.045+(.070-.012*k)*np.sin(t_)],1),[.034,.040,.034])
        S.e((0,top+.06,-.045),(.075,.055,.07))
        for s_ in(-1,1):S.e((s_*(rx-.040),yE+.055,-.015),(.050,.080,.095));S.e((s_*(rx-.075),yE+.10,-.09),(.075,.075,.09));S.e((s_*(rx-.066),yE+.095,.065),(.058,.045,.062))
    if F['hair']=='nuage':
        for a_ in np.linspace(-1.25,1.25,9):x_=np.sin(a_)*(rx-.012);y_=yE+.128-.10*abs(a_/1.25)**2.2;S.e((x_,y_,z(x_,y_)-.012 if abs(x_)<.17 else .07),(.046,.043,.042))
        if QUI=='ODETTE':S.e((0,TOPY-.075,-.02),(rx*1.02,.095,rz*1.04));S.e((0,yE+.16,-.035),(rx+.014,.11,rz+.006))
        r_=np.random.default_rng(4)
        for k in range(46):
            a=r_.uniform(0,2*np.pi);h_=r_.uniform(0,1);yy=yE+.02+(top-yE+.0)*h_;c_=np.cos(a);w=np.sqrt(max(0,1-max(0,(yy-cy)/ry)**2))
            if c_>.25 and yy<yE+.135:continue
            q=r_.uniform(.045,.062);S.e((np.sin(a)*(rx+.006)*w,yy,c_*(rz+.004)*w),(q,q,q))
    if F['hair']=='triangle':
        for k,a in enumerate(np.linspace(.62,3.14,7)):
            sx_,cz_=np.sin(a),np.cos(a)
            for s in((-1,1) if k<6 else(1,)):S.m([(s*sx_*rx*.8,top-.07,cz_*rz*.8-.01),(s*sx_*(rx+.035),yE+.02,cz_*(rz+.02)-.02),(s*sx_*(rx+.115),.11,cz_*(rz+.07)-.04),(s*sx_*(rx+.165)+s*.012*(-1)**k,.0+.012*(k%2),cz_*(rz+.09)-.05)],[.03,.05,.068,.022])
        ff=.055 if FAM=='F' else 0.;yE0=yE;yE=yE+ff
        S.m([(-.05,top-.05,.12),(.05,yE+R+.055,z(.05,yE+R+.04)),(.13,yE+R+.012,z(.12,yE+R)-.0),(.185,yE-.02,.08)],[.02,.028,.026,.008]);S.m([(-.05,top-.05,.12),(-.09,yE+R+.05,z(.08,yE+R+.04)-.004),(-.15,yE+R-.01,.095),(-.185,yE-.03,.07)],[.02,.026,.024,.008]);yE=yE0
    if F['hair']=='tresse':
        for a in(.10,.14,.17):S.m([(a*.5,top-.04,.12),(a*.95,yE+R+.035,z(a*.8,yE+R+.02)-.01),(rx*.97,yE+.0,.055),(rx*.90,.13,-.03)],[.018,.024,.022,.012],1)
        for s in(-1,1):S.m([(s*rx*.8,yE+.03,-.08),(s*rx*.75,.13,-.10),(s*.06,.05,-.13)],[.06,.06,.05])
        S.m([(-.02,.06,-.14),(-.13,.0,-.08),(-.165,-.09,.045)],[.045,.042,.04])
        for k in range(8):
            u=k/7;y=-.09-.042*k;x=-.165+.03*u;zz=.055+.085*np.sin(min(1,u*1.3)*1.57);r=.034*(1-.35*u);s=(-1)**k;S.m([(x+s*.026,y+.026,zz),(x+s*.012,y,zz+.014),(x-s*.018,y-.026,zz+.002)],[r*.55,r,r*.6])
        S.m([(-.137,-.42,.142),(-.132,-.455,.145),(-.128,-.50,.145)],[.012,.027,.004])
    if F['hair']=='casque':
        for k,a in enumerate(np.linspace(.78,3.14,8)):
            sx_,cz_=np.sin(a),np.cos(a)
            for s in((-1,1) if k<7 else(1,)):S.m([(s*sx_*rx*.8,top-.05,cz_*rz*.8),(s*sx_*(rx+.018),yE,cz_*(rz+.018)),(s*sx_*(rx+.03),.13,cz_*(rz+.03)),(s*sx_*(rx+.055),.075+.012*(k%2),cz_*(rz+.055))],[.03,.042,.045,.010])
        for x0,x1 in((-.14,-.165),(-.07,-.10),(0.,-.03),(.07,.06),(.14,.15)):S.m([(x0*.8,top-.03,.10),(x0,yE+R+.035,z(x0,yE+R+.03)-.002),(x1,yE+R-.012,z(x1,yE+R-.01)+.006)],[.03,.034,.008])
    if F['hair'] in('anime','vent'):
        an=F['hair']=='anime';r_=np.random.default_rng(5)
        for x0,x1,y1 in((-.15,-.185,.02),(-.10,-.125,.045),(-.045,-.075,.03),(.015,-.005,.05),(.075,.085,.028),(.125,.155,.035)):S.m([(x0*.7,capy+.03,z(x0*.7,capy)-.02),(x0,capy-.035,z(x0,capy-.04)+.004),(x1,yE+y1,z(x1,yE+y1)+.010)],[.03,.032,.002])
        for s in(-1,1):S.m([(s*rx*.85,capy,.06),(s*(rx+.012),yE,.075),(s*(rx+.004),.10,.085),(s*(rx-.035),-.02 if an else .03,.10)],[.03,.030,.026,.002]);S.m([(s*rx*.9,capy,.02),(s*(rx+.02),yE,.03),(s*(rx+.022),.12,.02),(s*(rx+.03),.0,.03)],[.03,.036,.034,.002])
        for k,a in enumerate(np.linspace(1.7,4.58,11)):
            s_,c_=np.sin(a),np.cos(a);w=0 if an else .20;l=(-.36-.08*(k%2)) if an else (-.10-.07*(k%3));ev=.05+.05*(k%2)
            S.m([(s_*rx*.8,capy,c_*rz*.8),(s_*(rx+.012),yE,c_*(rz+.012)),(s_*(rx+.03)+w*.35,.05,c_*(rz+.045)),(s_*(rx+ev)+w*.8,l*.5,c_*(rz+.07)),(s_*(rx+ev*.4)+w*1.45,l,c_*(rz+.05))],[.03,.048,.056,.046,.002])
    if F['hair']=='rideau':
        for k,a in enumerate(np.linspace(.95,3.14,8)):
            sx_,cz_=np.sin(a),np.cos(a)
            for s in((-1,1) if k<7 else(1,)):S.m([(s*sx_*rx*.8,capy,cz_*rz*.8),(s*sx_*(rx+.012),yE,cz_*(rz+.012)),(s*sx_*(rx-.02),.10,cz_*(rz+.0)-.01),(s*sx_*(rx-.05),-.12,cz_*(rz-.02)-.03),(s*sx_*(rx-.04),-.30-.03*(k%2),cz_*(rz-.02)-.03)],[.03,.040,.040,.032,.003])
        for s in(-1,1):S.m([(0,capy+.02,z(0,capy)-.02),(s*.07,capy-.02,z(.07,capy-.02)+.0),(s*.15,yE+.05,z(.15,yE+.05)-.01),(s*.185,yE-.05,.08)],[.02,.028,.026,.006])
    if not CAP and F['hair'] in('triangle','anime','vent','rideau'):
        ym=capy-.02
        for a in np.linspace(0,2*np.pi,19)[:-1]:S.m([(0,TOPY+.012,-.02),hp(a,ym+(TOPY-ym)*.80,.012),hp(a,ym+(TOPY-ym)*.42,.016),hp(a,ym-.02,.012)],[.030,.044,.046,.030])
        S.e((0,TOPY-.01,-.02),(.07,.035,.07))
    # la casquette couvre le haut
    def coupe(P,d):return np.maximum(d,P[1]-.07*(P[2]+.03)-(capy-.012)) if CAP else d
    
    if not CAP:pass
    elif FAM=='E':S.c=lambda P,d:np.maximum(d,P[1]+.05*P[0]-.05*(P[2]+.03)-(capy-.020))
    else:S.c=coupe
    B0=(-.42,-.53 if CAP else yE-.30,-.42);B1=B1 if CAP else (.42,top+.24,.34)
    poils('n_fib',S,B0,B1,H1,H2,26000,(.05,.10))
else:
    yt_=lambda x0:cy+ry*np.sqrt(max(.05,1-(x0/(rx*1.02))**2))
    H1,H2=('#d9d6d0','#fffdf8') if EM else (('#5a3521','#8a5a38') if ST!='C' else ('#6b3a20','#a5653a'))
    H1,H2=OV.get('h',(H1,H2))
    z=lambda x,y:float(zsurf(skull,abs(x),y)[0]);h=F['hair'];back=lambda y:-(rz+.0)
    def cote(n,r,lon,y0,ev=.0):   # couronne autour des oreilles et de la nuque
        for k,a in enumerate(np.linspace(1.42 if QUI!='NORBERT' else 1.80,3.14,n)):
            s_,c_=np.sin(a),np.cos(a)
            for s in((-1,1) if k<n-1 else(1,)):S.m([(s*s_*(rx+.0),y0+.02,c_*rz+cz),(s*s_*(rx+.016+ev*.5),y0-lon*.5,c_*(rz+.014)+cz),(s*s_*(rx+.012+ev),y0-lon,c_*(rz+.012+ev)+cz)],[r*.7,r,r*.3])
    if h=='toupet':
        for s in(-1,1):
            for a,b,c,q in((.0,.05,.0,.046),(.018,.005,-.03,.050),(.0,-.045,-.05,.042),(-.03,.075,-.05,.044),(-.03,-.01,-.095,.050)):S.e((s*(rx+a),yE+.01+b,c),(q,q*.95,q))
        for a in(-.07,0,.07):S.e((a,yE-.0,-rz+.0),(.055,.06,.04))
        S.m([(.0,top-.01,.04),(-.03,top+.035,.05),(-.005,top+.066,.06),(.032,top+.048,.066),(.018,top+.022,.07)],[.012,.019,.018,.012,.003]);S.m([(.02,top-.012,.02),(.045,top+.03,.02),(.085,top+.028,.03)],[.010,.013,.003])
    if h=='houppe':
        cote(8,.028,.10,yE+.06,.03)
        for x0,q,l in((-.03,-.5,.10),(0,.05,.16),(.03,.6,.11)):S.m([(x0,top-.012,.0),(x0+q*.03,top+l*.55,.01),(x0+q*.09,top+l,.05),(x0+q*.13,top+l*.9,.10)],[.022,.026,.018,.002])
    if h=='arriere':
        for k,x0 in enumerate(np.linspace(-.13,.13,8)):yf=yE+R+.082-1.2*x0*x0;S.m([(x0,yf,z(x0,yf)-.016),(x0*1.02,(yf+yt_(x0))/2+.022,z(x0,yf)*.55+.03),(x0*1.04+.006,yt_(x0)+.012,.0),(x0*1.06,yt_(x0)-.045,-.13),(x0*1.0,cy-.04,-rz-.012),(x0*.9,.17,-rz+.005)],[.016,.030,.034,.034,.032,.008])
        for k,a in enumerate((1.25,1.5,1.8,2.1)):
            s_,c_=np.sin(a),np.cos(a);S.m([(s_*rx*.92,cy+.07,c_*rz+cz+.02),(s_*(rx+.01),yE+.0,c_*rz+cz-.02),(s_*(rx+.0),.17+.03*(k<1),c_*rz+cz-.03)],[.022,.028,.008],1)
    if h=='brosse50':
        for i,x0 in enumerate(np.linspace(-.105,.105,6)):S.m([(x0,top-.03,.0),(x0*1.05,top+.045-.014*(i%2),.01),(x0*1.1+.012,top+.075-.014*(i%2),.02)],[.028,.024,.004])
        for s in(-1,1):S.m([(s*.115,yE+.05,-.02),(s*.150,yE-.01,-.03),(s*.128,yE-.09,-.03)],[.02,.03,.004])
    if h=='pics':
        r_=np.random.default_rng(3)
        for x0 in np.linspace(-.13,.13,6):
            for z0,zl in((.11,.05),(.03,.02),(-.06,-.03),(-.13,-.06)):yb=yt_(x0)-abs(z0)*.35-.02;S.m([(x0,yb,z0),(x0*1.2,yb+.055,z0+zl*.6),(x0*1.5+r_.normal(0,.008),yb+.105,z0+zl*1.4)],[.040,.030,.002])
        for a in(1.15,1.5,1.9):s_,c_=np.sin(a),np.cos(a);S.m([(s_*rx*.95,cy+.05,c_*rz+cz),(s_*(rx+.012),yE,c_*rz+cz),(s_*(rx+.0),.12,c_*rz+cz)],[.03,.03,.004],1)
    if h=='ras':
        S.e((0,cy+.035,cz-.018),(rx+.004,ry-.006,rz+.002));S.c=lambda P,d:np.maximum(np.maximum(d,(cy-.0)-P[1]+.9*np.clip(P[2]-.02,-.12,1)),P[2]*.8+P[1]*.35-.245)
    if h=='couronne':cote(9,*((.034,.10,yE+.045,.022) if QUI!='NORBERT' else (.024,.088,yE+.035,.008)))
    if QUI=='NORBERT':
        for z0,q in((.055,.0095),(.015,.011),(-.03,.0095)):S.m([(-rx*.86,yt_(rx*.86)-.01,z0-.03),(-rx*.45,yt_(rx*.45)+.008,z0+.01),(rx*.2,yt_(rx*.2)+.010,z0+.02),(rx*.80,yt_(rx*.8)+.002,z0),(rx*.98,yE+.06,z0-.01)],[q*.7,q,q,q*.8,.002])
    if h=='bouclettes':
        r_=np.random.default_rng(2)
        for a in np.linspace(1.3,4.98,15):
            for y in(yE+.0,yE+.04):
                p=np.array([np.sin(a)*(rx+.012),y+r_.normal(0,.006),np.cos(a)*(rz+.01)+cz]);t=np.linspace(0,5,7);q=p+np.stack([.016*np.cos(t+a),.018*np.sin(t),.016*np.sin(t+a)],1);S.m(q,[.018,.02,.012])
    if h=='brosse':
        r_=np.random.default_rng(3)
        for x0 in np.linspace(-.135,.135,9):
            for z0 in(.10,.03,-.05,-.12):
                yb=top-.55*x0*x0/.135*1.1-(z0-.0)**2*1.2-.012;S.m([(x0,yb,z0),(x0*1.12+r_.normal(0,.006),yb+.05,z0+.012),(x0*1.22+r_.normal(0,.008),yb+.085+r_.normal(0,.008),z0+.03)],[.03,.024,.003])
        cote(8,.03,.10,yE+.05,.01)
    if h=='barbe':
        for k,x0 in enumerate(np.linspace(-.13,.13,8)):yf=yE+R+.078-1.1*x0*x0;S.m([(x0,yf,z(x0,yf)-.014),(x0*1.02+.012,(yf+yt_(x0))/2+.034+.008*(k%2),z(x0,yf)*.55+.045),(x0*1.04+.02,yt_(x0)+.020,.0),(x0*1.06,yt_(x0)-.04,-.13),(x0*1.0,cy-.05,-rz-.012),(x0*.9,.17,-rz+.005)],[.018,.034,.036,.036,.034,.010])
        for a in(1.3,1.6,1.95):s_,c_=np.sin(a),np.cos(a);S.m([(s_*rx*.92,cy+.07,c_*rz+cz+.02),(s_*(rx+.012),yE+.0,c_*rz+cz),(s_*(rx+.01),.17,c_*rz+cz)],[.026,.03,.02],1)
    if h=='court':
        yh=yE+(F['ew'][1] if PLAT else R)+.070;dh=TOPY-yh;pk={'H':.055,'I':.060,'K':.030,'F':.035}.get(FAM,.016);r_=np.random.default_rng(6)
        for k,a in enumerate(np.linspace(1.22,3.14,10)):
            for s_ in((-1,1) if k<9 else(1,)):S.m([hp(s_*a,yh+dh*.55,.004),hp(s_*a,yh+.0,.010),hp(s_*a,yE-.045-.035*(k>3)-.03*(k>6),.004)],[.034,.030,.010])
        n_=8
        for k,u in enumerate(np.linspace(0,1,n_)):   # dessus : meches couchees vers la droite, epi devant
            zz=.92-1.75*u;a0=-np.arctan2(.62,zz);a1=np.arctan2(.70,zz);j_=r_.normal(0,.006)
            S.m([hp(a0,yh+dh*.28,.0),hp(a0*.62,yh+dh*.72,.020+j_),(.02,TOPY+.022+pk*.5+j_,.12-.26*u),hp(a1*.75,yh+dh*.62,.030+pk*.6+j_),hp(a1,yh+dh*(.16 if k else .02),.020+pk*(k%2))],[.024,.042,.046,.038,.006])
        for a_ in(-.25,0,.25):S.e(hp(a_,yh+dh*.60,-.006),(.055,.045,.040))
        for x0,x1,l in((-.06,-.01,.07),(-.01,.06,.085),(.05,.13,.07)):S.m([hp(x0*5,yh+dh*.42,.004),hp(x0*4.2,yh+dh*.40,.030+pk*.4),hp(x1*5,yh+dh*.10,.034+pk*.5),hp(x1*6.2,yh-l*.35,.016)],[.022,.034,.030,.003])
    if h=='rien':S.e((0,-.6,0),(.02,.02,.02));S.L.append((np.array([[-.12,yE+.115,.0],[.0,top+.012,.02],[.12,yE+.115,.0]]),np.array([.004,.010,.004])))
    if h=='nu':cote(9,.024,.055,yE-.005,.012)
    poils('n_fib',S,(-.42,-.05,-.36),(.42,top+.22,.30),H1,H2,17000 if h in('arriere','barbe','brosse') else 11000,(.03,.07))
    # moustaches et barbe
    M_=Meches(g=.0012);zf=lambda x,y:float(zsurf(head,abs(x),y)[0]);my=MY+(.022 if QUI!='NORBERT' else .036);w=F['mw']
    if GA or QUI=='NORBERT':
        tw={'A':(1.75,.026,-.012),'B':(2.5,.022,.040),'C':(1.35,.017,-.02),'D':(1.9,.032,-.026),'E':(1.8,.034,-.030),'F':(3.2,.022,.0),'G':(1.9,.032,-.008),'H':(1.45,.018,-.016),'I':(3.0,.020,.075),'K':(1.45,.021,-.045)}[FAM]
        for k,(o,q) in enumerate(((0,1),(.010,.8),(-.009,.85))):
            X=[.006,w*.55,w*tw[0]*.68,w*tw[0]];Y=[my+.012+o,my+.008+o,my-.004+tw[2]*.35+o*.6,my+tw[2]];M_.m([(a,b,zf(a,b)+tw[1]*.42*(1 if i<3 else .3)) for i,(a,b) in enumerate(zip(X,Y))],[tw[1]*.62*q,tw[1]*q,tw[1]*.72*q,.0025],1)
    if QUI=='EMILE' and FAM in'ACH':
        for o in(0,.008):M_.m([(a,b+o,zf(a,b)+.006) for a,b in((.004,my+.004),(w*.6,my+.0),(w*1.12,my-.012))],[.010,.012,.002],1)
    if GA and FAM=='C':
        for x0 in np.linspace(-.155,.155,11):
            y0=.135-.0+.055*(abs(x0)/.155)**1.5 if abs(x0)>.06 else MY-.030;y1=-.035+.07*(abs(x0)/.155)**2;M_.m([(x0,y0,zf(x0,y0)-.006),(x0*1.0,(y0+y1)/2+.01,zf(x0*.95,max((y0+y1)/2,F['ch'][0]+.02))+.012),(x0*.78,y1,zc-.004-.25*abs(x0))],[.02,.032,.005])
    if M_.L:poils('n_bfib',M_,(-.24,-.10,-.10),(.24,.27,.40),H1,H2,9000 if FAM=='C' and GA else 5200,(.022,.045),(.0009,.0014),res=.0038,vol='n_bvol')
# sourcils
bc={'JEANNE':'#7d3214','EMILE':'#f1eee8','GASTON':'#4a2a1a'}[BASE];bc=OV.get('bc',bc);bw={'JEANNE':1.,'EMILE':1.9,'GASTON':2.2}[BASE]*{'A':1.,'B':.9,'C':.85,'D':1.1}[ST];by=yE+R+(.012 if J else .013)
bp=[]
if PLAT:by=yE+F['ew'][1]+{'point':.030,'cinq':.022,'bd':.022,'anime':.028}[PLAT]
for s,nm in((-1,'n_browL'),(1,'n_browR')):
    if NIV==1 or PLAT:
        u=np.linspace(0,1,16);X=s*(xE-R*.66+u*R*1.35);Y=by+.012*np.sin(u*2.6)+.002;Z=zsurf(head,X,Y)+.004;pv=np.array([s*xE,by,zE+R*.8]);bp=pv;strands(nm,(np.stack([X,Y,Z],1)-pv)[None],np.array([.0062*bw**.6]),np.clip(lin(bc)*1.2,0,1)[None],sides=14,tip=.35,root=.8);continue
    n={2:460,3:700,4:1050}[NIV];u=rng.beta(1.1,1.2,n);X=s*(xE-R*.66+u*R*1.42);Y=by+.010*np.sin(u*2.6)-.002+rng.normal(0,1,n)*(.0043-.0026*u)*bw;Z=zsurf(head,X,Y);r=np.stack([X,Y,Z],1);N=nap(head,r);pv=np.array([s*xE,by,zE+R*.8])
    p=grow(head,r,N,lambda p,n_,q:n_*(.45-.35*q)+np.array([s*1.,.30-.6*q,0]),rng.uniform(.013,.022,n)*(1.25 if old else 1),k=6,lift=.004);p-=pv;bp=pv;strands(nm,p,rng.uniform(.0009,.0015,n),hcol(bc,n,.08),sides=3,nb=N)
# ================= corps : profils (y, demi-largeur, demi-profondeur, avancee)
HS=F['hs'];NY=F['ny']
C={
'EJEANNE':dict(p=[(.24,.205,.18,0),(.28,.206,.182,0),(.42,.155,.14,0),(.54,.108,.10,0),(.60,.06,.06,0),(.62,.03,.03,0)],leg=(.060,.020,.052),sh=(.085,.53),arm=(.15,.14,.022,.020),mh=1.0),
'EMAMAN':dict(p=[(.26,.215,.185,0),(.31,.214,.186,0),(.50,.160,.145,0),(.64,.118,.108,0),(.74,.108,.095,0),(.79,.06,.06,0),(.82,.03,.03,0)],leg=(.062,.021,.050),sh=(.094,.715),arm=(.19,.18,.024,.021),mh=1.0),
'EDAME':dict(p=[(.18,.22,.20,0),(.23,.232,.21,0),(.38,.205,.185,0),(.52,.160,.145,0),(.62,.10,.09,0),(.67,.04,.04,0)],leg=(.07,.024,.052),sh=(.125,.565),arm=(.16,.15,.030,.025),mh=1.0),
'EJEUNE':dict(p=[(.36,.112,.10,0),(.42,.118,.104,0),(.60,.112,.10,0),(.77,.102,.09,0),(.85,.06,.055,0),(.88,.03,.03,0)],leg=(.050,.022,.056),sh=(.088,.765),arm=(.20,.19,.023,.020),mh=1.05),
'EEMILE':dict(p=[(.36,.115,.10,0),(.42,.122,.108,0),(.65,.118,.105,0),(.84,.105,.095,0),(.92,.06,.055,0),(.95,.03,.03,0)],leg=(.050,.019,.054),sh=(.088,.835),arm=(.22,.21,.021,.019),mh=1.05),
'EGASTON':dict(p=[(.17,.20,.18,0),(.23,.292,.27,.02),(.36,.322,.30,.03),(.50,.285,.255,.02),(.58,.20,.18,0),(.62,.08,.08,0)],leg=(.10,.024,.060),sh=(.215,.51),arm=(.155,.15,.028,.025),mh=1.25),
'FJEANNE':dict(p=[(.40,.315,.17,0),(.43,.312,.17,0),(.93,.058,.05,0),(1.0,.034,.034,0),(1.02,.02,.02,0)],leg=(.050,.013,.040),sh=(.052,.905),arm=(.205,.20,.017,.013),mh=.95),
'FEMILE':dict(p=[(.46,.138,.10,0),(.49,.140,.102,0),(1.12,.142,.105,0),(1.17,.12,.09,0),(1.21,.03,.03,0)],leg=(.072,.022,.046),sh=(.130,1.10),arm=(.27,.26,.022,.017),mh=1.05),
'FGASTON':dict(p=[(.18,.12,.10,0),(.27,.30,.24,.0),(.42,.385,.31,.0),(.56,.36,.29,.0),(.69,.24,.20,0),(.76,.10,.10,0)],leg=(.10,.022,.050),sh=(.255,.64),arm=(.19,.18,.026,.020),mh=1.15),
'GJEANNE':dict(p=[(.30,.180,.155,0),(.35,.176,.152,0),(.50,.130,.118,0),(.64,.118,.105,0),(.75,.105,.09,0),(.80,.06,.055,0),(.83,.03,.03,0)],leg=(.062,.036,.066),sh=(.105,.735),arm=(.155,.145,.036,.032),mh=1.12),
'GEMILE':dict(p=[(.40,.118,.105,.015),(.48,.126,.12,.02),(.70,.115,.11,.012),(.92,.115,.10,-.01),(1.04,.09,.08,-.01),(1.10,.035,.035,0)],leg=(.058,.036,.076),sh=(.108,1.0),arm=(.215,.205,.033,.028),mh=1.25),
'GGASTON':dict(p=[(.20,.20,.18,.02),(.27,.280,.285,.05),(.40,.310,.330,.07),(.55,.265,.26,.035),(.67,.185,.17,0),(.74,.08,.08,0)],leg=(.10,.055,.080),sh=(.195,.615),arm=(.165,.155,.052,.044),mh=1.35),
'HJEANNE':dict(p=[(.50,.205,.175,0),(.53,.198,.17,0),(.68,.118,.105,0),(.77,.082,.076,0),(.90,.104,.088,.004),(1.0,.098,.074,0),(1.05,.055,.05,0),(1.08,.028,.028,0)],leg=(.052,.034,.040),sh=(.100,.985),arm=(.180,.170,.030,.026),mh=.82),
'HEMILE':dict(p=[(.56,.135,.115,0),(.70,.130,.11,0),(.92,.118,.10,0),(1.10,.145,.105,0),(1.24,.150,.095,0),(1.30,.08,.065,0),(1.34,.034,.034,0)],leg=(.064,.043,.044),sh=(.142,1.225),arm=(.235,.225,.038,.033),mh=.98),
'HGASTON':dict(p=[(.48,.185,.155,0),(.58,.200,.17,.008),(.76,.215,.18,.012),(.92,.238,.175,.005),(1.03,.215,.14,0),(1.09,.12,.10,0),(1.13,.05,.05,0)],leg=(.09,.062,.054),sh=(.205,.995),arm=(.205,.195,.060,.048),mh=1.15),
'IJEANNE':dict(p=[(.34,.235,.205,0),(.38,.225,.195,0),(.55,.135,.12,0),(.72,.052,.050,0),(.86,.082,.066,0),(.95,.072,.055,0),(1.01,.028,.028,0),(1.06,.018,.018,0)],leg=(.046,.015,.042),sh=(.074,.945),arm=(.205,.20,.018,.015),mh=.95),
'IEMILE':dict(p=[(.62,.098,.085,.01),(.72,.092,.08,.01),(.98,.070,.064,.0),(1.22,.094,.075,-.02),(1.42,.110,.075,-.015),(1.50,.045,.04,0),(1.56,.02,.02,0)],leg=(.046,.020,.050),sh=(.106,1.415),arm=(.34,.34,.024,.018),mh=1.30),
'IGASTON':dict(p=[(.30,.13,.12,.01),(.40,.225,.21,.03),(.58,.335,.30,.045),(.74,.390,.30,.01),(.87,.330,.235,-.03),(.94,.16,.14,-.01),(.98,.06,.06,0)],leg=(.085,.026,.056),sh=(.325,.805),arm=(.27,.27,.050,.034),mh=1.40),
'KJEANNE':dict(p=[(.74,.158,.125,0),(.80,.150,.12,0),(.96,.108,.09,0),(1.06,.096,.082,0),(1.20,.128,.10,.006),(1.32,.142,.086,0),(1.365,.075,.06,0),(1.40,.032,.032,0)],leg=(.062,.050,.050),sh=(.138,1.30),arm=(.225,.215,.040,.031),mh=.90),
'KEMILE':dict(p=[(.60,.168,.125,0),(.78,.150,.115,0),(1.02,.122,.10,0),(1.24,.170,.115,0),(1.43,.198,.105,0),(1.50,.10,.075,0),(1.55,.04,.04,0)],leg=(.074,.050,.054),sh=(.186,1.425),arm=(.27,.26,.046,.036),mh=1.05),
'KGASTON':dict(p=[(.60,.165,.14,0),(.70,.182,.15,0),(.86,.215,.165,0),(1.06,.305,.20,.01),(1.22,.330,.18,0),(1.30,.19,.13,0),(1.35,.08,.08,0)],leg=(.10,.078,.066),sh=(.300,1.205),arm=(.255,.245,.086,.062),mh=1.42),
'AJEANNE':dict(p=[(.17,.235,.20,0),(.24,.232,.198,0),(.40,.178,.155,0),(.52,.138,.125,0),(.585,.10,.095,0),(.62,.05,.05,0)],leg=(.075,.052,.058),sh=(.118,.535),arm=(.125,.115,.050,.044),mh=.95),
'AEMILE':dict(p=[(.26,.165,.145,0),(.34,.172,.15,0),(.55,.158,.14,.0),(.70,.135,.12,0),(.775,.10,.09,0),(.81,.05,.05,0)],leg=(.07,.050,.055),sh=(.120,.725),arm=(.165,.155,.047,.041),mh=1.0),
'AGASTON':dict(p=[(.15,.225,.20,.0),(.22,.262,.24,.015),(.34,.275,.262,.03),(.47,.232,.215,.015),(.555,.165,.15,0),(.61,.06,.06,0)],leg=(.10,.062,.066),sh=(.178,.50),arm=(.135,.125,.060,.052),mh=1.1),
'BJEANNE':dict(p=[(.28,.285,.25,0),(.34,.272,.24,0),(.55,.185,.165,0),(.72,.108,.10,0),(.86,.115,.09,0),(.93,.085,.07,0),(.98,.03,.03,0)],leg=(.06,.032,.042),sh=(.104,.885),arm=(.185,.18,.034,.030),mh=.92),
'BEMILE':dict(p=[(.50,.128,.115,0),(.60,.130,.115,0),(.85,.112,.10,-.0),(1.10,.118,.095,-.01),(1.24,.115,.085,-.012),(1.30,.07,.065,-.005),(1.35,.03,.03,0)],leg=(.055,.036,.042),sh=(.112,1.235),arm=(.27,.265,.036,.031),mh=1.12),
'BGASTON':dict(p=[(.16,.24,.22,.02),(.24,.335,.31,.045),(.40,.395,.375,.065),(.56,.345,.325,.045),(.70,.235,.215,.01),(.785,.12,.115,0),(.82,.05,.05,0)],leg=(.12,.058,.060),sh=(.255,.665),arm=(.17,.155,.064,.050),mh=1.05),
'CJEANNE':dict(p=[(.62,.175,.145,0),(.68,.168,.14,0),(.84,.128,.108,0),(.95,.102,.088,0),(1.07,.128,.10,.004),(1.17,.13,.088,0),(1.225,.08,.066,0),(1.27,.032,.032,0)],leg=(.066,.046,.048),sh=(.125,1.165),arm=(.215,.205,.038,.033),mh=.92),
'CEMILE':dict(p=[(.60,.158,.13,0),(.75,.155,.128,0),(.95,.145,.118,0),(1.12,.168,.125,0),(1.28,.182,.112,0),(1.345,.10,.075,0),(1.39,.04,.04,0)],leg=(.078,.056,.054),sh=(.172,1.275),arm=(.245,.235,.048,.042),mh=1.08),
'CGASTON':dict(p=[(.52,.19,.165,.01),(.62,.215,.19,.022),(.78,.225,.20,.028),(.98,.248,.185,.01),(1.09,.232,.145,0),(1.155,.13,.10,0),(1.20,.05,.05,0)],leg=(.10,.074,.064),sh=(.222,1.065),arm=(.225,.21,.066,.055),mh=1.22),
'DJEANNE':dict(p=[(.12,.20,.17,0),(.18,.215,.18,0),(.32,.200,.17,0),(.42,.175,.15,0),(.48,.13,.12,0),(.51,.05,.05,0)],leg=(.09,.055,.062),sh=(.165,.395),arm=(.105,.095,.044,.042),mh=.85),
'DEMILE':dict(p=[(.12,.165,.145,0),(.20,.178,.152,0),(.42,.172,.148,0),(.56,.150,.130,0),(.62,.11,.10,0),(.66,.05,.05,0)],leg=(.075,.052,.060),sh=(.140,.535),arm=(.13,.12,.044,.041),mh=.92),
'DGASTON':dict(p=[(.10,.25,.215,.01),(.17,.285,.25,.02),(.30,.275,.24,.02),(.41,.235,.20,.0),(.48,.165,.15,0),(.52,.06,.06,0)],leg=(.115,.062,.066),sh=(.225,.375),arm=(.105,.095,.055,.050),mh=.98),
}
_C=C;C=dict(_C.get(FAM+QUI) or _C[{'NORBERT':FAM+'EMILE','ODETTE':'EDAME' if FAM=='E' else FAM+'JEANNE','HUGO':'EJEUNE' if FAM=='E' else FAM+'EMILE','CLAIRE':'EMAMAN' if FAM=='E' else FAM+'JEANNE'}[QUI]])
if QUI=='HUGO' and FAM!='E':
    k_={'F':.918,'H':.910,'I':.859,'K':.949,'C':1.,'A':1.}[FAM];C['p']=[(a*k_,b,c,d) for a,b,c,d in C['p']];C['sh']=(C['sh'][0],C['sh'][1]*k_);C['arm']=(C['arm'][0]*(k_+.04),C['arm'][1]*(k_+.04))+tuple(C['arm'][2:])
p=np.array(C['p']);yb,yt=p[0,0],p[-1,0];ia=[PchipInterpolator(p[:,0],p[:,i]) for i in(1,2,3)];pr=lambda y:[f(np.clip(y,yb,yt)) for f in ia]
def fo(P):
    x,y,z=P;a,b,c=pr(y);r=L(x/a,(z-c)/b);return (r-1)*np.minimum(a,b)*.85
def surfp(th,y,o=0.):a,b,c=[float(v) for v in pr(y)];return np.array([np.sin(th)*(a+o),y,np.cos(th)*(b+o)+c])
col={'JEANNE':('#1f6a55','#174f40','#c83a2a'),'EMILE':('#5b6b8c','#46546f','#d9a441'),'GASTON':('#c9822e','#a5651f','#8d2f2a')}[BASE]
lg=yt-yb;jup=J;col=OV.get('col',col)
def coat(P):
    x,y,z=P;Q=sx(P);d=fo(P);d=np.maximum(d,yb-y);d=su(d,ell(Q,(C['sh'][0],C['sh'][1]-.004,0),(C['arm'][2]*1.12,)*3),.05)
    th=np.arctan2(x,z);k=SMO(yb+lg*.55-y,0,lg*.5);d=d-((.0065 if ST=='B' else .009) if jup else .0045)*np.sin(th*(8 if jup else 6)+1.3)*k*min(1.2,p[0,1]/.2)-.0022*np.sin((Q[0]*.9+y)*62)*np.exp(-((Q[0]-C['sh'][0])**2+(y-C['sh'][1]+.05)**2)/.05**2)
    d=np.maximum(d,-(np.maximum(fo(P)+.024,-(y-yb-.045))))                                      # ourlet creux
    if not GA:d=ss(d,np.maximum(abs(x-.012)-.0022,-z)-.0004,.006)
    if GA:d=d-.0022*np.cos(th*46)*(y<yb+.05)-.0*x                                       # bord cotes
    if FAM=='E' and not GA:
        a0,_,_=pr(yb+lg*.36);px,py,pw,ph=float(a0)*.56,yb+lg*(.30 if EM else .24),float(a0)*.30,lg*.055;fl=np.maximum(np.maximum(abs(Q[0]-px)-pw,abs(y-py)-ph*(1-.35*((Q[0]-px)/pw)**2)),-z)*.8;d=np.minimum(d,np.maximum(d-.0062,fl))
        if EM:tp=np.maximum(np.maximum(abs(x-a0*.55)-.024,abs(y-yb-lg*.78)-.006),-z);d=np.minimum(d,np.maximum(d-.004,tp))
    if FAM=='E' and GA:d=d-.0035*np.cos(th*52)*((y<yb+.042)|(y>yt-.085))
    return d-(.0007 if NIV>1 else 0)*noise(P,2.2)
def cc(v,n):
    c=np.tile(lin(col[0]),(len(v),1))
    if FAM=='E' and not GA:
        x_,y_,z_=v.T;f_=z_>0;a0,_,_=pr(yb+lg*.36);px,py,pw,ph=float(a0)*.56,yb+lg*(.30 if EM else .24),float(a0)*.30,lg*.055;u=(abs(x_)-px)/pw;w=(y_-py)/ph;bo=f_&(abs(u)<.80)&(abs(w+.52*(1-.35*u*u))<.11);sp=np.sin((x_+y_)*2*np.pi/.0085)>-.1
        c=np.where((bo&sp)[:,None],c*1.75+.02,c);ou=(abs(y_-yb-(.040 if J else .016))<.0022)&(np.sin(np.arctan2(x_,z_)*90)>-.2);c=np.where(ou[:,None],c*1.7+.02,c);fe=f_&(abs(x_-.034)<.0020)&sp;c=np.where(fe[:,None],c*1.6+.015,c)
        if EM:c=np.where((f_&(abs(x_-a0*.55)<.017)&(y_>yb+lg*.785)&(y_<yb+lg*.835-.35*abs(x_-a0*.55)))[:,None],lin('#c8382c'),c)
    if GA:c=np.where((((v[:,1]-yb)/(.052 if ST!='B' else .066))%1<.36)[:,None],lin('#f1e2c4'),c)
    if J:c=np.where((v[:,1]<yb+.028)[:,None],lin(OV.get('ou','#d8a448')),c)
    return c*(1+(.09 if NIV>1 else 0)*noise(v.T,1.3))[:,None]
m=max(p[:,1].max(),C['sh'][0]+C['arm'][2])+.04;mz=p[:,2].max()+p[:,3].max()+.04
uvc=lambda v:np.stack([v[:,0]*30+v[:,2]*30,v[:,1]*30],1)
uvt=(lambda v:np.stack([np.arctan2(v[:,0],v[:,2])*float(p[:,1].mean())*30,v[:,1]*30],1)) if FAM=='E' else uvc
build('n_coat',coat,(-m,yb-.03,-mz),(m,yt+.03,mz),.0036 if FAM=='E' else .0052,cc,uv=uvt,ao=(.012,.035,.08))
# jambes et chaussures
lx,lr,sr=C['leg'];hy=yb+.06
def legs(P):Q=sx(P);x,y,z=Q;d=cap(Q,(lx,.05,0),(lx,hy+.06,0),lr*.92,lr*(1.0 if J else 1.12));d=np.maximum(d,.035-y);return d-(.0 if J else .0022*np.sin(y*110+3*np.sin(np.arctan2(x-lx,z)))*SMO(.22-y,0,.16))-.0005*noise(P,2.)
build('n_legs',legs,(-lx-lr*1.4-.02,.02,-lr*1.5),(lx+lr*1.4+.02,hy+.09,lr*1.5),.0045,lambda v,n:np.tile(lin(OV.get('jb') or {'JEANNE':'#2b3357','EMILE':'#3a3a44','GASTON':'#3d4a68'}[BASE]),(len(v),1)),uv=uvc,ao=(.012,.03))
def boot(P):
    Q=[abs(P[0])-lx-.004,P[1],P[2]];k=sr/.05;d=ell(Q,(0,.032*k,.042*k),(.050*k,.036*k,.070*k));d=su(d,ell(Q,(0,.036*k,-.012*k),(.043*k,.040*k,.046*k)),.03)
    if J:d=su(d,cap(Q,(0,.04*k,-.004),(0,min(hy,.05*k+.11),-.004),lr*1.16,lr*1.28),.02);d=np.maximum(d,Q[1]-min(hy,.045*k+.11))
    so=np.maximum(L(Q[0]/(.055*k),(Q[2]-.022*k)/(.092*k))-1,0)*.05;so=np.maximum(so,abs(Q[1]-.008*k)-.0085*k)*.8-.002;return np.maximum(np.minimum(su(d,so,.004),9),-Q[1]*.9)
bcx=lin(OV.get('bo') or {'JEANNE':'#7a3a20','EMILE':'#2a1c18','GASTON':'#5b3a26'}[BASE]);build('n_boot',boot,(-lx-.09*sr/.05,-.004,-.09*sr/.05),(lx+.09*sr/.05,max(.13,.05*sr/.05+.13),.135*sr/.05),.0042,lambda v,n:np.where((v[:,1]<.0165*sr/.05)[:,None],lin('#1a1210'),np.tile(bcx,(len(v),1))),uv=uvc,ao=(.01,.03))
# col, echarpe, noeud
ny=NY;nr=F['neck']*HS;a0,b0,c0=[float(v) for v in pr(ny-.045)]
def tour(y,r,o=0.):return [(np.sin(t)*(max(nr+.010,a0*.72)+o),y+.012*np.cos(t)*-1,np.cos(t)*(max(nr+.010,b0*.72)+o)+c0) for t in np.linspace(0,2*np.pi,15)]
zv=lambda x,y,o:float(zsurf(fo,x,y,.6)[0])+o
def col_(P):
    x,y,z=P;th=np.arctan2(x,z)
    if CAP:
        r=.030 if ST!='D' else .026;d=poly(P,tour(ny-.018,r),r,.02);d=su(d,poly(P,tour(ny+.012,r*.8,-.004),r*.8,.02),.008);s=[(.045,ny-.03,zv(.045,ny-.05,.022)),(.075,ny-.10,zv(.075,ny-.10,.014)),(.085,ny-.10-lg*.32,zv(.085,ny-.10-lg*.32,.014))];e=poly(P,s,[.024,.026,.030],.01);e=np.maximum(e,(ny-.10-lg*.32+.004)-y);e=np.maximum(e,abs(z-np.interp(y,[q[1] for q in s][::-1],[q[2] for q in s][::-1]))-.011);d=su(d,e,.01);return d+(.0016 if NIV>1 else 0)*np.sin(th*12+y*60)
    if EMC:
        Q=sx(P);zb_=zv(0,ny-.052,.012);k=.9+.25*(NIV==1);d=poly(P,tour(ny-.012,.016),.0165,.01);w=np.maximum(np.maximum(abs(Q[1]-(ny-.050))-(.011+.36*np.clip(Q[0]-.008,0,.06))*k,Q[0]-.060*k),-(Q[0]-.003));w=np.maximum(w,abs(z-zb_+.35*Q[0]**1.2)-.009)*.75-.004;n_=ell(P,(0,ny-.050,zb_+.004),(.014,.017,.014));return np.minimum(d,su(w,n_,.006))
    d=poly(P,tour(ny-.016,.03),.028,.02);d=su(d,poly(P,tour(ny+.010,.03,-.004),.024,.02),.006);return d-(.0022 if NIV>1 else 0)*np.cos(th*34)
mm=max(a0,nr)+.09;build('n_coll',col_,(-mm,ny-.14-lg*.34 if CAP else ny-.10,-mm),(mm,ny+.07,mz+.05),.0042,lambda v,n:np.where((EMC&(v[:,1]<ny-.0315)&(v[:,2]>0))[:,None],lin('#b5372a'),np.tile(lin(OV.get('co') or {'JEANNE':'#cf3d2b','EMILE':'#f6f0e2','GASTON':'#c9822e'}[BASE]),(len(v),1))),uv=uvc,ao=(.01,.03,.05))
if CAP:   # sacoche et courroie
    th=1.05;yh=yb+lg*(.30 if ST!='C' else .22);q=surfp(th,yh,.045);k={'A':.92,'B':1.05,'C':.95,'D':.85}[ST];ra=th
    def sac(P):
        X,Y,Z=P[0]-q[0],P[1]-q[1],P[2]-q[2];c_,s_=np.cos(ra),np.sin(ra);u=X*c_-Z*s_;w=X*s_+Z*c_;b=lambda a,b,c,r,yo=0:L(np.maximum(abs(u)-a+r,0),np.maximum(abs(Y-yo)-b+r,0),np.maximum(abs(w)-c+r,0))-r
        d=b(.088*k,.066*k,.034*k,.02);f=np.maximum(abs(d-.004)-.0045,-(Y+.012*k+.10*(abs(u)/.088/k)**2*.12));f=np.maximum(f,-(w+.030*k));d=np.minimum(d,f*.9-.001);return np.minimum(d,b(.012*k,.017*k,.008*k,.004,-.018*k) if 0 else d)
    build('n_sac',sac,tuple(q-.14),tuple(q+.14),.0040,lambda v,n:np.tile(lin('#9a5128'),(len(v),1))*(1+.12*noise(v.T,1.))[:,None],uv=uvc,ao=(.01,.03))
    a=[surfp(t,y,.007) for t,y in zip(np.linspace(-.85,th-.12,14),np.linspace(ny-.055,yh+.066*k,14))];a=[np.array([-C['sh'][0]*.62,ny-.022,-.01])]+a
    b=[surfp(t,y,.007) for t,y in zip(np.linspace(-2.3,-2*np.pi+th+.12,12),np.linspace(ny-.06,yh+.066*k,12))];b=[a[0]]+b
    def strap(P):d=np.minimum(poly(P,a,.0125),poly(P,b,.0125));return np.maximum(d,abs(fo(P)-.007)-.0045)
    build('n_strap',strap,(-m,yb,-mz),(m,ny+.03,mz),.0045,lambda v,n:np.tile(lin('#6f3517'),(len(v),1)),uv=uvc)
bt=[surfp(.10 if ST!='D' else .08,y,.004).tolist() for y in np.linspace(yb+lg*.30,ny-.10-(.03 if J else .0),4 if ST!='D' else 3)] if not GA else []
json.dump(dict(E=[xE,yE,zE],R=R,MY=MY,mw=F['mw'],hs=HS,ny=NY-(.0),sh=C['sh'],arm=C['arm'],mh=C['mh'],brow=[xE,by,float(bp[2])],col=col,peau=SK,qui=QUI,niv=NIV,st=FAM,plat=PLAT,ew=F.get('ew'),pup=F.get('pupille',0),niv_=0,fem=bool(J),btn=bt,cap=[capy,max(rx,float(pfa(capy)))+.024,max(rz,float(pfb(capy)))+.026,.0] if 'pf' in F else [capy,rx+.016,rz+.016,cz-.012],nez=[yn-dn,zn+pn,rn],sac=q.tolist() if CAP else None,ra=1.05,zb=z_br,ear=list(F['ear']),nb=bool(old and (GA or QUI=='NORBERT' or FAM in'ACH'))),open(MESH+'/style.json','w'))

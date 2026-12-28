# Décor du phare : table, radio, levier, tasse, carnet, marche, colonne, rocher, lanterne
from sculpt import *
box=lambda P,c,h,r:L(*[np.maximum(abs(P[i]-c[i])-h[i]+r,0) for i in range(3)])-r+np.minimum(np.maximum(np.maximum(abs(P[0]-c[0])-h[0]+r,abs(P[1]-c[1])-h[1]+r),abs(P[2]-c[2])-h[2]+r),0)
cyl=lambda P,c,r,h,a=1,e=.004:(lambda q,w:L(np.maximum(q,0),np.maximum(w,0))-e+np.minimum(np.maximum(q,w),0))(L(*[P[i]-c[i] for i in range(3) if i!=a])-r+e,abs(P[a]-c[a])-h+e)
def paint(*lay):
    """lay : (couleur, fonction masque(v,n))"""
    def f(v,n):
        c=np.tile(lin(lay[0]),(len(v),1))
        for col,m in lay[1:]:
            w=np.clip(m(v,n),0,1)[:,None];c=c*(1-w)+lin(col)*w
        return c*(1+.09*noise(v.T,2.4)+.05*noise(v.T,7))[:,None]
    return f
def grain(c,ax=0,var=.3):
    def f(v,n):
        s=np.full(3,5.);s[ax]=.35;g=noise((v*s+.25*noise(v.T,.5)[:,None]).T,2.2);w=SMO(noise(v.T,1.1),1.2,2.2)[:,None]*.3;k=lin(c)*(1+var*g)[:,None];return np.clip(k*(1-w)+lin('#3a2413')*w,0,1)
    return f
uvx=lambda v:np.stack([v[:,2]*2.2+v[:,1],v[:,0]*.7],1)
# table : 4 planches, bord épais, usure
def desk(P):
    x,y,z=P;d=None
    for i in range(4):
        e=box(P,(0,.632+.0015*(i%2),.3+i*.128),(1.06,.026,.0625),.009);d=e if d is None else np.minimum(d,e)
    d=np.minimum(d,box(P,(0,.55,.27),(1.0,.055,.02),.006));d=np.minimum(d,box(P,(0,.55,.7),(1.0,.055,.02),.006))
    for s in(-1,1):d=np.minimum(d,box(P,(s*.93,.3,.68),(.04,.31,.04),.01))
    return d-.0016*noise([x*.4,y*3,z*3],2.)-.0012*noise(P,2.6)
build('p_desk',desk,(-1.09,-.02,.21),(1.09,.68,.77),.0085,grain('#7a4a28'),uv=uvx,ao=(.01,.03,.06),aos=1.3)
# radio marine : coque arrondie, grille du haut-parleur, cadran, 3 boutons, antenne
def radio(P):
    x,y,z=P;d=box(P,(0,.135,0),(.2,.125,.085),.032);d=ss(d,box(P,(0,.135,.09),(.178,.104,.012),.02),.006)
    r=L(x+.085,y-.14);d=ss(d,cyl(P,(-.085,.14,.09),.072,.03,2,.006),.006)
    for k in range(-4,5):d=np.minimum(d,np.maximum(box(P,(-.085,.14+k*.0155,.074),(.075,.0042,.006),.003),r-.074))
    d=su(d,np.maximum(abs(r-.077)-.005,abs(z-.078)-.008)-.001,.004)
    d=ss(d,box(P,(.085,.187,.09),(.068,.03,.02),.006),.004)
    for cx,cy,q in((.045,.1,.021),(.1,.1,.021),(.148,.1,.013),(.045,.05,.013),(.148,.05,.013)):
        an=np.arctan2(y-cy,x-cx);d=np.minimum(d,cyl(P,(cx,cy,.095),q,.018,2,.004)+.0011*np.cos(an*22)*(L(x-cx,y-cy)>q*.75))
    for s in(-1,1):d=np.minimum(d,box(P,(s*.15,.006,0),(.022,.012,.05),.006))
    h=poly(P,[(-.12,.255,0),(-.115,.295,0),(.115,.295,0),(.12,.255,0)],.0085,.012);d=su(d,h,.008);return d-.0006*noise(P,3)
rad=lambda v:L(v[:,0]+.085,v[:,1]-.14)
knobs=lambda v,n:(v[:,2]>.081)*1.
build('p_radio',radio,(-.23,-.02,-.11),(.23,.33,.13),.0042,paint('#3f6f68',('#23302f',lambda v,n:(rad(v)<.072)*(v[:,2]<.082)*(v[:,2]>.03)),('#b98d3e',lambda v,n:(abs(rad(v)-.077)<.0075)*(v[:,2]>.075)),('#171513',knobs),('#241f1b',lambda v,n:(v[:,1]>.262)+(v[:,1]<.012)*1.),('#b7b09a',lambda v,n:SMO(noise(v.T,1.8),1.5,2.1)*(v[:,2]<.08)*.6)),uv=lambda v:v[:,:2]*9,ao=(.006,.015,.03),aos=1.3)
# boîtier du levier
def lbox(P):
    d=box(P,(0,.045,0),(.085,.045,.1),.014);d=ss(d,box(P,(0,.09,0),(.014,.03,.075),.004),.004);d=su(d,np.maximum(abs(box(P,(0,.09,0),(.026,.012,.088),.01))-.004,abs(P[1]-.09)-.006),.004)
    for a in(-1,1):
        for b in(-1,1):d=su(d,ell(P,(a*.065,.09,b*.078),(.0085,.006,.0085)),.003)
    for s in(-1,1):d=np.minimum(d,cyl(P,(s*.022,.088,0),.026,.006,0,.003))
    return d-.0008*noise(P,3)
build('p_lbox',lbox,(-.1,-.01,-.12),(.1,.13,.12),.0036,paint('#8c2f25',('#c1964a',lambda v,n:(v[:,1]>.084)*(abs(v[:,0])<.034)+(L(abs(v[:,0])-.065,abs(v[:,2])-.078)<.011)*(v[:,1]>.085)),('#2a1a16',lambda v,n:SMO(noise(v.T,1.6),1.1,2.)*.8)),uv=lambda v:v[:,[0,2]]*9,ao=(.006,.015,.03),aos=1.3)
def lever(P):
    d=cap(P,(0,0,0),(0,.17,0),.0095,.0075);d=su(d,cyl(P,(0,0,0),.019,.014,0,.004),.006);d=su(d,cyl(P,(0,.165,0),.013,.006),.004);return su(d,ell(P,(0,.196,0),(.027,.029,.027)),.006)
build('p_lever',lever,(-.04,-.03,-.04),(.04,.24,.04),.003,paint('#b9b2a4',('#1d1a19',lambda v,n:v[:,1]>.176)),ao=(.005,.012))
def mug(P):
    x,y,z=P;r=L(x,z);d=np.maximum(r-.041-.003*SMO(y,.07,.09),abs(y-.046)-.046)*.95-.002;d=ss(d,np.maximum(r-.036,.018-y),.004);h=L(L(x-.046,y-.048)-.025,z)-.0062;h=np.maximum(h,.036-r);return su(d,h,.006)
build('p_mug',mug,(-.06,-.01,-.06),(.09,.11,.06),.003,paint('#e9e2d0',('#2f5d8c',lambda v,n:(v[:,1]>.0885)*1.),('#1a1512',lambda v,n:(SMO(noise(v.T,2.2),2.,2.4))),('#3a1f10',lambda v,n:(L(v[:,0],v[:,2])<.034)*(v[:,1]<.07))),ao=(.006,.015))
def book(P):
    d=box(P,(0,.012,0),(.1,.012,.07),.005)
    for s in(-1,1):
        t=np.clip(abs(P[0])/.096,0,1);d=np.minimum(d,np.maximum(np.maximum(abs(P[1]-.024-.012*abs(np.sin(t*np.pi))**.7)-.004,abs(P[2])-.062),abs(P[0])-.094)*.7)
    return su(d,ell(P,(.0,.02,.0),(.002,.002,.05)),.002)
build('p_book',book,(-.12,-.01,-.09),(.12,.06,.09),.0032,paint('#efe4c6',('#5b2d1c',lambda v,n:(v[:,1]<.021)*1.),('#3b3a52',lambda v,n:(v[:,1]>.024)*(np.sin(v[:,2]*380)>.62)*(abs(abs(v[:,0])-.047)<.034)*(abs(v[:,2])<.05)*.7)),ao=(.006,.015))
# marche d'escalier en pierre (secteur), nez usé
A=2*np.pi/14
def step(P):
    x,y,z=P;r=np.hypot(x,z);th=np.arctan2(x,z);d=np.maximum(np.maximum(abs(th)-A*.56,-9)*r*.9,np.maximum(np.maximum(r-1.22,.16-r),abs(y+.1)-.1));d=d-.0+.012*np.exp(-((r-.75)/.25)**2)*SMO(y,-.03,.0);return d-.008-.004*noise(P,1.2)-.002*noise(P,3)
stone=lambda c:(lambda v,n:np.clip(lin(c)*(1+.16*noise(v.T,.9)+.12*noise(v.T,3.2)+.08*noise(v.T,7))[:,None]*(1-.35*SMO(noise(v.T,.6),.4,1.6))[:,None],0,1))
build('p_step',step,(-.4,-.24,.08),(.4,.03,1.27),.013,stone('#6f7679'),uv=lambda v:v[:,[0,2]]*2,ao=(.02,.05,.1),aos=1.3)
def rock(P):
    d=ell(P,(0,-.25,0),(1.5,.9,1.2));d=su(d,ell(P,(1.1,-.45,.3),(.8,.65,.7)),.3);d=su(d,ell(P,(-1.2,-.5,.2),(.9,.6,.8)),.3);d=su(d,ell(P,(-.5,.15,-.2),(.7,.5,.6)),.3);return d-.13*noise(P,.12)-.06*abs(noise(P,.35))-.02*noise(P,.9)
build('p_rock',rock,(-2.6,-1.,-1.7),(2.4,1.,1.6),.05,lambda v,n:np.clip(stone('#3c454c')(v,n)*(1-.55*SMO(-v[:,1],.1,.5))[:,None],0,1),uv=lambda v:v[:,[0,2]],ao=(.08,.2,.4),aos=1.5)
# poignée de porte ancienne + serrure
def latch(P):
    d=box(P,(0,0,.004),(.028,.1,.008),.006);d=su(d,cyl(P,(0,.03,.02),.014,.02,2,.003),.005);d=np.minimum(d,L(P[0],P[1]+.045)-.0+9*(P[2]<-.1));k=np.minimum(cyl(P,(0,-.045,.012),.009,.012,2,.001),box(P,(0,-.062,.012),(.004,.016,.012),.001));return ss(d,k,.002)
build('p_latch',lambda P:ss(su(box(P,(0,0,.004),(.028,.1,.008),.006),cyl(P,(0,.03,.02),.014,.02,2,.003),.005),np.minimum(cyl(P,(0,-.045,.012),.009,.012,2,.001),box(P,(0,-.062,.012),(.004,.016,.012),.001)),.002),(-.05,-.13,-.01),(.05,.13,.05),.003,paint('#8d6c34',('#1b120c',lambda v,n:SMO(noise(v.T,2),.8,2)*.7)),ao=(.005,.012))
build('p_handle',lambda P:su(cap(P,(0,0,.03),(.1,-.004,.034),.011,.0085),ell(P,(.108,-.005,.034),(.014,.012,.012)),.008),(-.03,-.03,.0),(.14,.03,.06),.003,paint('#a88342'),ao=(.005,.012))

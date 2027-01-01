import sys,time;sys.path.insert(0,'.')
from gens import *
neuf();t=time.time();qui=sys.argv[1]
if qui=='H':H,c,o=HUGO({'eyebrows-#-inner-up':.7,'mouth-open':.15,'eye-#-opened-up':.35},{'neck02':ry(-.2)},[('L',(.17,-.50,.42),(.6,.1,-1),(-.25,-1,.25),(-1,0,0)),('R',(-.17,-.50,.42),(-.6,.1,-1),(.25,-1,.25),(1,0,0))],(-.3,-1.5,.7))
else:H,c,o=CLAIRE({'mouth-corner-puller':.6,'eyebrows-#-up':.3},{'head':rz(.06)},[('L',(.10,-.42,.34),(.8,.3,-1),(-.9,-.5,.2),(-.2,1,0)),('R',(-.16,-.36,.20),(-.7,.3,-1),(.5,-.8,.1),(.2,0,1))],(-.1,-1.5,.72))
e=B3(H.v[SK['joints']['eye.L____head']]).mean(0);print('fait',time.time()-t,e)
sol_cam((.35,e[1]-1.9,e[2]+.02),(0,e[1]+.05,e[2]-.17),62);zone((-.8,e[1]-.9,e[2]+.5),e,14,.6,(1,.93,.85));zone((.9,e[1]+.6,e[2]+.3),e,16,.4,(.6,.75,1));reglages(576,1024,40,f'/tmp/t2{qui}.png',0,(.05,.06,.08));t=time.time();bpy.ops.render.render(write_still=True);print('rendu',time.time()-t)

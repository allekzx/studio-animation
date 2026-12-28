import * as T from 'three';
import {V} from './models.js';
import {loadGeo,HM,eyes,mouth,limb,skin,inner,add,cloth,knit,twill,hairM,hairM2,std,GEO,pores} from './m2.js';
export async function loadNora(){await loadGeo('n_head n_hair n_fib n_fly n_browL n_browR n_bean n_coll n_coat n_lap hand c_hood c_face c_hand c_weed'.split(' '));HM.n_face=await(await fetch('mesh/n_face.json')).json()}
const E=[.082,.252,.112],R=.074;
export function nora(){const G=new T.Group(),B=new T.Group(),H=new T.Group();G.add(B,H);H.position.y=1.02;
 const U={M:{value:new T.Vector4(0,1,.001,0)},E:{value:new T.Vector4(E[0],E[1],.068,0)},L:{value:new T.Vector4()},S:{value:new T.Vector2()}};
 const wool=cloth(twill,.5,{roughness:.95}),km=cloth(knit,.7,{roughness:1});
 add(B,'n_coat',wool);add(B,'n_lap',wool);add(B,'n_coll',km);add(H,'n_bean',cloth(knit,.45,{roughness:1}));
 add(H,'n_head',skin(U));{const q=add(H,'n_head',inner(U));q.scale.setScalar(.94);q.position.y=.014;q.castShadow=q.receiveShadow=false}
 const h=hairM2();add(H,'n_hair',hairM2());add(H,'n_fib',h).castShadow=false;add(H,'n_fly',h).castShadow=false;
 const ey=eyes(H,U,HM.n_face,E,R,['#7fd6c4','#2f9c93','#0f4f58',.8,.37],{wing:.13,lash:1.1,lc:'#24120e'});
 const br=[-1,1].map(s=>{const g=new T.Group();g.position.set(s*E[0],.335,.165);H.add(g);add(g,s<0?'n_browL':'n_browR',h);return g});
 const mo=mouth(H,HM.n_face,U,.117,.047,'#cf5f5c',{lu:1.25,ll:1.6});
 const btn=std({color:'#c89b4a',roughness:.35,metalness:.5});for(const[x,y,z]of[[.095,.74,.165],[.1,.62,.18],[-.02,.74,.176],[-.02,.62,.19]]){const b=add(B,new T.SphereGeometry(1,20,12),btn);b.position.set(x,y,z);b.scale.set(.016,.016,.007)}
 const sl=std({color:'#34588c',roughness:.95,bumpMap:twill,bumpScale:.5},.18,'1.2,1.2,1.2'),cu=std({color:'#274672',roughness:.95,bumpMap:twill,bumpScale:.5},.18,'1.2,1.2,1.2');
 const arms=[-1,1].map((s,i)=>limb(G,sl,.215,.205,cu,.058,.047,!i,{inv:1,u:7,v:15,hs:.98}));
 return{U,G,B,H,ey,br,mo,arms,sh:[V(-.165,.86,0),V(.165,.86,0)],h0:1.02}}
// visage : {open,low,lx,ly,bi,bh,smile,talk,wide}  bi>0 colère, bi<0 tristesse
export function face(N,f){const u={open:.86,low:0,lx:0,ly:0,bi:-.12,bh:0,smile:.3,talk:0,wide:0,...f};N.ey.inv.value.copy(N.H.matrixWorld).invert();N.ey.set(u.lx,u.ly,u.open,u.low,u.bi<0?-u.bi*.0-.0:-u.bi*.25);N.br.forEach((g,k)=>{const s=k?1:-1;g.rotation.z=s*u.bi*.55;g.position.y=.335+u.bh-Math.max(0,u.bi)*.012});N.mo.set(u.talk,u.wide,u.smile);N.U.S.value.x=Math.max(0,u.smile)}

export function noye(){const G=new T.Group();const w=std({vertexColors:true,roughness:.5,bumpMap:pores,bumpScale:.9},.15,'1.2,1.2,1.2'),sk=std({vertexColors:true,roughness:.62},.35,'1.5,1.2,1.1');add(G,'c_hood',w);add(G,'c_face',sk);add(G,'c_weed',std({vertexColors:true,roughness:.35},.2));
 const c=document.createElement('canvas');c.width=16;c.height=256;const x=c.getContext('2d'),q=x.createLinearGradient(0,0,0,256);for(const[a,k]of[[0,'#fffdf0'],[.07,'#ffe9a8'],[.12,'#e8a63a'],[.16,'#5a5030'],[.22,'#122329'],[.27,'#31585c'],[.3,'#0d181c'],[1,'#0a1215']])q.addColorStop(a,k);x.fillStyle=q;x.fillRect(0,0,16,256);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapT=T.ClampToEdgeWrapping;
 const em=std({map:t,emissiveMap:t,emissive:'#fff',emissiveIntensity:2.2,roughness:.08});const e=[-1,1].map(s=>{const g=new T.Group();g.position.set(s*.066,1.6,.076);G.add(g);const b=add(g,new T.SphereGeometry(1,40,28),em);b.castShadow=false;b.scale.setScalar(.044);b.rotation.x=Math.PI/2;return g});
 const sl=std({color:'#5c4c1e',roughness:.5,bumpMap:pores,bumpScale:.9},.15,'1.2,1.2,1.2'),arms=[-1,1].map((s,i)=>{const a=limb(G,sl,.33,.33,sl,.07,.062,!i,{inv:1,hs:1.3});a.hd.geometry=GEO.c_hand;a.hd.material=sk;return a});return{G,e,arms,sh:[V(-.17,1.27,0),V(.17,1.27,0)]}}

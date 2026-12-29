// Lina et M. Albin : chaque personnage a ses propres formes (mesh_LINA, mesh_ALBIN), ils peuvent jouer dans la même scène.
import * as T from 'three';
import {V} from './models.js';
import {loadGeo,HM,eyes,mouth,limb,skin,inner,add,cloth,knit,hairM2,std,GEO,surf,MT} from './m2.js';
const BASE='n_head n_hair n_fib n_fly n_browL n_browR n_coll n_coat n_lap'.split(' ');
export async function perso(nom){const old=globalThis.MESH;if(!GEO.hand){globalThis.MESH='mesh';await loadGeo(['hand'])}
 const D=globalThis.MESH='mesh_'+nom,J=await(await fetch(D+'/style.json')).json(),X=J.X,vieux=X.tenue=='manteau',P=vieux?[...BASE,'n_bean','n_band','n_plume','n_mous','n_barbe','n_bow']:BASE;await loadGeo(P);const Q={};for(const n of P){Q[n]=GEO[n];delete GEO[n]}const face=await(await fetch(D+'/n_face.json')).json();globalThis.MESH=old;
 const{E,R,MY}=J,G=new T.Group(),B=new T.Group(),H=new T.Group();G.add(B,H);H.position.y=1.02;
 const U={M:{value:new T.Vector4(0,1,.001,0)},E:{value:new T.Vector4(E[0],E[1],R*.92,0)},L:{value:new T.Vector4()},S:{value:new T.Vector2()},W:{value:new T.Vector3()}};
 const M=(c,o)=>MT.laine?surf(c,o):c,LA={t:'laine',s:vieux?2.6:3.4,b:vieux?.0011:.0007,r:[0,.15],c:vieux?.75:.4,wc:vieux?'#e6c79a':'#ff9c84',wr:1,wa:.12,ea:.2,da:.6,dc:vieux?'#2a1808':'#3a0c08'},FI={t:'fil',s:3.4,b:.0008,r:[0,.1],c:.5,wc:'#fff3d6',wr:1,wa:.08,ea:.08,da:.5,dc:'#4a3a24'};
 const wool=M(std({vertexColors:true,roughness:.92},.22,'1.2,1.2,1.2'),LA);add(B,Q.n_coat,wool);add(B,Q.n_lap,wool);add(B,Q.n_coll,M(std({vertexColors:true,roughness:.8},.2),FI));
 let chapeau=null,barbe=null;if(vieux){const sat=std({vertexColors:true,roughness:.42},.15);add(B,Q.n_bow,sat);chapeau=new T.Group();H.add(chapeau);chapeau.position.set(0,-.034,.004);chapeau.rotation.x=.03;add(chapeau,Q.n_bean,M(std({vertexColors:true,roughness:.95},.25,'1.2,1.3,1.4'),{...LA,s:4,b:.0006,c:.35,wc:'#c9566a',dc:'#1c060a'}));add(chapeau,Q.n_band,sat);add(chapeau,Q.n_plume,std({vertexColors:true,roughness:.6,side:T.DoubleSide},.3));}
 add(H,Q.n_head,M(skin(U),{t:'peau',s:7,b:vieux?.0006:.00042,r:[-.02,.5],c:.16,wc:vieux?'#b9604c':'#a8513a',wr:.5,wa:.1,ea:0,da:0}));{const q=add(H,Q.n_head,inner(U));q.scale.setScalar(.94);q.position.y=MY*.12;q.castShadow=q.receiveShadow=false}
 const h=hairM2(U),h0=hairM2();add(H,Q.n_hair,hairM2(U));add(H,Q.n_fib,h).castShadow=false;add(H,Q.n_fly,h).castShadow=false;if(vieux){add(H,Q.n_mous,h0).castShadow=false;barbe=add(H,Q.n_barbe,h0);barbe.castShadow=false}
 const ey=eyes(H,U,face,E,R,X.iris,{wing:X.wing,lash:X.lash,lc:vieux?'#7d5a4c':'#1a0c0a'});
 const br=[-1,1].map(s=>{const g=new T.Group();g.position.set(s*E[0],J.by,.165);H.add(g);add(g,s<0?Q.n_browL:Q.n_browR,h0);return g});
 const m0=mouth(H,face,U,MY,X.mw,X.lip,{lu:1.25*X.lips,ll:1.6*X.lips}),mo={set(a,b,c){m0.set(a,b,c);if(barbe){barbe.position.y=-U.M.value.z*.8;barbe.position.z=-U.M.value.z*.1}}};
 if(vieux){const btn=std({color:'#4a2c18',roughness:.35},.1);for(const y of[.73,.6,.47]){const b=add(B,new T.SphereGeometry(1,20,12),btn);b.position.set(.02,y,.155+(.73-y)*.13);b.scale.set(.017,.017,.008)}}
 const lin=c=>new T.Color(c),sl=M(std({color:J.coat,roughness:.92},.22,'1.2,1.2,1.2'),{...LA,ea:0,da:0}),cu=M(std({color:J.lap,roughness:.92},.22,'1.2,1.2,1.2'),{...LA,ea:0,da:0});
 const arms=[-1,1].map((s,i)=>{const a=limb(G,sl,.215,.205,cu,.058,.047,!i,{inv:1,u:7,v:15,hs:.98});if(!vieux){const k=lin('#cf9068'),b=lin('#eba888');a.hd.material.color.setRGB(k.r/b.r,k.g/b.g,k.b/b.b)}return a});
 const visage=f=>{const u={open:.86,low:0,lx:0,ly:0,bi:-.12,bh:0,smile:.3,talk:0,wide:0,...f};ey.inv.value.copy(H.matrixWorld).invert();ey.set(u.lx,u.ly,u.open,u.low,u.bi<0?0:-u.bi*.25);br.forEach((g,k)=>{const s=k?1:-1;g.rotation.z=s*u.bi*.55;g.position.y=J.by+u.bh-Math.max(0,u.bi)*.012});mo.set(u.talk,u.wide,u.smile);U.S.value.x=Math.max(0,u.smile)};
 return{nom,J,U,G,B,H,ey,br,mo,arms,chapeau,visage,sh:[V(-.165,.86,0),V(.165,.86,0)],h0:1.02}}

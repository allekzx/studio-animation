import * as T from 'three';
import {V,tex} from './models.js';
import {FG,std,stdBG,GEO} from './m2.js';
import {loadNora,nora,noye,SJ} from './nora.js';
import {loadPhare,room,stairs,outside,glow} from './phare.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
await document.fonts.load('700 60px Poppins');await loadNora();await loadPhare();
const TL=await(await fetch('tl.json')).json(),e=TL.ev,L=Object.fromEntries(TL.lines.map(l=>[l.id,l]));
const K=+(new URLSearchParams(location.search).get('k')||1);
const glc=document.createElement('canvas');const r=new T.WebGLRenderer({canvas:glc,antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(1080*K,1920*K,false);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.08;
const sc=new T.Scene();// reflets : la vraie pièce en miniature (lampe chaude, fenêtres bleues), pas un studio photo
const ENV=(()=>{const e=new T.Scene(),B=(c,k)=>new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(k),side:T.DoubleSide});e.add(new T.Mesh(new T.BoxGeometry(10,7,10),new T.MeshBasicMaterial({color:'#0c1a20',side:T.BackSide})));const P=(w,h,x,y,z,m)=>{const q=new T.Mesh(new T.PlaneGeometry(w,h),m);q.position.set(x,y,z);q.lookAt(0,0,0);e.add(q)};P(1.7,2.3,-2.7,1.2,4.2,B('#ffc070',16));P(3,.5,-2.7,-.6,4.3,B('#ff9a40',3));for(const x of[-2.6,-1.2,.2])P(1.1,2.2,x,.9,-4.7,B('#5f93c8',2.6));for(const x of[.6,2.2,3.6])P(1.2,2.2,x,.9,4.7,B('#5f93c8',2.2));P(9,9,0,-3.3,0,B('#3a2414',.7));return new T.PMREMGenerator(r).fromScene(e,.02).texture})();const cam=new T.PerspectiveCamera(30,9/16,.05,90);
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=x=>{x=cl(x);return x*x*(3-2*x)},eo=x=>1-(1-cl(x))**3,mix=(a,b,k)=>a+(b-a)*k;
const pulse=(t,a,b,f=.15)=>ss((t-a)/f)*(1-ss((t-b)/f));
const o=document.getElementById('o'),g=o.getContext('2d',{willReadFrequently:false});
// ================= monde
const RM=room(sc),ST=stairs(sc),EX=outside(sc);
const A=nora(),C=noye('C');sc.add(A.G,C.G);C.arms.forEach(a=>a.hd.scale.multiplyScalar(1.0));
const LP=RM.LN.g.position.clone(),A0=Math.atan2(-LP.x,-LP.z);   // direction lentille -> Nora
// une seule lampe : "cle" (lueur constante de la lentille) + "faisceau" qui tourne, tous deux partent de la lentille
const spot=(c,ang,pen,sh)=>{const l=new T.SpotLight(c,0,14,ang,pen,1.6);if(sh){l.castShadow=true;l.shadow.mapSize.set(1536,1536);l.shadow.camera.near=.6;l.shadow.camera.far=9;l.shadow.radius=6;l.shadow.bias=-.0006;l.shadow.normalBias=.012}sc.add(l,l.target);return l};
const key=spot('#ffc98c',.62,.8,1),beam=spot('#ffe2ad',.46,.95,1);key.position.copy(LP);beam.position.copy(LP);key.target.position.set(.1,1.0,-.3);
const moon=new T.DirectionalLight('#7fb0e6',0);moon.position.set(-2.2,3.2,-3);moon.target.position.set(0,1,0);sc.add(moon,moon.target);
const hemi=new T.HemisphereLight('#6f93bd','#2a2430',.5);sc.add(hemi);
const moonF=new T.DirectionalLight('#a4c6ee',0);moonF.position.set(1.7,2.7,3.4);moonF.target.position.set(0,1.1,0);sc.add(moonF,moonF.target);
const eyeL=spot('#ffd694',.95,.7,0);eyeL.position.set(0,1.8,-.27);eyeL.target.position.set(0,.6,.12);const eg=[glow(.42,0),glow(.42,0)];eg.forEach(g=>{g.userData.fg=1;g.material.depthTest=false;sc.add(g)});
const slamp=spot('#ffdca2',.55,.9,1);slamp.position.set(59.9,3.1,.75);
{const seen=new Set();sc.traverse(o=>{const m=o.material;if(m&&m.isMeshStandardMaterial&&!seen.has(m)){seen.add(m);if(m.roughness<.36||m.metalness>.25||(m.envMapIntensity||1)>1.25){m.envMap=ENV;m.envMapIntensity=.5*(m.envMapIntensity||1)}}})}
const envM=[];sc.traverse(o=>{const m=o.material;if(m&&m.envMap&&!envM.some(q=>q.m===m))envM.push({m,i:m.envMapIntensity})});
const HAT=new T.Group();HAT.userData.fg=1;{const m=A.H.children.find(o=>o.geometry===GEO.n_bean),q=new T.Mesh(m.geometry,m.material);q.castShadow=q.receiveShadow=true;q.position.set(0,-.445,.035);const h=new T.Group();h.add(q);h.position.set(-.13,.672,.46);h.rotation.set(.2,.5,.05);h.scale.setScalar(.92);HAT.add(h)}sc.add(HAT);
// ================= horloge de la lumière : un tour toutes les TL.tour secondes, face à Nora à e.pas1
const W=2*Math.PI/TL.tour,phi=t=>W*(t-e.pas1);
const wrap=a=>((a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
const on=t=>t<e.noir?1:t>=e.retour?ss((t-e.retour)/.16):Math.exp(-(t-e.noir)*9);
const VOID=t=>ss((t-e.retour+.95)/.12)*(1-ss((t-e.retour)/.05)),GONE=t=>t>e.retour-.6;               // extinction
const toN=t=>wrap(phi(t)),pass=t=>Math.exp(-((toN(t)/.42)**2))*on(t);   // passage sur Nora
const T1=()=>L.r1.start+1.25,BOLT=t=>{const q=t-T1();return q<0?0:q<.07?1:q<.13?.25:q<.2?.95:Math.max(0,.8*Math.exp(-(q-.2)*6))};
// ================= plans : [début, cam, regard, fov, poussée, options]
const l0=(id,d)=>L[id].start-d,l1=(id,d)=>L[id].end+d;
const MED=[[.16,1.42,3.05],[.06,1.1,0],33],CUN=[[.12,1.38,2.6],[.0,1.23,0],25],RAD=[[.1,1.12,1.72],[.46,.86,.36],27];
const SH=[
[0,[59.93,.92,1.08],[60.74,-.62,-.02],47,0,{set:'esc',hook:1,to:[[59.97,.8,1.02],[60.72,-.42,.12]]}],
[e.flash+.72,[-3.6,.95,19.5],[0,3.9,0],40,0,{set:'ext',to:[[2.3,4.9,11.6],[0,5.6,0]]}],
[l0('n1',.55),...MED,.22],
[l0('r2',.2),...RAD,.16],
[l0('n2',.55),...CUN,.16],
[l0('r3',.3),...RAD,.24],
[l1('r3',-.25),...CUN,.1],
[e.pas1+.55,[-.55,1.5,3.15],[.3,1.14,-.5],35,.25],
[l0('n3',.25),[1.66,1.42,.12],[.0,1.23,-.02],36,.12],
[e.esc,[59.98,1.55,.98],[60.6,.12,-.42],57,0,{set:'esc',to:[[60.02,1.5,.86],[60.6,.14,-.42]]}],
[e.escfin,[-.35,1.5,.05],[-1.35,1.74,2.55],38,0,{set:'lens',to:[[.1,1.82,.45],[-1.35,1.74,2.55]]}],
[l0('r5',.35),...CUN,.3],
[e.porte-.55,[.2,1.3,-.35],[.7,1.03,-1.57],27,0,{set:'porte',to:[[.42,1.12,-.62],[.67,1.02,-1.57]]}],
[e.levier-.75,[-.62,1.38,2.55],[-.14,1.0,.1],33,.12],
[e.noir+2.0,[-.32,1.46,3.95],[.2,1.2,0],32,0,{to:[[-.1,1.44,3.1],[.13,1.22,0]]}],
[1e9]];
// ================= jeu de Nora. gy/gp : où elle regarde (monde) ; hw : tête (monde) ; g : corps (monde). Ressorts : yeux > tête > corps
const REST=()=>[V(-.17,.722,.335),V(.2,.722,.335)],
// orientation d'une main : où pointent les doigts (f), vers où regarde la paume (p). En quaternion : le poignet prend toujours le chemin court.
 ORI=(f,p)=>{const y=f.clone().normalize().negate(),z=p.clone().addScaledVector(y,-p.dot(y)).normalize(),x=y.clone().cross(z);return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z)).toArray()},
 FLAT=ORI(V(0,0,1),V(0,-1,0)),TOP=ORI(V(0,-.22,1),V(0,-1,-.22)),
 WB=(v,g=.83)=>v.clone().applyAxisAngle(V(0,1,0),g),                    // repère du corps tourné vers la porte
 COEUR=WB(V(.02,.87,.2)),QC=ORI(WB(V(.82,.5,.12)),WB(V(.1,0,-1)));   // main sur la poitrine
const YR=.62,YC=-.48,YD=2.45;                                  // radio, lentille, porte
const knob=th=>V(-.34,.659+.088+.196*Math.cos(th),.36+.196*Math.sin(th)),TH0=.38,TH1=-.85;
const grip=th=>knob(th).add(V(0,.008,-.07));
function pose(t){const z={open:.88,low:.1,bi:-.1,bh:0,smile:0,gy:0,gp:0,hw:0,hx:.02,hz:0,g:0,lean:0};let h=REST(),q=[FLAT,FLAT];
 const lk=(y,p,k=.75,b=.28)=>{z.gy=y;z.gp=p;z.hw=y*k;z.g=y*b};
 if(t<l0('r2',.2)){const s=t>l0('n1',.35);lk(YR,s?-.12:-.3);z.hx=s?.03:.12;z.bi=s?.12:0;z.open=.82;if(t>l1('n1',-.7))lk(.12,.05);if(t>l0('n1',0)&&t<l1('n1',.1)){h[1]=V(.23,.81,.35);q[1]=ORI(V(.3,.5,.8),V(.25,-.8,.6))}}
 else if(t<l0('n2',.55)){lk(YR,-.3);z.hx=.1;z.open=.8;z.bi=.15}
 else if(t<l0('r3',.3)){lk(YR,-.22);z.hx=.06;z.hz=-.07;z.bi=-.12;z.bh=.004;z.open=.92;z.lean=.05}
 else if(t<l1('r3',.0)){lk(YR,-.25);z.hx=.07;z.hz=-.05;z.open=.92;z.bi=-.15}
 else if(t<e.pas1+.12){z.open=1.0;z.low=0;z.bi=-.28;z.bh=.008;lk(.25,-.05,.6,.15);z.smile=-.3}
 else if(t<l0('n3',.25)){const k=t-e.pas1;lk(YD,.0,.72,.33);z.open=1.05;z.low=0;z.bi=-.35;z.bh=.01;z.smile=-.5;z.lean=-.03;h[0]=COEUR;q[0]=QC}
 else if(t<e.escfin){const s=t>l0('n3',.05)&&t<l1('n3',.1);lk(YD,s?.02:.0,.74,.36);z.open=.96;z.bi=-.3;z.smile=-.4;z.hx=-.02;h[0]=COEUR;q[0]=QC}
 else if(t<l0('r5',.35)){lk(YC,.25,.7,.2)}
 else if(t<l0('n5',.25)){const u=t<l1('r5',-.5);lk(u?YR:YC,u?-.2:.22,.7,.2);z.open=u?.9:1.02;z.bi=u?-.05:-.3;z.bh=u?0:.012;z.smile=-.4;if(!u)z.low=0}
 else if(t<e.porte-.55){lk(YR,-.2);z.open=1;z.bi=-.36;z.smile=-.5;z.hx=.04}
 else if(t<e.levier-.55){lk(YD,-.05,.72,.33);z.open=1.06;z.low=0;z.bi=-.35;z.bh=.012;z.smile=-.7;h[0]=COEUR;q[0]=QC}
 else if(t<e.noir+.35){lk(-.42,-.62,.8,.12);z.hx=.2;z.open=.82;z.bi=.22;z.smile=-.6;z.lean=.07;const u=ss((t-e.levier)/(e.noir-e.levier));h[0]=grip(mix(TH0,TH1,u));if(t<e.levier-.32)h[0].add(V(.03,.07,.03));q[0]=TOP}
 else{const k=t-e.noir;lk(0,.04,.8,.2);z.open=.98;z.low=0;z.bi=-.34;z.smile=-.4;h[0]=grip(TH1);q[0]=TOP;
  if(k>1.1)lk(.35,.0,.7,.12);if(k>2.2)lk(-.3,.02,.7,.1);if(k>3.3)lk(.05,.02);
  if(k>1.45){h[0]=grip(TH1).add(V(.07,.07,.06));q[0]=FLAT}if(k>1.72){h[0]=REST()[0];q[0]=FLAT}
  if(t>l0('n4',.2)&&t<l1('n4',.6)){z.hz=.05;z.bi=-.4;lk(YR,-.2,.6,.15)}
  if(t>=l1('n4',.6)){lk(.04,.02);z.open=.86;z.bi=-.24;z.smile=.1}
  if(t>e.yeux+.7){z.open=1;z.bi=-.36;z.smile=-.4;lk(.0,.02)}
  if(t>L.r6.start+.1){z.open=1.14;z.low=0;z.bh=.02;z.bi=-.55;z.smile=-.9;lk(.0,.0);z.gy=t>e.carton+.3?.5:0;z.gp=t>e.carton+.3?.35:0;z.lean=.02;h=[V(-.17,.722,.335),V(.2,.722,.335)]}}
 return{f:[z.open,z.low,z.gy,z.gp,z.bi,z.bh,z.smile,z.hw,z.hx,z.hz,z.g,z.lean],h,r:q}}
function bake(fn,lead=.05){const HZ=240,sub=8,out=[],FQ=[8,6,7,7,4.2,4.2,4.5,2.1,2.4,2.0,1.15,1.1],ZT=[.95,.95,1,1,.7,.7,.85,.78,.75,.7,.95,.95],nf=12;let x=null,v=null;
 for(let n=0;n<TL.N;n++){for(let q=0;q<sub;q++){const p=fn(Math.min(TL.dur-.001,n/30+q/HZ+lead)),tg=[...p.f,...p.h[0].toArray(),...p.h[1].toArray(),...p.r[0],...p.r[1]];if(x)for(const o of[18,22]){let d=0;for(let i=0;i<4;i++)d+=tg[o+i]*x[o+i];if(d<0)for(let i=0;i<4;i++)tg[o+i]*=-1}
  if(!x){x=tg.slice();v=x.map(()=>0)}for(let i=0;i<x.length;i++){const w=6.2832*(i<nf?FQ[i]:2.3),z=i<nf?ZT[i]:.88;v[i]+=(w*w*(tg[i]-x[i])-2*z*w*v[i])/HZ;x[i]+=v[i]/HZ}}out.push({x:x.slice(),v:v.slice()})}return out}
const BA=bake(pose);
// cheveux : pendule amorti entraîné par la rotation réelle de la tête
const HAIR=(()=>{let a=0,va=0,b=0,vb=0,out=[];for(let n=0;n<TL.N;n++){const q=BA[n],y=q.v[7],p=q.v[8];for(let k=0;k<8;k++){const h=1/240,w=6.2832*1.9;va+=(w*w*(-y*.022-a)-2*.32*w*va)*h;a+=va*h;vb+=(w*w*(p*.02-b)-2*.32*w*vb)*h;b+=vb*h}out.push([cl(a,-.045,.045),cl(b,-.02,.03)])}return out})();
for(const w of['N','R']){let a=0,b=0;const E=TL.EN[w];TL.EN[w]=E.map(([o,c],i)=>{const nx=E[Math.min(TL.N-1,i+1)],o2=(o*2+nx[0])/3;a+=(o2-a)*(o2>a?.7:.42);b+=(c-b)*.4;return[a,b]})}
// clignements : placés sur les grands mouvements de tête, comme en vrai
const BL=[l0('n1',.5),l1('n1',.5),l1('r2',.4),l1('n2',.6),e.pas1+.18,l1('n3',.45),l0('r5',-.6),l1('r5',.1),e.levier-.6,e.noir+1.15,e.noir+2.3,l1('n4',.7),e.yeux+1.1];
// ================= dessin
let CAMZ=1,CAMS=[0,0],last={};const seg=t=>SH.findIndex((s,k)=>t>=s[0]&&t<SH[k+1][0]);
const at0=(n)=>BA[Math.max(0,Math.min(TL.N-1,n))];
function draw(t30){const t=t30,n=Math.round(t*30),i=seg(t),s=SH[i],o5=s[5]||{},set=o5.set||'nora',end=Math.min(SH[i+1][0],TL.dur),u=(t-s[0])/(end-s[0]);
 const at=V(...s[2]),cp=V(...s[1]),off=set=='ext'?V(0,0,-200):V(0,0,0);{const m=o5.to;if(m){const k=set=='ext'?1-(1-u)**2.2:ss(u)*.6+u*.4;cp.lerp(V(...m[0]),k);at.lerp(V(...m[1]),k)}}cp.add(off);at.add(off);const dist=cp.distanceTo(at);
 const px=960/(Math.tan(s[3]*Math.PI/360)*dist);let sk=0;for(const[k,a]of[[e.flash,.011],[e.porte,.006],[e.noir,.012],[L.r6.start,.012]])if(t>=k)sk+=a*Math.exp(-(t-k)*7);sk*=px;CAMZ=dist/(dist-s[4]*u)*(1+sk/480);CAMS=[Math.sin(t*71)*sk+Math.sin(t*.9)*3,Math.cos(t*63)*sk+Math.cos(t*.7)*3];
 cam.position.copy(cp);cam.fov=s[3];cam.updateProjectionMatrix();cam.lookAt(at);
 const o_=on(t),dk=1-o_,ps=pass(t),inR=set!='ext'&&set!='esc';
 RM.G.visible=inR;RM.FGG.visible=inR&&set!='lens'&&set!='porte';ST.G.visible=set=='esc';EX.G.visible=set=='ext';A.G.visible=inR&&set!='lens'&&set!='porte'&&!GONE(t);HAT.visible=inR&&GONE(t);RM.bk.visible=!GONE(t);RM.leaf.rotation.y=set=='nora'&&t>e.yeux?1.02*ss((t-e.yeux)/2.6)+.012*Math.sin(t*1.3):0;
 // ----- lumière
 const dir=A0+phi(t);RM.LN.rot.rotation.y=dir;RM.cone.rotation.y=dir;RM.cone.visible=o_>.02&&inR;RM.cone.material.uniforms.o.value=.34*o_;RM.LN.bulb.material.color.set('#fff4d8').multiplyScalar(Math.max(.03,o_));RM.LN.gl.material.opacity=(set=='lens'?.55+.4*Math.exp(-((wrap(dir-Math.PI*.848)/.5)**2)):.9)*o_;RM.LN.glass.emissiveIntensity=.34*o_+.012;
 beam.target.position.set(LP.x+Math.sin(dir)*3,LP.y-.75,LP.z+Math.cos(dir)*3);
 key.intensity=inR?15*o_:0;beam.intensity=inR?25*o_:0;key.visible=key.intensity>.05;beam.visible=beam.intensity>.05&&Math.abs(toN(t))<1.25||set=='lens'&&o_>.05;
 const side=i==8;moon.intensity=set=='ext'?.75:set=='esc'?0:side?1.9:.28+.8*dk;moonF.intensity=side?.5:inR?mix(.12,1.15,dk):0;moon.position.set(...(set=='ext'?[-8,9,-190]:side?[1.5,2.7,-2.4]:[-2.2,3.2,-3]));moon.target.position.set(0,1,set=='ext'?-200:0);
 hemi.intensity=set=='ext'?.95:set=='esc'?.75:side?.95:mix(.55,.5,dk);r.toneMappingExposure=mix(1.08,1.3,dk);const ek=set=='ext'?1:mix(1,.16,dk);for(const q of envM)q.m.envMapIntensity=q.i*ek*(set=='esc'?.25:1);
 // ----- extérieur
 const lt=set=='ext'?BOLT(t):0;EX.bolt(lt);if(set=='ext'){hemi.intensity+=2.6*lt;moon.intensity+=2.2*lt;EX.tick(t);EX.L.rotation.y=dir+1.2;const f=Math.exp(-((wrap(dir+1.2)/.45)**2));EX.gl.scale.setScalar(4.2+7*f);EX.gl.material.opacity=.75+.25*f}
 // ----- escalier : la créature n'avance que dans le noir, figée quand la lumière passe
 let creat=false;slamp.visible=set=='esc';
 if(o5.hook){const q=t-e.flash,p=q<0?Math.max(.3+.12*Math.sin(t*31)*Math.sin(t*13),ss((q+.12)/.1)):Math.exp(-Math.max(0,q-.42)*7);slamp.intensity=60*p*(q<.05&&q>-.06?1.6:1);slamp.target.position.set(60.7,.7,-.1);const a=3.6*ST.A;C.G.position.set(60+Math.sin(a)*.7,-.72-.12*(1-ss((q+.3)/.5)),Math.cos(a)*.7-.05);C.G.rotation.set(.06,Math.atan2(cp.x-C.G.position.x,cp.z-C.G.position.z),.05*Math.sin(t*9)*(q>0));C.em.emissiveIntensity=2.2*ss((q+.05)/.12);C.em.color.setScalar(.6);C.pz=0}
 else if(set=='esc'){const q=toN(t),p=Math.exp(-((q/.5)**2));slamp.intensity=46*p;slamp.target.position.set(60+Math.sin(q*1.6+2.1)*.95,-1.2,Math.cos(q*1.6+2.1)*.95);const k=Math.round((t-e.pas1)/TL.tour)-Math.ceil((e.esc-e.pas1)/TL.tour);
  if(false){const st=[0,5.95,4.9,4.9][Math.min(3,k)],a=st*ST.A;C.G.position.set(60+Math.sin(a)*.74,-Math.ceil(st)*ST.H+.0,Math.cos(a)*.74);C.G.rotation.set(0,Math.atan2(cp.x-C.G.position.x,cp.z-C.G.position.z),0);C.em.emissiveIntensity=0;C.em.color.setScalar(.25);C.pz=0}}
 if(set=='esc'){const T0=[-1,-1,.05,.3,.54,.75,.93,1.1,1.26],k=Math.round((t-e.pas1)/TL.tour)-Math.ceil((e.esc-e.pas1)/TL.tour),seen=o5.hook?0:k<=0?0:k==1?4:8;ST.prints.forEach((m,i)=>{const v=o5.hook?cl((t-T0[i])/.05):i<seen?1:0;m.material.opacity=.8*v;m.visible=v>.01});ST.hands.forEach((m,i)=>{const v=!o5.hook&&k>=1+i?1:0;m.material.opacity=.9*v;m.visible=v>0})}
 if(set=='ext')EX.wins.forEach((w,i)=>w.material.color.set(t>T1()+(i?1.55:.35)?'#0c0f12':'#e8a850'));
 // ----- salle dans le noir : la créature est derrière Nora
 const ey=ss((t-e.yeux)/.9)*(1-.9*pulse(t,e.yeux+1.75,e.yeux+1.83,.05));
 if(set=='nora'&&t>e.noir+2.0){C.G.position.set(.03,.02*Math.sin(t*1.1)-.02,-.62);C.G.rotation.set(.1*ss((t-L.r6.start+.6)/1.2),.03*Math.sin(t*.7),0);C.em.emissiveIntensity=2.4*ey;C.em.color.setScalar(.6);C.pz=1}
 if(false){C.G.position.set(-.62,6.28,-199.15);C.G.rotation.set(0,.2,0);C.em.emissiveIntensity=0;C.em.color.setScalar(.1);C.pz=2}
 C.G.visible=creat;eyeL.intensity=0;eg.forEach(g=>g.visible=false);
 if(creat){{const k=C.pz===2?.5:1;C.G.scale.set(.78*k,1.22*k,.8*k)}C.e.forEach(q=>q.scale.setScalar(1.12));C.G.updateMatrixWorld(true);const inv=C.G.matrixWorld.clone().invert(),hs=C.pz===1?ss((t-L.r6.start+.1)/1.15):0;
  C.arms.forEach((a,k)=>{const sd=k?1:-1;const low=V(sd*.24,.62,.16),hit=V(sd*(.215-.05*hs),1.1-.062*hs,-.035).applyMatrix4(inv);const tg=C.pz===1?low.lerp(hit,hs):k?V(.3,1.0,.3):V(-.22,.72,.18);a.set(C.sh[k],tg,V(sd*1,.35,-.7),C.pz===1?[1.9,0,3.1416-sd*.1]:null,C.pz===1?hs*.95:0)});
  if(C.pz===1&&ey>0){eyeL.intensity=5*ey;eg.forEach((g,k)=>{const p=V((k?1:-1)*.066,1.6,.135).applyMatrix4(C.G.matrixWorld);g.position.copy(p);g.visible=true;g.material.opacity=.75*ey})}}
 // ----- Nora
 const bn=at0(n),x=bn.x,en=TL.EN.N[Math.min(TL.N-1,n)],[open,low,gy,gp,bi,bh,sm,hw,hx,hz,gw,lean]=x;
 let bl=1;for(const b of BL)bl=Math.min(bl,cl(Math.abs(t-b)/.09));bl=ss(bl);
 const fear=t>e.noir?1:t>e.pas1?.5:0,br=Math.sin(t*(2.1+fear*1.1))*(.006+.005*fear),tr=fear*.0022*Math.sin(t*47)*(t>e.noir?1:.4);
 A.G.position.set(0,0,0);A.G.rotation.set(0,gw,0);A.B.rotation.set(lean,0,0);A.B.scale.set(1,1+br,1+br*1.5);
 const hr=cl(hw-gw,-1.12,1.12),bob=en[0]*.04,neck=V(0,A.h0*(1+br),0).applyEuler(new T.Euler(lean,0,0));A.H.position.copy(neck);A.H.rotation.set(hx-bob+lean*.4+.01*Math.sin(t*1.6),hr+.01*Math.sin(t*1.2)+tr,hz+.012*Math.sin(t*.9)+hr*-.05,'YXZ');
 {const w=HAIR[Math.min(TL.N-1,n)].slice(),bz=pulse(t,L.r6.start-.25,L.r6.end+.5,.3);w[0]+=bz*(.026+.012*Math.sin(t*23));w[1]+=bz*(.03+.01*Math.sin(t*17));A.U.W.value.set(w[0]*Math.cos(0)-Math.sin(hz)*.05,Math.abs(w[0])*.25,w[1]-Math.max(0,hx)*-.02)}
 A.G.updateMatrixWorld(true);A.ey.inv.value.copy(A.H.matrixWorld).invert();
 {const sac=.035*Math.sin(Math.floor(t*1.9)*12.9),lx=cl((gy-gw-hr)/.62+sac,-1,1),ly=cl((gp+hx)/.55+sac*.4,-.9,.9);A.ey.set(lx,ly,Math.min(1.12,open*1.02)*bl,Math.max(0,low)+Math.max(0,sm)*.35,bi*.5);A.U.S.value.set(Math.max(0,sm)+en[0]*.22,0);
  A.br.forEach((b,k)=>{const sd=k?1:-1;b.rotation.z=sd*bi*.8;b.position.set(sd*(SJ.E[0]-Math.max(0,bi)*.012),SJ.by+bh*1.5+en[0]*.007-(1-bl)*.005,.168)});A.mo.set(Math.min(1,en[0]*1.18),en[1],sm*1.25)}
 // mains : cibles fixes dans la pièce, converties dans le repère du corps -> elles restent posées
 const inv=A.G.matrixWorld.clone().invert(),HD=[V(x[12],x[13],x[14]),V(x[15],x[16],x[17])];A.arms.forEach((m,k)=>{const sh=A.sh[k].clone().multiply(V(1,1+br,1)).applyEuler(new T.Euler(lean,0,0)),p=HD[k].clone().applyMatrix4(inv);m.set(sh,p,V(k?.8:-.8,-.35,-.6),[0,0,0],1);
  const o=18+k*4,wq=new T.Quaternion(x[o],x[o+1],x[o+2],x[o+3]).normalize(),gq=new T.Quaternion().setFromEuler(new T.Euler(0,gw,0)).invert();m.h.quaternion.copy(gq.multiply(wq))});
 // levier : il suit la main réelle pendant le geste
 {const h=HD[0].clone().sub(V(0,.008,-.07));let th=t<e.levier?TH0:t>e.retour-.5?TH0:t>e.noir+.25?TH1:cl(Math.atan2(h.z-.36,h.y-.747),TH1,TH0);RM.lv.rotation.x=th}
 // radio : aiguille et voyant suivent la voix
 {const v=TL.EN.R[Math.min(TL.N-1,n)][0]*(t<e.noir||t>e.retour?1:0),spk=TL.lines.some(l=>l.who=='R'&&t>l.start-.12&&t<l.end+.12)&&t<e.noir+1;RM.nd.position.x=.085-.045+.09*v+.004*Math.sin(t*9);RM.led.material.color.set(spk?'#ff4a28':'#3a0d08');RM.lg.material.opacity=spk?.8:0;RM.dm.color.setScalar(t<e.noir||t>e.retour?1:.38)}
 {const q=t-e.porte;RM.hd.rotation.z=set=='porte'?-.62*(ss(q/.45)-ss((q-.75)/.12)*.85+ss((q-1.0)/.3)*.85)+.03*Math.sin(t*40)*pulse(t,e.porte+.3,e.porte+1.3):0}
 RM.rm.map.offset.y=(t*.16)%1;
 // ----- rendu : fond (flou) puis premier plan net
 const w=glc.width,h=glc.height,one=set=='ext'||set=='esc'||set=='lens'||set=='porte';sc.updateMatrixWorld(true);A.ey.inv.value.copy(A.H.matrixWorld).invert();
 const move=Math.abs(toN(t))<1.3&&o_>.03,nb=one||last.i!==i||last.n===undefined||n!==last.n+1||move||n%3==0||Math.abs(t-e.noir)<.8||creat;
 if(nb){const f=one?1:.5;if(!one)for(const m of FG){m.colorWrite=false;m.depthWrite=false}r.setClearColor('#070b12',1);r.setViewport(0,0,w*f,h*f);const hg=eg.map(g=>g.visible);if(!one)eg.forEach(g=>g.visible=false);r.shadowMap.autoUpdate=true;r.render(sc,cam);if(!one){for(const m of FG){m.colorWrite=true;m.depthWrite=true}eg.forEach((g,k)=>g.visible=hg[k])}
  if(one)pg.drawImage(glc,0,0,1080,1920);else{bx.drawImage(glc,0,h*(1-f),w*f,h*f,0,0,540,960);bb.filter='blur(3.6px)';bb.drawImage(bc,-5,-9,550,978);bb.filter='none';pg.drawImage(b2,0,0,1080,1920)}}
 fgx.clearRect(0,0,1080,1920);if(!one){const hid=[];for(const o of sc.children)if(o.visible&&!o.isLight&&!isFG(o)){o.visible=false;hid.push(o)}r.shadowMap.autoUpdate=false;
  // le décor caché garde les ombres calculées avec lui
  r.setClearColor('#000000',0);r.setViewport(0,0,w,h);r.render(sc,cam);fgx.drawImage(glc,0,0,1080,1920);for(const o of hid)o.visible=true}
 last={i,n};compose(i,t,set,ps,dk)}
const isFG=o=>o===A.G||o===C.G||o.userData.fg;
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};const pc=mk(1080,1920),pg=pc.getContext('2d'),fc=mk(1080,1920),fgx=fc.getContext('2d');pg.imageSmoothingQuality=fgx.imageSmoothingQuality='high';const bc=mk(540,960),b2=mk(540,960),bx=bc.getContext('2d'),bb=b2.getContext('2d');
const vg=mk(270,480);{const c=vg.getContext('2d'),q=c.createRadialGradient(135,220,95,135,235,320);q.addColorStop(0,'rgba(2,5,12,0)');q.addColorStop(1,'rgba(2,5,12,.72)');c.fillStyle=q;c.fillRect(0,0,270,480)}
const bm=mk(216,384),bmx=bm.getContext('2d'),bm2=mk(216,384),bm2x=bm2.getContext('2d');let ds=9;const dr=()=>{ds=(ds*16807)%2147483647;return ds/2147483647};const DU=Array.from({length:90},()=>[dr()*1160,dr()*2000,3+dr()**3*26,dr()*2-1,.3+dr(),.25+dr()*.75]);const DT=mk(64,64);{const c=DT.getContext('2d'),q=c.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'rgba(255,232,190,.95)');q.addColorStop(.35,'rgba(255,220,170,.4)');q.addColorStop(1,'rgba(255,210,150,0)');c.fillStyle=q;c.fillRect(0,0,64,64)}
let gs=5;const GR=[0,1,2,3].map(()=>{const c=mk(540,960),x=c.getContext('2d'),d=x.createImageData(540,960);for(let i=0;i<d.data.length;i+=4){gs=(gs*16807)%2147483647;const v=gs%255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=13}x.putImageData(d,0,0);return c});
function compose(i,t,set,ps,dk){const lay=(c,z)=>{const W=1080*z,H=1920*z;g.drawImage(c,540-W/2+CAMS[0],960-H/2+CAMS[1],W,H)};g.fillStyle='#000';g.fillRect(0,0,1080,1920);g.imageSmoothingQuality='high';const Z=CAMZ*1.012;lay(pc,set=='nora'?1+(Z-1)*.75:Z);if(set=='nora')lay(fc,Z);
 if(set=='nora'&&ps>.05){const q=g.createRadialGradient(0,360,0,0,360,1500);q.addColorStop(0,`rgba(255,214,140,${.34*ps})`);q.addColorStop(1,'rgba(255,190,110,0)');g.globalCompositeOperation='screen';g.fillStyle=q;g.fillRect(0,0,1080,1920);g.globalCompositeOperation='source-over'}
 if(set=='ext'){g.strokeStyle='rgba(180,210,235,.16)';g.lineWidth=2;g.beginPath();const f=Math.round(t*30);for(let k=0;k<150;k++){const a=((k*7919+f*131*(1+k%3*.2))%2300)-200,x=((k*4447)%1300)-60-a*.12;g.moveTo(x,a);g.lineTo(x-9,a+72)}g.stroke()}
 bmx.globalCompositeOperation='copy';bmx.filter='brightness(.62) contrast(3.2)';bmx.drawImage(o,0,0,216,384);bmx.filter='none';bm2x.globalCompositeOperation='copy';bm2x.filter='blur(7px)';bm2x.drawImage(bm,0,0);g.globalCompositeOperation='screen';g.globalAlpha=.55;g.drawImage(bm2,0,0,1080,1920);bm2x.filter='blur(20px)';bm2x.drawImage(bm,0,0);g.globalAlpha=.4;g.drawImage(bm2,0,0,1080,1920);g.globalAlpha=1;
 if(set!='ext'){const A_=set=='nora'?.1+.75*ps:.3;if(dk<.9){for(const q of DU){const x=((q[0]+t*q[3]*14+Math.sin(t*q[4]+q[0])*18)%1160+1160)%1160-40,y=((q[1]-t*q[4]*16+Math.cos(t*.7+q[0])*12)%2000+2000)%2000-40;g.globalAlpha=A_*(1-dk)*q[5]*(1-y/2600);g.drawImage(DT,x,y,q[2],q[2])}g.globalAlpha=1}}
 g.globalCompositeOperation='soft-light';{const q=g.createLinearGradient(0,0,1080,1920);q.addColorStop(0,dk>.5?'rgba(60,120,190,.30)':'rgba(255,190,110,.13)');q.addColorStop(1,'rgba(20,70,130,.34)');g.fillStyle=q;g.fillRect(0,0,1080,1920)}g.globalCompositeOperation='source-over';
 g.drawImage(vg,0,0,1080,1920);g.globalCompositeOperation='overlay';g.drawImage(GR[Math.round(t*30)%4],0,0,1080,1920);g.globalCompositeOperation='source-over';hud(t)}
// ================= textes
const YE='#FFC90D',CY='#9FE3E0',IN='#0c1018';
const CW=(l)=>{const w=l.text.replace(/ ([?!:])/g,'\u00a0$1').split(' ');const ch=[];let c=[],n=0;for(const x of w){if(c.length&&(n+x.length>15||c.length>=4||/[.?!,]$/.test(c[c.length-1])&&n>6)){ch.push(c);c=[];n=0}c.push(x);n+=x.length+1}if(c.length)ch.push(c);
 const tot=w.reduce((a,x)=>a+x.length+1.5+(/[.,?!]$/.test(x)?2:0),0);let u=l.start;return ch.map(c=>c.map(x=>{const d=(l.end-l.start)*(x.length+1.5+(/[.,?!]$/.test(x)?2:0))/tot;const q={x,a:u,b:u+d};u+=d;return q}))};
const CH=Object.fromEntries(TL.lines.map(l=>[l.id,CW(l)]));
function hud(t){const l=TL.lines.filter(l=>t>=l.start-.03&&t<l.end+.3).pop();
 if(l){const ch=CH[l.id];let c=ch.filter(c=>t>=c[0].a-.03).pop()||ch[0];const col=l.who=='N'?YE:CY;let sz=84;g.textAlign='left';g.lineJoin='round';const ms=()=>{g.font=`700 ${sz}px Poppins`;return c.map(q=>g.measureText(q.x).width)};let w=ms(),sp=22,W=w.reduce((a,b)=>a+b,0)+sp*(c.length-1);if(W>850){sz*=850/W;w=ms();W=w.reduce((a,b)=>a+b,0)+sp*(c.length-1)}
  const k=.9+.1*eo((t-c[0].a+.03)/.12);g.save();g.translate(520,t>e.yeux?1540:1430);g.scale(k,k);let x=-W/2;c.forEach((q,i)=>{const on=t>=q.a-.03&&(t<q.b||i==c.length-1);g.lineWidth=20;g.strokeStyle=IN;g.strokeText(q.x,x,0);g.fillStyle=on?col:'#fff';g.fillText(q.x,x,0);x+=w[i]+sp});g.restore()}
 {const a=ss((t-.3)/.12)*(1-ss((t-L.n1.start+.75)/.25));if(a>0){const k=1+.25*(1-eo((t-.3)/.22));g.save();g.globalAlpha=a;g.translate(520,300);g.scale(k,k);g.textAlign='center';g.lineJoin='round';g.lineWidth=26;g.strokeStyle=IN;g.font='700 98px Poppins';[["N'éteins jamais",'#fff',0],['cette lumière.',YE,112]].forEach(([s,c,y])=>{g.strokeText(s,0,y);g.fillStyle=c;g.fillText(s,0,y)});g.restore()}}
 const a=ss((t-e.carton)/.7)*(1-ss((t-e.retour+1.3)/.25));if(a>0){g.globalAlpha=a;g.textAlign='center';g.lineJoin='round';g.lineWidth=16;g.strokeStyle=IN;g.font='700 60px Poppins';g.fillStyle='#fff';[['Elle ne lui avait jamais',1500],['dit son nom.',1580]].forEach(([s,y])=>{g.strokeText(s,520,y);g.fillText(s,520,y)});g.globalAlpha=1}
 const f=Math.max(VOID(t),0,ss((t-TL.dur+.42)/.35));if(f>0){g.fillStyle=`rgba(2,4,8,${f})`;g.fillRect(0,0,1080,1920)}}
window.shot=(t,q=.93)=>{draw(t);return o.toDataURL('image/jpeg',q)};window.ready=1;

import * as T from 'three';
import {gooseAnim,mesh,V,tex} from './models.js';
import {load,marcel,leo,goose,phone,shadowBlob,FG,gFG,gBG,wood,blobM,GEO,std} from './m2.js';
import {loadDecor,world} from './decor.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
await document.fonts.load('700 60px Poppins');await load();await loadDecor();
const TL=await(await fetch('tl.json')).json(),EV=TL.ev,LN=Object.fromEntries(TL.lines.map(l=>[l.id,l]));
const K=+(new URLSearchParams(location.search).get('k')||1);
const glc=document.createElement('canvas');const r=new T.WebGLRenderer({canvas:glc,antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(1080*K,1920*K,false);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.02;
const sc=new T.Scene();const pm=new T.PMREMGenerator(r);const ENV=pm.fromScene(new RoomEnvironment(),.04).texture;
const cam=new T.PerspectiveCamera(30,9/16,.05,40);
const key=new T.DirectionalLight('#fff0d8',2.7);key.position.set(-2.2,4.6,4.6);key.target.position.set(0,.7,-.4);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-2.6,right:2.6,top:2.6,bottom:-2.2,near:.5,far:12});key.shadow.radius=12;key.shadow.bias=-.0006;key.shadow.normalBias=.012;sc.add(key,key.target);
const rim=new T.DirectionalLight('#9fc4ff',1.3);rim.position.set(3,3,-1.2);sc.add(rim,new T.HemisphereLight('#fff3e2','#a87a68',1.75));
const {doors,cx,opp}=world(sc);
const A=marcel(),Z=leo();sc.add(A.G,Z.G);shadowBlob(A.G,.95,.85);shadowBlob(Z.G,.75,.65);
{const seen=new Set();sc.traverse(o=>{const m=o.material;if(m&&m.isMeshStandardMaterial&&!seen.has(m)){seen.add(m);if(m.roughness<.3||m.metalness>.3){m.envMap=ENV;m.envMapIntensity=.42*(m.envMapIntensity||1)}}})}
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=x=>{x=cl(x);return x*x*(3-2*x)},eo=x=>1-(1-cl(x))**3,mix=(a,b,k)=>a+(b-a)*k;
const pop=u=>u<=0?0:u>1.2?1:1+Math.exp(-6.5*u)*-Math.cos(u*19);
const between=(t,a,b)=>t>=a&&t<b;const pulse=(t,a,b,f=.15)=>ss((t-a)/f)*(1-ss((t-b)/f));
let sd=7;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
// ---------- oies
const inA=[];for(let i=0;i<24;i++){const row=Math.floor(i/5),z=-.72-row*.42,x=cx[0]-.62+(i%5)*.31+(rnd()-.5)*.1-row*.03;inA.push(goose(sc,x,0,z,.95+rnd()*.25,(rnd()-.5)*.9,{lo:row>0,nb:row>1}))}
[[-.95,.55,-2.7],[-.95,1.06,-3.05],[-1.42,.6,-2.8],[-.45,.0,-2.6]].forEach(p=>inA.push(goose(sc,...p,1.05,(rnd()-.5),{lo:1})));
// oies qui disparaissent une par une : [x,y,z,échelle,rot,instant]
const top1=goose(null,0,0,0,.74,0,{fg:1,nb:1});A.H.add(top1);
const OUT=[[-1.24,.42,.12,1,.6,EV.o2],[-.28,.42,.1,1,-.5,EV.o3],[-.34,0,.36,1.08,.4,EV.o4],[-1.2,0,.42,1.12,.2,EV.o5],[-.34,0,-.1,.95,-.35,EV.o6],[-1.25,0,.1,1,.55,EV.o7]].map(p=>{const g=goose(sc,p[0],p[1],p[2],p[3],p[4],{fg:1});g.userData.o=p[5];return g});
const bri=goose(null,0,0,0,.6,1.05,{fg:1,nb:1});A.B.add(bri);
// ---------- nuages & plumes
const pm1=std({vertexColors:true,roughness:1,emissive:'#fff3dc',emissiveIntensity:.12,side:T.DoubleSide},.5);const SG=GEO.puff,FE=GEO.feather;const puffs=[],fe=[];
function burst(t,x,y,z,s=1,n=9){for(let i=0;i<n;i++){const a=i/n*6.28+rnd(),e=(rnd()-.35)*1.6;const o=mesh(SG,pm1,sc);o.castShadow=false;puffs.push({o,t,p:V(x,y,z),d:V(Math.cos(a),e,Math.sin(a)*.8+.25).multiplyScalar(.42*s),s:(.07+rnd()*.07)*s})}
 for(let i=0;i<n+2;i++){const o=mesh(FE,pm1,sc);o.castShadow=false;fe.push({o,t,p:V(x,y+.1,z+.1),v:V((rnd()-.5)*1.5*s,.7+rnd()*.9,(rnd()-.1)*.9*s),q:rnd()*6,s:.8+s*.3})}}
burst(EV.o1,-.72,1.5,.2,1);OUT.forEach(g=>burst(g.userData.o,g.position.x,g.position.y+.4,g.position.z+.1,1.05));
[[-1.1,.6,-.7],[-.7,.7,-.75],[-.45,.5,-.7],[-.9,1.1,-.9],[-.65,.3,-.65]].forEach((p,k)=>burst(EV.mass+k*.03,...p,1.5,7));burst(EV.gone,-.66,.66,.4,.75);burst(EV.back,-.66,.66,.4,.9);
// ---------- personnages : pose générique
const BL=[2.3,5.1,7.4,9.2,11.9,15.4,18.9,20.9,24.1,27.6,30.1,33.2,36.4,39.7,42.5,46.6,48.9,52.1,55.6,57.7,61.2];
const cap=(t,id)=>between(t,LN[id].start-.05,LN[id].end+.08);
const spk=t=>TL.lines.find(l=>t>=l.start-.03&&t<l.end+.1);
// ---------- plans [début, cam, regard, fov, poussée]
const e=EV,L=LN;const MED=[[-.5,1.36,4.3],[-.74,1.36,0],32],MCL=[[-.5,1.08,2.35],[-.74,1.04,0],30],HUG=[[-.42,1.0,2.55],[-.74,.88,0],30],LMD=[[.35,1.42,2.35],[.69,1.5,0],27],LCL=[[.45,1.46,2.2],[.68,1.52,0],25],DUO=[[0,1.45,7.2],[-.02,1.2,0],33];const SH=[
[0,...MED,.3],[L.l1.start-.12,...LMD,.1],[L.m2.start-.15,...MCL,.1],[L.l2.start-.2,...LCL,.1],[e.o1-.15,...MED,.45],
[L.l2b.start-.15,...LMD,.1],[e.o2-.12,...DUO,.1,1],[L.m3b.start-.2,...MCL,.14],[L.l3.start-.15,...DUO,.35,1],[L.l5.start-.25,...LCL,.12],[L.m4.start-.35,...MCL,.16],
[e.mass-.12,...DUO,.25,1],[e.o7+1.7,...HUG,.12],[L.l6.start-.15,...LMD,.1],[L.m5.start-.4,...HUG,.14],[L.l7.start-.2,...LCL,.1],[L.m6.start-.4,...HUG,.55],
[L.l8.start-.35,...LCL,.12],[e.back-.12,...HUG,.3],[1e9]];
const EN=(w,t)=>TL[w][Math.max(0,Math.min(TL.N-1,Math.round(t*30)))];
const HOLD=()=>[V(-.13,.47,.41),V(.17,.46,.41)],RH=()=>[[-1.5,0,-.9],[-1.5,0,.9]];
function poseA(t){
 let gx=-.76,gz=0,gr=.28,mz=0,sq=1;let a={open:.66,low:.2,lx:.55,ly:.45,bi:0,bh:0,smile:-.4},hy=.36,hx=-.14,hz=0;let hA=HOLD(),rA=RH();
 if(t<L.l1.start-.1){a.open=.9;a.bh=.02;a.smile=.5;a.bi=-.12;hy=.38+.05*Math.sin(t*5);hx=-.1;if(t<.5)a.lx=0}
 else if(t<L.l2.start-.2){a.open=.72;a.smile=.4;a.bi=.05;hy=.42;hx=-.16;hz=.06}
 else if(t<e.o1){a.open=.6}
 else if(t<L.l2b.start-.15){const q=t-e.o1;if(q<.55){a.open=1.06;a.low=0;a.bh=.03;a.ly=.2;a.lx=0;hy=0;hx=0;sq=1+.06*Math.exp(-q*6)*Math.cos(q*18)}else if(q<1.35){a.open=1;a.ly=1;a.lx=0;hy=0;hx=-.22;a.smile=.7;a.bh=.02}else{a.open=.6;a.ly=.05;a.lx=.75;hy=.34;hx=.04;a.smile=-1;a.bi=-.38}}
 else if(t<L.m3b.start-.2){a.open=.8;a.smile=-.4}
 else if(t<L.l3.start-.15){a.open=.8;a.bi=.36;hy=.44;a.smile=-1;hx=-.08}
 else if(t<L.l5.start-.25){const lt=t>e.o4?e.o4:t>e.o3?e.o3:-9;a.bi=.3;a.open=t-lt<.4?1:.62;a.smile=-.7;hy=.4;if(t-lt<.4){a.bi=-.1;a.lx=.2}}
 else if(t<e.mass-.12){a.bi=t>L.m4.start?.4:.1;a.open=t<L.m4.start?1:.68;hy=.45;hx=t<L.m4.start?-.05:-.18;a.smile=-1}
 else if(t<e.o7+1.7){const q=t-e.o7;a.open=1.02;a.low=0;a.bh=.03;a.bi=-.2;a.smile=q>.9?.6:-.3;hy=q>.5?-.5*Math.cos((q-.5)*2.4):.1*Math.sin(t*22);a.lx=q>.5?-Math.cos((q-.5)*2.4):0;hx=0;a.ly=.1}
 else if(t<L.l6.start-.1){a.open=.8;a.smile=1.1;a.bi=-.2;hy=.32;hx=.22;a.ly=-.55;a.lx=.25}
 else if(t<L.l7.start-.2){const w=t<L.m5.start-.15;a.open=w?1.03:.85;a.bi=w?-.3:-.36;hy=t<L.m5.start+.7?.34+.3*Math.sin((t-L.m5.start+.2)*9):.3;a.smile=t>L.m5.start+1.1?.7:-.7;if(t>L.m5.start+1.05){a.ly=-.5;hx=.16}hA=[V(-.08,.52,.42),V(.2,.5,.4)]}
 else if(t<e.gone){a.open=.8;a.bi=-.42;a.smile=t>L.m6.start-.1?.9:.1;hy=.28;hx=.12;a.ly=t<L.m6.start?.35:-.5;a.lx=t<L.m6.start?.6:.2;hA=[V(-.08,.52,.42),V(.2,.5,.4)]}
 else if(t<L.m7.start-.6){const q=t-e.gone;hy=.18;hx=.18;a.ly=-.7;a.lx=.15;a.smile=-.4;if(q<.9){a.open=1.06;a.low=0;a.bh=.03;a.bi=-.2}else if(q<2.3){a.open=.92;a.bi=-.45;a.smile=-1}else{a.ly=-.1;a.lx=0;hx=.02;hy=-.05;a.open=.8;a.bi=-.5;a.smile=-1.2;if(q>3.1)a.open=.95}if(q>1.6){hA=[V(-.16,.44-.05*ss((q-1.6)/1),.38),V(.2,.43-.05*ss((q-1.6)/1),.38)]}}
 else if(t<e.back){hy=.38;hx=-.1;a.ly=.5;a.lx=.6;a.open=.9;a.bi=-.5;a.smile=-1;hA=[V(-.18,.42,.38),V(.22,.42,.38)]}
 else{const q=t-e.back;hA=[V(-.08,.52,.42),V(.2,.5,.4)];if(q<.5){a.open=1.06;a.low=0;a.bh=.03;a.ly=-.5;a.lx=.15;hx=.1;hy=.2;a.smile=.4}else if(q<2.5){a.open=.62;a.smile=1.4;a.bi=-.35;hx=.16;hy=.24;hz=.12;a.ly=-.5;a.lx=.2}else if(t<L.m8.start-.15){a.open=.95;a.smile=.2;a.lx=0;a.ly=.1;hy=0;hx=0;a.bi=-.05}else{a.open=t>L.m8.start+.35?.55:.9;a.bi=.38;hy=.44;hx=-.12;a.smile=-1;a.lx=.6;a.ly=.45;if(t>e.fin+1.5){hy=-.02;a.lx=0;a.ly=0;a.open=.4;hx=0;a.bi=.1}}}
 return{f:[a.open,a.low,a.lx,a.ly,a.bi,a.bh,a.smile,hy,hx,hz],h:hA,r:rA,g:[gx,gz,gr],sq,mz}}
function poseZ(t){let gx=.76,gz=0,gr=-.3;
 let z={open:.94,low:.1,lx:-.5,ly:-.5,bi:-.1,bh:0,smile:.8},zy=-.36,zx=.16,zz=0;const R0=()=>[V(-.27,.72,.08),V(.27,.72,.08)];let hZ=R0(),rZ=[null,null];
 const conf=()=>{z.bi=-.35;z.ly=-.15;z.lx=-.35;zx=.14;zz=.08;z.smile=.1};
 if(t<L.m2.start){const w=t>L.l1.start-.15;z.smile=w?.7:.5;z.bi=w?.15:-.1;z.open=w?.72:.95;zz=w?-.1:0;if(w){hZ=[V(-.34,1.0,.3),V(.34,1.0,.3)];rZ=[[-1.2,0,-.5],[-1.2,0,.5]]}}
 else if(t<e.o1){const w=t<L.l2.start-.05;z.smile=w?0:.4;z.lx=w?.6:-.5;z.ly=w?.5:-.4;z.bi=-.25;zz=w?.1:-.04;if(w){hZ[1]=V(.12,1.42,.24);rZ[1]=[-.3,0,2.7]}else{hZ[1]=V(-.06,1.05,.36);rZ[1]=[-1.3,0,1.2]}}
 else if(t<e.o2-.12){const w=t<L.l2b.start;z.open=w?1.04:.9;z.smile=w?.3:.1;z.bi=-.35;if(!w){const k=t-L.l2b.start;zz=.1;z.lx=k<1?-.4:.7;z.ly=k<1?-.4:.1;hZ=[V(-.32,.98,.3),V(.32,.98,.3)];rZ=[[-1.2,0,-.5],[-1.2,0,.5]]}}
 else if(t<L.l3.start-.15){z.smile=.2;z.bi=-.35;z.lx=-.6}
 else if(t<L.l5.start-.3){const a=pulse(t,L.l3.start,L.l3.end+.2,.2),b=pulse(t,L.l3b.start,L.l3b.end+.2,.2);z.smile=t>e.o3+.25&&t<L.l3b.start||t>e.o4+.25?1.3:.5;z.bi=-.25;hZ[1]=hZ[1].lerp(V(.02,1.08,.28),Math.max(a,b));if(a+b>.4)rZ[1]=[-.2,0,1.75];if(b>.4){hZ[0]=V(-.36,1.3,.25);rZ[0]=[-.3,0,3.0]}}
 else if(t<e.mass-.12){conf();if(t>L.l5.end){z.lx=.7;z.ly=.2;zy=.05;z.smile=2}hZ[1]=V(.14,1.5,-.04);rZ[1]=[.2,0,2.6]}
 else if(t<L.l6.start-.2){z.open=1.05;z.low=0;z.bh=.03;z.bi=-.2;z.smile=t>e.o7+.6?1.5:.2;zy=-.5;if(t>e.o7+.7){hZ=[V(-.38,1.5+.03*Math.sin(t*12),.2),V(.38,1.5+.03*Math.sin(t*12),.2)];rZ=[[0,.2,3.0],[0,-.2,-3.0]]}}
 else if(t<L.m5.start){z.smile=1;z.bi=-.15;hZ[0]=V(-.16,1.0,.44);rZ[0]=[-1.4,0,.2];zz=.06}
 else if(t<L.m6.start-.4){z.open=.9;z.smile=t>L.l7.end?.5:.1;z.bi=-.42;zz=.12;zx=.18;hZ[1]=V(.0,1.06,.24);rZ[1]=[-.2,0,1.75]}
 else if(t<L.l8.start-.4){z.open=1;z.bi=-.4;z.smile=-.6;zx=.24;z.ly=-.6}
 else if(t<e.back){const w=t<L.l8.start-.05;z.bi=-.4;z.open=w?.95:.85;z.lx=w?.5:-.4;z.ly=w?.3:-.35;z.smile=w?-.2:.6;zz=w?-.05:.1;zx=.16;if(!w){hZ[1]=V(-.04,1.06,.24);rZ[1]=[-.2,0,1.75]}if(t>L.l8.end)z.smile=1.2}
 else{z.smile=1.6}
 return{f:[z.open,z.low,z.lx,z.ly,z.bi,z.bh,z.smile,zy,zx,zz],h:hZ,r:rZ,g:[gx,gz,gr],phv:0}}
// ---------- inertie : chaque paramètre suit sa cible avec un ressort (démarrage doux, léger dépassement)
function bake(fn,lead=.07){const HZ=240,sub=HZ/30,out=[];const FQ=[7,6,8,8,4.2,4.2,4.5,2.9,2.9,2.6],ZT=[.9,.95,.95,.95,.6,.6,.8,.62,.62,.55];let x=null,v=null,rk=[[0,0,0],[0,0,0]],gp=null;
 for(let n=0;n<TL.N;n++){for(let q=0;q<sub;q++){const t=n/30+q/HZ,p=fn(Math.min(TL.dur-.001,t+lead));p.r.forEach((r,k)=>{if(r)rk[k]=r});const tg=[...p.f,...p.h[0].toArray(),...p.h[1].toArray(),...rk[0],p.r[0]?1:0,...rk[1],p.r[1]?1:0];
  if(!x){x=tg.slice();v=x.map(()=>0)}for(let i=0;i<x.length;i++){const w=6.2832*(i<10?FQ[i]:i<16?2.5:3.2),z=i<10?ZT[i]:i<16?.68:.95;v[i]+=(w*w*(tg[i]-x[i])-2*z*w*v[i])/HZ;x[i]+=v[i]/HZ}}
  const p=fn(n/30);out.push({x:x.slice(),v:v.slice(),g:p.g,sq:p.sq??1,mz:p.mz??0,phv:p.phv??0})}return out}
const BA=bake(poseA),BZ=bake(poseZ);
const lag=(B,n,i,w)=>{let s=0,k=0;for(let q=0;q<w;q++){const b=B[Math.max(0,n-q)];s+=b.v[i];k++}return s/k};
// parole adoucie
for(const w of['M','L']){let a=0,b=0,va=0;TL[w]=TL[w].map(([o,c],i)=>{const nx=TL[w][Math.min(TL.N-1,i+1)];const o2=(o*2+nx[0])/3;a+=(o2-a)*(o2>a?.7:.42);b+=(c-b)*.4;return[a,b]})}
function face(C,x,en,t){const[open,low,lx,ly,bi,bh,sm]=x;const sac=.05*Math.sin(Math.floor(t*1.7+C.sd)*12.9);const sp=en[0];
 C.ey.set(lx+sac,ly+sac*.5,Math.min(1.12,open*1.02)*blink,Math.max(low,.0)+Math.max(0,sm)*.42,bi*.6);C.U.S.value.set(Math.max(0,Math.min(1.4,sm))+sp*.25,0);
 C.br.forEach((b,i)=>{const s=i?1:-1;b.rotation.z=s*bi*.8;b.position.y=C.bry+bh+sp*.007+(1-blink)*-.006;b.position.x=s*(C.brx-Math.max(0,bi)*.02);b.position.z=C.brz+.004});C.mo.set(Math.min(1,sp*1.05),en[1],sm)}
A.bry=.38;A.brx=.09;A.brz=.2;A.sd=0;Z.bry=.43;Z.brx=.08;Z.brz=.165;Z.sd=3;let blink=1;
let CAMZ=1,CAMS=[0,0],last={};
function draw(t30){const t=Math.round(t30*30)/30;
 const i=SH.findIndex((s,k)=>t>=s[0]&&t<SH[k+1][0]),s=SH[i],u=(t-s[0])/(Math.min(SH[i+1][0],TL.dur)-s[0]);
 const at=V(...s[2]),cp=V(...s[1]);if(s[1][2]>0&&s[1][2]<3){const lm=at.x>0;cp.sub(at).multiplyScalar(1.28).add(at);at.y+=lm?.1:.03;cp.y+=lm?.1:.03}const dist=cp.distanceTo(at);
 let shake=0;for(const[k,a]of[[e.o1,.012],[e.mass,.03],[e.o5,.014],[e.o6,.014],[e.o7,.018],[e.back,.01]])if(t>=k)shake+=a*Math.exp(-(t-k)*7);
 const px=960/(Math.tan(s[3]*Math.PI/360)*dist);let sk2=0;for(const[k,a]of[[e.o1,.012],[e.mass,.03],[e.o5,.014],[e.o6,.014],[e.o7,.018],[e.back,.01]])if(t30>=k)sk2+=a*Math.exp(-(t30-k)*7);sk2*=px;CAMZ=dist/(dist-s[4]*(t30-s[0])/(Math.min(SH[i+1][0],TL.dur)-s[0]))*(1+sk2/480);CAMS=[Math.sin(t30*71)*sk2,Math.cos(t30*63)*sk2];if(last.t===t&&last.i===i){compose(i,t30);return}
 cam.position.copy(cp);cam.fov=s[3];cam.updateProjectionMatrix();cam.lookAt(at);
 blink=1;for(const b of BL)blink=Math.min(blink,cl(Math.abs(t-b)/.1));blink=ss(blink);
 doors[0].p.rotation.y=1.75;const op=0;doors[1].p.rotation.y=-1.75*op;
 const br=Math.sin(t*2.4)*.006;
 const n30=Math.max(0,Math.min(TL.N-1,Math.round(t*30))),a_=BA[n30],z_=BZ[n30],mA=TL.M[n30],mL=TL.L[n30];
 {const g=a_.g;A.G.position.set(g[0],0,g[1]);A.G.rotation.set(0,g[2],0);A.G.visible=true}
 const[,,,,,,aSm,hy,hx,hz]=a_.x,sq=a_.sq,hA=[V(...a_.x.slice(10,13)),V(...a_.x.slice(13,16))],bobA=mA[0]*.045;
 A.G.rotation.z=.014*Math.sin(t*1.15)-hy*.02;A.B.rotation.set(hx*.12,hy*.22,0);
 A.B.scale.set(1/Math.sqrt(sq),sq*(1+br),1/Math.sqrt(sq));A.H.position.y=A.h0*sq*(1+br);A.H.rotation.set(hx-bobA+.012*Math.sin(t*1.9),hy+.012*Math.sin(t*1.3),hz+.05*Math.sin(t*.9)*.4+hy*.06);A.H.scale.set(1+(1-sq)*.35,1-(1-sq)*.45,1+(1-sq)*.2);
 const vy=lag(BA,n30,7,5),vx=lag(BA,n30,8,5);
 A.mw.forEach((m,k)=>{const s=k?1:-1;m.rotation.z=s*(mA[0]*.17+(aSm>0?aSm*.12:aSm*.06)+vx*.02)-vy*.016;m.rotation.y=-vy*.02});A.mu.position.y=.115+mA[0]*.007;A.mu.rotation.z=a_.mz;
 face(A,a_.x,mA,t);A.arms.forEach((m,k)=>m.set(A.sh[k].clone().multiply(V(1,sq,1)),hA[k].multiply(V(1,sq,1)),V(k?.8:-.8,-.4,-.6),a_.x.slice(16+k*4,19+k*4),a_.x[19+k*4]));
 {const g=z_.g;Z.G.position.set(g[0],0,g[1]);Z.G.rotation.set(0,g[2],-.012*Math.sin(t*1.05+1))}
 const zy=z_.x[7],zx=z_.x[8],zz=z_.x[9],hZ=[V(...z_.x.slice(10,13)),V(...z_.x.slice(13,16))],bobL=mL[0]*.05;Z.B.rotation.set(zx*.08,zy*.18,0);
 // ===== LÉO
 Z.G.visible=true;opp.visible=false;rim.position.set(...(opp.visible?[1.6,2.6,-3]:[3,3,-1.2]));rim.intensity=opp.visible?2.4:1.3;rim.color.set(opp.visible?'#ffe9d0':'#9fc4ff');
 let sz=1;
 Z.G.scale.set(1,sz,1);Z.B.scale.set(1,1,1+br);Z.H.position.y=Z.h0+br;Z.H.rotation.set(zx-bobL+.012*Math.sin(t*1.7),zy+.014*Math.sin(t*1.2),zz+.02*Math.sin(t*.8));face(Z,z_.x,mL,t);Z.arms.forEach((m,k)=>m.set(Z.sh[k],hZ[k],V(k?.7:-.7,-.5,-.5),z_.x.slice(16+k*4,19+k*4),z_.x[19+k*4]));
 // ===== OIES
 const hk=(q,d=.22)=>q>0&&q<d?Math.sin(q/d*Math.PI):0;
 const van=(o)=>{const q=t-o;return q<=0?1:q<.07?1+q*3:Math.max(0,1.2*(1-(q-.07)/.09))};
 inA.forEach((g,k)=>{const v=van(e.mass+(k%6)*.03);g.visible=v>.01;g.scale.setScalar(g.userData.s*Math.max(.001,v));gooseAnim(g,t,{honk:hk((t*.8+g.userData.seed)%4.1,.25),lookY:.25})});
 {const v=van(e.o1);top1.visible=v>.01;top1.scale.setScalar(.74*Math.max(.001,v));top1.position.set(0,.43,-.02);top1.rotation.set(vx*.05,.2-vy*.03,vy*.045);gooseAnim(top1,t,{honk:hk(t-L.l1.end-.2,.3)+hk(t-e.o1+.25,.25),lookY:.35,lookX:t>L.l2.end-.1?-.1:0})}
 OUT.forEach((g,k)=>{const v=van(g.userData.o);g.visible=v>.01;g.scale.setScalar(g.userData.s*Math.max(.001,v));gooseAnim(g,t,{honk:hk((t+k*.9)%3.9-1,.25)+hk(t-g.userData.o+.22,.22),flap:cl((t-g.userData.o+.25)/.1)*(t<g.userData.o)})});
 {const q=t-e.back,v=q>0?pop(q*1.1):van(e.gone);bri.visible=v>.01;bri.scale.setScalar(.6*Math.max(.001,v));bri.position.set(-.02,.3+.006*Math.sin(t*2.4),.42);bri.rotation.set(0,1.05+.05*Math.sin(t*.9),.04*Math.sin(t*1.3));
  const cud=pulse(t,L.m5.start+1,e.gone+1,.5)||pulse(t,e.back+.5,e.back+2.5,.4);gooseAnim(bri,t,{honk:hk(t-L.m5.end-.25,.3)+hk(t-e.gone+.3,.2)+hk(q-.9,.3)+hk(t-e.fin-.7,.35),lookY:t<L.l6.start?-.35:-.6-.4*cud,lookX:-.15*cud,flap:cl(1-(q-.15)/.7)*(q>0)})}
 puffs.forEach(p=>{const q=(t-p.t)/.55;p.o.visible=q>0&&q<1;if(p.o.visible){p.o.position.copy(p.p).addScaledVector(p.d,eo(q));p.o.scale.setScalar(p.s*1.25*Math.sin(Math.PI*Math.min(1,q*.85+.15)));p.o.rotation.set(p.d.x*9,p.d.y*9+q,p.d.z*7)}});
 fe.forEach(p=>{const q=t-p.t;p.o.visible=q>0&&q<2.4;if(p.o.visible){const d=1-Math.exp(-q*2.2);p.o.position.set(p.p.x+p.v.x*d*.6+Math.sin(q*3+p.q)*.06,Math.max(.02,p.p.y+p.v.y*d*.6-q*q*.16-q*.12),p.p.z+p.v.z*d*.5);p.o.rotation.set(q*2+p.q,p.q,Math.sin(q*3+p.q));const f=p.s*cl((2.4-q)/.5);p.o.scale.setScalar(1.05*f)}});
 const w=glc.width,h=glc.height,wide=!!s[5],pov=false,blurry=!wide&&!pov;const fast=[e.mass].some(k=>t>=k-.07&&t<k+.5);
 sc.updateMatrixWorld(true);A.ey.inv.value.copy(A.H.matrixWorld).invert();Z.ey.inv.value.copy(Z.H.matrixWorld).invert();
 const kids=sc.children;const nb=last.i!==i||Math.floor(t*(pov?10:7.5)+1e-3)!==Math.floor(last.pl*(pov?10:7.5)+1e-3)||fast||last.fast;r.shadowMap.autoUpdate=true;
 if(nb){last.pl=t;last.fast=fast;const f=blurry?.5:1;for(const m of FG){m.colorWrite=false;m.depthWrite=false}r.setClearColor('#1d1a26',1);r.setViewport(0,0,w*f,h*f);r.render(sc,cam);for(const m of FG){m.colorWrite=true;m.depthWrite=true}
  if(blurry){bx.drawImage(glc,0,h*(1-f),w*f,h*f,0,0,540,960);bb.filter='blur(4.5px)';bb.drawImage(bc,-6,-10,552,980);bb.filter='none';pg.drawImage(b2,0,0,1080,1920)}else pg.drawImage(glc,0,0,1080,1920);r.shadowMap.autoUpdate=false}
 fgx.clearRect(0,0,1080,1920);if(!pov){const hid=[];for(const o of kids)if(o.visible&&!o.isLight&&!isFG(o)){o.visible=false;hid.push(o)}
  r.setClearColor('#000000',0);r.setViewport(0,0,w,h);r.render(sc,cam);fgx.drawImage(glc,0,0,1080,1920);for(const o of hid)o.visible=true}
 r.shadowMap.autoUpdate=true;last.t=t;last.i=i;last.blurry=blurry;compose(i,t30)}
function compose(i,t){const lay=(c,z)=>{const W=1080*z,H=1920*z;g.drawImage(c,540-W/2+CAMS[0],960-H/2+CAMS[1],W,H)};g.imageSmoothingQuality='high';lay(pc,last.blurry?1+(CAMZ-1)*.75:CAMZ);lay(fc,CAMZ);grade();hud(t)}
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};const pc=mk(1080,1920),pg=pc.getContext('2d'),fc=mk(1080,1920),fgx=fc.getContext('2d');pg.imageSmoothingQuality=fgx.imageSmoothingQuality='high';const bc=mk(540,960),b2=mk(540,960),bx=bc.getContext('2d'),bb=b2.getContext('2d');
const isFG=o=>o===A.G||o===Z.G||o.userData.fg||o.material===pm1;
const vg=mk(270,480);{const c=vg.getContext('2d'),q=c.createRadialGradient(135,215,120,135,235,330);q.addColorStop(0,'rgba(30,10,30,0)');q.addColorStop(1,'rgba(30,10,30,.42)');c.fillStyle=q;c.fillRect(0,0,270,480)}
function grade(){g.drawImage(vg,0,0,1080,1920)}
// ---------- textes
const g=o.getContext('2d');const YE='#FFC90D',IN='#17141F';
const CW=(l)=>{const w=l.text.replace(/ ([?!:])/g,'\u00a0$1').split(' ');const ch=[];let c=[],n=0;for(const x of w){if(c.length&&(n+x.length>15||c.length>=4)){ch.push(c);c=[];n=0}c.push(x);n+=x.length+1}if(c.length)ch.push(c);
 for(let k=ch.length-1;k>0;k--)for(;/^[?!:]$/.test(ch[k][0]||'');){ch[k-1].push(ch[k].shift());if(!ch[k].length){ch.splice(k,1);break}}
 const tot=w.reduce((a,x)=>a+x.length+1.5+(/[.,?!]$/.test(x)?2:0),0);let u=l.start;return ch.map(c=>c.map(x=>{const d=(l.end-l.start)*(x.length+1.5+(/[.,?!]$/.test(x)?2:0))/tot;const q={x,a:u,b:u+d};u+=d;return q}))};
const CH=Object.fromEntries(TL.lines.map(l=>[l.id,CW(l)]));
function rr(x,y,w,h,q){g.beginPath();g.roundRect(x,y,w,h,q)}
function hud(t){const gr=g.createLinearGradient(0,1200,0,1920);gr.addColorStop(0,'rgba(20,14,28,0)');gr.addColorStop(1,'rgba(20,14,28,.32)');g.fillStyle=gr;g.fillRect(0,1200,1080,720);
 const l=TL.lines.filter(l=>t>=l.start-.03&&t<l.end+.28).pop();
 if(l){const ch=CH[l.id];let c=ch.filter(c=>t>=c[0].a-.03).pop()||ch[0];const col=l.who=='M'?'#FF8A6B':YE;let sz=88;g.textAlign='left';g.lineJoin='round';const ms=()=>{g.font=`700 ${sz}px Poppins`;return c.map(q=>g.measureText(q.x).width)};let w=ms(),sp=24,W=w.reduce((a,b)=>a+b,0)+sp*(c.length-1);if(W>860){sz*=860/W;w=ms();W=w.reduce((a,b)=>a+b,0)+sp*(c.length-1)}
  const k=.86+.14*eo((t-c[0].a+.03)/.12);g.save();g.translate(520,1390);g.scale(k,k);let x=-W/2;c.forEach((q,i)=>{const on=t>=q.a-.03&&(t<q.b||i==c.length-1);g.lineWidth=22;g.strokeStyle=IN;g.strokeText(q.x,x,0);g.fillStyle=on?col:'#fff';g.fillText(q.x,x,0);x+=w[i]+sp});g.restore()}
 const q=t+.4,q2=L.l1.start-.3-t;if(q2>0){const k=pop(q*1.3)*ss(q2/.15);g.save();g.translate(530,262);g.scale(k,k);g.rotate(-.025);g.fillStyle=IN;rr(-440,-128,880,276,46);g.fill();g.fillStyle=YE;rr(-440,-142,880,276,46);g.fill();g.fillStyle=IN;g.textAlign='center';g.font='700 66px Poppins';g.fillText('Chaque mensonge',0,-52);g.fillText('de Léo envoie une oie',0,26);g.fillText('chez Marcel.',0,104);g.restore()}
 const ev=[e.o1,e.o2,e.o3,e.o4,e.mass,e.o5,e.o6,e.o7].filter(k=>t>k);if(ev.length&&t<e.o7+1.6){const lt=ev[ev.length-1],a=t-lt;const m=t>e.mass;if(a<1.5){const k=(1+.35*Math.exp(-a*9))*ss((1.5-a)/.15);g.save();g.translate(530,300);g.scale(k,k);g.font='700 '+(m?112:120)+'px Poppins';g.textAlign='center';g.lineJoin='round';g.lineWidth=28;g.strokeStyle=IN;const s=t>e.o7+.3?"Plus qu'une !":m?'−28 oies':'−1 oie';g.strokeText(s,0,40);g.fillStyle=YE;g.fillText(s,0,40);g.restore()}}
}
window.shot=(t,q=.92)=>{draw(t);return o.toDataURL('image/jpeg',q)};window.ready=1;
window.__goose=()=>{const s2=new T.Scene();s2.add(new T.HemisphereLight('#fff3e2','#a87a68',1.2));const q=goose(s2,0,0,0,1,.5,{fg:1,nb:1});q.userData.n.rotation.y=-.25;const l=new T.DirectionalLight('#ffe2b0',3.2);l.position.set(-2,2,2);s2.add(l);const c=new T.PerspectiveCamera(24,9/16,.1,9);c.position.set(.1,.72,1.75);c.lookAt(.05,.62,0);r.setViewport(0,0,glc.width,glc.height);r.setClearColor('#2c211c',1);r.render(s2,c);return glc.toDataURL('image/jpeg',.95)};
window.__info=()=>r.info.render.triangles/1e6;

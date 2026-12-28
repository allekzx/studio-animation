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
const A=marcel(),Z=leo();sc.add(A.G,Z.G);const ph=phone();Z.arms[1].h.add(ph);ph.position.set(0,-.075,.034);shadowBlob(A.G,.95,.85);shadowBlob(Z.G,.75,.65);
{const seen=new Set();sc.traverse(o=>{const m=o.material;if(m&&m.isMeshStandardMaterial&&!seen.has(m)){seen.add(m);if(m.roughness<.3||m.metalness>.3){m.envMap=ENV;m.envMapIntensity=.42*(m.envMapIntensity||1)}}})}
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=x=>{x=cl(x);return x*x*(3-2*x)},eo=x=>1-(1-cl(x))**3,mix=(a,b,k)=>a+(b-a)*k;
const pop=u=>u<=0?0:u>1.2?1:1+Math.exp(-6.5*u)*-Math.cos(u*19);
const between=(t,a,b)=>t>=a&&t<b;const pulse=(t,a,b,f=.15)=>ss((t-a)/f)*(1-ss((t-b)/f));
let sd=7;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
// ---------- oies
const inA=[];for(let i=0;i<24;i++){const row=Math.floor(i/5),z=-.72-row*.42,x=cx[0]-.62+(i%5)*.31+(rnd()-.5)*.1-row*.03;inA.push(goose(sc,x,0,z,.95+rnd()*.25,(rnd()-.5)*.9,{lo:row>0,nb:row>1}))}
[[-.95,.55,-2.7],[-.95,1.06,-3.05],[-1.42,.6,-2.8],[-.45,.0,-2.6]].forEach(p=>inA.push(goose(sc,...p,1.05,(rnd()-.5),{lo:1})));
const near=[goose(sc,-1.25,0,.12,1,.55,{fg:1}),goose(sc,-.36,0,-.12,.92,-.35,{fg:1})];
const top1=goose(null,0,0,0,.74,0,{fg:1,nb:1});A.H.add(top1);
// oies du coup de fil [temps, x,y,z,échelle,rot]
const PS=[[EV.p1,-.36,0,.34,1.08,.4],[EV.p2,-1.2,0,.4,1.12,.2],[EV.p2b,-.62,0,.72,.74,-.25],[EV.p3,-1.22,.42,.16,1,.6],[EV.p4,-.3,.42,.14,1,-.5],[EV.p5,-.95,0,.78,.78,.25]];
const call=PS.map(p=>{const g=goose(sc,p[1],p[2],p[3],p[4],p[5],{fg:1});g.userData.t=p[0];return g});
const giant=goose(sc,-.8,.0,-.02,3.1,.32,{fg:1,nb:1});giant.userData.t=EV.giant;
const inL=[];for(let i=0;i<40;i++){const row=Math.floor(i/7),z=-1.12-row*.37,x=.2+(i%7)*.265+(rnd()-.5)*.1;const g=goose(sc,x,row>3?.4*(row-3):0,z,  .9+rnd()*.35,0,{lo:row>2,nb:row>1});inL.push(g)}
inL.forEach(g=>{const p=g.position;g.rotation.y=Math.atan2(cx[1]-p.x,1.2-p.z)});
const top2=goose(null,0,0,0,.72,0,{fg:1,nb:1});Z.H.add(top2);
// ---------- nuages & plumes
const pm1=std({vertexColors:true,roughness:1,emissive:'#fff3dc',emissiveIntensity:.12,side:T.DoubleSide},.5);const SG=GEO.puff,FE=GEO.feather;const puffs=[],fe=[];
function burst(t,x,y,z,s=1,n=9){for(let i=0;i<n;i++){const a=i/n*6.28+rnd(),e=(rnd()-.35)*1.6;const o=mesh(SG,pm1,sc);o.castShadow=false;puffs.push({o,t,p:V(x,y,z),d:V(Math.cos(a),e,Math.sin(a)*.8+.25).multiplyScalar(.42*s),s:(.07+rnd()*.07)*s})}
 for(let i=0;i<n+2;i++){const o=mesh(FE,pm1,sc);o.castShadow=false;fe.push({o,t,p:V(x,y+.1,z+.1),v:V((rnd()-.5)*1.5*s,.7+rnd()*.9,(rnd()-.1)*.9*s),q:rnd()*6,s:.8+s*.3})}}
burst(EV.pop1,-.72,1.45,.2,1);PS.forEach(p=>burst(p[0],p[1],p[2]+.35,p[3]+.1,1.05));burst(EV.giant,-.8,.7,.6,1.5,26);burst(EV.last,.72,2.05,.2,1);
// ---------- personnages : pose générique
const BL=[1.7,4.9,7.3,10.1,13.6,16.3,19.2,24.9,29.1,33,38.4,41.9,46.2,50.2,55.6,58.9];
const cap=(t,id)=>between(t,LN[id].start-.05,LN[id].end+.08);
const spk=t=>TL.lines.find(l=>t>=l.start-.03&&t<l.end+.1);
// ---------- plans [début, cam, regard, fov, poussée]
const e=EV,L=LN;const SH=[
[0,[-.28,1.12,2.9],[-.74,.93,0],30,.22],
[L.l1.start-.12,[.35,1.42,2.35],[.69,1.5,0],27,.1],
[e.pop1-.22,[-.5,1.42,4.3],[-.74,1.44,0],32,.12],
[L.l2.start-.1,[.3,1.45,2.5],[.68,1.48,0],27,.1],
[L.m3.start-.12,[-.35,1.15,2.9],[-.74,1.08,0],30,.1],
[L.l3.start-.1,[.95,1.4,2.5],[.7,1.48,0],27,.1],
[L.m4.start-.12,[-.55,1.1,2.35],[-.74,1.1,0],30,.12],
[L.m4.end+.3,[.5,1.46,2.2],[.68,1.52,0],25,.14],
[L.l4.end+.45,[-.75,1.3,2.8],[-.74,1.3,0],31,.1],
[e.ring-.05,[0,1.45,7.2],[-.02,1.2,0],33,.12],
[L.m5.start-.35,[-.6,1.1,1.95],[-.73,1.08,0],30,.16],
[L.m5.end+.18,[.35,1.42,2.4],[.7,1.48,0],27,.08],
[L.l6.start-.12,[.0,1.45,7.2],[-.02,1.2,0],33,.35],
[e.buried-.1,[-.7,1.1,3.0],[-.78,.9,.2],31,.4],
[L.l9.start-.15,[.4,1.42,2.35],[.69,1.48,0],27,.05],
[e.hope,[-.62,1.0,2.3],[-.76,.95,.1],29,.32],
[e.giant-.04,[.05,1.5,7.6],[-.04,1.42,0],34,.15],
[L.m6b.start-.35,[-.6,.62,2.7],[-.74,.6,.1],29,.18],
[e.turn-.05,[.1,1.75,4.2],[.55,1.2,-.4],32,.25],
[e.open+.45,[.8,1.5,.5],[.8,.8,-1.7],46,.2],
[e.rev,[.98,1.4,-1.95],[.76,1.42,.1],37,.14],
[L.m7.start-.22,[-.6,1.12,2.3],[-.74,1.1,0],29,.14],
[e.last-.25,[.4,1.75,4.1],[.72,1.72,0],33,.12],
[1e9]];
const EN=(w,t)=>TL[w][Math.max(0,Math.min(TL.N-1,Math.round(t*30)))];
function poseA(t){
 let gx=-.76,gz=0,gr=.28,mz=0;const mA=EN('M',t);
 let a={open:.62,low:.25,lx:.5,ly:.5,bi:-.05,bh:0,smile:-.6},hy=.35,hx=-.18,hz=0,sq=1,ay=0;
 
 let hA=[V(-.31,.36,.12),V(.31,.36,.12)],rA=[null,null];
 if(t<L.l1.start){const w=pulse(t,.55,2.3);hA[1]=V(.42,.62+Math.sin(t*9)*.03*w,.24).lerp(V(.31,.36,.12),1-w);hx=-.1;hy=.42;a.open=.7;a.bi=.28}
 else if(t<e.pop1){a.bi=.1;a.open=.6}
 else if(t<L.m2.start-.3){const q=t-e.pop1;const sh=Math.exp(-q*5);sq=1-.22*sh*Math.cos(q*16);if(q<.9){a.open=1;a.bh=.03;a.lx=0;a.ly=.3;a.low=0;hy=0;hx=0;a.smile=-.9}else{const k=ss((q-1)/.35);a.open=mix(1,.42,k);a.ly=mix(.3,q<2.1?1:.05,ss((q-1)/.2));a.lx=mix(0,q>2.6?.95:0,ss((q-2.6)/.2));hy=0;hx=mix(0,-.12,k)*(q<2.1?1:.2);a.bi=.05;a.smile=-1}}
 else if(t<L.l2.start){a.bi=.3;a.open=.65;hA[1]=V(.17,.64,.42);hy=.45}
 else if(t<L.m4.start-.1){a.bi=.32;a.open=.6;hy=.45;hA[0]=V(-.12,.52,.33);hA[1]=V(.12,.5,.35)}
 else if(t<L.m4.end+.5){a.bi=.38;a.open=.45;hy=.42;hx=-.12;hA[1]=V(.3,.8,.34)}
 else if(t<e.ring){const q=t-(L.l4.end+.45);a.lx=0;a.ly=0;hy=-.05;hx=0;a.open=.5;a.smile=-1.1;a.bi=-.1;if(q>.75){a.open=.12}}
 else if(t<L.m5.start-.35){const q=t-e.ring;a.open=1;a.low=0;a.bh=.035;hy=.7;hx=-.05;a.smile=-1;a.lx=.5;a.ly=.1}
 else if(t<L.m5.end+.2){a.open=1.05;a.low=0;a.bh=.03;a.bi=-.35;hy=Math.sin(t*15)*.22;a.lx=.4;hA=[V(-.24,.78,.36),V(.24,.78,.36)];rA=[[-.2,0,3.14],[-.2,0,3.14]]}
 else if(t<e.buried-.1){a.open=1;a.low=0;a.bi=-.35;a.bh=.025;hy=.3;a.lx=.7;a.smile=-1;let n=PS.filter(p=>t>p[0]).length;const lt=Math.max(-9,...PS.filter(p=>t>p[0]).map(p=>p[0]));const q=t-lt;sq=1-.1*Math.exp(-q*6)*Math.cos(q*18);if(q<.4){a.ly=-.5;hx=.12;hy+=Math.sin(q*30)*.1}hA=[V(-.4,.62,.2),V(.42,.62+.05*Math.sin(t*12),.2)]}
 else if(t<L.l9.start-.15){a.open=t<L.m6.start?.42:.7;a.bi=-.45;a.ly=.35;a.lx=.75;hy=.15;hx=0;a.smile=-1;if(t<L.m6.start&&t>L.m6.start-1.1){a.lx=0;a.ly=-.1}hA=[V(-.16,.5,.3),V(.16,.5,.3)]}
 else if(t<e.giant){const k=ss((t-e.hope-.5)/.6);a.open=mix(.7,.9,k);a.bi=mix(-.3,-.4,k);a.bh=.03*k;a.smile=mix(-.8,1,k);a.ly=mix(.3,.6,ss((t-e.hope-1.15)/.3));a.lx=mix(.6,0,k);hy=.1;hx=-.05*k;hA=[V(-.06,.6,.34),V(.06,.6,.34)]}
 else if(t<e.turn){gx=-.66;gz=.62;gr=.1;const q=t-e.giant;sq=q<.9||true?mix(1,.62,cl(q/.07)):1;a.open=.35;a.ly=-.1;a.lx=0;hy=0;hx=.05;a.smile=-1.1;a.bi=.25;if(t>L.m6b.start-.4){a.open=.5;hy=.12}}
 else if(t<L.m7.start-.3){a.open=.6;hy=.3;a.smile=.4}
 else{const w=t<L.m8.start-.1;hy=w?.25:.38;a.open=w?.95:.55;a.bh=w?.03:0;a.bi=w?-.25:0;a.lx=w?.6:.75;a.ly=.4;a.smile=.9;hA=w?[V(-.3,.36,.12),V(.02,.66,.32)]:[V(-.3,.36,.12),V(.3,.36,.12)];if(t>L.m8.end){a.smile=1.2;a.open=.5;mz=.06*Math.sin((t-L.m8.end)*14)}}
 return{f:[a.open??1,a.low??0,a.lx??0,a.ly??0,a.bi??0,a.bh??0,a.smile??0,hy,hx,hz],h:hA,r:rA,g:[gx,gz,gr],sq,mz}}
function poseZ(t){let gx=.76,gz=0,gr=-.3;
 let z={open:.95,low:.1,lx:-.5,ly:-.5,bi:-.1,bh:0,smile:1},zy=-.35,zx=.16,zz=0;let hZ=[V(-.27,.72,.08),V(.27,.72,.08)],rZ=[null,null];let phv=0;const mL=EN('L',t);
 
 if(t<e.pop1){z.smile=t>L.l1.start?2:1;z.bh=t>L.l1.start-.1?.02:0;zz=t>L.l1.start?.1:0;z.lx=t>L.l1.end+.05?.1:-.4;if(t>L.l1.start-.1)hZ=[V(-.32,.98,.3),V(.32,.98,.3)],rZ=[[-1.2,0,-.5],[-1.2,0,.5]]}
 else if(t<L.m3.start-.1){z.smile=.8;zz=.08;z.bi=-.25;const k=pulse(t,L.l2.start+.1,L.l2.end+.4,.2);hZ[1]=hZ[1].clone().lerp(V(.06,.95,.26),k);if(t>L.l2.end)z.lx=.6}
 else if(t<L.m4.start-.1){z.smile=.7;const k=pulse(t,L.l3.start,L.l3.end+.3,.2);hZ=[V(-.18,1.02+Math.sin(t*10)*.03*k,.34),V(.18,1.02-Math.sin(t*10)*.03*k,.34)];if(k<.5)hZ=[V(-.27,.72,.08),V(.27,.72,.08)];z.bi=-.2}
 else if(t<e.ring){const w=t<L.l4.start-.1;z.lx=w?(Math.sin(t*5.5)>0?.8:-.8):0;z.ly=w?.35:-.3;z.smile=w?.05:-.7;z.bi=-.4;zx=w?.02:.2;zz=w?.05:-.04;z.open=w?1:.8;hZ[1]=w?V(.12,1.42,.24):V(.27,.72,.08);if(w)rZ[1]=[-.3,0,2.7]}
 else if(t<e.pick){z.ly=.2;const q=ss((t-e.ring-.35)/.4);phv=t>e.ring+.25?1:0;hZ[1]=V(.27,.72,.08).lerp(V(.14,1.12,.3),q);rZ[1]=q>.3?[-.4,0,2.9]:null;zx=.25*q;zy=mix(-.35,.12,q);z.lx=.1;z.smile=.8}
 else if(t<e.buried-.1){phv=1;hZ[1]=V(.285,1.545,.1);rZ[1]=[0,-.5,2.75];zz=-.12;zy=.05;zx=0;z.lx=.35;z.ly=.3;z.smile=.8;const w=pulse(t,L.l6.start,L.l8.end,.3);hZ[0]=V(-.3,1.02+Math.sin(t*4.2)*.08*w,.26);z.bi=-.2;if(PS.some(p=>t>p[0]&&t<p[0]+.3)&&t<e.p3){z.smile=1.2}if(t>L.l8b.end){z.smile=2}}
 else if(t<L.l9.start-.15){zx=.3;z.ly=-.6;z.bi=-.2;z.smile=.9}
 else if(t<e.giant){z.smile=t>L.l9.end?2:1;hZ[1]=V(-.04,1.06,.24);rZ[1]=[-.2,0,1.75];hZ[0]=V(-.3,1.45,.2);rZ[0]=[0,.2,3.1];z.bi=-.35;z.bh=.015;z.lx=t>L.l9.end+.1?.6:-.3}
 else if(t<e.turn){const q=t-e.giant;z.open=1.05;z.low=0;z.bh=.03;z.smile=-.3;z.ly=.3;z.lx=-.7;zy=-.55;zx=-.12;if(q<2.4)hZ=[V(-.2,1.2,.32),V(.2,1.2,.32)],rZ=[[-.4,0,3.1],[-.4,0,-3.1]]}
 else if(t<e.rev){const q=ss((t-e.turn-.1)/.7);gr=mix(-.3,-Math.PI,q);gz=mix(0,.12,q);gx=mix(.76,.8,q);zy=0;zx=0;const rr=pulse(t,e.open-.35,e.open+.25,.2);hZ[0]=hZ[0].clone().lerp(V(-.12,.98,.42),rr)}
 else if(t<L.m7.start-.25){gr=-Math.PI;gx=.8;gz=.12;z.open=1.05;z.low=0;const q=t-L.l10.start;z.smile=-.4;const k=ss((q+.1)/.3);z.lx=mix(0,-.0,k);zy=mix(0,.5,k);z.lx=.5*k;z.ly=mix(-.3,0,k);zx=.1;z.bi=mix(-.3,.15,k);z.open=mix(1.08,.7,k)}
 else{z.smile=-.5;z.open=.8;zx=.12;zy=-.4;z.bi=.2;if(t>e.last){const q=t-e.last;z.open=q<.6?1.08:.5;z.ly=q<.6?.4:(q<1.5?1:0);z.lx=0;zy=0;zx=0;z.smile=-1;z.bi=q<.6?-.3:.05;z.low=q<.6?0:.2}}
 return{f:[z.open??1,z.low??0,z.lx??0,z.ly??0,z.bi??0,z.bh??0,z.smile??0,zy,zx,zz],h:hZ,r:rZ,g:[gx,gz,gr],phv}}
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
 const at=V(...s[2]),cp=V(...s[1]);if(s[1][2]>0&&s[1][2]<3){const lm=at.x>0;cp.sub(at).multiplyScalar(i==19?1:1.28).add(at);if(i!=19){at.y+=lm?.1:.03;cp.y+=lm?.1:.03}}const dist=cp.distanceTo(at);
 let shake=0;for(const[k,a]of[[e.pop1,.012],[e.p3,.012],[e.p4,.014],[e.p5,.018],[e.giant,.07],[e.last,.012]])if(t>=k)shake+=a*Math.exp(-(t-k)*7);
 const px=960/(Math.tan(s[3]*Math.PI/360)*dist);let sk2=0;for(const[k,a]of[[e.pop1,.012],[e.p3,.012],[e.p4,.014],[e.p5,.018],[e.giant,.07],[e.last,.012]])if(t30>=k)sk2+=a*Math.exp(-(t30-k)*7);sk2*=px;CAMZ=dist/(dist-s[4]*(t30-s[0])/(Math.min(SH[i+1][0],TL.dur)-s[0]))*(1+sk2/480);CAMS=[Math.sin(t30*71)*sk2,Math.cos(t30*63)*sk2];if(last.t===t&&last.i===i){compose(i,t30);return}
 cam.position.copy(cp);cam.fov=s[3];cam.updateProjectionMatrix();cam.lookAt(at);
 blink=1;for(const b of BL)blink=Math.min(blink,cl(Math.abs(t-b)/.1));blink=ss(blink);
 doors[0].p.rotation.y=1.75;const op=ss((t-e.open)/.5);doors[1].p.rotation.y=-1.75*op;
 const br=Math.sin(t*2.4)*.006;
 const n30=Math.max(0,Math.min(TL.N-1,Math.round(t*30))),a_=BA[n30],z_=BZ[n30],mA=TL.M[n30],mL=TL.L[n30];
 {const g=a_.g;A.G.position.set(g[0],0,g[1]);A.G.rotation.set(0,g[2],0);A.G.visible=true}
 const[,,,,,,aSm,hy,hx,hz]=a_.x,sq=a_.sq,hA=[V(...a_.x.slice(10,13)),V(...a_.x.slice(13,16))],bobA=mA[0]*.045;
 A.G.rotation.z=.014*Math.sin(t*1.15)-hy*.02;A.B.rotation.set(hx*.12,hy*.22,0);
 A.B.scale.set(1/Math.sqrt(sq),sq*(1+br),1/Math.sqrt(sq));A.H.position.y=A.h0*sq*(1+br);A.H.rotation.set(hx-bobA+.012*Math.sin(t*1.9),hy+.012*Math.sin(t*1.3),hz+.05*Math.sin(t*.9)*.4+hy*.06);A.H.scale.set(1+(1-sq)*.35,1-(1-sq)*.45,1+(1-sq)*.2);
 const vy=lag(BA,n30,7,5),vx=lag(BA,n30,8,5);
 A.mw.forEach((m,k)=>{const s=k?1:-1;m.rotation.z=s*(mA[0]*.17+(aSm>0?aSm*.12:aSm*.06)+vx*.02)-vy*.016;m.rotation.y=-vy*.02});A.mu.position.y=.115+mA[0]*.007;A.mu.rotation.z=a_.mz;
 face(A,a_.x,mA,t);A.arms.forEach((m,k)=>m.set(A.sh[k].clone().multiply(V(1,sq,1)),hA[k].multiply(V(1,sq,1)),V(k?.8:-.8,-.4,-.6),a_.x.slice(16+k*4,19+k*4),a_.x[19+k*4]));
 {const g=z_.g;Z.G.position.set(g[0],0,g[1]);Z.G.rotation.set(0,g[2],-.012*Math.sin(t*1.05+1))}ph.visible=!!z_.phv;
 const zy=z_.x[7],zx=z_.x[8],zz=z_.x[9],hZ=[V(...z_.x.slice(10,13)),V(...z_.x.slice(13,16))],bobL=mL[0]*.05;Z.B.rotation.set(zx*.08,zy*.18,0);
 // ===== LÉO
 Z.G.visible=!(t>=e.open+.45&&t<e.rev);opp.visible=t>=e.rev&&t<L.m7.start-.22;rim.position.set(...(opp.visible?[1.6,2.6,-3]:[3,3,-1.2]));rim.intensity=opp.visible?2.4:1.3;rim.color.set(opp.visible?'#ffe9d0':'#9fc4ff');
 let sz=1;if(t>e.last){const q=t-e.last;sz=1-.09*Math.exp(-q*5)*Math.cos(q*16)}
 Z.G.scale.set(1,sz,1);Z.B.scale.set(1,1,1+br);Z.H.position.y=Z.h0+br;Z.H.rotation.set(zx-bobL+.012*Math.sin(t*1.7),zy+.014*Math.sin(t*1.2),zz+.02*Math.sin(t*.8));face(Z,z_.x,mL,t);Z.arms.forEach((m,k)=>m.set(Z.sh[k],hZ[k],V(k?.7:-.7,-.5,-.5),z_.x.slice(16+k*4,19+k*4),z_.x[19+k*4]));
 // ===== OIES
 const hk=(q,d=.22)=>q>0&&q<d?Math.sin(q/d*Math.PI):0;
 const inside=t>e.turn&&t<L.m7.start-.25&&t>e.open;
 inA.forEach((g,k)=>{g.visible=t<e.open+.45||t>=L.m7.start-.25;gooseAnim(g,t,{honk:hk((t*.8+g.userData.seed)%4.1,.25),lookY:.25})});
 near.forEach((g,k)=>{g.visible=g.parent&&(t<e.open+.45||t>=L.m7.start-.25);gooseAnim(g,t,{honk:hk((t+k*1.7)%3.3,.25),lookY:k?.2:.1})});
 top1.visible=t>e.pop1&&t<e.giant||t>L.m7.start-.3;{const q=t-e.pop1,k=pop(q*1.1);top1.scale.setScalar(.74*Math.max(k,.001));top1.position.set(0,.43,-.02);top1.rotation.set(vx*.05,(t<L.m2.start?0:.35)-vy*.03,vy*.045);gooseAnim(top1,t,{honk:hk(q-.75,.4)+hk(t-L.l4.end-.75,.3),flap:cl(1-(q-.2)/.8)*(q>0),lookY:t>L.l2.start&&t<e.ring?.4:0,lookX:t>L.l4.end+.4&&t<e.ring?.3:0})}
 call.forEach((g,k)=>{const q=t-g.userData.t;g.visible=q>0&&t<e.giant;g.scale.setScalar(g.userData.s*Math.max(.001,pop(q*1.1)));gooseAnim(g,t,{honk:hk(q-.25,.25)+hk((t+k*.9)%3.7-1,.25)*(q>1),flap:cl(1-(q-.1)/.6)})});
 {const q=t-e.giant;giant.visible=q>0&&t<e.open+.45;const k=pop(q*.9);giant.scale.set(3.1*k,3.1*Math.max(.001,k),3.1*k);giant.position.set(-.86,.28,-.05);gooseAnim(giant,t*.5,{honk:hk(q-1.15,.9),amp:.6,lookY:.05,lookX:.12*ss((q-.5)/.4),flap:cl(1-(q-.1)/.5)*.5})}
 inL.forEach((g,k)=>{g.visible=t>e.open-.1&&!(t>e.rev&&t<L.m7.start-.25);gooseAnim(g,t,{amp:.25,lookX:.02})});
 top2.visible=t>e.last;{const q=t-e.last;top2.scale.setScalar(.72*Math.max(.001,pop(q*1.1)));top2.position.set(0,.64,-.01);gooseAnim(top2,t,{honk:hk(q-.8,.35),flap:cl(1-(q-.2)/.8)*(q>0)})}
 puffs.forEach(p=>{const q=(t-p.t)/.55;p.o.visible=q>0&&q<1;if(p.o.visible){p.o.position.copy(p.p).addScaledVector(p.d,eo(q));p.o.scale.setScalar(p.s*1.25*Math.sin(Math.PI*Math.min(1,q*.85+.15)));p.o.rotation.set(p.d.x*9,p.d.y*9+q,p.d.z*7)}});
 fe.forEach(p=>{const q=t-p.t;p.o.visible=q>0&&q<2.4;if(p.o.visible){const d=1-Math.exp(-q*2.2);p.o.position.set(p.p.x+p.v.x*d*.6+Math.sin(q*3+p.q)*.06,Math.max(.02,p.p.y+p.v.y*d*.6-q*q*.16-q*.12),p.p.z+p.v.z*d*.5);p.o.rotation.set(q*2+p.q,p.q,Math.sin(q*3+p.q));const f=p.s*cl((2.4-q)/.5);p.o.scale.setScalar(1.05*f)}});
 const w=glc.width,h=glc.height,wide=[9,12,16,18].includes(i),pov=i===19,blurry=!wide&&!pov;const fast=(t>e.open-.4&&t<e.open+.62)||[e.pop1,...PS.map(p=>p[0]),e.giant,e.last].some(k=>t>=k-.07&&t<k+.3);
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
 const q=t-e.pop1-.35,q2=L.m2.start-.25-t;if(q>0&&q2>0){const k=pop(q*1.3)*ss(q2/.15);g.save();g.translate(530,275);g.scale(k,k);g.rotate(-.025);g.fillStyle=IN;rr(-440,-128,880,276,46);g.fill();g.fillStyle=YE;rr(-440,-142,880,276,46);g.fill();g.fillStyle=IN;g.textAlign='center';g.font='700 66px Poppins';g.fillText('Ici, chaque mensonge',0,-52);g.fillText('envoie une oie',0,26);g.fillText('chez le voisin.',0,104);g.restore()}
 const co=t>e.p1&&t<e.giant?1+PS.filter(p=>t>p[0]).length:0;if(co&&t<e.buried-.1){const lt=PS.filter(p=>t>p[0]).pop()[0];const k=1+.35*Math.exp(-(t-lt)*9);g.save();g.translate(530,300);g.scale(k,k);g.font='700 120px Poppins';g.textAlign='center';g.lineJoin='round';g.lineWidth=28;g.strokeStyle=IN;const s='+'+(co-1)+(co>2?' oies':' oie');g.strokeText(s,0,40);g.fillStyle=YE;g.fillText(s,0,40);g.restore()}
}
window.shot=(t,q=.92)=>{draw(t);return o.toDataURL('image/jpeg',q)};window.ready=1;
window.__goose=()=>{const s2=new T.Scene();s2.add(new T.HemisphereLight('#fff3e2','#a87a68',1.2));const q=goose(s2,0,0,0,1,.5,{fg:1,nb:1});q.userData.n.rotation.y=-.25;const l=new T.DirectionalLight('#ffe2b0',3.2);l.position.set(-2,2,2);s2.add(l);const c=new T.PerspectiveCamera(24,9/16,.1,9);c.position.set(.1,.72,1.75);c.lookAt(.05,.62,0);r.setViewport(0,0,glc.width,glc.height);r.setClearColor('#2c211c',1);r.render(s2,c);return glc.toDataURL('image/jpeg',.95)};
window.__info=()=>r.info.render.triangles/1e6;

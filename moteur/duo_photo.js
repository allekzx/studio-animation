import * as T from 'three';import {V,tex} from './models.js';import {loadMat} from './m2.js';import {perso} from './duo.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
await loadMat();const vq=new URLSearchParams(location.search).get('v'),su=vq&&vq!='FILM'?'_'+vq:'';const A=await perso('LINA'+su),Z=await perso('ALBIN'+su);Z.G.scale.setScalar(1.09);
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});document.body.append(r.domElement);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.05;
const sc=new T.Scene(),ENV=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;
const fond=n=>tex(1024,1280,(c,w,h)=>{c.fillStyle=n?'#141a2c':'#4a2a26';c.fillRect(0,0,w,h);const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,n?'#1b2540':'#7a4434');g.addColorStop(1,n?'#0a0d18':'#2a1614');c.fillStyle=g;c.fillRect(0,0,w,h);c.filter='blur(14px)';c.fillStyle=n?'#4a4258':'#c08b46';c.fillRect(w*.2,h*.1,w*.6,h);c.fillStyle=n?'#262a40':'#7f5628';c.fillRect(w*.24,h*.13,w*.255,h);c.fillRect(w*.505,h*.13,w*.255,h);c.strokeStyle=n?'#5a5470':'#d8a75a';c.lineWidth=7;for(let k=1;k<5;k++)for(const s of[-1,1]){c.beginPath();c.arc(w*.5+s*4,h*.95,k*w*.11,-Math.PI/2,-Math.PI/2+s*1.5,s<0);c.stroke()}c.fillStyle='rgba(255,196,110,.9)';if(!n){c.beginPath();c.arc(w*.07,h*.24,60,0,7);c.arc(w*.93,h*.24,60,0,7);c.fill()}c.fillStyle=n?'#c33':'#ffb45e';c.fillRect(w*.44,h*.045,w*.12,h*.028)});
const BG=[fond(0),fond(1)];const cam=new T.PerspectiveCamera(24,1,.05,40);sc.add(A.G,Z.G);
const L=(c,i,x,y,z,sh)=>{const l=new T.DirectionalLight(c,i);l.position.set(x,y,z);l.target.position.set(0,1.2,0);sc.add(l,l.target);l.i0=i;if(sh){l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-1,right:1,top:1,bottom:-1,near:.5,far:9});l.shadow.radius=10;l.shadow.bias=-.0005;l.shadow.normalBias=.008}return l};
const k=L('#ffe0b8',2.7,-2.0,2.2,3.2,1),b=L('#ff9a5a',1.5,2.6,2.2,-2),c=L('#7fb4ff',.8,-2.4,1.6,-1.6),he=new T.HemisphereLight('#ffe2c6','#6b4048',1.35);sc.add(he);
sc.traverse(o=>{const m=o.material;if(m&&m.isMeshStandardMaterial&&(m.roughness<.55||m.metalness>.3)&&!m.envMap){m.envMap=ENV;m.envMapIntensity=vq=='VINYLE'?.55:m.roughness<.3?.5:.2}});
const HF=[1.24,2.75],HZ=[1.36,3.05];
// qui, caméra, cible, tête, visage, mains [g,d] en repère corps
const S={
 l_calme:['A',[0,1.24,3.2],[0,1.16,0],[.02,.3,-.05],{smile:.5,lx:-.25,open:.9}],
 l_peur:['A',[0,1.24,2.7],[0,1.2,0],[.05,-.35,.06],{open:1.08,bi:-.5,bh:.012,smile:-.5,talk:.25,lx:.55}],
 l_profil:['A',[0,1.24,3.0],[0,1.18,0],[0,1.3,0],{smile:.2}],
 a_calme:['Z',[0,1.36,3.5],[0,1.28,0],[.02,.3,-.04],{smile:.75,lx:-.25,open:.86,bi:-.15}],
 a_larmes:['Z',[0,1.36,3.0],[0,1.33,0],[.06,-.3,.06],{open:1.0,bi:-.75,bh:.01,smile:-.8,talk:.4,lx:.45,low:.3}],
 a_profil:['Z',[0,1.36,3.3],[0,1.3,0],[0,1.3,0],{smile:.3}],
 nuit:['D',[.03,1.34,3.95],[.03,1.24,0]],
 duo:['D',[.03,1.34,3.95],[.03,1.24,0]]};
const bras=(N)=>N.arms.forEach((a,k)=>{const s=k?1:-1;a.set(N.sh[k],V(s*.22*(N.sh[1].x/.165),.47*(N.sh[1].y/.86),.1),V(s*.6,0,-1))});
window.snap=(n,w,h)=>{const p=S[n],nuit=n=='a_larmes'||n=='l_peur'||n=='nuit';sc.background=BG[+nuit];k.intensity=nuit?1.5:2.7;k.color.set(nuit?'#ffd2a0':'#ffe0b8');b.color.set(nuit?'#4f7dff':'#ff9a5a');b.intensity=nuit?2.2:1.5;he.intensity=nuit?.7:1.35;r.setPixelRatio(1);r.setSize(w*2,h*2,false);cam.aspect=w/h;cam.fov=p[0]=='D'?24:24;cam.position.set(...p[1]);if(vq=='VINYLE'&&p[0]=='D')cam.position.z+=.35;cam.lookAt(...p[2]);cam.updateProjectionMatrix();
 const D=p[0]=='D';A.G.visible=D||p[0]=='A';Z.G.visible=D||p[0]=='Z';A.G.position.x=D?-.31:0;Z.G.position.x=D?.3:0;
 const pose=(N,t,f,g=.35)=>{N.G.rotation.y=t[1]*g;N.H.rotation.set(t[0],t[1]*(1-g),t[2]);N.G.updateMatrixWorld(true);N.visage(f)};
 if(n=='nuit'){pose(A,[.04,.42,.05],{open:1.08,bi:-.5,bh:.012,smile:-.5,talk:.3,lx:.35});pose(Z,[.06,-.42,.06],{open:1.02,bi:-.75,bh:.01,smile:-.8,talk:.45,lx:-.3,low:.3})}else if(D){pose(A,[-.03,.5,-.04],{smile:.2,lx:.35,open:.95,bi:-.1,bh:.006});pose(Z,[.06,-.5,.05],{smile:.8,lx:-.4,open:.85,bi:-.15})}else pose(p[0]=='A'?A:Z,p[3],p[4]);bras(A);bras(Z);
 r.render(sc,cam);const q=document.createElement('canvas');q.width=w;q.height=h;const x=q.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(r.domElement,0,0,w,h);return q.toDataURL('image/jpeg',.94)};window.A=A;window.Z=Z;window.ready=1;

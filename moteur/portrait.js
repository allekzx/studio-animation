import * as T from 'three';
import {V,tex} from './models.js';import {FG} from './m2.js';import {loadNora,nora,face,noye} from './nora.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
const ST_=new URLSearchParams(location.search).get('v')||'A';globalThis.MESH=ST_=='A'?'mesh':'mesh_'+ST_;await loadNora();const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});document.body.append(r.domElement);
r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.05;
const sc=new T.Scene();const ENV=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;
sc.background=tex(1024,1024,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#0b1626');g.addColorStop(.55,'#24506a');g.addColorStop(1,'#101c28');c.fillStyle=g;c.fillRect(0,0,w,h);c.filter='blur(26px)';c.fillStyle='#0a121c';for(const x of[.1,.44,.86])c.fillRect(x*w,0,w*.045,h);c.fillRect(0,h*.78,w,h*.05);c.fillStyle='rgba(255,190,100,.5)';c.beginPath();c.arc(w*.02,h*.32,w*.13,0,7);c.fill();c.filter='blur(12px)';for(const[x,y,q]of[[.62,.3,.02],[.72,.38,.012],[.3,.42,.012],[.93,.26,.016]]){c.fillStyle='rgba(255,205,130,.55)';c.beginPath();c.arc(x*w,y*h,q*w,0,7);c.fill()}});
const cam=new T.PerspectiveCamera(24,1,.05,40);const N=nora(),C=noye();sc.add(N.G,C.G);
const L=(c,i,x,y,z,sh)=>{const l=new T.DirectionalLight(c,i);l.position.set(x,y,z);l.target.position.set(0,1.2,0);sc.add(l,l.target);if(sh){l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-.8,right:.8,top:.8,bottom:-.8,near:.5,far:9});l.shadow.radius=10;l.shadow.bias=-.0005;l.shadow.normalBias=.008}return l};
L('#ffd9a8',2.9,-2.2,2.6,3,1);L('#5fa8ff',1.5,2.6,2.2,-2);L('#ffb066',.8,-2.4,1.6,-1.6);sc.add(new T.HemisphereLight('#a9c6ea','#5b4350',1.35));
sc.traverse(o=>{const m=o.material;if(m&&m.isMeshStandardMaterial&&(m.roughness<.55||m.metalness>.3)&&!m.envMap){m.envMap=ENV;m.envMapIntensity=m.roughness<.3?.5:.2}});
const P={
v3:[[0,1.27,2.75],[0,1.22,0],24,[.02,.28,-.05],{smile:.5,lx:-.25,open:.9}],
v1:[[0,1.2,3.3],[0,1.14,0],24,[.02,.28,-.05],{smile:.5,lx:-.25,open:.9}],
v2:[[.1,1.25,4.4],[0,1.25*(ST_=='C'?1.16:ST_=='B'?.86:1),0],22,[0,.12,0],{},1],

n1:[[0,1.24,3.0],[0,1.2,0],24,[.03,.34,-.06],{smile:.62,lx:-.3,open:.9,bh:.004}],
n2:[[-.5,1.1,4.6],[0,.99,0],20,[.02,-.3,.04],{smile:.4,lx:.2,open:.9}],
c1:[[.1,1.1,4.9],[0,1.12,0],25,[0,.3,0],{},1],
c2:[[0,1.62,2.0],[0,1.53,0],24,[0,-.12,0],{},1],
 // [cam xyz, cible, fov, rotation tete, visage, mains]
joie:[[0,1.24,2.6],[0,1.235,0],24,[.02,.3,-.08],{open:.84,low:.3,smile:1,talk:.6,bi:-.2,ly:.05,bh:.008,lx:-.2}],
face:[[0,1.24,2.6],[0,1.235,0],24,[0,0,0],{smile:.5,lx:.0}],
trois:[[.0,1.24,2.6],[0,1.235,0],24,[.02,.5,-.05],{smile:.7,lx:-.45,open:.9}],
profil:[[0,1.24,2.6],[0,1.235,0],24,[0,1.35,0],{smile:.2}],
peur:[[0,1.24,2.6],[0,1.235,0],24,[.05,-.35,.06],{open:1.08,bi:-.5,bh:.012,smile:-.5,talk:.25,lx:.55}],
doute:[[0,1.24,2.6],[0,1.235,0],24,[-.03,-.3,.08],{open:.72,bi:.18,smile:-.2,lx:.5,ly:.2}],
noye:[[.0,1.35,4.6],[0,1.2,0],24,[0,.3,0],{},1],
noyeface:[[0,1.56,2.3],[0,1.5,0],24,[0,-.22,0],{},1],
buste:[[.25,1.12,4.1],[0,.92,0],24,[.03,.22,-.03],{smile:.45,lx:-.1,open:.9}]};
window.snap=(n,w,h)=>{r.setPixelRatio(1);r.setSize(w*2,h*2,false);cam.aspect=w/h;const p=P[n];nuit(p[5]);sc.backgroundIntensity=p[5]?.42:1;N.G.visible=!p[5];C.G.visible=!!p[5];C.G.rotation.y=p[3][1];cam.fov=p[2];cam.position.set(...p[0]);cam.lookAt(...p[1]);cam.updateProjectionMatrix();N.H.rotation.set(...p[3]);N.G.rotation.y=p[3][1]*.35;N.H.rotation.y*=.65;N.G.updateMatrixWorld(true);face(N,p[4]);N.arms.forEach((a,k)=>{const s=k?1:-1;a.set(N.sh[k],V(s*.22*N.G.children[0].scale.x,.47,.1),V(s*.6,0,-1))});C.arms.forEach((a,k)=>{const s=k?1:-1;a.set(C.sh[k],V(s*(k?.2:.12),k?.75:1.12,k?.2:.42),V(s*1,-.5,-.6),k?null:[-1.0,0,.2])});r.render(sc,cam);const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(r.domElement,0,0,w,h);return c.toDataURL('image/jpeg',.94)};window.nuit=v=>{sc.children.filter(o=>o.isLight).forEach((l,k)=>{l.i0??=l.intensity;l.intensity=l.i0*(v?[.22,1.5,.2,.35][k]:1)})};window.ready=1;

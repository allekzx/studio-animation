import * as T from 'three';
import {RoundedBoxGeometry} from './node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from './node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';
export const V=(x,y,z)=>new T.Vector3(x,y,z);
const M=(color,rough=.6,o={})=>new T.MeshStandardMaterial({color,roughness:rough,...o});
const sph=(a=28,b=20)=>new T.SphereGeometry(1,a,b);
export function mesh(g,m,p,x=0,y=0,z=0,sx=1,sy=sx,sz=sx){const o=new T.Mesh(g,m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);o.castShadow=o.receiveShadow=true;p&&p.add(o);return o}
const S=sph(),SL=sph(14,10);
export function tex(w,h,f,rx=1,ry=1){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=4;return t}
const UP=V(0,1,0),_d=V(0,0,0);
function bone(o,a,b,r){_d.subVectors(b,a);const l=_d.length();o.position.copy(a).addScaledVector(_d,.5);o.quaternion.setFromUnitVectors(UP,_d.normalize());o.scale.set(r,l,r)}
const CYL=new T.CylinderGeometry(1,1,1,18);
const lathe=(p,n=40)=>new T.LatheGeometry(new T.SplineCurve(p.map(a=>new T.Vector2(a[0],a[1]))).getPoints(40),n);
// ---------- oie : 1 matériau, couleurs par sommet
function paint(g,c){const n=g.attributes.position.count,a=new Float32Array(n*3),k=new T.Color(c);for(let i=0;i<n;i++)a.set([k.r,k.g,k.b],i*3);g.setAttribute('color',new T.BufferAttribute(a,3));g.deleteAttribute('uv');return g.index?g.toNonIndexed():g}
const E=(c,x,y,z,sx,sy,sz,rx=0,rz=0,d=S)=>{const g=d.clone();g.scale(sx,sy,sz);g.rotateX(rx);g.rotateZ(rz);g.translate(x,y,z);return paint(g,c)};
const W='#fbf8f0',OR='#ff8a1f';
const gm=new T.MeshStandardMaterial({vertexColors:true,roughness:.62});
const gB=(()=>{const b=new T.SphereGeometry(1,28,20),p=b.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);const k=z<0?1+z*.45:1;y=y*k+(z<0?z*z*.55:0);x*=k;p.setXYZ(i,x*.2,y*.19,z*.3)}b.computeVertexNormals();b.translate(0,.32,0);
const L=[];for(const s of[-1,1]){L.push(E(OR,s*.085,.09,.01,.017,.1,.017,0,0,SL),E(OR,s*.085,.014,.05,.055,.016,.08,0,0,SL))}
return mergeGeometries([paint(b,W),...L])})();
const gN=(()=>{const c=new T.CatmullRomCurve3([V(0,-.1,-.05),V(0,.05,.03),V(0,.18,.045),V(0,.31,.01),V(0,.38,.03)]);const t=new T.TubeGeometry(c,20,.052,14);
return mergeGeometries([paint(t,W),E(W,0,.4,.05,.083,.08,.1),E('#e6dfd0',0,-.06,-.02,.09,.09,.09),...[-1,1].flatMap(s=>[E('#17151f',s*.066,.425,.085,.021,.026,.021,0,0,SL),E('#ffffff',s*.081,.434,.096,.007,.008,.007,0,0,SL)]),E(OR,0,.402,.165,.043,.022,.085),E(OR,0,.418,.125,.04,.03,.04),E('#c9620c',0,.412,.21,.02,.008,.02,0,0,SL)])})();
const gJ=E('#f0740f',0,0,.045,.036,.014,.07);const gW=(()=>{const g=new T.SphereGeometry(1,18,12),p=g.attributes.position;for(let i=0;i<p.count;i++){const z=p.getZ(i);p.setXYZ(i,p.getX(i)*.035,p.getY(i)*.115*(z<0?1+z*.5:1),z*.21)}g.computeVertexNormals();return paint(g,'#eee8da')})();
export function goose(parent,x=0,y=0,z=0,s=1,ry=0){const g=new T.Group();const b=mesh(gB,gm,g);const n=new T.Group();n.position.set(0,.4,.2);g.add(n);mesh(gN,gm,n);const j=mesh(gJ,gm,n,0,.386,.11);const w=[-1,1].map(q=>mesh(gW,gm,g,q*.19,.35,-.03));
g.position.set(x,y,z);g.rotation.y=ry;g.scale.setScalar(s);g.userData={s,n,j,w,seed:Math.abs(Math.sin(x*91+z*47+y*13+ry))*10,x,y,z,ry};parent&&parent.add(g);return g}
export function gooseAnim(g,t,{honk=0,lookY=0,lookX=0,flap=0,amp=1}={}){const u=g.userData,q=u.seed;u.n.rotation.y=lookY+Math.sin(t*1.3+q)*.18*amp;u.n.rotation.x=lookX+Math.sin(t*2.1+q*2)*.07*amp-honk*.25;u.n.position.y=.4+honk*.03;u.j.rotation.x=.04+honk*.75;u.w[0].rotation.z=-.12-flap*(1.1+.5*Math.sin(t*38));u.w[1].rotation.z=.12+flap*(1.1+.5*Math.sin(t*38))}
// ---------- personnages
function eye(p,x,y,z,r,iris,skin){const g=new T.Group();g.position.set(x,y,z);p.add(g);mesh(S,M('#ffffff',.25),g,0,0,0,r);const e=new T.Group();g.add(e);
const cap=(a,c,k,ro)=>{const o=mesh(new T.SphereGeometry(1,24,10,0,7,0,a),M(c,ro),e);o.scale.setScalar(r*k);o.rotation.x=Math.PI/2;o.castShadow=false;return o};cap(.62,iris,1.012,.3);cap(.34,'#120e18',1.024,.2);mesh(SL,new T.MeshBasicMaterial({color:'#ffffff'}),e,r*.26,r*.3,r*.93,r*.13).castShadow=false;
const lm=M(skin,.6);const up=mesh(new T.SphereGeometry(1,24,14,0,7,0,Math.PI/2),lm,g);up.scale.setScalar(r*1.07);const lo=mesh(new T.SphereGeometry(1,24,14,0,7,0,Math.PI/2),lm,g);lo.scale.setScalar(r*1.055);
return{g,set(lx,ly,open,low=.0){e.rotation.set(-ly*.5,lx*.6,0);up.rotation.x=T.MathUtils.lerp(1.0,-.6,open);lo.rotation.x=Math.PI-T.MathUtils.lerp(-.1,-.0,0)+T.MathUtils.lerp(.75,-.25,low)}}}
function mouth(p,y,z,w,big){const g=new T.Group();g.position.set(0,y,z);p.add(g);
const hole=mesh(S,M('#5a1020',.7),g);hole.castShadow=false;const tong=mesh(S,M('#e8606c',.5),g);tong.castShadow=false;const te=mesh(S,M('#ffffff',.25),g);te.castShadow=false;
const sm=[];const lm=M('#a34a42',.6);const N=big?23:1;for(let i=0;i<N;i++)sm.push(mesh(SL,lm,g));
return{g,set(o,wd,smile){const W=w*(1-.3*wd*(o>.05)+.0),H=.012+o*w*.85;const on=o>.06||big&&smile>1;const gr=big&&smile>1&&o<=.12;const h=gr?w*.33:H;hole.visible=tong.visible=te.visible=on;
 hole.scale.set(W,h,.03);hole.position.set(0,-h*.35,0);te.scale.set(W*(gr?.86:.72),gr?h*.62:Math.min(h*.26,.024),.027);te.position.set(0,gr?-h*.3:h*.3,.007);tong.scale.set(W*.55,h*.35,.025);tong.position.set(0,-h*.95,.006);tong.visible=on&&!gr;
 sm.forEach((q,i)=>{const u=i/(N-1)*2-1;q.visible=!on&&big;q.position.set(u*w*.95,(u*u-.5)*w*.55*smile,.012-u*u*.02);q.scale.set(w*.075,.0105,.011)})}}}
function limb(p,mat,r1,r2,skin,sleeve){const a=mesh(CYL,mat,p),b=mesh(CYL,mat,p),j=mesh(S,mat,p),s=mesh(S,mat,p);const cuff=mesh(S,sleeve||mat,p);const h=new T.Group();p.add(h);const sm=M(skin,.6);
mesh(S,sm,h,0,-.01,0,.058,.066,.036);for(let i=0;i<3;i++)mesh(S,sm,h,(i-1)*.036,-.075,0,.021,.045,.022);const th=mesh(S,sm,h,.06,-.02,.012,.02,.042,.02);th.rotation.z=.7;
return{h,set(A,B,pole,rot){const L1=r1,L2=r2;_d.subVectors(B,A);let d=Math.min(_d.length(),(L1+L2)*.998);const dir=_d.clone().normalize();const x=(L1*L1-L2*L2+d*d)/(2*d),y=Math.sqrt(Math.max(0,L1*L1-x*x));const pl=pole.clone().addScaledVector(dir,-pole.dot(dir)).normalize();const el=A.clone().addScaledVector(dir,x).addScaledVector(pl,y);const B2=A.clone().addScaledVector(dir,d);const R=.052;
 bone(a,A,el,R);bone(b,el,B2,R*.95);j.position.copy(el);j.scale.setScalar(R);s.position.copy(A);s.scale.setScalar(R*1.12);cuff.position.copy(B2);cuff.scale.setScalar(R*1.15);
 h.position.copy(B2);if(rot)h.rotation.set(...rot);else{h.quaternion.setFromUnitVectors(V(0,-1,0),B2.clone().sub(el).normalize())}h.position.add(V(0,-.05,0).applyQuaternion(h.quaternion))}}}
const LEG=(p,x,m,sm,h,r)=>{mesh(CYL,m,p,x,h/2+.05,0,r,h,r);const f=mesh(S,sm,p,x,.05,.06,.085,.055,.15);return f};
export function marcel(){const G=new T.Group(),skin='#f2b48f',robe=M('#8f2238',.85),trim=M('#d9a441',.7);
const st=tex(64,64,(c)=>{c.fillStyle='#eaf0fa';c.fillRect(0,0,64,64);c.fillStyle='#6f93cf';for(let i=0;i<4;i++)c.fillRect(i*16,0,6,64)},3,1);const pj=new T.MeshStandardMaterial({map:st,roughness:.8});
LEG(G,-.13,pj,M('#5b4636',.9),.2,.085);LEG(G,.13,pj,M('#5b4636',.9),.2,.085);
const B=new T.Group();G.add(B);
mesh(lathe([[.001,.2],[.26,.2],[.31,.24],[.335,.42],[.3,.6],[.21,.76],[.13,.84],[.001,.86]]),robe,B,0,0,0,1,1,.88);
const v=mesh(S,pj,B,0,.64,.1,.115,.17,.13);v.rotation.x=-.28;
for(const s of[-1,1]){const l=mesh(S,trim,B,s*.085,.635,.205,.03,.18,.03);l.rotation.set(-.42,0,s*.42)}
mesh(new T.TorusGeometry(1,.1,12,40),trim,B,0,.5,0,.325,.285,.3).rotation.x=Math.PI/2;mesh(S,trim,B,.05,.5,.295,.045,.04,.035);for(const s of[-1,1]){const q=mesh(S,trim,B,.05+s*.035,.42,.31,.018,.085,.018);q.rotation.z=s*.25}
mesh(S,robe,B,-.16,.4,.235,.075,.06,.03);
const H=new T.Group();H.position.set(0,.84,0);G.add(H);const sm=M(skin,.58);
mesh(lathe([[.001,-.05],[.16,-.03],[.265,.08],[.275,.22],[.235,.38],[.14,.48],[.001,.51]]),sm,H,0,0,0,1,1,.95);
const hair=M('#8d8a92',.9);for(const s of[-1,1]){mesh(S,sm,H,s*.275,.2,0,.04,.065,.045);for(const[a,b,c,r]of[[.245,.3,-.06,.07],[.26,.24,-.1,.075],[.235,.17,-.13,.075],[.25,.33,-.12,.05]])mesh(S,hair,H,s*a,b,c,r)}mesh(S,hair,H,0,.2,-.17,.2,.12,.11);
for(let i=0;i<3;i++){const q=mesh(CYL,hair,H,(i-1)*.03,.54,0,.004,.09,.004);q.rotation.z=-(i-1)*.45}
const ey=[-1,1].map(s=>eye(H,s*.098,.265,.196,.075,'#5b8a3a','#e9a582'));for(const s of[-1,1])mesh(S,M('#dd9a80',.6),H,s*.1,.185,.222,.055,.02,.03);
const nose=mesh(S,M('#ee9478',.5),H,0,.175,.292,.062,.056,.066);
const br=[-1,1].map(s=>{const g=new T.Group();H.add(g);g.position.set(s*.1,.37,.235);for(let i=0;i<10;i++)mesh(SL,hair,g,(i-4.5)*.0107,-Math.abs(i-4.5)*.002,0,.027,.021,.022);return g});
const mu=new T.Group();mu.position.set(0,.115,.265);H.add(mu);const mm=M('#77747e',.85);const mw=[-1,1].map(s=>{const g=new T.Group();mu.add(g);for(let i=0;i<18;i++){const u=i/17;mesh(SL,mm,g,s*(.025+u*.165),-.012-Math.sin(u*2.4)*.028+u*u*.05,.03-u*u*.075,.047*(1-u*.72)+.004,.041*(1-u*.7)+.004,.036*(1-u*.6))}return g});
const mo=mouth(H,.062,.262,.062,false);
const arms=[-1,1].map(s=>limb(G,robe,.2,.19,skin,trim));
return{G,B,H,ey,br,mo,mu,mw,arms,sh:[V(-.215,.7,0),V(.215,.7,0)],nose,h0:.84}}
export function leo(){const G=new T.Group(),skin='#f6c39c',sw=M('#e9a90f',.9),jean=M('#35538f',.85),wh=M('#ffffff',.6);
for(const s of[-1,1]){LEG(G,s*.105,jean,M('#d8433b',.6),.62,.077);mesh(S,wh,G,s*.105,.022,.06,.09,.025,.156)}
mesh(S,jean,G,0,.7,0,.18,.11,.14);const B=new T.Group();G.add(B);
mesh(lathe([[.001,.68],[.18,.69],[.2,.76],[.195,.95],[.21,1.12],[.16,1.24],[.08,1.29],[.001,1.3]]),sw,B,0,0,0,1,1,.78);
const band=M('#1f7a78',.9);for(const y of[.93,.99])mesh(new T.TorusGeometry(1,.1,10,40),band,B,0,y,0,.193,.151,.16).rotation.x=Math.PI/2;
mesh(CYL,M(skin,.6),B,0,1.32,0,.07,.14,.07);mesh(new T.TorusGeometry(1,.3,12,30),wh,B,0,1.29,0,.09,.085,.1).rotation.x=Math.PI/2;
const H=new T.Group();H.position.set(0,1.33,0);G.add(H);const sm=M(skin,.58);
mesh(lathe([[.001,-.02],[.1,-.01],[.17,.06],[.205,.19],[.225,.36],[.2,.5],[.12,.58],[.001,.6]]),sm,H,0,0,0,1,1,.94);
const hr=M('#c9501c',.8);for(const s of[-1,1]){const e=mesh(S,sm,H,s*.235,.25,0,.035,.08,.055);e.rotation.y=s*.5;mesh(S,M('#eea583',.6),H,s*.245,.25,.02,.02,.045,.03);mesh(S,hr,H,s*.197,.4,-.03,.036,.1,.075)}
mesh(S,hr,H,0,.4,-.09,.225,.23,.17);mesh(S,hr,H,0,.56,-.01,.2,.09,.19);[[-.12,.6,.1,.075],[-.04,.64,.12,.09],[.06,.665,.12,.095],[.14,.66,.09,.075],[.19,.7,.06,.045]].forEach(a=>mesh(S,hr,H,...a));
const ey=[-1,1].map(s=>eye(H,s*.082,.32,.165,.068,'#3f7fb8','#eeb48c'));
const br=[-1,1].map(s=>{const g=new T.Group();H.add(g);g.position.set(s*.085,.425,.2);for(let i=0;i<10;i++)mesh(SL,hr,g,(i-4.5)*.009,-Math.abs(i-4.5)*.0014,0,.02,.0125,.016);return g});
const nose=mesh(S,M('#f0a987',.55),H,0,.245,.225,.032,.045,.055);for(const s of[-1,1])for(const[a,b]of[[.09,.215],[.12,.205],[.105,.19]])mesh(SL,M('#d98a5f',.7),H,s*a,b,.193-a*.25+.012,.007,.007,.005);
const mo=mouth(H,.14,.187,.085,true);const arms=[-1,1].map(s=>limb(G,sw,.25,.24,skin,band));
return{G,B,H,ey,br,mo,arms,sh:[V(-.2,1.15,0),V(.2,1.15,0)],nose,h0:1.33}}
export function phone(){const g=new T.Group();const m=M('#22202c',.35);mesh(new T.BoxGeometry(.075,.15,.014),m,g);const s=mesh(new T.PlaneGeometry(.066,.136),new T.MeshBasicMaterial({color:'#8fe3ff'}),g,0,0,.0075);s.castShadow=false;return g}
// ---------- décor
const RB=(x,y,z)=>new RoundedBoxGeometry(x,y,z,3,Math.min(x,y,z)*.32);
export function world(scene){
const wall=tex(256,256,(c,w)=>{c.fillStyle='#2f8f8a';c.fillRect(0,0,w,w);c.fillStyle='#37a09a';for(let j=0;j<2;j++)for(let i=0;i<2;i++){const x=i*128+64,y=j*128+64;c.beginPath();c.ellipse(x,y,26,46,0,0,7);c.fill();c.fillStyle='#2f8f8a';c.beginPath();c.ellipse(x,y,13,28,0,0,7);c.fill();c.fillStyle='#f2c14e';c.beginPath();c.arc(x,y,6,0,7);c.fill();c.beginPath();c.arc(i*128,j*128,5,0,7);c.fill();c.fillStyle='#37a09a'}},1.6,1.6);
const wm=new T.MeshStandardMaterial({map:wall,roughness:.9});const cream=M('#f3e3c3',.6),creamD=M('#e2cda4',.7);
const D=.92,DH=1.98,cx=[-.78,.78];
const sh=new T.Shape();sh.moveTo(-3.2,0);sh.lineTo(3.2,0);sh.lineTo(3.2,4);sh.lineTo(-3.2,4);sh.closePath();for(const x of cx){const h=new T.Path();h.moveTo(x-D/2,0.001);h.lineTo(x-D/2,DH);h.lineTo(x+D/2,DH);h.lineTo(x+D/2,.001);h.closePath();sh.holes.push(h)}
const w=mesh(new T.ShapeGeometry(sh),wm,scene,0,0,-.5);w.castShadow=false;
const wains=(a,b)=>{mesh(RB(b-a,.82,.05),cream,scene,(a+b)/2,.41,-.48).castShadow=false;mesh(RB(b-a,.05,.09),cream,scene,(a+b)/2,.84,-.47);const n=Math.max(1,Math.round((b-a)/.45));for(let i=0;i<n;i++)mesh(RB((b-a)/n-.12,.54,.02),creamD,scene,a+(i+.5)*(b-a)/n,.42,-.45).castShadow=false};
wains(-3.2,cx[0]-D/2-.09);wains(cx[0]+D/2+.09,cx[1]-D/2-.09);wains(cx[1]+D/2+.09,3.2);
mesh(RB(6.4,.12,.1),cream,scene,0,2.95,-.46);
const fl=tex(256,256,(c)=>{for(let i=0;i<2;i++)for(let j=0;j<2;j++){c.fillStyle=(i+j)%2?'#f4e6cb':'#c4573a';c.fillRect(i*128,j*128,128,128);c.strokeStyle='#7d3524';c.lineWidth=2;c.strokeRect(i*128,j*128,128,128)}},7,7);
const f=mesh(new T.PlaneGeometry(8,8),new T.MeshStandardMaterial({map:fl,roughness:.45}),scene,0,0,1);f.rotation.x=-Math.PI/2;
const cl=mesh(new T.PlaneGeometry(8,8),M('#fbf1dc',.9),scene,0,3.6,1);cl.rotation.x=Math.PI/2;cl.castShadow=false;
const doors=[];cx.forEach((x,i)=>{for(const s of[-1,1])mesh(RB(.09,DH+.06,.14),cream,scene,x+s*(D/2+.045),(DH+.06)/2,-.47);mesh(RB(D+.24,.12,.16),cream,scene,x,DH+.06,-.47);
const p=new T.Group();p.position.set(x-(i?-1:1)*D/2,0,-.52);scene.add(p);const dm=M(i?'#3c9a4e':'#d9482f',.5),dd=M(i?'#2f7d3e':'#b33722',.55);const sx=(i?-1:1)*D/2;const pan=mesh(RB(D,DH,.05),dm,p,sx,DH/2,0);pan.castShadow=false;
for(const[y,h]of[[.45,.62],[1.35,.92]])for(const q of[-1,1])for(const zz of[-.027,.027])mesh(RB(.31,h,.012),dd,p,sx+q*.2,y,zz).castShadow=false;
const br=M('#e8b93c',.3,{metalness:.5});for(const zz of[-.06,.06])mesh(S,br,p,sx*1.82,.98,zz,.036);mesh(S,br,p,sx,1.62,.03,.022,.022,.012);
const pl=tex(256,96,(c)=>{c.fillStyle='#e8b93c';c.fillRect(0,0,256,96);c.strokeStyle='#8a6414';c.lineWidth=6;c.strokeRect(6,6,244,84);c.fillStyle='#3a2606';c.font='700 56px Poppins';c.textAlign='center';c.fillText(i?'LÉO':'MARCEL',128,68)});mesh(RB(.24,.09,.012),new T.MeshStandardMaterial({map:pl,roughness:.4}),p,sx,1.8,.032).castShadow=false;
doors.push({p,s:i?1:-1});
// appartement
const R=M(i?'#6c5b9e':'#e0a63e',.9);R.side=T.DoubleSide;const rx=x+(i?.35:-.35),rw=2.1,rd=2.9;const bk=mesh(new T.PlaneGeometry(rw,3),R,scene,rx,1.5,-.5-rd);const ls=mesh(new T.PlaneGeometry(rd,3),R,scene,rx-rw/2,1.5,-.5-rd/2);ls.rotation.y=Math.PI/2;const rs=mesh(new T.PlaneGeometry(rd,3),R,scene,rx+rw/2,1.5,-.5-rd/2);rs.rotation.y=-Math.PI/2;[bk,ls,rs].forEach(o=>o.castShadow=false);
const fl2=mesh(new T.PlaneGeometry(rw,rd),M(i?'#4a3a34':'#a86a3a',.6),scene,rx,.002,-.5-rd/2);fl2.rotation.x=-Math.PI/2;const ce=mesh(new T.PlaneGeometry(rw,rd),M('#efe2c8',.9),scene,rx,2.99,-.5-rd/2);ce.rotation.x=Math.PI/2;ce.castShadow=false;
if(!i){mesh(RB(.5,.62,.03),M('#5b3a22',.6),scene,rx+.45,1.75,-.48-rd);mesh(new T.PlaneGeometry(.42,.54),M('#9cc7d8',.8),scene,rx+.45,1.75,-.46-rd)}
const mt=tex(512,256,(c)=>{c.fillStyle=i?'#6b4a2c':'#4a4a55';c.fillRect(0,0,512,256);c.strokeStyle=i?'#a67a4d':'#7d7d8c';c.lineWidth=12;c.strokeRect(18,18,476,220);c.fillStyle='#f6ead2';c.font='700 74px Poppins';c.textAlign='center';if(i)c.fillText('BIENVENUE',256,154);else{c.font='700 62px Poppins';c.fillText('PAS',256,112);c.fillText('AUJOURD’HUI',256,186)}});
mesh(RB(.8,.02,.42),new T.MeshStandardMaterial({map:mt,roughness:1}),scene,x,.011,.42)});
// applique + plante
mesh(RB(.06,.16,.04),M('#c79a34',.35,{metalness:.5}),scene,0,1.82,-.47);const lamp=mesh(new T.CylinderGeometry(.06,.1,.17,24),new T.MeshStandardMaterial({color:'#fff1c9',emissive:'#ffd27a',emissiveIntensity:1.1}),scene,0,1.96,-.4);lamp.castShadow=false;
const pot=mesh(lathe([[.001,0],[.1,0],[.13,.12],[.15,.22],[.13,.23],[.001,.2]]),M('#efe7da',.5),scene,-1.62,0,-.25);for(let i=0;i<11;i++){const a=i*2.4,l=mesh(S,M(i%2?'#3f9a55':'#2f7f45',.7),scene,-1.62+Math.cos(a)*.11,.42+(i%4)*.08,-.25+Math.sin(a)*.09,.045,.2,.018);l.rotation.set(Math.sin(a)*.6,-a,-Math.cos(a)*.6)}
return{doors,cx}}

// Extrait « cameras » : interphone, hall, cabine. frame(i) dessine l'image i (15 i/s) en 540x960
const O=window.outils,{T,V,P,pose,hall,mats,vue,cam,spot,pt}=O;const TL=await(await fetch('cam_tl.json?'+Math.random())).json(),e=TL.ev;const ss=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t;
let S=null;const init=async()=>{const A=await P('LINA_PEINT'),Z=await P('ALBIN_PEINT'),sc=new T.Scene();sc.background=new T.Color('#050706');const G=hall(sc,mats({pa:'#4d5a4c',pb:'#5f6d5a',mn:12}),{ouvert:1,etage:4,hx:1.75});
 const gA=pose(sc,A,{x:-.62,z:.35,ry:2.55,h:.42,t:[0,0,0],f:{}}),gZ=pose(sc,Z,{x:.1,z:-2.15,ry:.28,h:.46,s:1.12,t:[0,0,0],f:{}});
 const hem=new T.HemisphereLight('#dfe8df','#4a4438',.3);sc.add(hem);const haut=spot(sc,'#fff1d0',13,[0,3.6,.6],[-.1,0,-.3],1.0,.7),cab=pt(sc,'#fff3dc',9,[0,2.45,-2.4],3.2),ap=[-1,1].map(s=>pt(sc,'#ffe0b0',4,[s*1.98,2.25,-1.25],3)),inter=spot(sc,'#eaf4ff',1.15,[.3,2.12,2.5],[0,1.6,1.5],.8,.9);
 // larmes
 const lm=new T.MeshStandardMaterial({color:'#dfeeff',roughness:.05,transparent:true,opacity:.75}),lar=[-1,1,-1].map(()=>{const m=new T.Mesh(new T.SphereGeometry(1,18,14),lm);m.scale.set(.006,.011,.005);Z.H.add(m);return m});
 const ch=Z.chapeau.clone();ch.position.set(.22,.0,-2.35);ch.rotation.set(.0,.6,.05);const b=new T.Box3().setFromObject(ch);ch.position.y-=b.min.y-.012;sc.add(ch);S={A,Z,sc,G,gA,gZ,haut,cab,ap,inter,lar,ch,hem}};
const br=N=>N.arms;const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),tr=(t,f,p=0)=>Math.sin(t*f+p)*.6+Math.sin(t*f*1.73+p*2)*.4;
const tete=(N,x,y,z)=>N.H.rotation.set(x,y,z,'YXZ');
const main=(N,k,p,c,r)=>N.arms[k].set(N.sh[k],V(...p),V(...(c||[(k?1:-1)*.8,-.4,-.7])),r||null);
const env=(w,t)=>TL.EN[w][Math.min(TL.N-1,Math.max(0,Math.round(t*30)))];
window.frame=async(i,W=540,H=960)=>{if(!S)await init();const t=i/15,{A,Z,sc,G,gA,gZ}=S;const c1=t<e.hall,c3=t>=e.cabine;let c;S.ch.visible=c3;S.inter.visible=c1;gA.visible=!c3;gZ.visible=!c3;S.lar.forEach(l=>l.visible=c1);S.haut.intensity=13;S.cab.intensity=9;
 if(c1){ // interphone : M. Albin en larmes, trop près
  G.userData.regle(0,4);gA.visible=false;const f=ss(t/.5),coup=Math.max(0,Math.sin(t*17))*(t<.8?1:0);gZ.position.set(.01+.012*tr(t,3.1),0,1.66+.07*ss((t-.6)/2.6)-.02*coup);gZ.rotation.y=.03*tr(t,2.2);const m=env('Z',t),san=.012*tr(t,21)*(1-m[0]*.5);tete(Z,.02+san+.05*m[0]-.05*ss((t-2.6)/.4)*(1-ss((t-3.6)/.5)),.10*tr(t,2.7,1)+(t>1.9&&t<2.6?.13*Math.sin((t-1.9)*9):0),.05*tr(t,1.9));Z.G.updateMatrixWorld(true);const cli=(t>1.55&&t<1.69)||(t>4.55&&t<4.72)?.08:1;Z.visage({open:.98*cli,low:.25,bi:-.85,bh:.012,smile:-.95+.3*m[0],talk:m[0]*1.05,wide:m[1],lx:.12*tr(t,4.1),ly:.02});
  S.lar.forEach((l,k)=>{const s=[-1,1,-1][k],u=((t*.42+k*.37)%1),y=.232-u*.115;l.position.set(s*(.072+.012*u),y,.0);const H0=Z.J;let z=.2;l.position.z=.19-u*.004;l.scale.y=.011+.009*u});
  main(Z,0,[-.2,.62+.0*f,.2]);main(Z,1,[.17+.01*tr(t,8),.97+.015*tr(t,9)-.05*coup,.33+.05*coup],[.9,-.5,-.2],[-1.5,.1,.15]);
  c=cam(80,[.07,1.8,2.5],[.0,1.86,1.5]);c.rotation.z+=.02}
 else if(!c3){const k=t-e.hall,f=ss((t-e.ferme)/1.7),et=t<e.ferme+1.9?4:mix(4,-3.2,Math.pow(Math.min(1,(t-e.ferme-1.9)/1.75),1.35));G.userData.regle(1-f,et);S.haut.intensity=13*(t>e.ferme+2.9?(.75+.25*Math.sign(Math.sin(t*43)*Math.sin(t*17))):1);S.cab.intensity=f>.97?0:9;gZ.position.set(.1,0,-2.15);gZ.rotation.y=.28;gZ.visible=f<.98;
  const m=env('Z',t),sal=ss((k-.35)/.4)*(1-ss((k-1.9)/.5));tete(Z,-.26-.05*sal,.24+.03*tr(t,1.1),.1*sal);Z.visage({open:.95*((k>1.9&&k<2.03)?.08:1),bi:0,smile:1.05,talk:m[0],wide:m[1],lx:.25,ly:.55});main(Z,0,[mix(-.24,-.36,sal),mix(.5,.86,sal),mix(.05,.34,sal)],[-.8,-.4,-.5]);main(Z,1,[.24,.48,.05]);
  const n=env('L',t),pe=ss((t-7.4)/.35),rec=ss((t-7.5)/.6),el=ss((t-e.ferme+.1)/.55);gA.position.set(-.60-.03*rec+.28*el,0,.35+.26*rec-.55*el);gA.rotation.y=2.55+.0*pe;A.B.rotation.x=.1*el;tete(A,-.06+.03*n[0],.32-.12*el,.02*tr(t,3));A.visage({open:1.08,bi:-.5,smile:-.5,talk:n[0],wide:n[1],lx:.2,ly:.1});
  main(A,0,[mix(-.23,-.12,pe),mix(.48,.9,pe)+.1*el,mix(.06,.3,pe)+.1*el]);main(A,1,[mix(.23,.16,pe),mix(.48,.82,pe)+.14*el,mix(.06,.33,pe)+.1*el]);
  if(t>e.ferme+3.25&&t<e.ferme+3.5){gA.visible=false} // le bug : trois images sans elle
  c=cam(59,[1.72,3.4,2.75],[-.44,1.1,-1.0]);c.rotation.z+=.035}
 else{const k=t-e.cabine;G.userData.regle(0,-1);S.cab.intensity=9*(Math.sin(k*31)*Math.sin(k*13.3)>.55?.12:1)*(k>2.35?0:1);S.haut.intensity=0;S.inter.visible=true;S.inter.position.set(-.1,2.5,-2.1);S.inter.target.position.set(.22,0,-2.35);S.inter.intensity=(k>2.35?.25:5.5);S.ap.forEach(a=>a.intensity=0);S.hem.intensity=.22*(k>2.35?.15:1);c=cam(78-7*ss((k-.5)/1.6),[-.66,2.5,-1.86],[.2,.05,-2.42]);c.rotation.z-=.05}
 if(!c3){S.ap.forEach(a=>a.intensity=4);S.hem.intensity=.3}
 sc.updateMatrixWorld(true);return vue(sc,c,W,H,T.ACESFilmicToneMapping,c1?1.05:1.15)};

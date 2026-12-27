// Boyas de las puertas: balizas de playa de metro y medio, de polietileno gastado por el sol, con linterna arriba. Roja a la izquierda, amarilla a la derecha
import * as THREE from 'three';
import {worldMat,LITE} from './gl.js';
import {rng} from './world.js';
export const lienzo=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
// material de baliza: se queda nítida aunque el resto se desenfoque con la velocidad
export const nit=o=>{const m=new THREE.MeshPhysicalMaterial(o);m.userData.nit=1;return m};
// une varias piezas en una sola malla
export const une=L=>{const P=[],N=[],U=[],I=[];for(const g of L){const o=P.length/3,p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv;for(let i=0;i<p.count;i++){P.push(p.getX(i),p.getY(i),p.getZ(i));N.push(n.getX(i),n.getY(i),n.getZ(i));U.push(u.getX(i),u.getY(i))}if(g.index)for(const i of g.index.array)I.push(i+o);else for(let i=0;i<p.count;i++)I.push(i+o)}const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(P,3));q.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));q.setIndex(I);return q};
// manda toda la pieza a un punto del dibujo, para darle un color liso
export const liso=(g,u,v)=>{const a=g.attributes.uv;for(let i=0;i<a.count;i++)a.setXY(i,u,v);return g};
// perfil de abajo arriba [radio, altura]; se reparte por longitud para que el dibujo no se estire
const PERFIL=[[0,-.42],[.25,-.42],[.39,-.31],[.455,-.12],[.47,.03],[.45,.15],[.385,.235],[.27,.275],[.225,.33],[.20,.55],[.178,.90],[.160,1.17],[.163,1.20],[.172,1.215],[.172,1.255],[.155,1.27],[.09,1.275]];
function torno(){const s=[0];for(let i=1;i<PERFIL.length;i++)s.push(s[i-1]+Math.hypot(PERFIL[i][0]-PERFIL[i-1][0],PERFIL[i][1]-PERFIL[i-1][1]));const T=s[s.length-1],n=LITE?20:34,pts=[],alt=[];for(let k=0;k<=n;k++){const t=k/n*T;let i=1;while(i<s.length-1&&s[i]<t)i++;const f=(t-s[i-1])/(s[i]-s[i-1]||1),r=PERFIL[i-1][0]+(PERFIL[i][0]-PERFIL[i-1][0])*f,y=PERFIL[i-1][1]+(PERFIL[i][1]-PERFIL[i-1][1])*f;pts.push(new THREE.Vector2(r,y));alt.push(y)}
 const g=new THREE.LatheGeometry(pts,LITE?14:28);return{g,v:y=>{let k=0;while(k<n&&alt[k]<y)k++;return k/n}}}
export function boyas(max=48){const{g,v}=torno(),W=512,H=1024,Y=y=>H*(1-v(y)*.96),piezas=[g];{const u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setY(i,u.getY(i)*.96)}
 // defensa de goma, nervios del molde, asas y tapa de la linterna: tiran de la franja oscura o de la clara de lo alto del dibujo
 const osc=q=>liso(q,.25,.985),col=q=>liso(q,.75,.985);
 piezas.push(osc(new THREE.TorusGeometry(.465,.032,LITE?4:7,LITE?14:28).rotateX(Math.PI/2).translate(0,.05,0)));
 if(!LITE)for(let i=0;i<4;i++)piezas.push(col(new THREE.BoxGeometry(.026,.80,.026).translate(.196,.74,0).rotateZ(.052).rotateY(i*Math.PI/2+.4)));
 for(const s of[1,-1])piezas.push(osc(new THREE.TorusGeometry(.055,.013,LITE?4:6,LITE?8:14).translate(s*.33,.285,0)));
 piezas.push(osc(new THREE.CylinderGeometry(.088,.095,.035,LITE?10:20).translate(0,1.29,0)),osc(new THREE.CylinderGeometry(.03,.085,.045,LITE?10:20).translate(0,1.455,0)));
 const geo=une(piezas);
 const pinta=(c,cl,sem)=>lienzo(W,H,x=>{const r=rng(sem);x.fillStyle=c;x.fillRect(0,0,W,H);
  // más comida por el sol arriba, juntas del molde
  const g1=x.createLinearGradient(0,Y(1.27),0,Y(.1));g1.addColorStop(0,cl);g1.addColorStop(1,c);x.globalAlpha=.55;x.fillStyle=g1;x.fillRect(0,Y(1.27),W,Y(.1)-Y(1.27));x.globalAlpha=1;x.fillStyle='rgba(0,0,0,.10)';for(const a of[128,384])x.fillRect(a,0,3,H);
  // cinta reflectante, sucia por abajo
  const a=Y(1.02),b=Y(.88);x.fillStyle='#d9dad4';x.fillRect(0,a,W,b-a);x.fillStyle='rgba(120,124,120,.35)';for(let i=0;i<W;i+=10)for(let j=a;j<b;j+=9)x.fillRect(i+(j/9&1)*5,j,1.2,5);const g2=x.createLinearGradient(0,a,0,b);g2.addColorStop(.6,'rgba(70,60,40,0)');g2.addColorStop(1,'rgba(70,60,40,.35)');x.fillStyle=g2;x.fillRect(0,a,W,b-a);
  // chorretones, roces y manchas
  for(let i=0;i<150;i++){const u=r()*W,t=Y(1.2-r()*1.1),l=20+r()*r()*230;const q=x.createLinearGradient(0,t,0,t+l),k=r()<.6?'44,34,22':'255,252,240';q.addColorStop(0,`rgba(${k},${.05+r()*.13})`);q.addColorStop(1,`rgba(${k},0)`);x.fillStyle=q;x.fillRect(u,t,1.5+r()*7,l)}
  for(let i=0;i<900;i++){x.fillStyle=`rgba(${r()<.5?'30,26,20':'255,250,240'},${r()*.10})`;x.fillRect(r()*W,Y(1.27)+r()*(H-Y(1.27)),1+r()*r()*14,1+r()*2.4)}
  for(let i=0;i<40;i++){x.strokeStyle=`rgba(${r()<.5?'255,250,245':'40,30,24'},${.10+r()*.18})`;x.lineWidth=.8+r()*1.4;x.beginPath();const u=r()*W,w=Y(.30)+r()*150;x.moveTo(u,w);x.lineTo(u+r()*60-30,w+r()*26-13);x.stroke()}
  // línea de flotación: mojado, verdín y percebes
  const f=x.createLinearGradient(0,Y(.17),0,Y(-.10));f.addColorStop(0,'rgba(24,26,16,0)');f.addColorStop(.55,'rgba(36,42,20,.50)');f.addColorStop(1,'rgba(30,36,20,.92)');x.fillStyle=f;x.fillRect(0,Y(.17),W,H-Y(.17));for(let i=0;i<700;i++){const w=Y(.12)+r()*r()*180;x.fillStyle=r()<.55?`rgba(66,78,34,${.25+r()*.4})`:`rgba(172,168,146,${.15+r()*.4})`;x.beginPath();x.arc(r()*W,w,1+r()*3.2,0,7);x.fill()}
  // franja de arriba: goma negra y color liso para las piezas sueltas
  x.fillStyle='#17191b';x.fillRect(0,0,W/2,H*.035);x.fillStyle=c;x.fillRect(W/2,0,W/2,H*.035)});
 const mk=(...a)=>{const m=new THREE.InstancedMesh(geo,worldMat(nit({map:pinta(...a),roughness:.58,clearcoat:.10,clearcoatRoughness:.5})),max);m.frustumCulled=false;m.castShadow=m.receiveShadow=true;return m};
 // linternas: un punto de luz pequeño en cada boya
 const lin=c=>{const m=new THREE.InstancedMesh(new THREE.CylinderGeometry(.062,.066,.13,LITE?8:18).translate(0,1.37,0),worldMat(nit({color:c,roughness:.18,clearcoat:.8,clearcoatRoughness:.1,emissive:c,emissiveIntensity:.8})),max);m.frustumCulled=false;m.castShadow=false;return m};
 return{R:mk('#c23a1c','#e0805f',11),Y:mk('#dda007','#f0cd6a',23),lR:lin('#ff3a1c'),lY:lin('#ffae1a')}}

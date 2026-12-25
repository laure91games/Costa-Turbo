// Objetos que se recogen. En el contrarreloj, banderas naranjas (+1 s), banderas amarillas con cronómetro (+5 s) y globos sobre los saltos (+5 s);
// en la carrera, banderas azules que cargan turbo. Van en un asta con su flotador, como las de los palangres
import * as THREE from 'three';
import {worldMat,LITE} from './gl.js';
import {une,liso,lienzo} from './boyas.js';
const O=new THREE.Object3D(),NX=LITE?7:12,NY=LITE?3:5,VX=.62,VZ=-.78; // viento
const lona=(w,h,c,f)=>lienzo(w,h,x=>{x.fillStyle=c;x.fillRect(0,0,w,h);f(x);
 x.fillStyle='rgba(0,0,0,.16)';x.fillRect(0,0,w,h*.045);x.fillRect(0,h*.955,w,h*.045);x.fillStyle='rgba(255,255,255,.55)';x.fillRect(0,0,w*.05,h);x.strokeStyle='rgba(0,0,0,.22)';x.lineWidth=1.5;x.setLineDash([5,4]);for(const y of[h*.055,h*.945]){x.beginPath();x.moveTo(0,y);x.lineTo(w,y);x.stroke()}x.beginPath();x.moveTo(w*.055,0);x.lineTo(w*.055,h);x.stroke();
 for(let i=0;i<w*2;i++){x.fillStyle=`rgba(${i%2?'255,255,255':'0,0,0'},${Math.random()*.05})`;x.fillRect(Math.random()*w,Math.random()*h,1,2+Math.random()*7)}});
const letra=(x,t,px,cx,cy,c)=>{x.fillStyle=c;x.textAlign='center';x.textBaseline='middle';x.font=`italic 900 ${px}px "Saira Condensed","Arial Narrow",sans-serif`;x.fillText(t,cx,cy)};
// asta de fibra con flotador de corcho y banderola de tela
function asta(alto){const s=LITE?6:9;return une([liso(new THREE.CylinderGeometry(.014,.021,alto+.55,s).translate(0,(alto-.55)/2,0),.25,.5),liso(new THREE.SphereGeometry(.028,s,s).translate(0,alto,0),.25,.5),liso(new THREE.SphereGeometry(.165,LITE?9:15,LITE?7:10).scale(1,.86,1).translate(0,.075,0),.75,.5),liso(new THREE.CylinderGeometry(.05,.05,.12,s).translate(0,.19,0),.25,.5)])}
class Tela{ // una misma ondulación para todas las banderas de su tamaño; el giro de cada una las distingue
 constructor(w,h,y){this.w=w;this.h=h;this.y=y;const g=this.g=new THREE.PlaneGeometry(1,1,NX,NY);for(const k of['position','normal'])g.attributes[k].setUsage(THREE.DynamicDrawUsage);this.pon(0)}
 pon(t){const p=this.g.attributes.position,n=this.g.attributes.normal;let k=0;for(let j=0;j<=NY;j++)for(let i=0;i<=NX;i++,k++){const u=i/NX,v=.5-j/NY,a=u*5.6-t*8.2+v*.9,b=u*10.5-t*13+v*2.2,A=.105*this.w*Math.pow(u,.8),z=A*(Math.sin(a)+.33*Math.sin(b)),dz=A*(Math.cos(a)*5.6+.33*Math.cos(b)*10.5)/this.w;p.setXYZ(k,.018+u*this.w*.965,this.y+v*this.h-u*u*this.h*.13,z);const l=1/Math.hypot(dz,1);n.setXYZ(k,-dz*l,0,l)}p.needsUpdate=n.needsUpdate=true}}
export class Premios{
 constructor(scene,items){
  const tela=m=>worldMat(new THREE.MeshPhysicalMaterial({map:m,roughness:.82,side:THREE.DoubleSide,emissive:'#ffffff',emissiveMap:m,emissiveIntensity:.26}));
  const palo=lienzo(8,4,x=>{x.fillStyle='#d8d4c8';x.fillRect(0,0,4,4);x.fillStyle='#e2551c';x.fillRect(4,0,4,4)});palo.generateMipmaps=false;palo.minFilter=THREE.NearestFilter;palo.magFilter=THREE.NearestFilter;const mp=worldMat(new THREE.MeshPhysicalMaterial({map:palo,roughness:.5,clearcoat:.2,clearcoatRoughness:.4}));
  const uno=lona(384,256,'#e8501c',x=>letra(x,'+1',214,196,140,'#fff6ea')),cinco=lona(512,320,'#f2b90c',x=>{x.strokeStyle='#17191b';x.lineWidth=17;x.beginPath();x.arc(146,176,84,0,7);x.stroke();x.fillStyle='#17191b';x.fillRect(130,58,32,26);x.lineWidth=13;x.lineCap='round';x.beginPath();x.moveTo(146,176);x.lineTo(146,122);x.moveTo(146,176);x.lineTo(182,196);x.stroke();letra(x,'+5',214,366,178,'#17191b')}),rayo=lona(384,256,'#0f7f96',x=>{x.fillStyle='#fdf6e6';x.beginPath();for(const[a,b]of[[214,24],[118,146],[182,146],[160,232],[268,102],[204,102],[242,24]])x.lineTo(a,b);x.fill()});
  const I=(g,m,n)=>{const q=new THREE.InstancedMesh(g,m,n);q.frustumCulled=false;q.castShadow=q.receiveShadow=true;q.visible=false;scene.add(q);return q};
  this.T1=new Tela(.80,.52,1.42);this.T5=new Tela(1.22,.76,2.02);
  this.a=I(asta(1.70),mp,72);this.a1=I(this.T1.g,tela(uno),72);this.at=I(this.T1.g,tela(rayo),72);
  this.b=I(asta(2.42),mp,16);this.b5=I(this.T5.g,tela(cinco),16);
  // globo: látex tenso, con su nudo, el hilo y un peso flotando
  const pf=[[0,-.60],[.03,-.60],[.045,-.565],[.02,-.545],[.09,-.50],[.24,-.38],[.38,-.20],[.455,.02],[.45,.20],[.36,.38],[.20,.50],[0,.545]].map(a=>new THREE.Vector2(...a)),gl=new THREE.LatheGeometry(new THREE.SplineCurve(pf.slice(4)).getPoints(LITE?14:30),LITE?18:40),nudo=liso(new THREE.LatheGeometry(pf.slice(0,5),10),.02,.02),map=lienzo(1024,512,x=>{x.fillStyle='#d9a316';x.fillRect(0,0,1024,512);for(let i=0;i<3;i++)letra(x,'+5',170,171+i*341,236,'#fffaf0')});
  this.g=I(une([gl,nudo]),worldMat(new THREE.MeshPhysicalMaterial({map,roughness:.24,clearcoat:.9,clearcoatRoughness:.08,emissive:'#ffffff',emissiveMap:map,emissiveIntensity:.4})),8);
  this.h=I(une([liso(new THREE.CylinderGeometry(.006,.006,1,4,1,true).translate(0,.5,0),.25,.5)]),mp,8);this.w=I(liso(new THREE.SphereGeometry(.15,LITE?10:18,LITE?8:12),.75,.5),mp,8);this.h.castShadow=false;
  this.m=[this.a,this.a1,this.at,this.b,this.b5,this.g,this.h,this.w];this.set(items)}
 // turbo: banderas de la carrera
 set(items,turbo=false){this.items=items;this.turbo=turbo;this.A=items.filter(q=>q.k==='aro').slice(0,72);this.B=items.filter(q=>q.k==='reloj'&&!q.air).slice(0,16);this.G=items.filter(q=>q.k==='reloj'&&q.air).slice(0,8);const n=(m,k)=>{m.count=Math.max(1,k);if(!k){O.position.set(0,-99,0);O.rotation.set(0,0,0);O.scale.setScalar(1e-3);O.updateMatrix();m.setMatrixAt(0,O.matrix);m.instanceMatrix.needsUpdate=true}};n(this.a,this.A.length);n(this.a1,turbo?0:this.A.length);n(this.at,turbo?this.A.length:0);n(this.b,this.B.length);n(this.b5,this.B.length);for(const m of[this.g,this.h,this.w])n(m,this.G.length)}
 show(v){for(const m of this.m)m.visible=v}
 update(t,dt,W){for(const q of this.items){const k=q.on?1:-1;q.a=Math.max(0,Math.min(1,(q.a??1)+k*dt*(q.on?2:3.4)))}this.T1.pon(t);this.T5.pon(t*.86+3);
  // la tela se abre a lo ancho del recorrido, siempre hacia la derecha, para que se lea al llegar
  const pie=(q,i)=>{const h=q.h=W.h(q.x,q.z),a=W.h(q.x+.7,q.z)-h,b=W.h(q.x,q.z+.7)-h,s=q.on?q.a:q.a>0?q.a:0,ex=-q.tz,ez=q.tx;O.position.set(q.x,h+(q.on?0:(1-q.a)*1.7),q.z);O.rotation.set(b*.9+Math.sin(t*1.3+i*1.9)*.07,0,-a*.9+Math.cos(t*1.1+i*2.7)*.07,'XYZ');O.rotateY(Math.atan2(-ez,ex)+Math.sin(t*.8+i*2.1)*.22);O.scale.setScalar(Math.max(1e-4,s));O.updateMatrix()};
  const m1=this.turbo?this.at:this.a1;this.A.forEach((q,i)=>{pie(q,i);this.a.setMatrixAt(i,O.matrix);m1.setMatrixAt(i,O.matrix)});this.B.forEach((q,i)=>{pie(q,i+7);this.b.setMatrixAt(i,O.matrix);this.b5.setMatrixAt(i,O.matrix)});
  this.G.forEach((q,i)=>{const s=q.on?q.a:q.a>0?q.a*(1+.8*(1-q.a)):0,dx=VX*.35+Math.sin(t*.9+i)*.28,dz=VZ*.35+Math.cos(t*.7+i*2)*.28,h=q.h=0,w=W.h(q.x-dx,q.z-dz),y=q.y+Math.sin(t*1.5+i)*.10+(q.on?0:(1-q.a)*2.2);
   O.position.set(q.x,y,q.z);O.rotation.set(dz*.28,t*.35+i*2,-dx*.28,'XYZ');O.scale.setScalar(Math.max(1e-4,s*1.12));O.updateMatrix();this.g.setMatrixAt(i,O.matrix);
   const L=y-.66-w,v=q.on?1:1e-4;O.position.set(q.x-dx,w,q.z-dz);O.rotation.set(Math.atan2(dz,L),0,-Math.atan2(dx,L),'XYZ');O.scale.set(v,Math.max(1e-4,L*v),v);O.updateMatrix();this.h.setMatrixAt(i,O.matrix);O.scale.setScalar(1);O.position.y=w+.02;O.updateMatrix();this.w.setMatrixAt(i,O.matrix)});
  for(const m of this.m)if(m.visible)m.instanceMatrix.needsUpdate=true}
}

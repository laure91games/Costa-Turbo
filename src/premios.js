// Objetos del contrarreloj: flotadores a rayas (+1 s) y cronómetros dorados (+5 s)
import * as THREE from 'three';
import {worldMat,LITE} from './gl.js';
const join=L=>{const P=[],N=[],U=[],I=[];for(const g of L){const o=P.length/3,p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv;P.push(...p.array);N.push(...n.array);U.push(...u.array);if(g.index)for(const i of g.index.array)I.push(i+o);else for(let i=0;i<p.count;i++)I.push(i+o)}const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(P,3));q.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));q.setIndex(I);return q};
const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
const O=new THREE.Object3D();
export class Premios{
 constructor(scene,items){
  const rayas=cv(1024,128,x=>{for(let i=0;i<8;i++){x.fillStyle=i%2?'#f6f1e6':'#f2452b';x.fillRect(i*128,0,128,128);x.fillStyle='rgba(20,10,5,.16)';x.fillRect(i*128-2,0,4,128)}x.fillStyle='rgba(20,10,5,.13)';x.fillRect(0,62,1024,3)});
  const mr=worldMat(new THREE.MeshPhysicalMaterial({map:rayas,roughness:.32,clearcoat:.8,clearcoatRoughness:.18}));this.a=new THREE.InstancedMesh(new THREE.TorusGeometry(1.06,.37,LITE?10:22,LITE?28:56).rotateX(Math.PI/2),mr,72);
  const pf=[[0,-.17],[.80,-.17],[.93,-.13],[1,-.05],[1,.05],[.93,.13],[.80,.17],[0,.17]].map(p=>new THREE.Vector2(...p)),caja=new THREE.LatheGeometry(pf,LITE?28:56).rotateX(Math.PI/2).toNonIndexed();caja.computeVertexNormals();
  {const p=caja.attributes.position,n=caja.attributes.normal;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),r=Math.hypot(x,y);if(r>.78){const k=Math.min(1,(r-.78)/.16);const v=new THREE.Vector3(x/r*k,y/r*k,Math.sign(z)*(1-k)+z*2).normalize();n.setXYZ(i,v.x,v.y,v.z)}}}
  const cil=(r,h,x,y,a=0)=>new THREE.CylinderGeometry(r,r,h,24).rotateZ(a).translate(x,y,0),oro=join([caja,cil(.12,.24,0,1.08),cil(.19,.13,0,1.23),new THREE.TorusGeometry(.25,.045,12,32).translate(0,1.46,0),cil(.085,.22,.74,.80,-.74),cil(.085,.22,-.74,.80,.74)]);
  const cara=cv(512,512,x=>{x.fillStyle='#fbf6e8';x.fillRect(0,0,512,512);x.translate(256,256);x.strokeStyle='#d92f0a';x.lineWidth=26;x.beginPath();x.arc(0,0,214,-Math.PI/2,Math.PI*.18);x.stroke();for(let i=0;i<60;i++){x.save();x.rotate(i*Math.PI/30);x.fillStyle='#14171a';x.fillRect(-(i%5?2:5),-246,i%5?4:10,i%5?20:38);x.restore()}x.fillStyle='#d92f0a';x.textAlign='center';x.textBaseline='middle';x.font='italic 900 300px "Saira Condensed","Arial Narrow",sans-serif';x.fillText('+5',-8,20)});
  const disco=join([new THREE.CircleGeometry(.80,48).translate(0,0,.176),new THREE.CircleGeometry(.80,48).rotateY(Math.PI).translate(0,0,-.176)]);
  this.b=new THREE.InstancedMesh(oro,worldMat(new THREE.MeshPhysicalMaterial({color:'#e9ab1e',metalness:1,roughness:.2,clearcoat:.6,clearcoatRoughness:.1,envMapIntensity:1.2})),16);
  this.c=new THREE.InstancedMesh(disco,worldMat(new THREE.MeshPhysicalMaterial({map:cara,roughness:.35,emissive:'#ffffff',emissiveMap:cara,emissiveIntensity:.55})),16);
  this.m=[this.a,this.b,this.c];for(const m of this.m){m.frustumCulled=false;m.castShadow=m.receiveShadow=true;m.visible=false;scene.add(m)}this.c.castShadow=false;this.set(items)}
 set(items){this.items=items;this.A=items.filter(q=>q.k==='aro').slice(0,72);this.B=items.filter(q=>q.k==='reloj').slice(0,16);this.a.count=this.A.length;this.b.count=this.c.count=this.B.length}
 show(v){for(const m of this.m)m.visible=v}
 update(t,dt,W){for(const q of this.items){const k=q.on?1:-1;q.a=Math.max(0,Math.min(1,(q.a??1)+k*dt*(q.on?2:3.4)))}
  const pop=q=>q.on?q.a:q.a>0?q.a*(1+.55*(1-q.a)):0;
  this.A.forEach((q,i)=>{const h=W.h(q.x,q.z),a=(W.h(q.x+1,q.z)-h),b=(W.h(q.x,q.z+1)-h),s=pop(q);q.h=h;O.position.set(q.x,h+.10+(1-q.a)*(q.on?0:1.5),q.z);O.rotation.set(b*.8,t*.25+i,-a*.8,'YXZ');O.rotation.set(Math.atan(b)*.9,0,-Math.atan(a)*.9,'XYZ');O.rotateY(t*.3+i*1.7);O.scale.setScalar(Math.max(1e-4,s*1.12));O.updateMatrix();this.a.setMatrixAt(i,O.matrix)});
  this.B.forEach((q,i)=>{const h=q.air?0:W.h(q.x,q.z),s=pop(q);q.h=h;O.position.set(q.x,h*.6+q.y+Math.sin(t*2+i)*.13+(1-q.a)*(q.on?0:1.4),q.z);O.rotation.set(0,Math.atan2(q.tx,q.tz)+Math.PI+Math.sin(t*1.3+i)*.75+(q.on?0:(1-q.a)*9),0,'XYZ');O.scale.setScalar(Math.max(1e-4,s*(q.air?1.35:1.15)));O.updateMatrix();this.b.setMatrixAt(i,O.matrix);this.c.setMatrixAt(i,O.matrix)});
  for(const m of this.m)m.instanceMatrix.needsUpdate=true}
}

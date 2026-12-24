// Elementos del circuito: carriles de turbo, barreras de flotadores y arco del atajo. Todo flota con las olas
import * as THREE from 'three';
import {course} from './world.js';
import {carriles,vallas,fixed} from './sim.js';
import {worldMat,LITE} from './gl.js';
const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
const O=new THREE.Object3D(),A=new THREE.Vector3(),NX=3,NZ=9;
export class Pista{
 constructor(scene){this.g=new THREE.Group();scene.add(this.g);this.n=0;
  // carril: estera oscura con flechas luminosas que corren hacia delante, entre dos tubos hinchables
  const dib=(f,c)=>cv(256,256,x=>{x.fillStyle=f;x.fillRect(0,0,256,256);if(f!=='#000'){for(let i=0;i<256;i+=16){x.fillStyle='rgba(255,255,255,.035)';x.fillRect(0,i,256,2)}}x.fillStyle=c;for(const y of[0,256]){x.beginPath();x.moveTo(28,y-26);x.lineTo(128,y-126);x.lineTo(228,y-26);x.lineTo(228,y+34);x.lineTo(128,y-66);x.lineTo(28,y+34);x.fill()}});
  this.mapa=dib('#14181b','#ff7a1a');this.luz=dib('#000','#ff8a24');for(const t of[this.mapa,this.luz]){t.wrapS=t.wrapT=THREE.RepeatWrapping}
  const mat=worldMat(new THREE.MeshPhysicalMaterial({map:this.mapa,emissiveMap:this.luz,emissive:'#ffffff',emissiveIntensity:1.5,roughness:.5,side:THREE.DoubleSide}));this.mat=mat;
  this.car=carriles.map(q=>{const p=new Float32Array(NX*NZ*3),uv=[],ix=[];for(let j=0;j<NZ;j++)for(let i=0;i<NX;i++){uv.push(i/(NX-1),j/(NZ-1)*q.L/4.6);if(i<NX-1&&j<NZ-1){const a=j*NX+i;ix.push(a,a+1,a+NX,a+1,a+NX+1,a+NX)}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);const m=new THREE.Mesh(g,mat);m.frustumCulled=false;m.receiveShadow=true;this.g.add(m);return{q,m,h:new Float32Array(NX*NZ)}});
  this.tub=new THREE.InstancedMesh(new THREE.CapsuleGeometry(.27,1.62,LITE?2:8,LITE?8:20).rotateX(Math.PI/2),worldMat(new THREE.MeshPhysicalMaterial({color:'#e8ab00',roughness:.4,clearcoat:.4,clearcoatRoughness:.25})),Math.max(1,carriles.length*2*(NZ-1)));
  // barreras: flotadores naranjas y blancos ensartados
  this.flo=[];for(const v of vallas){const n=Math.max(1,Math.round(v.h*2/2.05));for(let i=0;i<n;i++){const d=(i+.5)/n*2*v.h-v.h;this.flo.push({x:v.x+v.ux*d,z:v.z+v.uz*d,ux:v.ux,uz:v.uz,c:i%4===3})}}
  this.val=new THREE.InstancedMesh(new THREE.CapsuleGeometry(.42,1.05,LITE?4:10,LITE?12:24).rotateX(Math.PI/2),worldMat(new THREE.MeshPhysicalMaterial({color:'#ffffff',roughness:.42,clearcoat:.35,clearcoatRoughness:.3})),Math.max(1,this.flo.length));
  const c=new THREE.Color();this.flo.forEach((f,i)=>this.val.setColorAt(i,c.set(f.c?'#f1eee6':'#f0520c')));
  for(const m of[this.tub,this.val]){m.frustumCulled=false;m.castShadow=m.receiveShadow=true;this.g.add(m)}this.tub.count=carriles.length*2*(NZ-1);this.val.count=this.flo.length;
  // arco del atajo
  this.arc=course.atajos.filter(q=>q.arco).map(q=>{const j=2,g=new THREE.Group(),w=7.4,pts=[];for(let i=0;i<=24;i++){const a=i/24*Math.PI;pts.push(new THREE.Vector3(Math.cos(a)*w,Math.pow(Math.sin(a),.55)*5.4-.7,0))}
   const ray=cv(2048,64,x=>{for(let i=0;i<24;i++){x.fillStyle=i%2?'#14181b':'#f2b705';x.fillRect(i*85.4,0,86,64)}}),t=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),LITE?40:90,.55,LITE?10:24),worldMat(new THREE.MeshPhysicalMaterial({map:ray,roughness:.42,clearcoat:.4,clearcoatRoughness:.25})));g.add(t);
   const txt=cv(1024,256,x=>{x.fillStyle='#14181b';x.fillRect(0,0,1024,256);x.fillStyle='#f2b705';x.font='italic 900 216px "Saira Condensed","Arial Narrow",sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText('ATAJO',512,142)});for(const s of[1,-1]){const b=new THREE.Mesh(new THREE.PlaneGeometry(6.4,1.6),worldMat(new THREE.MeshStandardMaterial({map:txt,roughness:.6,emissive:'#ffffff',emissiveMap:txt,emissiveIntensity:.25})));b.position.set(0,3.25,s*.1);if(s<0)b.rotation.y=Math.PI;g.add(b)}
   g.traverse(o=>{o.castShadow=o.receiveShadow=true});g.position.set(q.x[j],0,q.z[j]);g.rotation.y=Math.atan2(q.tx[j],q.tz[j]);this.g.add(g);const f=[1,-1].map(s=>({n:'arco',x:q.x[j]-q.tz[j]*w*s,z:q.z[j]+q.tx[j]*w*s,ux:0,uz:1,h:0,r:.6,e:.5,k:.45}));fixed.push(...f);return{g,f}})}
 // el arco solo cuenta en la carrera: en el contrarreloj hay que pasar por todas las puertas
 atajo(v){for(const a of this.arc){a.g.visible=v;for(const f of a.f)f.off=!v}}
 update(t,W,cam){const lej=(x,z)=>{const d=Math.hypot(x-cam.x,z-cam.z);return d>420?0:d>160?this.n%5===0:1};this.n++;const todo=this.n<3;this.mapa.offset.y=this.luz.offset.y=-(t*1.15%1);let k=0;
  this.car.forEach(({q,m,h})=>{if(!todo&&!lej(q.x,q.z)){k+=2*(NZ-1);return}const p=m.geometry.attributes.position;for(let j=0;j<NZ;j++)for(let i=0;i<NX;i++){const a=(j/(NZ-1)-.5)*q.L,b=(i/(NX-1)-.5)*2*q.W,x=q.x+q.tx*a-q.tz*b,z=q.z+q.tz*a+q.tx*b;p.setXYZ(j*NX+i,x,h[j*NX+i]=W.h(x,z)+.13,z)}q.y0=h[4*NX+1];p.needsUpdate=true;m.geometry.computeVertexNormals();
   for(const i of[0,NX-1])for(let j=0;j<NZ-1;j++){const a=j*NX+i,b=a+NX,e=(i?1:-1)*.2;O.position.set((p.getX(a)+p.getX(b))/2-q.tz*e,(h[a]+h[b])/2+.03,(p.getZ(a)+p.getZ(b))/2+q.tx*e);O.rotation.set(0,0,0);O.lookAt(A.set(O.position.x+q.tx,O.position.y+(h[b]-h[a])/(q.L/(NZ-1)),O.position.z+q.tz));O.updateMatrix();this.tub.setMatrixAt(k++,O.matrix)}});
  this.flo.forEach((f,i)=>{if(!todo&&!lej(f.x,f.z))return;const a=W.h(f.x-f.ux*.8,f.z-f.uz*.8),b=W.h(f.x+f.ux*.8,f.z+f.uz*.8);O.position.set(f.x,(a+b)/2+.06,f.z);O.lookAt(A.set(f.x+f.ux,O.position.y+(b-a)/1.6,f.z+f.uz));O.updateMatrix();this.val.setMatrixAt(i,O.matrix)});
  this.tub.instanceMatrix.needsUpdate=this.val.instanceMatrix.needsUpdate=true;for(const a of this.arc)a.g.position.y=W.h(a.g.position.x,a.g.position.z)*.4}
}
// flotadores de la carrera: grupos de tres fuera de la trazada, cada uno carga turbo
export function botin(r,hondo){const N=course.N,seg=course.len/N,n=Math.round(course.len/165),I=[];for(let g=0;g<n;g++){const i=Math.round((g+.5)/n*N+course.gates[0].i)%N,z=course.zonas.some(([a,b])=>((i-a+Math.round(24/seg))%N+N)%N<b-a+Math.round(30/seg))||carriles.some(q=>Math.abs(((q.i-i+N/2)%N+N)%N-N/2)*seg<30);if(z)continue;
  const s=r()<.5?1:-1,lib=course.li[i],o=lib+s*(4.2+r()*2.4),l=o>course.hi[i]||o<course.lo[i]?lib-s*4.6:o;for(let j=-1;j<=1;j++){const k=((i+Math.round(j*9/seg))%N+N)%N,x=course.x[k]-course.tz[k]*l,z=course.z[k]+course.tx[k]*l;if(hondo(x,z))I.push({i:k,o:l,x,z,tx:course.tx[k],tz:course.tz[k],k:'aro',y:0,air:0,on:1,a:1})}}return I}

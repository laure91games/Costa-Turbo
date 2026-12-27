// Elementos del circuito: barreras de flotadores y arco del atajo. Todo flota con las olas
import * as THREE from 'three';
import {course} from './world.js';
import {vallas,fixed} from './sim.js';
import {worldMat,LITE,NOCHE} from './gl.js';
const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
const O=new THREE.Object3D(),A=new THREE.Vector3();
export class Pista{
 constructor(scene){this.g=new THREE.Group();scene.add(this.g);this.n=0;
  // barreras: flotadores naranjas y blancos ensartados
  this.flo=[];for(const v of vallas){const n=Math.max(1,Math.round(v.h*2/2.05));for(let i=0;i<n;i++){const d=(i+.5)/n*2*v.h-v.h;this.flo.push({x:v.x+v.ux*d,z:v.z+v.uz*d,ux:v.ux,uz:v.uz,c:i%4===3})}}
  this.val=new THREE.InstancedMesh(new THREE.CapsuleGeometry(.42,1.05,LITE?4:10,LITE?12:24).rotateX(Math.PI/2),worldMat(new THREE.MeshPhysicalMaterial({color:'#ffffff',roughness:.42,clearcoat:.35,clearcoatRoughness:.3})),Math.max(1,this.flo.length));
  const c=new THREE.Color();this.flo.forEach((f,i)=>this.val.setColorAt(i,c.set(f.c?'#f1eee6':'#f0520c')));
  {const m=this.val;m.frustumCulled=false;m.castShadow=m.receiveShadow=true;this.g.add(m);m.count=this.flo.length}
  // arco del atajo
  this.arc=course.atajos.filter(q=>q.arco).map(q=>{const j=2,g=new THREE.Group(),w=7.4,pts=[];for(let i=0;i<=24;i++){const a=i/24*Math.PI;pts.push(new THREE.Vector3(Math.cos(a)*w,Math.pow(Math.sin(a),.55)*5.4-.7,0))}
   const ray=cv(2048,64,x=>{for(let i=0;i<24;i++){x.fillStyle=i%2?'#14181b':'#f2b705';x.fillRect(i*85.4,0,86,64)}}),t=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),LITE?40:90,.55,LITE?10:24),worldMat(new THREE.MeshPhysicalMaterial({map:ray,roughness:.42,clearcoat:.4,clearcoatRoughness:.25,...(NOCHE?{emissive:'#ffffff',emissiveMap:ray,emissiveIntensity:.34}:{})})));g.add(t);
   const txt=cv(1024,256,x=>{x.fillStyle='#14181b';x.fillRect(0,0,1024,256);x.fillStyle='#f2b705';x.font='italic 900 216px "Saira Condensed","Arial Narrow",sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText('ATAJO',512,142)});for(const s of[1,-1]){const b=new THREE.Mesh(new THREE.PlaneGeometry(6.4,1.6),worldMat(new THREE.MeshStandardMaterial({map:txt,roughness:.6,emissive:'#ffffff',emissiveMap:txt,emissiveIntensity:.25})));b.position.set(0,3.25,s*.1);if(s<0)b.rotation.y=Math.PI;g.add(b)}
   g.traverse(o=>{o.castShadow=o.receiveShadow=true});g.position.set(q.x[j],0,q.z[j]);g.rotation.y=Math.atan2(q.tx[j],q.tz[j]);this.g.add(g);const f=[1,-1].map(s=>({n:'arco',x:q.x[j]-q.tz[j]*w*s,z:q.z[j]+q.tx[j]*w*s,ux:0,uz:1,h:0,r:.6,e:.5,k:.45}));fixed.push(...f);return{g,f}})}
 // el arco solo cuenta en la carrera: en el contrarreloj hay que pasar por todas las puertas
 atajo(v){for(const a of this.arc){a.g.visible=v;for(const f of a.f)f.off=!v}}
 update(t,W,cam){const lej=(x,z)=>{const d=Math.hypot(x-cam.x,z-cam.z);return d>420?0:d>160?this.n%5===0:1};this.n++;const todo=this.n<3;
  this.flo.forEach((f,i)=>{if(!todo&&!lej(f.x,f.z))return;const a=W.h(f.x-f.ux*.8,f.z-f.uz*.8),b=W.h(f.x+f.ux*.8,f.z+f.uz*.8);O.position.set(f.x,(a+b)/2+.06,f.z);O.lookAt(A.set(f.x+f.ux,O.position.y+(b-a)/1.6,f.z+f.uz));O.updateMatrix();this.val.setMatrixAt(i,O.matrix)});
  this.val.instanceMatrix.needsUpdate=true;for(const a of this.arc)a.g.position.y=W.h(a.g.position.x,a.g.position.z)*.4}
}

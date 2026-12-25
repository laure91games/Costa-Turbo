// Restos de fibra que saltan en los choques: vuelan, flotan un rato y se hunden
import * as THREE from 'three';
import {worldMat} from './gl.js';
import {rng} from './world.js';
const N=84,O=new THREE.Object3D(),C=new THREE.Color();
export class Debris{
 constructor(){const r=rng(31),p=[],ix=[],n=7;for(let k=0;k<2;k++){p.push(0,k?-.010:.010,0);for(let i=0;i<n;i++){const a=i/n*6.283,R=.55+r()*.45;p.push(Math.cos(a)*R,(k?-.010:.010)+Math.cos(a*1.3)*.16,Math.sin(a)*R*.62)}}
  for(let i=0;i<n;i++){const a=1+i,b=1+(i+1)%n,o=n+1;ix.push(0,b,a,o,o+a,o+b,a,b,o+a,b,o+b,o+a)}const g0=new THREE.BufferGeometry();g0.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g0.setIndex(ix);const g=g0.toNonIndexed();g.computeVertexNormals();
  this.m=new THREE.InstancedMesh(g,worldMat(new THREE.MeshPhysicalMaterial({roughness:.4,clearcoat:.5,clearcoatRoughness:.2,side:THREE.DoubleSide})),N);this.m.frustumCulled=false;this.m.castShadow=true;this.q=Array.from({length:N},()=>({t:0,p:new THREE.Vector3(),v:new THREE.Vector3(),r:new THREE.Euler(),w:new THREE.Vector3(),s:0,f:0}));this.i=0;this.live=0;for(let i=0;i<N;i++)this.m.setColorAt(i,C.set('#fff'));this.clear()}
 clear(){O.scale.setScalar(0);O.updateMatrix();for(let i=0;i<N;i++){this.q[i].t=0;this.m.setMatrixAt(i,O.matrix)}this.m.instanceMatrix.needsUpdate=true;this.m.visible=false}
 burst(x,y,z,vx,vy,vz,k,cols){const n=Math.min(16,Math.round(k));for(let j=0;j<n;j++){const i=this.i++%N,q=this.q[i],a=Math.random()*6.283,s=1+Math.random()*4.2;q.t=7+Math.random()*4;q.p.set(x+(Math.random()-.5)*.4,y+Math.random()*.3,z+(Math.random()-.5)*.4);q.v.set(vx+Math.cos(a)*s,vy+1.5+Math.random()*4.2,vz+Math.sin(a)*s);q.r.set(a,a*2,a*3);q.w.set(Math.random()*16-8,Math.random()*16-8,Math.random()*16-8);q.s=.035+Math.pow(Math.random(),2.2)*.15;q.f=0;this.m.setColorAt(i,C.set(cols[(Math.random()*cols.length)|0]))}this.m.instanceColor.needsUpdate=true;this.m.visible=true}
 update(dt,W){if(!this.m.visible)return;let live=0;for(let i=0;i<N;i++){const q=this.q[i];if(q.t<=0)continue;q.t-=dt;if(!q.f){q.v.y-=11*dt;q.p.addScaledVector(q.v,dt);q.r.x+=q.w.x*dt;q.r.y+=q.w.y*dt;q.r.z+=q.w.z*dt;if(q.p.y<W.h(q.p.x,q.p.z)){q.f=1;q.r.x=(Math.random()-.5)*.5;q.r.z=(Math.random()-.5)*.5}}
   else{const k=Math.exp(-dt*2.2);q.v.x*=k;q.v.z*=k;q.p.x+=q.v.x*dt;q.p.z+=q.v.z*dt;q.p.y=W.h(q.p.x,q.p.z)+.012-Math.max(0,1.6-q.t)*.35;q.r.y+=q.w.y*.04*dt}
   O.position.copy(q.p);O.rotation.copy(q.r);O.scale.setScalar(q.t>0?q.s:0);O.updateMatrix();this.m.setMatrixAt(i,O.matrix);live++}this.m.instanceMatrix.needsUpdate=true;if(!live)this.m.visible=false}
}

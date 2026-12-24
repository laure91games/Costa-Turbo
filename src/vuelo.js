// Vuelo de presentación: vista general del recorrido, los sitios más reconocibles y bajada hasta la moto
import * as THREE from 'three';
import {course,clamp,lerp} from './world.js';
// toma: d y h, de dónde sale y a dónde llega la cámara; m y n, a dónde mira al principio y al final; f, campo de visión; s, segundos; t, rótulo
const TOMAS={
 calas:[{d:[130,350,-640],h:[40,330,-600],m:[40,0,-60],f:46,s:2.9},
  {d:[150,15,285],h:[40,13,300],m:[60,22,420],n:[-10,24,430],f:48,s:2.4,t:'El pueblo'},
  {d:[62,26,-128],h:[70,18,-226],m:[185,44,-218],f:50,s:2.4,t:'El faro'}],
 nerja:[{d:[-230,620,-560],h:[-300,590,-500],m:[-10,0,75],f:55,s:2.9},
  {d:[372,17,-150],h:[215,15,-112],m:[285,14,0],n:[262,14,0],f:44,s:2.5,t:'Balcón de Europa'},
  {d:[120,24,128],h:[-50,15,176],m:[60,12,262],n:[-150,6,254],f:50,s:2.5,t:'Playa Carabeo y el Cototo'},
  {d:[-330,30,470],h:[-455,20,585],m:[-560,6,720],n:[-590,6,744],f:48,s:2.5,t:'Burriana y el Ayo'}],
 sevilla:[{d:[-590,390,-800],h:[-520,350,-710],m:[40,0,40],f:50,s:2.9},
  {d:[165,15,265],h:[225,12,325],m:[309,9,429],f:50,s:2.4,t:'Puente de Triana'},
  {d:[150,22,205],h:[60,19,110],m:[-60,16,380],n:[-150,20,380],f:46,s:2.4,t:'La Maestranza y la Giralda'},
  {d:[-70,13,40],h:[-138,15,-46],m:[-225,18,-12],f:46,s:2.4,t:'Torre del Oro'}],
 malaga:[{d:[560,380,-960],h:[470,350,-980],m:[90,0,-270],f:50,s:2.9},
  {d:[-130,16,110],h:[-215,13,190],m:[-352,12,316],f:46,s:2.4,t:'El Pompidou y el Muelle Uno'},
  {d:[-58,16,-62],h:[-92,14,-150],m:[-201,19,-192],f:44,s:2.4,t:'La Farola'},
  {d:[110,26,-760],h:[10,20,-690],m:[-150,26,-850],n:[-186,26,-856],f:50,s:2.4,t:'El puerto'}]};
const FIN=3.1,A=new THREE.Vector3(),B=new THREE.Vector3(),Q=new THREE.Quaternion(),suave=t=>t*t*(3-2*t);
export class Vuelo{
 constructor(k,U,esc){this.T=TOMAS[k];this.i=-1;this.t=0;this.fv=50;
  // el trazado, pintado sobre el agua con flechas que avanzan
  const N=course.N,p=[],u=[],nl=[],ix=[];for(let i=0;i<=N;i++){const j=i%N;for(const s of[1,-1])p.push(course.x[j],1.5,course.z[j]),nl.push(-course.tz[j]*s,course.tx[j]*s),u.push(s,i/N*course.len);if(i<N){const a=i*2;ix.push(a,a+2,a+1,a+1,a+2,a+3)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setAttribute('nl',new THREE.Float32BufferAttribute(nl,2));g.setIndex(ix);
  this.u={time:U.time,a:{value:0},ex:{value:1}};this.g=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:this.u,transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:'attribute vec2 nl;varying vec2 vU;varying float vD;void main(){vU=uv;vec4 q=viewMatrix*vec4(position,1.);vD=-q.z;float w=clamp(vD*.0062,2.4,9.);vU.y=uv.y;gl_Position=projectionMatrix*viewMatrix*vec4(position.x+nl.x*w,position.y,position.z+nl.y*w,1.);}',
   fragmentShader:'uniform float time,a,ex;varying vec2 vU;varying float vD;void main(){float w=fwidth(vU.x),b=smoothstep(1.,1.-max(w*1.5,.12),abs(vU.x)),k=vD>330.?60.:20.,f=fract((vU.y+abs(vU.x)*k*.2-time*k*1.7)/k),e=fwidth(vU.y/k),c=smoothstep(0.,e+.04,f)*smoothstep(.62+e,.58,f);c=mix(c,.6,smoothstep(.25,.6,e));float o=a*b*(.30+.62*c)*smoothstep(12.,60.,vD);gl_FragColor=vec4(mix(vec3(1.,.13,.02),vec3(1.,.93,.86),c*.55)*ex,o);}'}));this.g.renderOrder=60;this.g.frustumCulled=false;this.esc=esc;esc.add(this.g)}
 get ultima(){return this.i>=this.T.length}
 // avanza; devuelve 'corte' al cambiar de toma, 'fin' al acabar
 paso(dt){this.t+=dt;const L=this.i<0?0:this.ultima?FIN:this.T[this.i].s;if(this.t<L)return'';if(this.ultima)return'fin';this.t=this.i<0?0:this.t-L;this.i++;return'corte'}
 // coloca la cámara en las tomas de paisaje
 pose(cam){const q=this.T[this.i],t=this.t/q.s;cam.position.fromArray(q.d).lerp(A.fromArray(q.h),t);B.fromArray(q.m);if(q.n)B.lerp(A.fromArray(q.n),t);cam.up.set(0,1,0);cam.fov=q.f*(cam.aspect<1.2?1.35:1)-1.5*t;cam.lookAt(B);cam.updateProjectionMatrix();this.u.a.value=this.i?.85:1}
 // última toma: de lo alto de la salida a la cámara del juego, que ya está puesta en cam
 baja(cam,c){const t=suave(clamp(this.t/FIN)),s=Math.sin(c.yaw),k=Math.cos(c.yaw),f=cam.fov;Q.copy(cam.quaternion);B.copy(cam.position);
  const P=cam.position.set(c.p.x-s*95+k*38,58,c.p.z-k*95-s*38);cam.up.set(0,1,0);cam.lookAt(c.p.x+s*45,0,c.p.z+k*45);cam.quaternion.slerp(Q,suave(clamp(t*1.12)));
  const e=t;P.set(lerp(P.x,B.x,e),lerp(P.y,B.y,1-Math.pow(1-e,1.35)),lerp(P.z,B.z,e));cam.fov=lerp(46,f,t);cam.updateProjectionMatrix();cam.fov=f;this.u.a.value=.85*(1-t)}
 quita(){this.esc.remove(this.g);this.g.geometry.dispose();this.g.material.dispose()}
}

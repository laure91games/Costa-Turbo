// La noche: qué alumbra cada farola (mapa de luz visto desde arriba) y las motas que se ven: farolas, coches, balizas y barrios lejanos
import * as THREE from 'three';
import {LITE} from './gl.js';
import {W,S,tAt,rng,clamp} from './world.js';
// farolas del plano: x, z y tipo (0 de calle, 1 de muelle, 2 de avenida)
export function lamparas(){const F=W.d.Fa,r=rng(71),L=[];if(!F)return L;for(let i=0;i<F.length;i+=3){const x=F[i]/10,z=F[i+1]/10,t=F[i+2],y=tAt(x,z);if(y<1)continue;L.push({x,z,y,t,h:t===1?4.7:t===2?9:7,fr:t===2?.75:t===1?0:r()<.24?.8:.06,p:t===2?2.7:t===1?2.0:2.2})}return L}
// R y G: luz cálida y fría que llega al suelo (raíz, de 0 a 8); B y A: hacia dónde queda la lámpara que más alumbra
export function mapaLuz(L){const n=LITE?512:1024,q=S/n,A=new Float32Array(n*n*4);for(const l of L){const R=l.r||46,c=Math.ceil(R/q),a=(l.x/S+.5)*n-.5,b=(l.z/S+.5)*n-.5,h=l.h,h2=h*h,C=l.p*(1-l.fr),D=l.p*l.fr;for(let j=Math.max(0,Math.ceil(b-c));j<=Math.min(n-1,b+c);j++)for(let i=Math.max(0,Math.ceil(a-c));i<=Math.min(n-1,a+c);i++){const dx=(a-i)*q,dz=(b-j)*q,d2=dx*dx+dz*dz,d=Math.sqrt(d2);if(d>R)continue;const k=1-d/R,e=(Math.pow(h2/(h2+d2),1.5)+.055*Math.exp(-d/22))*Math.min(1,k*3),o=(j*n+i)*4,m=e*l.p/Math.max(d,h*.6);A[o]+=C*e;A[o+1]+=D*e;A[o+2]+=dx*m;A[o+3]+=dz*m}}
 const T=new Uint8Array(n*n*4);for(let o=0;o<A.length;o+=4){const s=A[o]+A[o+1]+1e-6;T[o]=Math.min(255,Math.sqrt(A[o]/8)*255+.5);T[o+1]=Math.min(255,Math.sqrt(A[o+1]/8)*255+.5);T[o+2]=clamp(A[o+2]/s*.5+.5)*255;T[o+3]=clamp(A[o+3]/s*.5+.5)*255}
 const t=new THREE.DataTexture(T,n,n,THREE.RGBAFormat,THREE.UnsignedByteType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t}
const CAL=[1,.60,.27],FRI=[.80,.92,1];
// motas de luz que miran a la cámara. Cada una: posición, tamaño, color y clase: 0 fija, 1 intermitente, 2 coche (va de un punto a otro), 3 lejana, 4 se mueve por fuera
export class Motas{
 constructor(U,L,X){const a=[],b=[],c=[],r=rng(5),pon=(x,y,z,t,C,k=0,D=[0,0,0,0])=>{a.push(x,y,z,t);b.push(C[0],C[1],C[2],k+r()*.98);c.push(...D)};
  for(const l of L)if(!l.oculta){const k=l.fr;pon(l.x,l.y+l.h,l.z,l.t===2?2.6:l.t===1?1.9:2.1,CAL.map((v,i)=>(v*(1-k)+FRI[i]*k)*(l.t===2?2.6:2.1)))}
  const F=W.d.Lu,pf=LITE?3:1;if(F)for(let i=0;i<F.length;i+=4*pf){const t=F[i+3],C=t===0?CAL:t===1?FRI:[1,.78,.52];pon(F[i]/4,F[i+1]/4,F[i+2]/4,2.6,C.map(v=>v*1.5),3)}
  this.vivas=a.length/4;for(const m of X||[])pon(m[0],m[1],m[2],m[3],m[4],m[5]||0,m[6]);
  const n=this.n=a.length/4,g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);this.a=new THREE.InstancedBufferAttribute(new Float32Array(a),4);g.setAttribute('a',this.a);g.setAttribute('b',new THREE.InstancedBufferAttribute(new Float32Array(b),4));g.setAttribute('c',new THREE.InstancedBufferAttribute(new Float32Array(c),4));g.instanceCount=n;
  this.clip={value:-999};this.m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:{...U,clip:this.clip},transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,vertexShader:`attribute vec4 a,b,c;uniform float time,fogB;varying vec2 vP;varying vec3 vC;varying float vY,vH;void main(){vec3 p=a.xyz;float k=floor(b.w),s=fract(b.w),D,m=1.;if(k>1.5&&k<2.5){float l=length(c.xyz),t=mod(time*c.w+s*l,l);p+=c.xyz/l*t;m=smoothstep(0.,9.,t)*smoothstep(l,l-9.,t);vec3 v=normalize(cameraPosition-p);m*=.25+1.1*pow(max(dot(v,c.xyz/l)*sign(b.r-b.g*1.7<.0?1.:-1.),0.),2.);}
    vC=b.rgb*m;if(k>.5&&k<1.5)vC*=smoothstep(.1,.0,abs(fract(time*.42+s)-.5)-.12)*1.1+.06;D=distance(cameraPosition,p);if(k>2.5&&k<3.5)vC*=.82+.18*sin(time*(2.+s*5.)+s*40.);
    vH=mix(.05,.30,smoothstep(12.,120.,D));float z=max(min(a.w,.25+D*.045),D*(k>2.5&&k<3.5?.0030:.0052)),e=min(1.,(a.w*a.w)/(z*z));vC*=exp(-D*fogB*1.6)*max(e,k>2.5&&k<3.5?.16:.05);vec3 R=vec3(viewMatrix[0].x,viewMatrix[1].x,viewMatrix[2].x),T=vec3(viewMatrix[0].y,viewMatrix[1].y,viewMatrix[2].y);vP=position.xy;vY=p.y;gl_Position=projectionMatrix*viewMatrix*vec4(p+(R*vP.x+T*vP.y)*z+normalize(cameraPosition-p)*min(.5,D*.1),1.);}`,
   fragmentShader:`precision highp float;uniform float clip;varying vec2 vP;varying vec3 vC;varying float vY,vH;void main(){float r=dot(vP,vP);if(r>1.||vY<clip)discard;float f=1.-r;vec3 c=vC*(exp(-r*34.)*11.+f*f*f*f*vH);float a=clamp(max(c.r,max(c.g,c.b))*2.5,0.,1.);if(a<.003)discard;gl_FragColor=vec4(c/a,a);}`}));this.m.frustumCulled=false;this.m.renderOrder=6}
 mueve(i,x,y,z){const A=this.a.array,o=(this.vivas+i)*4;A[o]=x;A[o+1]=y;A[o+2]=z;this.a.needsUpdate=true}}

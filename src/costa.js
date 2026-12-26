// Costa de una sola pieza: terreno y rocas escaneadas fundidos en una malla cerrada, con la oclusión y el color de cada escaneo en sus vértices (tools/lugares/funde.py)
import * as THREE from 'three';
import {WORLD,LITE,T as TS} from './gl.js';
import {SPLAT,palida,FOTO,CLIP} from './land.js';
import {lugar} from './world.js';
const inf=async u8=>new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
// planos de bytes y diferencias acumuladas → datos
function plano(b,n,k){const o=new Int16Array(n*k);for(let c=0;c<k;c++){let a=0;const p=c*n;for(let i=0;i<n;i++){a=a+(b[p+i]|b[p+n*k+i]<<8)<<16>>16;o[i*k+c]=a}}return o}
function octeto(b,n,k){const o=new Uint8Array(n*k);for(let c=0;c<k;c++){let a=0;for(let i=0;i<n;i++){a=a+b[c*n+i]&255;o[i*k+c]=a}}return o}
export async function cargaCosta(L){const j=await L.json('costa_'+lugar+'.json'),s=atob(j.z),B=new Uint8Array(s.length);for(let i=0;i<s.length;i++)B[i]=s.charCodeAt(i);const g=q=>inf(B.subarray(q[0],q[0]+q[1]));
 return Promise.all(j.t.map(async t=>{const[p,m,q,...ix]=await Promise.all([g(t.p),g(t.m),g(t.q),...t.i.map(i=>g([i[1],i[2]]))]),n=t.n,P=plano(p,n,3),M=octeto(m,n,3),Q=octeto(q,n,5),A=new Int16Array(n*4),N=new Int8Array(n*4),C=new Uint8Array(n*4);
  for(let i=0;i<n;i++){A[i*4]=P[i*3];A[i*4+1]=P[i*3+1];A[i*4+2]=P[i*3+2];A[i*4+3]=Q[i*5+3]/255*32767;for(let c=0;c<3;c++){N[i*4+c]=M[i*3+c]<<24>>24;C[i*4+c]=Q[i*5+c]}N[i*4+3]=Q[i*5+4]>>1;C[i*4+3]=255}
  return{c:t.c,h:t.h,r:t.r,A,N,C,ix:ix.map((b,l)=>{const c=t.i[l][0],o=new Uint16Array(c);let a=0;for(let i=0;i<c;i++){a=a+(b[i]|b[c+i]<<8)&65535;o[i]=a}return o})}}))}
export class Costa{
 constructor(U,ground,foto,tn,D,q){this.g=new THREE.Group();this.shadow=new THREE.Group();this.L=[];this.q=q;const FO=FOTO[lugar];
  this.u={...U,...ground,clip:{value:-999},foto:{value:foto},fotoB:{value:new THREE.Vector4(FO[0],FO[1],1/FO[2],1/FO[3])},tono:{value:new THREE.Vector3(...tn)}};
  const mat=this.mat=new THREE.ShaderMaterial({uniforms:this.u,side:THREE.DoubleSide,vertexShader:`attribute vec4 p4,n4,c4;varying vec3 vW,vN;varying vec4 vQ;varying float vE;void main(){vec4 p=modelMatrix*vec4(p4.xyz,1.);vW=p.xyz;vN=n4.xyz;vQ=vec4(c4.rgb*2.,p4.w);vE=n4.w;gl_Position=projectionMatrix*viewMatrix*p;}`,
   fragmentShader:`precision highp float;precision highp sampler2DArray;${WORLD}${palida(SPLAT)}uniform sampler2D foto;uniform vec4 fotoB;uniform vec3 tono;uniform float clip;varying vec3 vW,vN;varying vec4 vQ;varying float vE;
 void main(){${CLIP}vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 Ng=normalize(vN+vec3(3e-4,9e-4,3e-4)),a,N;rockTri(vW,Ng,D,a,N);float ao=vQ.a;vec2 q=vW.xz;float n1=texture2D(noi,vec2((q.x+q.y)/71.,vW.y/33.)).a,n2=texture2D(noi,q/19.+vW.y/23.).a,n3=texture2D(noi,q/4.7+vW.y/3.9).a;
  // el color medido en el escaneo manda; la foto aérea lo ajusta en las caras que miran al cielo
  vec3 ti=clamp(vQ.rgb,.30,2.);a*=mix(vec3(1.),ti,.85)*tono;vec4 F=texture2D(foto,(q-fotoB.xy)*fotoB.zw);a*=mix(vec3(1.),clamp(F.rgb/vec3(.21,.195,.145),.62,1.45),.38*F.a*smoothstep(.2,.8,Ng.y));
  a*=.80+.42*n1;a=mix(a,a*vec3(1.13,.93,.72),smoothstep(.50,.74,n2)*.36);
  // chorretones de óxido y cal que bajan por las paredes
  float ch=texture2D(noi,vec2((q.x-q.y)/2.9,vW.y/37.)).a,pa=1.-abs(Ng.y);a*=1.-.34*smoothstep(.52,.80,ch)*pa;a=mix(a,a*1.22+.012,smoothstep(.58,.82,texture2D(noi,vec2((q.x+q.y)/1.7+.37,vW.y/29.)).a)*pa*.5);
  // grietas y juntas de la roca: a media distancia dan el dibujo que la textura ya no llega a mostrar
  {vec2 k1=vec2((q.x+q.y)*.71,vW.y*1.25)+(vec2(n2,n1)-.5)*7.,k2=vec2((q.x-q.y)*.71,vW.y*1.1)+(vec2(n3,n2)-.5)*2.6;float g1=abs(texture2D(noi,k1/13.).a-.5),g2=abs(texture2D(noi,k2/5.1+.31).r-.5);a*=1.-(.46*smoothstep(.030,.002,g1)+.26*smoothstep(.034,.002,g2))*(.35+.65*pa);a*=mix(1.,.86+.30*smoothstep(.40,.60,texture2D(noi,k1/7.7+.6).r),.8);}
  ${LITE?'':`if(D<85.){float k=smoothstep(85.,18.,D);vec3 w=abs(Ng);w/=w.x+w.y+w.z;vec3 d=ga(vW.zy/2.3,1.).rgb*w.x+ga(vW.xz/2.3,1.).rgb*w.y+ga(vW.xy/2.3,1.).rgb*w.z;a*=mix(1.,dot(d,vec3(.33))/.235,k*.55);if(D<30.){float k2=smoothstep(30.,6.,D);vec2 e=vec2(.012,0.);vec2 s=w.y>.5?q:vec2(w.x>w.z?q.y:q.x,vW.y);float g0=texture2D(noi,s/.37).a,gx=texture2D(noi,(s+e.xy)/.37).a,gy=texture2D(noi,(s+e.yx)/.37).a;vec2 g=vec2(gx-g0,gy-g0)*1.5*k2;vec3 T1=normalize(vec3(Ng.z,0.,-Ng.x)+1e-4),T2=cross(Ng,T1);N=normalize(N-(T1*g.x+T2*g.y));a*=mix(1.,.80+.40*g0,k2);}}`}
  // hendiduras: polvo oscuro y tierra
  a*=mix(vec3(.50,.44,.37),vec3(1.),smoothstep(.12,.66,ao+(n3-.5)*.12));
  // repisas con tierra, hierba seca y matorral
  float top=smoothstep(.60,.86,N.y*.55+Ng.y*.45+(n2-.5)*.28)*smoothstep(3.2,7.5,vW.y),ve=smoothstep(.002,.028,F.g-F.r*1.03)*F.a*smoothstep(.34,.62,Ng.y)*smoothstep(1.5,3.,vW.y),k=clamp(top*.62*(1.-ve),0.,1.);
  if(k>.02){vec3 b,M;float ro;ground(vW,normalize(mix(Ng,vec3(0.,1.,0.),.6)),D,b,M,ro);b=mix(b,F.rgb*clamp(dot(b,vec3(.33))/.135,.5,1.6),F.a*.7);a=mix(a,b,k);N=normalize(mix(N,M,k*.6));}
  if(ve>.01){vec2 h=q+vW.y*.35,e=vec2(.12,0.);float m=texture2D(noi,h/2.3).a*.5+texture2D(noi,h/.71).a*.3+texture2D(noi,h/.23).a*.2;vec2 g=vec2(texture2D(noi,(h+e.xy)/.9).a-texture2D(noi,(h-e.xy)/.9).a,texture2D(noi,(h+e.yx)/.9).a-texture2D(noi,(h-e.yx)/.9).a);N=normalize(N-vec3(g.x,-.12,g.y)*ve*1.1);a=mix(a,mix(vec3(.034,.046,.016),vec3(.095,.104,.042),smoothstep(.28,.74,m))*(.75+1.5*dot(F.rgb,vec3(.333))),ve*.9);k=max(k,ve);}
  float wet=shoreWet(vW,a,1.-k),rot=ign(gl_FragCoord.xy)*6.28;vec3 c=lit(a,N,Ng,V,vW,mix(.88,.24,wet*.85),ao,mix(.5,1.1,wet),rot);gl_FragColor=vec4(applyFog(c,-V,D,vW.y),1.);}`});
  const dep=new THREE.MeshBasicMaterial({colorWrite:false,side:THREE.DoubleSide});
  for(const t of D){const at={p4:new THREE.BufferAttribute(t.A,4,true),n4:new THREE.BufferAttribute(t.N,4,true),c4:new THREE.BufferAttribute(t.C,4,true)},mk=(l,m=mat)=>{const g=new THREE.BufferGeometry();for(const n in at)g.setAttribute(n,at[n]);g.setAttribute('position',at.p4);g.setIndex(new THREE.BufferAttribute(t.ix[l],1));g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),t.r/t.h);g.boundingBox=new THREE.Box3(new THREE.Vector3(-1,-1,-1),new THREE.Vector3(1,1,1));const o=new THREE.Mesh(g,m);o.position.set(...t.c);o.scale.setScalar(t.h);return o},n=t.ix.length,O=t.ix.map((_,l)=>mk(l)),E=mk(Math.min(1,n-1)),s=mk(Math.min(1,n-1),dep);O.forEach((m,l)=>{m.visible=l===n-1;this.g.add(m)});E.visible=false;this.g.add(E);s.frustumCulled=false;this.shadow.add(s);this.L.push({O,E,c:t.c,r:t.r})}}
 get sF(){return this._F??=this.L.map(k=>k.E)}
 get sI(){return this._I??=new Set(this.L.flatMap(k=>k.O))}
 cull(cam){const c=cam.position,q=this.q.costa||[60,190];for(const k of this.L){const d=Math.hypot(k.c[0]-c.x,k.c[2]-c.z)-k.r*.75,n=k.O.length,l=d<q[0]?0:d<q[1]?1:2;k.l=Math.min(l,n-1);k.O.forEach((m,i)=>{m.visible=i===k.l})}}
 mirror(v){for(const k of this.L){k.E.visible=v;k.O.forEach((m,i)=>{m.visible=!v&&i===k.l})}}
}

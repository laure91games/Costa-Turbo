// Banderines del recorrido: caña flexible sobre una boya, con tela fluorescente a la altura de la vista, por encima de la espuma.
// Roja y cuadrada a la izquierda; amarilla y en punta a la derecha. Se dibujan después del agua pulverizada y sin desenfoque
import * as THREE from 'three';
import {WORLD,LITE,NOCHE,worldMat} from './gl.js';
import {course} from './world.js';
import {buoys,ramps} from './sim.js';
import {nit} from './boyas.js';
const CERCA=LITE?130:190;
export class Banderas{
 constructor(scene,wscene,U,F,paso,gir){const N=course.N,seg=course.len/N,T=[],k0=Math.round((LITE?30:26)/paso),k1=Math.round(13/paso);
  // en las rectas, una pareja cada 26 m; en las curvas, cada 13
  for(const f of F){const i=Math.round(f.k*paso/seg)%N,cur=Math.abs(gir[i])>1/95;if(f.k%(cur?k1:k0))continue;if(ramps.some(r=>Math.hypot(r.x-f.x,r.z-f.z)<8)||T.some(t=>Math.abs(t.x-f.x)<9&&Math.hypot(t.x-f.x,t.z-f.z)<9))continue;T.push({x:f.x,z:f.z,s:f.s,ox:-f.sz*f.s,oz:f.sx*f.s})}
  this.T=T;const n=this.n=T.length+128,g=this.geo=new THREE.InstancedBufferGeometry(),p=[],ix=[],nx=LITE?4:7;
  for(let i=0;i<=nx;i++)for(const y of[0,1])p.push(i/nx,y,0);for(let i=0;i<nx;i++){const a=i*2;ix.push(a,a+2,a+1,a+1,a+2,a+3)}const o=p.length/3;for(let i=0;i<=2;i++)for(const x of[-1,1])p.push(x,i/2,1);for(let i=0;i<2;i++){const a=o+i*2;ix.push(a,a+1,a+2,a+2,a+1,a+3)}
  g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);const at=k=>{const a=new THREE.InstancedBufferAttribute(new Float32Array(n*4),4);a.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,a);return a};this.a=at('a');this.b=at('b');T.forEach((t,i)=>{this.a.array.set([t.x,0,t.z,2.55],i*4);this.b.array.set([t.s,(i*2.399)%6.283,Math.atan2(t.oz,t.ox),-1],i*4)});
  this.u={...U,sig:{value:-1},ex:{value:1}};
  this.m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:this.u,transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:`attribute vec4 a,b;uniform float time,sig;varying vec2 vU;varying vec3 vW,vN;varying vec4 vC;
void main(){vec2 d=cameraPosition.xz-a.xz;float D=length(d);d/=max(D,.01);vec2 R=vec2(d.y,-d.x),c=vec2(cos(b.z),sin(b.z));float pu=b.w>-.5?1.:0.,es=pu>.5&&abs(b.w-sig)<.5?1.:0.,g=clamp(D/46.,1.,3.),H=a.w*(1.+(g-1.)*.45),q=b.y;
 vec3 up=normalize(vec3(sin(time*1.3+q)*.055,1.,cos(time*1.1+q*1.7)*.055)),p;vU=position.xy;vC=vec4(b.x,es,position.z,D);
 if(position.z>.5){float w=max(.022,D*.00085);p=a.xyz+up*position.y*H+vec3(R.x,0.,R.y)*position.x*w;vN=vec3(d.x,0.,d.y);}
 else{float sg=dot(R,c)<0.?-1.:1.,W=(pu>.5?1.75:1.32)*g*(1.+.18*es),A=(pu>.5?1.08:.84)*g*(1.+.18*es),x=position.x,k=b.x<0.?1.:1.-x*.92;vec2 f=normalize(R*sg*.85+c*.30+vec2(-.62,.78)*.22);float w=sin(time*8.5+q-x*5.2)*.10*x*W;
  p=a.xyz+up*(H-A*(.5+(.5-position.y)*k))+vec3(f.x,0.,f.y)*x*W+vec3(-f.y,0.,f.x)*w-vec3(0.,x*x*.10*W,0.);vN=normalize(vec3(-f.y,0.,f.x)+vec3(f.x,0.,f.y)*cos(time*8.5+q-x*5.2)*.45);}
 vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
   fragmentShader:`precision highp float;${WORLD}uniform float ex;varying vec2 vU;varying vec3 vW,vN;varying vec4 vC;
void main(){vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 N=normalize(vN);if(dot(N,V)<0.)N=-N;vec3 al,c;float e=1.;
 if(vC.z>.5){float s=step(.5,fract(vU.y*3.));al=mix(vec3(.72,.71,.67),vec3(.05,.052,.055),s);N=normalize(N+vec3(N.z,0.,-N.x)*vU.x*.8);c=al*.31831*(irr(N)+sunL*max(dot(N,sun),0.));}
 // tela fluorescente: devuelve más luz de la que parece recibir y deja pasar la del otro lado
 else{al=vC.x<0.?vec3(.86,.030,.006):vec3(.90,.62,.0);float x=vU.x;al=mix(al,vC.x<0.?vec3(.80,.79,.75):vec3(.018),smoothstep(.12,.108,x));al*=.93+.07*sin(x*26.+time*8.5);float l=abs(dot(N,sun));vec3 E=irr(N)*.6+irr(-N)*.5+sunL*(.30+.55*l);E*=.40;float m=max(E.r,max(E.g,E.b));E=mix(vec3(m),E,.35)*min(1.,1.35*ex/max(m,.001));c=al*max(E,vec3(.34*ex))*(1.+vC.y*(.30+.30*sin(time*7.)));${NOCHE?'c=max(c,al*ex*(.8+.5*vC.y));':''}}
 c=applyFog(c,-V,D*.25,vW.y);gl_FragColor=vec4(c,smoothstep(1.6,4.2,D)*(vC.z>.5?.85:.96));}`}));this.m.frustumCulled=false;this.m.renderOrder=29;wscene.add(this.m);
  // boya de la caña: un cono achatado con su bola
  const L=[[0,-.30],[.20,-.26],[.30,-.10],[.31,.04],[.24,.15],[.11,.23],[.055,.32],[.04,.60]].map(q=>new THREE.Vector2(...q)),ge=new THREE.LatheGeometry(L,LITE?9:18),mt=worldMat(nit({color:'#ffffff',roughness:.5,clearcoat:.15,clearcoatRoughness:.5}));
  this.bo=new THREE.InstancedMesh(ge,mt,Math.max(1,T.length));this.bo.count=T.length;const c=new THREE.Color(),M=new THREE.Matrix4();T.forEach((t,i)=>{this.bo.setMatrixAt(i,M.makeTranslation(t.x,0,t.z));this.bo.setColorAt(i,c.set(t.s<0?'#d8401c':'#efb30e').multiplyScalar(1.15))});this.bo.frustumCulled=false;this.bo.castShadow=!LITE;scene.add(this.bo);this.q=0}
 // sig y des: puertas que tocan; ver: hay recorrido que seguir
 update(W,cam,sig,ver,ex){this.u.ex.value=ex;const A=this.a.array,B=this.b.array,I=this.bo.instanceMatrix.array,c=cam.position,n=this.T.length,C2=CERCA*CERCA;this.q++;for(let i=0;i<n;i++){const t=this.T[i],d=(t.x-c.x)**2+(t.z-c.z)**2;if(this.q>2&&(d>C2?(i+this.q)%40:d>4900&&(i+this.q&1)))continue;const y=W.h(t.x,t.z);A[i*4+1]=y;I[i*16+13]=y+.02}
  let k=n;for(const b of buoys){if(k>=this.n)break;const y=W.h(b.x,b.z),j=k*4,s=b.s>0?1:-1,q=Math.atan2(b.z0-b.z,b.x0-b.x);A[j]=b.x;A[j+1]=y+.1;A[j+2]=b.z;A[j+3]=3.25;if(B[j+3]!==b.i||B[j]!==s){const g=course;B[j]=s;B[j+1]=(k*2.399)%6.283;B[j+3]=b.i}B[j+2]=b.fu??=afuera(b);k++}this.geo.instanceCount=k;this.a.needsUpdate=this.b.needsUpdate=true;this.bo.instanceMatrix.needsUpdate=true;this.u.sig.value=ver?sig:-1;this.m.visible=true}}
const afuera=b=>{let m=1e9,k=0;for(let i=0;i<course.N;i++){const d=(course.x[i]-b.x0)**2+(course.z[i]-b.z0)**2;if(d<m){m=d;k=i}}return Math.atan2(b.z0-course.z[k],b.x0-course.x[k])};

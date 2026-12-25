// Moto de agua y piloto: carga de la malla, materiales, decoración y postura por cinemática inversa
import * as THREE from 'three';
import {META,DATA,JOINTS} from './model.js';
import {worldMat} from './gl.js';
import {MOVIL} from './disp.js';
const bin=(()=>{const s=atob(DATA),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u.buffer})();
// paint, gel, rubber, mat, seat, seatside, metal, gloss, glass, grip -> color, rugosidad, metal, barniz, usa decoración
const MT=[[[1,1,1],.34,0,1,1],[[.012,.013,.015],.25,0,.6,0],[[.020,.020,.021],.6,0,0,0],[[.026,.027,.029],.92,0,0,0],[[.026,.026,.028],.52,0,.15,0],[[1,1,1],.5,0,.15,2],[[.62,.63,.65],.27,1,0,0],[[.006,.007,.008],.08,0,1,0],[[.55,.58,.6],.04,1,1,0],[[.014,.014,.014],.85,0,0,0],[[1.6,.03,.012],.2,0,1,0],[[.78,.77,.73],.45,0,.4,0]];
const cache={};
function geo(name){if(cache[name])return cache[name];const e=META[name];
 if(e.k==='body'){const g=new THREE.BufferGeometry(),A=(T,k)=>new T(bin,e[k][0],e[k][1]),p=A(Int16Array,'p'),P=new Float32Array(e.n*3);for(let i=0;i<P.length;i++)P[i]=p[i]/8192;const at=(n,a,k,z)=>g.setAttribute(n,new THREE.BufferAttribute(a,k,z));at('position',P,3);at('normal',A(Int8Array,'nr').slice(),3,true);at('uv',A(Uint16Array,'uv').map((v,i)=>i&1?65535-v:v),2,true);at('ao',A(Uint8Array,'ao').slice(),1,true);at('cv',A(Uint8Array,'cv').slice(),3,true);at('skinIndex',Uint16Array.from(A(Uint8Array,'si')),4);at('skinWeight',A(Uint8Array,'sw').slice(),4,true);
  // gestos: parpadeo, sonrisa y ojos a izquierda, derecha, arriba y abajo
  const mi=A(Uint16Array,'mi'),md=A(Int16Array,'md');g.morphAttributes.position=Array.from({length:6},(_,k)=>{const D=new Float32Array(e.n*3);for(let i=0;i<mi.length;i++)for(let c=0;c<3;c++)D[mi[i]*3+c]=md[(i*6+k)*3+c]/32000;return new THREE.BufferAttribute(D,3)});g.morphTargetsRelative=true;
  g.setIndex(new THREE.BufferAttribute(A(Uint16Array,'ix').slice(),1));g.computeBoundingSphere();return cache[name]=g}
 if(e.k){const g=new THREE.BufferGeometry(),A=(T,k)=>new T(bin,e[k][0],e[k][1]),P=new Float32Array(e.n*3),p=A(Int16Array,'p');for(let i=0;i<P.length;i++)P[i]=p[i]/8192;const at=(n,a,k,z)=>g.setAttribute(n,new THREE.BufferAttribute(a,k,z));at('position',P,3);at('normal',A(Int8Array,'nr').slice(),3,true);
  if(e.k==='skin'){const q=A(Int16Array,'pu'),W=new Float32Array(q.length);for(let i=0;i<q.length;i++)W[i]=q[i]/16384;at('pu',W,2);at('uv',A(Uint16Array,'uv').slice(),2,true);at('ao',A(Uint8Array,'ao').slice(),1,true);at('part',Float32Array.from(A(Uint8Array,'pt')),1);at('skinIndex',Uint16Array.from(A(Uint8Array,'si')),4);at('skinWeight',A(Uint8Array,'sw').slice(),4,true)}
  else if(e.k==='hair'){at('tg',A(Int8Array,'tg').slice(),3,true);at('uv',A(Uint8Array,'uv').slice(),2,true);at('ra',A(Uint8Array,'ra').slice(),2,true)}else if(e.z)at('zn',A(Uint8Array,'z').slice(),1,true);
  g.setIndex(new THREE.BufferAttribute(A(Uint16Array,'ix').slice(),1));g.computeBoundingSphere();return cache[name]=g}
 const g=new THREE.BufferGeometry(),A=(T,k)=>new T(bin,e[k][0],e[k][1]);
 const p=A(Int16Array,'p'),n=A(Int8Array,'nr'),uv=A(Uint16Array,'uv'),ao=A(Uint8Array,'ao'),z=e.z&&A(Int8Array,'z'),ix=A(e.w===2?Uint16Array:Uint32Array,'ix');
 const P=[],N=[],U=[],Aa=[],C=[],M=[],Z=[],I=[];
 for(const[s,c,m]of e.g){const map=new Map(),t=MT[m];for(let i=s;i<s+c;i++){const v=ix[i];let k=map.get(v);if(k===undefined){k=P.length/3;map.set(v,k);P.push(p[v*3]/8192,p[v*3+1]/8192,p[v*3+2]/8192);N.push(n[v*3]/127,n[v*3+1]/127,n[v*3+2]/127);U.push(uv[v*2]/65535,uv[v*2+1]/65535);Aa.push(ao[v]/255);C.push(...t[0]);M.push(t[1],t[2],t[3],t[4]);if(z)Z.push(z[v*3]/127,z[v*3+1]/127,z[v*3+2]/127)}I.push(k)}}
 const F=(a,k)=>new THREE.Float32BufferAttribute(a,k);g.setAttribute('position',F(P,3));g.setAttribute('normal',F(N,3));g.setAttribute('uv',F(U,2));g.setAttribute('ao',F(Aa,1));if(z)g.setAttribute('zone',F(Z,3));else{g.setAttribute('tone',F(C,3));g.setAttribute('mrc',F(M,4))}
 g.setIndex(I);g.computeBoundingSphere();return cache[name]=g}
const AO=`#ifdef USE_ENVMAP
 reflectedLight.indirectSpecular*=clamp(pow(vAo+max(dot(normal,normalize(vViewPosition)),0.),1.5)-1.+vAo,0.05,1.);
#endif
 reflectedLight.indirectDiffuse*=vAo;
#ifdef USE_CLEARCOAT
 clearcoatSpecularIndirect*=smoothstep(.15,.8,vAo);
#endif`;
const NOI=`float sq(float x){return x*x;}
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+1.),f.x),f.y),f.z);}`;
export const ND=8;
function bodyMat(map,accent,dn){const m=new THREE.MeshPhysicalMaterial({clearcoat:1,clearcoatRoughness:.06,envMapIntensity:1});m.userData.key='moto';const Um=m.userData.u={liv:{value:map},dP:{value:dn.P},dD:{value:dn.D},acc:{value:new THREE.Color(accent)}};m.onBeforeCompile=s=>{Object.assign(s.uniforms,Um);
 s.vertexShader='attribute float ao;attribute vec3 tone;attribute vec4 mrc;varying float vAo;varying vec3 vTone;varying vec4 vM;varying vec2 vLu;varying vec3 vR;varying float vDm;uniform vec4 dP['+ND+'],dD['+ND+'];\n'+s.vertexShader.replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
vec3 dfo=vec3(0.);vDm=0.;for(int i=0;i<${ND};i++){float w=dD[i].w;if(w>0.){vec3 r=(position-dP[i].xyz)/dP[i].w;float q=dot(r,r);if(q<4.){float f=exp(-q*2.2),cr=1.+.42*sin(position.z*29.+position.y*41.+float(i)*2.1)*sin(position.x*37.+position.z*17.+float(i));vec3 D=dD[i].xyz*w*cr;dfo+=D*f;objectNormal+=4.4*r/dP[i].w*f*dot(D,objectNormal);vDm=max(vDm,exp(-q*1.3)*min(1.,w*8.5));}}}
objectNormal=normalize(objectNormal);`).replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed+=dfo;vAo=ao;vTone=tone;vM=mrc;vLu=uv;vR=position;');
 s.fragmentShader=('uniform sampler2D liv;uniform vec3 acc;varying float vAo;varying vec3 vTone;varying vec4 vM;varying vec2 vLu;varying vec3 vR;varying float vDm;'+NOI+'\n'+s.fragmentShader).replace('#include <color_fragment>','diffuseColor.rgb=vM.w>1.5?acc:vM.w>.5?texture2D(liv,vLu).rgb:vTone;float gr=n3(vR*420.);diffuseColor.rgb*=vM.w<.5&&vM.x>.5?.75+.5*gr:1.;\nfloat sc=0.;if(vDm>.015){float a=n3(vec3(vR.z*5.,vR.y*130.,vR.x*70.)),b=n3(vR*41.),c2=n3(vR*10.),k=vDm*1.12+(b-.5)*.42+(c2-.5)*.45,pt=smoothstep(.55,.63,k),ln=smoothstep(.60,.70,a+vDm*.26-.08)*smoothstep(.10,.34,k);vec3 fib=mix(vec3(.46,.45,.40),vec3(.17,.165,.155),smoothstep(.35,.7,b));fib=mix(fib,vec3(.018),smoothstep(.98,1.10,k));diffuseColor.rgb=mix(diffuseColor.rgb*(1.-.35*smoothstep(.2,.5,k)),fib,max(pt*.95,ln*.7));sc=max(pt,ln*.75);}')
 .replace('#include <roughnessmap_fragment>','float drop=smoothstep(.62,.74,n3(vR*vec3(95.,75.,95.)))*step(vM.x,.7)*(1.-smoothstep(.004,.011,fwidth(vR.x)+fwidth(vR.y)+fwidth(vR.z)));float roughnessFactor=clamp(vM.x+(gr-.5)*.12*step(.4,vM.x)-drop*.2,.04,1.);roughnessFactor=mix(roughnessFactor,.82,sc);').replace('#include <metalnessmap_fragment>','float metalnessFactor=vM.y;')
 .replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\nmaterial.clearcoat*=max(vM.z,drop*.8)*(1.-sc);material.clearcoatRoughness=mix(.075,.03,drop);').replace('#include <aomap_fragment>',AO)};return worldMat(m)}
// ---------- decoración ----------
export function livery(o,W=2048){const c=document.createElement('canvas');c.width=W;c.height=W*.75;const x=c.getContext('2d'),B=W/4;x.fillStyle=o.a;x.fillRect(0,0,W,c.height);
 const X=z=>(z+1.7)/3.5*W,band=(b,f)=>{x.save();x.beginPath();x.rect(0,(2-b)*B,W,B);x.clip();x.translate(0,(2-b)*B);f();x.restore()};
 const poly=(P,col)=>{x.fillStyle=col;x.beginPath();P.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.closePath();x.fill()};
 const side=left=>{const Y=y=>(1-(y+.35)/1.4)*B;const q=(L,col)=>poly(L.map(p=>[X(p[0]),Y(p[1])]),col);
  // casco: cuña de color que sube hacia proa
  q([[-1.8,-.4],[1.9,-.4],[1.9,.62],[1.25,.36],[.55,.17],[-.35,.10],[-1.8,.06]],o.p);q([[-1.8,.075],[-.35,.115],[.55,.185],[1.25,.375],[1.9,.64],[1.9,.70],[1.22,.41],[.52,.215],[-.38,.142],[-1.8,.10]],o.d);
  // columna y capó lateral
  q([[-1.2,.30],[-.55,.30],[-.15,.80],[-.62,.80]],o.p);q([[-.48,.30],[-.40,.30],[0,.80],[-.08,.80]],o.d);q([[.2,.30],[1.0,.44],[1.7,.60],[1.9,1.1],[1.1,.735],[.55,.62],[.12,.56]],o.p);q([[.12,.575],[.55,.635],[1.1,.75],[1.8,.70],[1.8,.76],[1.1,.785],[.5,.67],[.1,.60]],o.d);
  const tx=(s,z,y,h,col,it=1)=>{x.save();x.translate(X(z),Y(y));if(left)x.scale(-1,1);if(it)x.transform(1,0,-.22,1,0,0);x.scale(1.25,1);x.font=`900 ${h*B/1.4}px "Saira Condensed","Arial Narrow",sans-serif`;x.textAlign='center';x.textBaseline='middle';x.fillStyle=col;x.fillText(s,0,0);x.restore()};
  tx(o.n,-1.12,.185,.19,o.d);tx('COSTA TURBO',-.12,.215,.13,o.d);tx(o.n,.62,.52,.0001,o.d)};
 band(0,()=>side(1));band(1,()=>side(0));
 band(2,()=>{const Y=v=>B-(v+.65)/1.3*B,q=(L,col)=>{poly(L.map(p=>[X(p[0]),Y(p[1])]),col);poly(L.map(p=>[X(p[0]),Y(-p[1])]),col)};
  q([[.3,.0],[1.8,.0],[1.8,.05],[1.2,.085],[.55,.10],[.3,.10]],o.p);q([[.3,.10],[.55,.10],[1.2,.085],[1.8,.05],[1.8,.075],[1.2,.11],[.55,.128],[.3,.128]],o.d);q([[.45,.65],[.7,.30],[1.8,.13],[1.8,.7]],o.p);
  x.save();x.translate(X(1.02),Y(0));x.rotate(-Math.PI/2);x.scale(1.1,1);x.font=`900 ${.17/1.3*B}px "Saira Condensed","Arial Narrow",sans-serif`;x.textAlign='center';x.textBaseline='middle';x.fillStyle=o.a;x.fillText(o.n,0,0);x.restore()});
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
// ---------- estampados de playa (dibujados aquí, se repiten sin costura) ----------
const PR={};
export function print(k,c){const id=k+c;if(PR[id])return PR[id];const N=MOVIL?512:1024,q=document.createElement('canvas');q.width=q.height=N;const x=q.getContext('2d');let sd=k.length*97+c.length*31+c.charCodeAt(1)*7+c.charCodeAt(4);const r=()=>(sd=(sd*16807+11)%2147483647)/2147483647,C=c.split(',');x.fillStyle=C[0];x.fillRect(0,0,N,N);
 const tile=(X,Y,R,f)=>{for(const a of[-N,0,N])for(const b of[-N,0,N]){if(X+a<-R||X+a>N+R||Y+b<-R||Y+b>N+R)continue;x.save();x.translate(X+a,Y+b);f();x.restore()}};
 const hoja=(L,w,col,ner)=>{x.fillStyle=col;for(let i=0;i<9;i++)for(const d of[-1,1]){const t=i/9,y=-L*(.06+t*.9),l=w*Math.sin(Math.PI*(.16+t*.80));x.beginPath();x.moveTo(0,y);x.quadraticCurveTo(d*l*.55,y-L*.10,d*l,y-L*.02);x.quadraticCurveTo(d*l*.6,y+L*.045,0,y+L*.075);x.fill()}x.strokeStyle=ner;x.lineWidth=L*.014;x.beginPath();x.moveTo(0,L*.12);x.lineTo(0,-L*.98);x.stroke()};
 const flor=(R,a,b,d)=>{for(let i=0;i<5;i++){x.save();x.rotate(i*Math.PI*.4);x.fillStyle=a;x.beginPath();x.moveTo(0,0);x.bezierCurveTo(-R*.62,-R*.30,-R*.66,-R*.98,-R*.16,-R*.94);x.quadraticCurveTo(0,-R*1.10,R*.18,-R*.93);x.bezierCurveTo(R*.66,-R*.95,R*.60,-R*.28,0,0);x.fill();x.strokeStyle=b;x.lineWidth=R*.022;for(const u of[-.22,0,.22]){x.beginPath();x.moveTo(0,-R*.12);x.quadraticCurveTo(u*R*.9,-R*.5,u*R*1.25,-R*.80);x.stroke()}x.fillStyle=b;x.globalAlpha=.75;x.beginPath();x.ellipse(0,-R*.17,R*.085,R*.24,0,0,7);x.fill();x.restore()}x.strokeStyle=d;x.lineWidth=R*.055;x.lineCap='round';x.beginPath();x.moveTo(0,0);x.quadraticCurveTo(R*.22,-R*.22,R*.30,-R*.55);x.stroke();x.fillStyle=d;for(let i=0;i<7;i++){x.beginPath();x.arc(R*.30+Math.cos(i*2.4)*R*.07,-R*.56+Math.sin(i*2.4)*R*.08,R*.034,0,7);x.fill()}};
 if(k==='flores'||k==='palmas'){const P=[],D=(X,Y,m)=>P.every(p=>{const a=Math.min(Math.abs(p[0]-X),N-Math.abs(p[0]-X)),b=Math.min(Math.abs(p[1]-Y),N-Math.abs(p[1]-Y));return Math.hypot(a,b)>m});for(let i=0;i<34;i++){const X=r()*N,Y=r()*N,a=r()*6.3,L=N*(.17+r()*.09);tile(X,Y,L*1.1,()=>{x.rotate(a);x.translate(0,L*.45);hoja(L,L*.34,i%3?C[2]:C[3],C[0])})}
  if(k==='flores')for(let i=0;i<400&&P.length<15;i++){const X=r()*N,Y=r()*N;if(!D(X,Y,N*.21))continue;P.push([X,Y]);const a=r()*6.3,R=N*(.092+r()*.03),w=P.length%4===0;tile(X,Y,R*1.2,()=>{x.rotate(a);flor(R,w?C[4]:C[1],w?C[1]:C[4],C[5]||'#f3c33c')})}}
 else if(k==='rayas'){for(let i=0;i<8;i++){const y=i*N/8;x.fillStyle=C[1];x.fillRect(0,y,N,N/22);x.fillStyle=C[2];x.fillRect(0,y+N/17,N,N/90)}}
 else if(k==='lunares'){for(let i=0;i<64;i++){const X=(i%8+.25+(i>>3)%2*.5)*N/8,Y=((i>>3)+.5)*N/8;tile(X,Y,40,()=>{x.fillStyle=C[1];x.beginPath();x.arc(0,0,N/42,0,7);x.fill()})}}
 else if(k==='olas'){for(let j=0;j<12;j++)for(const[o,w,u]of[[0,.020,1],[.030,.008,2]]){x.strokeStyle=C[u];x.lineWidth=N*w;x.beginPath();for(let i=0;i<=128;i++){const X=i/128*N,Y=((j+.5)/12+o)*N+Math.sin(i/128*Math.PI*8+(j%2)*Math.PI)*N*.016;i?x.lineTo(X,Y):x.moveTo(X,Y)}x.stroke()}}
 const t=new THREE.CanvasTexture(q);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return PR[id]=t}
const PL={hawai:'#0d5c73,#f2efe4,#1c8a86,#0a3f55,#ff7a4d',coral:'#ef5a3c,#fff1dc,#c93a26,#ffb27a,#ffe08a',noche:'#14213d,#f6c667,#20406b,#2f6f7e,#f28f6b',lima:'#f4f1e6,#2f8f6b,#3fae7d,#a9cf57,#ff6f61',arena:'#d9b98a,#fdf6e6,#b98f58,#8d6a3d,#c94f3a',turq:'#19a7a8,#ffffff,#0f7f86,#8fe0d0,#ff8a5c',rosa:'#ff6f91,#fff3ec,#d9466f,#ffb3a7,#ffd166',negro:'#17191c,#ece7da,#2b2f35,#3b4148,#e7b84a'};
export function PAL(k){return PL[k]}
// ---------- piloto ----------
// conjuntos: t = arriba (hombre 0 nada, 1 camisa, 2 tirantes · mujer 1 bikini, 2 bañador), s = pantalón corto, a/b = estampados, r = ribete, c = gorra
// t arriba (0 nada, 1 camisa, 2 tirantes), s pantalón corto, a/b estampados · bikini: k 0 el suyo, 1 liso, 2 con flores; c color, d flores
export const LOOKS={m:[{n:'Camisa hawaiana',t:1,a:['liso',PAL('arena')],b:['flores',PAL('coral')]},{n:'Sin camiseta',t:0,a:['flores',PAL('hawai')]},{n:'Camisa de palmeras',t:1,a:['liso','#ece6d8,#fff,#fff'],b:['palmas',PAL('noche')]}],
 f:[{n:'Bikini de flores',s:0,k:0},{n:'Bikini rojo',s:0,k:2,c:'#b80d20',d:'#ffd9c9'},{n:'Bikini negro y short',k:1,c:'#0e0f12',d:'#e2ae4a',a:['liso','#6f93b3,#fff,#fff']}]};
const V=(x,y,z)=>new THREE.Vector3(x,y,z),Q=()=>new THREE.Quaternion();
// articulaciones en la postura de pilotaje: [cadera, cintura, pecho, cabeza] y por lado [hombro, codo, muñeca, cadera, rodilla, tobillo]
const REST={};for(const s in JOINTS){const J=JOINTS[s],v=a=>V(...a),L=g=>{const m=a=>V(a[0]*g,a[1],a[2]);return{sh:m(J.sh),el:m(J.el),wr:m(J.wr),hp:m(J.hp),kn:m(J.kn),an:m(J.an)}};const o=REST[s]={hip:v(J.hip),waist:v(J.waist),chest:v(J.chest),head:v(J.head),hc:v(J.hc),S:[L(1),L(-1)]};if(J.tie)o.tie=v(J.tie);if(J.ear)o.ear=v(J.ear);if(J.cap)o.cap=J.cap.map(v);o.all=[o.hip,o.waist,o.chest,o.head,...o.S.flatMap(l=>[l.sh,l.el,l.wr,l.hp,l.kn,l.an])]}
let KIT=null;export const setKits=k=>{KIT=k};
// cuerpo: 0 piel, 1 bañador corto, 2 camisa o bikini, 3 ojos
const kitMat=o=>{const m=new THREE.MeshPhysicalMaterial({side:THREE.DoubleSide,roughness:.6,envMapIntensity:1,normalMap:KIT.m.n});m.userData.key='playa';const U=m.userData.u={kC:{value:null},kG:{value:null},p1:{value:null},p2:{value:null},skn:{value:new THREE.Color(o.sk)},hrc:{value:new THREE.Color(o.hr)},ct:{value:new THREE.Color('#fff')},tl:{value:3},top:{value:0},sho:{value:1},wv:{value:new THREE.Vector4()},neck:{value:new THREE.Vector3()},fp:{value:0},wet:{value:.5}};
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader=`attribute float ao,part;attribute vec2 pu;varying float vAo,vPt;varying vec3 vR;varying vec2 vKu,vPu;uniform float top,tl;uniform vec4 wv;
// camisa al viento: x fuerza, y tiempo, z de lado, w subida. La espalda se hincha, el faldón flamea y las mangas vibran
vec3 cam_(vec3 p,vec3 n){float bk=smoothstep(.25,-.55,n.z),h=smoothstep(1.20,.93,p.y),ax=abs(p.x),mg=smoothstep(.185,.25,ax),co=1.-smoothstep(1.24,1.33,p.y),t=wv.y,w=wv.x;
 float a=p.y*34.+p.x*7.*sin(t*2.1)+t*17.,b=p.y*21.-p.x*23.+t*11.3,f=.6*pow(.5+.5*sin(a+.9*sin(p.x*13.+t*4.7)),1.4)+.4*pow(.5+.5*sin(b),1.3);
 float u=clamp((p.y-.90)/.42,0.,1.),glo=sin(3.1416*pow(u,.75))*(.84+.16*sin(t*8.7))*smoothstep(.30,.08,ax);
 vec3 d=n*w*co*(1.-mg)*(bk*(.046*glo+f*(.017+.021*h))+(1.-bk)*f*(.004+.010*h*h));
 d+=vec3(p.x*.55*sin(t*9.+p.y*8.)+wv.z*.05,.38+wv.w,-1.)*w*h*h*(1.-mg)*(bk*(.060+.034*sin(t*19.-p.x*8.)+.014*sin(t*31.+p.x*17.))+(1.-bk)*smoothstep(.06,.17,ax)*.022*(1.+sin(t*23.+ax*20.)));
 d+=n*w*mg*smoothstep(.44,.30,ax)*(.004+.011*(1.+sin(ax*52.-t*27.+p.y*31.))*smoothstep(.20,.30,ax))+vec3(0.,.15,-1.)*w*mg*max(0.,-n.z)*.014*(1.+.5*sin(t*21.+ax*30.));return d;}
`+s.vertexShader.replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
 vec3 cD=vec3(0.);if(part>1.5&&part<2.5&&tl>2.5&&top>.5&&top<1.5&&wv.x>.01){vec3 n0=normalize(normal),t1=normalize(cross(n0,vec3(.03,1.,.02))),t2=cross(n0,t1);cD=cam_(position,n0);vec3 q1=t1*.008+cam_(position+t1*.008,n0)-cD,q2=t2*.008+cam_(position+t2*.008,n0)-cD;vec3 nn=cross(q1,q2);objectNormal=normalize(nn*sign(dot(nn,n0))+n0*1e-6);}`).replace('#include <begin_vertex>','#include <begin_vertex>\nvAo=ao;vPt=part;vR=position;vKu=uv;vPu=pu;transformed+=cD;');
 s.fragmentShader=('uniform sampler2D kC,kG,p1,p2;uniform vec3 skn,hrc,ct;uniform vec3 neck;uniform float fp,wet,tl,top,sho;varying float vAo,vPt;varying vec3 vR;varying vec2 vKu,vPu;'+NOI+'\n'+s.fragmentShader).replace('#include <color_fragment>',`int pt=int(vPt+.5);if(!gl_FrontFacing&&pt==0)discard;if(fp>.5&&(pt>=2||vR.y>1.335||abs(vR.x)<.195&&vR.y>.93))discard;
 vec3 F=texture2D(kG,vKu).rgb,T0=texture2D(kC,vKu).rgb,T1=texture2D(p1,vPu*2.1+.13).rgb,T2=texture2D(p2,vPu*1.95).rgb,Tn=texture2D(normalMap,vec2((clamp(vKu.x,.002,.998)+float(min(pt,tl<2.5?1:2)))/tl,vKu.y)).xyz,zc,mN=vec3(0.,0.,1.);float cav=1.,rgh=.5,wt=0.,nk=0.,bmp=0.,mtl=0.,px=fwidth(vR.x)+fwidth(vR.y)+fwidth(vR.z),dT=((top>1.5?F.b:F.g)-.5)*.1,dS=(F.r-.5)*.1;bool fem=tl<2.5;
 if(pt<2||pt==2&&!fem){cav=Tn.z;mN.xy=Tn.xy*2.-1.;mN.z=sqrt(max(.05,1.-dot(mN.xy,mN.xy)));}
 if(pt==0){bool hd=vKu.x>.638&&vKu.y>.145;if(top>.5&&!hd&&dT>(tl>2.5&&top<1.5&&vR.y<1.12?.047:.012))discard;
  zc=skn*T0*T0*2.;float h=hd?F.r:0.;zc=mix(zc,hrc*.55,h);
  float dr=(fem?(hd?0.:.55):(hd?.4:1.))*smoothstep(.80,.835,n3(vR*vec3(300.,230.,300.)))*(1.-smoothstep(.0012,.0045,px))*(1.-h);wt=dr;rgh=mix(.47-.13*wet,.40,h)-.14*n3(vR*13.)*wet;if(fem){rgh-=.05;if(hd)rgh=mix(rgh,.20,F.g);vec3 cq=vR-neck;float pl=dot(cq,vec3(0.,.80,.60)),en=step(length(cq),.135)*step(abs(vR.x),.10),ln=smoothstep(.0011,.0006,abs(pl))*en,pd=step(0.,cq.z)*smoothstep(1.,.8,length(vec2(vR.x/.0042,(pl+.0075)/.0066)))*en,au=max(ln,pd);zc=mix(zc,vec3(.95,.62,.22)*(.75+.25*sin(vR.x*2600.)*ln+.25*pd),au);mtl=au;rgh=mix(rgh,.22,au);}rgh=mix(rgh,.10,dr);zc*=1.-.10*dr;bmp=.16*(1.-dr);nk=300.;
  if(!hd){float sh=top>.5?smoothstep(-.016,.002,dT):0.;zc*=1.-.55*sh;}}
 else if(pt==3){vec2 e=(vKu-.5)*.05;float r=length(e),a=atan(e.y,e.x);zc=mix(vec3(.62,.58,.55),mix(vec3(.10,.055,.03),vec3(.20,.12,.06),.5+.5*sin(a*23.)),smoothstep(.0062,.0056,r));zc=mix(zc,vec3(.004),smoothstep(.0028,.0024,r));rgh=.08;}
 else{float d=pt==1?dS:dT;if(d<0.||pt==1&&sho<.5||pt==2&&top<.5)discard;
  if(pt==1||!fem){zc=pt==1?T1:T2;zc*=1.-.42*exp(-sq((d-.0165)/.0011))-.30*exp(-sq((d-.0150)/.0022))-.35*smoothstep(.0022,0.,d);
   if(pt==2&&top<1.5&&vR.z>-.1){float u=abs(vKu.x-.381);zc*=1.-.40*exp(-sq((u-.0125)/.0007))*step(d,.6);}
   rgh=.82;nk=1500.;bmp=.30;vec2 tq=vKu*900.;float fw=clamp(1.-max(fwidth(tq.x),fwidth(tq.y))*1.1,0.,1.);zc*=1.+sin(tq.x*6.283)*sin(tq.y*6.283)*fw*.16;
   wt=smoothstep(.42,.74,n3(vR*8.5)*.55+n3(vR*23.)*.2+wet*.55+(1.02-vR.y)*(pt==1?.9:.35));zc*=1.-wt*.36;rgh=mix(rgh,.38,wt);}
  else{zc=T2;float tr=smoothstep(.0062,.0054,d);zc=mix(zc,ct,tr);zc*=1.-.35*exp(-sq((d-.0066)/.0008))-.25*smoothstep(.0012,0.,d);rgh=.44-.14*wet;nk=1900.;bmp=.10;}}
 diffuseColor.rgb=zc*mix(1.,cav,.80);`)
 .replace('#include <normal_fragment_maps>',`normal=normalize(tbn*mN);{float k=(1.-smoothstep(.0009,.0030,px))*bmp;if(k>.01){vec3 q=vR*(pt==0?620.:nk);normal=normalize(normal+(vec3(n3(q),n3(q+19.),n3(q+41.))-.5)*k);}if(pt==0&&wt>.02)normal=normalize(normal-clamp(vec3(dFdx(wt),dFdy(wt),0.),-.22,.22));}`)
 .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(rgh,.04,1.);').replace('#include <metalnessmap_fragment>','float metalnessFactor=mtl;')
 .replace('#include <lights_fragment_begin>',`#include <lights_fragment_begin>
 if(pt==0){float q=dot(normal,directLight.direction),w=clamp((q+.38)/1.38,0.,1.)-clamp(q,0.,1.);reflectedLight.directDiffuse+=directLight.color*w*diffuseColor.rgb*vec3(.26,.10,.06)*RECIPROCAL_PI*2.;}`)
 .replace('#include <aomap_fragment>',`float cA=clamp(vAo*1.6,0.,1.)*mix(1.,cav,.5);cA=pt==0?mix(cA,1.,.14):mix(cA,1.,.30);\n`+AO.replaceAll('vAo','cA'))};return worldMat(m)};
// cuerpo: piel, pelo y bañador con textura de foto
const lin=c=>new THREE.Color(c),BASE=lin('#d8a684'),PELO=lin('#8d6f47');
const fotoMat=()=>{const m=new THREE.MeshPhysicalMaterial({roughness:.5,envMapIntensity:1,normalMap:KIT.m.pn,normalScale:new THREE.Vector2(.9,.9)});m.userData.key='foto';const U=m.userData.u={kC:{value:null},kM:{value:null},p1:{value:null},tn:{value:new THREE.Color('#fff')},th:{value:new THREE.Color('#fff')},cS:{value:new THREE.Color('#fff')},cF:{value:new THREE.Color('#fff')},md:{value:0},cvf:{value:new THREE.Vector3()},fp:{value:0},wet:{value:.5}};
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader='attribute float ao;attribute vec3 cv;varying float vAo;varying vec3 vR,vCv;varying vec2 vU;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvAo=ao;vR=position;vCv=cv;vU=uv;');
 s.fragmentShader=('uniform sampler2D kC,kM,p1;uniform vec3 tn,th,cS,cF,cvf;uniform float md,fp,wet;varying float vAo;varying vec3 vR,vCv;varying vec2 vU;'+NOI+'\n'+s.fragmentShader).replace('#include <color_fragment>',`if(dot(cvf,step(vec3(.5),vCv))>.5)discard;if(fp>.5&&(vR.y>1.30||abs(vR.x)<.20&&vR.y>.93))discard;
 vec3 T0=texture2D(kC,vU).rgb,M0=texture2D(kM,vU).rgb,zc=T0*tn;bool cab=vU.x<.5;float tela=cab?0.:smoothstep(.30,.70,M0.g),px=fwidth(vR.x)+fwidth(vR.y)+fwidth(vR.z),rgh=.52-M0.r*.55-.10*wet,ojo=cab?smoothstep(.098,.106,vU.x)*smoothstep(.178,.170,vU.x)*smoothstep(.165,.155,vU.y):0.,nk=0.,bmp=.10,nf=700.;
 if(cab){float hp=M0.b*(1.-ojo);zc=mix(zc,T0*th,hp);rgh=mix(rgh,.66,hp);zc=mix(zc,T0*.80,ojo);rgh=mix(rgh,.07,ojo);bmp*=1.-max(hp,ojo);}
 else{float dr=(1.-tela)*smoothstep(.81,.845,n3(vR*vec3(290.,220.,290.)))*(1.-smoothstep(.0012,.0045,px))*wet*1.4;rgh=mix(rgh,.09,min(1.,dr));zc*=1.-.08*dr;nk=dr;
  if(tela>.01){vec3 q=T0*vec3(1.12,1.,.84);if(md>.5){float fl=M0.b;q=md>2.5?texture2D(p1,vU*vec2(5.6,2.8)).rgb:cS*(.86+M0.r*1.3);if(md>1.5&&md<2.5)q=mix(q,cF*(.75+M0.r),fl);}float e=M0.g*(1.-M0.g)*4.;q*=1.-.40*e*tela;zc=mix(zc*(1.-.30*e),q,tela);rgh=mix(rgh,.62-.16*wet,tela);bmp=mix(bmp,.22,tela);nf=mix(700.,1500.,tela);}}
 diffuseColor.rgb=zc;`)
 .replace('#include <normal_fragment_maps>',`vec3 n0=normal;
#include <normal_fragment_maps>
 normal=normalize(mix(normal,n0,ojo));{float k=(1.-smoothstep(.0009,.0030,px))*bmp;if(k>.01){vec3 q=vR*nf;normal=normalize(normal+(vec3(n3(q),n3(q+19.),n3(q+41.))-.5)*k);}if(nk>.02)normal=normalize(normal-clamp(vec3(dFdx(nk),dFdy(nk),0.),-.2,.2));}`)
 .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(rgh,.04,1.);')
 .replace('#include <lights_fragment_begin>',`#include <lights_fragment_begin>
 {float q=dot(normal,directLight.direction),w=clamp((q+.40)/1.40,0.,1.)-clamp(q,0.,1.);reflectedLight.directDiffuse+=directLight.color*w*diffuseColor.rgb*vec3(.30,.13,.08)*(1.-tela)*RECIPROCAL_PI*1.8;}`)
 .replace('#include <aomap_fragment>',`float cA=mix(clamp(vAo*1.5,0.,1.),1.,.16);\n`+AO.replaceAll('vAo','cA'))};return worldMat(m)};
// pelo: mechones con reflejo anisótropo y viento
const hairMat=(c,tail,B)=>{const m=new THREE.MeshStandardMaterial({color:c,roughness:.55,envMapIntensity:.9,side:THREE.DoubleSide,alphaTest:.30});m.alphaToCoverage=true;m.userData.key='pelo'+tail;m.userData.u=B;m.onBeforeCompile=s=>{Object.assign(s.uniforms,B);s.vertexShader='uniform vec3 tp[7],cap;uniform float wnd,ht,cap2;attribute vec3 tg;attribute vec2 ra;varying vec2 vHu,vRa;varying vec3 vR,vTg;\n'+(tail?`vec3 kC,kT;vec3 gira(vec3 v){vec3 k=vec3(-kT.z,0.,kT.x);return v+cross(k,v)+cross(k,cross(k,v))/(1.+max(-.96,-kT.y));}
void cadena(float s){s=clamp(s,0.,5.999);int i=int(s);float f=s-float(i);vec3 b=tp[i],c=tp[i+1],a=i>0?tp[i-1]:b*2.-c,d=i<5?tp[i+2]:c*2.-b;kC=.5*((2.*b)+(c-a)*f+(2.*a-5.*b+4.*c-d)*f*f+(3.*b-a-3.*c+d)*f*f*f);kT=normalize(.5*((c-a)+2.*(2.*a-5.*b+4.*c-d)*f+3.*(3.*b-a-3.*c+d)*f*f)+vec3(0.,-1e-5,0.));}
`:'')+s.vertexShader.replace('#include <beginnormal_vertex>',tail?'cadena(-position.y/.09);vec3 objectNormal=gira(normal);':'#include <beginnormal_vertex>').replace('#include <begin_vertex>',`#include <begin_vertex>
 vHu=uv;vRa=ra;vR=position;vTg=normalize(normalMatrix*${tail?'gira(tg)':'tg'});{float t=uv.y,r=ra.x*6.283,w=sin(ht*(15.+ra.x*9.)+r+t*3.)+.6*sin(ht*(27.+ra.x*13.)+r*2.3+t*5.);`+(tail?`vec3 lo=vec3(position.x,0.,position.z);lo.xz*=(.80-.22*t)*(1.+.30*wnd*t*t);lo.x+=w*t*t*(.004+.012*wnd);lo.z+=sin(ht*21.+r+t*7.)*t*t*(.003+.010*wnd);transformed=kC+gira(lo);`:`float lk=smoothstep(-.005,-.09,position.y-cap2)*smoothstep(-.02,.02,position.z);transformed+=(vec3(sign(position.x)*(.5+.5*w),.35+.25*w,-1.5-.5*w)*wnd*.030+vec3(w*.004,0.,w*.003))*t*t*lk;transformed+=(vec3(w*.35,.25+w*.25,-.55)*wnd+vec3(w*.10))*t*t*.011*smoothstep(.3,1.,ra.y);`)+'}');
 s.fragmentShader=('uniform vec3 cap;varying vec2 vHu,vRa;varying vec3 vR,vTg;\n'+s.fragmentShader).replace('#include <color_fragment>',(tail?'':'if(cap.z>.5&&vR.y>cap.x*vR.z+cap.y)discard;')+`float hq=vHu.x*7.,hf=fract(hq+vRa.x*5.),hi=floor(hq+vRa.x*5.)+floor(vRa.x*255.)*8.,hr=fract(sin(hi*12.9898)*43758.5),fq=fwidth(hq);float st=smoothstep(.02,.26,hf)*smoothstep(.98,.74,hf);st*=step(vHu.y,.50+.55*hr);st=mix(st,1.-.75*smoothstep(.55,1.05,vHu.y+.35*vRa.x),smoothstep(.45,1.4,fq));diffuseColor.a=st*smoothstep(0.,.05,vHu.x)*smoothstep(1.,.95,vHu.x);
 diffuseColor.rgb*=(.62+.62*hr*(1.-smoothstep(.45,1.6,fq))+.20*vRa.x)*mix(.75,1.22,vHu.y);`)
 .replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);')
 .replace('#include <lights_fragment_begin>',`#include <lights_fragment_begin>
 {vec3 T=normalize(vTg),L=directLight.direction,H=normalize(L+geometryViewDir);float tl=dot(T,L),dl=sqrt(max(0.,1.-tl*tl)),wr=clamp((dot(normal,L)+.42)/1.42,0.,1.),j=(vRa.x-.5)*.16;float a=dot(normalize(T+normal*(.05+j)),H),b=dot(normalize(T-normal*(.13-j)),H);float s1=pow(max(0.,1.-a*a),46.),s2=pow(max(0.,1.-b*b),9.);
 float ds=mix(.35,1.,vRa.y);reflectedLight.directDiffuse=directLight.color*diffuseColor.rgb*wr*(.35+.65*dl)*.27*ds;reflectedLight.directSpecular=directLight.color*wr*ds*(s1*.030+s2*.20*diffuseColor.rgb);}`)
 .replace('#include <aomap_fragment>','{float k=mix(.30,1.,vRa.y);reflectedLight.indirectDiffuse*=k;reflectedLight.indirectSpecular*=k*.55*diffuseColor.rgb;}')};return worldMat(m)};
const plain=(o,k)=>{const m=new THREE.MeshPhysicalMaterial(o);if(k){m.userData.key='gorra';m.userData.c={value:new THREE.Color(k)};m.userData.u={cz:m.userData.c};m.onBeforeCompile=s=>{s.uniforms.cz=m.userData.c;s.vertexShader='attribute float zn;varying float vZn;varying vec3 vR;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvZn=zn;vR=position;');s.fragmentShader=('uniform vec3 cz;varying float vZn;varying vec3 vR;'+NOI+'\n'+s.fragmentShader).replace('#include <color_fragment>','diffuseColor.rgb=mix(diffuseColor.rgb,cz,step(.5,vZn));diffuseColor.rgb*=.84+.32*n3(vR*900.);{float a=atan(vR.x,vR.z-.06);diffuseColor.rgb*=1.-.35*step(vZn,.5)*exp(-sq((fract(a/1.0472+.5)-.5)*1.0472/.022));}')}}return worldMat(m)};
// ropa por persona: [parte de arriba 0/1/2, bañador corto sí/no, estampados, ribete]
const qa=Q(),qb=Q(),qh=Q(),qw=Q(),qc=Q(),qk=Q(),mA=new THREE.Matrix4(),mB=new THREE.Matrix4(),eu=new THREE.Euler(),va=V(),vb=V(),vc=V(),vd=V(),ve=V(),vf=V(),AX=V(0,.93,-.36).normalize(),PV=V(0,1.0,.47),UP=V(0,1,0);
const basis=(m,d,n)=>{const z=vf.crossVectors(d,n).normalize(),y=ve.crossVectors(z,d);return m.makeBasis(d,y,z)};
// giro que lleva (dirección, normal de flexión) de reposo a la nueva
function orient(q,d0,n0,d1,n1){basis(mA,d0,n0);basis(mB,d1,n1);mB.multiply(mA.transpose());return q.setFromRotationMatrix(mB)}
let ARO,ORO,GOMA,NUDO;
export class CraftModel{
 constructor(o,hi,texW){const S=hi?'':'_lo';this.o=o;this.g=new THREE.Group();this.body=new THREE.Group();this.g.add(this.body);this.dn={P:Array.from({length:ND},()=>new THREE.Vector4(0,0,0,1)),D:Array.from({length:ND},()=>new THREE.Vector4()),i:0};this.rg=new THREE.Group();this.body.add(this.rg);this.fall=0;const liv=livery(o,texW),bm=bodyMat(liv,o.p,this.dn);
  this.lm=[];this.hi=hi;const add=(n,m,par)=>{const k=new THREE.Mesh(geo(n+S),m);this.lm.push([k,n]);k.castShadow=k.receiveShadow=true;(par||this.body).add(k);return k};
  add('ski',bm);this.bars=new THREE.Group();this.bars.position.copy(PV);this.body.add(this.bars);add('bars',bm,this.bars).position.copy(PV).negate();
  this.bones=Array.from({length:16},()=>{const k=new THREE.Bone();this.rg.add(k);return k});this.km=kitMat(o);
  this.pm=fotoMat();this.piel=new THREE.SkinnedMesh(geo('body_m'+S),this.pm);this.skin=new THREE.SkinnedMesh(geo('ropa_m'+S),this.km);for(const k of[this.piel,this.skin]){k.castShadow=k.receiveShadow=true;k.frustumCulled=false;this.body.add(k)}this.rhi=hi;this.ojo={x:0,y:0,tx:0,ty:0,t:1,b:0,bt:1+Math.random()*3,s:0,ts:0};this.mira=null;
  this.head=new THREE.Group();this.rg.add(this.head);this.U={tp:{value:Array.from({length:7},(_,i)=>V(0,-.09*i,0))},cap:{value:V(0,0,0)},wnd:{value:0},ht:{value:0},cap2:{value:0}};const lens=worldMat(new THREE.MeshPhysicalMaterial({color:o.lens||'#5a4a3a',metalness:1,roughness:.045,envMapIntensity:1.15}));
  const ad=(m,par)=>{const k=new THREE.Mesh(undefined,m);k.castShadow=k.receiveShadow=true;k.frustumCulled=false;par.add(k);return k};this.hair=new THREE.Group();this.head.add(this.hair);
  this.tm=ad(hairMat(o.hr,1,this.U),this.hair);this.gf=ad(plain({color:o.gf||'#0b0b0c',roughness:.22,clearcoat:1,clearcoatRoughness:.05}),this.head);this.gl=ad(lens,this.head);this.gl.castShadow=false;this.goma=ad(plain({color:'#111',roughness:.8}),this.hair);this.goma.geometry=GOMA||(GOMA=new THREE.TorusGeometry(.0175,.0062,10,28).rotateX(-1.05));this.nudo=ad(this.tm.material.userData.nudo=plain({color:o.hr,roughness:.6}),this.hair);this.nudo.geometry=NUDO||(NUDO=new THREE.SphereGeometry(.0225,20,14).scale(1,1,.8));
  this.tn=null;this.brisa=0;this.aro=[1,-1].map(()=>{const k=new THREE.Mesh(ARO||(ARO=new THREE.TorusGeometry(.0165,.0015,8,36).rotateY(Math.PI/2).translate(0,-.0165,0)),ORO||(ORO=worldMat(new THREE.MeshPhysicalMaterial({color:'#f0b445',metalness:1,roughness:.18,envMapIntensity:1.3}))));k.castShadow=true;this.head.add(k);return k});
  this.st=0;this.lx=0;this.up=0;this.lz=0;this.lk=0;this.lp=0;this.sy=this.sv=0;this.t=Math.random()*60;this.gk=0;this.gs='';this.gt=0;this.look=0;this.cp=this.cr=0;this.ay=0;this.spd=0;this.setRider(o.sx||'m',o.lk||0);this.pose(0,0,0,0,0)}
 // cambia de persona y de ropa
 setRider(s,look){if(look!=null)this.look_=look;this.sx=s;const R=this.R=REST[s],u=this.km.userData.u,w=this.pm.userData.u,K=KIT[s],o=this.o,F=(o.fit&&o.fit[s]||LOOKS[s]),f=F[(this.look_||0)%F.length],q=(a,b)=>[a.r/b.r,a.g/b.g,a.b/b.b];this.km.normalMap=K.n;u.kC.value=u.kG.value=K.g;u.tl.value=s==='f'?2:3;u.top.value=f.t||0;u.sho.value=f.s===0?0:1;if(f.a)u.p1.value=print(...f.a);if(f.b||f.a)u.p2.value=print(...(f.b||f.a));this.skin.visible=!!(f.t||f.s!==0);
  this.pm.normalMap=K.pn;w.kC.value=K.pc;w.kM.value=K.pm;w.cvf.value.set(f.t===1?1:0,f.t===2?1:0,f.s===0?0:1);const t=q(lin(o.sk),BASE);w.tn.value.setRGB(t[0]*.99,t[1]*.92,t[2]*.86);const nat=o.hrn||this.nat,hc=nat?PELO:lin(o.hr),tt=q(hc,s==='f'?PELO:lin('#6a5646'));if(nat)w.th.value.copy(w.tn.value);else w.th.value.setRGB(...tt.map(v=>Math.min(1.9,v)));this.tm.material.color.copy(hc);this.nudo.material.color.copy(hc).multiplyScalar(.7);w.md.value=s==='m'?1:f.k||0;w.cS.value.set(s==='m'?'#14161a':f.c||'#fff');w.cF.value.set(f.d||'#fff');w.p1.value=print('liso','#fff,#fff,#fff');
  const inv=R.all.map(j=>new THREE.Matrix4().makeTranslation(-j.x,-j.y,-j.z)),sk=new THREE.Skeleton(this.bones,inv);this.bones.forEach((b,i)=>b.position.copy(R.all[i]));this.piel.bind(sk,new THREE.Matrix4());this.skin.bind(sk,new THREE.Matrix4());
  for(const k of[this.gf,this.gl]){k.position.copy(R.head).negate();k.visible=!!(o.gafas||f.g)}this.hair.visible=s==='f';this.aro.forEach((k,i)=>{k.visible=s==='f';if(s==='f')k.position.set(R.ear.x*(i?-1:1),R.ear.y-R.head.y,R.ear.z-R.head.z)});if(s==='f')this.hair.position.copy(R.tie).sub(R.head);this.tn=null;this.rgeo()}
 rgeo(){const s=this.sx,S=this.rhi?'':'_lo';this.piel.geometry=geo('body_'+s+S);if(!this.piel.morphTargetInfluences)this.piel.updateMorphTargets();this.skin.geometry=geo('ropa_'+s+S);this.tm.geometry=geo('tail_f'+S);this.gf.geometry=geo('gf_'+s+S);this.gl.geometry=geo('gl_'+s)}
 // cara viva: parpadea, mueve los ojos a saltos y sonríe cuando toca
 sonrie(d=1.6){this.ojo.ts=d}
 cara(dt,sp){const e=this.ojo,m=this.piel.morphTargetInfluences;if(!m)return;const k=r=>1-Math.exp(-dt*r);if((e.bt-=dt)<0){e.bt=Math.random()<.16?.22:1.8+Math.random()*3.8;e.b=1}if(e.b>0)e.b=Math.max(0,e.b-dt/.17);
  if((e.t-=dt)<0){const a=this.mira&&Math.random()<.68;e.t=a?.9+Math.random()*2.2:.35+Math.random()*1.1;e.tx=a?this.mira[0]:(Math.random()-.5)*1.1;e.ty=a?this.mira[1]:(Math.random()-.55)*.5;if(Math.abs(e.tx-e.x)>.55&&e.b<=0)e.b=1}
  e.x+=(e.tx+(Math.random()-.5)*.03-e.x)*k(26);e.y+=(e.ty-e.y)*k(26);e.ts=Math.max(0,e.ts-dt);e.s+=((e.ts>0?1:.12+.10*Math.sin(this.t*.31)+this.brisa*.28)-e.s)*k(e.ts>0?6:2.2);
  m[0]=Math.min(1,Math.sin(Math.min(1,e.b)*Math.PI)*1.05+.10*sp+.10*e.s);m[1]=e.s;m[2]=Math.max(0,e.x);m[3]=Math.max(0,-e.x);m[4]=Math.max(0,e.y);m[5]=Math.max(0,-e.y)}
 gesture(k,d=1.4){if(this.gt<=0){this.gs=k;this.gt=d}}
 pose(steer,lean,up,fwd,dt){const f=(r)=>dt?1-Math.exp(-dt*r):1,k=f(8.5),T=this.t+=dt||0,R=this.R,B=this.bones;this.st+=(steer-this.st)*k;this.lx+=(lean-this.lx)*f(6.5);this.up+=(up-this.up)*f(9);this.lz+=(fwd-this.lz)*f(5.5);this.lk+=(this.look-this.lk)*f(5);
  // las piernas trabajan como suspensión: el cuerpo no copia los golpes del casco
  if(dt){const h=Math.min(dt,.02);this.sv+=(-this.ay*.62-150*this.sy-15*this.sv)*h;this.sy=Math.max(-.075,Math.min(.15,this.sy+this.sv*h))}
  const a=-this.st*.42,ub=Math.max(0,this.up),sp=Math.min(1,this.spd/28),br=Math.sin(T*1.9)*.010,jt=(Math.sin(T*7.3)+Math.sin(T*11.7))*.004*sp,fa=this.fall;this.bars.quaternion.setFromAxisAngle(AX,a);
  const hip=va.copy(R.hip);hip.x+=-this.lx*.095;hip.y+=ub*.16+this.sy+Math.abs(this.lx)*.012;hip.z+=this.lz*.075-ub*.05-this.sy*.12;
  qh.setFromEuler(eu.set(ub*.18+this.lz*.09+this.sy*.7,-this.st*.10,this.lx*.12));B[0].position.copy(hip);B[0].quaternion.copy(qh);
  qc.setFromEuler(eu.set(-ub*.10+this.lz*.20+sp*.10+br+jt-this.sy*.9-this.cp*.25*(1-fa),-this.st*.20-this.lk*.12,this.lx*.30-this.cr*.22*(1-fa)));qw.copy(qh).slerp(qc,.55);
  B[1].position.copy(vb.subVectors(R.waist,R.hip).applyQuaternion(qh).add(hip));B[1].quaternion.copy(qw);const wp=B[1].position;
  B[2].position.copy(vb.subVectors(R.chest,R.waist).applyQuaternion(qw).add(wp));B[2].quaternion.copy(qc);const cp=B[2].position;
  // si un brazo no llega al puño, el tronco acompaña
  if(fa<.5){vd.set(0,0,0);for(let s=0;s<2;s++){const l=R.S[s],sh=vb.subVectors(l.sh,R.chest).applyQuaternion(qc).add(cp).add(vd),w=vc.subVectors(l.wr,PV).applyAxisAngle(AX,a).add(PV).sub(sh),D=w.length(),M=(l.sh.distanceTo(l.el)+l.el.distanceTo(l.wr))*.972;if(D>M&&!(s===0&&this.gk>.3))vd.addScaledVector(w,(D-M)/D)}if(vd.lengthSq()>0){vd.multiplyScalar(1-fa);cp.add(vd);wp.addScaledVector(vd,.6);hip.addScaledVector(vd,.25);B[0].position.copy(hip)}}
  // la cabeza busca el horizonte, mira dentro de la curva y a los rivales
  const lv=(1-fa)*.72;qk.setFromEuler(eu.set(-this.brisa*.13-this.cp*lv-this.lz*.05-sp*.05+jt*1.5-ub*.06,-this.st*.42+this.lk,-this.lx*.10-this.cr*lv,'YXZ'));eu.order='XYZ';
  B[3].position.copy(vb.subVectors(R.head,R.chest).applyQuaternion(qc).add(cp));B[3].quaternion.copy(qk);this.head.position.copy(B[3].position);this.head.quaternion.copy(qk);
  if(dt&&this.gt>0)this.gt-=dt;this.gk+=((this.gt>.25&&fa<.1&&ub<.5?1:0)-this.gk)*f(7);
  for(let s=0;s<2;s++){const l=R.S[s],o=4+s*6,g=s?-1:1,sh=vb.subVectors(l.sh,R.chest).applyQuaternion(qc).add(cp).clone(),wr=l.wr.clone().sub(PV).applyAxisAngle(AX,a).add(PV),qH=B[o+2].quaternion.setFromAxisAngle(AX,a);
   if(fa>.01){wr.lerp(V(.44*g,.06+.20*Math.sin(T*4.6+s*2.1),.18+.16*Math.cos(T*3.9+s)).applyQuaternion(qc).add(sh),fa);qH.slerp(qc,fa)}
   if(s===0&&this.gk>.01){const w=this.gs==='wipe'?V(.03+.055*Math.sin(T*8),.005,.235).applyQuaternion(qk).add(vc.subVectors(R.hc,R.head).applyQuaternion(qk)).add(B[3].position):V(.16,.50+.05*Math.sin(T*9),.12).applyQuaternion(qc).add(sh),e=this.gk*this.gk*(3-2*this.gk);wr.lerp(w,e);wr.y+=Math.sin(e*Math.PI)*.05;qH.slerp(qa.setFromEuler(eu.set(this.gs==='wipe'?-1.1:-1.5,this.gs==='wipe'?1.2:.1,this.gs==='wipe'?.3:0)),e)}
   this.ik(o,l.sh,l.el,l.wr,sh,wr,vd.subVectors(l.el,l.sh).applyQuaternion(qc).add(V(0,.02*sp-this.sy*.6,0)),fa);
   const h=vb.subVectors(l.hp,R.hip).applyQuaternion(qh).add(hip).clone(),an=l.an.clone(),qF=B[o+5].quaternion.identity();if(ub>.02)an.y+=0;if(fa>.01){an.lerp(V(.17*g,-.62,-.02+.26*Math.sin(T*4.1+s*3)).applyQuaternion(qh).add(h),fa);qF.slerp(qa.setFromEuler(eu.set(.7,0,0)).premultiply(qh),fa)}
   this.ik(o+3,l.hp,l.kn,l.an,h,an,vd.subVectors(l.kn,l.hp).add(V(this.lx*g*-.05+.02*g*ub,0,0)),fa)}
  // coleta: cadena de siete puntos con peso, viento de marcha, rachas y choque con la cabeza y la espalda
  if(this.sx==='f'){const L=.09,tie=va.copy(this.hair.position).applyQuaternion(qk).add(B[3].position),hc=vb.subVectors(R.hc,R.head).applyQuaternion(qk).add(B[3].position),N=this.tn||(this.tn=Array.from({length:7},(_,i)=>({p:V(tie.x,tie.y-L*i*.6,tie.z-L*i*.8),v:V(0,0,0)}))),n=Math.max(1,Math.min(8,Math.ceil((dt||0)/.004))),h=(dt||0)/n,W=Math.max(0,this.spd),br=this.brisa;
   for(let k=0;k<n&&h>0;k++){const t=T-dt+h*(k+1),g=-9.8-Math.max(-12,Math.min(22,this.ay))*.55;N[0].p.copy(tie);N[0].v.set(0,0,0);
    for(let i=1;i<7;i++){const q=N[i],f=i/6,wx=W*(.30*Math.sin(t*13.1-i*.95)+.16*Math.sin(t*22.7-i*1.7+1))*f-this.st*W*.16+br*(1.9*Math.sin(t*1.3)+1.3*Math.sin(t*4.1-i*.8)),wy=W*(.10+.20*Math.sin(t*16.3-i*1.15+2)*f+.10*Math.sin(t*27.1-i*2.1)*f)+br*(1.5+1.2*Math.sin(t*3.3-i*.7)),wz=-W*(1+.10*Math.sin(t*9.7))-br*(6.2+2.6*Math.sin(t*1.9)+1.4*Math.sin(t*5.3-i)),rx=wx-q.v.x,ry=wy-q.v.y,rz=wz-q.v.z,m=Math.hypot(rx,ry,rz),c=.30*m/(1+m/11)+1.2,e=1/(1+h*c);
     q.ox=q.p.x;q.oy=q.p.y;q.oz=q.p.z;q.v.set((q.v.x+h*c*wx)*e,(q.v.y+h*(c*wy+g))*e,(q.v.z+h*c*wz)*e);q.p.addScaledVector(q.v,h)}
    for(let j=0;j<7;j++){for(let i=1;i<7;i++){const a=N[i-1].p,b=N[i].p;vd.subVectors(b,a);const l=vd.length()||1e-6,e=(l-L)/l;if(i===1)b.addScaledVector(vd,-e);else{a.addScaledVector(vd,e*.5);b.addScaledVector(vd,-e*.5)}}
     vd.set(0,.10,-1).normalize();for(let i=2;i<7;i++){const b=N[i].p;ve.subVectors(b,N[i-2].p);const l=ve.length(),mn=L*1.62;if(l<mn&&l>1e-5)b.addScaledVector(ve,(mn-l)/l*.4);const zb=-.17-.13*Math.max(0,Math.min(1,(1.42-b.y)/.25));if(b.y<1.42&&b.z>zb+.02&&Math.abs(b.x)<.2)b.z+=(zb+.02-b.z)*.7;ve.subVectors(b,hc);const d=ve.length();if(d<.135)b.addScaledVector(ve,(.135-d)/d)}}
    for(let i=1;i<7;i++){const q=N[i];q.v.set((q.p.x-q.ox)/h,(q.p.y-q.oy)/h,(q.p.z-q.oz)/h);if(q.v.lengthSq()>900)q.v.setLength(30)}}
   if(tie.distanceToSquared(N[1].p)>.05){this.tn=null}qa.copy(qk).invert();for(let i=0;i<7;i++)this.U.tp.value[i].subVectors(N[i].p,tie).applyQuaternion(qa)}
  if(this.sx==='f')this.aro.forEach((k,i)=>{k.rotation.x=Math.min(1.1,sp*.8+this.brisa*.12)+Math.sin(T*(11+i)+i*2)*(.06+.14*sp)});
  {const u=this.km.userData.u.wv.value,g=.86+.10*Math.sin(T*2.3)+.08*Math.sin(T*5.9);u.x+=(Math.min(1.15,this.spd/23+this.brisa*.42)*g-u.x)*f(5);u.y=T%600;u.z+=(-this.st*sp+this.brisa*.5*Math.sin(T*1.7)-u.z)*f(4);u.w+=(Math.max(-.25,Math.min(.8,-this.ay*.03+(this.up>.3?.35:0)))-u.w)*f(6)}
  if(dt)this.cara(dt,sp);
  this.U.wnd.value+=(Math.min(1.25,this.spd/26+.10+this.brisa*.3)-this.U.wnd.value)*f(4);this.U.ht.value=T%200}
 ik(o,a0,b0,c0,a,c,pole,fa){const l1=a0.distanceTo(b0),l2=b0.distanceTo(c0),d=vb.subVectors(c,a);let D=d.length();const mx=(l1+l2)*.997;d.multiplyScalar(1/D);if(D>mx)D=mx;const x=(D*D+l1*l1-l2*l2)/(2*D),h=Math.sqrt(Math.max(0,l1*l1-x*x));vc.copy(pole).addScaledVector(d,-pole.dot(d)).normalize();
  const b=a.clone().addScaledVector(d,x).addScaledVector(vc,h),e=a.clone().addScaledVector(d,D),B=this.bones,d0=b0.clone().sub(a0).normalize(),f0=c0.clone().sub(b0).normalize(),n0=d0.clone().cross(f0).normalize(),d1=b.clone().sub(a).normalize(),n1=d.clone().cross(vc).normalize().negate(),f1=e.clone().sub(b).normalize();
  if(n0.dot(n1)<0&&fa<.01)n1.negate();B[o].position.copy(a);orient(B[o].quaternion,d0,n0,d1,n1);B[o+1].position.copy(b);orient(B[o+1].quaternion,f0,n0,f1,n1);B[o+2].position.copy(e)}
 // abolladura en coordenadas del casco: punto, dirección hacia dentro, profundidad y radio
 dent(x,y,z,nx,ny,nz,d,r){const N=this.dn;let k=-1;for(let i=0;i<ND;i++)if(N.D[i].w>0&&Math.hypot(N.P[i].x-x,N.P[i].y-y,N.P[i].z-z)<.30)k=i;if(k<0){k=N.i++%ND;N.P[k].set(x,y,z,r);N.D[k].set(nx,ny,nz,d)}else{N.P[k].w=Math.min(.62,Math.max(N.P[k].w,r)+.03);N.D[k].w=Math.min(.20,N.D[k].w+d*.55)}}
 repair(){for(const q of this.dn.D)q.w=0;this.dn.i=0}
 // lejos y en pequeño (teléfono) no se dibujan gafas, manillar ni adornos
 sombra(v){if(v===this.sm_)return;this.sm_=v;for(const k of[this.piel,this.skin,this.tm])k.castShadow=v}
 detalle(v){if(v===this.dt_)return;this.dt_=v;for(const k of[this.gf,this.gl,this.goma,this.nudo,...this.aro,...this.bars.children])v?k.layers.enable(0):k.layers.disableAll()}
 lod(h,r){if(h!==this.hi){this.hi=h;for(const[k,n]of this.lm)k.geometry=geo(n+(h?'':'_lo'))}if(r!==this.rhi){this.rhi=r;this.rgeo()}}
 firstPerson(v){this.head.visible=!v;this.km.userData.u.fp.value=this.pm.userData.u.fp.value=v?1:0}
}

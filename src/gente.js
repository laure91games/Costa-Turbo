// Gente de la playa y del paseo: cuerpos escaneados con movimientos capturados (Microsoft Rocketbox, MIT). Datos: tools/playa
import * as THREE from 'three';
import {WORLD,LITE,NOCHE,T as TS} from './gl.js';
import {tAt,rng,lugar} from './world.js';
const PT=32767/14000,TIPO={quieto:0,sent:1,tumb:2};
// ropa de baño y tonos de camisetas
const TELA=['#c8261f','#12161c','#1d4e8f','#e8b21f','#f1efe8','#1f8a6a','#d9508a','#e2682a','#5b3a86','#3fa9bd','#7a1f33','#2b6b3a'].map(h=>new THREE.Color(h));
const VS=`attribute vec4 ia,ib,ic,id,hb,p4,n4;uniform sampler2D mov,ter;uniform vec2 movS;uniform float time;varying vec3 vW,vN,vR,vK;varying vec2 vU;varying vec4 vC,vP;
vec3 gira(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
void hueso(float i,float r,out vec4 q,out vec3 t){float x=(i*2.+.5)*movS.x;q=normalize(textureLod(mov,vec2(x,r),0.));t=textureLod(mov,vec2(x+movS.x,r),0.).xyz;}
void main(){vec3 p=p4.xyz*${PT.toFixed(6)},n=n4.xyz,hw=vec3(n4.w,p4.w,max(0.,1.-n4.w-p4.w));float by=hb.w*255.,pa=by>250.?1.:by>.5?.5:0.,g=pa==.5?(by-1.)/200.:0.,ho=step(0.,ib.w),fa=id.w>2.?0.:id.w,cu=step(.25,pa),lar=step(1.,ic.w);vR=p;
 // corpulencia: barriga, caderas y muslos
 p+=n*cu*fa*(.075*exp(-pow((p.y-1.03)/.15,2.))*mix(.35,1.,smoothstep(-.3,.6,n.z))+.022*smoothstep(1.5,1.1,p.y)*smoothstep(.35,.75,p.y));
 // bañador entero o bermudas con algo de vuelo
 p+=n*step(.25,pa)*step(pa,.75)*lar*g*mix(.003,.008+.024*smoothstep(1.,.62,p.y),ho);
 float ph=fract(ia.x*.3713+ia.z*.7319),r=(ib.x+fract(time*ib.z+ph)*ib.y+.5)*movS.y;vec3 P=vec3(0.),N=P,t;vec4 q;
 hueso(floor(hb.x*255.+.5),r,q,t);P+=(gira(q,p)+t)*hw.x;N+=gira(q,n)*hw.x;if(hw.y>.004){hueso(floor(hb.y*255.+.5),r,q,t);P+=(gira(q,p)+t)*hw.y;N+=gira(q,n)*hw.y;}if(hw.z>.004){hueso(floor(hb.z*255.+.5),r,q,t);P+=(gira(q,p)+t)*hw.z;N+=gira(q,n)*hw.z;}
 P*=abs(ib.w);vec3 o=ia.xyz;float a=ia.w;if(id.w>2.){float L=id.w,s=mod(time*ib.z*1.5+ph*2.*L,2.*L),f=step(L,s);o.xz+=vec2(sin(a),cos(a))*mix(s,2.*L-s,f);a+=f*3.14159;}
 if(o.y<-90.)o.y=textureLod(ter,o.xz/${TS}+.5,0.).r-.02;float c=cos(a),s=sin(a);vW=o+vec3(P.x*c+P.z*s,P.y,-P.x*s+P.z*c);vN=vec3(N.x*c+N.z*s,N.y,-N.x*s+N.z*c);vU=uv;vC=ic;vK=id.rgb;vP=vec4(pa,g,P.y,ho);gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`;
const FS=()=>`precision highp float;${WORLD}uniform sampler2D atl;uniform float clip;varying vec3 vW,vN,vR,vK;varying vec2 vU;varying vec4 vC,vP;
void main(){if(vW.y<clip)discard;vec4 t=texture2D(atl,vU);vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 N=normalize(vN+vec3(0.,1e-4,0.));if(dot(N,V)<0.)N=-N;vec3 al=t.rgb;float ro=.58,piel=1.;
 if(vP.x<.25){if(t.a<.42)discard;piel=smoothstep(.10,.24,t.r-t.b);ro=mix(.45,.58,piel);}
 else if(vP.x<.75){float m=1.-smoothstep(.55,.92,t.a),pt=fract(vC.w);vec3 co=vC.rgb;m=max(m,step(1.,vC.w)*smoothstep(.40,.60,vP.y));
  float dib=pt<.35?0.:pt<.55?smoothstep(.45,.55,abs(fract(vR.y*17.)-.5)*2.):pt<.75?smoothstep(.52,.60,texture2D(noi,vR.xy*3.1+vR.z).a):smoothstep(.45,.55,abs(fract(vR.x*15.)-.5)*2.);co=mix(co,pt<.65?vec3(.80,.78,.73):co*.25+vec3(.02),dib);
  float lu=mix(1.,clamp(dot(t.rgb,vec3(.333))/.14,.6,1.5),1.-smoothstep(.55,.92,t.a));al=mix(t.rgb*vK,co*lu,m);piel=1.-m;ro=mix(.58,.8,m);}
 else{float g=dot(t.rgb,vec3(.333));piel=smoothstep(.10,.22,t.r-t.b)*smoothstep(1.02,1.18,t.r/max(t.g,.01));vec3 te=mix(vec3(g),t.rgb,.35)*(.35+1.6*vC.rgb);al=mix(mix(t.rgb,te,step(.3,fract(vC.w*7.3))),t.rgb,piel);ro=.8;}
 float moj=smoothstep(.55,-.1,vW.y);al*=1.-.28*moj;ro=mix(ro,.28,moj);float ao=mix(.55,1.,smoothstep(0.,.55,vP.z));
 vec3 c=lit(al,N,N,V,vW,ro,ao,.45,ign(gl_FragCoord.xy)*6.28);float w=max(dot(N,sun)*.6+.4,0.);c+=al*vec3(.9,.34,.20)*sunL*(w*w*.045)*piel*ao;gl_FragColor=vec4(applyFog(c,-V,D,vW.y),1.);}`;
// sombra que cada cual echa en la arena, alargada según el sol
const SV=`attribute vec4 ia,ib;uniform sampler2D ter;uniform vec3 sun;uniform float time;varying vec2 vQ;varying vec3 vW;varying float vH;void main(){vec3 o=ia.xyz;float a=ia.w,ph=fract(ia.x*.3713+ia.z*.7319);if(ib.y>2.){float L=ib.y,s=mod(time*ib.z*1.5+ph*2.*L,2.*L),f=step(L,s);o.xz+=vec2(sin(a),cos(a))*mix(s,2.*L-s,f);}
 vec2 d,q=position.xy;float l,w;vH=ib.x;if(ib.x>.5){d=-normalize(sun.xz);l=min(ib.x*length(sun.xz)/max(sun.y,.2),4.5);w=ib.x>1.2?.62:.85;q.y=-.10+q.y*1.12;}else{d=vec2(sin(a),cos(a));l=1.95;w=.62;q.y-=.5;}
 vec2 s=vec2(d.y,-d.x),g=o.xz+d*q.y*l+s*q.x*w;float y=textureLod(ter,g/${TS}+.5,0.).r;if(ia.y>-90.)y=ia.y;vW=vec3(g.x,y+.035,g.y);vQ=vec2(q.x,q.y);gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
SF=()=>`precision highp float;${WORLD}varying vec2 vQ;varying vec3 vW;varying float vH;float cap(vec2 p,vec2 a,vec2 b,float r){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.))-r;}void main(){vec2 q=vec2(vQ.x*2.,vQ.y);float k;if(vH>1.2){vec2 p=vec2(vQ.x*.62,vQ.y*1.72);float a=min(cap(p,vec2(.075,0.),vec2(.07,.85),.055),cap(p,vec2(-.075,0.),vec2(-.07,.85),.055));a=min(a,cap(p,vec2(0.,.95),vec2(0.,1.30),.135));a=min(a,cap(p,vec2(0.,1.50),vec2(0.,1.60),.085));a=min(a,min(cap(p,vec2(.17,1.35),vec2(.23,.85),.035),cap(p,vec2(-.17,1.35),vec2(-.23,.85),.035)));float s=.012+.05*vQ.y;k=1.-smoothstep(-s,s*1.4,a);}else if(vH>.5){float r=length(vec2(q.x,(vQ.y-.35)*1.7));k=1.-smoothstep(.45,.95,r);}else{float r=length(vec2(q.x*1.05,vQ.y*2.));k=1.-smoothstep(.55,1.,r);}
 k*=.62*smoothstep(.02,.12,sun.y)*sunVis(vW,vec3(0.,1.,0.),0.);if(k<.01||vW.y<.02)discard;gl_FragColor=vec4(vec3(.012,.013,.018)*sunL,k);}`;
export class Gente{
 // L: [x, y (−99: a ras de suelo), z, giro, qué hace]
 constructor(U,J,atl,L,Q){const s0=atob(J.b),B=new Uint8Array(s0.length);for(let i=0;i<B.length;i++)B[i]=s0.charCodeAt(i);const A=k=>{const[o,n,t]=J.x[k];return new({i2:Int16Array,u2:Uint16Array,i1:Int8Array,u1:Uint8Array,f4:Float32Array}[t])(B.buffer,o,n)};
  const u=this.u={...U,mov:{value:this.huesos(J,A)},movS:{value:new THREE.Vector2(1/this.w,1/this.h)},atl:{value:atl},clip:{value:-999}};this.g=new THREE.Group();const mat=new THREE.ShaderMaterial({uniforms:u,side:THREE.DoubleSide,vertexShader:VS,fragmentShader:FS()}),r=rng(2026),MV={};for(const m of J.a)MV[m[0]]=m;
  const CA={f:[],m:[]},VE={f:[],m:[]};for(const k in J.m){if(k[0]==='h')CA[k[1]].push(k);if(k[0]==='v')VE[k[1]].push(k)}
  const HA={pie:['quieto','quieto2','mira','charla','charla2','escucha','rie','movil','bebe','foto','saluda','agachado'],agua:['quieto','mira','charla','rie','saluda','palmas','anima','quieto2'],sent:['sentA','sentB'],tumb:['supino','prono','supino'],mira:['quieto','quieto2','mira','mira','charla','foto','movil','saluda','escucha'],charla:['charla','charla2','escucha','rie','quieto2'],pasea:['anda','pasea'],anima:['anima','palmas','saluda','foto']};
  const N=this.N=[],SO=[];let gr=null;for(const[x,y,z,a,q]of L){const ves=NOCHE||lugar==='madrid'||(q==='mira'||q==='charla'||(q==='pasea'&&y>5))&&r()<.9,s=r()<.5?'f':'m',lis=ves?VE[s]:CA[s],k=lis[(r()*lis.length)|0],h=HA[q]||HA.pie,mv=MV[s+h[(r()*h.length)|0]],lar=s==='m'?r()<.8:r()<.34,c=TELA[(r()*TELA.length)|0],to=ves?[1,1,1]:J.to[k.slice(1)],esc=(s==='m'?.95:.94)+r()*.10,an=q==='pasea',fat=an?(y>-90?6+r()*16:9+r()*24):Math.pow(r(),2.2)*(s==='m'?1.5:1.1),gi=a+(q==='pie'||q==='mira'?(r()-.5)*.9:0);
   N.push({k,x,z,y:y<-90?tAt(x,z):y,v:[x,y,z,gi, mv[1],mv[2],1/(mv[3]*(.9+r()*.25)),esc*(s==='m'?1:-1), c.r,c.g,c.b,(lar?1:0)+r()*.98, to[0]*(.9+r()*.2),to[1]*(.9+r()*.2),to[2]*(.9+r()*.2),fat],l:-1});
   SO.push([x,y,z,gi],[q==='tumb'?.3:q==='sent'?.75:1.72*esc,an?fat:0,1/mv[3],0])}
  // una malla por persona y nivel de detalle; las lejanas llevan unas pocas caras
  this.M=new Map();const niv=LITE?[1,2]:[0,1,2];for(const k of new Set(N.map(n=>n.k))){const n=N.filter(q=>q.k===k),pz=k[0]==='h'?['c'+k[1],k]:[k],G=niv.map(l=>{const cnt=pz.map(p=>J.m[p][l]),nv=cnt.reduce((a,c)=>a+c[0],0),ni=cnt.reduce((a,c)=>a+c[1],0),P=new Int16Array(nv*4),Nn=new Int8Array(nv*4),Uv=new Uint16Array(nv*2),Hb=new Uint8Array(nv*4),I=new Uint16Array(ni);let o=0,e=0;pz.forEach((p,j)=>{const K=`${p}.${l}`,[a,b]=cnt[j],w=A(K+'w'),ii=A(K+'i'),pp=A(K+'p'),nn=A(K+'n'),uu=A(K+'u');Uv.set(uu,o*2);Hb.set(A(K+'b'),o*4);for(let i=0;i<a;i++){const e=(o+i)*4;for(let q=0;q<3;q++){P[e+q]=pp[i*3+q];Nn[e+q]=nn[i*3+q]}Nn[e+3]=Math.round(w[i*3]/255*127);P[e+3]=Math.round(w[i*3+1]/255*32767);
     // en los vestidos, cabeza y pelo se reconocen por su sitio en la imagen
     Hb[e+3]=p[0]==='v'?(this.cab(p,uu[i*2]/65535,uu[i*2+1]/65535,J)?0:255):p[0]==='c'?1+Math.round(Hb[e+3]/255*200):0}for(let i=0;i<b;i++)I[e+i]=ii[i]+o;o+=a;e+=b});
    const g=new THREE.InstancedBufferGeometry(),at=(n,d,s)=>g.setAttribute(n,new THREE.BufferAttribute(d,s,true));at('p4',P,4);at('n4',Nn,4);at('uv',Uv,2);at('hb',Hb,4);g.setAttribute('position',g.attributes.p4);g.setIndex(new THREE.BufferAttribute(I,1));const S=['ia','ib','ic','id'].map(q=>{const a=new THREE.InstancedBufferAttribute(new Float32Array(n.length*4),4);a.setUsage(THREE.DynamicDrawUsage);g.setAttribute(q,a);return a});g.instanceCount=0;const m=new THREE.Mesh(g,mat);m.frustumCulled=false;m.visible=false;this.g.add(m);return{g,S,m}});this.M.set(k,{n,G})}
  this.d=LITE?[0,28,1e9]:Q.gente||[30,95,1e9];
  if(SO.length){const n=N.length,g=new THREE.InstancedBufferGeometry(),p=[],ix=[];for(let j=0;j<=4;j++)for(const x of[-.5,.5])p.push(x,j/4,0);for(let j=0;j<4;j++){const a=j*2;ix.push(a,a+1,a+3,a,a+3,a+2)}g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);const a=new Float32Array(n*4),b=new Float32Array(n*4);for(let i=0;i<n;i++){a.set(SO[i*2],i*4);b.set(SO[i*2+1],i*4)}g.setAttribute('ia',new THREE.InstancedBufferAttribute(a,4));g.setAttribute('ib',new THREE.InstancedBufferAttribute(b,4));g.instanceCount=n;const m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:SV,fragmentShader:SF()}));m.frustumCulled=false;m.renderOrder=-1;this.g.add(m);this.s=m}}
 // ¿este punto de la textura es cara o pelo? cabezas y cuerpos vestidos ocupan celdas distintas
 cab(p,u,v,J){const x=Math.floor(u*4),y=Math.floor((1-v)*8);if((1-v)*2048>=1792)return true;return!(J.ves||['0,3','2,3','0,4','2,6']).includes(x+','+y)}
 // esqueletos de cada fotograma: giro y desplazamiento de los huesos, dos texeles por hueso
 huesos(J,A){const Q=A('Q'),P=A('P'),n=J.hu,F=P.length/3,w=this.w=n*2,h=this.h=F,T=new Uint16Array(w*h*4),hf=THREE.DataUtils.toHalfFloat,X=new Float32Array(n*3),se=J.a.map(m=>m);let j=0;for(let f=0;f<F;f++){while(j+1<se.length&&se[j+1][1]<=f)j++;const H=J.h[se[j][0][0]],gi=(b,v)=>{const o=(f*n+b)*4,x=Q[o]/32767,y=Q[o+1]/32767,z=Q[o+2]/32767,q=Q[o+3]/32767,a=2*(y*v[2]-z*v[1]),c=2*(z*v[0]-x*v[2]),d=2*(x*v[1]-y*v[0]);return[v[0]+q*a+y*d-z*c,v[1]+q*c+z*a-x*d,v[2]+q*d+x*c-y*a]};
   for(let b=0;b<n;b++){const p=J.pa[b];if(p<0){X[0]=P[f*3];X[1]=P[f*3+1];X[2]=P[f*3+2]}else{const d=gi(p,[H[b][0]-H[p][0],H[b][1]-H[p][1],H[b][2]-H[p][2]]);for(let i=0;i<3;i++)X[b*3+i]=X[p*3+i]+d[i]}const t=gi(b,H[b]),o=(f*w+b*2)*4,q=(f*n+b)*4;for(let i=0;i<4;i++)T[o+i]=hf(Q[q+i]/32767);for(let i=0;i<3;i++)T[o+4+i]=hf(X[b*3+i]-t[i]);T[o+7]=hf(1)}}
  const t=new THREE.DataTexture(T,w,h,THREE.RGBAFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.generateMipmaps=false;t.needsUpdate=true;return t}
 // reparte a cada persona según lo cerca que esté; solo se reescribe lo que cambia
 update(c){const p=c.position,D=this.d,nl=LITE?2:3;for(const{n,G}of this.M.values()){let ca=false;for(const q of n){const d=Math.hypot(q.x-p.x,q.z-p.z)*(q.l>=0?1:1)*c.fov/60;let l=LITE?(d<D[1]?0:1):d<D[0]?0:d<D[1]?1:2;if(d>1100)l=9;if(l!==q.l&&(q.l<0||l===9||q.l===9||Math.abs(d-(LITE?D[1]:D[Math.min(l,q.l)]))>2)){q.l=l;ca=true}}
   if(!ca)continue;for(let l=0;l<nl;l++){const{g,S,m}=G[l];let i=0;for(const q of n){if(q.l!==l)continue;for(let j=0;j<4;j++)for(let k=0;k<4;k++)S[j].array[i*4+k]=q.v[j*4+k];i++}g.instanceCount=i;m.visible=i>0;for(const s of S)s.needsUpdate=true}}}
}

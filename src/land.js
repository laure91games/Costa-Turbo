// Tierra: relieve con materiales escaneados, acantilados fotogramétricos y vegetación capturada
import * as THREE from 'three';
import {WORLD,T,tex,LITE} from './gl.js';
import {S,W,tAt,hAt,slopeAt,trackDist,course,rng,clamp,lerp,sstep} from './world.js';
const SPLAT=`uniform highp sampler2DArray gD,gN;
vec4 ga(vec2 u,float l){return texture(gD,vec3(u,l));}vec3 gn(vec2 u,float l){return texture(gN,vec3(u,l)).rgb;}
void lay(float l,vec2 u,float D,out vec3 a,out vec3 n){vec2 v=mat2(.8,.6,-.6,.8)*u*.37+.31;float k=smoothstep(18.,70.,D)*.65+.18;a=mix(ga(u,l).rgb,ga(v,l).rgb,k);${LITE?'n=gn(D>55.?v:u,l);':'n=mix(gn(u,l),gn(v,l),k*.8);'}}
// suelo: matorral, hierba seca, tierra con piedras, arena, fondo marino
void ground(vec3 p,vec3 Ng,float D,out vec3 al,out vec3 N,out float ro){float st=1.-Ng.y;vec2 q=p.xz;float n1=texture2D(noi,q/173.).a,n2=texture2D(noi,q/41.).a,n3=texture2D(noi,q/9.7).a;
 vec3 a,n,A=vec3(0.),M=vec3(0.);float Wt=0.,w;ro=.92;
 #define ADD(l,sc,wt) w=wt;if(w>${LITE?'.05':'.004'}){lay(l,q/sc,D,a,n);w*=.35+n.b*1.3;w*=w;A+=a*w;M+=n*w;Wt+=w;}
 float up=smoothstep(1.6,3.6,p.y+n2*1.8),dr=smoothstep(.42,.60,n1*.6+n2*.4);
 ADD(2.,4.2,up*(1.-dr)*smoothstep(.55,.32,st+(n3-.5)*.2))
 ADD(3.,3.6,up*dr*smoothstep(.55,.32,st+(n3-.5)*.2))
 ADD(5.,5.1,smoothstep(.24,.44,st+(n2-.5)*.3)*smoothstep(-6.,1.,p.y)+.06*up)
 ADD(4.,5.6,(1.-up)*smoothstep(.34,.12,st)*smoothstep(-26.,-3.,p.y+n1*16.-6.+(n2-.5)*9.))
 ADD(6.,8.3,smoothstep(.6,-3.,p.y)*smoothstep(.44,.56,n1*.45+n2*.45+n3*.1+st*.5-p.y*.004))
 A/=max(Wt,.001);M/=max(Wt,.001);vec2 t=(M.xy*2.-1.)*1.15;N=normalize(vec3(Ng.x+t.x,Ng.y,Ng.z+t.y));al=A*(.72+.56*n1)*(.86+.28*n3);
 al=mix(al,al*vec3(.74,.92,.52),up*(1.-dr*.6)*.55);{vec4 z=texture2D(noi,q/23.);float m=z.a*.55+z.r*.45,mx=smoothstep(.47,.56,m+(n1-.5)*.35)*up*smoothstep(4.,9.,p.y)*smoothstep(.62,.4,st);vec2 e=vec2(.6,0.);float mxx=texture2D(noi,(q+e.xy)/23.).a-texture2D(noi,(q-e.xy)/23.).a,mzz=texture2D(noi,(q+e.yx)/23.).a-texture2D(noi,(q-e.yx)/23.).a;al=mix(al,mix(vec3(.040,.058,.020),vec3(.105,.115,.042),n3*.6+z.g*.4)*(.7+.6*z.b),mx*.86);N=normalize(N-vec3(mxx,0.,mzz)*mx*7.);ro=mix(ro,1.,mx);}}
void triR(float l,float s,vec3 p,vec3 w,float D,out vec3 al,out vec3 k){${LITE?`vec3 ax=vec3(0.),nx=vec3(.5),ay=ax,ny=nx,az=ax,nz=nx;w=max(w-.16,0.);w/=w.x+w.y+w.z;if(w.x>0.)lay(l,vec2(p.z,p.y)/s,D,ax,nx);if(w.y>0.)lay(l,p.xz/s,D,ay,ny);if(w.z>0.)lay(l,vec2(p.x,p.y)/s,D,az,nz);`:`vec3 ax,nx,ay,ny,az,nz;lay(l,vec2(p.z,p.y)/s,D,ax,nx);lay(l,p.xz/s,D,ay,ny);lay(l,vec2(p.x,p.y)/s,D,az,nz);`}al=ax*w.x+ay*w.y+az*w.z;nx=nx*2.-1.;ny=ny*2.-1.;nz=nz*2.-1.;k=vec3(0.,nx.y,nx.x)*w.x+vec3(ny.x,0.,ny.y)*w.y+vec3(nz.x,nz.y,0.)*w.z;}
void rockTri(vec3 p,vec3 Ng,float D,out vec3 al,out vec3 N){vec3 w=pow(abs(Ng),vec3(5.));w/=w.x+w.y+w.z;float n2=texture2D(noi,p.xz/61.+p.y/130.).a,f=smoothstep(.45,.55,n2+(texture2D(noi,p.xz/5.3+p.y/7.1).a-.5)*.22);vec3 k,a2,k2;if(f<.99)triR(0.,11.,p,w,D,al,k);if(f>.01){triR(1.,5.2,p,w,D,a2,k2);if(f<.99){al=mix(al,a2,f);k=mix(k,k2,f);}else{al=a2;k=k2;}}N=normalize(Ng+k*1.35);
 float st=texture2D(noi,vec2((p.x+p.z)/47.,p.y/190.)).a;al*=.80+.42*st;float m1=texture2D(noi,p.xz/97.+p.y/210.).a,m3=texture2D(noi,vec2((p.x-p.z)/23.,p.y/17.)).a;al*=.74+.52*m1;al=mix(al,al*vec3(1.16,.92,.70),smoothstep(.52,.72,m3)*.55);al=mix(al,al*vec3(.72,.76,.74),smoothstep(.55,.75,m1)*.5);}
// franja de marea: algas, sal y roca mojada
float shoreWet(vec3 p,inout vec3 al,float rockness){float n=texture2D(noi,p.xz/7.3).a,n1=texture2D(noi,p.xz/53.).a;float l=p.y-.25-n*.9-sin(time*.8+n1*22.)*.22;float wet=smoothstep(1.5,-.2,l);float alg=smoothstep(1.05,.1,l)*rockness;al*=mix(1.,.46,wet);al=mix(al,vec3(.030,.030,.017)*(.5+n*1.2),alg*.82);float salt=smoothstep(.9,1.7,l)*smoothstep(3.2,1.9,l)*rockness*smoothstep(.45,.65,n);al=mix(al,al*1.25+.03,salt*.5);return wet;}`;
// suelo de los lugares reales: arena, pavimento y asfalto según el plano (R asfalto, G pavimento, B arena)
const CAPAS=`uniform highp sampler2DArray cD,cN;uniform sampler2D orto;
void capa(float l,vec2 u,float D,out vec3 a,out vec3 n){vec2 v=mat2(.8,.6,-.6,.8)*u*.31+.31;float k=smoothstep(14.,60.,D)*.6+.14;a=mix(texture(cD,vec3(u,l)).rgb,texture(cD,vec3(v,l)).rgb,k)*4.;n=mix(texture(cN,vec3(u,l)).rgb,texture(cN,vec3(v,l)).rgb,k*.8);}
vec3 nsu(vec3 Ng,vec2 t){return normalize(vec3(Ng.x+t.x,Ng.y,Ng.z+t.y));}
// pisadas y hoyos de la arena
vec2 huella(vec2 q){vec2 e=vec2(.05,0.);float a=.62,b=1.9;vec2 g=vec2(0.);for(int i=0;i<2;i++){float s=i==0?a:b;g+=vec2(texture2D(noi,(q+e.xy)/s).a-texture2D(noi,(q-e.xy)/s).a,texture2D(noi,(q+e.yx)/s).a-texture2D(noi,(q-e.yx)/s).a)*(i==0?.8:1.6);}return -g*.5;}
float plano(vec3 p,vec3 Ng,float st,float D,inout vec3 al,inout vec3 N,inout float ro){vec3 k=texture2D(orto,p.xz/${T}+.5).rgb;vec2 q=p.xz;float n1=texture2D(noi,q/29.).a,n2=texture2D(noi,q/2.9).a-.5,n3=texture2D(noi,q/.83).a-.5,cub=0.;vec3 a,n;
 float ar=smoothstep(.34,.60,k.b+n2*.55+n3*.2)*(1.-smoothstep(.17,.30,st+n2*.1)),pv=smoothstep(.40,.58,k.g+n2*.22)*(1.-smoothstep(.07,.17,st+n2*.10)),as_=smoothstep(.42,.56,k.r)*(1.-smoothstep(.10,.2,st));
 if(ar>.004){vec3 a2,m2;capa(16.,q/3.1,D,a,n);lay(4.,q/4.7,D,a2,m2);float mj=smoothstep(1.35,.55,p.y)*.55,pis=smoothstep(.42,.6,n1+n2*.3)*(1.-mj);vec3 c=vec3(.37,.315,.245)*mix(vec3(dot(a2,vec3(.33))/.36),a,.35+.55*pis)*(.80+.36*n1);
  float gr=smoothstep(.60,.70,texture2D(noi,q/17.).a+n2*.22)*smoothstep(2.6,.9,p.y);if(gr>.01){vec3 g,m;capa(17.,q/2.3,D,g,m);c=mix(c,g*vec3(.30,.26,.205),gr);n=mix(n,m,gr);}
  float al_=smoothstep(.10,.0,abs(p.y-1.05-(n1-.5)*.7-n2*.25))*smoothstep(-.12,.12,n3+n2*.4);c=mix(c,vec3(.055,.045,.022),al_*.75);
  al=mix(al,c,ar);N=normalize(mix(N,nsu(Ng,(m2.xy*2.-1.)*(.22+.3*mj)*smoothstep(90.,25.,D)+(n.xy*2.-1.)*(.35+.6*pis)+huella(q)*(1.-mj)),ar));ro=mix(ro,.95,ar);cub=max(cub,ar);}
 if(pv>.004){capa(7.,q/3.2,D,a,n);vec3 c=mix(vec3(.40,.365,.31),vec3(.33,.30,.265),smoothstep(.4,.6,n1))*mix(vec3(1.),a,.9)*(.72+.5*n1);c*=1.-.35*smoothstep(.1,.3,n2);al=mix(al,c,pv);N=normalize(mix(N,nsu(Ng,n.xy*2.-1.),pv));ro=mix(ro,n.z,pv);cub=max(cub,pv);}
 if(as_>.004){capa(8.,q/5.3,D,a,n);vec3 c=vec3(.085,.085,.088)*a*(.75+.5*n1);float bor=smoothstep(.42,.5,k.r)*smoothstep(.74,.60,k.r);c=mix(c,vec3(.36,.34,.31),bor*.8);al=mix(al,c,as_);N=normalize(mix(N,nsu(Ng,(n.xy*2.-1.)*.7),as_));ro=mix(ro,n.z,as_);cub=max(cub,as_);}
 return cub;}`;
// recorte del reflejo: en PC, por píxel; en el teléfono lo hace la proyección de la cámara reflejada (un discard impide a la gráfica saltarse lo tapado)
const CLIP=LITE?'':'if(vW.y<clip)discard;';
// teléfono: del fondo hondo solo llega el tono a través del agua, así que basta con el color medio de cada material
const HONDO=`if(vW.y<-7.){vec2 q=vW.xz;float st=1.-Ng.y,n1=texture2D(noi,q/173.).a,n2=texture2D(noi,q/41.).a,n3=texture2D(noi,q/9.7).a,s=smoothstep(.34,.12,st)*smoothstep(-26.,-3.,vW.y+n1*16.-6.+(n2-.5)*9.)+.02,g=smoothstep(.44,.56,n1*.45+n2*.45+n3*.1+st*.5-vW.y*.004);vec3 al=(vec3(.336,.274,.196)*s+vec3(.174,.129,.073)*g)/(s+g)*(.72+.56*n1)*(.86+.28*n3);al=mix(al,vec3(.31,.24,.165)*(.62+.8*n2),smoothstep(.29,.46,st));vec3 o,E=irr(Ng)+sunL*max(sun.y,.1)*.055*(1.-.5*Ng.y);E=under(E,sunL*max(dot(Ng,sun),0.)*sun1(vW),vW,o);gl_FragColor=vec4(applyFog(al*.31831*(o+E),-V,D,vW.y),1.);return;}`;
export function buildLand(U,q,ground,orto,cap={}){
 const u={...U,...ground,...cap,clip:{value:-999},orto:{value:orto||null}},OR=!!orto;
 const mat=new THREE.ShaderMaterial({uniforms:u,vertexShader:`uniform sampler2D ter;attribute float sk;varying vec3 vW;void main(){vec4 p=modelMatrix*vec4(position,1.);p.y=textureLod(ter,p.xz/${T}+.5,0.).r-sk;vW=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
 fragmentShader:`precision highp float;precision highp sampler2DArray;${WORLD}${SPLAT}${OR?CAPAS:''}uniform float clip;varying vec3 vW;
 void main(){${CLIP}vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec4 t=texture2D(ter,vW.xz/${T}+.5);vec3 Ng=normalize(vec3(-t.y,1.,-t.z));${LITE?HONDO:''}vec3 a,N;float ro;ground(vW,Ng,D,a,N,ro);float st=1.-Ng.y;
 float rk=smoothstep(.29,.46,st+(texture2D(noi,vW.xz/13.).a-.5)*.22);${OR?`rk*=1.-plano(vW,Ng,st,D,a,N,ro);`:''}if(rk>.01){vec3 b,M;rockTri(vW,Ng,D,b,M);a=mix(a,b,rk);N=normalize(mix(N,M,rk));}
 float wet=shoreWet(vW,a,rk);float rot=ign(gl_FragCoord.xy)*6.28;vec3 c=lit(a,N,Ng,V,vW,mix(ro,.28,wet*.8),t.a,mix(.5,1.,wet),rot);gl_FragColor=vec4(applyFog(c,-V,D,vW.y),1.);}`});
 const g=new THREE.Group(),C=S/14,geo={};
 const mk=n=>{if(geo[n])return geo[n];const p=[],s=[],ix=[],m=n+3;for(let j=0;j<m;j++)for(let i=0;i<m;i++){const a=clamp(i-1,0,n),b=clamp(j-1,0,n);p.push((a/n-.5)*C,0,(b/n-.5)*C);s.push(i==0||j==0||i==m-1||j==m-1?8:0)}for(let j=0;j<m-1;j++)for(let i=0;i<m-1;i++){const a=j*m+i;ix.push(a,a+m,a+1,a+1,a+m,a+m+1)}const e=new THREE.BufferGeometry();e.setAttribute('position',new THREE.Float32BufferAttribute(p,3));e.setAttribute('sk',new THREE.Float32BufferAttribute(s,1));e.setIndex(ix);e.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,120,0),260);return geo[n]=e};
 for(let j=0;j<14;j++)for(let i=0;i<14;i++){const x=(i+.5-7)*C,z=(j+.5-7)*C;let mn=1e9,mx=-1e9,md=1e9;for(let b=-6;b<=6;b++)for(let a=-6;a<=6;a++){const X=x+a*C/12,Z=z+b*C/12,h=tAt(X,Z);mn=Math.min(mn,h);mx=Math.max(mx,h);if(!(a&1)&&!(b&1))md=Math.min(md,trackDist(X,Z))}if(mx<-24)continue;
  const n=md<90?q.land:md<260?q.land/2:q.land/4;const m=new THREE.Mesh(mk(Math.max(8,Math.round(n))),mat);m.position.set(x,0,z);const ge=m.geometry.clone();ge.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,(mn+mx)/2,0),Math.hypot(C*.72,(mx-mn)/2+8));ge.index=m.geometry.index;ge.attributes=m.geometry.attributes;m.geometry=ge;g.add(m)}
 return{group:g,mat,u}}
// ---------- rocas escaneadas ----------
const fr=new THREE.Frustum(),pm=new THREE.Matrix4(),sp=new THREE.Sphere();
export class Rocks{
 constructor(U,ground,tx,q){this.g=new THREE.Group();this.L=[];this.q=q;this.u={...U,...ground,clip:{value:-999}};this.shadow=new THREE.Group();
  const dep=new THREE.MeshBasicMaterial({colorWrite:false,side:THREE.DoubleSide});
  for(const n in W.rocks){const K=W.rocks[n],c=K.m.length/12,M=[],box=[];for(let i=0;i<c;i++){const a=K.m,o=i*12,m=new THREE.Matrix4().set(a[o],a[o+3],a[o+6],a[o+9],a[o+1],a[o+4],a[o+7],a[o+10],a[o+2],a[o+5],a[o+8],a[o+11],0,0,0,1);M.push(m);box.push([a[o+9],a[o+10],a[o+11],K.r*Math.hypot(a[o],a[o+1],a[o+2])])}
   const mat=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{...this.u,dM:{value:tx[n+'_d']},nM:{value:tx[n+'_n']}},vertexShader:`attribute float ao;varying vec2 vUv;varying vec3 vW;varying float vA;varying mat3 vR;uniform sampler2D ter;varying float vH;void main(){vUv=uv;vA=ao;vec4 p=instanceMatrix*vec4(position,1.);vW=p.xyz;vR=mat3(instanceMatrix);vH=p.y-textureLod(ter,p.xz/${T}+.5,0.).r;gl_Position=projectionMatrix*viewMatrix*p;}`,
    fragmentShader:`precision highp float;precision highp sampler2DArray;${WORLD}${SPLAT}uniform sampler2D dM,nM;uniform float clip;varying vec2 vUv;varying vec3 vW;varying float vA,vH;varying mat3 vR;
 void main(){${CLIP}vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 a=texture2D(dM,vUv).rgb;vec3 n=texture2D(nM,vUv).rgb*2.-1.;vec3 N=normalize(vR*n),Ng=normalize(cross(dFdx(vW),dFdy(vW)));if(dot(Ng,V)<0.)Ng=-Ng;if(dot(N,Ng)<-.2)N=reflect(N,Ng);N=normalize(N+Ng*.15);
 float mac=texture2D(noi,vec2((vW.x+vW.z)/83.,vW.y/41.)).a,m2=texture2D(noi,vW.xz/19.+vW.y/23.).a;a*=.78+.46*mac;a=mix(a,a*vec3(1.10,.93,.74),smoothstep(.5,.75,m2)*.5);
 // grano fino cercano
 if(D<${LITE?'18.':'70.'}){vec3 w=abs(Ng);w/=w.x+w.y+w.z;vec3 d=ga(vW.zy/2.3,1.).rgb*w.x+ga(vW.xz/2.3,1.).rgb*w.y+ga(vW.xy/2.3,1.).rgb*w.z;float k=smoothstep(${LITE?'18.,8.':'70.,18.'},D);a*=mix(1.,dot(d,vec3(.33))/.235,k*.6);}
 // tierra y matorral en repisas y en el encuentro con el terreno
 float top=smoothstep(.62,.86,N.y*.6+Ng.y*.4+(m2-.5)*.3)*smoothstep(3.5,8.,vW.y),ed=smoothstep(.9,-.1,vH-m2*.8)*smoothstep(2.,4.,vW.y);float k=clamp(max(top*.85,ed),0.,1.);if(k>${LITE?'.12':'.02'}){vec3 b,M;float ro;ground(vW,normalize(mix(Ng,vec3(0.,1.,0.),.6)),D,b,M,ro);a=mix(a,b,k);N=normalize(mix(N,M,k*.6));}
 float wet=shoreWet(vW,a,1.-k);float ao=mix(vA,1.,.12)*smoothstep(-3.5,1.5,vH+1.8+vA*1.5);float rot=ign(gl_FragCoord.xy)*6.28;vec3 c=lit(a,N,Ng,V,vW,mix(.86,.22,wet*.85),ao,mix(.55,1.1,wet),rot);gl_FragColor=vec4(applyFog(c,-V,D,vW.y),1.);}`});
   const I=[0,1,2].map(l=>{const m=new THREE.InstancedMesh(K.lod[l],mat,c);m.frustumCulled=false;m.count=0;this.g.add(m);return m});const s=new THREE.InstancedMesh(K.lod[LITE?2:1],dep,c);s.frustumCulled=false;s.count=0;this.shadow.add(s);const F=[1,2].map(l=>{const m=new THREE.InstancedMesh(K.lod[l],mat,c);m.frustumCulled=false;m.count=0;m.visible=false;this.g.add(m);return m});this.L.push({M,box,I,s,F})}}
 mirror(v){for(const k of this.L){for(const m of k.I)m.visible=!v;for(const m of k.F)m.visible=v}}
 cull(cam){pm.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);fr.setFromProjectionMatrix(pm);const c=cam.position,q=this.q.rock;for(const k of this.L){const n=[0,0,0],f=[0,0];for(let i=0;i<k.M.length;i++){const b=k.box[i];sp.center.set(b[0],b[1],b[2]);sp.radius=b[3];let ok=1;for(let f=0;f<4;f++){const p=fr.planes[f];if(f<2?p.distanceToPoint(sp.center)<-b[3]:(p.distanceToPoint(sp.center)<-b[3]&&b[1]>c.y)){ok=0;break}}if(!ok)continue;const d=Math.hypot(b[0]-c.x,b[2]-c.z)-b[3];const l=d<q*(b[3]>9?1:.45)?0:d<q*(b[3]>9?4.2:1.7)?1:2;if(b[3]<4&&d>700)continue;k.I[l].setMatrixAt(n[l]++,k.M[i]);if(d<650&&b[1]+b[3]>1.5){const e=!LITE&&d<130&&b[3]>7?0:1;k.F[e].setMatrixAt(f[e]++,k.M[i])}}k.F.forEach((m,l)=>{m.count=f[l];if(f[l]){m.instanceMatrix.clearUpdateRanges();m.instanceMatrix.addUpdateRange(0,f[l]*16);m.instanceMatrix.needsUpdate=true}});k.I.forEach((m,l)=>{m.count=n[l];if(n[l]){m.instanceMatrix.clearUpdateRanges();m.instanceMatrix.addUpdateRange(0,n[l]*16);m.instanceMatrix.needsUpdate=true}})}}
 fillShadow(x,z,r){for(const k of this.L){let n=0;for(let i=0;i<k.M.length;i++){const b=k.box[i];if(Math.abs(b[0]-x)<r+b[3]+60&&Math.abs(b[2]-z)<r+b[3]+60)k.s.setMatrixAt(n++,k.M[i])}k.s.count=n;k.s.instanceMatrix.needsUpdate=true}}
}
// ---------- vegetación: 8 vistas capturadas por especie ----------
export function buildPlants(U,q,tx,meta,verde,mapa,tinte=[1,1,1]){
 const r=rng(555),g=new THREE.Group(),near=(x,z)=>trackDist(x,z),P=[];
 const rockTop=(x,z)=>hAt(x,z)-tAt(x,z);
 const noi=(x,z,f)=>Math.sin(x*f+1.3*Math.sin(z*f*.7+2))*Math.cos(z*f*1.1+1.1*Math.sin(x*f*.6));
 const put=(n,sp,fn,far)=>{let k=0;for(let t=0;t<n*26&&k<n;t++){const x=(r()-.5)*S*.94,z=(r()-.5)*S*.94,h=tAt(x,z);if(h<3)continue;if(verde&&!verde(x,z))continue;const d=near(x,z);if(d>far||r()<Math.pow(d/far,1.6)*.85)continue;const[a,b]=slopeAt(x,z,1.5,tAt),s=Math.hypot(a,b),R=rockTop(x,z);const o=fn(x,z,h,s,R);if(!o)continue;P.push([x,h-.12-s*o*.10,z,o,sp[r()*sp.length|0],r()*6.283,r()]);k++}return k};
 const c1=put(q.trees,[0,0,1,1,2,3],(x,z,h,s,R)=>h>6&&s<1.05&&R<.8&&noi(x,z,.021)+noi(x,z,.07)*.5>-.55+r()*.6?1.25+r()*1.25:0,760);
 const c2=put(q.bushes,[4,5,6,7,8],(x,z,h,s,R)=>h>4&&s<1.7&&R<1.6&&noi(x,z,.05)>-.85+r()*.45?.6+r()*r()*1.25:0,640);
 const c3=put(q.tufts,[9,10,11,11],(x,z,h,s,R)=>h>3.2&&s<1.35&&R<1.1?.75+r()*.9:0,260);
 if(mapa)for(const p of mapa)P.push([p.x,p.y-.1,p.z,p.h/meta[p.t].H,p.t,r()*6.283,r()]);const n=P.length,geo=new THREE.InstancedBufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute([-.5,0,0,.5,0,0,.5,1,0,-.5,1,0],3));geo.setIndex([0,1,2,0,2,3]);
 const a=new Float32Array(n*4),b=new Float32Array(n*4);P.forEach((p,i)=>{a.set([p[0],p[1],p[2],p[3]*meta[p[4]].size],i*4);b.set([p[4],p[5],p[6],meta[p[4]].H/meta[p[4]].size],i*4)});geo.setAttribute('a',new THREE.InstancedBufferAttribute(a,4));geo.setAttribute('b',new THREE.InstancedBufferAttribute(b,4));geo.instanceCount=n;
 // atlas 8×8: filas 0-3 árboles con 8 vistas; 4-7 dos matas por fila con 4 vistas
 const VS=sh=>`attribute vec4 a,b;varying vec2 vU,vU2;varying float vM,vT,vY;varying vec2 vC;varying vec3 vW,vF,vS;uniform float time;${sh?'uniform vec3 sun;':''}
 vec2 cell(float s,float v){return s<4.?vec2(v,s):vec2(mod(s,2.)*4.+v,4.+floor((s-4.)*.5));}
 void main(){vec3 c=a.xyz;vec3 d=${sh?'sun':'cameraPosition-c'};d.y=0.;d=normalize(d);vec3 s=vec3(d.z,0.,-d.x);vec2 q=position.xy;float nv=b.x<4.?8.:4.;float ang=atan(d.x,d.z)+b.y;float f=fract(ang/6.2831853+1.)*nv;float v0=floor(f),v1=mod(v0+1.,nv);vM=f-v0;
 vec3 p=c+s*q.x*a.w+vec3(0.,q.y*a.w,0.);float w=q.y*q.y*a.w;p.x+=sin(time*1.4+c.x*.17+c.z*.21)*.022*w;p.z+=cos(time*1.1+c.x*.13)*.016*w;${sh?'':''}
 vec2 o=q+vec2(.5,0.);vec2 k0=cell(b.x,mod(v0,nv)),k1=cell(b.x,v1);vec2 g=mix(vec2(.004),vec2(.996),o);vU=(vec2(k0.x,7.-k0.y)+g)/8.;vU2=(vec2(k1.x,7.-k1.y)+g)/8.;vW=p;vF=d;vS=s;vT=b.z;vY=q.y;vC=vec2(b.x<4.?1.:0.,distance(cameraPosition.xz,a.xz));gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
 const u={...U,pD:{value:tx.pD},pN:{value:tx.pN},clip:{value:-999},rA:{value:0},tinte:{value:new THREE.Vector3(...tinte)}};
 const mat=new THREE.ShaderMaterial({uniforms:u,side:THREE.DoubleSide,alphaToCoverage:true,vertexShader:VS(0),fragmentShader:`precision highp float;${WORLD}uniform sampler2D pD,pN;uniform float clip,rA;uniform vec3 tinte;varying vec2 vU,vU2,vC;varying float vM,vT,vY;varying vec3 vW,vF,vS;void main(){if(vC.x>.5&&ign(gl_FragCoord.xy)>=smoothstep(rA*.86,rA,vC.y)&&rA>0.)discard;vec4 t0=texture2D(pD,vU),t1=texture2D(pD,vU2);float a0=(t0.a-.40)/max(fwidth(t0.a),1e-4)+.5,a1=(t1.a-.40)/max(fwidth(t1.a),1e-4)+.5;bool k1=ign(gl_FragCoord.xy)<smoothstep(.40,.60,vM);vec2 u=k1?vU2:vU;vec4 t=k1?t1:t0;float a=k1?a1:a0;if(t.a<.2||a<${LITE?'.5':'.1'})discard;if(clip>-900.){if(vW.y<clip||t.a<.45)discard;a=1.;}vec3 n=texture2D(pN,u).rgb*2.-1.;vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 N=normalize(vS*n.x+vec3(0.,1.,0.)*n.y+vF*n.z);vec3 al=t.rgb*t.rgb*mix(vec3(.80,.90,.70),vec3(1.25,1.10,.85),vT)*1.15*mix(vec3(1.),tinte,vC.x);float sv=sunVis(vW+vF*.4+vec3(sun.x,0.,sun.z)*1.7,vec3(0.,.6,0.),ign(gl_FragCoord.xy)*6.28);float nl=dot(N,sun);float tr=pow(max(dot(-V,sun),0.),3.);vec3 E=sunL*sv*(max(nl*.75+.25,0.)*.85+tr*.55)+irr(N)*(.45+.55*smoothstep(0.,.35,vY));vec3 c=al*.31831*E;c+=sunL*sv*.012*pow(max(dot(N,normalize(V+sun)),0.),14.);gl_FragColor=vec4(applyFog(c,-V,D,vW.y),clamp(a,0.,1.));}`});
 const m=new THREE.Mesh(geo,mat);m.frustumCulled=false;g.add(m);
 const sm=new THREE.ShaderMaterial({uniforms:{...u,sun:U.sun},side:THREE.DoubleSide,vertexShader:VS(1),fragmentShader:`uniform sampler2D pD;varying vec2 vU;void main(){if(texture2D(pD,vU).a<.5)discard;gl_FragColor=vec4(1.);}`});const s=new THREE.Mesh(geo,sm);s.frustumCulled=false;
 return{group:g,shadow:s,count:[c1,c2,c3],u,P}}
// ---------- sierra lejana ----------
export function buildFar(U,ground,F){if(LITE){const k=3,n=Math.floor((F.n-1)/k)+1,h=new Float32Array(n*n),m=F.n;for(let j=0;j<n;j++)for(let i=0;i<n;i++)h[j*n+i]=F.h[Math.min(m-1,Math.round(j*(m-1)/(n-1)))*m+Math.min(m-1,Math.round(i*(m-1)/(n-1)))];F={...F,n,h}}const n=F.n-1,p=new Float32Array((n+1)**2*3),ix=[];for(let j=0,o=0;j<=n;j++)for(let i=0;i<=n;i++,o++){p[o*3]=(i/n-.5)*F.w;p[o*3+1]=j===0?-30:F.h[o];p[o*3+2]=F.z0+j/n*F.d}
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){const a=j*(n+1)+i;ix.push(a,a+n+1,a+1,a+1,a+n+1,a+n+2)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();
 const m=new THREE.ShaderMaterial({uniforms:{...U},vertexShader:`varying vec3 vW,vN;void main(){vW=position;vN=normal;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,fragmentShader:`precision highp float;${WORLD}varying vec3 vW,vN;void main(){vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 N=normalize(vN);float n=texture2D(noi,vW.xz/900.).a,n2=texture2D(noi,vW.xz/230.).a,n3=texture2D(noi,vW.xz/67.).a;N=normalize(N+vec3(n2-.5,0.,n3-.5)*.9);float st=1.-N.y;vec3 a=mix(vec3(.050,.066,.026),vec3(.115,.115,.052),n2*.6+n3*.4);a=mix(a,vec3(.30,.26,.205),smoothstep(.20,.44,st+(n-.5)*.3));vec3 c=a*.31831*(sunL*max(dot(N,sun),0.)*.95+irr(N));gl_FragColor=vec4(applyFog(c,-V,D,vW.y*.5),1.);}`});const k=new THREE.Mesh(g,m);k.frustumCulled=false;return k}

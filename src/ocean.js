// Océano de PC: olas grandes compartidas con la física, dos espectros de detalle con desplazamiento, espuma persistente,
// refracción real de la escena, reflejo plano y simulación de estelas
import * as THREE from 'three';
import {Pass,WORLD,T,LITE} from './gl.js';
import {NW,rng,riaGL,lugar} from './world.js';
export const WGL=`uniform vec4 wA[${NW}];uniform vec4 wB[${NW}];`;
const hf=(o={})=>({type:THREE.HalfFloatType,format:THREE.RGBAFormat,depthBuffer:false,wrapS:THREE.RepeatWrapping,wrapT:THREE.RepeatWrapping,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,anisotropy:LITE?2:8,...o});
export const LA=58,LB=9.4;
export class Detail{
 constructor(size){const wv=(L,l0,l1,M,wd,sl,seed)=>{const r=rng(seed),a=[];for(let i=0;i<M;i++){const l=l0*Math.pow(l1/l0,(i+r()*.9)/M),m=L/l,th=.75+(r()+r()+r()-1.5)*wd;let nx=Math.round(Math.cos(th)*m),ny=Math.round(Math.sin(th)*m);if(!nx&&!ny)nx=1;a.push(new THREE.Vector4(nx,ny,sl*(.65+.7*r()),r()*6.283))}return a};
  const MA=96,MB=84;this.a=new THREE.WebGLRenderTarget(size,size,hf({count:2}));this.b=new THREE.WebGLRenderTarget(size,size,hf());this.f=[0,1].map(()=>new THREE.WebGLRenderTarget(size,size,hf({format:THREE.RGBAFormat})));
  this.pa=new Pass(`precision highp float;in vec2 vUv;uniform vec4 w[${MA}];uniform float t;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;void main(){vec3 d=vec3(0.);vec2 s=vec2(0.);float jx=1.,jz=1.,jq=0.;const float K0=6.2831853/${LA.toFixed(1)};for(int i=0;i<${MA};i++){vec4 a=w[i];float n=length(a.xy),k=n*K0;float th=6.2831853*dot(a.xy,vUv)+a.w-mod(t*sqrt(9.81*k),6.2831853);float S=sin(th),C=cos(th),am=a.z/k;vec2 e=a.xy/n;d+=vec3(-e.x*S,C,-e.y*S)*am*vec3(.95,1.,.95);s-=e*a.z*S;float q=C*a.z*.95;jx-=e.x*e.x*q;jz-=e.y*e.y*q;jq-=e.x*e.y*q;}float J=jx*jz-jq*jq;s=vec2(s.x*jz-s.y*jq,s.y*jx-s.x*jq)/max(J,.35);o0=vec4(d,J);o1=vec4(s,dot(s,s),1.);}`,{w:{value:wv(LA,1.15,13.5,MA,2.0,.0335,991)},t:{value:0}},{glslVersion:THREE.GLSL3,vertexShader:`out vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`});
  this.pb=new Pass(`precision highp float;varying vec2 vUv;uniform vec4 w[${MB}];uniform float t;void main(){vec2 s=vec2(0.);float c=0.;const float K0=6.2831853/${LB.toFixed(1)};for(int i=0;i<${MB};i++){vec4 a=w[i];float n=length(a.xy),k=n*K0;float th=6.2831853*dot(a.xy,vUv)+a.w-mod(t*sqrt(9.81*k*(1.+k*k*7.4e-6*1000.*.01)),6.2831853);float S=sin(th),C=cos(th);s-=a.xy/n*a.z*S*exp(C*.5-.3)*1.2;c+=a.z*C;}gl_FragColor=vec4(s,dot(s,s),c);}`,{w:{value:wv(LB,.085,1.5,MB,2.9,.0315,77)},t:{value:0}});
  this.pf=new Pass(`precision highp float;varying vec2 vUv;uniform sampler2D s,d;uniform float th,dt;void main(){float J=textureLod(d,vUv,0.).a;vec2 e=vec2(1./${size}.,0.);float p=textureLod(s,vUv,0.).r*.6+(textureLod(s,vUv+e,0.).r+textureLod(s,vUv-e,0.).r+textureLod(s,vUv+e.yx,0.).r+textureLod(s,vUv-e.yx,0.).r)*.1;float f=max(p*exp(-dt*.42)-dt*.02,smoothstep(th,th-.30,J));gl_FragColor=vec4(f,0.,0.,1.);}`,{s:{value:null},d:{value:null},th:{value:.6},dt:{value:.016}})}
 render(r,t,dt,th){this.pa.u.t.value=t;this.pa.render(r,this.a);this.pb.u.t.value=t;this.pb.render(r,this.b);const u=this.pf.u;u.s.value=this.f[0].texture;u.d.value=this.a.textures[0];u.th.value=th;u.dt.value=Math.min(dt,.05);this.pf.render(r,this.f[1]);this.f.reverse()}
}
export function noiseTextures(r){const mk=n=>new THREE.WebGLRenderTarget(n,n,{format:THREE.RGBAFormat,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,wrapS:THREE.RepeatWrapping,wrapT:THREE.RepeatWrapping,depthBuffer:false,anisotropy:LITE?2:8});
 const H=`precision highp float;varying vec2 vUv;vec2 h(vec2 p){p=fract(p*vec2(.1031,.1030)+.13);p+=dot(p,p.yx+33.33);return fract((p.xx+p.yx)*p.xy*vec2(7.1,9.3));}
 vec2 wo(vec2 p,float f,float s){p*=f;vec2 i=floor(p),g=p-i;float a=9.,b=9.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 c=vec2(x,y),o=h(mod(i+c,f)+s);float d=length(c+o-g);if(d<a){b=a;a=d;}else if(d<b)b=d;}return vec2(a,b-a);}
 float vn(vec2 p,float f,float s){p*=f;vec2 i=floor(p),g=p-i;g=g*g*(3.-2.*g);return mix(mix(h(mod(i,f)+s).x,h(mod(i+vec2(1,0),f)+s).x,g.x),mix(h(mod(i+vec2(0,1),f)+s).x,h(mod(i+1.,f)+s).x,g.x),g.y);}`;
 const n=mk(512),f=mk(LITE?512:1024);
 new Pass(H+`void main(){vec2 u=vUv;float a=0.;float s=.5;float q=4.;for(int i=0;i<6;i++){a+=s*vn(u,q,float(i)*3.+1.);s*=.52;q*=2.;}vec3 c;for(int k=0;k<3;k++){float b=0.;s=.5;q=8.;for(int i=0;i<4;i++){b+=s*vn(u,q,float(i*3+k*17)+5.);s*=.5;q*=2.;}c[k]=b;}gl_FragColor=vec4(c,clamp((a-.5)*1.45+.5,0.,1.));}`).render(r,n);
 // espuma: red de burbujas a cuatro escalas, deformada como si la estirara la corriente
 new Pass(H+`void main(){vec2 u=vUv;vec2 w=vec2(vn(u,6.,1.)+.5*vn(u,14.,3.)+.25*vn(u,30.,8.),vn(u,6.,5.)+.5*vn(u,14.,9.)+.25*vn(u,30.,2.))*.075;vec2 q=fract(u+w);float n=vn(u,5.,11.)*.45+vn(u,13.,2.)*.3+vn(u,37.,8.)*.25;
 float a=1.-smoothstep(0.,.34,wo(q,7.,0.).y),b=1.-smoothstep(0.,.36,wo(q,17.,7.).y),c=1.-smoothstep(0.,.42,wo(q,41.,3.).y),d=1.-smoothstep(0.,.5,wo(q,97.,13.).y);
 float f=clamp(a*.40+b*.32+c*.24+d*.16+(n-.5)*.85,0.,1.);float bub=1.-wo(fract(u+w*.3),120.,4.).x*.9;float m=clamp(b*.4+c*.35+d*.4,0.,1.);gl_FragColor=vec4(f,bub,m,1.);}`).render(r,f);
 r.setRenderTarget(null);return[n.texture,f.texture]}
export const NS=24;
export class Wake{
 constructor(size,Wd=128){this.n=size;this.W=Wd;this.c=new THREE.Vector2();const o=hf({generateMipmaps:false,minFilter:THREE.LinearFilter,wrapS:THREE.ClampToEdgeWrapping,wrapT:THREE.ClampToEdgeWrapping,anisotropy:1});this.a=new THREE.WebGLRenderTarget(size,size,o);this.b=new THREE.WebGLRenderTarget(size,size,o);
  this.st=Array.from({length:NS},()=>new THREE.Vector4());this.sq=Array.from({length:NS},()=>new THREE.Vector4());
  this.p=new Pass(`precision highp float;varying vec2 vUv;uniform sampler2D s,noi;uniform vec2 off,cen;uniform float W,N,k;uniform vec4 a[${NS}],b[${NS}];
  void main(){vec2 e=vec2(1./N,0.),u=vUv+off;vec2 p=cen+(vUv-.5)*W;vec4 c=texture2D(s,u);vec4 l=texture2D(s,u-e),r=texture2D(s,u+e),d=texture2D(s,u-e.yx),t=texture2D(s,u+e.yx);
   if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)c=l=r=d=t=vec4(0.);
   float h=(2.*c.r-c.g+k*(l.r+r.r+d.r+t.r-4.*c.r));h=mix(h,(l.r+r.r+d.r+t.r)*.25,.02)*.9935;
   vec2 cu=(texture2D(noi,p/11.).rg-.5)*c.a*.9/N;float fc=texture2D(s,u+cu).b;float f=mix(fc,(l.b+r.b+d.b+t.b)*.25,.055);f=max(0.,f*.9968-.0010);float g=c.a*.968;
   for(int i=0;i<${NS};i++){vec4 A=a[i],B=b[i];if(B.x<=0.)continue;vec2 pa=p-A.xy,ba=A.zw-A.xy;float k=clamp(dot(pa,ba)/max(dot(ba,ba),1e-5),0.,1.),q=length(pa-ba*k)/B.x;float x=exp(-q*q*1.6);h-=B.y*x*(1.-.35*q*q);f+=B.z*exp(-q*q*.8);g=max(g,B.w*x);}
   vec2 m=smoothstep(vec2(.5),vec2(.46),abs(vUv-.5));h*=mix(.9,1.,m.x*m.y);gl_FragColor=vec4(clamp(h,-1.2,1.2),clamp(c.r*mix(.9,1.,m.x*m.y),-1.2,1.2),min(f,1.8),g);}`,{s:{value:null},noi:{value:null},off:{value:new THREE.Vector2()},cen:{value:this.c},W:{value:Wd},N:{value:size},k:{value:Math.min(.45,(5.2/60/(Wd/size))**2)},a:{value:this.st},b:{value:this.sq}})}
 clear(r){for(const t of[this.a,this.b]){r.setRenderTarget(t);r.setClearColor(0,0);r.clear()}r.setRenderTarget(null)}
 step(r,x,z,stamps){const q=this.W/this.n,nx=Math.round(x/q)*q,nz=Math.round(z/q)*q;this.p.u.off.value.set((nx-this.c.x)/this.W,(nz-this.c.y)/this.W);this.c.set(nx,nz);
  for(let i=0;i<NS;i++){const s=stamps[i];if(s){this.st[i].set(s[0],s[1],s[2],s[3]);this.sq[i].set(s[4],s[5],s[6],s[7])}else this.sq[i].x=0}
  this.p.u.s.value=this.a.texture;this.p.render(r,this.b);[this.a,this.b]=[this.b,this.a]}
}
export class Ocean{
 constructor(q,U){const na=q.na,nr=q.nr,pos=new Float32Array((na+1)*(nr+1)*3),ix=[];for(let j=0;j<=nr;j++)for(let i=0;i<=na;i++){const o=(j*(na+1)+i)*3;pos[o]=i/na*2-1;pos[o+1]=j/nr}
  for(let j=0;j<nr;j++)for(let i=0;i<na;i++){const a=j*(na+1)+i,b=a+na+1;ix.push(a,b,a+1,a+1,b,b+1)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(ix);const v=x=>({value:x});
  this.u={...U,bed:v(null),dA:v(null),sA:v(null),dB:v(null),fA:v(null),foamT:v(null),wk:v(null),wkC:v(new THREE.Vector2()),wkW:v(128),refl:v(null),reflM:v(new THREE.Matrix4()),fan:v(new THREE.Vector3()),shM:v(new THREE.Matrix4()),shT:v(null),shOn:v(0),deep:v(new THREE.Color()),scat:v(new THREE.Color()),rough:v(1),pix:v(.001),caps:v(1),chop:v(1),scC:v(null),scD:v(null),res:v(new THREE.Vector2()),nf:v(new THREE.Vector2()),fwd:v(new THREE.Vector3()),rain:v(0)};
  const RI=riaGL(),sc=RI?'sR':'scat';this.mat=new THREE.ShaderMaterial({uniforms:this.u,side:THREE.DoubleSide,vertexShader:`precision highp float;${WGL}${RI}
uniform sampler2D bed,wk,dA;uniform vec3 fan;uniform vec2 wkC;uniform float wkW,chop;varying vec2 vP;varying vec3 vW;varying float vE;
void main(){float r=.3*pow(26000.,position.y);float a=fan.x+position.x*fan.y;vec2 p=cameraPosition.xz+vec2(sin(a),cos(a))*r-vec2(sin(fan.x),cos(fan.x))*1.4;
 vec2 tu=p/${T}+.5;float d=26.;if(max(abs(tu.x-.5),abs(tu.y-.5))<.5)d=-textureLod(bed,tu,0.).r;float E=.22+.78*smoothstep(0.,11.,d);${RI?'E*=kRia(p);':''}
 vec3 o=vec3(p.x,0.,p.y);float sp=r*fan.z;for(int i=0;i<${NW};i++){float th=dot(wA[i].xy,p)+wA[i].z;float f=1.-smoothstep(.5,1.6,sp*wB[i].z);float s=sin(th)*f;o.xz-=wB[i].xy*s*E;o.y+=wA[i].w*cos(th)*f*E;}
 float ld=log2(max(sp*512./${LA.toFixed(1)},1.));if(ld<7.){vec3 e=textureLod(dA,p/${LA.toFixed(1)},ld).rgb;o+=e*chop*E*smoothstep(7.,4.,ld);}
 vec2 w=(o.xz-wkC)/wkW+.5;vec2 m=1.-smoothstep(vec2(.45),vec2(.5),abs(w-.5));if(m.x*m.y>0.)o.y+=textureLod(wk,w,0.).r*m.x*m.y;
 o.y-=r*r/12742000.;vP=p;vE=E;vW=o;gl_Position=projectionMatrix*viewMatrix*vec4(o,1.);}`,
  fragmentShader:`precision highp float;${WGL}${WORLD}${RI}
uniform sampler2D bed,sA,dA,dB,fA,foamT,wk,refl,shT,scC,scD;uniform mat4 reflM,shM;uniform vec2 wkC,res,nf;uniform float wkW,shOn,rough,pix,caps,chop,rain;uniform vec3 deep,scat,fwd;varying vec2 vP;varying vec3 vW;varying float vE;
float unp(vec4 v){return dot(v,vec4(1./(256.*256.*256.),1./(256.*256.),1./256.,1.)*(255./256.));}
float eye(vec2 u){float z=textureLod(scD,u,0.).r*2.-1.;return 2.*nf.x*nf.y/(nf.y+nf.x-z*(nf.y-nf.x));}
vec2 rings(vec2 p,float t){vec2 s=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(k==0?3.1:4.7)+float(k)*7.7,i=floor(q),f=q-i;vec3 h=fract(sin(vec3(dot(i,vec2(127.1,311.7)),dot(i,vec2(269.5,183.3)),dot(i,vec2(419.2,371.9))))*43758.5);float c=fract(t*1.35+h.z);vec2 d=f-.25-h.xy*.5;float r=length(d),w=(r-c*.42)*34.;s+=d/max(r,.01)*sin(w)*exp(-w*w*.10)*(1.-c)*.55;}return s;}
void main(){vec3 V=cameraPosition-vW;float D=length(V);V/=D;
 float fp=D*pix/max(abs(V.y),.03)*.6;vec2 g=vec2(0.);float jx=1.,jz=1.,jq=0.,var=0.;
 for(int i=0;i<${NW};i++){float th=dot(wA[i].xy,vP)+wA[i].z,k=wB[i].z,w=exp(-k*k*fp*fp*.35),a=wA[i].w*vE;float s=sin(th),c=cos(th)*k*wB[i].w*a;g-=wA[i].xy*a*s*w;vec2 dr=wA[i].xy/k;jx-=dr.x*dr.x*c*w;jz-=dr.y*dr.y*c*w;jq-=dr.x*dr.y*c*w;var+=(1.-w*w)*a*a*k*k*.5;}
 float J=jx*jz-jq*jq;vec2 sl=vec2(g.x*jz-g.y*jq,g.y*jx-g.x*jq)/max(J,.25);
 float gu=texture2D(noi,vP/330.+time*.0016).a,gv=texture2D(noi,vP/117.-time*.003).a;float gust=.52+.98*gu*.6+.9*gv*.4;
 float kA=chop*vE*(.75+.35*gust),kB=rough*(.45+.55*vE)*gust;
 vec2 uA=vP/${LA.toFixed(1)},uB=vP/${LB.toFixed(1)},uC=mat2(.8,.6,-.6,.8)*vP/3.17+vec2(time*.017,.3);
 vec4 a1=texture2D(sA,uA),b1=texture2D(dB,uB),b2=texture2D(dB,uC);float kC=kB*.62*(1.-smoothstep(25.,90.,D));
 vec2 s2=vec2(.8*b2.x+.6*b2.y,-.6*b2.x+.8*b2.y);sl+=a1.xy*kA+b1.xy*kB+s2*kC;
 var+=max(0.,a1.z-dot(a1.xy,a1.xy))*kA*kA*.5+max(0.,b1.z-dot(b1.xy,b1.xy))*kB*kB*.5+max(0.,b2.z-dot(b2.xy,b2.xy))*kC*kC*.5+(kB*kB*.62*.62-kC*kC)*.02;
 if(rain>.01&&D<60.){sl+=rings(vP,time)*rain*.55*(1.-smoothstep(20.,60.,D));var+=rain*.006;}
 vec2 w=(vW.xz-wkC)/wkW+.5;vec2 m=1.-smoothstep(vec2(.45),vec2(.5),abs(w-.5));float mm=m.x*m.y,wf=0.,wt=0.;
 if(mm>0.){float e=1.2/512.;vec4 c=texture2D(wk,w);vec2 q=vec2(texture2D(wk,w+vec2(e,0.)).r-texture2D(wk,w-vec2(e,0.)).r,texture2D(wk,w+vec2(0.,e)).r-texture2D(wk,w-vec2(0.,e)).r)/(2.*e*wkW);sl+=clamp(q,-1.3,1.3)*mm;wf=c.b*mm;wt=c.a*mm;sl+=(b2.xy*2.+b1.yx*1.6+a1.yx*.5)*wt;}
 vec3 N=normalize(vec3(-sl.x,1.,-sl.y));float nv=dot(N,V);if(nv<.02){N=normalize(N+V*(.03-nv));nv=max(dot(N,V),.015);}
 float rot=ign(gl_FragCoord.xy)*6.28;float sh=sunVis(vW,vec3(0.,1.,0.),rot);
 if(shOn>.5){vec4 q=shM*vec4(vW,1.);vec3 p=q.xyz/q.w;vec2 e=abs(p.xy-.5);if(max(e.x,e.y)<.49&&p.z<1.){float a=0.;for(int i=0;i<${LITE?4:8};i++)a+=step(p.z-.0015,unp(texture2D(shT,p.xy+PD[${LITE?'i*2':'i'}]*.0016+N.xz*.003)));sh*=mix(.08,1.,a*${LITE?'.25':'.125'});}}
 vec2 tu=vW.xz/${T}+.5;bool inw=max(abs(tu.x-.5),abs(tu.y-.5))<.5;float bd=26.;if(inw)bd=vW.y-texture2D(bed,tu).r;
 ${RI?'float kR=clamp((kRia(vW.xz)-.45)/.55,0.,1.);vec3 sR=mix(vec3(.050,.092,.058),scat,kR),dR=mix(vec3(.012,.026,.020),deep,kR);':''}
 // refracción de lo que hay debajo
 vec2 suv=gl_FragCoord.xy/res;float ew=dot(-V,fwd)*D,e0=eye(suv);float th0=max(e0-ew,0.);vec2 of=vec2(dot(N.xz,vec2(viewMatrix[0][0],viewMatrix[2][0])),-dot(N.xz,V.xz)*.6)*min(th0,3.)*.55/max(ew,1.5);vec2 ru0=clamp(suv+of,.001,.999);float e1=eye(ru0);{float k=clamp((e1-ew)/max(min(th0,3.),.05),0.,1.);if(k<.9){ru0=clamp(suv+of*k,.001,.999);e1=eye(ru0);}if(e1<ew+.02){ru0=suv;e1=e0;}}
 float path=max(e1-ew,0.)/max(dot(-V,fwd),.2);path=clamp(path,0.,max(bd,0.)*2.6/max(V.y+.25,.3)+6.);vec3 bedc=textureLod(scC,ru0,0.).rgb;vec3 Tr=exp(-AB*path*${RI?'mix(1.9,1.05,kR)':'.72'});
 vec3 amb=irr(vec3(0.,1.,0.));vec3 Ed=sunL*max(sun.y,.05)*mix(sh,1.,.12)*.95+amb;float shal=exp(-max(bd,0.)*.10);
 vec3 body=mix(${RI?'dR':'deep'},${sc},shal*.8)*Ed*.31831;vec3 water=mix(body,bedc,Tr);
 float back=pow(max(dot(-V,normalize(sun+N*.35)),0.),3.),cr=clamp(vW.y*.45+.2+a1.w*0.,0.,1.5)*vE;water+=${sc}*sunL*sh*(back*cr*.62+.05*cr*max(0.,1.-nv))*(1.-wf*.4);water+=${sc}*Ed*.13*clamp(wt,0.,1.);
 // reflejo: plano + cielo
 float sg=sqrt(var+.0003);float F=.02+.98*pow(1.-nv,5.*exp(-2.69*sg))/(1.+22.7*pow(sg,1.5));vec3 R=reflect(-V,N);R.y=abs(R.y)+sg*.28;R=normalize(R);vec3 rf=textureLod(sky,R,clamp(1.+log2(1.+sg*24.),0.,6.)).rgb;
 {vec4 q=reflM*vec4(vW.x,0.,vW.z,1.);vec2 ru=q.xy/q.w*.5+.5;ru.x+=dot(N.xz,vec2(viewMatrix[0][0],viewMatrix[2][0]))*.11;ru.y+=-abs(sl.x*V.x+sl.y*V.z)*.11-sg*.05;vec4 rr=textureLod(refl,clamp(ru,.002,.998),clamp(log2(1.+sg*30.),0.,3.));rf=mix(rf,rr.rgb/max(rr.a,.001),smoothstep(0.,1.,rr.a)*.97);}
 vec3 col=mix(water,rf,F);
 vec3 hv=normalize(V+sun);vec2 z=-hv.xz/hv.y-sl;float s2v=var*1.1+.0007;float pd=exp(-dot(z,z)/(2.*s2v))/(6.2832*s2v);float fh=.02+.98*pow(1.-max(dot(hv,V),0.),5.);col+=sunL*sh*min(fh*pd/(4.*pow(max(hv.y,.2),4.)*max(nv,.12)),40.);
 // espuma
 float n1=texture2D(noi,vP/61.).a;float surge=sin(time*.9+n1*9.)*.5+.5;float capA=texture2D(fA,uA).r;float cap=(smoothstep(.70,.22,J+.10)*1.1+capA*smoothstep(.92,.55,J)*smoothstep(.42,.62,gu*.5+gv*.5+.10*caps))*caps*vE;
 float n2=texture2D(noi,vP/19.+vec2(time*.006,0.)).a;float shore=smoothstep(${/nerja|santander|donostia/.test(lugar)?'1.+surge*1.1':'2.1+surge*2.3'},-.2,bd)*1.08+smoothstep(${/nerja|santander|donostia/.test(lugar)?'4.2':'8.5'},.6,bd)*${/nerja|santander|donostia/.test(lugar)?'.34':'.62'}*(.35+.65*surge)*smoothstep(.36,.62,n1*.5+n2*.5);${RI?'shore*=mix(smoothstep(1.7,.2,bd)*.8,1.,kR);':''}
 wf*=.70+.70*texture2D(noi,vP/7.9+.1).a;float cov=clamp(wf*1.18+cap+shore,0.,1.5);
 if(cov>.004){vec2 fu=vP+sl*.22;vec3 f1=texture2D(foamT,fu/6.1).rgb,f2=texture2D(foamT,fu/1.83+.37).rgb;float f3=texture2D(foamT,fu/15.7+.61).r,ft=f1.r*.44+f2.r*.30+f3*.26;float far=smoothstep(60.,260.,D);float fo=mix(smoothstep(1.02-cov*.80,1.24-cov*.62,ft+.04*cov),clamp(cov*.62,0.,1.),far*.75);fo=clamp(fo,0.,1.)*min(1.,cov*2.6);
  float dx=dFdx(ft),dy=dFdy(ft);vec3 fN=normalize(N+vec3(f2.g-.5,0.,f1.b-.5)*.80);vec3 fc=vec3(.84,.875,.885)*(.36+.62*ft+.20*f2.g)*.31831*(sunL*sh*max(dot(fN,sun)*.72+.28,0.)+amb*1.05);vec3 sub=mix(water*1.35+${sc}*Ed*.05,fc,clamp(.48+.7*ft,0.,1.));col=mix(col,sub,fo*.95);}
 col=applyFog(col,-V,D,0.);gl_FragColor=vec4(col,1.);}`});
  this.mesh=new THREE.Mesh(g,this.mat);this.mesh.frustumCulled=false;this.nr=nr}
 update(cam,h){const e=cam.matrixWorld.elements,a=Math.atan2(-e[8],-e[10]);const hf=Math.atan(Math.tan(cam.fov*Math.PI/360)*Math.max(cam.aspect,1)*1.15);this.u.fan.value.set(a,Math.min(Math.PI,hf+.45),Math.log(26000)/this.nr);this.u.pix.value=2*Math.tan(cam.fov*Math.PI/360)/h;this.u.nf.value.set(cam.near,cam.far);cam.getWorldDirection(this.u.fwd.value)}
}

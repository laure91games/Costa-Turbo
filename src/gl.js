// Piezas comunes de GLSL, carga de recursos y utilidades de render
import * as THREE from 'three';
import {S} from './world.js';
import {MOVIL} from './disp.js';
export const LITE=MOVIL; // sombreados con menos muestras, para teléfonos
const quad=new THREE.PlaneGeometry(2,2),cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
export class Pass{constructor(fs,uniforms={},o={}){this.m=new THREE.ShaderMaterial({vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:fs,uniforms,depthTest:false,depthWrite:false,...o});this.u=this.m.uniforms;this.s=new THREE.Scene();const q=new THREE.Mesh(quad,this.m);q.frustumCulled=false;this.s.add(q)}
 render(r,t,f=0){r.setRenderTarget(t,f);r.render(this.s,cam)}}
// Iluminación del mundo: sol con sombras estáticas en dos escalas, irradiancia SH, niebla del cielo, agua sobre el fondo
export let WORLD=`uniform vec3 sun,sunL,sh[9];uniform samplerCube sky;uniform float fogB,time,uwOn;uniform highp sampler2DShadow smA,smB;uniform mat4 smMA,smMB;uniform sampler2D ter,caus,noi;
float gSh=1.;
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
const vec2 PD[8]=vec2[8](vec2(-.326,-.406),vec2(-.840,-.074),vec2(-.696,.457),vec2(-.203,.621),vec2(.962,-.195),vec2(.473,-.480),vec2(.519,.767),vec2(.185,-.893));
float smp(highp sampler2DShadow m,mat4 M,vec3 p,float r,float rot,out float in_){vec3 q=(M*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);in_=step(max(e.x,e.y),.495)*step(q.z,1.);if(in_<.5)return 1.;float c=cos(rot),s=sin(rot),a=0.;for(int i=0;i<${LITE?3:8};i++){vec2 o=mat2(c,s,-s,c)*PD[${LITE?'i*3':'i'}]*r;a+=textureLod(m,vec3(q.xy+o,q.z),0.);}return a*${LITE?'.33333':'.125'};}
float sunVis(vec3 p,vec3 n,float rot){float i;vec3 b=n*.22+sun*.12;float a=smp(smA,smMA,p+b,${LITE?'.0009':'.00052'},rot,i);if(i>.5)return a;return smp(smB,smMB,p+n*.8+sun*.4,.0005,rot,i);}
float sun1(vec3 p){vec3 q=(smMA*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);bool a=max(e.x,e.y)<.495&&q.z<1.;vec3 w=(smMB*vec4(p+sun*.4,1.)).xyz;float s=textureLod(smA,q-vec3(0.,0.,.0002),0.),t=textureLod(smB,w,0.);return a?s:t;}
vec3 irr(vec3 n){return max(vec3(0.),.886227*sh[0]+1.023328*(sh[1]*n.y+sh[2]*n.z+sh[3]*n.x)+.858086*(sh[4]*n.x*n.y+sh[5]*n.y*n.z+sh[7]*n.x*n.z)+sh[6]*(.743125*n.z*n.z-.247708)+.429043*sh[8]*(n.x*n.x-n.y*n.y));}
vec3 applyFog(vec3 c,vec3 v,float d,float y){float h=max(y,0.);float f=1.-exp(-d*fogB*exp(-h*.0035));vec3 k=textureLod(sky,normalize(vec3(v.x,max(v.y,.0)*.6+.035,v.z)),5.).rgb;float m=max(dot(v,sun),0.);k+=sunL*.05*pow(m,6.);return mix(c,k,f);}
const vec3 AB=vec3(.42,.075,.052);
vec3 under(vec3 E,vec3 Es,vec3 p,out vec3 Eo){float d=max(-p.y,0.);vec3 T=exp(-AB*d*1.15);float c=1.;if(d>.02){vec2 u=p.xz+sun.xz/max(sun.y,.2)*d*.4;float a=textureLod(caus,u/7.3+vec2(time*.013,time*.009),0.).r,b=textureLod(caus,u/9.1-vec2(time*.011,-time*.012)+.4,0.).r;c=mix(1.,min(a*a,b*b)*6.*2.6+.25,min(1.,d*.9)*exp(-d*.10));}Eo=Es*T*c;return E*T;}
// iluminación difusa + brillo de una superficie rugosa
vec3 lit(vec3 al,vec3 N,vec3 Ng,vec3 V,vec3 p,float rough,float ao,float spec,float rot){float nl=max(dot(N,sun),0.)*smoothstep(-.08,.10,dot(Ng,sun));float v=nl>.001?sunVis(p,Ng,rot)*gSh:0.;vec3 Es=sunL*nl*v,E=irr(N)*ao+sunL*max(sun.y,.1)*.055*ao*(1.-.5*N.y)*vec3(1.,.90,.76);if(p.y<0.){vec3 o;E=under(E,Es,p,o);Es=o;spec*=clamp(1.+p.y*4.,0.,1.);}
 vec3 c=al*.31831*(Es+E);vec3 h=normalize(V+sun);float a=rough*rough,a2=a*a,nh=max(dot(N,h),0.),nv=max(dot(N,V),.03),d=nh*nh*(a2-1.)+1.;float D=a2/(3.1416*d*d),k=a*.5;float G=.25/((nl*(1.-k)+k)*(nv*(1.-k)+k));float F=.04+.96*pow(1.-max(dot(h,V),0.),5.);c+=Es*min(D*G*F,12.)*spec;
 float Fe=(.04+max(1.-rough,.04)*pow(1.-nv,5.))*spec;vec3 R=reflect(-V,N);c+=textureLod(sky,vec3(R.x,abs(R.y),R.z),rough*7.).rgb*Fe*ao*ao;return c;}`;
// ---- noche: las farolas alumbran con un mapa de luz (viaja en la textura de las cáusticas, que a oscuras sobran) y la luna, entre nubes, no echa sombras ----
export let NOCHE=false;
export function deNoche(){if(NOCHE)return;NOCHE=true;const c=(a,b)=>{const w=WORLD.replace(a,b);if(w===WORLD)throw new Error('noche: '+a);WORLD=w};
 c(/float sunVis\(vec3 p[^\n]*/,'float sunVis(vec3 p,vec3 n,float rot){return 1.;}');c(/float sun1\(vec3 p[^\n]*/,'float sun1(vec3 p){return 1.;}');c(/if\(d>\.02\)\{vec2 u=[^\n]*?\}Eo=/,'Eo=');
 c('// iluminación difusa',`uniform vec4 foc[2];
// luz de noche en un punto: resplandor de la ciudad, faro de la moto propia y farolas
vec3 farol(vec3 p,vec3 N){vec3 e=vec3(.150,.140,.150)*(.7+.3*N.y),l=p-foc[0].xyz;float q=max(length(l),.5);l/=q;e+=vec3(1.,.97,.90)*foc[0].w*smoothstep(.84,.985,dot(l,foc[1].xyz))/(1.+q*q*.0045)*(.30+.70*max(dot(N,-l),0.))*smoothstep(.5,3.,q);vec2 u=p.xz/${S.toFixed(1)}+.5;if(max(abs(u.x-.5),abs(u.y-.5))>.499)return e*.5;vec4 t=textureLod(caus,u,0.);float h=max(p.y-max(textureLod(ter,u,0.).r,0.),0.),k=1./(1.+h*h*.012);vec2 d=t.ba*2.-1.;float f=.32+.68*clamp(N.y*.85+dot(N.xz,d)*1.25,0.,1.);t.rg*=t.rg;return e+(vec3(1.,.60,.27)*t.r+vec3(.74,.88,1.)*t.g)*8.*k*f;}
// suelo recién llovido: se oscurece y cada farola deja su reflejo alargado hacia quien mira
vec3 charco(vec3 c,vec3 al,vec3 V,vec3 p){vec3 o=cameraPosition-p;float q=textureLod(noi,p.xz/7.3,0.).a,q2=textureLod(noi,p.xz/1.7,0.).r,w=mix(.10,1.,smoothstep(.50,.70,q))*smoothstep(.52,.28,1.-min(al.r,min(al.g,al.b))/max(max(al.r,al.g),.004));if(w<.02||o.y<.1)return c;vec2 d=-o.xz/max(o.y,.8);vec3 r=vec3(0.);
 for(int i=0;i<4;i++){float s=3.2+float(i)*1.6;vec2 u=(p.xz+d*s+(q2-.5)*1.6)/${S.toFixed(1)}+.5;vec4 t=textureLod(caus,u,0.);t.rg*=t.rg*8.;r+=(vec3(1.,.60,.27)*t.r+vec3(.74,.88,1.)*t.g)*smoothstep(1.,2.4,t.r+t.g);}
 float F=.03+.97*pow(1.-max(V.y,0.),5.);vec3 k=textureLod(sky,normalize(vec3(-V.x,max(V.y,.05),-V.z)),2.).rgb;return c*(1.-.45*w)+(r*.16+k)*F*w;}
// iluminación difusa`);
 c(';if(p.y<0.){vec3 o;E=under(',';vec3 Ef=farol(p,N);E+=Ef*ao;if(p.y<0.){vec3 o;E=under(');c('*Fe*ao*ao;return c;}','*Fe*ao*ao;c+=Ef*(.02+.40*pow(1.-nv,4.))*(1.-rough)*spec;if(Ng.y>.88&&p.y>.25)c=charco(c,al,V,p);return c;}');
 WORLD+='\n#define irr(n) (irr(n)+farol(vW,n))\n'}
// ---- parche para los materiales estándar de three: misma sombra y niebla ----
let UW=null;export const setWorldUniforms=u=>{UW=u};
THREE.ShaderChunk.lights_fragment_begin=THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );','getDirectionalLightInfo( directionalLight, directLight );\n#ifdef MJW\n directLight.color*=sunVis(vWq,normalize(vNq),ign(gl_FragCoord.xy)*6.28);\n#endif');
THREE.ShaderChunk.opaque_fragment+='\n#ifdef MJW\n if(vWq.y<-.05){float d=-vWq.y;gl_FragColor.rgb*=exp(-AB*d*1.6);}\n {vec3 V=vWq-cameraPosition;float D=length(V);gl_FragColor.rgb=applyFog(gl_FragColor.rgb,V/D,D,vWq.y);}\n#endif';
export function worldMat(m){const old=m.onBeforeCompile;const nit=!!m.userData.nit,noc=NOCHE,ck='mj|'+(m.userData.key||'')+'|'+nit+old.toString();m.customProgramCacheKey=()=>ck;m.defines={...(m.defines||{}),MJW:1};m.onBeforeCompile=(s,r)=>{if(old)old.call(m,s,r);Object.assign(s.uniforms,UW);
  s.vertexShader='varying vec3 vWq,vNq;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{vec4 q=vec4(transformed,1.);vec3 nq=objectNormal;\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;nq=mat3(instanceMatrix)*nq;\n#endif\nvWq=(modelMatrix*q).xyz;vNq=mat3(modelMatrix)*nq;}');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWq,vNq;\n'+WORLD);
  if(noc)s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_end>','irradiance+=farol(vWq,inverseTransformDirection(normal,viewMatrix));\n#include <lights_fragment_end>');
  if(nit)s.fragmentShader=s.fragmentShader.replace('#include <dithering_fragment>','gl_FragColor.a=2.;')};return m} // alfa 2: lo que no se desenfoca al correr
// ---------- carga ----------
// Safari anterior al 17 no sabe decodificar sin premultiplicar la transparencia: ahí se usan imágenes normales
let BMP=false;try{const c=document.createElement('canvas');c.width=c.height=1;createImageBitmap(c,{get premultiplyAlpha(){BMP=true;return 'none'}}).then(b=>b.close(),()=>{})}catch(e){BMP=false}
// en el teléfono la copia en memoria sobra en cuanto la textura está en la gráfica
const suelta=(t,b)=>{if(LITE)t.onUpdate=()=>{const w=b.width,h=b.height;t.onUpdate=null;b.close?.();t.source.data={width:w,height:h}}};
export class Loader{constructor(base,onp){this.b=base;this.on=onp;this.t=0;this.d=0}
 async blob(n,size){const r=await fetch(this.b+n);if(!r.ok)throw new Error(n+' '+r.status);const L=+r.headers.get('content-length')||size||0;this.t+=0;const rd=r.body.getReader(),C=[];let k=0;for(;;){const{done,value}=await rd.read();if(done)break;C.push(value);k+=value.length;this.d+=value.length;this.on(this.d)}return new Blob(C)}
 async buf(n,s){return (await this.blob(n,s)).arrayBuffer()}
 async b64(n){const s=await this.json(n),b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u.buffer}
 async json(n){return JSON.parse(await (await this.blob(n)).text())}
 // teléfono: las texturas reducidas vienen en paquetes (tools/movil), salvo el cielo y el suelo de cada sitio
 async saca(n){const k=n.slice(0,-5),P=this.P||(this.P={}),q=/^(c0_d|c1_d|c0_n)$/.test(k)?'comun':/^[cm]\d/.test(k)?'ciudad':/^(sky_|suelo_|publico|foto_|gente$)/.test(k)?'':/boulder/.test(k)?'cantos':/cliff|rock|mountain/.test(k)?'rocas':'comun';if(!q)return new Blob([await this.blob('m/'+n)],{type:'image/webp'});
  const{h,b}=await(P[q]??=this.json('m/'+q+'.json').then(({h,d})=>{const s=atob(d),b=new Uint8Array(s.length);for(let i=0;i<s.length;i++)b[i]=s.charCodeAt(i);return{h,b}})),[i,l]=h[k];return new Blob([b.subarray(i,i+l)],{type:'image/webp'})}
 async img(n,w,h,s){const b=LITE?await this.saca(n):new Blob([await this.blob(n,s)],{type:'image/webp'});if(LITE)w=0;if(!BMP){const i=new Image(),u=URL.createObjectURL(b);i.src=u;await i.decode();URL.revokeObjectURL(u);return i}const o={imageOrientation:'flipY',colorSpaceConversion:'none',premultiplyAlpha:'none'};if(w){o.resizeWidth=w;o.resizeHeight=h||w;o.resizeQuality='high'}return createImageBitmap(b,o)}
}
export function tex(b,o={}){const t=new THREE.Texture(b);t.flipY=!!b.decode;suelta(t,b);t.colorSpace=o.srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.wrapS=t.wrapT=o.clamp?THREE.ClampToEdgeWrapping:THREE.RepeatWrapping;if(o.nomip){t.generateMipmaps=false;t.minFilter=THREE.LinearFilter}else t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.anisotropy=LITE?Math.min(2,o.an??2):o.an??8;t.needsUpdate=true;return t}
export function arrayTex(R,L,size,srgb){size=L[0].width;const gl=R.getContext(),t=new THREE.DataArrayTexture(null,size,size,L.length),g=gl.createTexture();t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,g);gl.texStorage3D(gl.TEXTURE_2D_ARRAY,Math.log2(size)+1|0,srgb?gl.SRGB8_ALPHA8:gl.RGBA8,size,size,L.length);
 gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,!!L[0].decode);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);L.forEach((b,i)=>gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,i,size,size,1,gl.RGBA,gl.UNSIGNED_BYTE,b));gl.generateMipmap(gl.TEXTURE_2D_ARRAY);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
 gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MAG_FILTER,gl.LINEAR);const e=gl.getExtension('EXT_texture_filter_anisotropic');if(e)gl.texParameterf(gl.TEXTURE_2D_ARRAY,e.TEXTURE_MAX_ANISOTROPY_EXT,LITE?4:8);gl.bindTexture(gl.TEXTURE_2D_ARRAY,null);R.state.reset();const p=R.properties.get(t);p.__webglTexture=g;p.__webglInit=true;return t}
export const T=S.toFixed(1);
// junta en una sola malla las piezas de un grupo que comparten material: menos órdenes de dibujo
export function funde(g){g.updateMatrixWorld(true);const inv=g.matrixWorld.clone().invert(),M=new Map();g.traverse(k=>{if(!k.isMesh||k.isInstancedMesh||k.isSkinnedMesh)return;const c=k.material.uuid+k.castShadow;if(!M.has(c))M.set(c,[]);M.get(c).push(k)});
 for(const L of M.values()){if(L.length<2)continue;let n=0,m=0;for(const k of L){const q=k.geometry;n+=q.attributes.position.count;m+=q.index?q.index.count:q.attributes.position.count}const P=new Float32Array(n*3),N=new Float32Array(n*3),U=new Float32Array(n*2),I=n>65535?new Uint32Array(m):new Uint16Array(m),v=new THREE.Vector3(),nm=new THREE.Matrix3(),mt=new THREE.Matrix4();let o=0,e=0;
  for(const k of L){const q=k.geometry,p=q.attributes.position,r=q.attributes.normal,u=q.attributes.uv;mt.multiplyMatrices(inv,k.matrixWorld);nm.getNormalMatrix(mt);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(mt).toArray(P,(o+i)*3);v.fromBufferAttribute(r,i).applyMatrix3(nm).normalize().toArray(N,(o+i)*3);if(u){U[(o+i)*2]=u.getX(i);U[(o+i)*2+1]=u.getY(i)}}const c=q.index?q.index.count:p.count;for(let i=0;i<c;i++)I[e+i]=o+(q.index?q.index.getX(i):i);o+=p.count;e+=c}
  const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.BufferAttribute(P,3));q.setAttribute('normal',new THREE.BufferAttribute(N,3));q.setAttribute('uv',new THREE.BufferAttribute(U,2));q.setIndex(new THREE.BufferAttribute(I,1));const k=new THREE.Mesh(q,L[0].material);k.castShadow=L[0].castShadow;k.receiveShadow=L[0].receiveShadow;for(const a of L){a.parent.remove(a);a.geometry.dispose()}g.add(k)}return g}

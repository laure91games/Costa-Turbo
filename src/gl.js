// Piezas comunes de GLSL, carga de recursos y utilidades de render
import * as THREE from 'three';
import {S} from './world.js';
const quad=new THREE.PlaneGeometry(2,2),cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
export class Pass{constructor(fs,uniforms={},o={}){this.m=new THREE.ShaderMaterial({vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:fs,uniforms,depthTest:false,depthWrite:false,...o});this.u=this.m.uniforms;this.s=new THREE.Scene();const q=new THREE.Mesh(quad,this.m);q.frustumCulled=false;this.s.add(q)}
 render(r,t,f=0){r.setRenderTarget(t,f);r.render(this.s,cam)}}
// Iluminación del mundo: sol con sombras estáticas en dos escalas, irradiancia SH, niebla del cielo, agua sobre el fondo
export const WORLD=`uniform vec3 sun,sunL,sh[9];uniform samplerCube sky;uniform float fogB,time,uwOn;uniform highp sampler2DShadow smA,smB;uniform mat4 smMA,smMB;uniform sampler2D ter,caus,noi;
float gSh=1.;
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
const vec2 PD[8]=vec2[8](vec2(-.326,-.406),vec2(-.840,-.074),vec2(-.696,.457),vec2(-.203,.621),vec2(.962,-.195),vec2(.473,-.480),vec2(.519,.767),vec2(.185,-.893));
float smp(highp sampler2DShadow m,mat4 M,vec3 p,float r,float rot,out float in_){vec3 q=(M*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);in_=step(max(e.x,e.y),.495)*step(q.z,1.);if(in_<.5)return 1.;float c=cos(rot),s=sin(rot),a=0.;for(int i=0;i<8;i++){vec2 o=mat2(c,s,-s,c)*PD[i]*r;a+=textureLod(m,vec3(q.xy+o,q.z),0.);}return a*.125;}
float sunVis(vec3 p,vec3 n,float rot){float i;vec3 b=n*.22+sun*.12;float a=smp(smA,smMA,p+b,.00052,rot,i);if(i>.5)return a;return smp(smB,smMB,p+n*.8+sun*.4,.0005,rot,i);}
float sun1(vec3 p){vec3 q=(smMA*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);bool a=max(e.x,e.y)<.495&&q.z<1.;vec3 w=(smMB*vec4(p+sun*.4,1.)).xyz;float s=textureLod(smA,q-vec3(0.,0.,.0002),0.),t=textureLod(smB,w,0.);return a?s:t;}
vec3 irr(vec3 n){return max(vec3(0.),.886227*sh[0]+1.023328*(sh[1]*n.y+sh[2]*n.z+sh[3]*n.x)+.858086*(sh[4]*n.x*n.y+sh[5]*n.y*n.z+sh[7]*n.x*n.z)+sh[6]*(.743125*n.z*n.z-.247708)+.429043*sh[8]*(n.x*n.x-n.y*n.y));}
vec3 applyFog(vec3 c,vec3 v,float d,float y){float h=max(y,0.);float f=1.-exp(-d*fogB*exp(-h*.0035));vec3 k=textureLod(sky,normalize(vec3(v.x,max(v.y,.0)*.6+.035,v.z)),5.).rgb;float m=max(dot(v,sun),0.);k+=sunL*.05*pow(m,6.);return mix(c,k,f);}
const vec3 AB=vec3(.42,.075,.052);
vec3 under(vec3 E,vec3 Es,vec3 p,out vec3 Eo){float d=max(-p.y,0.);vec3 T=exp(-AB*d*1.15);float c=1.;if(d>.02){vec2 u=p.xz+sun.xz/max(sun.y,.2)*d*.4;float a=textureLod(caus,u/7.3+vec2(time*.013,time*.009),0.).r,b=textureLod(caus,u/9.1-vec2(time*.011,-time*.012)+.4,0.).r;c=mix(1.,min(a*a,b*b)*6.*2.6+.25,min(1.,d*.9)*exp(-d*.10));}Eo=Es*T*c;return E*T;}
// iluminación difusa + brillo de una superficie rugosa
vec3 lit(vec3 al,vec3 N,vec3 Ng,vec3 V,vec3 p,float rough,float ao,float spec,float rot){float nl=max(dot(N,sun),0.)*smoothstep(-.08,.10,dot(Ng,sun));float v=nl>.001?sunVis(p,Ng,rot)*gSh:0.;vec3 Es=sunL*nl*v,E=irr(N)*ao+sunL*max(sun.y,.1)*.055*ao*(1.-.5*N.y)*vec3(1.,.90,.76);if(p.y<0.){vec3 o;E=under(E,Es,p,o);Es=o;}
 vec3 c=al*.31831*(Es+E);vec3 h=normalize(V+sun);float a=rough*rough,a2=a*a,nh=max(dot(N,h),0.),nv=max(dot(N,V),.03),d=nh*nh*(a2-1.)+1.;float D=a2/(3.1416*d*d),k=a*.5;float G=.25/((nl*(1.-k)+k)*(nv*(1.-k)+k));float F=.04+.96*pow(1.-max(dot(h,V),0.),5.);c+=Es*min(D*G*F,12.)*spec;
 float Fe=(.04+max(1.-rough,.04)*pow(1.-nv,5.))*spec;vec3 R=reflect(-V,N);c+=textureLod(sky,vec3(R.x,abs(R.y),R.z),rough*7.).rgb*Fe*ao*ao;return c;}`;
// ---- parche para los materiales estándar de three: misma sombra y niebla ----
let UW=null;export const setWorldUniforms=u=>{UW=u};
THREE.ShaderChunk.lights_fragment_begin=THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );','getDirectionalLightInfo( directionalLight, directLight );\n#ifdef MJW\n directLight.color*=sunVis(vWq,normalize(vNq),ign(gl_FragCoord.xy)*6.28);\n#endif');
THREE.ShaderChunk.opaque_fragment+='\n#ifdef MJW\n if(vWq.y<-.05){float d=-vWq.y;gl_FragColor.rgb*=exp(-AB*d*1.6);}\n {vec3 V=vWq-cameraPosition;float D=length(V);gl_FragColor.rgb=applyFog(gl_FragColor.rgb,V/D,D,vWq.y);}\n#endif';
export function worldMat(m){const old=m.onBeforeCompile;const ck='mj|'+(m.userData.key||'')+'|'+old.toString();m.customProgramCacheKey=()=>ck;m.defines={...(m.defines||{}),MJW:1};m.onBeforeCompile=(s,r)=>{if(old)old.call(m,s,r);Object.assign(s.uniforms,UW);
  s.vertexShader='varying vec3 vWq,vNq;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{vec4 q=vec4(transformed,1.);vec3 nq=objectNormal;\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;nq=mat3(instanceMatrix)*nq;\n#endif\nvWq=(modelMatrix*q).xyz;vNq=mat3(modelMatrix)*nq;}');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWq,vNq;\n'+WORLD)};return m}
// ---------- carga ----------
// ancho y alto de un WebP leyendo solo su cabecera, para reducirlo al descodificarlo
async function medida(b){const d=new DataView(await b.slice(0,30).arrayBuffer()),t=d.getUint8(15);if(t===88)return[1+(d.getUint32(24,true)&0xffffff),1+(d.getUint32(26,true)>>>8)];if(t===76){const v=d.getUint32(21,true);return[1+(v&16383),1+(v>>>14&16383)]}return[d.getUint16(26,true)&16383,d.getUint16(28,true)&16383]}
// max: ancho máximo de imagen; cola: cuántas se descodifican a la vez (en el móvil, una a una para no llenar la memoria)
export class Loader{constructor(base,onp,max=0,cola=0){this.b=base;this.on=onp;this.t=0;this.d=0;this.max=max;this.cola=cola;this.n=0;this.q=[]}
 async blob(n,size){const r=await fetch(this.b+n);if(!r.ok)throw new Error(n+' '+r.status);const L=+r.headers.get('content-length')||size||0;this.t+=0;const rd=r.body.getReader(),C=[];let k=0;for(;;){const{done,value}=await rd.read();if(done)break;C.push(value);k+=value.length;this.d+=value.length;this.on(this.d)}return new Blob(C)}
 async buf(n,s){return (await this.blob(n,s)).arrayBuffer()}
 async b64(n){const s=await this.json(n),b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u.buffer}
 async json(n){return JSON.parse(await (await this.blob(n)).text())}
 async img(n,w,h,s){const b=new Blob([await this.blob(n,s)],{type:'image/webp'});const o={imageOrientation:'flipY',colorSpaceConversion:'none',premultiplyAlpha:'none'};if(w){o.resizeWidth=w;o.resizeHeight=h||w;o.resizeQuality='high'}if(!this.cola)return createImageBitmap(b,o);while(this.n>=this.cola)await new Promise(r=>this.q.push(r));this.n++;try{
  if(!w&&this.max){const[W,H]=await medida(b);if(W>this.max){o.resizeWidth=this.max;o.resizeHeight=Math.round(H*this.max/W);o.resizeQuality='high'}}return await createImageBitmap(b,o)}finally{this.n--;this.q.shift()?.()}}
}
// una vez subida a la gráfica, la copia de la imagen en memoria ya no hace falta
export function tex(b,o={}){const t=new THREE.Texture(b);t.onUpdate=()=>{t.onUpdate=null;b.close?.()};t.flipY=false;t.colorSpace=o.srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.wrapS=t.wrapT=o.clamp?THREE.ClampToEdgeWrapping:THREE.RepeatWrapping;if(o.nomip){t.generateMipmaps=false;t.minFilter=THREE.LinearFilter}else t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.anisotropy=o.an??8;t.needsUpdate=true;return t}
export function arrayTex(R,L,size,srgb){const gl=R.getContext(),t=new THREE.DataArrayTexture(null,size,size,L.length),g=gl.createTexture();t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,g);gl.texStorage3D(gl.TEXTURE_2D_ARRAY,Math.log2(size)+1|0,srgb?gl.SRGB8_ALPHA8:gl.RGBA8,size,size,L.length);
 gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);L.forEach((b,i)=>gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,i,size,size,1,gl.RGBA,gl.UNSIGNED_BYTE,b));gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
 gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MAG_FILTER,gl.LINEAR);const e=gl.getExtension('EXT_texture_filter_anisotropic');if(e)gl.texParameterf(gl.TEXTURE_2D_ARRAY,e.TEXTURE_MAX_ANISOTROPY_EXT,8);gl.bindTexture(gl.TEXTURE_2D_ARRAY,null);R.state.reset();const p=R.properties.get(t);p.__webglTexture=g;p.__webglInit=true;return t}
export const T=S.toFixed(1);

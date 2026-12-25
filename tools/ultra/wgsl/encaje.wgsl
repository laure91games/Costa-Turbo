// dibujo de la espuma: celdas de burbujas a varias escalas con las paredes rotas, igualado para que «cobertura» sea exacta
@group(0) @binding(0) var o:texture_storage_2d<rgba16float,write>;@group(0) @binding(1) var<storage,read_write> hh:array<atomic<u32>,4096>;@group(0) @binding(2) var i_:texture_2d<f32>;@group(0) @binding(3) var<storage,read_write> ac:array<f32,4097>;@group(0) @binding(4) var f_:texture_storage_2d<rgba8unorm,write>;
const N=1024.;
fn ha(p:vec2f)->vec2f{var q=fract(p*vec2f(.1031,.1030)+.13);q+=dot(q,q.yx+33.33);return fract((q.xx+q.yx)*q.xy*vec2f(7.1,9.3));}
fn md(a:vec2f,b:f32)->vec2f{return a-floor(a/b)*b;}
fn vn(q:vec2f,f:f32,s:f32)->f32{let p=q*f;let i=floor(p);var g=p-i;g=g*g*g*(g*(g*6.-15.)+10.);return mix(mix(ha(md(i,f)+s).x,ha(md(i+vec2f(1.,0.),f)+s).x,g.x),mix(ha(md(i+vec2f(0.,1.),f)+s).x,ha(md(i+1.,f)+s).x,g.x),g.y);}
fn wo(q:vec2f,f:f32,s:f32)->vec2f{let p=q*f;let i=floor(p);let g=p-i;var a=9.;var b=9.;for(var y=-1.;y<2.;y+=1.){for(var x=-1.;x<2.;x+=1.){let c=vec2f(x,y);let h=ha(md(i+c,f)+s);let d=length(c+h-g);if(d<a){b=a;a=d;}else if(d<b){b=d;}}}return vec2f(a,b-a);}
@compute @workgroup_size(8,8) fn uno(@builtin(global_invocation_id) g:vec3u){let u=(vec2f(g.xy)+.5)/N;let w=(vec2f(vn(u,5.,1.)+.5*vn(u,11.,3.)+.25*vn(u,23.,8.)+.12*vn(u,47.,4.),vn(u,5.,5.)+.5*vn(u,11.,9.)+.25*vn(u,23.,2.)+.12*vn(u,47.,6.))-.94)*.11;let q=fract(u+w+1.);let q2=fract(u+w*1.6+1.);
 let n=vn(u,4.,11.)*.45+vn(u,9.,2.)*.3+vn(u,21.,8.)*.25;let a=exp(-wo(q,5.,0.).y*5.2);let b=exp(-wo(q,12.,7.).y*4.4);let c=exp(-wo(q2,29.,3.).y*3.6);let d=exp(-wo(q2,67.,13.).y*3.);let br=.35+1.1*vn(u,17.,21.);
 var f=a*.62*br+b*.52*(.45+.9*n)+c*.36+d*.20+(n-.5)*.75+(vn(u,140.,5.)-.5)*.16;f=clamp(f*.52+.10,0.,.9999);let e=wo(fract(u+w*.4+1.),150.,4.);let bu=1.-e.x*1.05;atomicAdd(&hh[u32(f*4096.)],1u);textureStore(o,vec2i(g.xy),vec4f(f,bu,d,1.));}
@compute @workgroup_size(1) fn suma(){var t=0.;for(var i=0u;i<4096u;i++){ac[i]=t;t+=f32(atomicLoad(&hh[i]));}for(var i=0u;i<4096u;i++){ac[i]/=t;}ac[4096]=1.;}
@compute @workgroup_size(8,8) fn dos(@builtin(global_invocation_id) g:vec3u){let v=textureLoad(i_,vec2i(g.xy),0);let k=v.r*4096.;let i=u32(k);textureStore(f_,vec2i(g.xy),vec4f(mix(ac[i],ac[i+1u],fract(k)),clamp(v.g,0.,1.),v.b,1.));}
// ruido general: cuatro nubes que se repiten sin costura (las mismas que usa la versión WebGL)
fn vc(q:vec2f,f:f32,s:f32)->f32{let p=q*f;let i=floor(p);var g=p-i;g=g*g*(3.-2.*g);return mix(mix(ha(md(i,f)+s).x,ha(md(i+vec2f(1.,0.),f)+s).x,g.x),mix(ha(md(i+vec2f(0.,1.),f)+s).x,ha(md(i+1.,f)+s).x,g.x),g.y);}
@compute @workgroup_size(8,8) fn ruido(@builtin(global_invocation_id) g:vec3u){let u=(vec2f(g.xy)+.5)/512.;var a=0.;var s=.5;var q=4.;for(var i=0;i<6;i++){a+=s*vc(u,q,f32(i)*3.+1.);s*=.52;q*=2.;}var c=vec3f(0.);for(var k=0;k<3;k++){var b=0.;s=.5;q=8.;for(var i=0;i<4;i++){b+=s*vc(u,q,f32(i*3+k*17)+5.);s*=.5;q*=2.;}c[k]=b;}textureStore(f_,vec2i(g.xy),vec4f(c,clamp((a-.5)*1.45+.5,0.,1.)));}

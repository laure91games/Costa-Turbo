// Estelas: ondas que se propagan (1024) y, aparte, espuma y aire bajo el agua a doble resolución (2048)
const NS=48u;
struct P{off:vec2f,cen:vec2f,W:f32,N:f32,k:f32,t:f32,a:array<vec4f,NS>,b:array<vec4f,NS>};
@group(0) @binding(0) var<uniform> p:P;@group(0) @binding(1) var s:texture_2d<f32>;@group(0) @binding(2) var noi:texture_2d<f32>;@group(0) @binding(3) var o:texture_storage_2d<rgba16float,write>;@group(0) @binding(4) var sr:sampler;@group(0) @binding(5) var sc:sampler;
fn seg(q:vec2f,A:vec4f)->f32{let pa=q-A.xy;let ba=A.zw-A.xy;let k=clamp(dot(pa,ba)/max(dot(ba,ba),1e-5),0.,1.);return length(pa-ba*k);}
fn lee(q:vec2i,n:i32)->vec4f{if(any(q<vec2i(0))||any(q>=vec2i(n))){return vec4f(0.);}return textureLoad(s,q,0);}
@compute @workgroup_size(8,8) fn ondas(@builtin(global_invocation_id) g:vec3u){let n=i32(p.N);let uv=(vec2f(g.xy)+.5)/p.N;let w=p.cen+(uv-.5)*p.W;let q=vec2i(g.xy)+vec2i(round(p.off*p.N));let c=lee(q,n);let l=lee(q+vec2i(-1,0),n);let r=lee(q+vec2i(1,0),n);let d=lee(q+vec2i(0,-1),n);let t=lee(q+vec2i(0,1),n);let S=l.r+r.r+d.r+t.r;
 var h=2.*c.r-c.g+p.k*(S-4.*c.r);h=mix(h,S*.25,.02)*.9935;for(var i=0u;i<NS;i++){let B=p.b[i];if(B.x<=0.){break;}let e=seg(w,p.a[i])/B.x;h-=B.y*exp(-e*e*1.6)*(1.-.35*e*e);}
 let m=smoothstep(vec2f(.5),vec2f(.46),abs(uv-.5));let z=mix(.9,1.,m.x*m.y);textureStore(o,vec2i(g.xy),vec4f(clamp(h*z,-1.2,1.2),clamp(c.r*z,-1.2,1.2),0.,1.));}
// r: espuma en superficie · g: remolino · b: burbujas hundidas, que tardan más en subir · a: edad
@compute @workgroup_size(8,8) fn espu(@builtin(global_invocation_id) g:vec3u){let uv=(vec2f(g.xy)+.5)/p.N;let w=p.cen+(uv-.5)*p.W;let u=uv+p.off;let fuera=any(u<vec2f(0.))||any(u>vec2f(1.));let e=1./p.N;var c=textureSampleLevel(s,sc,u,0.);
 let n1=textureSampleLevel(noi,sr,w/7.+vec2f(p.t*.011,0.),0.);let n2=textureSampleLevel(noi,sr,w/2.3-vec2f(0.,p.t*.03),0.);let giro=vec2f(n1.g-.5,n1.r-.5)*1.2+vec2f(n2.b-.5,n2.r-.5)*.8;let a=textureSampleLevel(s,sc,u-giro*(c.g*1.7+.10)*e,0.);let v=(textureSampleLevel(s,sc,u+vec2f(e,0.),0.)+textureSampleLevel(s,sc,u-vec2f(e,0.),0.)+textureSampleLevel(s,sc,u+vec2f(0.,e),0.)+textureSampleLevel(s,sc,u-vec2f(0.,e),0.))*.25;
 var f=mix(a.r,v.r,.018+.10*c.g);var T=mix(a.g,v.g,.10)*.958;var b=mix(a.b,v.b,.07)*.9945;if(fuera){f=0.;T=0.;b=0.;}
 // la espuma gruesa se deshace enseguida; los hilos sueltos aguantan bastante más
 f=max(0.,f-f*.0034-f*f*.0075-.0004-.0009*n2.a);
 for(var i=0u;i<NS;i++){let B=p.b[i];if(B.x<=0.){break;}let d=seg(w,p.a[i]);let q=d/(B.x*.74);let z=d/B.x;let br=.62+.62*n2.a+.30*(n1.a-.5);let tg=1.-exp(-B.z*4.3);f=max(f,min(1.,tg*br)*exp(-q*q*q*q*.8));T=max(T,B.w*exp(-q*q*1.2));b=max(b,tg*exp(-z*z*.75));}
 textureStore(o,vec2i(g.xy),vec4f(min(f,1.2),T,min(b,1.2),1.));}

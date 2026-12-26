// Marcas de las motos sobre la estela: cada una es una pieza suelta, así que caben todas las que hagan falta
struct P{off:vec2f,cen:vec2f,W:f32,N:f32,k:f32,t:f32,dk:f32,x:f32,y:f32,z:f32};
@group(0) @binding(0) var<uniform> p:P;@group(0) @binding(1) var<storage,read> s:array<vec4f>;@group(0) @binding(2) var noi:texture_2d<f32>;@group(0) @binding(4) var sr:sampler;
struct V{@builtin(position) q:vec4f,@location(0) w:vec2f,@location(1) @interpolate(flat) A:vec4f,@location(2) @interpolate(flat) B:vec4f};
@vertex fn vs(@builtin(vertex_index) v:u32,@builtin(instance_index) i:u32)->V{let A=s[i*2u];let B=s[i*2u+1u];var k=array<vec2f,6>(vec2f(-1.,-1.),vec2f(1.,-1.),vec2f(1.,1.),vec2f(-1.,-1.),vec2f(1.,1.),vec2f(-1.,1.));let q=k[v];let e=A.zw-A.xy;let l=length(e);let d=select(vec2f(1.,0.),e/max(l,1e-5),l>1e-4);let w=(A.xy+A.zw)*.5+d*q.x*(l*.5+B.x*2.1)+vec2f(-d.y,d.x)*q.y*B.x*2.1;let u=(w-p.cen)/p.W;return V(vec4f(u.x*2.,-u.y*2.,0.,1.),w,A,B);}
fn seg(w:vec2f,A:vec4f)->f32{let a=w-A.xy;let b=A.zw-A.xy;return length(a-b*clamp(dot(a,b)/max(dot(b,b),1e-5),0.,1.));}
@fragment fn onda(v:V)->@location(0) vec4f{let q=seg(v.w,v.A)/v.B.x;return vec4f(-v.B.y*exp(-q*q*1.6)*(1.-.35*q*q),0.,0.,0.);}
@fragment fn espu(v:V)->@location(0) vec4f{let q=seg(v.w,v.A)/v.B.x;let n=textureSampleLevel(noi,sr,v.w/2.3-vec2f(0.,p.t*.03),0.).a;let m=textureSampleLevel(noi,sr,v.w/.61,0.).a;return vec4f(min(1.,1.15*v.B.z*(.40+.75*n+.45*m))*exp(-q*q*q*q*.8),v.B.w*exp(-q*q*1.2),(1.-exp(-v.B.z*2.6))*exp(-q*q*.75),0.);}

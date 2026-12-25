// espuma de las crestas, que tarda en deshacerse
struct P{L:vec4f,t:f32,chop:f32,dt:f32,th:f32};
@group(0) @binding(0) var<uniform> p:P;@group(0) @binding(1) var d:texture_2d_array<f32>;@group(0) @binding(2) var a:texture_2d<f32>;@group(0) @binding(3) var o:texture_storage_2d<rgba16float,write>;
@compute @workgroup_size(8,8) fn cs(@builtin(global_invocation_id) g:vec3u){let q=vec2i(g.xy);let n=vec2i(256);let J=textureLoad(d,q,0,0).w;let e=vec2i(1,0);let v=textureLoad(a,q,0).r*.62+(textureLoad(a,(q+e)%n,0).r+textureLoad(a,(q-e+n)%n,0).r+textureLoad(a,(q+e.yx)%n,0).r+textureLoad(a,(q-e.yx+n)%n,0).r)*.095;
 let f=max(v*exp(-p.dt*.55)-p.dt*.02,smoothstep(p.th,p.th-.28,J));textureStore(o,q,vec4f(f,0.,0.,1.));}

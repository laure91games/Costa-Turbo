// Mar de detalle: espectro completo de oleaje pasado a relieve por transformada de Fourier en la gráfica
const N=256u;const LG=8u;const PI=3.14159265;
struct P{L:vec4f,t:f32,chop:f32,dt:f32,th:f32};
@group(0) @binding(0) var<uniform> p:P;
@group(0) @binding(1) var<storage,read> h0:array<vec4f>;
@group(0) @binding(2) var<storage,read_write> F:array<vec4f>;
@group(0) @binding(3) var oD:texture_storage_2d_array<rgba16float,write>;
@group(0) @binding(4) var oS:texture_storage_2d_array<rgba16float,write>;
fn mu(a:vec2f,b:vec2f)->vec2f{return vec2f(a.x*b.x-a.y*b.y,a.x*b.y+a.y*b.x);}
fn iz(a:vec2f)->vec2f{return vec2f(-a.y,a.x);}
@compute @workgroup_size(8,8) fn tiempo(@builtin(global_invocation_id) g:vec3u){let o=g.z*N*N+g.y*N+g.x;let q=h0[o];let n=vec2i(i32(g.x),i32(g.y));let m=select(n,n-i32(N),n>=vec2i(i32(N/2u)));let k=vec2f(m)*2.*PI/p.L[g.z];let K=length(k);let O=2u*o;if(K<1e-5){F[O]=vec4f(0.);F[O+1u]=vec4f(0.);return;}
 let w=sqrt(9.81*K*(1.+K*K*7.4e-5));let a=w*p.t;let e=vec2f(cos(a),-sin(a));let h=mu(q.xy,e)+mu(q.zw,vec2f(e.x,-e.y));let ih=iz(h);let u=k/K;
 let dx=ih*u.x;let dz=ih*u.y;let sx=ih*k.x;let sz=ih*k.y;let xx=-h*k.x*u.x;let zz=-h*k.y*u.y;let xz=-h*k.x*u.y;
 F[O]=vec4f(dx+iz(dz),h+iz(xz));F[O+1u]=vec4f(sx+iz(sz),xx+iz(zz));}
var<workgroup> A:array<vec4f,N>;var<workgroup> B:array<vec4f,N>;
fn m2(a:vec4f,t:vec2f)->vec4f{return vec4f(mu(a.xy,t),mu(a.zw,t));}
@compute @workgroup_size(128) fn filas(@builtin(workgroup_id) w:vec3u,@builtin(local_invocation_index) l:u32){let b=w.y*N*N+w.x*N;for(var j=0u;j<2u;j++){let i=l+j*128u;let r=reverseBits(i)>>(32u-LG);let O=2u*(b+r);A[i]=F[O];B[i]=F[O+1u];}workgroupBarrier();
 for(var s=0u;s<LG;s++){let h=1u<<s;let e=l%h;let i0=(l/h)*2u*h+e;let i1=i0+h;let an=PI*f32(e)/f32(h);let t=vec2f(cos(an),sin(an));let ua=A[i0];let va=m2(A[i1],t);let ub=B[i0];let vb=m2(B[i1],t);A[i0]=ua+va;A[i1]=ua-va;B[i0]=ub+vb;B[i1]=ub-vb;workgroupBarrier();}
 for(var j=0u;j<2u;j++){let i=l+j*128u;let O=2u*(b+i);F[O]=A[i];F[O+1u]=B[i];}}
@compute @workgroup_size(128) fn columnas(@builtin(workgroup_id) w:vec3u,@builtin(local_invocation_index) l:u32){let b=w.y*N*N+w.x;for(var j=0u;j<2u;j++){let i=l+j*128u;let r=reverseBits(i)>>(32u-LG);let O=2u*(b+r*N);A[i]=F[O];B[i]=F[O+1u];}workgroupBarrier();
 for(var s=0u;s<LG;s++){let h=1u<<s;let e=l%h;let i0=(l/h)*2u*h+e;let i1=i0+h;let an=PI*f32(e)/f32(h);let t=vec2f(cos(an),sin(an));let ua=A[i0];let va=m2(A[i1],t);let ub=B[i0];let vb=m2(B[i1],t);A[i0]=ua+va;A[i1]=ua-va;B[i0]=ub+vb;B[i1]=ub-vb;workgroupBarrier();}
 let c=p.chop;for(var j=0u;j<2u;j++){let i=l+j*128u;let a=A[i];let d=B[i];let jx=1.+c*d.z;let jz=1.+c*d.w;let jq=c*a.w;let J=jx*jz-jq*jq;let s=vec2f(d.x*jz-d.y*jq,d.y*jx-d.x*jq)/max(J,.35);let q=vec2i(i32(w.x),i32(i));textureStore(oD,q,i32(w.y),vec4f(a.x*c,a.z,a.y*c,J));textureStore(oS,q,i32(w.y),vec4f(s,dot(s,s),1.));}}

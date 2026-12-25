// Sombras de contacto y luz rebotada: por cada punto se mira qué tapa el cielo alrededor y de qué color es lo que tapa
struct P{iP:vec4f,V0:vec4f,V1:vec4f,V2:vec4f,res:vec2f,n:f32,t:f32,k:vec4f};
@group(0) @binding(0) var<uniform> p:P;@group(0) @binding(1) var zt:texture_depth_2d;@group(0) @binding(2) var nt:texture_2d<f32>;@group(0) @binding(3) var ct:texture_2d<f32>;@group(0) @binding(4) var o:texture_storage_2d<rgba16float,write>;@group(0) @binding(5) var sc:sampler;
fn dec(q:vec2f)->vec3f{var n=vec3f(q.x,1.-abs(q.x)-abs(q.y),q.y);if(n.y<0.){let a=(1.-abs(n.zx))*select(vec2f(-1.),vec2f(1.),n.xz>=vec2f(0.));n=vec3f(a.x,n.y,a.y);}return normalize(n);}
fn vista(n:vec3f)->vec3f{return vec3f(dot(p.V0.xyz,n),dot(p.V1.xyz,n),dot(p.V2.xyz,n));}
fn pos(uv:vec2f,z:f32)->vec3f{let d=p.n/max(z,1e-7);return vec3f((uv.x*2.-1.+p.iP.z)*p.iP.x*d,(1.-uv.y*2.+p.iP.w)*p.iP.y*d,-d);}
fn ign(q:vec2f)->f32{return fract(52.9829189*fract(dot(q,vec2f(.06711056,.00583715))));}
fn acosr(x:f32)->f32{let a=abs(x);let r=(-.156583*a+1.570796)*sqrt(max(1.-a,0.));return select(3.141593-r,r,x>=0.);}
@compute @workgroup_size(8,8) fn cs(@builtin(global_invocation_id) g:vec3u){let q=vec2i(g.xy);let full=vec2i(p.res);let px=min(q*2+vec2i(i32(p.t)&1,(i32(p.t)>>1u)&1),full-1);let z=textureLoad(zt,px,0);if(z<=1e-6){textureStore(o,q,vec4f(0.,0.,0.,1.));return;}
 let uv=(vec2f(px)+.5)/p.res;let P0=pos(uv,z);let D=-P0.z;if(D>p.k.w){textureStore(o,q,vec4f(0.,0.,0.,1.));return;}let N=vista(dec(textureLoad(nt,px,0).xy));let V=normalize(-P0);let R=clamp(D*p.k.x,p.k.y,p.k.z);let th=max(.25,R*.35);
 let rs=R/(D*p.iP.x)*.5;let ra=min(rs,.24);let f=p.t%64.;let r1=ign(vec2f(q)+5.588238*f);let r2=fract(ign(vec2f(q.yx)+11.3)+f*.61803399);var L=vec3f(0.);var occ=0.;const S=3;const K=8;let as_=p.res.x/p.res.y;
 for(var s=0;s<S;s++){let ph=(f32(s)+r1)*3.14159265/f32(S);let om=vec2f(cos(ph),sin(ph));let dv=vec3f(om.x,om.y,0.);let od=dv-dot(dv,V)*V;let ax=cross(dv,V);let pn=N-ax*(dot(N,ax)/max(dot(ax,ax),1e-6));let pl=length(pn);let cs=clamp(dot(pn,V)/max(pl,1e-5),-1.,1.);let na=sign(dot(od,pn))*acosr(cs);var bits=0u;
  for(var h=0;h<2;h++){let sg=select(-1.,1.,h==0);for(var k=0;k<K;k++){let tt=(f32(k)+r2)/f32(K);let ofs=om*vec2f(1.,-as_)*sg*ra*(tt*tt+.004);let u=uv+ofs;if(any(u<vec2f(0.))||any(u>vec2f(1.))){break;}let sp=vec2i(u*p.res);let zz=textureLoad(zt,sp,0);if(zz<=1e-6){continue;}let Q=pos((vec2f(sp)+.5)/p.res,zz);let de=Q-P0;let dl=length(de);if(dl<1e-4){continue;}let fd=de/dl;let bk=normalize(de-V*th);
    var hz=vec2f(acosr(dot(fd,V)),acosr(dot(bk,V)));hz=clamp((sg*hz-na+1.570796)/3.141593,vec2f(0.),vec2f(1.));if(sg<0.){hz=hz.yx;}let mn=min(hz.x,hz.y);let mx=max(hz.x,hz.y);let a=u32(mn*32.);let c=u32(ceil((mx-mn)*32.));var m=0u;if(c>0u&&a<32u){m=(0xFFFFFFFFu>>(32u-min(c,32u)))<<a;}let nu=m&~bits;bits|=m;
    if(nu!=0u){let w=f32(countOneBits(nu))/32.;let nS=vista(dec(textureLoad(nt,sp,0).xy));let c0=min(textureLoad(ct,sp,0).rgb,vec3f(12.));L+=c0*w*clamp(dot(N,fd),0.,1.)*clamp(dot(nS,-fd)+.12,0.,1.);}}}
  occ+=f32(countOneBits(bits))/32.;}
 let ao=1.-occ/f32(S);let fa=smoothstep(p.k.w,p.k.w*.6,D);textureStore(o,q,vec4f(L*(3.14159/f32(S))*fa,mix(1.,ao,fa)));}

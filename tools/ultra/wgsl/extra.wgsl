struct P{iVP:mat4x4f,pVP:mat4x4f,s:vec4f,r:vec4f};
@group(0) @binding(0) var<uniform> p:P;@group(0) @binding(1) var c:texture_2d<f32>;@group(0) @binding(2) var zt:texture_depth_2d;@group(0) @binding(3) var sc:sampler;@group(0) @binding(4) var nt:texture_2d<f32>;
fn dep(u:vec2f)->f32{let n=vec2f(textureDimensions(zt));return textureLoad(zt,vec2i(clamp(u*n,vec2f(0.),n-1.)),0);}
// rayos de sol: máscara del cielo junto al sol y barrido hacia él
@fragment fn mascara(v:Vo)->@location(0) vec4f{let z=dep(v.uv);let q=(p.s.xy-v.uv)*vec2f(p.s.w,1.);let r=length(q);let k=min(textureSampleLevel(c,sc,v.uv,0.).rgb,vec3f(14.));return vec4f(select(vec3f(0.),k*exp(-r*r*7.),z<=1e-7),1.);}
@fragment fn barrido(v:Vo)->@location(0) vec4f{let dl=p.s.xy-v.uv;var a=vec3f(0.);var w=0.;let j=fract(52.98*fract(dot(v.p.xy,vec2f(.0671,.00584))));for(var i=0;i<28;i++){let t=(f32(i)+j)/28.;let k=1.-t*.75;a+=textureSampleLevel(c,sc,v.uv+dl*t*.92,0.).rgb*k;w+=k;}return vec4f(a/w,1.);}
fn velo(u:vec2f)->vec2f{let n=vec2f(textureDimensions(nt));let q=vec2i(clamp(u*n,vec2f(0.),n-1.));let a=textureLoad(nt,q,0).zw;if(a.x<8.){return a;}if(a.y<7.){return vec2f(0.);}let z=textureLoad(zt,q,0);let r=p.pVP*(p.iVP*vec4f(u.x*2.-1.,1.-u.y*2.,z,1.));return u-vec2f(r.x/r.w*.5+.5,.5-r.y/r.w*.5);}
// desenfoque de movimiento con la velocidad real de cada punto: la moto, que va con la cámara, queda nítida
@fragment fn movi(v:Vo)->@location(0) vec4f{let o=textureSampleLevel(c,sc,v.uv,0.).rgb;var ve=velo(v.uv)*p.r.x;let l0=length(ve);ve*=min(1.,.030/max(l0,1e-6));let l=length(ve);if(l<.0008){return vec4f(o,1.);}var s=min(o,vec3f(30.));var n=1.;let j=fract(52.9829189*fract(dot(v.p.xy,vec2f(.06711056,.00583715))))-.5;let z0=dep(v.uv);
 for(var i=0;i<11;i++){let t=(f32(i)+j)/10.-.5;let u=clamp(v.uv+ve*t,vec2f(.001),vec2f(.999));let w2=length(velo(u)*p.r.x);let z=dep(u);let g=clamp(w2/max(l,1e-6)*1.4-.15,0.,1.)*select(1.,.25,z>z0*1.6&&w2<l*.5);s+=min(textureSampleLevel(c,sc,u,0.).rgb,vec3f(30.))*g;n+=g;}return vec4f(s/n,1.);}
@fragment fn copia(v:Vo)->@location(0) vec4f{return textureSampleLevel(c,sc,v.uv,0.);}

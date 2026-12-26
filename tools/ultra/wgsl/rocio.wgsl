// Gotas: nacen de láminas de agua entre dos bocas (rocion.js), agrupadas en hilos, y vuelan en la gráfica
struct P{dt:f32,n:u32,ini:u32,nac:u32,mul:u32,cap:u32,t:f32,cor:u32,viento:vec4f,wC:vec4f};
struct G{a:vec4f,b:vec4f,c:vec4f}; // posición y tamaño · velocidad y vida total · vida, opacidad, altura del agua, azar
struct E{a:vec4f,va:vec4f,b:vec4f,vb:vec4f,m:vec4f,x:vec4f}; // boca y tamaño · velocidad y vida · otra boca y opacidad · velocidad y suelo · moto y desorden · semilla, hilos, huecos, dt
@group(0) @binding(0) var<uniform> p:P;@group(0) @binding(1) var<storage,read_write> g:array<G>;@group(0) @binding(2) var<storage,read> s:array<E>;
fn h3(n:u32)->vec3f{var v=vec3u(n,n*1597334677u,n*3812015801u)*1664525u+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>vec3u(16u);v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return vec3f(v)*2.3283064e-10;}
fn hz(p:vec2f)->f32{var q=fract(p*vec2f(.1031,.1030));q+=dot(q,q.yx+33.33);return fract((q.x+q.y)*q.x*7.1);}
fn ru(x:vec2f)->f32{let i=floor(x);var f=x-i;f=f*f*(3.-2.*f);return mix(mix(hz(i),hz(i+vec2f(1.,0.)),f.x),mix(hz(i+vec2f(0.,1.)),hz(i+1.),f.x),f.y);}
@compute @workgroup_size(64) fn nacer(@builtin(global_invocation_id) i:vec3u){if(i.x>=p.nac*p.mul){return;}let e=s[i.x/p.mul];let r=h3(i.x+p.cor*7919u);let q=h3(i.x*3u+p.cor*104729u+5u);let k=h3(i.x*7u+p.cor*15731u+11u);var o:G;
 let u=r.x;let ta=r.y*e.x.w;let T=(p.t-ta)*13.;let U=vec2f(u*e.x.y+e.x.x*13.,T+e.x.x*7.);let g1=1.-abs(2.*ru(U)-1.);let g2=1.-abs(2.*ru(U*vec2f(2.7,1.9)+7.)-1.);let hi=g1*g1*(.35+.9*g2*g2*g2);
 let vm=length(e.m.xz);let dir=select(vec2f(0.,1.),e.m.xz/max(vm,1e-4),vm>.01);let v0=mix(e.va.xyz,e.vb.xyz,u);let f=dot(v0.xz,dir);let mu=.56+.92*ru(vec2f(u*e.x.y*.5+40.,T*.6+e.x.x));let j=(k-.5)*e.m.w;let tm=e.a.w*(.20+.55*r.z*r.z+.35*q.x+3.4*pow(q.y,16.));
 var v=vec3f(dir.x*f,0.,dir.y*f)*(.92+.16*q.z)+(v0-vec3f(dir.x*f,0.,dir.y*f))*mu+j*(.35+1.1*smoothstep(.006,.001,tm));let po=mix(e.a.xyz,e.b.xyz,u)+(v-e.m.xyz)*ta;let L=e.va.w*(.55+.80*q.z);
 o.a=vec4f(po,tm);o.b=vec4f(v,L);o.c=vec4f(select(L,0.,q.x*.999>1.-e.x.z+e.x.z*(hi*1.5+.05)),e.b.w,e.vb.w,k.x);g[(p.ini+i.x)%p.cap]=o;}
@compute @workgroup_size(64) fn volar(@builtin(global_invocation_id) i:vec3u){if(i.x>=p.cap){return;}var o=g[i.x];if(o.c.x<=0.){return;}o.c.x-=p.dt;let dr=exp(-p.dt*(.50+.0040/o.a.w));var v=o.b.xyz;v=vec3f(p.viento.x+(v.x-p.viento.x)*dr,v.y*dr-9.6*p.dt,p.viento.z+(v.z-p.viento.z)*dr);o.a=vec4f(o.a.xyz+v*p.dt,o.a.w);o.b=vec4f(v,o.b.w);if(o.a.y<o.c.z-.10){o.c.x=0.;}g[i.x]=o;}

// triángulo que cubre la pantalla
struct Vo{@builtin(position) p:vec4f,@location(0) uv:vec2f};
@vertex fn vs(@builtin(vertex_index) i:u32)->Vo{var o:Vo;let q=vec2f(f32((i<<1u)&2u),f32(i&2u));o.uv=vec2f(q.x,1.-q.y);o.p=vec4f(q*2.-1.,0.,1.);return o;}

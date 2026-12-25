// reducción de una pila de texturas (olas), cuatro valores en uno
@group(0) @binding(0) var a:texture_2d_array<f32>;@group(0) @binding(1) var o:texture_storage_2d_array<rgba16float,write>;
@compute @workgroup_size(8,8) fn cs(@builtin(global_invocation_id) g:vec3u){let q=vec2i(g.xy)*2;let l=i32(g.z);textureStore(o,vec2i(g.xy),l,.25*(textureLoad(a,q,l,0)+textureLoad(a,q+vec2i(1,0),l,0)+textureLoad(a,q+vec2i(0,1),l,0)+textureLoad(a,q+1,l,0)));}

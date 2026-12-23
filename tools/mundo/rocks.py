import bpy,glob,sys,os,math,numpy as np,cv2,time
from mathutils import Matrix,Vector
D='/home/claude/dl/ph/';O='/home/claude/pc/tmp/'
A={ # nombre: (LODs, res textura, giro Z grados)
'coastal_cliff_01':((26000,6000,1100),2048),'coastal_cliff_02':((24000,5500,1000),2048),'coastal_cliff_04':((28000,6500,1200),2048),'namaqualand_cliff_02':((14000,3500,700),2048),
'mountainside':((15000,3600,700),2048),'rock_face_01':((9000,2400,500),2048),'rock_face_02':((9000,2400,500),1024),'namaqualand_cliff_01':((9000,2400,500),1024),
'coast_land_rocks_02':((10000,2500,450),1024),'coast_land_rocks_03':((10000,2500,450),1024),'boulder_01':((5000,1200,260),1024),'coast_rocks_03':((16000,4000,800),2048),'namaqualand_boulder_02':((4500,1100,240),1024)}
def sel(o,act=None):
    for x in bpy.data.objects:x.select_set(False)
    for x in o:x.select_set(True)
    bpy.context.view_layer.objects.active=act or o[0]
def arr(me):
    me.calc_loop_triangles();n=len(me.vertices);nl=len(me.loops);P=np.empty(n*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv);U=np.empty(nl*2,np.float32);me.uv_layers[0].data.foreach_get('uv',U);U=U.reshape(-1,2);N=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3);T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T)
    a=me.color_attributes.get('AO');C=np.ones(n)
    if a: c=np.empty(n*4,np.float32);a.data.foreach_get('color',c);C=c.reshape(-1,4)[:,0]
    k=np.column_stack([lv,np.round(U*8192).astype(np.int32)]);_,fi,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);v=lv[fi]
    g=lambda q:np.stack([q[:,0],q[:,2],-q[:,1]],1)
    return dict(p=g(P[v]),n=g(N[fi]),uv=U[fi],ao=C[v],ix=inv.ravel()[T].reshape(-1,3))
for n in (sys.argv[1:] or A):
    if os.path.exists(O+n+'.npz'): continue
    t=time.time();L,R=A[n];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=1;sc.cycles.device='CPU'
    bpy.ops.import_scene.gltf(filepath=glob.glob(f'{D}{n}/2k/*.gltf')[0]);hi=[o for o in bpy.data.objects if o.type=='MESH'][0];sel([hi]);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if n=='boulder_01':
        import bmesh;bm=bmesh.new();bm.from_mesh(hi.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(hi.data);bm.free()
    nt=sum(len(p.vertices)-2 for p in hi.data.polygons) if len(hi.data.polygons)<4e5 else len(hi.data.polygons)
    lods=[];src=hi
    for i,k in enumerate(L):
        d=src.copy();d.data=src.data.copy();d.name=f'l{i}';sc.collection.objects.link(d);sel([d]);m=d.modifiers.new('d','DECIMATE');m.ratio=min(1,k/max(1,sum(len(p.vertices)-2 for p in d.data.polygons)));m.use_collapse_triangulate=True;m.delimit={'UV'} if False else m.delimit
        bpy.ops.object.convert(target='MESH');lods.append(d);src=d
    lo=lods[0];bpy.data.objects.remove(lods[2]) if False else None
    # normales en espacio objeto, del original al reducido
    im=bpy.data.images.new('bn',R,R,float_buffer=True);im.colorspace_settings.name='Non-Color';mt=bpy.data.materials.new('b');mt.use_nodes=True;tn=mt.node_tree.nodes.new('ShaderNodeTexImage');tn.image=im;mt.node_tree.nodes.active=tn
    lo.data.materials.clear();lo.data.materials.append(mt)
    s=max(hi.dimensions);sel([hi,lo],lo);b=sc.render.bake
    bpy.ops.object.bake(type='NORMAL',normal_space='OBJECT',use_selected_to_active=True,cage_extrusion=s*.006,max_ray_distance=s*.016,margin=12)
    a=np.empty(R*R*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(R,R,4)[::-1,:,:3]*2-1;N=np.stack([a[...,0],a[...,2],-a[...,1]],-1);l=np.linalg.norm(N,axis=-1,keepdims=True);N=np.where(l>.3,N/np.maximum(l,1e-6),np.array([0,1,0],np.float32))
    cv2.imwrite(O+n+'_n.png',(np.clip(N*.5+.5,0,1)*255+.5).astype(np.uint8)[...,::-1])
    # oclusión por vértice
    hi.hide_render=True;w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=s*.12;sc.cycles.samples=32
    for d in lods:
        for x in lods:x.hide_render=x is not d
        d.data.color_attributes.new('AO','FLOAT_COLOR','POINT');d.data.color_attributes.active_color=d.data.color_attributes['AO'];sel([d]);bpy.ops.object.bake(type='AO',target='VERTEX_COLORS',use_selected_to_active=False)
    out={}
    for i,d in enumerate(lods):
        for k,v in arr(d.data).items(): out[f'{k}{i}']=v
    np.savez(O+n+'.npz',**out);print('##',n,nt,[len(out[f'ix{i}']) for i in range(3)],[len(out[f'p{i}']) for i in range(3)],round(time.time()-t),'s',flush=True)

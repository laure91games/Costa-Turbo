import bpy,glob,math,numpy as np,cv2,os,sys
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
from mathutils import Vector
D='/home/claude/dl/ph/';S=512
for ti,(n,k) in enumerate((('island_tree_01',4),('tree_small_02',4))):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.use_denoising=False;sc.render.film_transparent=True;sc.render.resolution_x=sc.render.resolution_y=S;sc.view_settings.view_transform='Raw';sc.cycles.transparent_max_bounces=48;sc.cycles.filter_width=1.1;sc.cycles.max_bounces=0
    vl=sc.view_layers[0];vl.use_pass_diffuse_color=True;vl.use_pass_normal=True;vl.use_pass_ambient_occlusion=True;w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.25
    bpy.ops.import_scene.gltf(filepath=glob.glob(f'{D}{n}/1k/*.gltf')[0]);ob=[o for o in bpy.data.objects if o.type=='MESH'][0];me=ob.data;W=np.array(ob.matrix_world)
    nv=len(me.vertices);P=np.zeros(nv*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3)@W[:3,:3].T+W[:3,3];nt=len(me.polygons);li=np.zeros(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);F=li.reshape(-1,3);mi=np.zeros(nt,np.int32);me.polygons.foreach_get('material_index',mi);uv=np.zeros(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2);mats=[m for m in me.materials];print([m.name for m in mats],nv,nt)
    q=np.load(f'rac_{n}.npz');C=np.column_stack([q['C'][:,0],-q['C'][:,2],q['C'][:,1]]);ce=np.median(C,0);out=np.linalg.norm((C-ce),axis=1);cand=np.argsort(-(q['m']*(out>np.quantile(out,.55))));bpy.data.objects.remove(ob)
    hj=[i for i,m in enumerate(mats) if 'leaves' in m.name][0];br=[i for i,m in enumerate(mats) if 'branch' in m.name][0];cen=P[F].mean(1)
    # cada hoja entera o nada
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]]]);_,L=connected_components(coo_matrix((np.ones(len(e),np.int8),(e[:,0],e[:,1])),shape=(nv,nv)),directed=False);cnt=np.bincount(L);cc=np.stack([np.bincount(L,P[:,a])/cnt for a in range(3)],1)
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
    sc.render.image_settings.media_type='MULTI_LAYER_IMAGE';sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER';sc.render.image_settings.color_depth='16'
    for j in range(k):
        c=C[cand[j*3]];r=q['r'][cand[j*3]]*2.05;d=np.linalg.norm(cc-c,axis=1);sel=((mi==hj)&(d[L[F[:,0]]]<r))|((mi==br)&(np.linalg.norm(cen-c,axis=1)<r*.8));f=F[sel];u,ix=np.unique(f,return_inverse=True)
        m=bpy.data.meshes.new('r');m.from_pydata(P[u].tolist(),[],ix.reshape(-1,3).tolist());l=m.uv_layers.new();l.data.foreach_set('uv',uv[sel].ravel())
        for a in mats:m.materials.append(a)
        m.polygons.foreach_set('material_index',mi[sel]);m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.update();o=bpy.data.objects.new('r',m);sc.collection.objects.link(o)
        v=c-ce;v[2]=max(v[2],0)*.5+.12;v/=np.linalg.norm(v);co.location=Vector(c+v*3);co.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler();cam.ortho_scale=2*(r+.05);sc.render.filepath=f'/home/claude/geo/tx/rac_{ti}_{j}.exr';bpy.ops.render.render(write_still=True);R=np.array(co.matrix_world)[:3,:3];np.save(f'rac_{ti}_{j}.npy',R);bpy.data.objects.remove(o);print('##',n,j,len(f),r.round(3),flush=True)

import bpy,glob,math,numpy as np,cv2,os,sys
from mathutils import Vector
D='/home/claude/dl/ph/'
# (escena, índice de objeto o None=todo, vistas)
SP=[('island_tree_01',None,8),('island_tree_02',None,8),('island_tree_03',None,8),('tree_small_02',None,8),('searsia_lucida','a',4),('searsia_lucida','b',4),('searsia_lucida','c',4),('searsia_burchellii','a',4),('searsia_burchellii','b',4),('wild_rooibos_bush','all',4),('shrub_02','all',4),('grass_medium_01','all',4)]
S=512
def main():
    meta=[]
    for si,(n,part,nv) in enumerate(SP):
        bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.render.film_transparent=True;sc.render.resolution_x=sc.render.resolution_y=S;sc.view_settings.view_transform='Raw';sc.cycles.transparent_max_bounces=48;sc.cycles.filter_width=1.1;sc.cycles.max_bounces=0
        vl=sc.view_layers[0];vl.use_pass_diffuse_color=True;vl.use_pass_normal=True;vl.use_pass_ambient_occlusion=True
        w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.9
        bpy.ops.import_scene.gltf(filepath=glob.glob(f'{D}{n}/1k/*.gltf')[0]);ob=[o for o in bpy.data.objects if o.type=='MESH']
        ob.sort(key=lambda o:-(o.dimensions.x*o.dimensions.z))
        if part in('a','b','c'):
            keep=ob['abc'.index(part)]
            for o in ob:
                if o is not keep: bpy.data.objects.remove(o)
            ob=[keep]
        elif part=='all': # mata: varias piezas agrupadas en torno al origen
            r=np.random.RandomState(si);src=list(ob);ob=[]
            k={'wild_rooibos_bush':22,'shrub_02':14,'grass_medium_01':46}[n];R={'wild_rooibos_bush':.85,'shrub_02':1.4,'grass_medium_01':.8}[n]
            for i in range(k):
                q=src[i%len(src)];o=q.copy();sc.collection.objects.link(o);bb=[o.matrix_world@Vector(c) for c in o.bound_box];c=sum(bb,Vector())/8;a=r.rand()*6.28;d=R*math.sqrt(r.rand());o.rotation_mode='XYZ';o.location=o.location-Vector((c.x,c.y,min(b.z for b in bb)))+Vector((math.cos(a)*d,math.sin(a)*d,0));o.scale*=1+.4*r.rand();ob.append(o)
            for q in src:q.hide_render=True
        bpy.context.view_layer.update();P=np.array([(o.matrix_world@Vector(c))[:] for o in ob for c in o.bound_box]);lo,hi=P.min(0),P.max(0);cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
        if n.endswith('trees'): pass
        if part is None: cx=cy=0.
        rad=max(np.abs(P[:,0]-cx).max(),np.abs(P[:,1]-cy).max())*1.02;H=hi[2]-max(lo[2],-.05);size=max(2*rad,H)*1.02
        cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=size;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;zc=max(lo[2],-.05)+size/2
        sc.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(sc.render.image_settings,'media_type') else 'IMAGE';sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER';sc.render.image_settings.color_depth='16'
        for v in range(nv):
            a=v/nv*2*math.pi;d=Vector((math.sin(a),-math.cos(a),0));co.location=Vector((cx,cy,zc))+d*30+Vector((0,0,30*math.tan(math.radians(4))));co.rotation_euler=(Vector((cx,cy,zc))-co.location).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=f'/home/claude/pc/tmp/imp_{si}_{v}.exr';bpy.ops.render.render(write_still=True)
        meta.append((n,part,size,H,nv));print('##',si,n,part,round(size,2),round(H,2),flush=True)
main()

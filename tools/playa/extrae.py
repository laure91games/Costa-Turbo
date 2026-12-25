# personas y movimientos de Microsoft Rocketbox (MIT) -> npz: mallas con sus huesos en reposo y giros por fotograma
import bpy,sys,os,json,glob,numpy as np
A='/home/claude/microsoft/microsoft-rocketbox/Assets/Avatars/';SRC='/home/claude/pc/playa/src/'
yup=lambda P:np.stack([P[...,0],P[...,2],-P[...,1]],-1);C=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
def busca(n):
    f=SRC+n+'.fbx'
    if os.path.exists(f):return f
    return sorted(glob.glob(A+'*/'+n+'/Export/'+n+'.fbx'))[0]
def persona(n):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=busca(n));o=[o for o in bpy.data.objects if o.type=='MESH' and 'hipoly' in o.name];o=o[0] if o else max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices));m=o.data;Mw=np.array(o.matrix_world);k=len(m.vertices);co=np.empty(k*3);m.vertices.foreach_get('co',co);V=yup(co.reshape(-1,3)@Mw[:3,:3].T+Mw[:3,3])
    F=np.array([p.vertices[:] for p in m.polygons]);mi=np.array([p.material_index for p in m.polygons]);mats=[s.name for s in m.materials];uv=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',uv);FT=uv.reshape(-1,3,2)
    arm=[a for a in bpy.data.objects if a.type=='ARMATURE'][0];Ma=np.array(arm.matrix_world);B={}
    for b in arm.data.bones:
        M=Ma@np.array(b.matrix_local);R=C@M[:3,:3];R/=np.linalg.norm(R,axis=0);B[b.name]=dict(h=yup(M[:3,3]).tolist(),R=R.tolist(),p=b.parent.name if b.parent else None)
    names=[g.name for g in o.vertex_groups];W=np.zeros((k,len(names)),np.float32)
    for v in m.vertices:
        for g in v.groups:W[v.index,g.group]=g.weight
    np.savez(f'av_{n}.npz',V=V,F=F,FT=FT,mi=mi,W=W);json.dump(dict(mats=mats,names=names,B=B),open(f'av_{n}.json','w'));print('PERSONA',n,len(V),len(F),mats,V.min(0).round(2),V.max(0).round(2))
def clip(n):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=SRC+n+'.fbx');arm=[a for a in bpy.data.objects if a.type=='ARMATURE'][0];S=bpy.context.scene;ac=arm.animation_data.action;a,b=[int(round(v)) for v in ac.frame_range];nm=[p.name for p in arm.pose.bones];R=np.zeros((b-a+1,len(nm),3,3),np.float32);P=np.zeros((b-a+1,len(nm),3),np.float32)
    for f in range(a,b+1):
        S.frame_set(f);Ma=np.array(arm.matrix_world)
        for i,p in enumerate(arm.pose.bones):
            M=Ma@np.array(p.matrix);r=C@M[:3,:3];R[f-a,i]=r/np.linalg.norm(r,axis=0);P[f-a,i]=yup(M[:3,3])
    np.savez(f'cl_{n}.npz',R=R,P=P,nm=nm,fps=S.render.fps);print('CLIP',n,R.shape,S.render.fps,'pelvis',P[0,nm.index('Bip01 Pelvis') if 'Bip01 Pelvis' in nm else 0].round(2))
if __name__=='__main__':
    for a in sys.argv[1:]:(clip if a[:2] in('f_','m_') else persona)(a)

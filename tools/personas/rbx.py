# Personas de Microsoft Rocketbox (MIT) -> postura de pilotaje, 16 huesos del juego, gestos de la cara y texturas
import sys,os,math,json,numpy as np;sys.path.insert(0,'/home/claude/pc/hum')
A='/home/claude/microsoft/microsoft-rocketbox/Assets/Avatars/'
from mh import norm,rx,ry,rz,axang,frame,rotvec,powr,ik,GR,Human
def extract(path,out):
    import bpy
    def load(suf):
        bpy.ops.wm.read_factory_settings(use_empty=True);b=path.split('/')[1];bpy.ops.import_scene.fbx(filepath=f'{A}{path}/Export/{b}{suf}.fbx');o=[o for o in bpy.data.objects if o.type=='MESH' and 'hipoly' in o.name];o=o[0] if o else max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices));return o
    yup=lambda P:np.stack([P[...,0],P[...,2],-P[...,1]],-1)
    o=load('');m=o.data;Mw=np.array(o.matrix_world);xf=lambda P:yup(P@Mw[:3,:3].T+Mw[:3,3]);n=len(m.vertices);co=np.empty(n*3);m.vertices.foreach_get('co',co);V=xf(co.reshape(-1,3))
    F=np.array([p.vertices[:] for p in m.polygons]);mi=np.array([p.material_index for p in m.polygons]);mats=[s.name for s in m.materials];uv=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);FT=np.array([[uv[i] for i in p.loop_indices] for p in m.polygons])
    arm=[a for a in bpy.data.objects if a.type=='ARMATURE'][0];Ma=np.array(arm.matrix_world);B={};
    for b in arm.data.bones:h=yup(Ma[:3,:3]@np.array(b.head_local)+Ma[:3,3]);t=yup(Ma[:3,:3]@np.array(b.tail_local)+Ma[:3,3]);B[b.name]=(h.tolist(),t.tolist(),b.parent.name if b.parent else None)
    names=[g.name for g in o.vertex_groups];W=np.zeros((n,len(names)),np.float32)
    for v in m.vertices:
        for g in v.groups:W[v.index,g.group]=g.weight
    fa=load('_facial');K=fa.data.shape_keys.key_blocks;c0=np.empty(n*3);fa.data.vertices.foreach_get('co',c0);c0=c0.reshape(-1,3);Mf=np.array(fa.matrix_world);V2=yup(c0@Mf[:3,:3].T+Mf[:3,3])
    from scipy.spatial import cKDTree
    d,ix=cKDTree(V2).query(V);print(path,'coincide con facial: máx',d.max())
    S={}
    for k in K:
        if k.name=='Basis':continue
        a=np.empty(n*3);k.data.foreach_get('co',a);D=yup((a.reshape(-1,3)-c0)@Mf[:3,:3].T)[ix]
        if np.abs(D).max()>1e-5:S[k.name]=D.astype(np.float32)
    np.savez(out,V=V,F=F,FT=FT,mi=mi,W=W,**{'S_'+k:v for k,v in S.items()});json.dump(dict(mats=mats,bones=B,names=names,shapes=list(S)),open(out+'.json','w'));print(len(V),len(F),mats,len(S),'gestos')
if __name__=='__main__':
    for p in sys.argv[1:]:extract(p,p.split('/')[1])

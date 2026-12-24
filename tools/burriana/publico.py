# público del festival: nueve personas de Rocketbox (MIT) bailando, retratadas desde cuatro lados en un atlas
import sys,os,math,json,glob;sys.path.insert(0,'/home/claude/pc/gente');sys.path.insert(0,'/home/claude/pc/hum')
import numpy as np,cv2,bpy
from pose import *
PE=['Female_Adult_08','Male_Adult_01','Female_Party_01','Sports_Male_01','Female_Adult_17','Male_Adult_16','Sports_Female_01','Sports_Male_04','Sports_Female_02']
TI=[('brazos','baile'),('puno','palmas'),('brazos','movil'),('brazos','puno'),('palmas','baile'),('movil','brazos'),('baile','brazos'),('palmas','brazos'),('puno','baile')]
CW,CH=80,176;MH=2.42          # celda en píxeles y metros de alto que abarca
AV='/home/claude/microsoft/microsoft-rocketbox/Assets/Avatars/'
def persona(H,tipo,f):
    d2=math.pi/180;G={};b=f                       # f 0: arriba; 1: abajo, rodillas flexionadas
    arr,drop=(0,.0) if not b else (1,.075)
    tw={'baile':(14 if not b else -14)}.get(tipo,(4 if not b else -4))*d2;le=(4+7*b)*d2
    P=ry(tw*.4)@rx(le*.5);G['Pelvis']=P
    for i,n in enumerate(('Spine','Spine1','Spine2')):G[n]=ry(tw*(.6+.25*i))@rx(le*(.7+.2*i))
    hp={'brazos':-14,'movil':-6,'puno':-10}.get(tipo,-3)*d2
    G['Neck']=ry(tw*.5)@rx(hp*.5);G['Head']=ry(tw*.3)@rx(hp)
    root=H.head['Pelvis']+np.array((.02*(1-2*b),-drop,-.02*b));H.solve(G,root);R,X=H.at(1)
    T={'brazos':[((.16,.97,.10),(.16,.97,.10)),((.34,.72,.42),(.34,.72,.42))],'puno':[((.22,-.42,.52),(.10,.98,.16)),((.26,-.50,.46),(.22,.52,.70))],'palmas':[((-.24,.66,.62),(-.24,.66,.62)),((.12,.52,.70),(.12,.52,.70))],'baile':[((.42,.10,.52),(.30,-.30,.56)),((.30,-.30,.56),(.42,.10,.52))],'movil':[((-.05,.52,.80),(.20,-.45,.48)),((-.03,.50,.80),(.24,-.40,.52))]}[tipo][b]
    fr=lambda d,n:(lambda D,m:np.stack([D,m,np.cross(D,m)],1))(norm(d),norm(n-norm(d)*(n@norm(d))))
    for sd,s,t in(('L',1,T[0]),('R',-1,T[1])):
        q=lambda n:f'{sd} {n}';sube=max(0,t[1])
        G[q('Clavicle')]=rz(s*24*sube*d2)@R['Spine2'];H.solve(G,root);R,X=H.at(1)
        sh=X[q('UpperArm')];el0,wr0=H.head[q('Forearm')],H.head[q('Hand')];l1=np.linalg.norm(el0-H.head[q('UpperArm')]);l2=np.linalg.norm(wr0-el0)
        v=np.array((s*t[0],t[1],t[2]));v=v*min(1,.985/np.linalg.norm(v));wr=sh+ry(tw)@v*(l1+l2);pole=np.array((s*1.,-.35 if t[1]<.8 else .1,-.35));el=ik(sh,wr,l1,l2,pole)
        ua0=el0-H.head[q('UpperArm')];fa0=wr0-el0;n0=norm(np.cross(ua0,np.array((0,.25,1.))));n1=np.cross(el-sh,wr-el);n1=norm(n1) if np.linalg.norm(n1)>1e-5 else norm(np.cross(el-sh,np.array((0,.2,1.))))
        G[q('UpperArm')]=fr(el-sh,n1)@fr(ua0,n0).T;Rf=fr(wr-el,n1)@fr(fa0,n0).T;G[q('Forearm')]=G[q('ForeT')]=Rf;G[q('Hand')]=Rf
        cur=62 if tipo in('puno','movil') and t[1]>.3 else 14;cr=norm(np.cross(Rf@norm(np.mean([H.head[q(f'Finger{i}')] for i in(1,2,3,4)],0)-wr0),Rf@norm(H.head[q('Finger1')]-H.head[q('Finger4')])))
        cr=norm(Rf@(H.head[q('Finger1')]-H.head[q('Finger4')]))*(-s)
        for i in(1,2,3,4):
            a=0
            for j,w in enumerate(('','1','2')):a+=cur*(1,1.1,.8)[j];G[q(f'Finger{i}{w}')]=axang(cr,-a*d2)@Rf
        hp_=X[q('Thigh')];k0,a0=H.head[q('Calf')],H.head[q('Foot')];l1=np.linalg.norm(k0-H.head[q('Thigh')]);l2=np.linalg.norm(a0-k0);at=a0+np.array((s*.05,0,.0));kp=ik(hp_,at,l1,l2,np.array((s*.18,0,1.)))
        t0=k0-H.head[q('Thigh')];s0=a0-k0;m0=np.array((1.,0,0));m1=norm(np.cross(kp-hp_,at-kp)) if np.linalg.norm(np.cross(kp-hp_,at-kp))>1e-6 else m0;m1=m1 if m1[0]>0 else -m1;G[q('Thigh')]=fr(kp-hp_,m1)@fr(t0,m0).T;G[q('Calf')]=fr(at-kp,m1)@fr(s0,m0).T;G[q('Foot')]=np.eye(3)
    H.solve(G,root);R,X=H.at(1);return H.skin(H.V,H.W,R,X)
def escena():
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=20;S.cycles.use_denoising=False;S.cycles.max_bounces=3;S.cycles.transparent_max_bounces=6;S.render.film_transparent=True;S.render.resolution_x=CW*2;S.render.resolution_y=CH*2;S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.72
    l=bpy.data.lights.new('l','SUN');l.energy=1.1;l.angle=1.2;o=bpy.data.objects.new('l',l);o.rotation_euler=(.35,.1,0);S.collection.objects.link(o)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=MH;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;return S,o
def malla(S,n,H):
    d=glob.glob(AV+'*/'+n)[0];me=bpy.data.meshes.new(n);me.from_pydata([(v[0],-v[2],v[1]) for v in H.V],[],H.F.tolist());uv=me.uv_layers.new(name='u');uv.data.foreach_set('uv',H.FT.reshape(-1,2).astype(np.float32).ravel());me.polygons.foreach_set('material_index',H.mi.astype(np.int32))
    for m in H.mats:
        M=bpy.data.materials.new(m);M.use_nodes=True;nt=M.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.75;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(glob.glob(f'{d}/Textures/{m}_color.tga')[0]);nt.links.new(t.outputs[0],b.inputs['Base Color'])
        if 'opacity' in m:nt.links.new(t.outputs[1],b.inputs['Alpha'])
        me.materials.append(M)
    me.polygons.foreach_set('use_smooth',np.ones(len(H.F),bool));o=bpy.data.objects.new(n,me);S.collection.objects.link(o);return o
if __name__=='__main__':
    os.chdir('/home/claude/pc/gente');solo=sys.argv[1:] and int(sys.argv[1]);NC=24;cel=[]
    S,cam=escena();os.makedirs('r',exist_ok=True)
    for i,n in enumerate(PE):
        if solo and i>=solo:break
        H=RB(n);o=malla(S,n,H)
        for a,t in enumerate(TI[i]):
            for f in(0,1):
                P=persona(H,t,f);o.data.vertices.foreach_set('co',np.stack([P[:,0],-P[:,2],P[:,1]],1).astype(np.float32).ravel());o.data.update()
                for v in range(4):   # 0 de frente, 1 su izquierda, 2 de espaldas, 3 su derecha
                    g=v*math.pi/2;el=.07;cam.location=(math.sin(g)*8*math.cos(el),-math.cos(g)*8*math.cos(el),MH/2-.06+8*math.sin(el));cam.rotation_euler=(math.pi/2-el,0,g);S.render.filepath=f'/home/claude/pc/gente/r/{i}_{a}_{f}_{v}.png';bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o)

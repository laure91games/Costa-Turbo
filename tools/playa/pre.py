import pickle,json,numpy as np,cv2,sys,math
import bpy,mathutils
D=pickle.load(open('/home/claude/pc/playa/piezas.pkl','rb'));L=pickle.load(open('/home/claude/pc/playa/lod.pkl','rb'));Z=np.load('/home/claude/pc/playa/anim.npz');M={m[0]:m for m in json.load(open('/home/claude/pc/playa/anim.json'))};HU,PA=D['HU'],D['PA']
def rot(q,v):t=2*np.cross(q[:3],v);return v+q[3]*t+np.cross(q[:3],t)
def pose(s,fi,P,W):
    q=Z['Q'][fi];q=q/np.linalg.norm(q,axis=1,keepdims=True);h=D['h'][s];X={};O=np.zeros_like(P)
    for i,b in enumerate(HU):p=PA[b];X[b]=Z['P'][fi] if p is None else X[p]+rot(q[HU.index(p)],h[b]-h[p])
    for i,b in enumerate(HU):
        v=P-h[b];t=2*np.cross(q[i][:3],v);O+=W[:,i:i+1]*(v+q[i][3]*t+np.cross(q[i][:3],t)+X[b])
    return O
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.transparent_max_bounces=64;S.view_settings.view_transform='Standard';S.render.film_transparent=False
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.65,.75,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
l=bpy.data.lights.new('l','SUN');l.energy=2.6;l.angle=.02;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(.75,.2,.5);S.collection.objects.link(lo)
I=bpy.data.images.load('/home/claude/pc/playa/atlas.png')
def mt(f):
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.6;t=n.nodes.new('ShaderNodeTexImage');t.image=I;x=n.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*f,1);n.links.new(t.outputs[0],x.inputs[6]);n.links.new(x.outputs[2],b.inputs['Base Color']);
    if f==(1,1,1):n.links.new(t.outputs[1],b.inputs['Alpha'])
    return m
ME={}
def pon(s,ca,cl,x,y,g,lod=0,f=0):
    pi=[('c'+s,tuple(D['TO'][s+ca])),('h'+s+ca,(1,1,1))] if 'v'+s+ca!=cl[1:] and not ca.startswith('v:') else [('v'+s+ca[2:],(1,1,1))]
    m=M[s+cl];fi=m[1]+int(f*m[2])
    for n,to in pi:
        P,F,uv,W,gg=L[n][lod];V=pose(s,fi,P,W)
        if n[0]=='c' and g:V=V
        me=bpy.data.meshes.new('x');c,k=math.cos(x*7%6.28 if False else 0),0;me.from_pydata([(v[0]+x,-v[2]+y,v[1]) for v in V],[],F.tolist());u=me.uv_layers.new(name='u');u.data.foreach_set('uv',uv.reshape(-1).astype(np.float32));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.materials.append(mt(to));o=bpy.data.objects.new('x',me);S.collection.objects.link(o)
me=bpy.data.meshes.new('s');me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]);m=bpy.data.materials.new('a');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.40,.32,1);me.materials.append(m);S.collection.objects.link(bpy.data.objects.new('s',me))
F_=['Sports_Female_01','Female_Adult_01','Female_Adult_08','Female_Adult_13','Female_Adult_14','Female_Party_02','Sports_Female_02'];M_=['Sports_Male_01','Male_Adult_01','Male_Adult_03','Male_Adult_05','Male_Adult_12','Male_Adult_13','Sports_Male_03']
for i,(c,cl) in enumerate(zip(F_,['quieto','charla','saluda','pelo' if 0 else 'mira','movil','pasea','bebe'])):pon('f',c,cl,-4.2+i*1.15,0,0,0,.4)
for i,(c,cl) in enumerate(zip(M_,['quieto','charla','escucha','anda','foto','agachado','anima'])):pon('m',c,cl,-4.2+i*1.15,1.7,0,0,.3)
for i,(s,c,cl) in enumerate([('f',F_[2],'sentA'),('m',M_[1],'sentB'),('f',F_[5],'supino'),('m',M_[4],'supino'),('f',F_[1],'prono'),('m',M_[5],'sentA'),('f',F_[6],'sentB'),('m',M_[2],'prono')]):pon(s,c,cl,-4.6+i*1.25,-2.6,0,0,.2)
for i,(s,c) in enumerate([('m','v:Male_Adult_01'),('m','v:Sports_Male_04'),('f','v:Female_Adult_17'),('f','v:Female_Party_02')]):pon(s,c,'mira',4.4+(i%2)*1.1,(i//2)*1.7,0,0,.3)
for i in(1,2):pon('f',F_[4],'saluda',4.6+i*.9,-1.4,0,i,.4);pon('m',M_[3],'charla',4.6+i*.9,-2.5,0,i,.4)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.lens=45;co.location=(.6,-11.5,3.6);co.rotation_euler=(mathutils.Vector((.6,0,.7))-co.location).to_track_quat('-Z','Y').to_euler();S.render.resolution_x=1800;S.render.resolution_y=900;S.render.filepath='/tmp/gente.png';bpy.ops.render.render(write_still=True)

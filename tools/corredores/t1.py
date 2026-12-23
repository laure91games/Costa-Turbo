import sys;sys.path.insert(0,'.');from mh import *
import bpy
def scene():
    bpy.ops.wm.open_mainfile(filepath='/home/claude/assets/ski.blend')
def add(n,V,F,c=(.6,.45,.38)):
    me=bpy.data.meshes.new(n);me.from_pydata([(p[0],-p[2],p[1]) for p in V],[],[tuple(int(i) for i in f) for f in F]);me.update()
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);m=bpy.data.materials.new(n);m.use_nodes=True;b=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.6;me.materials.append(m);return o
def shot(fn,cam,tgt,w=900,h=700,lens=55,spp=20):
    from mathutils import Vector
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.use_denoising=False;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    c=bpy.data.objects.get('cam') or bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))
    if c.name not in sc.collection.objects:sc.collection.objects.link(c)
    c.data.lens=lens;p=Vector((cam[0],-cam[2],cam[1]));t=Vector((tgt[0],-tgt[2],tgt[1]));c.location=p;c.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();sc.camera=c
    if 'sun' not in bpy.data.objects:
        l=bpy.data.lights.new('sun','SUN');l.energy=3.2;l.angle=.05;o=bpy.data.objects.new('sun',l);o.rotation_euler=(.7,.35,.6);sc.collection.objects.link(o)
        w_=bpy.data.worlds.new('wx');w_.use_nodes=True;w_.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.85,1);w_.node_tree.nodes['Background'].inputs[1].default_value=.7;sc.world=w_
    sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    scene()
    for n in('body','vest','face'):bpy.data.objects.remove(bpy.data.objects[n])
    H=Human('male',1.80,.55);R,X=ride(H);V=H.skin(H.V,H.W,R,X)
    print({k:np.round(X[k],3).tolist() for k in('upperleg01.L','lowerleg01.L','foot.L','upperarm01.L','lowerarm01.L','wrist.L','head','neck01')},'cabeza centro',V[H.used][H.W[H.used][:,H.ix['head']]>.9].mean(0))
    add('human',V,H.F);shot('/home/claude/pc/shots/hA.png',(2.0,1.5,1.7),(0,1.05,.05));shot('/home/claude/pc/shots/hB.png',(-1.2,1.6,-2.0),(0,1.05,0));shot('/home/claude/pc/shots/hC.png',(.75,1.5,.95),(.30,1.05,.38),lens=70)

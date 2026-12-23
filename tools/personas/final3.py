# Junta moto y corredores: oclusión ambiental y exportación a site/src/model.js
import sys,re,os;sys.path.insert(0,'/home/claude/pc/hum');os.chdir('/home/claude/pc/hum')
import bpy,bmesh,math,json,base64,numpy as np
import t1
t1.scene();sc=bpy.context.scene;O=bpy.data.objects
for n in('body','vest','face','strap','helmet','peak','gog','lens'):
    if n in O:O.remove(O[n])
src=open('../model.py').read();JS={};R={}
RB_='/home/claude/pc/rb/';nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9)
from scipy.spatial import cKDTree
B={s:dict(np.load(RB_+f'p_{s}.npz')) for s in 'fm'};C={s:dict(np.load(RB_+f'c_{s}.npz')) for s in 'fm'};OLD={'f':dict(np.load('beach_female.npz')),'m':dict(np.load('beach_male.npz'))}
EO={'f':np.array((.03009,1.61177,.11916)),'m':None}
from beach import human2
EO={'f':human2('female')[0].head['eye.L'],'m':human2('male')[0].head['eye.L']}
def posa(s,p):b=B[s];return (p-b['Hh'])@b['Rh'].T+b['Xh']
for s in 'mf':
    J=json.load(open(RB_+f'p_{s}.json'));V=np.load(RB_+{'f':'Sports_Female_01','m':'Sports_Male_01'}[s]+'.npz')['V'];e=B[s]['eye'];q=V[(np.abs(V[:,1]-e[1])<.05)&(V[:,0]>.055)&(V[:,0]<.11)];x=q[:,0].max();o=q[q[:,0]>x-.014];lb=o[o[:,1].argmin()];print(s,'oreja',x,lb);J['ear']=np.round(posa(s,np.array((lb[0]+.001,lb[1]+.004,lb[2]))),4).tolist()
    if s=='f':J['tie']=np.round(posa(s,np.array((0,1.646,-.139))),4).tolist()
    JS[s]=J
    for l in('hi','lo'):R[(s,l,'body')]=(t1.add(f'b_{s}_{l}',B[s][f'{l}_P'],B[s][f'{l}_F']),None);R[(s,l,'top')]=(t1.add(f'c_{s}_{l}',C[s][f'{l}_P'],C[s][f'{l}_F']),None)
sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.device='CPU'
if sc.world is None:sc.world=bpy.data.worlds.new('w')
sc.world.light_settings.distance=.45
def bake(o):
    if not o.data.materials:o.data.materials.append(bpy.data.materials[0])
    a=o.data.color_attributes.get('AO') or o.data.color_attributes.new('AO','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=a
    for x in O:x.select_set(False)
    o.hide_render=False;o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
def only(*ks):
    for k,(o,_) in R.items():o.hide_render=k not in ks
    bpy.context.view_layer.update()
bar=O['bars'] if 'bars' in O else O['bar']
only(('m','hi','body'));bake(O['ski']);bake(bar)
for s_ in 'mf':
    for l in('hi','lo'):
        b,t=(s_,l,'body'),(s_,l,'top');only(b);bake(R[b][0]);only(b,t);bake(R[t][0])
print('AO ok')
e=src[src.index('out={};blob=bytearray()'):src.index('for o,n,a,b in((ski')]
mats={m.name:m for m in bpy.data.materials};names=['paint','gel','rubber','mat','seat','seatside','metal','gloss','glass','grip','light','white'];x=dict(bpy=bpy,np=np,sc=sc,math=math,mats={n:mats[n] for n in names});exec(e,x);out,put,export,blob=x['out'],x['put'],x['export'],x['blob']
for o,n,a,b in((O['ski'],'ski',.8,.20),(bar,'bars',.9,.22)):export(o,n,a);export(o,n+'_lo',b)
q16=lambda P:put(np.round(P*8192).astype(np.int16));q8=lambda N:put(np.round(nrm(N)*127).astype(np.int8));u8=lambda a:put(np.round(np.clip(a,0,1)*255).astype(np.uint8))
def ao(o,n):a=np.empty(n*4,np.float32);o.data.color_attributes['AO'].data.foreach_get('color',a);return a.reshape(-1,4)[:,0]
u16=lambda U:put(np.round(np.clip(U,0,1)*65535).astype(np.uint16))
for s in 'mf':
    b,c=B[s],C[s]
    for l in('hi','lo'):
        S='' if l=='hi' else '_lo';P=b[f'{l}_P'];n=len(P);w=np.round(b[f'{l}_W']*255).astype(int);w[:,0]+=255-w.sum(1);M=np.stack([b[f'{l}_M{i}'] for i in range(6)],1);mv=np.nonzero(np.abs(M).max((1,2))>2e-4)[0]
        out[f'body_{s}{S}']=dict(n=n,p=q16(P),nr=q8(b[f'{l}_N']),uv=u16(b[f'{l}_U']),ao=u8(ao(R[(s,l,'body')][0],n)),cv=u8(c[f'cov_{l}']),si=put(b[f'{l}_I'].astype(np.uint8)),sw=put(w.astype(np.uint8)),mi=put(mv.astype(np.uint16)),md=put(np.round(M[mv]*32000).astype(np.int16)),ix=put(b[f'{l}_F'].astype(np.uint16).ravel()),k='body');print(s,l,n,'gestos en',len(mv))
        P=c[f'{l}_P'];n=len(P);w=np.round(c[f'{l}_W']*255).astype(int);w[:,0]+=255-w.sum(1)
        out[f'ropa_{s}{S}']=dict(n=n,p=q16(P),nr=q8(c[f'{l}_N']),uv=u16(c[f'{l}_U']),pu=put(np.round(np.clip(c[f'{l}_Q'],-1.9,1.9)*16384).astype(np.int16)),ao=u8(ao(R[(s,l,'top')][0],n)),pt=put(c[f'{l}_T'].astype(np.uint8)),si=put(c[f'{l}_I'].astype(np.uint8)),sw=put(w.astype(np.uint8)),ix=put(c[f'{l}_F'].astype(np.uint16).ravel()),k='skin')
        if s=='f':
            z=OLD['f'];g=lambda k:z[f'tail_{l}_{k}'];out['tail_f'+S]=dict(n=len(g('P')),p=q16(g('P')),nr=q8(g('N')),tg=q8(g('G')),uv=u8(g('U')),ra=u8(np.stack([g('R'),g('A')],1)),ix=put(g('F').astype(np.uint16).ravel()),k='hair')
    z=OLD[s];dl=B[s]['eye']-EO[s]+np.array((0,0,.004));RI=B[s]['Rh']
    # montura: se corta por el centro, se refleja y se simplifica
    o=t1.add('gf_'+s,z['gf_P0'],z['gf_F0']);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(-1,0,0),clear_outer=True);bm.to_mesh(o.data);bm.free();mi=o.modifiers.new('m','MIRROR');mi.use_axis=(True,False,False);mi.merge_threshold=.0004
    for l,r in(('hi',.16),('lo',.03)):
        de=o.modifiers.get('d') or o.modifiers.new('d','DECIMATE');de.ratio=r;de.use_collapse_triangulate=True;dg=bpy.context.evaluated_depsgraph_get();dg.update();me=o.evaluated_get(dg).to_mesh();me.calc_loop_triangles();V=np.array([(v.co.x,v.co.z,-v.co.y) for v in me.vertices]);N=np.array([(v.normal.x,v.normal.z,-v.normal.y) for v in me.vertices]);F=np.array([t.vertices[:] for t in me.loop_triangles]);c=V[F];fn=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]);vol=np.sum(c[:,0]*np.cross(c[:,1],c[:,2]))
        if vol<0:F=F[:,::-1]
        fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V);[np.add.at(N,F[:,i],fn) for i in range(3)];ROT=RI;out['gf_'+s+('' if l=='hi' else '_lo')]=dict(n=len(V),p=q16(posa(s,V+dl)),nr=q8(N@ROT.T),ix=put(F.astype(np.uint16).ravel()),k='solid');print('montura',s,l,len(V),len(F));o.evaluated_get(dg).to_mesh_clear()
    out['gl_'+s]=dict(n=len(z['gl_P']),p=q16(posa(s,(z['gl_P']-z['gf_o'])@z['gf_pose']+dl)),nr=q8(z['gl_N']@z['gf_pose']@RI.T),ix=put(z['gl_F'].astype(np.uint16).ravel()),k='solid')
js='// Moto y corredores (rb/final3.py): posiciones, normales, UV, oclusión, pesos de huesos, pelo y accesorios. Personas: Microsoft Rocketbox, MIT\nexport const META='+json.dumps(out)+';\nexport const JOINTS='+json.dumps(JS)+';\nexport const DATA="'+base64.b64encode(bytes(blob)).decode()+'";\n'
open('/home/claude/pc/site/src/model.js','w').write(js);print(len(js)/1e6,'MB')

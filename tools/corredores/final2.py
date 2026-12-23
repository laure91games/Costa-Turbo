# Junta moto y corredores: oclusión ambiental y exportación a site/src/model.js
import sys,re;sys.path.insert(0,'.')
import bpy,bmesh,math,json,base64,numpy as np
import t1
t1.scene();sc=bpy.context.scene;O=bpy.data.objects
for n in('body','vest','face','strap','helmet','peak','gog','lens'):
    if n in O:O.remove(O[n])
src=open('../model.py').read();JS={};R={};Z={}
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9)
for sx in('male','female'):
    z=Z[sx]=dict(np.load(f'beach_{sx}.npz'));J=json.load(open(f'beach_{sx}.json'));JS[sx[0]]=J
    if 'tie' in z:J['tie']=np.round(z['tie'],4).tolist()
    if 'ear_' in z:J['ear']=np.round(z['ear_'],4).tolist()
    if 'cap_line' in z:J['cap']=np.round(z['cap_line'],4).tolist()
    for l in('hi','lo'):
        P,F,T=z[f'{l}_P'],z[f'{l}_F'],z[f'{l}_T'];tp=T[F[:,0]]==2
        for k,s in(('body',~tp),('top',tp)):
            f=F[s];u,i=np.unique(f,return_inverse=True);R[(sx,l,k)]=(t1.add(f'r_{sx}_{l}_{k}',P[u],i.reshape(f.shape)),u)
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
only(('male','hi','body'));bake(O['ski']);bake(bar)
for sx in('male','female'):
    for l in('hi','lo'):
        b,t=(sx,l,'body'),(sx,l,'top')
        only(b)
        bake(R[b][0]);only(b,t);bake(R[t][0])
print('AO ok')
e=src[src.index('out={};blob=bytearray()'):src.index('for o,n,a,b in((ski')]
mats={m.name:m for m in bpy.data.materials};names=['paint','gel','rubber','mat','seat','seatside','metal','gloss','glass','grip','light','white'];x=dict(bpy=bpy,np=np,sc=sc,math=math,mats={n:mats[n] for n in names});exec(e,x);out,put,export,blob=x['out'],x['put'],x['export'],x['blob']
for o,n,a,b in((O['ski'],'ski',.8,.20),(bar,'bars',.9,.22)):export(o,n,a);export(o,n+'_lo',b)
q16=lambda P:put(np.round(P*8192).astype(np.int16));q8=lambda N:put(np.round(nrm(N)*127).astype(np.int8));u8=lambda a:put(np.round(np.clip(a,0,1)*255).astype(np.uint8))
for sx in('male','female'):
    z=Z[sx];s=sx[0]
    for l in('hi','lo'):
        P=z[f'{l}_P'];n=len(P);A=np.ones(n)
        for k in('body','top'):
            o,u=R[(sx,l,k)];a=np.empty(len(u)*4,np.float32);o.data.color_attributes['AO'].data.foreach_get('color',a);A[u]=a.reshape(-1,4)[:,0]
        w=np.round(z[f'{l}_W']*255).astype(int);w[:,0]+=255-w.sum(1)
        out[f'rider_{s}'+('' if l=='hi' else '_lo')]=dict(n=n,p=q16(P),nr=q8(z[f'{l}_N']),uv=put(np.round(np.clip(z[f'{l}_U'],0,1)*65535).astype(np.uint16)),pu=put(np.round(np.clip(z[f'{l}_Q'],-1.9,1.9)*16384).astype(np.int16)),ao=u8(A),pt=put(z[f'{l}_T'].astype(np.uint8)),si=put(z[f'{l}_I'].astype(np.uint8)),sw=put(w.astype(np.uint8)),ix=put(z[f'{l}_F'].astype(np.uint16).ravel()),k='skin');print(sx,l,n,'AO medio',A.mean().round(2))
        for h in('hair','tail'):
            if f'{h}_{l}_P' not in z:continue
            g=lambda k:z[f'{h}_{l}_{k}'];out[f'{h}_{s}'+('' if l=='hi' else '_lo')]=dict(n=len(g('P')),p=q16(g('P')),nr=q8(g('N')),tg=q8(g('G')),uv=u8(g('U')),ra=u8(np.stack([g('R'),g('A')],1)),ix=put(g('F').astype(np.uint16).ravel()),k='hair')
    # montura: se corta por el centro, se refleja y se simplifica
    o=t1.add('gf_'+s,z['gf_P0'],z['gf_F0']);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(-1,0,0),clear_outer=True);bm.to_mesh(o.data);bm.free();mi=o.modifiers.new('m','MIRROR');mi.use_axis=(True,False,False);mi.merge_threshold=.0004
    for l,r in(('hi',.16),('lo',.03)):
        de=o.modifiers.get('d') or o.modifiers.new('d','DECIMATE');de.ratio=r;de.use_collapse_triangulate=True;dg=bpy.context.evaluated_depsgraph_get();dg.update();me=o.evaluated_get(dg).to_mesh();me.calc_loop_triangles();V=np.array([(v.co.x,v.co.z,-v.co.y) for v in me.vertices]);N=np.array([(v.normal.x,v.normal.z,-v.normal.y) for v in me.vertices]);F=np.array([t.vertices[:] for t in me.loop_triangles]);c=V[F];fn=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]);vol=np.sum(c[:,0]*np.cross(c[:,1],c[:,2]))
        if vol<0:F=F[:,::-1]
        fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V);[np.add.at(N,F[:,i],fn) for i in range(3)];ROT=z['gf_pose'];out['gf_'+s+('' if l=='hi' else '_lo')]=dict(n=len(V),p=q16(V@ROT.T+z['gf_o']),nr=q8(N@ROT.T),ix=put(F.astype(np.uint16).ravel()),k='solid');print('montura',s,l,len(V),len(F));o.evaluated_get(dg).to_mesh_clear()
    out['gl_'+s]=dict(n=len(z['gl_P']),p=q16(z['gl_P']),nr=q8(z['gl_N']),ix=put(z['gl_F'].astype(np.uint16).ravel()),k='solid')
    if 'cap_P' in z:out['cap_'+s]=dict(n=len(z['cap_P']),p=q16(z['cap_P']),nr=q8(z['cap_N']),z=u8(z['cap_Z']),ix=put(z['cap_F'].astype(np.uint16).ravel()),k='solid')
js='// Moto y corredores (hum/final2.py): posiciones, normales, UV, oclusión, pesos de huesos, pelo y accesorios. Cuerpo base: MakeHuman, CC0\nexport const META='+json.dumps(out)+';\nexport const JOINTS='+json.dumps(JS)+';\nexport const DATA="'+base64.b64encode(bytes(blob)).decode()+'";\n'
open('/home/claude/pc/site/src/model.js','w').write(js);print(len(js)/1e6,'MB')

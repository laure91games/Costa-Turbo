# tres niveles de detalle por pieza con sus huesos, UV y zona de tela -> lod.pkl
import bpy,pickle,numpy as np
D=pickle.load(open('/home/claude/pc/playa/piezas.pkl','rb'));HU=D['HU'];O={}
TA={'c':(2700,820,250),'h':(1500,420,130),'v':(3700,1150,340)}
for p in D['P']:
    V,W,F,FT,g=p['V'],p['W'],p['F'],p['FT'],p['g'];us=np.unique(F);re=np.full(len(V),-1);re[us]=np.arange(len(us));V,W,g=V[us],W[us],np.asarray(g)[us];F=re[F];car=p['car']
    # suelda por posición para que el recorte no abra grietas en las costuras de la textura
    _,i,inv=np.unique(np.round(V/2e-5).astype(np.int64),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();V,W,g=V[i],W[i],g[i];F=inv[F];ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0]);F,FT,car=F[ok],FT[ok],car[ok];O[p['n']]=[];F0,FT0=F,FT
    for nl,ta in enumerate(TA[p['n'][0]]):
        if nl==2 or nl==1 and car.sum()>700 and 'Party' not in p['n']:F,FT=F0[~car],FT0[~car]
        bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('m');me.from_pydata(V.tolist(),[],F.tolist());me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));bad=len(me.polygons)!=len(F);u=me.uv_layers.new(name='u');u.data.foreach_set('uv',FT.reshape(-1).astype(np.float32));o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o
        for k,b in enumerate(HU):
            vg=o.vertex_groups.new(name=b);w=W[:,k]
            for v in np.where(w>.004)[0]:vg.add([int(v)],float(w[v]),'REPLACE')
        vg=o.vertex_groups.new(name='g');[vg.add([int(v)],float(g[v]),'REPLACE') for v in np.where(g>.004)[0]]
        # manos, dedos y cara interior sobran más que la silueta
        md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,ta/len(F));md.use_collapse_triangulate=True
        m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();n=len(m.vertices);P=np.empty(n*3);m.vertices.foreach_get('co',P);P=P.reshape(-1,3);f=np.array([q.vertices[:] for q in m.polygons]);uv=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2);w=np.zeros((n,len(HU)+1))
        for v in m.vertices:
            for q in v.groups:w[v.index,q.group]=q.weight
        O[p['n']].append((P,f,uv,w[:,:-1]/np.maximum(w[:,:-1].sum(1,keepdims=True),1e-6),w[:,-1]))
    print(p['n'],len(F),[len(x[1]) for x in O[p['n']]],bad)
pickle.dump(O,open('/home/claude/pc/playa/lod.pkl','wb'))

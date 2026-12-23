import bpy,bmesh,math,sys,numpy as np
from mathutils import Vector
from skimage import measure
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def B(p): return (p[0],-p[2],p[1])     # juego (X,Y arriba,Z proa) -> Blender
mats={}
def mat(n,c,r=.5,m=0,coat=0):
    k=bpy.data.materials.new(n);k.use_nodes=True;b=[x for x in k.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    b.inputs['Coat Weight'].default_value=coat;mats[n]=k;return k
mat('paint',(.75,.76,.77),.28,0,1);mat('gel',(.012,.013,.015),.22,0,.6);mat('rubber',(.018,.018,.019),.62);mat('mat',(.03,.031,.033),.9)
mat('seat',(.028,.028,.03),.55);mat('seatside',(.5,.07,.02),.5);mat('metal',(.55,.56,.58),.3,1);mat('gloss',(.006,.007,.008),.06,0,1);mat('glass',(.02,.03,.04),.04,.0,1);mat('grip',(.015,.015,.015),.8);mat('light',(.9,.03,.01),.2);mat('white',(.8,.8,.78),.4,0,.5)
def obj(name,V,F,fm,mlist,sub=0,crease=None,smooth=True,coll=None):
    me=bpy.data.meshes.new(name);me.from_pydata([B(v) for v in V],[],F);me.update()
    for m in mlist: me.materials.append(mats[m])
    for p,i in zip(me.polygons,fm): p.material_index=i;p.use_smooth=smooth
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if crease:
        cl=bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
        bm.verts.ensure_lookup_table()
        for e in bm.edges:
            c=crease.get(tuple(sorted((e.verts[0].index,e.verts[1].index))));
            if c: e[cl]=c
    bm.to_mesh(me);bm.free()
    if sub:
        s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def interp(tab,z):
    T=np.array(tab,float);from scipy.interpolate import PchipInterpolator as P
    return P(T[:,0],T[:,1])(np.clip(z,T[0,0],T[-1,0]))
# ---------- casco y cubierta: caja de control + subdivisión ----------
Z=np.array([-1.62,-1.56,-1.38,-1.14,-1.04,-.80,-.50,-.20,.08,.28,.42,.60,.82,1.04,1.26,1.46,1.62,1.72])
yk=[(-1.62,-.22),(-1.,-.27),(0,-.29),(.6,-.25),(1.,-.12),(1.35,.10),(1.6,.33),(1.72,.47)]
xc=[(-1.62,.45),(-1.,.47),(0,.475),(.6,.42),(1.,.31),(1.35,.18),(1.6,.075),(1.72,.03)]
yc=[(-1.62,.00),(-1.,-.03),(0,-.02),(.6,.04),(1.,.14),(1.35,.28),(1.6,.42),(1.72,.50)]
xg=[(-1.62,.50),(-1.4,.565),(-.8,.60),(0,.61),(.5,.59),(.9,.52),(1.25,.41),(1.5,.295),(1.64,.20),(1.72,.10)]
yg=[(-1.62,.25),(-1.,.27),(0,.33),(.6,.42),(1.1,.485),(1.5,.525),(1.72,.535)]
yf=[(-1.62,.275),(-1.2,.275),(-1.,.20),(-.5,.205),(.1,.25),(.3,.33),(.5,.5)]
ws=[(-1.62,.40),(-1.2,.36),(-1.02,.25),(-.6,.215),(-.2,.205),(.2,.235),(.42,.30),(.8,.335),(1.2,.27),(1.5,.18),(1.72,.07)]
yt=[(-1.62,.285),(-1.2,.30),(-1.06,.56),(-.85,.64),(-.4,.62),(0,.66),(.25,.80),(.42,.905),(.62,.90),(.85,.865),(1.1,.81),(1.35,.745),(1.55,.675),(1.72,.585)]
hood=[(-1.62,0),(.08,0),(.42,.75),(.6,1),(1.72,1)]
f=lambda t:interp(t,Z)
yk,xc,yc,xg,yg,yf,ws,yt,hd=map(f,(yk,xc,yc,xg,yg,yf,ws,yt,hood))
def L(a,b,t): return a+(b-a)*t
rows=[]
for i,z in enumerate(Z):
    r=[(0,yk[i]),(xc[i]*.52,L(yk[i],yc[i],.46)),(xc[i],yc[i]),(L(xc[i],xg[i],.62),L(yc[i],yg[i],.45)),(xg[i],yg[i]-.035),(xg[i]+.012*min(1,xg[i]/.2),yg[i]+.01),(xg[i]-.02*min(1,xg[i]/.2),yg[i]+.045)]
    gi=(xg[i]-.075*min(1,xg[i]/.3),yg[i]+.05); sh=(ws[i],yt[i]-.07-.03*hd[i]); top=yt[i]
    w=[gi,(gi[0]-.03,yf[i]),(ws[i]+.05,yf[i]),(ws[i]+.012,L(yf[i],top,.35)),(ws[i]*.98,top-.09),(ws[i]*.72,top-.012),(0,top)]
    # capó: talud con línea de carácter
    h=[gi,(L(gi[0],ws[i],.30),L(gi[1],top,.12)),(L(gi[0],ws[i],.62),L(gi[1],top,.32)),(L(gi[0],ws[i],.93),L(gi[1],top,.68)),(ws[i]*.93,top-.045),(ws[i]*.55,top-.012),(0,top+.004)]
    if z<-1.16: w=[gi,(gi[0]-.03,yf[i]+.01),(ws[i]+.02,yf[i]+.008),(ws[i]-.02,yf[i]+.012),(ws[i]*.8,top),(ws[i]*.5,top),(0,top)]
    r+=[(L(a[0],b[0],hd[i]),L(a[1],b[1],hd[i])) for a,b in zip(w,h)]
    # popa vertical
    rows.append([(x,y,z) for x,y in r])
K=len(rows[0]);V=[];idx={}
for i,r in enumerate(rows):
    for j,(x,y,z) in enumerate(r):
        for s in(1,-1):
            if x==0 and s<0: idx[i,j,-1]=idx[i,j,1];continue
            idx[i,j,s]=len(V);V.append((x*s,y,z))
F=[];fm=[];ML=['gel','rubber','mat','paint','gloss']
cr={}
def C(a,b,c): cr[tuple(sorted((a,b)))]=c
for i in range(len(Z)-1):
    for j in range(K-1):
        for s in(1,-1):
            q=[idx[i,j,s],idx[i+1,j,s],idx[i+1,j+1,s],idx[i,j+1,s]]
            q2=[];[q2.append(a) for a in q if a not in q2]
            F.append(q2)
            zz=(Z[i]+Z[i+1])/2
            m=0 if j<2 else 3 if j==2 or j==3 else 1 if j in(4,5) else 3
            if j==6: m=2 if zz<.35 else 3
            if j in(7,8): m=2 if zz<.28 else 3
            if j>=9 and zz<-1.1: m=2
            if j in(8,) and .50<zz<1.05: m=4      # toma de aire
            if j==6 and zz>.6: m=3
            fm.append(m)
    for j,c in((2,.75),(4,.7),(5,.35),(6,.6),(7,.55 if Z[i]<.28 else .15),(8,.6 if Z[i]<.28 else .75),(9,.0 if Z[i]<.28 else .75),(11,.25 if Z[i]<.3 else .8)):
        if c:
            for s in(1,-1): C(idx[i,j,s],idx[i+1,j,s],c)
# tapas
for e in(0,len(Z)-1):
    for j in range(K-1):
        a=[idx[e,j,1],idx[e,j+1,1],idx[e,j+1,-1],idx[e,j,-1]];b=[];[b.append(x) for x in a if x not in b]
        if len(b)>2: F.append(b);fm.append(0 if e==0 else 1)
        for s in(1,-1): C(idx[e,j,s],idx[e,j+1,s],.8)
hull=obj('hull',V,F,fm,ML,3,cr)
# ---------- piezas auxiliares ----------
def loft(name,secs,ml,mf,sub=2,cre=None,cap=True):
    n=len(secs[0]);V=[p for s in secs for p in s];F=[];fm=[];cr={}
    for i in range(len(secs)-1):
        for j in range(n):
            k=(j+1)%n;F.append([i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j]);fm.append(mf(i,j))
            if cre and cre(i,j): cr[tuple(sorted((i*n+j,(i+1)*n+j)))]=cre(i,j)
    if cap: F+= [list(range(n)),[(len(secs)-1)*n+j for j in range(n)]];fm+=[mf(0,0),mf(len(secs)-2,0)]
    return obj(name,V,F,fm,ml,sub,cr)
# asiento de dos alturas
sz=[-1.02,-.99,-.86,-.66,-.56,-.50,-.36,-.16,.04,.18,.27,.30]
top=[.70,.80,.835,.835,.83,.785,.757,.76,.80,.86,.90,.88];wd=[.17,.19,.20,.205,.205,.20,.19,.175,.16,.15,.13,.11]
S=[]
for z,t,w in zip(sz,top,wd):
    lo=.56 if z<.1 else .68
    S.append([(w*.6,t,z),(w*.93,t-.018,z),(w*1.02,t-.075,z),(w*1.05,lo+.05,z),(w*.98,lo,z),(-w*.98,lo,z),(-w*1.05,lo+.05,z),(-w*1.02,t-.075,z),(-w*.93,t-.018,z),(-w*.6,t,z)])
seat=loft('seat',S,['seat','seatside'],lambda i,j:0 if j in(0,8,9) else 1,3,lambda i,j:.55 if j in(2,7) else .3 if j in (1,8) else 0)
def cyl(name,a,b,r,m,seg=20,r2=None,bev=0):
    a,b=Vector(B(a)),Vector(B(b));bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r2 if r2 is not None else r,depth=(b-a).length,location=(a+b)/2,rotation=(b-a).to_track_quat('Z','Y').to_euler())
    o=bpy.context.object;o.name=name;o.data.materials.append(mats[m])
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    if bev:
        q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3
    return o
def box(name,c,s,m,bev=.01,rot=(0,0,0),sub=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=B(c),rotation=(rot[0],-rot[2],rot[1]));o=bpy.context.object;o.name=name;o.scale=(s[0],s[2],s[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mats[m])
    q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=4
    for p in o.data.polygons:p.use_smooth=True
    return o
def tube(name,pts,r,m,res=10):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;cu.resolution_u=res;cu.use_fill_caps=True
    s=cu.splines.new('NURBS');s.points.add(len(pts)-1);s.use_endpoint_u=True;s.order_u=4
    for p,q in zip(s.points,pts):p.co=(*B(q),1)
    cu.materials.append(mats[m]);o=bpy.data.objects.new(name,cu);sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;[x.select_set(False) for x in bpy.data.objects];o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.object
    for p in o.data.polygons:p.use_smooth=True
    return o
fixed=[hull,seat]
fixed.append(cyl('noz',(0,-.10,-1.60),(0,-.08,-1.80),.115,'metal',32,.085,.008));fixed.append(cyl('noz2',(0,-.08,-1.78),(0,-.075,-1.90),.10,'gel',32,.082,.01));fixed.append(cyl('nozi',(0,-.08,-1.86),(0,-.077,-1.905),.066,'gloss',24))
fixed.append(box('plate',(0,-.235,-1.45),(.46,.025,.5),'gel',.01))
for s in(1,-1):
    fixed.append(box('sponson',(s*.50,.02,-1.12),(.075,.12,.80),'rubber',.03,(0,0,s*-.18)))
    fixed.append(tube('grab',[(s*.0,.66,-1.13),(s*.12,.665,-1.13),(s*.17,.65,-1.10),(s*.185,.60,-1.03)],.015,'rubber'))
    # espejos
    fixed.append(tube('marm',[(s*.27,.86,.70),(s*.33,.93,.68),(s*.40,.965,.64)],.017,'gel'))
    m=loft('mirror',[[(s*.43+ .095*math.cos(a)*q*(1.15 if math.cos(a)*s>0 else .95),.985+.052*math.sin(a)*q,z) for a in np.linspace(0,2*math.pi,12,endpoint=False)] for z,q in((.585,.96),(.59,1),(.63,.95),(.68,.6),(.70,.15))],['paint','glass'],lambda i,j:0,2,None)
    fixed.append(m);fixed.append(loft('mglass',[[(s*.43+.088*math.cos(a)*q,.985+.045*math.sin(a)*q,z) for a in np.linspace(0,2*math.pi,16,endpoint=False)] for z,q in((.5835,.2),(.583,.95),(.587,1))],['glass'],lambda i,j:0,1))
    # lamas de ventilación
    for k in range(9): fixed.append(box('rib',(s*.395,.222+.0045*k,-.86+.12*k),(.17,.012,.018),'rubber',.004))
fixed.append(tube('hook',[(.0,.47,1.62),(.0,.43,1.74),(.0,.52,1.79),(.0,.555,1.70)],.013,'metal'))

# popa: alfombrilla en espiga, estribo, luces, placa, pala de la tobera y cinchas
for s in(1,-1):
    for k in range(6): fixed.append(box('esp',(s*(.055+.062*k),.312,-1.36+.012*k),(.034,.010,.27),'rubber',.004,(0,s*.42,0)))
    fixed.append(box('led',(s*.36,.205,-1.628),(.17,.022,.012),'light',.005));fixed.append(box('ledm',(s*.36,.205,-1.622),(.20,.045,.012),'gloss',.008))
    fixed.append(tube('asa',[(s*.20,.335,-1.52),(s*.20,.385,-1.50),(s*.33,.385,-1.50),(s*.33,.335,-1.52)],.012,'metal'))
    fixed.append(box('brazo',(s*.115,-.06,-1.80),(.018,.05,.26),'metal',.006));fixed.append(cyl('eje',(s*.10,-.05,-1.72),(s*.13,-.05,-1.72),.022,'gel',16,None,.003))
    fixed.append(box('trim',(s*.30,-.10,-1.66),(.20,.018,.14),'metal',.005,(-.12,0,0)))
    for k in range(4): fixed.append(cyl('torn',(s*(.10+.115*k),.125,-1.618),(s*(.10+.115*k),.125,-1.632),.011,'metal',12,None,.002))
    fixed.append(tube('costura',[(s*.135,.838,-.98),(s*.150,.840,-.80),(s*.152,.838,-.60),(s*.145,.790,-.50),(s*.135,.765,-.34),(s*.122,.768,-.14),(s*.108,.812,.06),(s*.090,.872,.20)],.0035,'white'))
fixed.append(box('placa',(0,.13,-1.622),(.42,.12,.014),'gloss',.01));fixed.append(box('pala',(0,.055,-1.84),(.23,.018,.20),'gel',.008,(.25,0,0)))
fixed.append(tube('estribo',[(-.20,-.13,-1.64),(-.20,-.20,-1.74),(.20,-.20,-1.74),(.20,-.13,-1.64)],.014,'metal'));fixed.append(box('peld',(0,-.198,-1.74),(.36,.018,.055),'rubber',.006))
fixed.append(box('cincha',(0,.842,-.575),(.40,.010,.045),'rubber',.004));fixed.append(box('logo',(0,.72,-1.028),(.20,.045,.012),'white',.005,(.12,0,0)))
for k in range(5): fixed.append(box('nerv',(0,.838-.0005*k,-.92+.062*k),(.25,.007,.012),'rubber',.003))
# pantalla / parabrisas bajo
S=[]
for z,y,w in((.50,.955,.20),(.58,1.02,.185),(.62,1.035,.17)):
    S.append([(w*math.sin(a),y-.09*(1-math.cos(a)),z+.13*math.cos(a)) for a in np.linspace(-1.25,1.25,14)])
ws_=[p for s in S for p in s];n=14;FF=[[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j] for i in range(2) for j in range(n-1)]
o=obj('screen',ws_,FF,[0]*len(FF),['gloss'],2);q=o.modifiers.new('so','SOLIDIFY');q.thickness=.008;fixed.append(o)
# ---------- manillar (pivota) ----------
bars=[]
bars.append(tube('bar',[(-.38,1.045,.40),(-.28,1.045,.415),(-.18,1.03,.45),(-.10,.995,.47),(0,.99,.47),(.10,.995,.47),(.18,1.03,.45),(.28,1.045,.415),(.38,1.045,.40)],.0125,'metal'))
S=[]
for z,y,w,h in((.375,.985,.05,.02),(.385,.985,.075,.045),(.43,.99,.095,.06),(.49,.985,.10,.06),(.54,.965,.085,.05),(.56,.955,.05,.025)): S.append([(w*math.copysign(abs(math.cos(a))**.6,math.cos(a)),y+h*math.copysign(abs(math.sin(a))**.6,math.sin(a)),z) for a in np.linspace(0,2*math.pi,12,endpoint=False)])
bars.append(loft('pod',S,['gel'],lambda i,j:0,2));bars.append(cyl('stem',(0,.80,.50),(0,.97,.47),.045,'rubber',20))
bars.append(box('dash',(0,1.037,.425),(.115,.012,.07),'gloss',.006,(.62,0,0)))
for s in(1,-1):
    a=np.array((s*.275,1.045,.4155));b=np.array((s*.385,1.045,.3992));bars.append(cyl('grip',a,b,.0175,'grip',20,None,.003));bars.append(cyl('gend',b,b+np.array((s*.012,0,-.002)),.023,'grip',20,None,.004))
    for t in np.linspace(.08,.92,9):
        c=a+(b-a)*t;bars.append(cyl('gr',c-np.array((.003,0,0)),c+np.array((.003,0,0)),.0195,'grip',16))
    bars.append(box('clamp',(s*.255,1.045,.418),(.03,.045,.045),'gel',.008));bars.append(tube('lever',[(s*.255,1.04,.435),(s*.29,1.035,.475),(s*.34,1.03,.475),(s*.375,1.03,.465)],.0065,'gel'))
def join(L,name):
    [x.select_set(False) for x in bpy.data.objects]
    for o in L:
        bpy.context.view_layer.objects.active=o;o.select_set(True)
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.join();o=bpy.context.object;o.name=name;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);return o
ski=join(fixed,'ski');bar=join(bars,'bars')
# UV de la decoración: perfiles izquierdo/derecho y vista superior
uv=ski.data.uv_layers.new(name='UVMap') if not ski.data.uv_layers else ski.data.uv_layers[0]
while len(ski.data.uv_layers)>1: ski.data.uv_layers.remove(ski.data.uv_layers[-1])
uv=ski.data.uv_layers[0]
for p in ski.data.polygons:
    n=p.normal;c=p.center;gx,gy,gz=c.x,c.z,-c.y
    topv=n.z>.62 and gz>.15 and gy>.5
    for li in p.loop_indices:
        v=ski.data.vertices[ski.data.loops[li].vertex_index].co;x,y,z=v.x,v.z,-v.y;u=(z+1.7)/3.5
        uv.data[li].uv=(u,(x+.65)/1.3/3+2/3) if topv else (u,min(max((y+.35)/1.4,0),1)/3+(1/3 if gx<0 else 0))
# ---------- piloto por campos de distancia ----------
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def cap(P,a,b,ra,rb):
    a,b=np.array(a),np.array(b);ba=b-a;h=np.clip(((P-a)@ba)/(ba@ba),0,1);return np.linalg.norm(P-a-h[...,None]*ba,axis=-1)-(ra+(rb-ra)*h)
def ell(P,c,r,pitch=0):
    q=P-np.array(c);cs,sn=math.cos(pitch),math.sin(pitch);q=np.stack([q[...,0],q[...,1]*cs+q[...,2]*sn,-q[...,1]*sn+q[...,2]*cs],-1);r=np.array(r);k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/r**2,axis=-1);return k0*(k0-1)/np.maximum(k1,1e-6)
def grid(lo,hi,h):
    ax=[np.arange(l,u,h) for l,u in zip(lo,hi)];return np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32)
def n3(P,f,s):
    q=P*f;return (np.sin(q[...,0]*1.7+s+1.3*np.sin(q[...,1]*1.1+s))+np.sin(q[...,1]*1.9+s*2+1.2*np.sin(q[...,2]*1.3))+np.sin(q[...,2]*1.6+s*3+1.1*np.sin(q[...,0]*1.2)))/3
def torso(P):
    d=ell(P,(0,.895,-.235),(.172,.125,.150),.25);d=smin(d,ell(P,(0,1.05,-.155),(.142,.14,.112),.42),.09);d=smin(d,ell(P,(0,1.265,-.045),(.178,.175,.122),.42),.09)
    for s in(1,-1):
        d=smin(d,ell(P,(s*.085,1.30,.055),(.085,.075,.05),.42),.05);d=smin(d,ell(P,(s*.10,1.33,-.125),(.09,.11,.05),.42),.06)
        d=smin(d,cap(P,(s*.03,1.45,.055),(s*.17,1.405,.03),.05,.055),.05)
    return smin(d,cap(P,(0,1.42,.05),(0,1.53,.105),.063,.058),.04)
J=dict(sh=(.195,1.395,.045),el=(.352,1.175,.085),wr=(.342,1.075,.335),hp=(.10,.885,-.20),kn=(.285,.845,.185),an=(.375,.405,-.03))
def body(P):
    d=torso(P)
    for s in(1,-1):
        m=lambda p:(p[0]*s,p[1],p[2]);sh,el,wr,hp,kn,an=[np.array(m(J[k])) for k in('sh','el','wr','hp','kn','an')]
        a=smin(cap(P,sh,el,.060,.043),ell(P,sh+np.array((s*.012,-.02,.0)),(.066,.075,.066)),.04);a=smin(a,cap(P,sh+(el-sh)*.25+np.array((0,.01,.028)),sh+(el-sh)*.75+np.array((0,.0,.02)),.036,.034),.03)
        fm=el+(wr-el)*.3;a=smin(a,cap(P,el,fm,.043,.048),.03);a=smin(a,cap(P,fm,wr,.048,.030),.03)
        q=np.linalg.norm(P-el,axis=-1);a=a+.0032*np.sin((P@(wr-el))*230)*np.exp(-(q/.075)**2)
        d=smin(d,a,.045)
        k=np.array((s*.03,-.055,.0));l=smin(cap(P,hp,kn,.095,.064),ell(P,hp+(kn-hp)*.45+np.array((s*.02,.015,0)),(.088,.082,.14)),.05)
        l=smin(l,ell(P,kn+np.array((0,.012,.012)),(.062,.062,.055)),.03);cf=kn+(an-kn)*.32+np.array((0,.0,-.028));l=smin(l,cap(P,kn,an,.056,.038),.035);l=smin(l,cap(P,cf,kn+(an-kn)*.72,.050,.034),.05)
        q=np.linalg.norm(P-kn-np.array((0,-.03,-.04)),axis=-1);l=l+.004*np.sin((P@(an-kn))*120)*np.exp(-(q/.09)**2)
        q=np.linalg.norm(P-hp-np.array((s*.03,.04,.06)),axis=-1);l=l+.004*np.sin((P@(kn-hp))*105+P[...,0]*30)*np.exp(-(q/.11)**2)
        d=smin(d,l,.05)
        # botas
        b=smin(cap(P,an+np.array((0,.10,0)),an+np.array((0,-.03,-.015)),.052,.05),cap(P,an+np.array((0,-.045,.01)),an+np.array((s*.03,-.062,.17)),.047,.036),.04);b=np.maximum(b,-(P[...,1]-(.302+.0)))
        d=smin(d,b,.006)
        # guantes cerrados sobre el puño
        g0=np.array((s*.332,1.045,.407));ax=np.array((s*.99,0,-.148));h=ell(P,g0+np.array((0,.022,-.036)),(.046,.026,.045),-.3)
        h=smin(h,cap(P,wr+(el-wr)*.12,g0+np.array((0,.02,-.05)),.036,.032),.02)
        for f in range(4):
            c=g0+ax*(-.034+.0225*f);th=np.linspace(2.5,-1.6,6);pt=[c+np.array((0,math.sin(t)*.030,math.cos(t)*.030)) for t in th]
            for u,v in zip(pt[:-1],pt[1:]): h=smin(h,cap(P,u,v,.0118,.0112),.005)
        t0=g0+np.array((-s*.036,.012,-.03));h=smin(h,cap(P,t0,g0+np.array((-s*.040,-.022,.004)),.0135,.012),.008)
        d=smin(d,h,.008)
    return d+.0016*n3(P,38,1.)+.0009*n3(P,85,4.)
def axis(P): # coordenada a lo largo del tronco
    a=np.array((0,.90,-.23));u=np.array((0,.55,.29));u/=np.linalg.norm(u);return (P-a)@u
def vest(P):
    t=torso(P);s=axis(P);d=t-.036
    d=np.maximum(d,-(t-.004));d=np.maximum(d,-(s-.075));d=np.maximum(d,s-.555)
    for q in(1,-1):
        d=-smin(-d,-(-cap(P,(q*.17,1.375,.03),(q*.40,1.30,.06),.088,.12)),.018) if False else np.maximum(d,-cap(P,(q*.175,1.375,.03),(q*.42,1.28,.06),.084,.13))
    d=np.maximum(d,-ell(P,(0,1.50,.115),(.105,.10,.105),.4))
    for c in(.17,.27,.37): d=d+.0075*np.exp(-((s-c)/.0065)**2)
    d=d+.007*np.exp(-(P[...,0]/.005)**2)*(P[...,2]>-.05)
    for c in(.135,.225,.32):
        w=np.abs(s-c);st=np.maximum(t-.0415,w-.0135);d=np.minimum(d,np.maximum(st,-(t-.03)))
        bk=ell(P,(0,0,0),(1,1,1))*0+1
    return d+.0010*n3(P,30,2.)
HC=np.array((0,1.655,.165))
def rotH(P,p=.10): q=P-HC;c,s=math.cos(p),math.sin(p);return np.stack([q[...,0],q[...,1]*c+q[...,2]*s,-q[...,1]*s+q[...,2]*c],-1)
def helmet(P):
    q=rotH(P);Z0=np.zeros(3);d=ell(q,(0,.012,-.012),(.126,.142,.152));ch=cap(q,(-.06,-.085,.085),(.06,-.085,.085),.05,.05);ch=smin(ch,ell(q,(0,-.088,.145),(.055,.034,.045)),.03);ch=smin(ch,cap(q,(-.098,-.07,.03),(-.055,-.086,.10),.044,.042),.03);ch=smin(ch,cap(q,(.098,-.07,.03),(.055,-.086,.10),.044,.042),.03);d=smin(d,ch,.03)
    port=np.maximum(np.maximum(np.abs(q[...,1]-.004)-.05-.12*np.clip(q[...,2]-.1,0,1),np.abs(q[...,0])-.112),-(q[...,2]-.035));d=np.maximum(d,-(port-.0))
    d=np.maximum(d,-ell(q,(0,.0,-.012),(.108,.122,.130)));d=np.maximum(d,-(q[...,1]+.128))
    r=np.maximum(np.abs(np.abs(q[...,0])-.055)-.004,ell(q,(0,.012,-.012),(.128,.146,.156)));d=smin(d,r+.001,.012)
    # rejilla mentonera
    g=np.maximum(np.maximum(np.abs(q[...,0])-.030,np.abs(q[...,1]+.09)-.014),-(q[...,2]-.165));d=np.maximum(d,-g);return d
def peak(P):
    q=rotH(P);z=q[...,2];y=.098+.055*np.sin(np.clip((z-.02)/.24,0,1)*1.9)+.0-.9*q[...,0]**2;w=.105-.05*np.clip((z-.05)/.2,0,1)**2;d=np.maximum(np.abs(q[...,1]-y)-.0045,np.maximum(np.abs(q[...,0])-w,np.maximum(z-.235,-(z-.045))));return d-.003
def gog(P):
    q=rotH(P);r=np.sqrt(q[...,0]**2+(q[...,2]+.02)**2);d=np.maximum(np.abs(r-.142)-.010,np.maximum(np.abs(q[...,1]-.004)-.052,np.abs(q[...,0])-.098));d=np.maximum(d,-(q[...,2]));ins=np.maximum(np.abs(q[...,1]-.004)-.036,np.abs(q[...,0])-.082);return np.maximum(d,-np.maximum(ins,-(r-.143))),np.maximum(np.maximum(np.abs(r-.1445)-.0025,ins-.004),-q[...,2])
def face(P):
    q=rotH(P);return ell(q,(0,-.005,0),(.088,.115,.105))
def mc(fn,lo,hi,h,name,ratio,cf):
    G=grid(lo,hi,h);D=fn(G);v,fa,_,_=measure.marching_cubes(D,0,spacing=(h,)*3);v=v+np.array(lo)
    me=bpy.data.meshes.new(name);me.from_pydata([B(p) for p in v],[],[tuple(int(k) for k in f[::-1]) for f in fa]);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    s=o.modifiers.new('sm','SMOOTH');s.factor=.5;s.iterations=2;s=o.modifiers.new('d','DECIMATE');s.ratio=ratio
    [x.select_set(False) for x in bpy.data.objects];o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o=bpy.context.object
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    for p in o.data.polygons:p.use_smooth=True
    a=o.data.color_attributes.new('Zone','FLOAT_COLOR','POINT');co=np.array([(q.co.x,q.co.z,-q.co.y) for q in o.data.vertices]);a.data.foreach_set('color',np.concatenate([cf(co),np.ones((len(co),1))],1).astype(np.float32).ravel());print(name,len(o.data.vertices),len(o.data.polygons));return o
# zonas: R=color primario, G=claro, B=brillo
mn=lambda *a:np.minimum.reduce(np.broadcast_arrays(*a));mx=lambda *a:np.maximum.reduce(np.broadcast_arrays(*a))
def cbody(p):
    x=np.abs(p[:,0]);y=p[:,1];z=np.full((len(p),3),-1.);q=np.stack([x,y,p[:,2]],1)
    sh,el,hp,kn=[np.array(J[k]) for k in('sh','el','hp','kn')];t=((q-sh)@(el-sh))/((el-sh)@(el-sh));t2=((q-hp)@(kn-hp))/((kn-hp)@(kn-hp))
    arm=mn((t-.16)*.28,(.82-t)*.28,(x-.17)*2,(y-1.03)*2);side=x-(.10+.185*t2)-.045;leg=mn(side,(t2-.15)*.43,(.92-t2)*.43,(1.0-y)*2,(y-.70)*2)
    z[:,0]=mx(arm,leg);z[:,1]=mx(mn(.012-np.abs((t-.82)*.28),x-.17,y-1.05),mn(.006-np.abs(side),(t2-.15)*.43,(.92-t2)*.43,y-.7));z[:,2]=mx(.075-np.linalg.norm(q-np.array((.332,1.05,.39)),axis=1),.47-y);return z
def cvest(p):
    z=np.full((len(p),3),-1.);s=axis(p);t=torso(p);b=mx(*[.0150-np.abs(s-c) for c in(.135,.225,.32)])
    z[:,2]=mx(b,.02-t);z[:,0]=.142-np.abs(p[:,0]);z[:,1]=mn(.010-np.abs(np.abs(p[:,0])-.135),s-.36);return z
def chel(p):
    q=rotH(p);z=np.full((len(p),3),-1.);x=np.abs(q[:,0]);y=q[:,1]
    z[:,0]=mx(mn(.050-x,y-.02),mn(-.045+.35*(q[:,2]-.02)-y,x-.02));z[:,1]=mx(mn(.012-np.abs(x-.068),y),.007-np.abs(-.045+.35*(q[:,2]-.02)-y+.018));z[:,2]=-(ell(q,(0,.0,-.012),(.114,.128,.137)));return z
H7=.0072
rb=mc(body,(-.50,.28,-.45),(.50,1.60,.50),H7,'body',.16,cbody);rv=mc(vest,(-.30,.85,-.42),(.30,1.56,.30),.0055,'vest',.22,cvest)
hl=HC-np.array((.17,.18,.20));hh=HC+np.array((.17,.24,.30));rh=mc(helmet,hl,hh,.0042,'helmet',.20,chel);rp=mc(peak,hl,hh,.004,'peak',.30,lambda p:np.tile((1.,-1,-1),(len(p),1)))
rg=mc(lambda P:gog(P)[0],hl,hh,.0035,'gog',.3,lambda p:np.tile((-1.,-1,1),(len(p),1)));rl=mc(lambda P:gog(P)[1],hl,hh,.0028,'lens',.25,lambda p:np.tile((-1.,-1,1),(len(p),1)));rf=mc(face,hl,hh,.008,'face',.4,lambda p:np.tile((-1.,-1,1),(len(p),1)))
# ---------- oclusión ambiental ----------
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.device='CPU';w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.7
allo=[ski,bar,rb,rv,rh,rp,rg,rl,rf]
for o in allo:
    if not o.data.materials:o.data.materials.append(mats['rubber'])
    a=o.data.color_attributes.new('AO','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=a
    [x.select_set(False) for x in bpy.data.objects];o.select_set(True);bpy.context.view_layer.objects.active=o
    hid=[]
    bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
print('AO ok',len(ski.data.polygons),len(bar.data.polygons))

import struct,json,base64
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/assets/ski.blend')
out={};blob=bytearray();MI={n:i for i,n in enumerate(mats)}
def put(a):
    while len(blob)%4: blob.append(0)
    o=len(blob);blob.extend(a.tobytes());return [o,a.size]
def export(o,name,ratio):
    d=o.copy();d.data=o.data.copy();sc.collection.objects.link(d)
    [x.select_set(False) for x in bpy.data.objects];d.select_set(True);bpy.context.view_layer.objects.active=d
    if ratio<1:
        m=d.modifiers.new('x','DECIMATE');m.ratio=ratio;m.use_collapse_triangulate=True;bpy.ops.object.convert(target='MESH')
    me=d.data;me.calc_loop_triangles();n=len(me.vertices);nl=len(me.loops)
    P=np.empty(n*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);P=np.stack([P[:,0],P[:,2],-P[:,1]],1)
    lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv);N=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3);N=np.stack([N[:,0],N[:,2],-N[:,1]],1)
    A=np.empty(n*4,np.float32);me.color_attributes['AO'].data.foreach_get('color',A);A=A.reshape(-1,4)[:,0]
    U=np.zeros((nl,2),np.float32)
    if me.uv_layers: u=np.empty(nl*2,np.float32);me.uv_layers[0].data.foreach_get('uv',u);U=u.reshape(-1,2)
    Zn=None
    if 'Zone' in me.color_attributes: z=np.empty(n*4,np.float32);me.color_attributes['Zone'].data.foreach_get('color',z);Zn=z.reshape(-1,4)[:,:3]
    T=np.array([t.loops for t in me.loop_triangles],np.int32);M=np.array([t.material_index for t in me.loop_triangles]);ids=[MI.get(m.name if m else 'rubber',0) for m in me.materials] or [0]
    key=np.column_stack([lv,np.round(N*40).astype(np.int32),np.round(U*4000).astype(np.int32)]);_,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();T=inv[T];v=lv[fi]
    e={'n':len(fi),'p':put(np.round(P[v]*8192).astype(np.int16)),'nr':put(np.round(N[fi]*127).astype(np.int8)),'uv':put(np.round(np.clip(U[fi],0,1)*65535).astype(np.uint16)),'ao':put(np.round(np.clip(A[v],0,1)*255).astype(np.uint8))}
    if Zn is not None: e['z']=put(np.round(np.clip(Zn[v]/.12,-1,1)*127).astype(np.int8))
    g=[];o2=np.argsort(M,kind='stable');T=T[o2];M=M[o2]
    e['ix']=put(T.astype(np.uint16 if len(fi)<65536 else np.uint32).ravel());e['w']=2 if len(fi)<65536 else 4
    for m in np.unique(M): w=np.where(M==m)[0];g.append([int(w[0]*3),int(len(w)*3),ids[m] if m<len(ids) else ids[0]])
    e['g']=g;out[name]=e;print(name,len(fi),len(T))
for o,n,a,b in((ski,'ski',.8,.20),(bar,'bars',.9,.22),(rb,'body',1,.30),(rv,'vest',.9,.22),(rh,'helmet',.9,.16),(rp,'peak',.8,.2),(rg,'gog',.8,.2),(rl,'lens',.7,.2),(rf,'face',.5,.15)): export(o,n,a);export(o,n+'_lo',b)
js='// Malla generada en Blender (assets/model.py): posiciones, normales, UV, oclusión y zonas de color cuantizadas\nexport const META='+json.dumps(out)+';\nexport const DATA="'+base64.b64encode(bytes(blob)).decode()+'";\n'
open('/home/claude/pc/site/src/model.js','w').write(js);print(len(js)/1e6,'MB',list(mats))

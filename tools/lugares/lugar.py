# Construye un lugar real: relieve, muelles, edificios, suelo, arboles y horizonte
from base import *
import sys,time,collections
from shapely.strtree import STRtree
from shapely.geometry import MultiLineString
k=sys.argv[1];c=LUG[k][0];D=carga(k);W=agua(k);d=np.load(f'd_{k}.npy').astype(float);R0=json.load(open(f'c_{k}.json'));rs=np.random.RandomState(5)
from scipy.spatial import cKDTree
td=cKDTree(np.column_stack([R0['x'],R0['z']])).query(np.column_stack([X.ravel(),Z.ravel()]),workers=2)[0].reshape(N,N)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t
def ruido(f,s,o=4):
    r=np.random.RandomState(s);v=0;a=1.
    for i in range(o):
        m=int(np.ceil(S/f*2**i))+3;g=r.rand(m,m).astype(np.float32);v=v+a*(cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)-.5);a*=.5
    return v
H0=dem(k+'5',k,X,Z,sg=1.1);nivel={'mal':0,'ner':0,'sev':1.}[k];H0=H0-nivel
B0=box(-S/2,-S/2,S/2,S/2);muros=[]   # (linea, altura superior, base)
def bordes(P,lado=1):
    G=[]
    for p in(P.geoms if hasattr(P,'geoms') else [P]):
        for r in[p.exterior,*p.interiors]:G.append(LineString(r.coords))
    u=unary_union(G).intersection(B0.buffer(-1.5));u=linemerge(u) if u.geom_type!='LineString' else u;return [g for g in(u.geoms if hasattr(u,'geoms') else [u]) if g.length>3]
sp=lambda z,a:np.where(z<0,a,0)
if k=='mal':
    q=2.1;playa=(X<-255)&(Z>-425)&(X+Z*.55<-150)&(d>-2000)
    tierra=np.maximum(q,lerp(q,np.maximum(q,H0),ss(18,60,d)))
    cerro=ss(6,16,H0);tierra=lerp(tierra,H0+ruido(38,3)*2.2*cerro,cerro)
    T=np.where(d>3.6,tierra,np.where(d>1.2,lerp(-9,q,(d-1.2)/2.4),-9.+ruido(40,4)*.8));U=np.where(d>.2,tierra,-9.+ruido(40,4)*.8)
    # playa de la Malagueta y escollera exterior
    ext=(X<-255)&(Z<420)&~((X>-330)&(Z<-430)&(d>0)&(X+350>(-Z-430)*0.12));de=np.where(d>0,np.minimum(d*.05,2.2),d*.055-.1)
    bp=ss(-250,-262,X)*ss(0,1,((X<-262)&((d<0)|(d<70))).astype(float))*((Z>-440)|(d<0));lej=cv2.distanceTransform((W.contains(Point(0,0)) and (pinta([p for p in(W.geoms if hasattr(W,'geoms') else [W]) if p.contains(Point(60,-100))])==0)).astype(np.uint8),cv2.DIST_L2,5)*S/N
    m=(lej>62)&(d<62);T=np.where(m,np.where(d>0,np.minimum(tierra,.1+d*.055),np.maximum(d*.06,-11)),T);U=np.where(m,T,U)
    puerto=[p for p in(W.geoms if hasattr(W,'geoms') else [W]) if p.contains(Point(60,-100))][0]
    for l in bordes(puerto):muros.append((l,q,0))
elif k=='sev':
    calle=np.maximum(H0,4.9);calle=lerp(4.9,calle,ss(35,150,d))
    # orilla: paseo bajo junto al agua y muro hasta la calle; al sur de San Telmo, talud con vegetacion
    P0,P1=np.array([310,424]),np.array([-207,-172]);v=P1-P0;L=np.linalg.norm(v);v=v/L;s=(X-P0[0])*v[0]+(Z-P0[1])*v[1];lado=(X-P0[0])*-v[1]+(Z-P0[1])*v[0]  # >0 orilla de Sevilla
    este=lado>0
    urb=ss(-60,-40,s)*ss(L+20,L-6,s);an=np.where(este,17.,8.)
    bajo=1.35;esc=np.where(d<an,bajo,calle);tal=np.where(d<4,.9,lerp(.9,calle,ss(3,26,d)))+ruido(14,7)*.5*ss(3,8,d)*ss(40,20,d)
    tierra=lerp(tal,esc,urb>.5);T=np.where(d>3.4,tierra,np.where(d>1.,lerp(-6,np.minimum(tierra,1.35),(d-1.)/2.4),-6+ruido(30,8)*.6));U=np.where(d>.2,np.maximum(tierra,1.),-6+ruido(30,8)*.6)
    # el terreno de la calle queda detras del muro superior
    T=np.where((urb>.5)&(d>an-3.2)&(d<an+6.2),lerp(bajo-.6,calle,ss(an+3.6,an+6.2,d)),T)
    for l in bordes(W):muros.append((l,1.35,0))
    zona=lambda a:[box(-2000,-2000,2000,2000)]
    for nm,lad,w in(('e',1,17.),('o',-1,8.)):
        g=bordes(W.buffer(w,join_style=2,mitre_limit=2))
        for l in g:
            C2=np.array(l.segmentize(6).coords);s2=(C2[:,0]-P0[0])*v[0]+(C2[:,1]-P0[1])*v[1];l2=(C2[:,0]-P0[0])*-v[1]+(C2[:,1]-P0[1])*v[0];ok=(s2>-50)&(s2<L+8)&(l2*lad>0);i=0
            while i<len(ok):
                if ok[i]:
                    j=i
                    while j+1<len(ok) and ok[j+1]:j+=1
                    if j-i>2:muros.append((LineString(C2[i:j+1]),4.95,1))
                    i=j+1
                else:i+=1
else:
    playas=[p for e in D['O'] if e[1].get('nat')=='beach' for p in polis(e,c)];pl=pinta([p.buffer(5) for p in playas]).astype(np.float32)/255;pl=gf(pl,3)
    n1,n2,n3=ruido(70,3),ruido(22,4),ruido(8,5,3)
    cd=ss(1.5,9,H0)*ss(.5,.0,pl);suave=.02+.055*np.maximum(d,0);roca=np.maximum(H0*ss(0,3,d)+(n2*3.4+n3*1.4)*ss(1,6,d)*ss(3,9,H0)*np.exp(-np.maximum(d-10,0)/30),.4*ss(0,2,d))
    tierra=lerp(np.minimum(suave,np.maximum(H0,1.2)+.8),roca,cd)
    cerca=gf(cd*(d>0)*(d<14).astype(float),9);cerca/=cerca.max()+1e-6
    mar=-np.minimum(26,lerp(.05+.085*-d,1.2+.26*-d,ss(.05,.35,cerca)*ss(70,10,-d)))+n1*1.6*ss(4,30,-d)+n2*.5*ss(2,10,-d);T=np.where(d>0,tierra,np.minimum(mar,-.05));T=np.maximum(T,-27+n1);U=T
print(k,'relieve',T.min().round(1),T.max().round(1));t0=time.time()
np.savez(f'out/terr_{k}.npz',h=T.astype(np.float32),U=U.astype(np.float32),td=td.astype(np.float32),d=d.astype(np.float32))
# ---------- edificios ----------
O=[(e[1],p) for e in D['O'] if('b' in e[1] or 'p' in e[1]) for p in polis(e,c)]
part=[(u,p) for u,p in O if 'p' in u];base=[(u,p) for u,p in O if 'p' not in u];tr=STRtree([p for _,p in part]) if part else None
def alt(u):
    h=num(u.get('h'))
    if h:return h
    l=num(u.get('l'))
    if l is not None:return max(1,l)*3.15+.9
    return None
fin=[]
for u,p in base:
    if tr is not None:
        ii=tr.query(p);cub=sum(part[i][1].intersection(p).area for i in ii)
        if cub>.55*p.area:continue
    fin.append((u,p))
for u,p in part:
    if (num(u.get('ml'),0) or 0)>0 and k=='mal' and False:continue
    fin.append((u,p))
QUITA={'mal':[(-366,329,9),(284,492,6)],'sev':[(-225,-12,9),(-42,382,62),(-558,407,12),(370,358,6),(1013,979,30)],'ner':[(-588,747,27)]}[k]   # monumentos que se modelan aparte
E=[]  # (anillo, base, alto, estilo, color, semilla)
def alt_def(u,p,x,z,dw):
    r=rs.rand()
    if k=='ner':return [4.,7.,7.,9.9][int(r*4)] if p.area<420 else (7. if r<.5 else 10.)
    if k=='sev':
        lx,lz=x+c[0],z+c[1]
        if lz<-430 and lx<330 and lx>-240:return 26+r*3
        if lx<-150 and lz<-150:return 11+r*6
        return [10.2,13.4,13.4,16.5][int(r*4)] if dw>20 else 10.
    return 7+r*6
def corta(p,a0,b0):
    m=p.minimum_rotated_rectangle;C=np.array(m.exterior.coords)[:4];e1,e2=C[1]-C[0],C[2]-C[1]
    if np.linalg.norm(e1)<np.linalg.norm(e2):e1,e2=e2,e1
    L1,L2=np.linalg.norm(e1),np.linalg.norm(e2);e1/=L1;e2/=L2;o=C[np.argmin(C@e1+C@e2)];o=min(C,key=lambda q:q@e1+q@e2);nb=max(1,round(L2/b0));R=[]
    for j in range(nb):
        u=0
        while u<L1:
            w=a0*rs.uniform(.75,1.35)
            if L1-u-w<a0*.6:w=L1-u
            q=Polygon([o+e1*u+e2*(j*L2/nb),o+e1*(u+w)+e2*(j*L2/nb),o+e1*(u+w)+e2*((j+1)*L2/nb),o+e1*u+e2*((j+1)*L2/nb)]).intersection(p);u+=w
            R+=[g for g in(q.geoms if hasattr(q,'geoms') else [q]) if g.geom_type=='Polygon' and g.area>14]
    return R
nx=lambda v:int(np.clip((v/S+.5)*N,0,N-1))
for u,p in fin:
    if p.area<14:continue
    x,z=p.centroid.x,p.centroid.y
    if any(math.hypot(x-a,z-b)<r for a,b,r in QUITA):continue
    dentro=abs(x)<S/2-4 and abs(z)<S/2-4;dw=d[nx(z),nx(x)] if dentro else 600;h=alt(u)
    if dentro and dw<2 and not(u.get('b') in('ferry_terminal',)):continue
    lim={'mal':620,'sev':520,'ner':900}[k]
    if dw>lim and (h or 9)<24 and not(k=='mal' and h and h>24):continue
    if (u.get('b')in('roof','ruins') and p.area<60):continue
    if str(u.get('l'))=='0':continue   # aparcamientos subterraneos
    if k=='mal' and -460<x<-280 and 285<z<420 and (h or 0)<8:continue   # el museo esta bajo tierra: solo asoma el cubo
    L=[p]
    if k!='mal' and h is None and p.area>330 and dw<(430 if k=='sev' else 700):L=corta(p,8. if k=='ner' else 10.5,11. if k=='ner' else 15.)
    elif k!='mal' and h is not None and h<16 and p.area>900:L=corta(p,11.,14.)
    for q in L:
        q=q.simplify(.35)
        if q.geom_type!='Polygon' or q.area<12:continue
        a=np.array(q.exterior.coords)[:-1]
        if not q.exterior.is_ccw:a=a[::-1]
        xx,zz=q.centroid.x,q.centroid.y
        if h is None or len(L)>1:hh=(alt_def(u,q,xx,zz,dw) if h is None else h*rs.uniform(.86,1.1))
        else:hh=h
        if dentro:y=[T[nx(b),nx(a_)] for a_,b in a]+[T[nx(zz),nx(xx)]];yb=float(np.clip(np.median(y),1.,None));y0=float(min(y))
        else:yb=y0=float(dem(k+'25',k,np.array([xx]),np.array([zz]))[0] if k!='sev' else 6)
        yb=max(yb,{'mal':2.1,'sev':4.7,'ner':1.2}[k] if not(k=='sev' and dw<17) else 1.35);y0=min(y0,yb)
        if k=='mal':est=0 if(xx<-255 and hh>13) else 7 if(hh<11 and zz<-160 and dw<260 and q.area>300) else 4 if(hh<9 and dw<70) else (0 if rs.rand()<(.55 if hh>22 else .12) else 1)
        elif k=='ner':est=2 if hh<13 else 0
        else:est=0 if(hh>22 and rs.rand()<.9) else 1
        if u.get('b') in('church','cathedral','castle','fortress','ruins') or u.get('m') in('limestone','sandstone','stone') or(k=='sev' and u.get('h') and -590<x<-420 and 280<z<460):est=3
        tej=1 if(len(a)<=5 and q.area<260 and hh<15 and est in(1,2) and rs.rand()<{'mal':.45,'ner':.42,'sev':.5}[k]) else 0
        E.append((a,y0,yb,hh,est,rs.randint(0,256),tej))
print('edificios',len(E),'vertices',sum(len(e[0]) for e in E),collections.Counter(e[4] for e in E) if 'collections' in globals() else '',round(time.time()-t0,1))
# ---------- suelo pintado (color + peso urbano) ----------
G=np.zeros((N,N,4),np.uint8);SR=lambda r,g,b:(int(b),int(g),int(r))
urbano=np.zeros((N,N),np.uint8)
ciu=unary_union([p.buffer(24) for _,p in fin if p.intersects(B0)]).buffer(-6) if k=='ner' else None
urbano[:]=255 if k!='ner' else 0
if k=='ner':urbano=pinta([ciu])
col=np.zeros((N,N,3),np.uint8);col[:]=SR(168,160,146) if k!='ner' else SR(186,176,160)
AN={'primary':15,'secondary':12,'tertiary':10,'residential':7,'unclassified':8,'living_street':6,'pedestrian':7}
calles=[]
for e in D['O']:
    u=e[1];hw=u.get('hw')
    if hw and e[0]==1:
        a=dec(e[2][0],c);w=num(u.get('w')) or AN.get(hw,6);calles.append((hw,w,a))
for paso in(0,1):
    for hw,w,a in calles:
        ped=hw in('pedestrian','living_street');wd=w+(5 if paso==0 else 0)
        colr=(SR(196,188,172) if paso==0 else (SR(190,176,156) if ped else SR(84,84,86)));cv2.polylines(col,[px(a,N)],False,colr,max(1,round(wd/S*N)),cv2.LINE_AA,4)
        if paso==0 and k=='ner':cv2.polylines(urbano,[px(a,N)],False,255,max(1,round((w+6)/S*N)),cv2.LINE_AA,4)
verde=[p for e in D['O'] if e[1].get('le') in('park','garden') or e[1].get('nat') in('scrub','heath','wood','grassland') for p in polis(e,c)]
pinta(verde,I=urbano,v=0)
if k=='mal':urbano=np.where(T>14,0,urbano)
if k=='sev':urbano=np.where(((urb<.5)&(d<30)),0,urbano).astype(np.uint8)
pinta([p for _,p in fin],I=urbano,v=255) if k!='ner' else 0
if k=='ner':
    m=pinta([p.buffer(3) for p in playas]);sec=ss(.8,2.6,T)[...,None];col=np.where(m[...,None]>0,(np.array(SR(142,122,100))*(1-sec)+np.array(SR(171,150,124))*sec).astype(np.uint8),col);urbano=np.where(m>0,255,urbano).astype(np.uint8)
urbano=cv2.GaussianBlur(urbano.astype(np.uint8),(0,0),1.2)
nz=(ruido(6,21,3)*22+ruido(60,22,3)*16)[...,None];col=np.clip(col.astype(float)+nz,0,255).astype(np.uint8);G=np.dstack([col,urbano]);cv2.imwrite(f'out/suelo_{k}.webp',G[::-1],[cv2.IMWRITE_WEBP_QUALITY,72])
# ---------- arboles ----------
A=[];TR=D['T'];ks=TR[2::3];xs=np.array(TR[0::3],float);zs=np.array(TR[1::3],float)
PAL={'Pho','Was','pal','Tra','Cha','Bra','Syr','But','Liv'}
# los arboles van en decimetros absolutos con acumulado por par
xs=xs/10-c[0];zs=zs/10-c[1]
for x,z,t in zip(xs,zs,ks):
    if abs(x)<S/2-3 and abs(z)<S/2-3 and d[nx(z),nx(x)]>4:A.append((x,z,1 if t in PAL else 0))
tp=[t for t in ks];import collections as co;print('arboles',len(A),co.Counter(tp).most_common(12))
for e in D['O']:
    if e[1].get('nat')=='tree_row':
        for l in lineas(e,c):
            g=LineString(l);n=int(g.length/8)
            for i in range(n):
                p=g.interpolate(i*8+rs.uniform(-1,1));
                if abs(p.x)<S/2-3 and abs(p.y)<S/2-3 and d[nx(p.y),nx(p.x)]>4:A.append((p.x,p.y,1 if k=='mal' else 0))
ed_m=pinta([p for _,p in fin if p.intersects(B0)])
def filas(l,paso,tipo,off=0):
    g=LineString(l);n=int(g.length/paso)
    for i in range(n+1):
        p=g.interpolate(min(i*paso,g.length));q=g.interpolate(min(i*paso+.5,g.length));tx,tz=q.x-p.x,q.y-p.y;L=math.hypot(tx,tz) or 1;x,z=p.x-tz/L*off,p.y+tx/L*off
        if abs(x)<S/2-3 and abs(z)<S/2-3 and d[nx(z),nx(x)]>5 and ed_m[nx(z),nx(x)]==0:A.append((x+rs.uniform(-.4,.4),z+rs.uniform(-.4,.4),tipo))
if k=='mal':
    filas([(-298,175),(-120,-190)],11,1,-14);filas([(160,160),(-250,295)],10,1,14);filas([(160,160),(-250,295)],10,1,26)
if k=='sev':
    for l,h,t in muros:
        if t==1:
            C2=np.array(l.coords);m=C2.mean(0);e_=((m[0]-P0[0])*-v[1]+(m[1]-P0[1])*v[0])>0
            for off in((8,17) if e_ else (4.5,)):
                for sg in(1,-1):filas(l.coords,10.5,0,off*sg)
            if e_:filas(l.coords,21,1,12.5);filas(l.coords,21,1,-12.5)
    A=[a for a in A if not(d[nx(a[1]),nx(a[0])]<(21. if este[nx(a[1]),nx(a[0])] else 10.5) and urb[nx(a[1]),nx(a[0])]>.5)]
    can=np.argwhere((urb<.5)&(d>5)&(d<34)&(ed_m==0)&(td<600));rs.shuffle(can)
    for j,i in can[:900]:A.append((ax[i],ax[j],0 if rs.rand()<.55 else 2))
A=np.array(A) if A else np.zeros((0,3))
if len(A):
    keep=[];T2=cKDTree(A[:,:2]);us=np.zeros(len(A),bool)
    for i in range(len(A)):
        if us[i]:continue
        keep.append(i)
        for j in T2.query_ball_point(A[i,:2],3.4):us[j]=True
    A=A[keep]
print('arboles finales',len(A),(A[:,2]==1).sum())
# ---------- horizonte ----------
n=400;w,z0,dd,fk={'mal':(18000,-2500,12300,4),'ner':(18000,-2400,12200,4),'sev':(18000,-9000,18000,4)}[k];fx=(np.arange(n)/(n-1)-.5)*w;fz=z0+np.arange(n)/(n-1)*dd;FX,FZ=np.meshgrid(fx,fz)
if k=='sev':F=dem('sev25',k,FX,FZ)-nivel
else:
    a=dem(k+'25',k,FX,FZ,fill=np.nan);b=dem(k+'25b',k,FX,FZ,fill=np.nan);F=np.where(np.isnan(a),b,a);F=np.where(np.isnan(F),0,F)
F=np.where(F<=.4,-30,F);F=np.where(np.abs(FX)>6800,lerp(F,-30,ss(6800,8900,np.abs(FX))),F);F=np.where((np.abs(FX)<S/2+16)&(np.abs(FZ)<S/2+16),-45,F);print('horizonte',F.max())
q=lambda a:np.round(np.asarray(a)*10).astype(np.int16)
def r16(a):return np.array(a)
H=[np.array(p.simplify(1.2).exterior.coords)[:-1] for e in D['O'] if e[1].get('hi')=='castle' and e[1].get('n') for p in polis(e,c)] if k=='mal' else []
print('murallas',[len(h) for h in H])
np.savez(f'out/ciu_{k}.npz',Hv=q(np.concatenate(H)) if H else np.zeros((0,2),np.int16),Hn=np.array([len(h) for h in H],np.uint16),Ev=q(np.concatenate([e[0] for e in E])),En=np.array([len(e[0]) for e in E],np.uint8 if max(len(e[0]) for e in E)<256 else np.uint16),Eh=np.array([[round(e[1]*10),round(e[2]*10),round(e[3]*10),e[4],e[5],e[6]] for e in E],np.int16),
 Wv=q(np.concatenate([np.array(l.simplify(.15).coords) for l,_,_ in muros])) if muros else np.zeros((0,2),np.int16),Wn=np.array([len(l.simplify(.15).coords) for l,_,_ in muros],np.uint16),Wh=np.array([[round(h*10),t] for _,h,t in muros],np.int16).reshape(-1,2),Tr=np.column_stack([q(A[:,0]),q(A[:,1]),A[:,2].astype(np.int16)]) if len(A) else np.zeros((0,3),np.int16),F=F.astype(np.float32),Fm=np.array([w,z0,dd,fk],float))
sh=np.clip(.55+.0*T,0,1);gy,gx=np.gradient(T,S/N);L=np.clip((gx*.5+gy*.4+1)/np.sqrt(1+gx**2+gy**2),0,1.4);im=(col*.7*L[...,None]).clip(0,255);im[T<0]=(120,80,30);im[(urbano<128)&(T>0)]=im[(urbano<128)&(T>0)]*[.6,1,.7];im=im.astype(np.uint8);cv2.imwrite(f'v_{k}.jpg',cv2.resize(im[::-1,::-1],(1100,1100),interpolation=cv2.INTER_AREA))

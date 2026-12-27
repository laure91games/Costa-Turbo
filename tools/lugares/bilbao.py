# Bilbao: relieve, muelles, edificios, suelo, árboles, farolas y horizonte (misma salida que vigo.py)
from bagua import *
import time,collections as co
from shapely.strtree import STRtree
from shapely.ops import unary_union
from scipy.spatial import cKDTree
from scipy.ndimage import label,binary_dilation
from skimage import measure
k='bil';rs=np.random.RandomState(7);t0=time.time()
nx=lambda v:int(np.clip((v/S+.5)*N,0,N-1));B0=box(-S/2,-S/2,S/2,S/2)
R0=json.load(open('c_bil.json')) if os.path.exists('c_bil.json') else {'x':[-300,300],'z':[-60,150],'at':[]}
Q0=np.column_stack([R0['x'],R0['z']])
for a in R0.get('at',[]):Q0=np.vstack([Q0,np.array(a)])
td=cKDTree(Q0).query(np.column_stack([X.ravel(),Z.ravel()]),workers=2)[0].reshape(N,N)
def ruido(f,s,o=4):
    r=np.random.RandomState(s);v=0;a=1.
    for i in range(o):
        m=int(np.ceil(S/f*2**i))+3;g=r.rand(m,m).astype(np.float32);v=v+a*(cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)-.5);a*=.5
    return v
n1,n2,n3=ruido(70,3),ruido(22,4),ruido(8,5,3)
PQ=(('B',LD<=0),('P',LD>0));cual=lambda m:'P' if m[0]>2500 else 'B'
def trans(p,q):
    r=Polygon(juego(p,np.array(q.exterior.coords)),[juego(p,np.array(i.coords)) for i in q.interiors]);return r if r.is_valid else r.buffer(0)
def pintaP(P,buf=0):
    I=[]
    for p,l in PQ:
        A=[]
        for q in P:
            if cual(q.centroid.coords[0])!=p:continue
            q=trans(p,q);q=q.buffer(buf) if buf else q
            if q.intersects(B0):A.append(q)
        I.append(np.where(l,pinta(A,N),0))
    return np.maximum(*I).astype(np.uint8)
def pintaL(L,I=None):
    o=np.zeros((N,N),np.uint8)
    for p,l in PQ:
        J=np.zeros((N,N),np.uint8)
        for a,w in L:
            if cual(a.mean(0))==p:cv2.polylines(J,[px(juego(p,a),N)],False,255,max(1,round(w/S*N)),cv2.LINE_AA,4)
        o=np.where(l,np.maximum(o,J),o)
    return o
# ---------- agua ----------
W=mascara();W=cv2.morphologyEx(W,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));lb,_=label(W);t_=np.bincount(lb.ravel());t_[0]=0;W=(t_[lb]>6000).astype(np.uint8);lb,_=label(W==0);t_=np.bincount(lb.ravel());t_[0]=0;W=np.where((lb>0)&(t_[lb]<900),1,W).astype(np.uint8)
g_=gf(W.astype(np.float32),3.2)>.5;dk=pinta([Polygon(DIQ1).buffer(6),Polygon(DIQ2).buffer(6)],N,1)>0;W=np.where(dk,W,g_).astype(np.uint8)     # orillas sin dientes de sierra; los diques, tal cual
d=(np.where(W>0,-cv2.distanceTransform(W,cv2.DIST_L2,5),cv2.distanceTransform(1-W,cv2.DIST_L2,5))*S/N).astype(np.float32);np.save('d_bil.npy',d)
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='mapa':sys.exit()
# ---------- alturas y foto ----------
HB,HP=alt(*real('B',X,Z),sg=.9),alt(*real('P',X,Z),sg=.9);H0=lerp(HB,HP,ss(-70,70,LD));OI,OM=foto(X,Z,.75);OI=cv2.GaussianBlur(OI,(0,0),.8);Bl,Gr,Rd=[OI[...,i] for i in range(3)];tt=Bl+Gr+Rd+1;ex=(2*Gr-Rd-Bl)/tt;lum=tt/3
bosq=OM&(d>9)&(ex>.022)&(lum<92);bosq|=OM&(d>12)&(lum<62)&(ex>-.02)&(H0>14);bosq&=~((Bl>Rd*1.35)&(ex<.02));bosq=cv2.morphologyEx(bosq.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0;verd=OM&(d>9)&(ex>.018)&(lum<170)
# ---------- arena: playa de Las Arenas ----------
PL=[Polygon([(735,772),(700,765),(655,776),(612,806),(590,842),(575,880),(560,940),(520,940),(545,860),(575,810),(625,768),(690,742),(735,745)])];pl=pinta(PL,N,1)*(d>0);pls=gf(pl.astype(np.float32),1.6)
# ---------- muelles: la ría entera va encajada entre muros; paseo llano y, detrás, el terreno de verdad ----------
hm=2.9;mu=(d>-2)&(cv2.dilate(pl.astype(np.uint8),np.ones((31,31),np.uint8))==0);muf=gf(mu.astype(np.float32),2.)
Hs=np.maximum(H0,hm);an=lerp(20,14,ss(-200,200,LD));tierra=lerp(np.full((N,N),hm),Hs,ss(0,1,(d-an)/26));tierra=np.where(d>0,tierra,H0);tierra=np.maximum(tierra,hm*muf);suave=.03+.045*np.maximum(d,0);tierra=lerp(tierra,np.minimum(suave,tierra+.4),pls)
fondo=-np.minimum(6.8,2.6+.30*-d)+n2*.35;cp=gf(((d>0)&(d<14)&(pls>.5)).astype(float),12);cp/=cp.max()+1e-6;fondo=lerp(fondo,-np.minimum(6.,.05+.045*-d),np.clip(ss(.06,.4,cp),0,1));fondo=np.where(dk&(d<0),np.minimum(fondo,-3.4),fondo)
T=np.where(d>0,tierra,np.minimum(fondo,-.05));C=[]
for c in measure.find_contours(np.where(mu,d,np.nan),0.):
    P_=np.column_stack([((c[:,1]+.5)/N-.5)*S,((c[:,0]+.5)/N-.5)*S])
    if len(P_)<8:continue
    l=LineString(P_).simplify(.55)
    if l.length>7:
        q=l.intersection(box(-S/2+3,-S/2+3,S/2-3,S/2-3))
        for g in(q.geoms if hasattr(q,'geoms') else [q]):
            if g.geom_type=='LineString' and g.length>7:C.append(g)
muros=[(l,hm,0) for l in C];print('muelles',len(C),'tramos',round(sum(l.length for l in C)),'m')
T=np.where(mu&(d>0)&(d<9),np.where(d<1.6,-3+d,hm),T);T=np.where((d<=0)&(d>-14),lerp(T,np.minimum(T,-3.4),muf*ss(-14,-9,d)),T);T=np.maximum(T,-9);U=T;print('relieve',T.min().round(1),T.max().round(1),round(time.time()-t0,1))
I_=np.full((N,N),255,np.uint8);cv2.polylines(I_,[px(np.array(l.coords),N) for l in C],False,0,1,cv2.LINE_8,4);dm=cv2.distanceTransform(I_,cv2.DIST_L2,5)*S/N
np.savez(f'out/terr_{k}.npz',dm=dm.astype(np.float32),h=T.astype(np.float32),U=U.astype(np.float32),td=td.astype(np.float32),d=d,pl=pls.astype(np.float32),bosq=bosq)
# ---------- edificios: planta de OpenStreetMap y altura medida (modelo de edificación del IGN) ----------
MANO=[p for p in(  # los que van modelados a mano (x, z, radio)
 (-442,-358,92),(-186,-214,24),(135,-57,64),(548,-50,92),(-528,-701,24),(-524,-744,24),(-522,-722,30),(-280,-259,20),(392,38,14),(428,59,14),(704,416,13),(598.6,480.7,13))]
BU=[(u,q) for e in D['O'] if('b' in(u:=e[1]) or 'p' in u) for q in polR(e)];part=[a for a in BU if 'p' in a[0]];bas=[a for a in BU if 'p' not in a[0]];tr=STRtree([p for _,p in part]) if part else None;fin=[]
for u,p in bas:
    if tr is not None and sum(part[i][1].intersection(p).area for i in tr.query(p))>.55*p.area:continue
    fin.append((u,p))
fin+=part
def altu(u):
    H=u.get('H') or [0,0,0];h=num(u.get('h'));l=num(u.get('l'))
    if H[2]>=4 and H[0]>=2.5:return float(H[0] if H[1]<H[0]*1.7 else (H[0]+H[1])/2)
    return h if h else max(1,l)*3.05+.9 if l is not None else None
def corta(p,a0,b0):
    m=p.minimum_rotated_rectangle;C=np.array(m.exterior.coords)[:4];e1,e2=C[1]-C[0],C[2]-C[1]
    if np.linalg.norm(e1)<np.linalg.norm(e2):e1,e2=e2,e1
    L1,L2=np.linalg.norm(e1),np.linalg.norm(e2);e1/=L1;e2/=L2;o=min(C,key=lambda q:q@e1+q@e2);nb=max(1,round(L2/b0));R=[]
    for j in range(nb):
        u=0
        while u<L1:
            w=a0*rs.uniform(.75,1.35)
            if L1-u-w<a0*.6:w=L1-u
            q=Polygon([o+e1*u+e2*(j*L2/nb),o+e1*(u+w)+e2*(j*L2/nb),o+e1*(u+w)+e2*((j+1)*L2/nb),o+e1*u+e2*((j+1)*L2/nb)]).intersection(p);u+=w;R+=[g for g in(q.geoms if hasattr(q,'geoms') else [q]) if g.geom_type=='Polygon' and g.area>14]
    return R
E=[];PG=[];Bm=lambda x,z:(x<S/2+520)&(x>-S/2-420)&(z>-S/2-520)&(z<S/2+420);GL=0
for u,p0 in fin:
    ce=np.array([p0.centroid.x,p0.centroid.y]);zona=cual(ce);c=juego(zona,ce);x,z=c
    if (lado(c[0],c[1])>0)!=(zona=='P') or not Bm(x,z):continue
    p=trans(zona,p0)
    if p.geom_type!='Polygon' or p.area<16:continue
    f=1.08 if p.area<260 else 1.02;from shapely import affinity as af;p=af.scale(p,f,f);bt=u.get('b')
    if bt in('roof','shed','bunker','ship','wayside_shrine','stadium','grandstand') and (p.area<70 or bt!='shed') or str(u.get('l'))=='0':continue
    if any(math.hypot(x-a,z-b)<r_ for a,b,r_ in MANO) and not(bt=='hotel'):continue
    den=abs(x)<S/2-4 and abs(z)<S/2-4;dw=d[nx(z),nx(x)] if den else 600;h=altu(u)
    if den and dw<3.5:continue
    if den:
        im_=np.array(p.exterior.coords);wd=min(d[nx(b),nx(a_)] for a_,b in im_)
        if wd<2.2:
            p=p.buffer(-(2.6-wd)) if wd>-6 else p.difference(Point(0,0))
            if wd<=-6 or p.is_empty or p.geom_type!='Polygon' or p.area<40:continue
        PG.append(p)
    dt=td[nx(z),nx(x)] if den else math.hypot(max(0,abs(x)-S/2),max(0,abs(z)-S/2))+500
    if h is not None and h<3.2 and p.area<90:continue
    if dt>620 and p.area<120 and rs.rand()<.4:continue
    if not den and (h or 9)<9 and p.area<240 and rs.rand()<.5:continue
    nav=bt in('industrial','warehouse','hangar') or (p.area>900 and (h or 9)<11 and bt not in('apartments','residential','school','church','hospital','university','public','civic','retail'))
    L=[p]
    if not nav and p.area>900 and zona=='B' and bt not in('church','university','public','hospital','museum','train_station','government','office','commercial','retail','hotel','civic') and (h or 20)<34:L=corta(p,17.,30)     # manzanas del Ensanche: una fachada por portal
    elif h is None and p.area>420 and not nav:L=corta(p,13.,17)
    vidrio=(h or 0)>34 and bt in('office','commercial','hotel','yes') or bt in('office','commercial') and (h or 0)>17 and rs.rand()<.55
    for q in L:
        q=q.simplify(.4)
        if q.geom_type!='Polygon' or q.area<12:continue
        a=np.array(q.exterior.coords)[:-1]
        if not q.exterior.is_ccw:a=a[::-1]
        xx,zz=q.centroid.x,q.centroid.y;r1=rs.rand();hh=h if h else (8+3.5*r1 if nav else [4.2,6.9,9.6][int(r1*3)] if q.area<210 else [13.4,16.5,19.7,22.9][int(r1*4)])
        if len(L)>1:hh=hh+[-3.,0,0,0,2.9][rs.randint(5)]
        hh=float(np.clip(hh,3.2,150))
        if den:y=[T[nx(b),nx(a_)] for a_,b in a]+[T[nx(zz),nx(xx)]];yb=float(np.clip(np.median(y),1.5,None));y0=float(min(y))
        else:yb=y0=float(max(2.,alt(*[np.array([v]) for v in real(zona,xx,zz)])[0]))
        y0=min(max(y0,.5),yb)
        if yb-y0>(8 if nav else 12):continue
        ens=zona=='B' and lado(xx,zz)<0 and zz<-60 or zona=='P'
        est_=3 if bt in('church','cathedral','chapel') else 7 if nav and hh<19 else 4 if vidrio else 2 if hh<10 else 1 if (ens and r1<.58 or r1<.25) and hh<31 else 0
        GL+=est_==4;tej=1 if len(a)<=6 and hh<14 and est_ in(1,2) and q.area<420 and rs.rand()<.8 else 0
        E.append((a,y0,yb,hh,est_,rs.randint(0,256),tej))
# naves de Zorrozaurre en la orilla derecha, entre los puentes de Deusto y Euskalduna
NAV=[(38,122,30,17,7.5),(74,132,26,18,9),(108,140,30,16,7),(146,150,26,18,8.5),(-26,106,28,16,7.5)];g0=math.atan2(-.24,.97)
for x,z,w,dd,h in NAV:
    c_,s_=.97,.243;R=[(x+a*c_-b*s_,z+a*s_*0+b*c_+a*.243) for a,b in((-w/2,-dd/2),(w/2,-dd/2),(w/2,dd/2),(-w/2,dd/2))];p=Polygon(R)
    E=[e for e in E if not Polygon(e[0]).buffer(1.5).intersects(p)];PG.append(p);a=np.array(p.exterior.coords)[:-1];a=a if p.exterior.is_ccw else a[::-1];E.append((a,hm,hm,h,7,rs.randint(0,256),0))
json.dump(NAV,open('naves_bil.json','w'))
print('edificios',len(E),'vértices',sum(len(e[0]) for e in E),co.Counter(e[4] for e in E),'tejados',sum(e[6] for e in E),round(time.time()-t0,1))
# ---------- suelo ----------
ed=pinta(PG);AN={'motorway':21,'trunk':17,'motorway_link':8,'trunk_link':8,'primary':13,'secondary':11,'tertiary':9,'residential':7,'unclassified':7,'living_street':5,'pedestrian':5,'service':4}
VI=[(e[1]['hw'],l,e[1]) for e in D['O'] if e[1].get('hw') in AN and e[0]==1 and not e[1].get('tu') for l in linR(e)];VT=[v for v in VI if not v[2].get('br')]
asf=pintaL([(l,AN[h]*.8) for h,l,_ in VT if h!='pedestrian']);pav=pintaL([(l,AN[h]*.8+6.) for h,l,_ in VT]);are=np.zeros((N,N),np.uint8);zona_=pinta([p.buffer(11) for p in PG]);gris=OM&(d>6)&(np.abs(Rd-Bl)<34)&(ex<.012)&(lum>84)&(pls<.3);pav[gris&(zona_>0)]=255;asf[(d<11)]=0
are[pls>.5]=255;pav[mu&(d>0)&(d<15)]=255;pav[are>0]=0;asf[are>0]=0;pav[bosq&(pav<250)]=0;asf[bosq&(asf<200)]=0
GG=np.dstack([are,pav,asf]);GG=cv2.GaussianBlur(GG,(0,0),.8);GG[ed>0]=(0,255,255);GG[T<-2.5]=(0,0,0);cv2.imwrite(f'out/suelo_{k}.webp',GG[::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
# ---------- árboles ----------
A=[];TR=D['T'];PAL={'Pho','Was','pal','Tra','Cha','Bra','Syr','But','Liv'};t3=np.array([(t[0]/10,t[1]/10) for t in TR],float);oB=(t3[:,0]<=2500)
def aJ(P):   # puntos reales a juego, cada uno por su tramo
    P=np.asarray(P,float).reshape(-1,2);b=P[:,0]<=2500;g=np.empty_like(P)
    if b.any():g[b]=juego('B',P[b])
    if (~b).any():g[~b]=juego('P',P[~b])
    return g,(lado(g[:,0],g[:,1])>0)==~b
g,q=aJ(t3)
for i in np.where(q&(np.abs(g).max(1)<S/2-3))[0]:
    if d[nx(g[i,1]),nx(g[i,0])]>3.4 and ed[nx(g[i,1]),nx(g[i,0])]==0:A.append((g[i,0],g[i,1],1 if len(TR[i])>2 and TR[i][2] in PAL else 0))
libre=(ed==0)&(are<90)&(asf<120)&(d>5.0)&(dm>7)
def siembra(m,sep,tipo,mx):
    can=np.argwhere(m);rs.shuffle(can);gr=np.zeros((N,N),bool);n=0
    for j,i in can:
        if n>=mx:break
        if gr[j,i]:continue
        r=max(1,int(round(sep/S*N*(.8+.45*rs.rand()))));gr[max(0,j-r):j+r+1,max(0,i-r):i+r+1]=1;A.append((ax[i]+rs.uniform(-.4,.4),ax[j]+rs.uniform(-.4,.4),tipo(j,i) if callable(tipo) else tipo));n+=1
    return n
di=cv2.distanceTransform((bosq&libre).astype(np.uint8),cv2.DIST_L2,5)*S/N
na=siembra(bosq&libre&(di>1.2)&(td<900),6.0,0,3400);nb=siembra(bosq&libre&(di>.5)&(td<260),3.2,2,1200)
A=np.array(A);keep=[];T2=cKDTree(A[:,:2]);us=np.zeros(len(A),bool)
for i in range(len(A)):
    if us[i]:continue
    keep.append(i)
    for j in T2.query_ball_point(A[i,:2],3.6 if A[i,2]<2 else 1.7):us[j]=True
A=A[keep];ce=np.min([np.hypot(A[:,0]-a,A[:,1]-b)-r_*.92 for a,b,r_ in MANO],0);A=A[ce>0];print('árboles',na,nb,'quedan',len(A),co.Counter(A[:,2].astype(int).tolist()))
# ---------- farolas: las del plano y, donde el plano no las trae, una cada 27 m de calle; en los muelles, cada 23 m ----------
F_=[];f0=np.array(D['F'],float).reshape(-1,2)/10;g,q=aJ(f0);F_+=[(a,b,0) for (a,b),o in zip(g,q) if o]
gr=set((int(a//17),int(b//17)) for a,b,_ in F_)
for l,h_,_ in muros:
    n=int(l.length//23)
    for i in range(n):
        p=l.interpolate((i+.5)*l.length/n);q=l.interpolate((i+.5)*l.length/n+.5);t=np.array([q.x-p.x,q.y-p.y]);t/=np.hypot(*t)+1e-9;m=np.array([-t[1],t[0]]);b=np.array([p.x,p.y]);m=m if d[nx((b+m*4)[1]),nx((b+m*4)[0])]>0 else -m;b=b+m*4.2
        if d[nx(b[1]),nx(b[0])]>2.5 and ed[nx(b[1]),nx(b[0])]==0:F_.append((b[0],b[1],1));gr.add((int(b[0]//17),int(b[1]//17)))
FU=[]
for h,l,u in VI:
    if u.get('br'):continue
    g,q=aJ(l)
    for i in range(len(g)-1):
        if not(q[i] and q[i+1]):continue
        a,b=g[i],g[i+1];L_=np.hypot(*(b-a))
        for s in np.arange(rs.uniform(0,27),L_,27.):
            t=(b-a)/max(L_,1e-6);m=np.array([-t[1],t[0]])*(AN[h]*.4+1.4)*(1 if rs.rand()<.5 else -1);c=a+t*s+m;kk=(int(c[0]//17),int(c[1]//17))
            if kk in gr:continue
            gr.add(kk)
            if np.abs(c).max()<S/2-3:
                if d[nx(c[1]),nx(c[0])]>3 and ed[nx(c[1]),nx(c[0])]==0:F_.append((c[0],c[1],2 if h in('primary','trunk','secondary','motorway') else 0))
            else:FU.append((c[0],c[1]))
# tramos por donde van los coches: avenidas a la vista de la ría, sin puentes
CA=[]
for h,l,u in VI:
    if u.get('br') or h not in('primary','trunk','secondary','tertiary','motorway'):continue
    g,q=aJ(l);g=np.array([g[i] for i in range(len(g)) if q[i]])
    if len(g)<2:continue
    c=np.array(LineString(g).simplify(3.5).coords)
    for a,b in zip(c[:-1],c[1:]):
        m=(a+b)/2
        if np.hypot(*(b-a))>34 and np.abs(np.r_[a,b]).max()<S/2-4 and 4<d[nx(m[1]),nx(m[0])]<330:CA.append((*a,*b))
CA=np.array(CA);print('tramos con coches',len(CA),np.hypot(CA[:,2]-CA[:,0],CA[:,3]-CA[:,1]).sum().round())
F_=np.array([f for f in F_ if np.abs(f[:2]).max()<S/2-3]);print('farolas dentro',len(F_),co.Counter(F_[:,2].astype(int).tolist()),'fuera',len(FU))
# ---------- horizonte ----------
n=561;w,z0,dd,fk=14000,-7000,14000,2;fx=(np.arange(n)/(n-1)-.5)*w;fz=z0+np.arange(n)/(n-1)*dd;FX,FZ=np.meshgrid(fx,fz);LF=lado(FX,FZ);bd=np.maximum(np.abs(FX),np.abs(FZ));e_=np.maximum(bd-S/2,0);wf=ss(-90-.5*e_,90+.5*e_,LF);HF=lerp(alt(*real('B',FX,FZ)),alt(*real('P',FX,FZ)),wf);HF=np.where(HF<=.9,-30,HF)
# la ría sigue fuera del cuadro: aguas arriba y hasta el mar
def cauce(P,a,H):
    P=np.array(P,float);q=np.full(H.shape,1e9)
    for u_,v_ in zip(P[:-1],P[1:]):v=v_-u_;t=np.clip(((FX-u_[0])*v[0]+(FZ-u_[1])*v[1])/(v@v),0,1);q=np.minimum(q,np.hypot(FX-u_[0]-v[0]*t,FZ-u_[1]-v[1]*t))
    return np.where(q<a,-30,np.where(q<a+60,np.minimum(H,np.maximum(2.4,(q-a)*.25)),H))
HF=cauce([(-640,-900),(-625,-1100),(-560,-1230),(-430,-1330)],52,HF);HF=cauce([(780,760),(1100,1300),(1600,2300)],85,HF);HF=cauce([(1500,2100),(2600,4200),(3600,7200)],900,HF)
F=HF;F0=F.copy();F=np.where(bd>6500,lerp(F,-30,ss(6500,6950,bd)),F);F=np.where(bd<S/2+13,-45,F);m=(bd<S/2+60)&(bd>S/2-60);cx,cz=np.clip(FX,-S/2+6,S/2-6),np.clip(FZ,-S/2+6,S/2-6);Tb=mc(T,[(cz/S+.5)*N-.5,(cx/S+.5)*N-.5],order=1,mode='nearest');F=np.where(m,np.where(Tb>.5,np.where(bd<S/2+3,Tb-.9,np.maximum(F0,1.4)),np.where(Tb<-.5,np.where(F0>1.5,F,-30),-.6)),F)
def Fa(x,z):return mc(F,[(np.asarray(z)-z0)/dd*(n-1),(np.asarray(x)/w+.5)*(n-1)],order=1,mode='nearest')
# luces lejanas: calles del plano fuera del cuadro y barrios de los valles, apretadas abajo y sueltas monte arriba
rq=np.random.RandomState(5);LU=[(a,float(Fa([a],[b])[0])+7.5,b,0) for a,b in FU if float(Fa([a],[b])[0])>.5]
no=ruido(3.,77,3) if 0 else None
rb=np.random.RandomState(8);G_=rb.rand(60,60);G_=cv2.resize(G_.astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC);G2=cv2.resize(rb.rand(170,170).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC)
gy,gx=np.gradient(F,w/(n-1));pe=np.hypot(gx,gy);dens=np.clip(1.35-F/85.,0,1)*ss(.42,.12,pe)*ss(.36,.62,G_*.6+G2*.4)*(F>1)*(bd>S/2+60)*(bd<5600);dens+=(F>1)*(bd>S/2+60)*(bd<4800)*.012;pr=(dens/np.maximum(1,(bd/1700)**1.1)).ravel();pr/=pr.sum()
for i in rq.choice(n*n,9000,p=pr):
    x=fx[i%n]+rq.uniform(-13,13);z=fz[i//n]+rq.uniform(-13,13);y=float(Fa([x],[z])[0])
    if y>1:LU.append((x,y+rq.choice([5,7,9,14,20]),z,rq.choice([0,0,0,1,2])))
LU=np.array(LU);print('luces lejanas',len(LU),'horizonte',F.max().round(0))
qz=lambda a:np.round(np.asarray(a)*10).astype(np.int16)
np.savez(f'out/ciu_{k}.npz',Hv=np.zeros((0,2),np.int16),Hn=np.zeros(0,np.uint16),Ev=qz(np.concatenate([e[0] for e in E])),En=np.array([len(e[0]) for e in E],np.uint8 if max(len(e[0]) for e in E)<256 else np.uint16),Eh=np.array([[round(e[1]*10),round(e[2]*10),round(e[3]*10),e[4],e[5],e[6]] for e in E],np.int16),Wv=qz(np.concatenate([np.array(l.coords) for l,_,_ in muros])),Wn=np.array([len(l.coords) for l,_,_ in muros],np.uint16),Wh=np.array([[round(h*10),t] for _,h,t in muros],np.int16).reshape(-1,2),Tr=np.column_stack([qz(A[:,0]),qz(A[:,1]),A[:,2].astype(np.int16)]),Fa=np.column_stack([qz(F_[:,0]),qz(F_[:,1]),F_[:,2].astype(np.int16)]),Lu=np.column_stack([np.round(LU[:,0]*4),np.round(LU[:,1]*4),np.round(LU[:,2]*4),LU[:,3]]).astype(np.int16),Ca=qz(CA),F=F.astype(np.float32),Fm=np.array([w,z0,dd,fk],float))
gy,gx=np.gradient(T,S/N);L=np.clip((gx*.5-gy*.4+1)/np.sqrt(1+gx**2+gy**2),0,1.4);im=np.where(OM[...,None],OI,GG*.7)*.55;im=(im*1.5*L[...,None]).clip(0,255);im[T<0]=(90,60,30);im=im.astype(np.uint8)
for a_ in A:cv2.circle(im,(nx(a_[0]),nx(a_[1])),2 if a_[2]==0 else 1,(40,160,60),-1)
for e in E:cv2.polylines(im,[px(e[0],N)],True,{0:(200,200,200),1:(120,200,255),2:(160,160,160),3:(255,0,255),4:(255,200,0),7:(0,120,255)}[e[4]],1,cv2.LINE_AA,4)
for f in F_:cv2.circle(im,(nx(f[0]),nx(f[1])),2,(0,230,255) if f[2]!=1 else (255,255,255),-1)
for l,h,t in muros:cv2.polylines(im,[px(np.array(l.coords),N)],False,(0,0,255),2,cv2.LINE_AA,4)
cv2.imwrite(f'v_{k}.jpg',cv2.resize(im[::-1,::-1],(1500,1500),interpolation=cv2.INTER_AREA));h_=np.clip(F,0,400)/400;hh=(np.dstack([h_]*3)*255);hh[F<=0]=(120,70,20)
for a in LU:cv2.circle(hh,(int((a[0]/w+.5)*(n-1)),int((a[2]-z0)/dd*(n-1))),0,(0,200,255),-1)
cv2.imwrite('v_far.jpg',hh[::-1,::-1].astype(np.uint8));print(round(time.time()-t0,1),'s')

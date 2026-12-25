import numpy as np,json,math,cv2,glob
from numba import njit
from skimage import measure
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
import sys;sys.path.insert(0,'/home/claude/geo')
import ner_det as nd
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from shapely.prepared import prep
S=1844.;N=2048;q=np.load('tmp/terr.npz');VER=q['ver'];OMV=q['om']
AR=unary_union(list(nd.ARENA.values()));RO=unary_union([p for p,_ in nd.ROCAS+nd.LOMAS]);BAL=Polygon(nd.PLAZA).buffer(0).union(__import__('shapely.geometry',fromlist=['x']).LineString([p[:2] for p in nd.PASEO]).buffer(7)).union(Polygon([p[:2] for p in nd.PASEO]).buffer(0));AR2=prep(AR.buffer(2.).union(BAL));RO2=prep(RO.buffer(2.5));SE=prep(unary_union([__import__('shapely.geometry',fromlist=['x']).LineString(a).buffer(w*.5+3.4) for a,w in nd.SENDAS]))
VER_G=gf(VER.astype(np.float32),2.2);T=q['h'].astype(np.float64);td=q['td'];rs=np.random.RandomState(11)
def at(A,x,z): return mc(A,[[(z/S+.5)*N-.5],[(x/S+.5)*N-.5]],order=1,mode='nearest')[0]
M={}
for f in glob.glob('tmp/*.npz'):
    n=f.split('/')[-1][:-4]
    if n in('terr','world'):continue
    d=np.load(f);M[n]=dict(d);p=d['p0'];M[n]['lo']=p.min(0);M[n]['hi']=p.max(0)
gs=gf(T,3);gz,gx=np.gradient(gs,S/N)
I=[]   # (asset,x,y,z,yaw,pitch,roll,scale,mirror)
def add(n,x,y,z,yaw,s,pitch=0,roll=0,sy=1,sz=None): I.append([n,float(x),float(y),float(z),float(yaw),float(pitch),float(roll),float(s),float(sy)]+([float(sz)] if sz else []))
def mat(i):
    n,x,y,z,ya,pi,ro,s,sy=i[:9];c,k=math.cos,math.sin
    Ry=np.array([[c(ya),0,k(ya)],[0,1,0],[-k(ya),0,c(ya)]]);Rx=np.array([[1,0,0],[0,c(pi),-k(pi)],[0,k(pi),c(pi)]]);Rz=np.array([[c(ro),-k(ro),0],[k(ro),c(ro),0],[0,0,1]]);return Ry@Rx@Rz@np.diag([s,s*sy,s*(i[9] if len(i)>9 else 1)]),np.array([x,y,z])
dim=lambda n:M[n]['hi']-M[n]['lo']
# --- 1. anillo de acantilado siguiendo la costa ---
cs=measure.find_contours(gf(T,2.2),.6);tot=0
W={'mountainside':.7,'rock_face_01':2.2,'rock_face_02':1.4,'namaqualand_cliff_02':3.6,'coastal_cliff_02':2.6,'namaqualand_cliff_01':.5}
for c in cs:
    P=np.column_stack([(c[:,1]+.5)/N-.5,(c[:,0]+.5)/N-.5])*S;L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    if L[-1]<60: continue
    u=0.
    while u<L[-1]:
        k=np.searchsorted(L,u);k=min(k,len(P)-1);x,z=P[k];g=np.array([at(gx,x,z),at(gz,x,z)]);g/=np.linalg.norm(g)+1e-6;o=-g # hacia el mar
        H=np.mean([at(T,x+g[0]*d,z+g[1]*d) for d in(8,13,18)]);dtr=at(td,x,z)
        if abs(x)>S/2-25 or abs(z)>S/2-25 or H<5.6 or AR2.contains(Point(x,z)) or RO2.contains(Point(x,z)): u+=5;continue
        # curvatura local → anchura máxima
        k2=min(np.searchsorted(L,u+22),len(P)-1);k0=max(np.searchsorted(L,u-22),0);ch=np.linalg.norm(P[k2]-P[k0])/max(L[k2]-L[k0],1);wm=60 if ch>.985 else 34 if ch>.93 else 22
        need=H+3.4;C=[];w=[]
        for n,a in W.items():
            d=dim(n);sc=need/d[1]
            smax={'mountainside':3.4,'rock_face_01':7.5,'rock_face_02':9.,'namaqualand_cliff_02':3.2,'coastal_cliff_02':2.3,'namaqualand_cliff_01':4.}[n];sc=np.clip(sc,smax*.38,smax)
            if d[0]*sc>wm*1.25: continue
            C.append((n,sc));w.append(a)
        n,sc=C[rs.choice(len(C),p=np.array(w)/sum(w))];d=dim(n);sc*=rs.uniform(.94,1.12);wd=d[0]*sc;ht=d[1]*sc
        yaw=math.atan2(o[0],o[1])+rs.uniform(-.12,.12);dep=(M[n]['hi'][2])*sc
        y0=-3.4-rs.uniform(0,.8);ba=-dep*.62+rs.uniform(-.6,1.)
        add(n,x+o[0]*ba,y0-M[n]['lo'][1]*sc,z+o[1]*ba,yaw,sc,rs.uniform(-.05,.09),rs.uniform(-.06,.06));tot+=1
        top=y0+ht
        t2=0
        while top<H-1.5 and t2<3: # hileras superiores
            t2+=1;ii=5.5*t2;hx,hz=x+g[0]*ii,z+g[1]*ii;m=rs.choice(['mountainside','rock_face_01','rock_face_02','namaqualand_cliff_02'],p=[.10,.28,.18,.44]);dd=dim(m);s2=np.clip((H-top+5)/dd[1],{'mountainside':1.3,'rock_face_01':3.,'rock_face_02':4.,'namaqualand_cliff_02':1.6}[m],{'mountainside':3.2,'rock_face_01':7.,'rock_face_02':8.5,'namaqualand_cliff_02':3.}[m]);
            add(m,hx,top-3.2-M[m]['lo'][1]*s2,hz,yaw+rs.uniform(-.15,.15),s2,rs.uniform(-.16,.0),rs.uniform(-.07,.07));top+=dd[1]*s2-3.2
        u+=wd*rs.uniform(.56,.72)
print('acantilado',tot,len(I))
# --- 2. paredes interiores empinadas ---
sl=np.hypot(gx,gz);cand=np.argwhere((sl>.95)&(T>14)&(td<420));rs.shuffle(cand);used=[]
for j,i in cand:
    x,z=((i+.5)/N-.5)*S,((j+.5)/N-.5)*S
    if len(used)>=150: break
    if VER_G[j,i]>.30 or SE.contains(Point(x,z)) or AR2.contains(Point(x,z)):continue
    if used and np.min(np.hypot(*(np.array(used)-[x,z]).T))<15: continue
    used.append((x,z));n=rs.choice(['mountainside','rock_face_01','rock_face_02','namaqualand_cliff_02','coast_land_rocks_02'],p=[.10,.26,.18,.40,.06]);sc=rs.uniform(*{'mountainside':(1.2,2.6),'rock_face_01':(2.6,5.5),'rock_face_02':(3.,6.5),'namaqualand_cliff_02':(1.2,2.2),'coast_land_rocks_02':(1.8,3.)}[n]);o=-np.array([gx[j,i],gz[j,i]]);o/=np.linalg.norm(o);d=dim(n);cy=(M[n]['lo'][1]+M[n]['hi'][1])/2*sc
    lean=(math.pi/2-math.atan(sl[j,i]))*.62;add(n,x-o[0]*d[2]*sc*.42,T[j,i]-cy-d[1]*sc*.06,z-o[1]*d[2]*sc*.42,math.atan2(o[0],o[1])+rs.uniform(-.25,.25),sc,-lean,rs.uniform(-.1,.1))
print('interior',len(used))
# --- raster de alturas de las rocas ---
@njit
def ras(P,ix,Z,N,S):
    for t in range(len(ix)):
        a,b,c=P[ix[t,0]],P[ix[t,1]],P[ix[t,2]];ax,az=(a[0]/S+.5)*N-.5,(a[2]/S+.5)*N-.5;bx,bz=(b[0]/S+.5)*N-.5,(b[2]/S+.5)*N-.5;cx,cz=(c[0]/S+.5)*N-.5,(c[2]/S+.5)*N-.5
        x0=max(0,int(math.floor(min(ax,bx,cx))));x1=min(N-1,int(math.ceil(max(ax,bx,cx))));z0=max(0,int(math.floor(min(az,bz,cz))));z1=min(N-1,int(math.ceil(max(az,bz,cz))));D=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz)
        if abs(D)<1e-9: continue
        for j in range(z0,z1+1):
            for i in range(x0,x1+1):
                u=((bz-cz)*(i-cx)+(cx-bx)*(j-cz))/D;v=((cz-az)*(i-cx)+(ax-cx)*(j-cz))/D;w=1-u-v
                if u>=-.02 and v>=-.02 and w>=-.02:
                    y=u*a[1]+v*b[1]+w*c[1]
                    if y>Z[j,i]: Z[j,i]=y
def raster(L):
    Z=np.full((N,N),-99.)
    for i in L:
        A,t=mat(i);m=M[i[0]];ras((m['p1']@A.T+t).astype(np.float64),m['ix1'].astype(np.int64),Z,N,S)
    return Z
Z=raster(I[:])
# --- 3. terreno que abraza la roca ---
w=(Z>2.).astype(np.float64);# valor deseado: justo bajo el borde superior
tgt=np.where(w>0,Z-.7,0);
near=cv2.distanceTransform((w<.5).astype(np.uint8),cv2.DIST_L2,5)*S/N
num=gf(tgt*w,7)+gf(tgt*w,3)*3;den=gf(w,7)+gf(w,3)*3;V=num/np.maximum(den,1e-4)
inl=T>.5;fall=np.clip(1-near/13,0,1);fall=fall*fall*(3-2*fall)
T2=np.where(inl&(w<.5),np.maximum(T,T*(1-fall)+np.maximum(V-near*.12,T*.6)*fall),T)
T2=np.where((w>0)&(T2>Z-.55),np.where(Z>1.2,np.minimum(T2,Z-.55),T2),T2)   # nunca asoma por delante de la roca
T2=np.where(inl,T2*.35+gf(T2,1.1)*.65,T2);T2=np.where((w>0)&inl,np.minimum(T2,np.maximum(Z-.5,-2)),T2)
# --- 4. escollos y bloques sueltos ---
def small(n,x,z,s,sink,yaw=None,al=.7):
    g=np.array([at(gx,x,z),at(gz,x,z)]);y=at(T2,x,z);p=math.atan(np.linalg.norm(g))*al;ya=rs.uniform(0,6.28) if yaw is None else yaw;add(n,x,y-sink*s-M[n]['lo'][1]*s*.0,z,ya,s,rs.uniform(-.12,.12),rs.uniform(-.12,.12));
cnt=0;tr=np.argwhere((T2>-5)&(T2<1.0)&(td>18.5)&(td<230)&(Z<1));rs.shuffle(tr);pl=[]
for j,i in tr:
    if cnt>=520: break
    x,z=((i+.5)/N-.5)*S,((j+.5)/N-.5)*S
    nr=near[j,i]
    if nr>30 and rs.rand()<.93: continue
    if OMV[j,i] and rs.rand()<.55:continue
    if -114<x<-12 and 205<z<229 or -14<x<48 and 150<z<232:continue   # delante de Carabeo el agua queda limpia
    if AR.distance(Point(x,z))<7 and not(RO.distance(Point(x,z))<4 and rs.rand()<.3):continue
    pr=np.exp(-nr/9)
    if rs.rand()>.12+pr: continue
    if pl and np.min(np.hypot(*(np.array(pl)-[x,z]).T))<3.2: continue
    pl.append((x,z));dp=-min(T2[j,i],0);n=rs.choice(['boulder_01','namaqualand_boulder_02','coast_land_rocks_02','coast_land_rocks_03'],p=[.36,.30,.18,.16]);b=dim(n);s=(dp+rs.uniform(.2,1.)**2*3.2+.5)/b[1]*1.15 if n[:2] in('bo','na') else rs.uniform(.8,1.7)
    if td[j,i]<24: s=min(s,(td[j,i]-15.5)/max(b[0],b[2])*2)
    small(n,x,z,np.clip(s,.5,5.5),.12);cnt+=1
# islotes afilados junto al circuito
C=json.load(open('tmp/course.json'));isl=0
for t in range(4000):
    if isl>=0: break
    k=rs.randint(len(C['x']));sd=rs.choice([-1,1]);d=rs.uniform(27,44);x=C['x'][k]-C['tz'][k]*d*sd;z=C['z'][k]+C['tx'][k]*d*sd
    if at(td,x,z)<26 or at(T2,x,z)>-3 or near[int((z/S+.5)*N),int((x/S+.5)*N)]<16 or any(i[0]=='mountainside' and i[9:]==['isl'] for i in[]): continue
    if any(math.hypot(x-a,z-b)<95 for a,b in pl[-0:] if False): continue
    if isl and np.min(np.hypot(*(np.array(IS)-[x,z]).T))<120: continue
    IS=[(x,z)] if not isl else IS+[(x,z)];isl+=1;a0=rs.uniform(0,6.28);hh=rs.uniform(.75,1.5)
    for q_ in range(5):
        a=a0+q_*2*math.pi/5+rs.uniform(-.2,.2);n=rs.choice(['mountainside','rock_face_01','rock_face_02']);s={'mountainside':.95,'rock_face_01':2.4,'rock_face_02':3.3}[n]*hh*rs.uniform(.8,1.2);r0=2.6*hh;add(n,x+math.sin(a)*r0*.35,-3.6-rs.uniform(0,1),z+math.cos(a)*r0*.35,a,s,-.24-rs.uniform(0,.16),rs.uniform(-.15,.15))
    for q_ in range(4):
        a=rs.uniform(0,6.28);n=rs.choice(['boulder_01','namaqualand_boulder_02']);s=rs.uniform(1.6,3.4)*hh**.5;add(n,x+math.sin(a)*5.4*hh,-1.7-rs.uniform(0,.8),z+math.cos(a)*5.4*hh,rs.uniform(0,6),s,rs.uniform(-.3,.3),rs.uniform(-.3,.3))
# bolos enormes al pie del acantilado, como en la costa real, y el Cototo
import sys;sys.path.insert(0,'/home/claude/geo');from comun import dec,lineas
from shapely.geometry import Polygon,Point
DN=json.load(open('/home/claude/geo/ner.json'));RP=[Polygon(l) for e in DN['O'] if e[1].get('nat') in('bare_rock','stone') for l in lineas(e,(-180,330)) if len(l)>3]
gr=0;ph=[]
for p in RP:
    if OMV[int(np.clip((p.centroid.y/S+.5)*N,0,N-1)),int(np.clip((p.centroid.x/S+.5)*N,0,N-1))]:continue
    n0=int(np.clip(p.area/70,2,26))
    for _ in range(n0*6):
        if n0<=0:break
        a,b,c_,d_=p.bounds;x=rs.uniform(a-3,c_+3);z=rs.uniform(b-6,d_+2)
        if p.distance(Point(x,z))>5 or at(td,x,z)<22 or at(T2,x,z)<-4.5 or at(T2,x,z)>7:continue
        if ph and np.min(np.hypot(*(np.array(ph)-[x,z]).T))<5.5:continue
        ph.append((x,z));n0-=1;gr+=1;n=rs.choice(['boulder_01','namaqualand_boulder_02','coast_land_rocks_02','rock_face_01'],p=[.36,.34,.14,.16]);s=rs.uniform(3.4,7.4) if n[:2] in('bo','na') else rs.uniform(1.4,2.4)
        s=min(s,(at(td,x,z)-17)/1.35 if n[:2] in('bo','na') else 9);add(n,x,at(T2,x,z)-.22*s-M[n]['lo'][1]*0,z,rs.uniform(0,6.28),s,rs.uniform(-.25,.25),rs.uniform(-.25,.25))
print('bolos',gr)
# pared de roca del Balcón de Europa: estratos en dos hileras, desde la Caletilla hasta la ladera de levante
from shapely.geometry import LineString as _LS
wl=_LS(nd.PLAZA_T[1:26]);u=1.5;kb=0
rb=np.random.RandomState(77)
while u<wl.length-1:
    a=np.array(wl.interpolate(u).coords[0]);b=np.array(wl.interpolate(u+.8).coords[0]);tv=(b-a)/np.hypot(*(b-a));o=np.array([-tv[1],tv[0]]);
    if Polygon(nd.PLAZA_T).buffer(0).contains(Point(*(a+o*1.))):o=-o
    en=math.hypot(a[0]-nd.CB[0],a[1]-nd.CB[1])<9
    for f_ in range(2):
        n=['coastal_cliff_02','rock_face_01','namaqualand_cliff_02'][(kb+f_)%3] if not en else ['rock_face_01','rock_face_02'][(kb+f_)%2];d=dim(n);w_=(10.5 if not en else 8.6)*rb.uniform(.95,1.15);sc=w_/d[0];sy=float(np.clip(6.9/(d[1]*sc),.6,1.9));q_=a+o*(.9-d[2]*sc*.5*(.62 if not en else .8))+tv*(f_*2.6)
        zc=(M[n]['hi'][2]+M[n]['lo'][2])/2*sc;add(n,q_[0]-o[0]*zc,4.1+f_*6.1,q_[1]-o[1]*zc,math.atan2(o[0],o[1])+rb.uniform(-.10,.10),sc,rb.uniform(-.03,.03),rb.uniform(-.03,.03),sy)
    kb+=1;u+=6.6 if not en else 5.2
print('pared del Balcón',kb*2)
# rocas que calzan el paseo por fuera
pp=_LS([p[:2] for p in nd.PASEO[4:]]);PG=Polygon([p[:2] for p in nd.PASEO]).buffer(0)
for v_ in np.arange(2,pp.length-1,2.7):
    a=np.array(pp.interpolate(v_).coords[0]);b=np.array(pp.interpolate(v_+.6).coords[0]);tv=(b-a)/np.hypot(*(b-a));o=np.array([-tv[1],tv[0]])
    if PG.contains(Point(*(a+o*1.5))):o=-o
    for k_ in range(2):
        q_=a+o*(3.9+k_*3.3+rb.uniform(-.4,.9))+tv*rb.uniform(-1.2,1.2)
        if at(td,q_[0],q_[1])<18 or AR.buffer(-1.5).contains(Point(*q_)):continue
        n=['boulder_01','namaqualand_boulder_02','coast_land_rocks_02','namaqualand_boulder_02'][rb.randint(4)];s_=rb.uniform(3.2,5.2) if n[:2] in('bo','na') else rb.uniform(1.,1.6);add(n,q_[0],(3.1-k_*2.3)-rb.uniform(.5,1.4)-.25*s_,q_[1],rb.uniform(0,6.28),s_,rb.uniform(-.25,.25),rb.uniform(-.25,.25),rb.uniform(.8,1.2))
# peñascos digitalizados: uno o dos bolos grandes que llenan el contorno y otros más pequeños que rompen la silueta
np_=0
for p,h in nd.LOMAS:
    # peñones exentos de cima plana: una sola pieza a la medida del contorno, y tres piedras al pie por el lado de tierra
    m=p.minimum_rotated_rectangle;C=np.array(m.exterior.coords)[:4];e1,e2=C[1]-C[0],C[2]-C[1]
    if np.hypot(*e1)<np.hypot(*e2):e1,e2=e2,e1
    L1,L2=np.hypot(*e1),np.hypot(*e2);c=np.array(m.centroid.coords[0]);y0=min(at(T,c[0]+a,c[1]+b) for a in(-L2*.4,0,L2*.4) for b in(-L2*.4,0,L2*.4));y0=float(np.clip(y0-.5,-4.2,2.));hi=M['boulder_01~loma']['hi'];ya=math.atan2(e1[0],e1[1])
    add('boulder_01~loma',c[0],y0,c[1],ya,L2*.5/.98,0,0,(h-y0)/hi[1]/(L2*.5/.98),L1/L2);np_+=1
for p,h in nd.ROCAS:
    m=p.minimum_rotated_rectangle;C=np.array(m.exterior.coords)[:4];e1,e2=C[1]-C[0],C[2]-C[1]
    if np.hypot(*e1)<np.hypot(*e2):e1,e2=e2,e1
    L1,L2=np.hypot(*e1),np.hypot(*e2);e1/=L1;c=np.array([p.centroid.x,p.centroid.y]);nb=2 if L1/L2>1.75 and L1>9 else 1;rs0=np.random.RandomState(int(abs(c[0]*7+c[1]*3))%9999)
    for b in range(nb):
        q_=c+e1*((b-.5)*L1*.42 if nb>1 else 0);l1=L1/(1 if nb<2 else 1.62)*1.10;l2=L2*1.12;hh=h*(1. if b==0 else .82);al=l1/l2
        n='namaqualand_boulder_02' if al>1.62 else 'boulder_01';dx,dy,dz=dim(n);ya=math.atan2(e1[0],e1[1]) if n=='boulder_01' else math.atan2(-e1[1],e1[0])   # eje largo: z en boulder_01, x en el otro
        if rs0.rand()<.5:ya+=math.pi
        s_=math.sqrt((l1/max(dx,dz))*(l2/min(dx,dz)));y0=min(at(T2,*(q_+d_)) for d_ in np.array([[0,0],[l1*.35,0],[-l1*.35,0],[0,l2*.35],[0,-l2*.35]]))
        y0=float(np.clip(y0,-3.2,2.2)) if hh<12 else float(np.clip(y0,-3.2,3.));sy=np.clip((hh-y0+.4)/(dy*s_),.55,1.9);add(n,q_[0],y0-.4-M[n]['lo'][1]*s_*sy*.0,q_[1],ya,s_,rs0.uniform(-.09,.09),rs0.uniform(-.09,.09),sy);np_+=1
    bo=p.exterior;k_=int(np.clip(bo.length/(5.2 if h>5 else 4.2),2,12))
    for t in range(k_):
        g=bo.interpolate((t+rs0.uniform(.1,.9))/k_,normalized=True);v=c-np.array([g.x,g.y]);v/=np.linalg.norm(v)+1e-6;x,z=np.array([g.x,g.y])+v*rs0.uniform(-.6,1.4);n=['boulder_01','namaqualand_boulder_02','coast_land_rocks_02'][rs0.choice(3,p=[.5,.38,.12])];s_=min(L2,9.)*rs0.uniform(.16,.44)*(1 if n[0]!='c' else .22)
        if at(td,x,z)<17 or -70<x<-12 and z<231 or -114<x<-86 and z<236:continue
        y=at(T,x,z) if at(T,x,z)<2.5 else min(at(T,x,z),h*.35);add(n,x,max(y,-3.)-.22*s_,z,rs0.uniform(0,6.28),s_,rs0.uniform(-.3,.3),rs0.uniform(-.3,.3),rs0.uniform(.8,1.35));np_+=1
print('peñascos',np_)
print('sueltos',cnt,'islotes',isl)
# --- 5. ladera: el terreno solo sube junto a la roca donde ya es alto, barrancos y crestas en lo empinado, y mas paredes escaneadas ---
lib=np.maximum(T2-T,0);tope=.6+1.5*np.clip(T-2.5,0,30);T3=np.where(inl,np.minimum(T2,T+np.maximum(tope,0)),T2);T3=np.where(inl&(T3<T2),T3*.4+gf(T3,1.)*.6,T3)
def rid(f,sd,o=4):
    r=np.random.RandomState(sd);v=0;a=1.;tt=0
    for i in range(o):
        n=int(np.ceil(S/f*2**i))+3;g=cv2.resize(r.rand(n,n).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC);v=v+a*(1-np.abs(2*g-1));tt+=a;a*=.52
    return v/tt-.6
gz3,gx3=np.gradient(gf(T3,2.),S/N);s3=np.hypot(gx3,gz3);mk=np.clip((s3-.28)/.5,0,1)*np.clip((T3-1.5)/3,0,1)*np.clip((td-20)/8,0,1);mk=gf(mk,1.5)
T3=T3+mk*(rid(19,71)*4.2+rid(6.5,72,3)*1.5);Zc=cv2.morphologyEx(Z.astype(np.float32),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));T3=np.where((Zc>2)&inl,np.minimum(T3,np.maximum(Zc-.5,-2)),T3)
for q in I:   # las piezas sueltas de la orilla siguen al suelo si ha bajado
    if q[0][:2] in('bo','na','co') and q[7]<8:
        dy=at(T3,q[1],q[3])-at(T2,q[1],q[3])
        if dy<-.15 and q[2]<at(T2,q[1],q[3])+1.5:q[2]+=float(dy)
T3=np.where(inl,cv2.medianBlur(T3.astype(np.float32),5),T3)
Z1=raster(I);libre=(Z1<T3-.2);ED=json.load(open('/home/claude/geo/ner.json'));import cv2 as _c
suelo=_c.imread('/home/claude/geo/out/suelo_ner.webp')[::-1];casa=_c.distanceTransform(((suelo[...,1]>200)&(suelo[...,2]>200)).astype(np.uint8)^1,_c.DIST_L2,5)*S/N
gz3,gx3=np.gradient(gf(T3,3.),S/N);s3=np.hypot(gx3,gz3);cand=np.argwhere((s3>.55)&(T3>3.)&(td<520)&(td>24)&(casa>3.5)&libre&(suelo[...,0]<90)&(VER_G<.28));pr=s3[cand[:,0],cand[:,1]]*np.exp(-td[cand[:,0],cand[:,1]]/220);ord_=np.argsort(-pr*rs.uniform(.5,1,len(pr)));used2=[];tree=np.zeros((N,N),bool)
for q_ in ord_:
    if len(used2)>=230:break
    j,i=cand[q_]
    if tree[j,i]:continue
    x,z=((i+.5)/N-.5)*S,((j+.5)/N-.5)*S;r_=8;tree[max(0,j-r_):j+r_+1,max(0,i-r_):i+r_+1]=1
    if SE.contains(Point(x,z)) or AR2.contains(Point(x,z)):continue
    n=rs.choice(['mountainside','rock_face_01','rock_face_02','namaqualand_cliff_02'],p=[.12,.27,.18,.43]);sc=rs.uniform(*{'mountainside':(.9,1.9),'rock_face_01':(2.,4.2),'rock_face_02':(2.4,5.),'namaqualand_cliff_02':(.9,1.7),'coastal_cliff_02':(.7,1.2)}[n]);d_=dim(n)
    sc=min(sc,(casa[j,i]+2.)/(d_[0]*.5));o=-np.array([gx3[j,i],gz3[j,i]]);o/=np.linalg.norm(o);cy=(M[n]['lo'][1]+M[n]['hi'][1])/2*sc;lean=(math.pi/2-math.atan(s3[j,i]))*.62
    used2.append(1);add(n,x-o[0]*d_[2]*sc*.42,T3[j,i]-cy-d_[1]*sc*.06,z-o[1]*d_[2]*sc*.42,math.atan2(o[0],o[1])+rs.uniform(-.3,.3),sc,-lean,rs.uniform(-.12,.12))
T3=np.where(inl,cv2.medianBlur(T3.astype(np.float32),5),T3);k_=np.ones((5,5),np.uint8);T3=np.where(inl&(td>8),np.minimum(T3,cv2.dilate(cv2.erode(T3.astype(np.float32),k_),k_)+1.2),T3)   # sin agujas
print('laderas',len(used2),'terreno: baja',float((T2-T3).max()),'sube',float((T3-T2).max()));T2=T3
Z=raster(I)
from comun import px as _px
def _pin(ps,b):
    m=np.zeros((N,N),np.uint8)
    for p in ps:
        g=p.buffer(b)
        for q_ in(g.geoms if hasattr(g,'geoms') else [g]):cv2.fillPoly(m,[_px(np.array(q_.exterior.coords),N)],255,cv2.LINE_8,4)
    return m
from shapely.geometry import LineString as _L
lla=np.maximum(_pin([AR],0),_pin([_L(a).buffer(w*.5+.9) for a,w in nd.SENDAS],0)).astype(np.float32)/255;lla*=1-_pin([RO],.4).astype(np.float32)/255;lla=gf(lla,.8)
T2=T2*(1-lla)+np.minimum(T2,T+.05)*lla;T2=np.where(lla>.5,np.maximum(T2,T-.3),T2)   # la arena y el paseo quedan llanos
U=np.maximum(T2,np.where(Z>-20,Z,-99))
# comprobar pasillo libre
bad=(U>-1.2)&(td<15);bj=np.argwhere(bad);print('obstaculos en pasillo',bad.sum(),[(round(((b+.5)/N-.5)*S),round(((a+.5)/N-.5)*S)) for a,b in bj[:6]])
for i in list(I):
    if at(td,i[1],i[3])<16: print('quito',i[0]);I.remove(i)
if bad.any():
    bp=(np.argwhere(bad)+.5)/N*S-S/2;q0=0
    for i in list(I):
        if np.min(np.hypot(bp[:,1]-i[1],bp[:,0]-i[3]))<M[i[0]]['hi'][0]*i[7]*1.6+8 and ((raster([i])>-1.2)&(td<15)).any():I.remove(i);q0+=1
    Z=raster(I);U=np.maximum(T2,np.where(Z>-20,Z,-99));print('retirados',q0,'quedan',((U>-1.2)&(td<15)).sum())
np.savez('tmp/world.npz',T=T2.astype(np.float32),U=U.astype(np.float32),Z=Z.astype(np.float32),td=td);json.dump(I,open('tmp/inst.json','w'))
def shade(H,o):
    gy,g=np.gradient(H,S/N);n=np.stack([-g,np.ones_like(g),-gy],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);L=np.array([-.5,.6,-.6]);L/=np.linalg.norm(L);im=np.repeat(np.clip(n@L,0,1)[...,None],3,-1)*.85;im[H<0]=np.stack([.55+H[H<0]/60,.4+H[H<0]/70,.15+H[H<0]*0],-1);im[td<1.5]=(0,0,1);cv2.imwrite(o,(np.clip(im,0,1)*255).astype(np.uint8)[700:1700,500:1500])
shade(U,'tmp/world.jpg');print(len(I))

# rocas escaneadas para Santander y San Sebastián: cortados, plataforma, escollera y bloques sueltos
import numpy as np,json,math,cv2,glob,sys
from numba import njit
from skimage import measure
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
k=sys.argv[1];san=k=='san';S=1844.;N=2048;q=np.load(f'out/terr_{k}.npz');T=q['h'].astype(np.float64);td=q['td'];d=q['d'];pl=q['pl'];dl=q['dl'];bosq=gf(q['bosq'].astype(np.float32),2.);esq=q['esq'];rs=np.random.RandomState(11);C=np.load(f'out/ciu_{k}.npz')
su=cv2.imread(f'out/suelo_{k}.webp')[::-1];casa=cv2.distanceTransform(((su[...,1]>200)&(su[...,2]>200)).astype(np.uint8)^1,cv2.DIST_L2,5)*S/N
def at(A,x,z):return mc(A,[[(z/S+.5)*N-.5],[(x/S+.5)*N-.5]],order=1,mode='nearest')[0]
M={}
for n in('boulder_01','namaqualand_boulder_02','coast_land_rocks_02','coast_land_rocks_03','mountainside','rock_face_01','rock_face_02','namaqualand_cliff_02','coastal_cliff_02','namaqualand_cliff_01'):
    D=np.load(f'tmpn/tmp/{n}.npz');M[n]=dict(D);p=D['p0'];M[n]['lo']=p.min(0);M[n]['hi']=p.max(0)
gs=gf(T,3);gz,gx=np.gradient(gs,S/N);I=[]
def add(n,x,y,z,yaw,s,pitch=0,roll=0,sy=1,sz=None):I.append([n,float(x),float(y),float(z),float(yaw),float(pitch),float(roll),float(s),float(sy)]+([float(sz)] if sz else []))
def mat(i):
    n,x,y,z,ya,pi,ro,s,sy=i[:9];c,k=math.cos,math.sin;Ry=np.array([[c(ya),0,k(ya)],[0,1,0],[-k(ya),0,c(ya)]]);Rx=np.array([[1,0,0],[0,c(pi),-k(pi)],[0,k(pi),c(pi)]]);Rz=np.array([[c(ro),-k(ro),0],[k(ro),c(ro),0],[0,0,1]]);return Ry@Rx@Rz@np.diag([s,s*sy,s*(i[9] if len(i)>9 else 1)]),np.array([x,y,z])
dim=lambda n:M[n]['hi']-M[n]['lo']
@njit
def ras(P,ix,Z,N,S):
    for t in range(len(ix)):
        a,b,c=P[ix[t,0]],P[ix[t,1]],P[ix[t,2]];ax,az=(a[0]/S+.5)*N-.5,(a[2]/S+.5)*N-.5;bx,bz=(b[0]/S+.5)*N-.5,(b[2]/S+.5)*N-.5;cx,cz=(c[0]/S+.5)*N-.5,(c[2]/S+.5)*N-.5
        x0=max(0,int(math.floor(min(ax,bx,cx))));x1=min(N-1,int(math.ceil(max(ax,bx,cx))));z0=max(0,int(math.floor(min(az,bz,cz))));z1=min(N-1,int(math.ceil(max(az,bz,cz))));D=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz)
        if abs(D)<1e-9:continue
        for j in range(z0,z1+1):
            for i in range(x0,x1+1):
                u=((bz-cz)*(i-cx)+(cx-bx)*(j-cz))/D;v=((cz-az)*(i-cx)+(ax-cx)*(j-cz))/D;w=1-u-v
                if u>=-.02 and v>=-.02 and w>=-.02:
                    y=u*a[1]+v*b[1]+w*c[1]
                    if y>Z[j,i]:Z[j,i]=y
def raster(L):
    Z=np.full((N,N),-99.)
    for i in L:A,t=mat(i);m=M[i[0]];ras((m['p1']@A.T+t).astype(np.float64),m['ix1'].astype(np.int64),Z,N,S)
    return Z
PA={'mountainside':.7,'rock_face_01':2.2,'rock_face_02':1.4,'namaqualand_cliff_02':3.0,'coastal_cliff_02':3.0,'namaqualand_cliff_01':.5}
# --- 1. pies de cortado: contorno de la base del escarpe, no de la orilla (hay plataforma delante) ---
tot=0;ya=np.zeros((N,N),bool)
cand=np.argwhere((q['dm']>9)&(esq>.45)&(T>2.)&(d<(34 if k=='vig' else 90))&(td<560)&(casa>3)&(pl<.2));gm=np.hypot(gx,gz);pr=gm[cand[:,0],cand[:,1]]*rs.uniform(.6,1,len(cand));
for o_ in np.argsort(-pr):
    j,i=cand[o_]
    if ya[j,i]:continue
    x,z=((i+.5)/N-.5)*S,((j+.5)/N-.5)*S
    if max(abs(x),abs(z))>S/2-22:continue
    g=np.array([gx[j,i],gz[j,i]]);g/=np.linalg.norm(g)+1e-6;o=-g;lo=min(at(T,x+o[0]*u,z+o[1]*u) for u in(2,5,8));hi=max(at(T,x+g[0]*u,z+g[1]*u) for u in(3,6,9));H=hi-lo
    if H<3.4:continue
    n=rs.choice(list(PA),p=np.array(list(PA.values()))/sum(PA.values()));dd=dim(n);sc=float(np.clip((H+2.2)/dd[1],{'mountainside':1.1,'rock_face_01':2.4,'rock_face_02':3.,'namaqualand_cliff_02':1.,'coastal_cliff_02':.75,'namaqualand_cliff_01':1.3}[n],{'mountainside':3.2,'rock_face_01':6.5,'rock_face_02':7.5,'namaqualand_cliff_02':2.8,'coastal_cliff_02':2.1,'namaqualand_cliff_01':3.4}[n]))*rs.uniform(.94,1.1);wd=dd[0]*sc
    if wd>30:sc*=30/wd;wd=30
    sy=float(np.clip((H+2.4)/(dd[1]*sc),.7,1.5));dep=M[n]['hi'][2]*sc;add(n,x-o[0]*dep*.5,lo-1.3-M[n]['lo'][1]*sc*sy,z-o[1]*dep*.5,math.atan2(o[0],o[1])+rs.uniform(-.14,.14),sc,rs.uniform(-.10,.04),rs.uniform(-.06,.06),sy);tot+=1
    r=int(wd*.36/S*N)+2;cv2.circle(yy:=ya.astype(np.uint8),(int(i),int(j)),r,1,-1);ya=yy>0
print('cortados',tot)
# --- 1b. lo empinado que siga sin roca escaneada se forra pieza a pieza, tumbada según la ladera ---
PB={'rock_face_02':1.0,'coastal_cliff_02':1.3,'namaqualand_cliff_02':1.3,'mountainside':1.1,'rock_face_01':.9};Q={}
for n in PB:
    p=M[n]['p1'];lo,hi=M[n]['lo'],M[n]['hi'];ce=(lo+hi)/2;w_=np.abs(p-ce)<(hi-lo)*.22;Q[n]=np.array([ce[0],ce[1],np.median(p[w_[:,0]&w_[:,1],2])])
nf=0
for vu in range(4):
    Zc=raster(I);falta=(q['dm']>8)&((bosq<.45)|(gm>1.05))&(gm>.60)&(T>2.4)&(d<105)&(td<600)&(casa>2.2)&(pl<.2)&(Zc<T-.1);falta&=(k!='vig')|((d<38)&(gm>.72)&(bosq<.5));falta=cv2.erode(falta.astype(np.uint8),np.ones((3,3),np.uint8))>0;ca=np.argwhere(falta);rs.shuffle(ca);oc=np.zeros((N,N),np.uint8);k0=nf
    for j,i in ca:
        if oc[j,i]:continue
        x,z=((i+.5)/N-.5)*S,((j+.5)/N-.5)*S
        if max(abs(x),abs(z))>S/2-20:continue
        g=np.array([gx[j,i],gz[j,i]]);m_=np.linalg.norm(g);g/=m_+1e-6;h=float(np.clip(at(T,x+g[0]*5,z+g[1]*5)-at(T,x-g[0]*5,z-g[1]*5)+2.6,4.6,12.5));n=rs.choice(list(PB),p=np.array(list(PB.values()))/sum(PB.values()));dd=dim(n);sl=math.atan(m_);sc=h/max(.55,math.sin(sl))/dd[1]*rs.uniform(.92,1.15);sc=min(sc,17/dd[0]);pit=-(math.pi/2-sl)*.88+rs.uniform(-.07,.07);ya_=math.atan2(-g[0],-g[1])+rs.uniform(-.2,.2);I.append([n,0.,0.,0.,ya_,pit,rs.uniform(-.12,.12),float(sc),float(rs.uniform(.92,1.12))]);A,_=mat(I[-1]);nr=np.array([-g[0]*math.sin(sl),math.cos(sl),-g[1]*math.sin(sl)]);t=np.array([x,T[j,i],z])+nr*.35-A@Q[n];I[-1][1:4]=[float(v) for v in t];nf+=1;cv2.circle(oc,(int(i),int(j)),int(max(3.,dd[0]*sc*.40)/S*N)+1,1,-1)
    print('forro',vu,nf-k0,'queda',int(falta.sum()*(S/N)**2),'m2')
    if nf-k0<20:break
tot+=nf
# --- 2. plataforma y bloques al pie: piedra grande junto al agua ---
Z=raster(I)
def suelta(m,mx,sep,esc,nom,pp,hun=.24,plano=False):
    can=np.argwhere(m);rs.shuffle(can);oc=np.zeros((N,N),bool);n=0
    for j,i in can:
        if n>=mx:break
        if oc[j,i]:continue
        x,z=((i+.5)/N-.5)*S,((j+.5)/N-.5)*S
        if max(abs(x),abs(z))>S/2-10:continue
        a=rs.choice(nom,p=pp);b=dim(a);s=esc(j,i,a)
        if s<=0:continue
        r=max(1,int(sep*s*max(b[0],b[2])*.5/S*N));oc[max(0,j-r):j+r+1,max(0,i-r):i+r+1]=1
        y=T[j,i];g=np.array([gx[j,i],gz[j,i]]);add(a,x,y-hun*s*(b[1] if plano else 1.),z,rs.uniform(0,6.28),s,rs.uniform(-.16,.16)*(0.5 if plano else 1),rs.uniform(-.16,.16)*(.5 if plano else 1),rs.uniform(.75,1.2));n+=1
    return n
bo=['boulder_01','namaqualand_boulder_02'];es=lambda lo,hi,ex=2.:lambda j,i,a:(lo+(hi-lo)*rs.rand()**ex)*(1. if a[:2] in('bo','na') else .42)
dpl=cv2.distanceTransform((pl<.5).astype(np.uint8),cv2.DIST_L2,5)*S/N;rocosa=(q['dm']>7)&(pl<.15)&(dl>13)&(casa>4)&(dpl>(9+6*rs.rand(N,N)))
puerto=np.zeros((N,N),bool)
ax=((np.arange(N)+.5)/N-.5)*S;X_,Z_=np.meshgrid(ax,ax)
if k=='vig':puerto=q['mu']
if k=='don':puerto=((np.abs(X_+532)<98)&(np.abs(Z_-190)<74))|((X_<-600)&(X_>-815)&(Z_<140)&(Z_>-40))
n1=suelta(rocosa&~puerto&(d>-7)&(d<10)&(T>-3.2)&(T<2.6)&(td<520)&(td>24),1050 if san else 900,.95,es(1.0,5.2,2.2),['boulder_01','namaqualand_boulder_02','coast_land_rocks_02','coast_land_rocks_03'],[.30,.30,.22,.18])
n2=suelta(rocosa&~puerto&(d>4)&(d<34)&(esq<.4)&(bosq<.3)&(T>1.2)&(T<9)&(td<430)&(gm>.10),320,1.5,es(.7,3.0,2.4),['boulder_01','namaqualand_boulder_02','coast_land_rocks_02','coast_land_rocks_03'],[.3,.26,.24,.20])
# --- 3. escollera de los espigones ---
esc=(dl>2.6)&(dl<8.6)&(d<9)&(T<2.6 if san else T<3.3)&(T>-1.6);n3=suelta(esc&(td>14),620,.62,es(1.1,1.9,1.),bo,[.5,.5],.2)
n4=0
if k=='don':   # defensa del Paseo Nuevo y del Peine del Viento
    pn=(d>-6)&(d<4)&~puerto&(((X_<-380)&(Z_>380))|((X_>470)&(X_<560)&(Z_>-60)&(Z_<130)));n4=suelta(pn&(td>22)&(td<700)&(T>-3),420,.7,es(1.4,3.2,1.3),bo,[.5,.5],.2)
print('sueltas',n1,n2,'escollera',n3,n4)
# --- 4. el terreno abraza la roca ---
Z=raster(I);w=(Z>1.4)&(esq>.05);cl=raster([i for i in I[:tot]]);near=cv2.distanceTransform((cl<1).astype(np.uint8),cv2.DIST_L2,5)*S/N
T2=np.where((cl>T-2.5)&(cl>1.),np.minimum(T,cl-.45),T);T2=np.where(d>0,cv2.medianBlur(T2.astype(np.float32),5),T2);T2=np.where((d>0)&(near<5),T2*.4+gf(T2,1.)*.6,T2);T2=np.where((cl>1)&(T2>cl-.4),np.minimum(T2,cl-.4),T2)
T2=np.where(pl>.35,T,T2)
def libre():
    U=np.maximum(T2,np.where(Z>-20,Z,-99));return U,(U>-1.2)&(td<15)
U,bad=libre();print('en el pasillo',int(bad.sum()))
for i in list(I):
    if at(td,i[1],i[3])<16:I.remove(i)
if bad.any():
    bp=(np.argwhere(bad)+.5)/N*S-S/2
    for i in list(I):
        if np.min(np.hypot(bp[:,1]-i[1],bp[:,0]-i[3]))<30 and ((raster([i])>-1.2)&(td<15)).any():I.remove(i)
    Z=raster(I);U,bad=libre();print('queda',int(bad.sum()),'terreno',int(((T2>-1.2)&(td<15)).sum()))
np.savez(f'out/world_{k}.npz',T=T2.astype(np.float32),U=U.astype(np.float32),Z=Z.astype(np.float32),td=td)
json.dump([[a if isinstance(a,str) else round(a,3) for a in i] for i in I],open(f'out/inst_{k}.json','w'));print('piezas',len(I))
gy,g=np.gradient(U,S/N);n=np.stack([-g,np.ones_like(g),-gy],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);L=np.clip(n@(np.array([-.5,.6,.6])/np.linalg.norm([.5,.6,.6])),0,1);im=np.repeat(L[...,None],3,-1);im[U<0]=(.45,.3,.12);cv2.imwrite(f'v_{k}_r.jpg',(im[::-1,::-1]*255).astype(np.uint8))

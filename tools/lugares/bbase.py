# Ría de Bilbao: el centro (B) girado para que la ría vaya en diagonal y ensanchada, unido por una costura al tramo del Puente Colgante (P)
from comun import *
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
N=2048;ax=((np.arange(N)+.5)/N-.5)*S;X,Z=np.meshgrid(ax,ax)
LA,LO=43.2680,-2.9390;KX=111320*math.cos(math.radians(LA));KZ=110950
bpx=lambda x,y:np.array([(LO-(-2.9580+x/1950*.0360))*KX,((43.2750-y/1036*.0140)-LA)*KZ])      # píxeles de orto_bil/B.png a metros reales
ppx=lambda x,y:np.array([(LO-(-3.0275+x/1136*.0210))*KX,((43.3300-y/999*.0135)-LA)*KZ])
#            punto real, punto del juego, escala, giro (del oeste hacia el norte)
B=dict(r=bpx(1100,560),g=np.array([-215.,-262.]),s=.78,a=math.radians(39.));P=dict(r=ppx(561,500),g=np.array([652.,452.]),s=.80,a=math.radians(3.))
PT={'B':B,'P':P}
def sim(p,a):
    q=PT[p];a=(np.asarray(a,float)-q['r'])*q['s'];c,s=math.cos(q['a']),math.sin(q['a']);return np.stack([a[...,0]*c-a[...,1]*s,a[...,0]*s+a[...,1]*c],-1)+q['g']
def des(p,w):
    q=PT[p];a=np.asarray(w,float)-q['g'];c,s=math.cos(q['a']),math.sin(q['a']);return np.stack([a[...,0]*c+a[...,1]*s,-a[...,0]*s+a[...,1]*c],-1)/q['s']+q['r']
# eje de la ría en el centro, en píxeles de la foto
EJE_=[(1905,1030),(1868,930),(1845,868),(1790,785),(1735,725),(1640,640),(1560,555),(1480,478),(1400,425),(1290,392),(1145,384),(1040,398),(940,425),(800,482),(700,528),(620,560),(540,592),(455,622),(380,645),(300,660)]
EJE=np.array([sim('B',bpx(*p)) for p in EJE_]);ANCHO=30.
COST=np.array([(-900,1700),(110,560),(262,400),(405,222),(512,108),(655,62),(790,-120),(1700,-900)],float)   # costura; al noroeste manda Portugalete
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t
def lado(x,z,C=COST):
    x,z=np.asarray(x,float),np.asarray(z,float);b=np.full(x.shape,1e9);s=np.zeros(x.shape)
    for a,c in zip(C[:-1],C[1:]):
        v=c-a;t=np.clip(((x-a[0])*v[0]+(z-a[1])*v[1])/(v@v),0,1);dx,dz=x-a[0]-v[0]*t,z-a[1]-v[1]*t;q=np.hypot(dx,dz);m=q<b;b=np.where(m,q,b);s=np.where(m,np.sign(v[0]*(z-a[1])-v[1]*(x-a[0])),s)
    return b*s      # >0: lado de Portugalete
# ensanche: empuja las dos orillas hacia fuera; se guarda en una malla de 8 m
_g=8.;_m=np.arange(-2600,2600+_g,_g);GX,GZ=np.meshgrid(_m,_m)
def _malla():
    f=lado(GX,GZ,EJE);n=gf(f,5.);gz,gx=np.gradient(n,_g);q=np.hypot(gx,gz)+1e-6;gx/=np.maximum(q,.35);gz/=np.maximum(q,.35);W=58.
    h=np.clip(f/W,-1,1)*np.where(np.abs(f)>W,1-ss(220,900,np.abs(f)),1);k=ANCHO*(1-ss(-60,150,lado(GX,GZ)))*h
    return k*gx,k*gz
DX,DZ=_malla()
def _d(w):
    i=((w[...,0]+2600)/_g).ravel();j=((w[...,1]+2600)/_g).ravel();sh=w.shape[:-1];return np.stack([mc(D_,[j,i],order=1,mode='nearest').reshape(sh) for D_ in(DX,DZ)],-1)
def juego(p,a):
    u=sim(p,a);w=u.copy()
    for _ in range(26):w=u+_d(w)
    return w
def real(p,x,z):
    w=np.stack([np.asarray(x,float),np.asarray(z,float)],-1);r=des(p,w-_d(w));return r[...,0],r[...,1]
def lonlat(x,z):return LO-np.asarray(x)/KX,LA+np.asarray(z)/KZ
OB={'B':(-2.9580,-2.9220,43.2610,43.2750),'P':(-3.0275,-3.0065,43.3165,43.3300),'W':(-2.980,-2.900,43.250,43.286)}
def fotoR(x,z,suave=.8):
    lo,la=lonlat(x,z);I=np.zeros((*np.shape(x),3),np.float32);C=np.zeros(np.shape(x),np.float32)
    for n,k in(('B',1.),('P',1.),('W',1e-3)):
        a=cv2.imread(f'orto_bil/{n}.png');h,w=a.shape[:2];b=OB[n];r=(b[1]-b[0])*KX/w;a=cv2.GaussianBlur(a,(0,0),max(.3,suave/r)).astype(np.float32) if suave/r>.35 else a.astype(np.float32)
        u=((lo-b[0])/(b[1]-b[0])*w-.5).astype(np.float32);v=((b[3]-la)/(b[3]-b[2])*h-.5).astype(np.float32);e=np.clip(np.minimum.reduce([u,v,w-1-u,h-1-v])/(30. if k==1 else 8.),0,1)*k
        I+=cv2.remap(a,u,v,cv2.INTER_LINEAR)*e[...,None];C+=e
    return I/np.maximum(C,1e-9)[...,None],C>1e-6
def foto(x,z,suave=.8,f=9.):
    w=ss(-f,f,lado(x,z));A,a=fotoR(*real('B',x,z),suave);Q,q=fotoR(*real('P',x,z),suave);w=w[...,None];return A*(1-w)+Q*w,(a&(w[...,0]<1))|(q&(w[...,0]>0))
_z={}
def _npz(n):
    if n not in _z:
        q=np.load(f'bil_{n}.npz');_z[n]=(q['a'],q['w'])
    return _z[n]
def muestra(n,x,z,sg=0):
    a,w=_npz(n);a=gf(a,sg) if sg else a;lo,la=lonlat(x,z);i=(lo-w[0])/(w[1]-w[0])*a.shape[1]-.5;j=(w[3]-la)/(w[3]-w[2])*a.shape[0]-.5
    v=mc(a,[j,i],order=1,mode='nearest');return v,np.minimum.reduce([i,j,a.shape[1]-1-i,a.shape[0]-1-j])
def alt(x,z,sg=0):
    H=np.zeros(np.shape(x));W=np.zeros(np.shape(x))
    for n,k,q in(('a1',1,1),('a2',1,1),('a3',1,1),('a4',1,1),('p1',1,14),('m1',1e-2,1),('m2',1e-2,1),('f1',1e-4,2)):
        v,b=muestra(n,x,z,sg if k==1 else 0);w=np.clip((b+(1. if n[0] in 'am' else .5))/q,0,1)*k;H+=v*w;W+=w
    return np.where(W>0,H/np.maximum(W,1e-12),0)
def pinta(P,n=N,v=255,I=None):
    I=np.zeros((n,n),np.uint8) if I is None else I
    for p in P:
        for q in(p.geoms if hasattr(p,'geoms') else [p]):
            if q.is_empty or q.geom_type!='Polygon':continue
            cv2.fillPoly(I,[px(np.array(r.coords),n) for r in [q.exterior,*q.interiors]],v,cv2.LINE_8,4)
    return I
_D=None
def carga():
    global _D
    if _D is None:_D=json.load(open('bil.json'))
    return _D
def polR(e):return polis(e,(0,0))
def linR(e):return lineas(e,(0,0))
if __name__=='__main__':
    n=1300;q=S*1.12;a=((np.arange(n)+.5)/n-.5)*q;x,z=np.meshgrid(-a,-a);I,M=foto(x,z,1.);I=I.clip(0,255).astype(np.uint8);T=lambda a:np.round((.5-np.asarray(a)/q)*n*16).astype(np.int32)
    cv2.polylines(I,[T(COST)],False,(255,0,255),2,cv2.LINE_AA,4);cv2.polylines(I,[T(EJE)],False,(0,255,255),1,cv2.LINE_AA,4);cv2.rectangle(I,tuple(T([922,922]).tolist()),tuple(T([-922,-922]).tolist()),(255,255,255),2,cv2.LINE_AA,4)
    for v in range(-900,901,100):
        a,b=T([v,922])//16;cv2.putText(I,str(v),(int(a)-12,int(b)+14),0,.4,(255,255,255),1,cv2.LINE_AA);a,b=T([922,v])//16;cv2.putText(I,str(v),(int(a)+3,int(b)+4),0,.4,(255,255,255),1,cv2.LINE_AA)
    cv2.imwrite('/tmp/v.jpg',I)

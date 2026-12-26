# Ría de Vigo: dos trozos reales (A Guía y Rande) a escala .75, unidos por una costura; alturas, foto y planos en coordenadas del juego
from comun import *
import glob
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
N=2048;ax=((np.arange(N)+.5)/N-.5)*S;X,Z=np.meshgrid(ax,ax)
LA,LO=42.268,-8.690;KX=111320*math.cos(math.radians(LA));KZ=110950
G=np.array([980.,-1380.]),np.array([470.,-640.]),.75
R=np.array([-2432.,2190.]),np.array([-560.,560.]),.75
COST=np.array([(-9400,-3560),(-1400,-640),(-922,-430),(-330,-190),(110,290),(400,640),(500,922),(560,1300),(1500,9000)],float)   # costura; al nordeste manda Rande
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t
def lado(x,z):
    x,z=np.asarray(x,float),np.asarray(z,float);b=np.full(x.shape,1e9);s=np.zeros(x.shape)
    for a,c in zip(COST[:-1],COST[1:]):
        v=c-a;t=np.clip(((x-a[0])*v[0]+(z-a[1])*v[1])/(v@v),0,1);dx,dz=x-a[0]-v[0]*t,z-a[1]-v[1]*t;q=np.hypot(dx,dz);m=q<b;b=np.where(m,q,b);s=np.where(m,np.sign(v[0]*(z-a[1])-v[1]*(x-a[0])),s)
    return b*s      # >0: lado de Rande
def pa(p):return G if p=='G' else R
def real(p,x,z):r,g,s=pa(p);return (np.asarray(x)-g[0])/s+r[0],(np.asarray(z)-g[1])/s+r[1]
def juego(p,a):r,g,s=pa(p);return (np.asarray(a)-r)*s+g
_z={}
def _npz(n):
    if n not in _z:
        L=sorted([np.load(f) for f in glob.glob(f'vig_{n}[123].npz')],key=lambda q:-q['w'][3]);_z[n]=(np.vstack([q['a'] for q in L]).astype(np.float32),np.array([*L[0]['w'][:2],L[-1]['w'][2],L[0]['w'][3]]))
    return _z[n]
def lonlat(x,z):return LO-np.asarray(x)/KX,LA+np.asarray(z)/KZ
def muestra(n,x,z,sg=0):
    a,w=_npz(n);a=np.nan_to_num(a,nan=0.);a=gf(a,sg) if sg else a;lo,la=lonlat(x,z);i=(lo-w[0])/(w[1]-w[0])*a.shape[1]-.5;j=(w[3]-la)/(w[3]-w[2])*a.shape[0]-.5
    v=mc(a,[j,i],order=1,mode='nearest');b=np.minimum.reduce([i,j,a.shape[1]-1-i,a.shape[0]-1-j]);return v,b
def alt(x,z,sg=0):
    """alturas reales: lo fino (5 m) donde lo hay, luego 15 y 75 m, fundidos por los bordes"""
    H=np.zeros(np.shape(x));W=np.zeros(np.shape(x))
    for n,k,q in(('g',1,14),('r',1,14),('m',1e-2,5),('f',1e-4,2)):
        v,b=muestra(n,x,z,sg if k==1 else 0);w=np.clip((b+.5)/q,0,1)*k;H+=v*w;W+=w
    return np.where(W>0,H/np.maximum(W,1e-12),0)*.9
B={'G':(-8.726,-8.682,42.244,42.268),'R':(-8.678,-8.644,42.276,42.300),'todo':(-8.745,-8.638,42.236,42.302),'lejos':(-8.98,-8.60,42.12,42.36)}
def fotoR(x,z,suave=.5):
    lo,la=lonlat(x,z);I=np.zeros((*np.shape(x),3),np.float32);C=np.zeros(np.shape(x),np.float32)
    for n,k in(('G',1.),('R',1.),('todo',1e-3)):
        a=cv2.imread(f'orto_vig/{n}.'+('jpg' if n=='todo' else 'png'));h,w=a.shape[:2];b=B[n];r=(b[1]-b[0])*KX/w;a=cv2.GaussianBlur(a,(0,0),max(.3,suave/r)).astype(np.float32) if suave/r>.35 else a.astype(np.float32)
        u=((lo-b[0])/(b[1]-b[0])*w-.5).astype(np.float32);v=((b[3]-la)/(b[3]-b[2])*h-.5).astype(np.float32);e=np.clip(np.minimum.reduce([u,v,w-1-u,h-1-v])/(30. if k==1 else 8.),0,1)*k
        I+=cv2.remap(a,u,v,cv2.INTER_LINEAR)*e[...,None];C+=e
    return I/np.maximum(C,1e-9)[...,None],C>1e-6
def foto(x,z,suave=.5,f=9.):
    w=ss(-f,f,lado(x,z));A,a=fotoR(*real('G',x,z),suave);Q,q=fotoR(*real('R',x,z),suave);w=w[...,None];return A*(1-w)+Q*w,(a&(w[...,0]<1))|(q&(w[...,0]>0))
def pinta(P,n=N,v=255,I=None):
    I=np.zeros((n,n),np.uint8) if I is None else I
    for p in P:
        for q in(p.geoms if hasattr(p,'geoms') else [p]):
            if q.is_empty or q.geom_type!='Polygon':continue
            cv2.fillPoly(I,[px(np.array(r.coords),n) for r in [q.exterior,*q.interiors]],v,cv2.LINE_8,4)
    return I
D=None
def carga():
    global D
    if D is None:D=json.load(open('vig.json'))
    return D
def polR(e):   # polígonos en metros reales
    return polis(e,(0,0))
def linR(e):return lineas(e,(0,0))
if __name__=='__main__':
    D=carga();n=1400;q=S*1.5;a=((np.arange(n)+.5)/n-.5)*q;x,z=np.meshgrid(-a,-a);I,M=foto(x,z,1.);I=I.clip(0,255).astype(np.uint8);P=lambda a:np.round((.5-np.asarray(a)/q)*n*16).astype(np.int32)
    for p in 'GR':
        for e in D['O']:
            u=e[1];c=(0,255,255) if u.get('nat')=='coastline' else (0,0,255) if u.get('mm')=='mussel_raft' else (255,120,0) if u.get('mm') in('pier','breakwater','quay','groyne') else (0,255,0) if u.get('nat')=='beach' else None
            if c is None:continue
            for l in linR(e):
                g=juego(p,l);w=lado(g[:,0],g[:,1]);m=(w>0)==(p=='R')
                for i in range(len(g)-1):
                    if m[i]:cv2.line(I,tuple(P(g[i]).tolist()),tuple(P(g[i+1]).tolist()),c,1,cv2.LINE_AA,4)
    cv2.polylines(I,[P(COST)],False,(255,0,255),2,cv2.LINE_AA,4);cv2.rectangle(I,tuple(P([922,922]).tolist()),tuple(P([-922,-922]).tolist()),(255,255,255),2,cv2.LINE_AA,4)
    for v in range(-900,901,100):
        a,b=P([v,922])//16;cv2.putText(I,str(v),(int(a)-12,int(b)-4),0,.4,(255,255,255),1,cv2.LINE_AA);a,b=P([922,v])//16;cv2.putText(I,str(v),(int(a)-36,int(b)+4),0,.4,(255,255,255),1,cv2.LINE_AA)
    cv2.imwrite('/tmp/v.jpg',I)

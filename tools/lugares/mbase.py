# Madrid, río Manzanares: tramo de Puente del Rey a la Arganzuela a escala .78, girado para que el río vaya en diagonal, y ensanchado para que quepan los dos sentidos
from comun import *
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
N=2048;ax=((np.arange(N)+.5)/N-.5)*S;X,Z=np.meshgrid(ax,ax)
E0,N0=438950.,4473360.                                   # UTM 30N; real: x al oeste, z al norte
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t
utm=lambda e,n:np.stack([-(np.asarray(e,float)-E0),np.asarray(n,float)-N0],-1)
cpx=lambda x,y:utm(437800+480+np.asarray(x)/.62,4474960-np.asarray(y)/.62)      # píxeles de la foto compuesta a .62
hpx=lambda x,y:utm(438560+(np.asarray(x)-300)*.5,4472810-np.asarray(y)*.5)      # píxeles de la foto de 2011 del Calderón
ES,GI,GO=.78,math.radians(-25.),np.array([97.,-103.]);RO=np.array([170.,30.])
def sim(a):
    a=(np.asarray(a,float)-RO)*ES;c,s=math.cos(GI),math.sin(GI);return np.stack([a[...,0]*c-a[...,1]*s,a[...,0]*s+a[...,1]*c],-1)+GO
def des(w):
    a=np.asarray(w,float)-GO;c,s=math.cos(GI),math.sin(GI);return np.stack([a[...,0]*c+a[...,1]*s,-a[...,0]*s+a[...,1]*c],-1)/ES+RO
_E=np.array([(205,-20),(228,34),(258,92),(284,150),(297,205),(293,250),(286,300),(274,360),(258,420),(243,480),(233,540),(228,600),(227,650),(232,705),(246,765),(268,830),(286,900),(295,970),(290,1032),(274,1084),(256,1135),(243,1190),(240,1250),(243,1310),(247,1360),(256,1420),(271,1482),(297,1535),(337,1577),(390,1597),(450,1603),(520,1600),(578,1590),(625,1592),(670,1607),(715,1640),(760,1690),(800,1735),(845,1775),(900,1815),(960,1845),(1030,1870),(1100,1890),(1180,1915),(1290,1950)],float)
def suaviza(P,paso,sg):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t=np.arange(0,s[-1],paso);Q=np.column_stack([np.interp(t,s,P[:,i]) for i in(0,1)]);return gf(Q,(sg/paso,0),mode='nearest')
EJR=suaviza(cpx(_E[:,0],_E[:,1]),6.,22.)                 # eje real
EJE=sim(EJR);SE=np.r_[0,np.cumsum(np.hypot(*np.diff(EJE,axis=0).T))]
ANCHO=36.;MED=16.                                        # lo que se aparta cada orilla y media anchura real ya a escala
def lado(x,z,C=EJE):
    x,z=np.asarray(x,float),np.asarray(z,float);b=np.full(x.shape,1e9);s=np.zeros(x.shape)
    for a,c in zip(C[:-1],C[1:]):
        v=c-a;t=np.clip(((x-a[0])*v[0]+(z-a[1])*v[1])/(v@v),0,1);dx,dz=x-a[0]-v[0]*t,z-a[1]-v[1]*t;q=np.hypot(dx,dz);m=q<b;b=np.where(m,q,b);s=np.where(m,np.sign(v[0]*(z-a[1])-v[1]*(x-a[0])),s)
    return b*s      # signo: a qué orilla cae
_g=8.;_m=np.arange(-2600,2600+_g,_g);GX,GZ=np.meshgrid(_m,_m)
ACERCA=np.array([134.,-67.])
def _malla():
    f=lado(GX,GZ,EJE[::3]);n=gf(f,4.);gz,gx=np.gradient(n,_g);q=np.hypot(gx,gz)+1e-6;gx/=np.maximum(q,.35);gz/=np.maximum(q,.35);W=MED+2
    h=np.clip(f/W,-1,1)*np.where(np.abs(f)>W,1-ss(260,1100,np.abs(f)),1);k=ANCHO*h
    # el Palacio, la Almudena y su meseta se acercan al río para que se vean con el porte que tienen: las laderas se recogen y el casco viejo se estira detrás
    from scipy.spatial import cKDTree
    e=-f;s=SE[cKDTree(EJE).query(np.column_stack([GX.ravel(),GZ.ravel()]))[1]].reshape(GX.shape);b=gf(ss(92,245,e)*ss(1150,430,e)*ss(1120,720,s),2.);return k*gx+ACERCA[0]*b,k*gz+ACERCA[1]*b
DX,DZ=_malla()
def _d(w):
    i=((w[...,0]+2600)/_g).ravel();j=((w[...,1]+2600)/_g).ravel();sh=w.shape[:-1];return np.stack([mc(D_,[j,i],order=1,mode='nearest').reshape(sh) for D_ in(DX,DZ)],-1)
def juego(a):
    u=sim(a);w=u.copy()
    for _ in range(40):w=w*.4+(u+_d(w))*.6
    return w
def real(x,z):
    w=np.stack([np.asarray(x,float),np.asarray(z,float)],-1);r=des(w-_d(w));return r[...,0],r[...,1]
_i={}
def _im(n):
    if n not in _i:_i[n]=cv2.imread(f'mad/{n}.png')
    return _i[n]
def fotoR(rx,rz,suave=.8,n='o'):
    a=_im(n);h,w=a.shape[:2];a=cv2.GaussianBlur(a,(0,0),suave) if suave else a;e,no=E0-rx,N0+rz;u=(e-437800-.5).astype(np.float32);v=(4474960-no-.5).astype(np.float32)
    I=cv2.remap(a.astype(np.float32),u,v,cv2.INTER_LINEAR if n=='o' else cv2.INTER_NEAREST);M=(u>0)&(v>0)&(u<w-1)&(v<h-1)
    if n=='o':      # alrededor del Calderón manda la foto de 2011
        c=_im('h_cal');c=cv2.GaussianBlur(c,(0,0),1.6);u=((e-438560)/.5+300-.5).astype(np.float32);v=((4472810-no)/.5-.5).astype(np.float32);k=np.clip(np.minimum.reduce([u-310,v-120,1190-u,770-v])/30.,0,1)[...,None];I=I*(1-k)+cv2.remap(c.astype(np.float32),u,v,cv2.INTER_LINEAR)*k
    return I,M
def foto(x,z,suave=.8):return fotoR(*real(x,z),suave)
def _tes(n):b=_im(n).astype(float);return b[...,2]*256+b[...,1]+b[...,0]/256-32768
_T={}
from pyproj import Transformer
_tr=Transformer.from_crs(25830,3857,always_xy=True);R_=20037508.342789244
def msnm(rx,rz,sg=1.1):
    if not _T:
        _T[13]=(gf(np.vstack([_tes('t13_4011_3088'),_tes('t13_4011_3089')]),sg),4011*256,3088*256);_T[11]=(np.vstack([np.hstack([_tes(f't11_{x}_{y}') for x in(1002,1003)]) for y in(771,772)]),1002*256,771*256)
    sh=np.shape(rx);mx,my=_tr.transform(E0-np.ravel(rx),N0+np.ravel(rz));H=0;W=0
    for z,k in((13,1.),(11,1e-3)):
        a,x0,y0=_T[z];q=2**z*256/(2*R_);i=(mx+R_)*q-x0-.5;j=(R_-my)*q-y0-.5;v=mc(a,[j,i],order=1,mode='nearest');w=np.clip(np.minimum.reduce([i,j,a.shape[1]-1-i,a.shape[0]-1-j])/(12. if z==13 else 1.),1e-6,1)*k;H=H+v*w;W=W+w
    return (H/W).reshape(sh)
if __name__=='__main__':
    n=1500;q=S*1.10;a=((np.arange(n)+.5)/n-.5)*q;x,z=np.meshgrid(-a,-a);I,M=foto(x,z,.6);I=I.clip(0,255).astype(np.uint8);T=lambda a:np.round((.5-np.asarray(a)/q)*n*16).astype(np.int32)
    cv2.polylines(I,[T(EJE)],False,(0,255,255),1,cv2.LINE_AA,4);cv2.rectangle(I,tuple(T([922,922]).tolist()),tuple(T([-922,-922]).tolist()),(255,255,255),2,cv2.LINE_AA,4)
    for k,(e,no) in dict(Rey=(438740,4474497),Segovia=(438690,4473960),SanIsidro=(438690,4472830),Calderon=(438852,4472596),Toledo=(439322,4472370),Argan=(439630,4472180),Palacio=(439390,4474440),Almud=(439385,4474150),SFrancisco=(439363,4473555),Andorra=(438685,4472985)).items():
        p=T(juego(utm(e,no)))//16;cv2.circle(I,tuple(p.tolist()),6,(0,0,255),-1);cv2.putText(I,k,(int(p[0])+8,int(p[1])),0,.7,(255,255,255),2,cv2.LINE_AA);print(k,juego(utm(e,no)).round())
    for v in range(-900,901,100):
        a,b=T([v,922])//16;cv2.putText(I,str(v),(int(a)-12,int(b)+14),0,.4,(255,255,255),1,cv2.LINE_AA);a,b=T([922,v])//16;cv2.putText(I,str(v),(int(a)+3,int(b)+4),0,.4,(255,255,255),1,cv2.LINE_AA)
    for v in range(0,int(SE[-1]),200):p=EJE[np.searchsorted(SE,v)];p=T(p)//16;cv2.circle(I,tuple(p.tolist()),4,(255,0,255),-1);cv2.putText(I,str(v),(int(p[0])+6,int(p[1])+4),0,.5,(255,0,255),1,cv2.LINE_AA)
    cv2.imwrite('/tmp/v.jpg',I,[1,86]);r=real(EJE[:,0],EJE[:,1]);print('eje',SE[-1].round(),'cotas río',msnm(EJR[::40,0],EJR[::40,1],1.).round(1));print('ida y vuelta',np.abs(juego(np.stack(real(X[::97,::97],Z[::97,::97]),-1))-np.stack([X[::97,::97],Z[::97,::97]],-1)).max())

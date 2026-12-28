# Madrid: lámina de agua (río ensanchado, la M-30 inundada bajo la tribuna del Calderón y los estanques del puente de Segovia)
import sys,os,functools
from mbase import *
HW=MED+ANCHO                                             # media anchura del río en el juego
Tg=np.gradient(gf(EJE,(3,0),mode='nearest'),axis=0);Tg/=np.hypot(*Tg.T)[:,None];Mg=np.column_stack([-Tg[:,1],Tg[:,0]])   # M: a la derecha según se baja el río
def at(s):
    m=np.array([np.interp(s,SE,Mg[:,i]) for i in(0,1)]);return np.array([np.interp(s,SE,EJE[:,i]) for i in(0,1)]),m/np.hypot(*m)
def pr(s,o):p,m=at(s);return p+m*o
def cerca(p):i=int(np.hypot(*(EJE-np.asarray(p)).T).argmin());return SE[i],float((np.asarray(p)-EJE[i])@Mg[i])
# estadio: pieza rígida; c centro del campo, u eje largo del campo, v hacia la tribuna del río
CAL=dict(c=juego(hpx(885,428)));_a=sim(hpx(840,312));_b=sim(hpx(935,532));_u=_b-_a;CAL['u']=_u/np.hypot(*_u);CAL['v']=np.array([CAL['u'][1],-CAL['u'][0]]);CAL['v']*=np.sign(CAL['v']@(EJE[int(np.hypot(*(EJE-CAL['c']).T).argmin())]-CAL['c']))
sC,oC=cerca(CAL['c'])
CA0,CA1=sC-168,sC+176                                   # la M-30 inundada, en metros de eje
def oCan(s):f=ss(CA0-52,CA0+52,s)*ss(CA1+62,CA1-72,s);return -(HW-13+(30.)*f)
CANW=9.
def tira(c,w):
    c=np.asarray(c,float);t=np.gradient(c,axis=0);t/=np.hypot(*t.T)[:,None];n=np.column_stack([-t[:,1],t[:,0]]);w=np.broadcast_to(w,len(c))[:,None];return np.vstack([c+n*w,(c-n*w)[::-1]])
_cs=np.arange(CA0-58,CA1+69,6.);CANAL=np.array([pr(s,oCan(s)) for s in _cs]);CANH=CANW+5.*ss(CA1-86,CA1-10,_cs)+4.*ss(CA0+60,CA0,_cs)     # las bocas se abren para entrar sin rozar
SEG=cerca(juego(utm(438690,4473960)))[0]                 # puentes, en metros de eje
REY=cerca(juego(utm(438740,4474497)))[0];SIS=cerca(juego(utm(438690,4472830)))[0];TOL=cerca(juego(utm(439322,4472370)))[0];AND=cerca(juego(utm(438685,4472985)))[0];ARG=cerca(juego(utm(439630,4472180)))[0]
EST=[]
for q in(-1,1):
    for o in(-1,1):EST.append(Polygon([pr(SEG+q*a,o*b) for a,b in((17,HW+8),(17,HW+41),(50,HW+41),(50,HW+8))]))
def pinta(P,n=N,v=255,I=None):
    I=np.zeros((n,n),np.uint8) if I is None else I
    for p in P:
        for q in(p.geoms if hasattr(p,'geoms') else [p]):
            if q.is_empty or q.geom_type!='Polygon':continue
            cv2.fillPoly(I,[px(np.array(r.coords),n) for r in [q.exterior,*q.interiors]],v,cv2.LINE_8,4)
    return I
import hashlib
_h='/tmp/ld_'+hashlib.md5(EJE.tobytes()).hexdigest()[:10]+'.npy'
if not os.path.exists(_h):np.save(_h,lado(X,Z).astype(np.float32))
LD=np.load(_h)
def ancho(s):   # la canalización es regular, con dos remansos aguas arriba de las presas
    return HW+5*np.exp(-((s-1290)/70)**2)+4*np.exp(-((s-600)/60)**2)
_s=np.zeros((N,N));
from scipy.spatial import cKDTree
_,_k=cKDTree(EJE).query(np.column_stack([X.ravel(),Z.ravel()]),workers=2);SX=SE[_k].reshape(N,N)
def mascara():
    W=(np.abs(LD)<ancho(SX)).astype(np.uint8);W=np.maximum(W,pinta([Polygon(tira(CANAL,CANH)).buffer(0)],N,1));return np.maximum(W,pinta(EST,N,1))
def plano(W,x0=900,x1=-900,z0=900,z1=-900,ex=None,out='/tmp/v.jpg'):
    I,_=foto(X[::2,::2],Z[::2,::2],1.);im=(I*.8).clip(0,255).astype(np.uint8);im[W[::2,::2]>0]=(120,80,30);im=cv2.resize(im[::-1,::-1],(N,N));T=lambda a:np.round((.5-np.asarray(a)/S)*N*16).astype(np.int32)
    if ex:ex(im,T)
    a=T([x0,z0])//16;b=T([x1,z1])//16;c=im[max(0,a[1]):b[1],max(0,a[0]):b[0]];f=1400/max(c.shape[:2]);c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_LINEAR);st=50 if x0-x1<900 else 100
    for v in range(-900,901,st):
        q=int((x0-v)/S*N*f);r=int((z0-v)/S*N*f)
        if 0<q<c.shape[1]:cv2.line(c,(q,0),(q,c.shape[0]),(110,110,110),1);cv2.putText(c,str(v),(q+2,14),0,.45,(255,255,255),1,cv2.LINE_AA)
        if 0<r<c.shape[0]:cv2.line(c,(0,r),(c.shape[1],r),(110,110,110),1);cv2.putText(c,str(v),(2,r-3),0,.45,(255,255,255),1,cv2.LINE_AA)
    cv2.imwrite(out,c,[1,86])
def estadio(p,q):return CAL['c']+CAL['u']*p+CAL['v']*q   # p a lo largo del campo, q hacia el río (metros de juego)
if __name__=='__main__':
    print('SE: rey %d segovia %d andorra %d sanisidro %d calderon %d toledo %d arganzuela %d'%(REY,SEG,AND,SIS,sC,TOL,ARG),'centro',CAL['c'].round(1),'u',CAL['u'].round(3),'v',CAL['v'].round(3),'sep',round(oC,1))
    def ex(im,T):
        for s,n in((REY,'rey'),(SEG,'seg'),(AND,'and'),(SIS,'sis'),(TOL,'tol'),(ARG,'arg')):cv2.line(im,tuple((T(pr(s,-90))//16).tolist()),tuple((T(pr(s,90))//16).tolist()),(0,0,255),2);cv2.putText(im,n,tuple((T(pr(s,95))//16).tolist()),0,.8,(0,0,255),2)
        R=lambda a,b,q0,q1:[T(np.array([estadio(a,q0),estadio(b,q0),estadio(b,q1),estadio(a,q1)]))]
        cv2.polylines(im,R(-41,41,-27,27),True,(0,255,0),2,cv2.LINE_AA,4);cv2.polylines(im,R(-62,62,30,78),True,(255,255,0),2,cv2.LINE_AA,4)
        for s in range(400,2700,100):p=T(pr(s,0))//16;cv2.circle(im,tuple(p.tolist()),3,(255,0,255),-1);cv2.putText(im,str(s),tuple((p+5).tolist()),0,.5,(255,0,255),1)
    plano(mascara(),*([float(v) for v in sys.argv[1:5]] or [900,-900,900,-900]),ex=ex)

# Bilbao: lámina de agua (ría ensanchada, empalme de los dos tramos y diques de la Carola)
import sys,os
from bbase import *
from shapely.geometry import Polygon,LineString,Point,box
LD=lado(X,Z);D=carga();_l=lambda p,i:juego(p,linR(D['O'][i])[0])
AB=Polygon(np.vstack([_l('B',783)]+[_l('B',i) for i in(7001,9215,12507,12249)])).buffer(0)
AP=Polygon(np.vstack([_l('P',i) for i in(788,890,1597,785)]+[np.array([(3625,4200),(1251,4200)])]+[_l('P',i) for i in(784,787,1596,786)])).buffer(0)
EMP=[(120,130),(170,146),(225,168),(285,204),(360,250),(445,289),(505,330),(560,352),(620,300),(603,235),(578,185),(543,113),(505,97),(455,84),(400,86),(295,64),(230,48),(150,60)]
# el dique grande es el atajo: abierto por los dos extremos, con su compuerta; el pequeño, al lado, con el barco de salvamento
_c=np.array([(446,108),(414,89),(380,65),(330,44),(290,29),(258,21),(228,25),(200,41),(178,62)],float);_w=np.array([34,25,19,19,19,20,25,36,50.])/2
def tira(c,w):
    t=np.gradient(c,axis=0);t/=np.hypot(*t.T)[:,None];n=np.column_stack([-t[:,1],t[:,0]]);return np.vstack([c+n*w[:,None],(c-n*w[:,None])[::-1]])
DIQ1=[tuple(p) for p in tira(_c,_w)]
DIQ2=[(462,74),(448,72),(384,34),(318,0),(302,-14),(309,-19),(322,-15),(388,16),(452,50),(468,62)]
def mascara():
    a=pinta(AB.geoms if hasattr(AB,'geoms') else [AB],N,1)*(LD<=0);b=pinta(AP.geoms if hasattr(AP,'geoms') else [AP],N,1)*(LD>0)
    I=np.maximum(a,b);return np.maximum(I,pinta([Polygon(EMP).buffer(0),Polygon(DIQ1),Polygon(DIQ2)],N,1))
def plano(W,x0=900,x1=-900,z0=900,z1=-900,ex=None):
    im=np.where(W[::-1,::-1,None]>0,np.array([140,80,30],np.uint8),np.array([60,70,80],np.uint8)).astype(np.uint8);T=lambda a:np.round((.5-np.asarray(a)/S)*N*16).astype(np.int32)
    for p in 'BP':
        for e in D['O']:
            u=e[1];c=(0,255,255) if u.get('nat')=='coastline' else (0,255,0) if u.get('ww') in('dock','boatyard') or u.get('nat')=='water' else (255,0,255) if u.get('mm') in('pier','quay','bridge','breakwater','crane') else (170,170,170) if ('b' in u) else None
            if c is None:continue
            for l in linR(e):
                m=l.mean(0)
                if (m[0]>2500)!=(p=='P'):continue
                cv2.polylines(im,[T(juego(p,l))],False,c,1,cv2.LINE_AA,4)
    if ex:ex(im,T)
    a=T([x0,z0])//16;b=T([x1,z1])//16;c=im[max(0,a[1]):b[1],max(0,a[0]):b[0]];f=1400/max(c.shape[:2]);c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_LINEAR);st=50 if x0-x1<900 else 100
    for v in range(-900,901,st):
        q=int((x0-v)/S*N*f);r=int((z0-v)/S*N*f)
        if 0<q<c.shape[1]:cv2.line(c,(q,0),(q,c.shape[0]),(100,100,100),1);cv2.putText(c,str(v),(q+2,14),0,.45,(255,255,255),1,cv2.LINE_AA)
        if 0<r<c.shape[0]:cv2.line(c,(0,r),(c.shape[1],r),(100,100,100),1);cv2.putText(c,str(v),(2,r-3),0,.45,(255,255,255),1,cv2.LINE_AA)
    cv2.imwrite('/tmp/v.jpg',c)
if __name__=='__main__':plano(mascara(),*[float(v) for v in sys.argv[1:5]])

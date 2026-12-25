import json,numpy as np,cv2,math
from shapely.geometry import Polygon,LineString,MultiPolygon,Point,box
from shapely.ops import unary_union,polygonize,linemerge
from shapely import affinity
S=1844.
# Punta Umbría: el espigón y la playa de La Canaleta miden la mitad de lo real a lo largo, para que la vuelta no sea eterna
_z=np.arange(-9000.,-99.,2.);_s=1-.52*np.clip((-100-_z)/160,0,1)**2*(3-2*np.clip((-100-_z)/160,0,1));_w=-100-np.cumsum((_s*2.)[::-1])[::-1]
def encoge(z):z=np.asarray(z,float);return np.where(z<-101,np.interp(z,_z,_w),z)
def estira(w):w=np.asarray(w,float);return np.where(w<-101,np.interp(w,_w,_z),w)
WARP=[0]
ESC=[1.]   # Santander y San Sebastián van al 85 % de su tamaño real en planta
MUEVE=[None]
def dec(g,c=(0,0)):
    a=np.array(g,float).reshape(-1,2).cumsum(0)/10
    if WARP[0]:a=np.column_stack([a[:,0],encoge(a[:,1])])
    a=a*ESC[0]
    if MUEVE[0]:a=MUEVE[0](a)
    return a-np.array(c)
def num(v,d=None):
    try:return float(str(v).split(';')[0].replace(',','.').replace('m','').strip())
    except Exception:return d
def rings(ls):
    # une tramos abiertos de una relación en anillos
    P=[];
    for m in polygonize(unary_union([LineString(l) for l in ls if len(l)>1])):P.append(m)
    return P
def polis(e,c):
    if e[0]==1:
        a=dec(e[2][0],c)
        if len(a)<4:return []
        p=Polygon(a);p=p if p.is_valid else p.buffer(0);return [q for q in(p.geoms if hasattr(p,'geoms') else [p]) if q.area>1]
    if e[0]==2:
        o=rings([dec(g[1],c) for g in e[2] if g[0]!=1]);i=rings([dec(g[1],c) for g in e[2] if g[0]==1]);R=[]
        for p in o:
            q=p
            for h in i:
                if p.contains(h.representative_point()):q=q.difference(h)
            R+= [g for g in(q.geoms if hasattr(q,'geoms') else [q]) if g.area>1]
        return R
    return []
def lineas(e,c):
    return [dec(e[2][0],c)] if e[0]==1 else ([dec(g[1],c) for g in e[2]] if e[0]==2 else [])
def px(a,n):return np.round((np.asarray(a)/S+.5)*n*16-8).astype(np.int32)   # coordenadas de imagen (columna=x, fila=z)
def ver(H,f,n=1000):
    cv2.imwrite(f,cv2.resize(H[::-1,::-1],(n,n),interpolation=cv2.INTER_AREA))

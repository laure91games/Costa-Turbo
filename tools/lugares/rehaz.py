# tras fundir la costa: el terreno baja bajo la malla nueva y las alturas de juego y de las plantas salen de ella
import pickle,numpy as np,cv2,json,sys
from scipy.ndimage import gaussian_filter as gf
K=sys.argv[1];S=1844.;N=2048;dx=S/N
CF={'ner':dict(w='tmpn/tmp/world.npz',i='tmpn/tmp/inst.json')}.get(K) or dict(w=f'out/world_{K}.npz',i=f'out/inst_{K}.json')
p=pickle.load(open(f'out/funde_{K}.pkl','rb'));Zn,m,pe,TB=p['Zn'],p['m'],p['pe'],p['TB'];w=dict(np.load(CF['w']));sue=p['sueltas']
hay=Zn>-50;Zc=cv2.morphologyEx(Zn,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));Zc=np.where(Zn>-50,Zn,np.where(Zc>-50,Zc,-99))
s=np.clip((pe-.30)/.45,0,1);s=s*s*(3-2*s)
mi=cv2.erode(np.where(Zc>-50,Zc,TB).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
T=np.where(m>0,TB-.75*s,TB);T=np.where(s>.55,np.minimum(T,mi-.45),T);T=np.where((m>0)&(TB>.2)&(s<.55)&(s>0),np.minimum(T,TB-.2*s),T)
if K!='ner':   # a unos metros de la orilla el fondo no llega a asomar entre las olas
    d_=np.load(f'out/terr_{K}.npz')['d'];u_=np.clip((-d_-7)/19,0,1);T=np.where((m==0)&(d_<-7),np.minimum(T,-1.6*u_*u_*(3-2*u_)),T)
    ax_=((np.arange(N)+.5)/N-.5)*S;e_=S/2-np.maximum(np.abs(ax_)[None,:],np.abs(ax_)[:,None]);e_=np.clip((e_-4)/85,0,1);T=np.where((m==0)&(d_<-6),np.minimum(T,T*e_*e_*(3-2*e_)-21*(1-e_*e_*(3-2*e_))),T)   # el bajío no se corta en el borde del mapa
# islotes de arena que solo existían para sostener una piedra: al fondo, que la piedra asoma sola
from scipy.ndimage import label
lb,nl=label(T>-.75);tam=np.bincount(lb.ravel());isl=(tam[lb]<700)&(lb>0)&(p['Zn']<T+.25);isl=cv2.dilate(isl.astype(np.uint8),np.ones((5,5),np.uint8));fu=np.clip(gf(isl.astype(np.float32),2.)*2.2,0,1);T=np.where((T>-2.6)&(tam[lb]<700),T+(np.minimum(T,-1.7)-T)*fu,T)
# piedras sueltas: alturas de su propia malla
H=np.maximum(np.where(Zc>-50,Zc,-99),T)
import importlib.util,math
from numba import njit
from funde_util import raster
Zs=raster(sue);U=np.maximum(H,np.where(Zs>-20,Zs,-99))
np.savez(f'out/fin_{K}.npz',T=T.astype(np.float32),U=U.astype(np.float32),Z=np.where(Zs>-20,Zs,-99).astype(np.float32),H=H.astype(np.float32),td=w['td'],m=m);json.dump(sue,open(f'out/sueltas_{K}.json','w'))
td=w['td'];bad=(U>-1.2)&(td<15);print('pasillo',int(bad.sum()),'terreno baja hasta',float((TB-T).max()))

# matas de repisa: donde la malla mira al cielo entre la roca, lejos de lo que ya está plantado
rs=np.random.RandomState(4);V=[];
for t in p['out']:
    v,n,ao=t['v'],t['n'],t['ao'];q=(n[:,1]>.58)&(v[:,1]>3.4)&(ao>.42);j=np.where(q)[0];rs.shuffle(j);V.append(v[j[:len(j)//60+1]])
V=np.vstack(V);rs.shuffle(V);tdv=td[((V[:,2]/S+.5)*N).astype(int),((V[:,0]/S+.5)*N).astype(int)];V=V[(tdv<330)];g=set();O=[]
for x,y,z in V:
    k=(int(x/2.4),int(z/2.4))
    if k in g:continue
    g.add(k);u=rs.rand();O.append((x,y,z,8 if u<.09 and y>5 else 6 if u<.62 else 7))
    if len(O)>=1500:break
np.save(f'out/repisa_{K}.npy',np.array(O));print('matas de repisa',len(O))

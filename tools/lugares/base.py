# Mascara de agua, distancias a la orilla y relieve de cada lugar
from comun import *
from pyproj import Transformer
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
from skimage import measure
N=2048;TT=Transformer.from_crs(4326,25830,always_xy=True)
LUG={'mal':((-20,100),(36.7150,-4.4170)),'ner':((-180,330),(36.7415,-3.8745)),'sev':((120,-110),(37.3835,-5.9975)),'umb':((-220,22),(37.1730,-6.9560)),'san':((-60,0),(43.4685,-3.7690)),'don':((-10,30),(43.3205,-1.9977))}
WIN={'mal5':(372375,374575,4063200,4065400),'ner5':(420825,423025,4065450,4067650),'sev5':(233475,235725,4140525,4142725),'mal25':(364000,383050,4064600,4074750),'ner25':(412450,431450,4066900,4076950),'mal25b':(364000,382900,4061550,4065150),'ner25b':(412475,431350,4063850,4067350),'sev25':(224750,244200,4131825,4151250),'umb5':(147600,149900,4120100,4122300),'umb25':(139500,158400,4117600,4133800),'san5':(436425,439175,4811755,4814505),'don5':(579895,582645,4795520,4798270),'san25':(426300,449300,4801600,4824600),'don25':(569800,592800,4785400,4808400)}
ESPIGON=[(-512,-478),(-508,-490),(-501,-500),(-494,-510),(-485,-520),(-476,-530),(-467,-540),(-458,-550),(-447,-560),(-436,-570),(-416,-588)]   # tramo libre, por su eje
ax=((np.arange(N)+.5)/N-.5)*S;X,Z=np.meshgrid(ax,ax)
def utm(k,x,z):
    if k in('san','don'):
        c,(la,lo)=LUG[k];kx=111320*math.cos(math.radians(la));P=np.array([[-9000,-9000],[9000,-9000],[-9000,9000],[9000,9000],[0,0]],float);q=np.array([(lambda e:e)(TN[k[0]].transform(lo-(a+c[0])/.85/kx,la+(b+c[1])/.85/110950)) for a,b in P]);A=np.linalg.lstsq(np.column_stack([P,np.ones(5)]),q,rcond=None)[0];return x*A[0,0]+z*A[1,0]+A[2,0],x*A[0,1]+z*A[1,1]+A[2,1]
    if k=='umb':z=estira(z+LUG[k][0][1])-LUG[k][0][1]
    c,(la,lo)=LUG[k];kx=111320*math.cos(math.radians(la));P=np.array([[-9000,-9000],[9000,-9000],[-9000,9000],[9000,9000],[0,0]],float);q=np.array([TT.transform(lo-(a+c[0])/kx,la+(b+c[1])/110950) for a,b in P]);A=np.linalg.lstsq(np.column_stack([P,np.ones(5)]),q,rcond=None)[0]
    return x*A[0,0]+z*A[1,0]+A[2,0],x*A[0,1]+z*A[1,1]+A[2,1]
def dem(n,k,x,z,sg=0,fill=np.nan):
    a=np.load(n+'.npy').astype(float);w=WIN[n]
    if sg:a=gf(a,sg)
    e,nn=utm(k,x,z);i=(e-w[0])/(w[1]-w[0])*a.shape[1]-.5;j=(w[3]-nn)/(w[3]-w[2])*a.shape[0]-.5
    v=mc(a,[j,i],order=1,mode='nearest');o=(i<-1)|(j<-1)|(i>a.shape[1])|(j>a.shape[0]);
    if n=='ner5' and o.any():
        f=dem('ner25',k,x,z);q=np.clip(1-np.maximum.reduce([-i,-j,i-a.shape[1]+1,j-a.shape[0]+1])/8.,0,1);return np.where(o,f,v)
    return np.where(o,fill,v) if not np.isnan(fill) else v
TN={'s':TT,'d':TT}
def mouro(a):
    return a+np.array([62.,-8.]) if len(a) and a[:,0].max()<-800 and 330<a[:,1].mean()<520 else a
def carga(k):
    ESC[0]=.85 if k in('san','don') else 1.;MUEVE[0]=mouro if k=='san' else None
    WARP[0]=k=='umb';return json.load(open(k+'.json'))
def pinta(P,n=N,v=255,I=None):
    I=np.zeros((n,n),np.uint8) if I is None else I
    for p in P:
        for q in(p.geoms if hasattr(p,'geoms') else [p]):
            if q.is_empty or q.geom_type!='Polygon':continue
            cv2.fillPoly(I,[px(np.array(r.coords),n) for r in [q.exterior,*q.interiors]],v,cv2.LINE_8,4)
    return I
def agua(k):
    # poligono de agua dentro del cuadrado
    c=LUG[k][0];D=carga(k);B=box(-S/2,-S/2,S/2,S/2)
    if k=='sev':
        G=[p for e in D['O'] if e[1].get('nat')=='water' for p in polis(e,c) if p.area>30000]
        big=[p for p in G if p.length>1500];return unary_union(big).buffer(.5).buffer(-.5).intersection(B)
    L=[LineString(a) for e in D['O'] if e[1].get('nat')=='coastline' for a in lineas(e,c)]
    if k=='umb':
        L+=[LineString(a) for e in D['O'] if e[1].get('nat')=='water' or e[1].get('mm')=='breakwater' for a in lineas(e,c) if len(a)>1 and not(e[1].get('nat')=='water' and e[0]==1)]
    if k in('san','don'):
        L+=[LineString(a) for e in D['O'] if e[1].get('nat')=='water' and e[1].get('le')=='marina' for a in lineas(e,c) if len(a)>1] if k=='don' else []
    if k=='mal':
        L+=[LineString(a) for e in D['O'] if e[1].get('mm')=='quay' or(e[1].get('mm')=='breakwater') for a in lineas(e,c)]
    u=unary_union(L+[B.exterior]);F=list(polygonize(u));P=[p for p in F if p.intersects(B)]
    if k=='umb':W=[p for p in P if any(p.contains(Point(s)) for s in [(300,-250),(-600,-100),(-800,-700),(-1100,-600)])];w=unary_union([p.buffer(.4) for p in W]).buffer(-.4).intersection(B);q=LineString(ESPIGON);return w.union(Polygon([(-380,-486),(-496,-486),(-560,-486),(-560,-640),(-380,-640)]).intersection(q.buffer(26))).difference(unary_union([q.buffer(7.5).difference(Point(-464,-543).buffer(12)),q.buffer(5.2),Point(ESPIGON[-1]).buffer(10)]))
    sem={'mal':[(60,-100),(0,-450),(-600,-600)],'ner':[(150,-400)],'umb':[(300,-300),(-600,100),(-800,-700)],'san':[(0,650),(300,-600),(-600,0)],'don':[(100,600),(-300,-150),(500,200),(-150,-250)]}[k]
    W=[p for p in P if any(p.contains(Point(s)) for s in sem)]
    w=unary_union(W).intersection(B)
    if k in('san','don'):
        # espigones: el plano solo trae su eje
        ej=[LineString(a) for e in D['O'] if e[1].get('mm') in('groyne','breakwater') and e[0]==1 for a in lineas(e,c) if len(a)>1]
        global EJES;EJES=ej;w=w.difference(unary_union([l.buffer(6.2) for l in ej]).buffer(.01)) if ej else w
        G_=[p for p in(w.geoms if hasattr(w,'geoms') else [w]) if p.area>900];w=unary_union(G_)
    if k=='ner':
        import ner_det as nd
        from shapely.affinity import translate
        bu=[p for e in D['O'] if e[1].get('n')=='Playa Burriana' for p in polis(e,c)];nd.BURR=unary_union([translate(p,-6.4*t,-10.2*t) for p in bu for t in(0,.5,1)]).buffer(.5);w=nd.agua(w).difference(nd.BURR)
    return w
def sdf(k):
    w=agua(k);I=pinta([w]);a=cv2.distanceTransform((I==0).astype(np.uint8),cv2.DIST_L2,5)*S/N;b=cv2.distanceTransform((I>0).astype(np.uint8),cv2.DIST_L2,5)*S/N
    return w,np.where(I>0,-b,a)
if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:
        WARP[0]=k=='umb';w,d=sdf(k);print(k,w.geom_type,w.area,len(getattr(w,'geoms',[1])));np.save(f'd_{k}.npy',d.astype(np.float32))
        im=np.zeros((N,N,3),np.uint8);im[d>0]=(90,130,160);m=d<0;im[m]=np.stack([np.clip(80-d[m]*2.4,0,255)]*1+[np.clip(50-d[m]*1.2,0,160),np.clip(20-d[m]*.2,0,60)],-1).astype(np.uint8);im=im[::-1,::-1].copy()
        for v in range(-900,901,100):
            p=int((.5-v/S)*N);cv2.line(im,(p,0),(p,N),(70,70,70),1);cv2.line(im,(0,p),(N,p),(70,70,70),1);cv2.putText(im,str(v),(p+3,22),0,.7,(255,255,255),2);cv2.putText(im,str(v),(3,p-3),0,.7,(255,255,255),2)
        cv2.imwrite(f'd_{k}.png',cv2.resize(im,(1300,1300),interpolation=cv2.INTER_AREA))

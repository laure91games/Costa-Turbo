# Mapa del menú: relieve y color de Natural Earth (dominio público) y contornos del IGN. Antes: npm i es-atlas world-atlas topojson-client, node geo.mjs,
# y las carpetas GRAY_HR_SR y NE1_HR_LC_SR de github.com/nvkelso/natural-earth-raster dentro de ner/10m_rasters
import numpy as np,cv2,json,tifffile,cairocffi as C,pyproj,sys
P=pyproj.Transformer.from_crs(4326,'+proj=laea +lat_0=40 +lon_0=-3.4 +units=km',always_xy=True);I=pyproj.Transformer.from_crs('+proj=laea +lat_0=40 +lon_0=-3.4 +units=km',4326,always_xy=True)
X0,X1,Y0,Y1=-590,700,-500,452;K=1.6;W,H=int((X1-X0)*K),int((Y1-Y0)*K)
G=json.load(open('g.json'))
def tif(n):return tifffile.memmap(f'ner/10m_rasters/{n}/{n}.tif',mode='r')
def corte(n,l0,l1,b0,b1):
    A=tif(n);c0=int((l0+180)*60);c1=int((l1+180)*60);r0=int((90-b1)*60);r1=int((90-b0)*60);return np.array(A[r0:r1,c0:c1]),c0,r0
def rejilla(x0,y1,w,h,k):
    x=x0+(np.arange(w)+.5)/k;y=y1-(np.arange(h)+.5)/k;X,Y=np.meshgrid(x,y);return I.transform(X,Y)
def muestra(n,lon,lat):
    A,c0,r0=corte(n,lon.min()-.5,lon.max()+.5,lat.min()-.5,lat.max()+.5);return cv2.remap(A,((lon+180)*60-c0-.5).astype('f4'),((90-lat)*60-r0-.5).astype('f4'),cv2.INTER_LANCZOS4)
def polis(g):return g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
def mascara(F,x0,y1,w,h,k,linea=0):
    S=2;s=C.ImageSurface(C.FORMAT_A8,w*S,h*S);c=C.Context(s);c.set_fill_rule(C.FILL_RULE_EVEN_ODD)
    for f in F:
        for p in polis(f['geometry']):
            c.new_path()
            for r in p:
                a=np.array(r);x,y=P.transform(a[:,0],a[:,1])
                if not np.isfinite(x).all():continue
                for i,(u,v) in enumerate(zip((x-x0)*k*S,(y1-y)*k*S)):(c.line_to if i else c.move_to)(u,v)
                c.close_path()
            if linea:c.set_line_width(linea*S);c.set_line_join(C.LINE_JOIN_ROUND);c.stroke()
            else:c.fill()
    A=np.frombuffer(bytes(s.get_data()),'u1').reshape(h*S,s.get_stride())[:,:w*S];return cv2.resize(A,(w,h),interpolation=cv2.INTER_AREA).astype('f4')/255
def pinta(F,O,x0,y1,w,h,k,can=False):
    lon,lat=rejilla(x0,y1,w,h,k);c=muestra('NE1_HR_LC_SR',lon,lat).astype('f4')/255;g=muestra('GRAY_HR_SR',lon,lat).astype('f4')/255
    if g.ndim==3:g=g[...,0]
    M=mascara(F,x0,y1,w,h,k);
    # el relieve de Natural Earth deja el mar plano: se rellena bajo la costa para que el borde fino no salga azul
    tierra=(np.abs(c[...,2]-c[...,0])<.25)&(c[...,2]<c[...,0]+.02);t=tierra.astype('f4')
    for q in(3,9,25):
        b=cv2.GaussianBlur(c*t[...,None],(0,0),q);n=cv2.GaussianBlur(t,(0,0),q);f=(t<.5)&(n>.02);c[f]=(b/np.maximum(n,1e-3)[...,None])[f];t=np.where(f,1,t)
    base=cv2.GaussianBlur(g,(0,0),22);som=g-base;fino=g-cv2.GaussianBlur(g,(0,0),3)
    lum=c.mean(-1,keepdims=True);col=lum+(c-lum)*1.45
    col=col*np.array([1.06,.975,.99],'f4')
    col=np.clip(col,0,1.2)**1.9*.80
    som=np.clip(som,-.22,.2);col=col*(1+som[...,None]*2.9+fino[...,None]*1.7)
    luz=np.clip(som*3.0,0,1)[...,None];col=col+luz*np.array([.17,.10,.03],'f4');col=col+np.clip(-som*2.,0,1)[...,None]*np.array([.0,.015,.05],'f4')
    # luz de tarde: más cálida hacia el suroeste
    yy,xx=np.mgrid[0:h,0:w].astype('f4');gr=(xx/w)*.5+(1-yy/h)*.5;col*=(np.array([1.06,.98,.88],'f4')*(1-gr[...,None])+np.array([.98,1.0,1.02],'f4')*gr[...,None])
    return np.clip(col,0,1),M
def compone(x0,y1,w,h,k,F,O):
    col,M=pinta(F,O,x0,y1,w,h,k);cc=mascara(F,x0,y1,w,h,k,1.1)*M
    out=np.zeros((h,w,4),'f4')
    def sobre(rgb,a):
        nonlocal out;a=np.clip(a,0,1);A=a+out[...,3]*(1-a);out[...,:3]=(np.asarray(rgb,'f4')*a[...,None]+out[...,:3]*(out[...,3]*(1-a))[...,None])/np.maximum(A,1e-4)[...,None];out[...,3]=A
    N=mascara(O,x0,y1,w,h,k) if O else np.zeros((h,w),'f4')
    # aguas someras: turquesa pegado a la costa, y dos líneas finas
    U=np.maximum(M,N);d=cv2.distanceTransform((U<.5).astype('u1'),cv2.DIST_L2,5)/k
    ds=cv2.distanceTransform((M<.5).astype('u1'),cv2.DIST_L2,5)/k
    sobre([.10,.42,.50],.62*np.exp(-ds/26)*(1-N))
    sobre([.55,.93,.92],.55*np.exp(-ds/4.5)*(1-N))
    for q,a in((13,.34),(27,.18)):sobre([.75,.97,.97],a*np.exp(-((ds-q)/.9)**2)*(1-N))
    # sombra del bloque
    sh=cv2.GaussianBlur(np.roll(M,(int(9*k/1.6),int(6*k/1.6)),(0,1)),(0,0),7*k/1.6);sobre([.0,.05,.08],sh*.55)
    if O:
        yy,xx=np.mgrid[0:h,0:w].astype('f4');e=np.minimum.reduce([xx,yy,w-1-xx,h-1-yy])/(70*k);sobre([.13,.22,.26],N*.66*np.clip(e,0,1)**.8);sobre([.45,.6,.62],mascara(O,x0,y1,w,h,k,1.0)*.35*np.clip(e,0,1))
    # canto claro arriba a la izquierda, oscuro abajo a la derecha
    e1=np.clip(M-np.roll(M,(2,2),(0,1)),0,1);e2=np.clip(M-np.roll(M,(-2,-2),(0,1)),0,1)
    col=col*(1-cc[...,None]*.30);col=col+e1[...,None]*.30;col=col*(1-e2[...,None]*.45)
    sobre(col,M);return out
pen=[f for f in G['ccaa']['features'] if f['id'] not in('05','20')];can=[f for f in G['ccaa']['features'] if f['id']=='05']
M=compone(X0,Y1,W,H,K,pen,G['otros']['features'])
# Canarias, a otra escala, en su recuadro
import copy
P2=pyproj.Transformer.from_crs(4326,'+proj=laea +lat_0=28.3 +lon_0=-15.8 +units=km',always_xy=True);I2=pyproj.Transformer.from_crs('+proj=laea +lat_0=28.3 +lon_0=-15.8 +units=km',4326,always_xy=True)
S0=(P,I);P,I=P2,I2;w,h=int(500*K*.5),int(230*K*.5);CN=compone(-250,112,w,h,K*.5,can,None);P,I=S0
np.save('can.npy',CN);np.save('pen.npy',M)
def web(A,f,q):cv2.imwrite(f,(np.clip(A[...,[2,1,0,3]],0,1)*255+.5).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,q])
web(M,'pen.webp',88);web(CN,'can.webp',88)
L={'calas':(-2.03,36.80),'nerja':(-3.876,36.745),'sevilla':(-5.997,37.386),'malaga':(-4.416,36.715),'umbria':(-6.966,37.180),'burriana':(-0.055,39.86)}
print(W,H,{k:tuple(np.round([(P.transform(*v)[0]-X0)/(X1-X0)*100,(Y1-P.transform(*v)[1])/(Y1-Y0)*100],2)) for k,v in L.items()})
bg=np.zeros((H,W,3),'f4')+np.array([.03,.12,.17],'f4');a=M[...,3:];v=bg*(1-a)+M[...,:3]*a
v[H-h-20:H-20,20:20+w]=v[H-h-20:H-20,20:20+w]*(1-CN[...,3:])+CN[...,:3]*CN[...,3:]
cv2.imwrite('ver.jpg',(np.clip(v[...,::-1],0,1)*255).astype('u1'))

# imagen del juego: Canarias en su recuadro, fundida por los bordes
hy,hx=np.mgrid[0:h,0:w].astype('f4');fd=np.clip(np.minimum.reduce([hx,hy,w-1-hx,h-1-hy])/34,0,1);CN[...,3]*=fd
X,Y=16,H-h-14;z=M[Y:Y+h,X:X+w];a=CN[...,3:];A=a+z[...,3:]*(1-a);z[...,:3]=(CN[...,:3]*a+z[...,:3]*z[...,3:]*(1-a))/np.maximum(A,1e-4);z[...,3:]=A
c=C.ImageSurface(C.FORMAT_A8,W,H);q=C.Context(c);q.set_line_width(3);q.move_to(X+4,Y+6);q.line_to(X+w-46,Y+6);q.line_to(X+w,Y+58);q.line_to(X+w,Y+h);q.stroke();l=np.frombuffer(bytes(c.get_data()),'u1').reshape(H,c.get_stride())[:,:W].astype('f4')/255*.30;A=l+M[...,3]*(1-l);M[...,:3]=(l[...,None]*np.array([.85,.95,.97],'f4')+M[...,:3]*(M[...,3]*(1-l))[...,None])/np.maximum(A,1e-4)[...,None];M[...,3]=A
D=sys.argv[1] if len(sys.argv)>1 else '../../data/'
def baja(A,f,W2,q):
    p=np.concatenate([A[...,:3]*A[...,3:],A[...,3:]],-1);p=cv2.resize(p,(W2,round(W2*H/W)),interpolation=cv2.INTER_AREA);p[...,:3]/=np.maximum(p[...,3:],1e-4);web(p,f,q)
baja(M,D+'mapa.webp',1652,82);baja(M,D+'m/mapa.webp',1024,78)

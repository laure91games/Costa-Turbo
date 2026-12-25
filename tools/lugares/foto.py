# Color real del suelo de Nerja: de la ortofoto PNOA (CC-BY 4.0 scne.es) a una textura de albedo sin gente, sombrillas ni barcas
import sys;sys.path.insert(0,'/home/claude/geo')
from orto import *
from scipy import ndimage as ni
from shapely.geometry import Polygon
X0,Z0,WX=-922.,-160.,1526.;PW,PH=4096,2816;q=PW/WX;HZ=PH/q
gx,gz=np.meshgrid(X0+(np.arange(PW)+.5)/q,Z0+(np.arange(PH)+.5)/q);e,n=utm('ner',gx,gz);I=np.zeros((PH,PW,3),np.float32);C=np.zeros((PH,PW),np.float32)
for f,b in TL:   # las piezas se funden en los bordes para que no se vea la costura
    a=cv2.imread(f);r=(b[2]-b[0])/a.shape[1];a=cv2.GaussianBlur(a,(0,0),max(.3,.16/r)).astype(np.float32);h_,w_=a.shape[:2];k=np.minimum(np.minimum.outer(np.arange(h_)+1.,np.full(w_,1e9)),np.minimum(h_-np.arange(h_)[:,None],np.minimum(np.arange(w_)+1.,w_-np.arange(w_))[None]));k=np.clip(k/40,0,1)*(1 if r<.3 else .15)+1e-4;k=k.astype(np.float32);k[:3]=k[-3:]=0;k[:,:3]=k[:,-3:]=0
    u=((e-b[0])/(b[2]-b[0])*w_-.5).astype(np.float32);v=((b[3]-n)/(b[3]-b[1])*h_-.5).astype(np.float32);s=cv2.remap(np.dstack([a*k[...,None],k]),u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);I+=s[...,:3];C+=s[...,3]
M0=C>2e-5;I/=np.maximum(C,1e-6)[...,None];M=cv2.morphologyEx(cv2.copyMakeBorder(M0.astype(np.uint8),60,60,60,60,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,np.ones((31,31)))[60:-60,60:-60]>0;hu=M&~cv2.erode(M0.astype(np.uint8),np.ones((3,3))).astype(bool)
_w=cv2.GaussianBlur((M0&~hu).astype(np.float32),(0,0),4);I=np.where(hu[...,None],cv2.GaussianBlur(I*(M0&~hu)[...,None],(0,0),4)/np.maximum(_w,1e-3)[...,None],I)
# mapas del juego a esta malla
g=lambda A,i=cv2.INTER_LINEAR:cv2.remap(A.astype(np.float32),(((gx/S+.5)*N-.5)).astype(np.float32),(((gz/S+.5)*N-.5)).astype(np.float32),i)
t=np.load('out/terr_ner.npz');d=g(t['d']);h=g(t['h']);su=cv2.imread('/home/claude/costa-turbo/data/suelo_nerja.webp')[...,::-1].astype(np.float32)/255
if 1:  # la textura del juego va con el eje v hacia arriba
    s0=su;print('suelo arena por filas',s0[:1024,...,2].mean().round(3),s0[1024:,...,2].mean().round(3))
sb=g(su[...,2]);sr=g(su[...,0]);sg=g(su[...,1]);sb2=g(su[::-1,:,2])
print('arena en costa: directa',sb[(d>2)&(d<15)&M].mean().round(3),'volteada',sb2[(d>2)&(d<15)&M].mean().round(3))
if sb2[(d>2)&(d<15)&M].mean()>sb[(d>2)&(d<15)&M].mean():su=su[::-1];sb,sr,sg=[g(su[...,i]) for i in(2,0,1)]
are=(sb>.4)
azul=cv2.dilate(((I[...,0]-I[...,2]>14)&(d<16)).astype(np.uint8),np.ones((7,7)))>0   # agua que la foto mete en la orilla del juego
# arena: fuera sombrillas, toallas y gente (todo lo que se aparta del tono de alrededor)
def limpia(I,m,k,tol):
    B=np.where(m[...,None],I,0);a=cv2.blur(m.astype(np.float32),(k,k));mu=cv2.blur(B,(k,k))/np.maximum(a,1e-3)[...,None]
    for _ in range(3):
        ok=m&(np.abs(I-mu).max(-1)<tol);w=ok.astype(np.float32);a=cv2.GaussianBlur(w,(0,0),k/3);mu=cv2.GaussianBlur(I*w[...,None],(0,0),k/3)/np.maximum(a,1e-3)[...,None]
    ok=m&(np.abs(I-mu).max(-1)<tol*.8);w=cv2.GaussianBlur(ok.astype(np.float32),(0,0),1.2);fi=cv2.GaussianBlur(I*ok[...,None],(0,0),1.2)/np.maximum(w,1e-3)[...,None];k_=np.clip(w*1.6-.5,0,1)[...,None];return mu+(fi-mu)*k_*.8
L=limpia(I,are&M,41,16);w=np.clip(cv2.GaussianBlur((are&M).astype(np.float32),(0,0),2)*2-1,0,1)[...,None];J=I*(1-w)+L*w
# a lineal, sin velo y con la sombra aliviada
lin=np.clip(J/255,0,1)**2.2;lin=lin[...,::-1];lin=np.clip((lin-np.array([.018,.024,.030]))*1.04,0.002,1)
Lm=lin.mean(-1);blu=cv2.GaussianBlur(Lm*M,(0,0),6*q)/np.maximum(cv2.GaussianBlur(M.astype(np.float32),(0,0),6*q),1e-3);som=np.clip(1-Lm/np.maximum(blu*.45,1e-3),0,1);lin*=(1+.55*som)[...,None]
lin=lin**1.22*.92*np.array([1.05,1.0,.92]);print('arena',np.median(lin[are&M&(d>8)],0).round(3),'monte',np.median(lin[(~are)&M&(d>4)&(sr<.3)&(sg<.3)],0).round(3))
# sombras azuladas del vuelo: el verde y la tierra no son azules
os_=np.clip(1-lin.mean(-1)/.12,0,1);lin[...,2]=lin[...,2]*(1-os_)+np.minimum(lin[...,2],np.minimum(lin[...,1]*.62,lin[...,0]*.9+.006))*os_
# al pie del Balcón la perspectiva de la foto no casa con el cortado: tierra seca y roca
import ner_det as nd
def msk(P,b):
    m=np.zeros((PH,PW),np.uint8);g_=Polygon(P).buffer(0).buffer(b);cv2.fillPoly(m,[np.round((np.array(g_.exterior.coords)-[X0,Z0])*q).astype(np.int32)],255);return cv2.GaussianBlur(m,(0,0),2.5).astype(np.float32)/255
bal=np.clip(msk([p[:2] for p in nd.PASEO],3.5)+msk(nd.PLAZA,.5)*0,0,1)*(gz<34);rn_=cv2.GaussianBlur(np.random.RandomState(3).rand(PH,PW).astype(np.float32),(0,0),6);rn_=(rn_-rn_.mean())/rn_.std();ti=np.array([.235,.185,.125])*(1+.22*np.clip(rn_,-2,2))[...,None];lin=lin*(1-bal[...,None])+ti*bal[...,None]
# junto al agua la foto trae espuma: se copia el tono de la arena de más arriba
ed=np.clip((d-1.5)/3,0,1);bu=((d>5)&M&~azul);bb=cv2.GaussianBlur(lin*bu[...,None],(0,0),7*q)/np.maximum(cv2.GaussianBlur(bu.astype(np.float32),(0,0),7*q),1e-3)[...,None];ed=ed*(1-cv2.GaussianBlur(azul.astype(np.float32),(0,0),3));lin=lin*ed[...,None]+bb*.9*(1-ed)[...,None]
al=np.clip((d+3)/2,0,1)*np.clip(cv2.GaussianBlur(cv2.erode(M.astype(np.uint8),np.ones((5,5)),iterations=6).astype(np.float32),(0,0),14)*2-1,0,1)
lin=np.where(are[...,None],lin*np.array([1.12,1.01,.86]),lin);fondo=np.median(lin[(al>.9)],0);lin=np.where(al[...,None]>.003,lin,fondo);o=(np.clip(lin,0,1)**(1/2.2)*255).round().astype(np.uint8);A=(al*255).round().astype(np.uint8)
im=np.dstack([o[...,::-1],A])[::-1];np.save('/tmp/foto_ner.npy',im)   # fila 0 arriba = z máximo, como el resto de texturas
from PIL import Image
Image.fromarray(im[...,[2,1,0,3]]).save('/home/claude/costa-turbo/data/foto_nerja.webp',quality=80,method=5,alpha_quality=60)
import os;print(os.path.getsize('/home/claude/costa-turbo/data/foto_nerja.webp')/1e6,'MB  caja',X0,Z0,WX,HZ);cv2.imwrite('/tmp/v.jpg',cv2.resize((im[...,:3]*(A[::-1][...,None]/255.)).astype(np.uint8)[:, ::-1],(1500,1031),interpolation=cv2.INTER_AREA))

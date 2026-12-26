# color real del suelo de la ría de Vigo, de la ortofoto PNOA (CC-BY 4.0 scne.es): sin el puente (va modelado), barcos ni sombras duras
from vbase import *
import sys,os
from PIL import Image
k='vig';NOM='vigo';X0,Z0,WX,PW,PH=-922.,-740.,1844.,3072,2768;q=PW/WX;HZ=PH/q
gx,gz=np.meshgrid(X0+(np.arange(PW)+.5)/q,Z0+(np.arange(PH)+.5)/q);I,M=foto(gx,gz,.45);I=I.astype(np.float32)
# el tablero del puente y su sombra: se rellenan con el monte de alrededor
DK=np.array([(-370,-175),(-396,-150),(-424,-120),(-455,-76),(-480,-30),(-497,15),(-510,70),(-518,130),(-525,200),(-532,280),(-535.5,330),(-594,942)],float)
def pinta_l(P,w):
    J=np.zeros((PH,PW),np.uint8);cv2.polylines(J,[np.round(np.column_stack([(P[:,0]-X0)*q-.5,(P[:,1]-Z0)*q-.5])*16).astype(np.int32)],False,255,int(w*q),cv2.LINE_AA,4);return J
hu=np.maximum(pinta_l(DK,30),pinta_l(DK[3:]+np.array([-14,2]),30))>0;ve=((2*I[...,1]-I[...,2]-I[...,0])/(I.sum(-1)+1)>.02)&(I.mean(-1)<120)&~cv2.dilate(hu.astype(np.uint8),np.ones((5,5))).astype(bool)
rs=np.random.RandomState(2);B1=cv2.GaussianBlur(I*ve[...,None],(0,0),22*q)/np.maximum(cv2.GaussianBlur(ve.astype(np.float32),(0,0),22*q),1e-3)[...,None];ru=cv2.GaussianBlur(rs.randn(PH,PW).astype(np.float32),(0,0),2.2);ru/=ru.std();ru2=cv2.GaussianBlur(rs.randn(PH,PW).astype(np.float32),(0,0),9);ru2/=ru2.std();w=cv2.GaussianBlur(hu.astype(np.float32),(0,0),2.)[...,None];I=I*(1-w)+B1*(1+.16*ru+.12*ru2)[...,None]*w
g=lambda A:cv2.remap(A.astype(np.float32),((gx/S+.5)*N-.5).astype(np.float32),((gz/S+.5)*N-.5).astype(np.float32),cv2.INTER_LINEAR)
t=np.load(f'out/terr_{k}.npz');d=g(t['d']);pl=g(t['pl']);h=g(t['h']);su=cv2.imread(f'out/suelo_{k}.webp')[::-1].astype(np.float32)/255;sr=g(su[...,2]);sg=g(su[...,1]);are=pl>.5
def limpia(I,m,kk,tol):
    a=cv2.blur(m.astype(np.float32),(kk,kk));mu=cv2.blur(I*m[...,None],(kk,kk))/np.maximum(a,1e-3)[...,None]
    for _ in range(3):
        w=(m&(np.abs(I-mu).max(-1)<tol)).astype(np.float32);a=cv2.GaussianBlur(w,(0,0),kk/3);mu=cv2.GaussianBlur(I*w[...,None],(0,0),kk/3)/np.maximum(a,1e-3)[...,None]
    ok=m&(np.abs(I-mu).max(-1)<tol*.8);w=cv2.GaussianBlur(ok.astype(np.float32),(0,0),1.1);fi=cv2.GaussianBlur(I*ok[...,None],(0,0),1.1)/np.maximum(w,1e-3)[...,None];k_=np.clip(w*1.6-.5,0,1)[...,None];return mu+(fi-mu)*k_*.8
seca=are&M&((I[...,2]-I[...,0])>(4 if False else -6))&(I.mean(-1)>140);L=limpia(I,seca,33,20);w=np.clip(cv2.GaussianBlur((are&M).astype(np.float32),(0,0),1.6)*2-1,0,1)[...,None];J=I*(1-w)+L*w
lin=np.clip(J/255,0,1)**2.2;lin=lin[...,::-1];vel=np.array([.008,.014,.020]);lin=np.clip((lin-vel)*1.05,.002,1)
Lm=lin.mean(-1);blu=cv2.GaussianBlur(Lm*M,(0,0),6*q)/np.maximum(cv2.GaussianBlur(M.astype(np.float32),(0,0),6*q),1e-3);som=np.clip(1-Lm/np.maximum(blu*.45,1e-3),0,1);lin*=(1+.7*som)[...,None]
lin=lin**1.10*1.02*np.array([1.06,1.02,.88])
os_=np.clip(1-lin.mean(-1)/.12,0,1);lin[...,2]=lin[...,2]*(1-os_)+np.minimum(lin[...,2],np.minimum(lin[...,1]*.62,lin[...,0]*.95+.006))*os_
gg=np.clip((lin[...,1]-lin[...,0]*1.02)/(lin[...,1]+1e-4)*7,0,1);lin[...,2]=lin[...,2]*(1-gg)+np.minimum(lin[...,2],lin[...,1]*.52)*gg;lin[...,0]*=1+.16*gg
# bajo los árboles, tierra y hierba; en la arena, tono dorado
lin=np.where(are[...,None],lin*(np.array([1.02,1.0,.95]) if False else np.array([1.05,1.0,.90])),lin)
azul=cv2.dilate(((I[...,0]-I[...,2]>26)&(d<18)).astype(np.uint8),np.ones((5,5)))>0;ed=np.clip((d-1.5)/3,0,1);bu=((d>5)&M&~azul);bb=cv2.GaussianBlur(lin*bu[...,None],(0,0),9*q)/np.maximum(cv2.GaussianBlur(bu.astype(np.float32),(0,0),9*q),1e-3)[...,None];ed=ed*(1-cv2.GaussianBlur(azul.astype(np.float32),(0,0),2));lin=lin*ed[...,None]+bb*.92*(1-ed)[...,None]
# tejados: su color no vale para el suelo que rodea al edificio
ca=cv2.dilate(((sg>.75)&(sr>.75)).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(4*q)|1,)*2))>0;li=((~ca)&(d>4)&M&~are).astype(np.float32);bb=cv2.GaussianBlur(lin*li[...,None],(0,0),7*q)/np.maximum(cv2.GaussianBlur(li,(0,0),7*q),2e-3)[...,None];ls=cv2.resize(li,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA);b2=cv2.GaussianBlur(cv2.resize(lin*li[...,None],None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),5*q)/np.maximum(cv2.GaussianBlur(ls,(0,0),5*q),2e-3)[...,None];b2=cv2.resize(b2,(PW,PH));kk=np.clip(cv2.GaussianBlur(li,(0,0),7*q)*9,0,1)[...,None];bb=bb*kk+b2*(1-kk);w=cv2.GaussianBlur((ca&~are).astype(np.float32),(0,0),1.2)[...,None];lin=lin*(1-w)+np.minimum(bb,.16)*w
lu=lin.mean(-1);cl=np.where(are|(d<4),1.,np.minimum(1,(.17/np.maximum(lu,1e-3))**.65));lin*=cv2.GaussianBlur(cl.astype(np.float32),(0,0),.8)[...,None]
al=np.clip((d+3)/2,0,1)*np.clip(cv2.GaussianBlur(cv2.erode(M.astype(np.uint8),np.ones((5,5)),iterations=4).astype(np.float32),(0,0),9)*2-1,0,1)
# bordes de la caja, fundidos
eb=np.minimum.reduce([gx-X0+30*(X0<-900),X0+WX-gx+30*(X0+WX>900),gz-Z0,Z0+HZ-gz+30]);al*=np.clip(eb/26,0,1)
f=np.median(lin[al>.9],0);lin=np.where(al[...,None]>.003,lin,f);o=(np.clip(lin,0,1)**(1/2.2)*255).round().astype(np.uint8);A=(al*255).round().astype(np.uint8);im=np.dstack([o[...,::-1],A])[::-1]
p=f'/home/claude/costa-turbo/data/foto_{NOM}.webp';Image.fromarray(im[...,[2,1,0,3]]).save(p,quality=80,method=5,alpha_quality=60);print(os.path.getsize(p)/1e6,'MB caja',X0,Z0,WX,round(HZ,2),'arena',np.median(lin[are&(al>.9)],0).round(3),'monte',np.median(lin[(~are)&(al>.9)&(sr<.3)&(sg<.3)],0).round(3))
cv2.imwrite('/tmp/v.jpg',cv2.resize((im[...,:3]*(im[...,3:]/255.)).astype(np.uint8)[:,::-1],(1500,int(1500*PH/PW)),interpolation=cv2.INTER_AREA))

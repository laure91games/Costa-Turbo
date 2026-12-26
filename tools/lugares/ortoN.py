# mosaico de la ortofoto PNOA (CC-BY 4.0 scne.es) de Santander y San Sebastián, en coordenadas del juego
from base import *
import glob
_f=lambda d,k:glob.glob(f'/home/claude/geo/orto_{d}/*{k}*')[0]
FI={'san':{(0,0):'pbqejw',(1,0):'0vrywb',(1,1):'1pahlb',(2,0):'rzb0xd',(2,1):'pos5b4'},'don':{(0,0):'xoohuv',(0,2):'gwhtv2',(1,0):'aizyjp',(1,1):'uqc3k9',(1,2):'bxe983',(2,0):'gxakk7',(2,1):'dpfppq',(2,2):'ga0ad8'}}
E0={'san':436674,'don':580146};N0={'san':4813974,'don':4797738.5};GE={'san':'sdi9qk','don':'3r404t'}
def TLS(k):
    L=[(_f(k,GE[k]),(E0[k],N0[k]-1687.5,E0[k]+2250,N0[k]))]
    for (r,c),v in FI[k].items():e,n=E0[k]+750*c,N0[k]-562.5*r;L.append((_f(k,v),(e,n-562.5,e+750,n)))
    if k=='san':L.append((_f(k,'rz3qwo'),(437944,4813160,438044,4813235)))
    return L
def foto(k,gx,gz,suave=.5):
    """ortofoto y máscara en los puntos dados (fundidas las piezas por sus bordes)"""
    e,n=utm(k,gx,gz);H,W=gx.shape;I=np.zeros((H,W,3),np.float32);C=np.zeros((H,W),np.float32)
    for f,b in TLS(k):
        a=cv2.imread(f);r=(b[2]-b[0])/a.shape[1];a=cv2.GaussianBlur(a,(0,0),max(.3,suave/r)).astype(np.float32) if suave/r>.35 else a.astype(np.float32);h_,w_=a.shape[:2]
        kk=np.minimum.outer(np.minimum(np.arange(h_)+1.,h_-np.arange(h_)),np.full(w_,1e9));kk=np.minimum(kk,np.minimum(np.arange(w_)+1.,w_-np.arange(w_))[None]);kk=np.clip(kk/45,0,1)*(1. if r<.3 else .6 if r<1 else 2e-3)+1e-6;kk[:3]=kk[-3:]=0;kk[:,:3]=kk[:,-3:]=0
        if r<.3:kk*=0   # el detalle del palacio se modela aparte
        kk=kk.astype(np.float32);u=((e-b[0])/(b[2]-b[0])*w_-.5).astype(np.float32);v=((b[3]-n)/(b[3]-b[1])*h_-.5).astype(np.float32);s=cv2.remap(np.dstack([a*kk[...,None],kk]),u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);I+=s[...,:3];C+=s[...,3]
    M=C>1e-7;return I/np.maximum(C,1e-9)[...,None],M
if __name__=='__main__':
    for k in('san','don'):
        carga(k);I,M=foto(k,X,Z);d=np.load(f'd_{k}.npy');I=I.astype(np.uint8);c=np.abs(d)<.9;I[c]=(0,0,255);c=json.load(open(f'c_{k}.json'));cv2.polylines(I,[px(np.column_stack([c['x'],c['z']]),N)],True,(0,255,255),3,cv2.LINE_AA,4);cv2.imwrite(f'/tmp/of_{k}.jpg',cv2.resize(I[::-1,::-1],(1500,1500),interpolation=cv2.INTER_AREA),[1,88])

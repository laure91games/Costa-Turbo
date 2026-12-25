# mosaico de la ortofoto PNOA (CC-BY 4.0 scne.es) en coordenadas del juego: orto(x,z) y guarda recorte
from base import *
P='/home/claude/geo/orto/mcp-remote-devices-blob-'
TL=[(P+'1798215373701-6540fy-8b2428f2.jpg',(421779.3,4066823.0,422374.5,4067269.4)),
(P+'1798215920768-25ws48-bc486cfc.jpg',(422340,4067205.0,422710,4067482.5)),(P+'1798215920768-nm3m0y-a173175c.jpg',(422340,4067482.5,422710,4067760)),(P+'1798215920768-x0rnbt-93e056e0.jpg',(422710,4067482.5,423080,4067760)),
(P+'1798215912877-twvupc-06edde5c.jpg',(422179,4067200,422379,4067350)),(P+'1798215912877-z6v8nq-81019dab.jpg',(421979,4067050,422179,4067200)),(P+'1798215912878-89ww79-ec66b45b.jpg',(422179,4067050,422379,4067200)),
(P+'1798215912878-gzl8a7-53021e16.jpg',(421779,4066900,421979,4067050)),(P+'1798215912878-k6vpse-53499f04.jpg',(421979,4066900,422179,4067050)),(P+'1798215912878-k0j47u-96019a98.jpg',(421779,4066750,421979,4066900)),
(P+'1798215920767-owev9n-ceb2df76.jpg',(421510,4066740,421710,4066890)),(P+'1798215920768-4zrx07-a3d37d91.jpg',(421710,4066740,421910,4066890))]
import os
def rec(x0,x1,z0,z1,q):
    """recorte con norte arriba y este a la derecha (x decrece hacia la derecha)"""
    W=int((x1-x0)*q);H=int((z1-z0)*q);gx,gz=np.meshgrid(x1-(np.arange(W)+.5)/q,z1-(np.arange(H)+.5)/q);e,n=utm('ner',gx,gz);I=np.zeros((H,W,3),np.uint8);M=np.zeros((H,W),bool)
    for f,b in TL:
        a=cv2.imread(f);u=(e-b[0])/(b[2]-b[0])*a.shape[1]-.5;v=(b[3]-n)/(b[3]-b[1])*a.shape[0]-.5;s=cv2.remap(a,u.astype(np.float32),v.astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR);m=(u>1)&(v>1)&(u<a.shape[1]-2)&(v<a.shape[0]-2);I[m]=s[m];M|=m
    return I,M
def rot(I,x0,x1,z0,z1,q,p=20):
    for v in range(int(np.ceil(x0/p))*p,int(x1)+1,p):X_=int((x1-v)*q);cv2.line(I,(X_,0),(X_,I.shape[0]),(255,255,255) if v%100 else (0,255,255),1);cv2.putText(I,str(v),(X_+2,11),0,.4,(0,0,255),1)
    for v in range(int(np.ceil(z0/p))*p,int(z1)+1,p):Y_=int((z1-v)*q);cv2.line(I,(0,Y_),(I.shape[1],Y_),(255,255,255) if v%100 else (0,255,255),1);cv2.putText(I,str(v),(2,Y_-2),0,.4,(0,0,255),1)
    return I

def malla(b=.5):
    """ortofoto sobre la malla del terreno (N×N), suavizada a su resolución"""
    e,n=utm('ner',X,Z);I=np.zeros((N,N,3),np.float32);M=np.zeros((N,N),bool)
    for f,q in TL:
        a=cv2.imread(f);r=(q[2]-q[0])/a.shape[1];a=cv2.GaussianBlur(a,(0,0),max(.3,b/r));u=(e-q[0])/(q[2]-q[0])*a.shape[1]-.5;v=(q[3]-n)/(q[3]-q[1])*a.shape[0]-.5;m=(u>1)&(v>1)&(u<a.shape[1]-2)&(v<a.shape[0]-2);s=cv2.remap(a,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR);I[m]=s[m];M|=m
    return I,M
def verdor(I):
    B,G,R=[I[...,i] for i in range(3)];t=B+G+R+1;ex=(2*G-R-B)/t;rb=(R-B)/t;return np.clip((ex-.028)/.045,0,1)*np.clip((158-t/3)/32,0,1)*np.clip((rb+.225)/.05,0,1)

# Burriana: del plano (capturas de OpenStreetMap unidas) a máscaras de 2048² en el cuadro del juego
import numpy as np,cv2
from scipy import ndimage as ni
M=cv2.imread('bur/mosaico.png');ok=cv2.imread('bur/ok.png',0)>0;N=2048;S=1844.;K=.9167;X0=Y0=-1900
M[~ok]=(223,211,170)
# imagen de la caja con filas=z creciente y columnas=x creciente
j,i=np.mgrid[0:N,0:N];X=((i+.5)/N-.5)*S;Z=((j+.5)/N-.5)*S;px=20-X/K;py=-400-Z/K
B=cv2.remap(M,(px-X0).astype(np.float32),(py-Y0).astype(np.float32),cv2.INTER_LINEAR)[...,::-1].astype(int)
def cerca(c,t=14):return (np.abs(B-np.array(c)).max(-1)<t)
import collections
q=(B//4*4).reshape(-1,3);u,n=np.unique(q,axis=0,return_counts=True);o=np.argsort(-n)[:40]
for k in o:print(u[k],n[k])
np.save('bur/B.npy',B.astype(np.uint8))

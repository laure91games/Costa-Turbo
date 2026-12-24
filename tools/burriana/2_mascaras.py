import numpy as np,cv2
from scipy import ndimage as ni
B=np.load('bur/B.npy').astype(int);N=2048;S=1844.;m=S/N
c=lambda col,t=9:np.abs(B-np.array(col)).max(-1)<=t
el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
op=lambda a,r:cv2.morphologyEx(a.astype(np.uint8),cv2.MORPH_OPEN,el(r))>0
cl=lambda a,r:cv2.morphologyEx(a.astype(np.uint8),cv2.MORPH_CLOSE,el(r))>0
def grandes(a,n):
    l,k=ni.label(a);s=ni.sum(a,l,range(1,k+1));return np.isin(l,1+np.where(s>n)[0])
agua=c((170,211,223),12);R,G,Bl=B[...,0],B[...,1],B[...,2]
roca=grandes(op(c((170,170,170),10),1),160);roca=cl(roca,4)
mar=grandes(op(cl(agua,6)&~roca,4),9000)
# el rótulo y la línea de costa sobre el agua: rellena huecos pequeños dentro del mar
h=~mar&~roca;l,k=ni.label(h);s=ni.sum(h,l,range(1,k+1));
for a in np.where(s<2600)[0]:
    z=l==a+1
    if (ni.binary_dilation(z,iterations=3)&roca).sum()==0:mar|=z
arena=(R>228)&(G>215)&(Bl>160)&(Bl<198)&(R-Bl>48)
arena=grandes(op(cl(arena,7)&~mar&~roca,3),4000)
calle=c((254,254,254),6)
calle=grandes(calle&~mar,120)
edi=c((217,208,201),7);edi=grandes(op(edi,1),40)
verde=c((205,235,176),7)|c((200,215,171),9)|c((200,250,204),6)|c((176,206,166),6);huerto=c((174,223,163),12)|c((168,215,155),10)
verde=grandes(op(cl(verde,3),3),900)
huerto=grandes(op(cl(huerto,5),4),3000)
gris=c((224,223,223),5)|c((237,237,237),5);gris=op(cl(gris,2),2)
pas=np.zeros((N,N,3),np.uint8)
for a,col in((gris,(200,200,200)),(verde,(150,220,120)),(huerto,(90,170,70)),(arena,(240,220,140)),(calle,(255,255,255)),(edi,(170,80,60)),(mar,(60,120,170)),(roca,(70,70,70))):pas[a]=col
np.savez_compressed('bur/mas.npz',mar=mar,roca=roca,arena=arena,calle=calle,edi=edi,verde=verde,huerto=huerto,gris=gris)
cv2.imwrite('bur/mas.jpg',cv2.resize(pas[::-1,::-1,::-1],(1300,1300),interpolation=cv2.INTER_AREA))

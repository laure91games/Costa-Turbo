# bateas: las del plano, más dos hileras que hacen calle a los lados del circuito (x, z, giro)
from vbase import *
from scipy.spatial import cKDTree
import json
c=json.load(open('c_vig.json'));Q=np.column_stack([c['x'],c['z']]);K=cKDTree(Q);d=np.load('d_vig.npy');dn=lambda p:d[int(np.clip((p[1]/S+.5)*N,0,N-1)),int(np.clip((p[0]/S+.5)*N,0,N-1))];B=[]
def pon(x,z,g,mi=31,sep=44):
    if K.query((x,z))[0]<mi or max(abs(x),abs(z))<S/2 and dn((x,z))>-26:return
    if any(math.hypot(x-b[0],z-b[1])<sep for b in B):return
    B.append([round(float(x),1),round(float(z),1),round(float(g),2)])
rs=np.random.RandomState(3);t=np.gradient(Q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]
for i in range(50,112,1):
    if (i-50)%11==0:
        for s in(-1,1):
            for q in(0,1):
                j=i+(5 if q else 0);n=np.array([-t[j,1],t[j,0]])*s;p=Q[j]+n*(35+q*62+rs.uniform(-3,5));pon(p[0],p[1],math.atan2(t[j,0],t[j,1])+rs.uniform(-.12,.12))
for p in 'RG':
    for e in carga()['O']:
        if e[1].get('mm')=='mussel_raft':
            for l in linR(e):
                g=juego(p,l);m=g[:-1].mean(0)
                if (lado(*m)>0)!=(p=='R') or m[0]>1500 or m[1]>1300 or m[0]<-1300:continue
                if len(g)<4:continue
                e1=g[1]-g[0];pon(m[0],m[1],math.atan2(e1[0],e1[1]),mi=33,sep=36)
json.dump(B,open('bateas.json','w'));print(len(B),'bateas; dentro',sum(max(abs(b[0]),abs(b[1]))<922 for b in B))
im=cv2.imread('r_vig.png');n=im.shape[0]
for x,z,g in B:
    a=np.array([(-8.5,-11.5),(8.5,-11.5),(8.5,11.5),(-8.5,11.5)]);co_,s=math.cos(g),math.sin(g);q=np.column_stack([x+a[:,0]*co_+a[:,1]*s,z-a[:,0]*s+a[:,1]*co_]);cv2.fillPoly(im,[np.round((.5-q/S)*n*16).astype(np.int32)],(40,60,120),cv2.LINE_AA,4)
cv2.imwrite('/tmp/v.jpg',im)

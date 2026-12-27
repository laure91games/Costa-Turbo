from bagua import *
from rutas import cr
# eje de la ría: a cada paso se tiran perpendiculares a las dos orillas (sin contar los diques) y se toma el punto medio
AP0=np.array([(-640,-860),(-640,-700),(-638,-560),(-634,-440),(-600,-340),(-530,-240),(-430,-140),(-320,-50),(-200,0),(-60,35),(80,65),(210,105),(330,150),(440,195),(530,260),(590,350),(650,447),(715,550),(785,660),(840,745)],float)
def carga_d():return np.load('d_bil.npy')
def eje(d,paso=20.):
    I=(d<0).astype(np.uint8);I[pinta([Polygon(DIQ1).buffer(1.5),Polygon(DIQ2).buffer(1.5)],N,1)>0]=0;ag=lambda p:I[int((p[1]/S+.5)*N),int((p[0]/S+.5)*N)]>0
    P=AP0
    for _ in range(3):
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t=np.arange(0,s[-1],paso);Q=np.column_stack([np.interp(t,s,P[:,i]) for i in(0,1)]);Q=gf(Q,(1.5,0),mode='nearest');T=np.gradient(Q,axis=0);T/=np.hypot(*T.T)[:,None];M=np.column_stack([-T[:,1],T[:,0]]);R=[]   # M: hacia la derecha según se baja la ría
        for q,m in zip(Q,M):
            e=[]
            for sg in(1,-1):
                r=0
                while r<110 and ag(q+m*sg*r):r+=.5
                e.append(r)
            R.append((q+m*(e[0]-e[1])/2,(e[0]+e[1])/2))
        P=gf(np.array([r[0] for r in R]),(1.2,0),mode='nearest');h=np.array([r[1] for r in R])
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];return P,gf(h,1.5),s
def traza(d):
    P,h,s=eje(d);T=np.gradient(P,axis=0);T/=np.hypot(*T.T)[:,None];M=np.column_stack([-T[:,1],T[:,0]]);at=lambda q:(np.array([np.interp(q,s,P[:,i]) for i in(0,1)]),(lambda m:m/np.hypot(*m))(np.array([np.interp(q,s,M[:,i]) for i in(0,1)])),np.interp(q,s,h))
    return P,h,s,at
ATJ=[[501,160],[470,130],[440,106],[412,88],[380,65],[330,44],[290,29],[258,21],[228,25],[200,40],[172,51],[136,50]]
A0,A1=70.,2060.     # dónde se da la vuelta: pasado el Zubizuri y pasado el Puente Colgante (metros de eje)
def recorrido(d,off=None):
    P,h,s,at=traza(d);R=[];pr=lambda q,o:tuple((at(q)[0]+at(q)[1]*o).round(1))
    # separación de cada carril al eje: serpentea sin cruzarse con el otro
    ida=lambda q:27+11*np.sin(q/82.+.6)*ss(A0,A0+160,q)*ss(A1,A1-140,q);vue=lambda q:-(27+11*np.sin(q/82.+.6+2.5)*ss(A0,A0+160,q)*ss(A1,A1-140,q))
    # entre la Carola y el Puente Colgante la vuelta hace eslalon entre gabarras fondeadas
    v0=vue;vue=lambda q:lerp(v0(q),-38+25*np.sin((q-1375)/27.5),ss(1440,1500,q)*ss(1800,1740,q));v1=vue;vue=lambda q:max(v1(q),-(at(q)[2]-20+0*q));L=[]
    for q in np.arange(A0+36,A1-34,44):L.append(pr(q,ida(q)))
    L+=[pr(A1+4,27),pr(A1+25,13),pr(A1+29,-8),pr(A1+12,-26)]
    for q in np.r_[np.arange(A1-38,1800,-44),np.arange(1800,1378,-22),np.arange(1378,A0+30,-44)]:L.append(pr(q,vue(q)))
    L+=[pr(A0-2,-27),pr(A0-23,-13),pr(A0-27,8),pr(A0-10,26)]
    return L,(P,h,s,at)
if __name__=='__main__':
    d=carga_d();L_,(P,h,s,at)=recorrido(d);print('eje',round(s[-1]),'anchos',[(int(q),round(float(at(q)[2]*2))) for q in range(0,int(s[-1]),150)])
    # se empieza a contar cerca del Guggenheim
    i0=int(np.argmin([np.hypot(p[0]+560,p[1]+225) for p in L_[:len(L_)//2]]));L_=L_[i0:]+L_[:i0]
    Q,L=cr([list(p) for p in L_]);v=mc(d,[(Q[:,1]/S+.5)*N-.5,(Q[:,0]/S+.5)*N-.5],order=1);tt=np.gradient(Q,axis=0);y=np.unwrap(np.arctan2(tt[:,0],tt[:,1]));kr=np.abs(np.gradient(y))/(L/640);print('largo',round(L),'puntos',len(L_),'orilla',round(-v.max(),1),'en',int(v.argmax()),'radio mínimo',round(1/kr.max(),1),'en',int(kr.argmax()),'cerca:',[(i,int(-v[i])) for i in range(0,640,4) if v[i]>-20])
    def ex(im,T):
        cv2.polylines(im,[T(P)],False,(200,200,0),1,cv2.LINE_AA,4);cv2.polylines(im,[T(Q)],True,(0,0,255),2,cv2.LINE_AA,4);cv2.polylines(im,[T(ATJ)],False,(0,140,255),2,cv2.LINE_AA,4)
        for i in range(0,640,20):cv2.putText(im,str(i),tuple((T(Q[i])//16+6).tolist()),0,.6,(0,255,255),2,cv2.LINE_AA);cv2.circle(im,tuple((T(Q[i])//16).tolist()),4,(0,255,255),-1)
    plano((d<0).astype(np.uint8),*([float(a) for a in sys.argv[1:5]] or [900,-900,900,-900]),ex=ex);json.dump({'x':Q[:,0].tolist(),'z':Q[:,1].tolist(),'P':[list(map(float,p)) for p in L_],'len':L,'at':[ATJ]},open('c_bil.json','w'))

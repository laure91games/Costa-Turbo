# Madrid: trazado de ida y vuelta por el Manzanares. Escribe c_mad.json (recorrido, atajo, islotes, presas)
from magua import *
from rutas import cr
A0,A1=REY+108,TOL+98          # dónde se da la vuelta: pasado el puente del Rey y pasado el de Toledo
P1,P2=612.,1408.              # presas
ISL=[(735,0,46,5.2),(985,2,40,5.6),(1180,-2,44,5.0),(1535,1,42,5.2),(2010,8,44,5.4),(2330,0,46,5.6)]   # islotes: metros de eje, separación, largo, media anchura
FIJ=[(P1,17.3),(SEG,20.),(P2,17.3),(SIS,27.),(TOL,24.)]      # donde el carril tiene que pasar por el centro de un arco
_k=lambda q,s,a,b:np.clip(1-(np.abs(q-s)-a)/b,0,1)
def carril(q,fase,sg):
    b=27+12*np.sin(q/74.+fase)*ss(A0,A0+150,q)*ss(A1,A1-130,q);b+=5*np.sin(q/41.+fase*2.3)*ss(A0,A0+150,q)*ss(A1,A1-130,q)
    for s,o in FIJ:w=_k(q,s,16,52);w=w*w*(3-2*w);b=b*(1-w)+o*w
    for s,o,l,h in ISL:w=_k(q,s,l/2,36);w=w*w*(3-2*w);b=b*(1-w)+max(b,h+15+sg*o)*w
    return sg*min(b,HW-14)
def recorrido():
    L=[];p=lambda q,o:tuple(pr(q,o).round(1))
    for q in np.arange(A0+36,A1-34,40):L.append(p(q,carril(q,.4,1)))
    L+=[p(A1+3,27),p(A1+24,14),p(A1+28,-8),p(A1+11,-26)]
    for q in np.arange(A1-36,A0+30,-40):L.append(p(q,carril(q,3.1,-1)))
    L+=[p(A0-2,-27),p(A0-23,-14),p(A0-27,8),p(A0-10,26)]
    return L
def atajo():
    q=np.arange(CA1+98,CA0-86,-16.);b=[]
    for s in q:b.append(tuple(pr(s,lerp(oCan(s),carril(s,3.1,-1),max(ss(CA1+4,CA1+96,s),ss(CA0-4,CA0-84,s)))).round(1)))
    return [list(map(float,p)) for p in b]
def salida(L):   # se empieza a contar frente al Palacio, río abajo
    i=int(np.argmin([abs(cerca(p)[0]-712)+(1e3 if cerca(p)[1]<0 else 0) for p in L]));return L[i:]+L[:i]
def dagua():
    W=mascara();return (np.where(W>0,-cv2.distanceTransform(W,cv2.DIST_L2,5),cv2.distanceTransform(1-W,cv2.DIST_L2,5))*S/N).astype(np.float32),W
if __name__=='__main__':
    L_=salida(recorrido());AT=atajo();d,W=dagua();Q,L=cr([list(p) for p in L_]);v=mc(d,[(Q[:,1]/S+.5)*N-.5,(Q[:,0]/S+.5)*N-.5],order=1);tt=np.gradient(Q,axis=0);y=np.unwrap(np.arctan2(tt[:,0],tt[:,1]));kr=np.abs(np.gradient(y))/(L/640)
    qa=np.array(AT);la=np.hypot(*np.diff(qa,axis=0).T).sum();ia,ib=[int(np.hypot(*(Q-p).T).argmin()) for p in(qa[0],qa[-1])];print('largo',round(L),'puntos',len(L_),'orilla',round(-v.max(),1),'en',int(v.argmax()),'radio mínimo',round(1/kr.max(),1),'en',int(kr.argmax()),'| atajo',round(la),'contra',round((ib-ia)%640*L/640),'de',ia,'a',ib,'| CA',round(CA0),round(CA1),'A',round(A0),round(A1))
    def ex(im,T):
        cv2.polylines(im,[T(Q)],True,(0,0,255),2,cv2.LINE_AA,4);cv2.polylines(im,[T(qa)],False,(0,200,255),2,cv2.LINE_AA,4)
        for s,h,n in((REY,60,'rey'),(P1,60,'presa'),(SEG,95,'segovia'),(P2,60,'presa'),(AND,60,'andorra'),(SIS,70,'san isidro'),(TOL,95,'toledo')):cv2.line(im,tuple((T(pr(s,-h))//16).tolist()),tuple((T(pr(s,h))//16).tolist()),(255,255,255),2);cv2.putText(im,n,tuple((T(pr(s,h+6))//16).tolist()),0,.7,(255,255,255),2,cv2.LINE_AA)
        for s,o,l,h in ISL:cv2.fillPoly(im,[T(np.array([pr(s+l/2*math.cos(a),o+h*math.sin(a)) for a in np.linspace(0,6.283,24)]))],(60,160,60),cv2.LINE_AA,4)
        for i in range(0,640,20):cv2.putText(im,str(i),tuple((T(Q[i])//16+6).tolist()),0,.55,(0,255,255),2,cv2.LINE_AA);cv2.circle(im,tuple((T(Q[i])//16).tolist()),4,(0,255,255),-1)
        for p,n in((juego(utm(439390,4474440)),'PALACIO'),(juego(utm(439385,4474150)),'ALMUDENA'),(juego(utm(439363,4473555)),'S FRANCISCO')):cv2.circle(im,tuple((T(p)//16).tolist()),8,(0,0,255),-1);cv2.putText(im,n,tuple((T(p)//16+10).tolist()),0,.8,(255,255,255),2,cv2.LINE_AA);print(n,p.round())
    plano(W,*([float(a) for a in sys.argv[1:5]] or [900,-900,900,-900]),ex=ex);json.dump({'x':Q[:,0].tolist(),'z':Q[:,1].tolist(),'P':[list(map(float,p)) for p in L_],'len':L,'at':[AT],'isl':ISL},open('c_mad.json','w'))

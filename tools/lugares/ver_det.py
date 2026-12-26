from orto import *
import ner_det as nd,sys
def capa(x0,x1,z0,z1,q,f,extra=None):
    I,M=rec(x0,x1,z0,z1,q);p2=lambda a:np.round(np.column_stack([(x1-np.asarray(a)[:,0])*q,(z1-np.asarray(a)[:,1])*q])).astype(np.int32)
    for n,p in nd.ARENA.items():cv2.polylines(I,[p2(p.exterior.coords)],True,(0,220,255),2)
    for p,h in nd.ROCAS:
        cv2.polylines(I,[p2(p.exterior.coords)],True,(0,0,255),2);c=p2([(p.centroid.x,p.centroid.y)])[0];cv2.putText(I,str(h),tuple(int(v) for v in c),0,.5,(255,0,255),2)
    if extra:extra(I,p2)
    cv2.imwrite(f,rot(I,x0,x1,z0,z1,q),[1,88])
if __name__=='__main__':
    capa(-150,310,-90,310,3.4,'/tmp/o6.jpg')

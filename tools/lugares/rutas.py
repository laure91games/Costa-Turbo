from base import *
import sys
def cr(P,n=640):
    # Catmull-Rom centripeta cerrada, muestreada a pasos iguales (como el juego)
    P=np.array(P,float);O=[]
    for i in range(len(P)):
        p0,p1,p2,p3=P[i-1],P[i],P[(i+1)%len(P)],P[(i+2)%len(P)];t=[0]
        for a,b in((p0,p1),(p1,p2),(p2,p3)):t.append(t[-1]+max(np.linalg.norm(b-a),1e-6)**.5)
        u=np.linspace(t[1],t[2],60,endpoint=False)[:,None]
        A1=(t[1]-u)/(t[1]-t[0])*p0+(u-t[0])/(t[1]-t[0])*p1;A2=(t[2]-u)/(t[2]-t[1])*p1+(u-t[1])/(t[2]-t[1])*p2;A3=(t[3]-u)/(t[3]-t[2])*p2+(u-t[2])/(t[3]-t[2])*p3
        B1=(t[2]-u)/(t[2]-t[0])*A1+(u-t[0])/(t[2]-t[0])*A2;B2=(t[3]-u)/(t[3]-t[1])*A2+(u-t[1])/(t[3]-t[1])*A3;O.append((t[2]-u)/(t[2]-t[1])*B1+(u-t[1])/(t[2]-t[1])*B2)
    O=np.concatenate(O);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([O,O[:1]]),axis=0).T))];q=np.linspace(0,s[-1],n,endpoint=False);O2=np.vstack([O,O[:1]]);return np.column_stack([np.interp(q,s,O2[:,0]),np.interp(q,s,O2[:,1])]),s[-1]
R={}
UMB=[[-374,84],[-362,16],[-378,-50],[-430,-92],[-490,-148],[-545,-225],[-590,-310],[-607,-400],[-596,-490],[-556,-575],[-500,-636],[-432,-662],[-372,-640],[-333,-576],[-290,-512],[-215,-470],[-130,-438],[-46,-410],[22,-392],[70,-404],[84,-446],[56,-486],[-10,-508],[-88,-532],[-158,-568],[-212,-626],[-272,-704],[-352,-752],[-446,-762],[-536,-728],[-606,-656],[-652,-562],[-674,-460],[-666,-360],[-634,-268],[-594,-180],[-565,-90],[-550,0],[-530,78],[-484,132],[-420,136]]
R['mal']=[[-20,95],[-105,142],[-186,190],[-236,178],[-226,100],[-146,-48],[-70,-190],[-62,-292],[-105,-400],[-135,-520],[-150,-650],[-95,-765],[-10,-830],[85,-810],[170,-715],[235,-640],[190,-585],[85,-565],[5,-520],[-22,-440],[5,-365],[75,-335],[190,-365],[320,-410],[440,-450],[508,-430],[500,-375],[415,-300],[325,-215],[235,-170],[150,-215],[60,-205],[25,-110],[35,10]]
R['ner']=[[x+180,z-150] for x,z in [[330,-120],[262,-30],[195,40],[110,30],[35,70],[-30,165],[-110,235],[-180,318],[-275,335],[-365,385],[-430,500],[-540,575],[-650,640],[-745,695],[-822,738],[-868,700],[-830,625],[-705,515],[-560,400],[-420,275],[-300,195],[-190,95],[-80,10],[40,-105],[165,-135],[265,-225],[370,-300],[455,-262],[410,-190]]]
CL=[(590,690),(545,632),(470,558),(385,480),(310,424),(210,340),(110,240),(20,140),(-60,45),(-140,-60),(-207,-172),(-265,-290),(-350,-400),(-415,-505),(-462,-610)]
OF=[27,28,30,34,44,33,28,27,27,29,42,34,28,27,27]
def carriles():
    d=np.load('d_sev.npy');at=lambda p:mc(d,[[(p[1]/S+.5)*N-.5],[(p[0]/S+.5)*N-.5]],order=1)[0]
    c=np.array(CL,float);OFF=np.array(OF,float)
    for _ in range(4):
        t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.column_stack([-t[:,1],t[:,0]])
        for i in range(len(c)):
            v=[(at(c[i]+nn[i]*o),o) for o in np.arange(-24,24.1,1.5)];o=min(v)[1];lo=max(x[1] for x in v if x[0]<min(v)[0]+1.5);l2=min(x[1] for x in v if x[0]<min(v)[0]+1.5);c[i]+=nn[i]*(lo+l2)/2
    hw=np.array([-at(p) for p in c]);print('semiancho',hw.round().tolist())
    o=np.minimum(OFF,hw-23)[:,None];r=27.
    A=(c+nn*o)[1:-1];B=(c-nn*o)[1:-1][::-1]
    def giro(p,t,n):return [p+n*r*math.cos(a)+t*r*1.15*math.sin(a) for a in np.radians([12,52,90,128,168])]
    # horquilla sur: entra abierta y sale por el centro, lejos del muro
    gs=giro(c[-1]+nn[-1]*7,t[-1],nn[-1]);A[-1]+=nn[-2]*4;B[0]+=nn[-2]*11;B[1]+=nn[-3]*4
    return np.vstack([A,gs,B,giro(c[0],-t[0],-nn[0])]).round(1).tolist()
R['umb']=UMB
if 'sev' in sys.argv or len(sys.argv)<2:R['sev']=carriles()
if __name__=='__main__':
    for k,P in R.items():
        if len(sys.argv)>1 and k not in sys.argv:continue
        Q,L=cr(P);d=np.load(f'd_{k}.npy');v=mc(d,[(Q[:,1]/S+.5)*N-.5,(Q[:,0]/S+.5)*N-.5],order=1);tt=np.gradient(Q,axis=0);y=np.unwrap(np.arctan2(tt[:,0],tt[:,1]));kr=np.abs(np.gradient(y))/(L/640);print(k,'largo',round(L),'orilla más cercana',round(-v.max(),1),'en',int(v.argmax()),'radio mínimo',round(1/kr.max(),1),'en',int(kr.argmax()))
        im=cv2.imread(f'd_{k}.png');n=im.shape[0];pp=np.round((.5-Q/S)*n*16).astype(np.int32);cv2.polylines(im,[pp],True,(0,0,255),2,cv2.LINE_AA,4)
        for i in range(0,640,40):cv2.putText(im,str(i),tuple((pp[i]//16+4).tolist()),0,.5,(0,255,255),1,cv2.LINE_AA)
        cv2.imwrite(f'r_{k}.png',im)
        json.dump({'x':Q[:,0].tolist(),'z':Q[:,1].tolist(),'P':P},open(f'c_{k}.json','w'))

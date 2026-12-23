# postura de pilotaje sobre el esqueleto Bip01
import json,math,numpy as np,sys;sys.path.insert(0,'/home/claude/pc/hum')
from mh import norm,rx,ry,rz,axang,frame,rotvec,powr,ik,GR,Human
d2=math.pi/180
class RB(Human):
    def __init__(s,name):
        z=dict(np.load(name+'.npz'));J=json.load(open(name+'.json'));s.V=z['V'].astype(float);s.F=z['F'];s.FT=z['FT'].astype(float);s.mi=z['mi'];s.mats=J['mats'];s.S={k[2:]:v.astype(float) for k,v in z.items() if k.startswith('S_')}
        B={k[6:]:v for k,v in J['bones'].items()};nm=[n[6:] for n in J['names']];s.par={k:(v[2][6:] if v[2] else None) for k,v in B.items()};s.par['L Thigh']=s.par['R Thigh']='Pelvis';s.par['L Clavicle']=s.par['R Clavicle']='Spine2'
        s.head={k:np.array(v[0]) for k,v in B.items()}
        for sd in 'LR': # hueso de giro del antebrazo
            s.par[sd+' ForeT']=sd+' Forearm';s.par[sd+' Hand']=sd+' ForeT';s.head[sd+' ForeT']=(s.head[sd+' Forearm']+s.head[sd+' Hand'])/2
        s.order=[];todo=list(s.par)
        while todo:
            for n in list(todo):
                if s.par[n] is None or s.par[n] in s.order:s.order.append(n);todo.remove(n)
        s.ix={n:i for i,n in enumerate(s.order)};W=np.zeros((len(s.V),len(s.order)),np.float32)
        for i,n in enumerate(nm):
            if n in s.ix:W[:,s.ix[n]]+=z['W'][:,i]
        W/=np.maximum(W.sum(1,keepdims=True),1e-9)
        for sd in 'LR':
            a,b=s.head[sd+' Forearm'],s.head[sd+' Hand'];t=np.clip((s.V-a)@(b-a)/((b-a)@(b-a)),0,1);k=np.clip((t-.25)/.65,0,1);k=k*k*(3-2*k);i,j=s.ix[sd+' Forearm'],s.ix[sd+' ForeT'];W[:,j]=W[:,i]*k;W[:,i]*=1-k
        s.W=W
def ride(H,hip,lean,neck=-6,elb=(.60,-.05,-.62),an=(.352,.384,-.02),kn=(.55,.55,.75),grip=(60,72,48)):
    G={};hj=(H.head['L Thigh']+H.head['R Thigh'])/2;G['Pelvis']=rx(lean[0]*d2);ang=lean[0]
    for n,a in zip(('Spine','Spine1','Spine2'),lean[1:]):ang+=a;G[n]=rx(ang*d2)
    for n in('Neck','Head'):ang+=neck;G[n]=rx(max(ang,1)*d2)
    root=np.array(hip)-G['Pelvis']@(hj-H.head['Pelvis'])
    H.solve(G,root);R,X=H.at(1)
    for sd,s in(('L',1),('R',-1)):
        q=lambda n:f'{sd} {n}'
        Rc=R['Spine2'];G[q('Clavicle')]=ry(-s*12*d2)@rz(s*2*d2)@Rc;H.solve(G,root);R,X=H.at(1)
        g,ax=GR(s);sh=X[q('UpperArm')];el0,wr0=H.head[q('Forearm')],H.head[q('Hand')];l1=np.linalg.norm(el0-H.head[q('UpperArm')]);l2=np.linalg.norm(wr0-el0)
        kn0=np.mean([H.head[q(f'Finger{i}')] for i in(1,2,3,4)],0);hl=np.linalg.norm(kn0-wr0);up=np.array((0,1.,0));fwd=norm(np.array((s*.148,0,.99)));hd=norm(fwd*math.cos(.20)+up*math.sin(.20)*.6)
        wr=g+up*.034-hd*(hl-.012);pole=np.array((s*elb[0],elb[1],elb[2]));el=ik(sh,wr,l1,l2,pole)
        ua0=el0-H.head[q('UpperArm')];fa0=wr0-el0;b0=np.array((0,.25,1.));b0=b0 if np.linalg.norm(np.cross(ua0,fa0))<1e-4 else b0
        n0=norm(np.cross(ua0,b0));n1=norm(np.cross(el-sh,wr-el));fr=lambda d,n:(lambda D,m:np.stack([D,m,np.cross(D,m)],1))(norm(d),norm(n-norm(d)*(n@norm(d))))
        Ru=fr(el-sh,n1)@fr(ua0,n0).T;Rf=fr(wr-el,n1)@fr(fa0,n0).T;G[q('UpperArm')]=Ru
        h0=norm(kn0-wr0);a0=H.head[q('Finger1')]-H.head[q('Finger4')];a0=norm(a0-h0*(a0@h0));h1=norm(hd);a1=-ax;a1=norm(a1-h1*(a1@h1));Rh=np.stack([h1,a1,np.cross(h1,a1)],1)@np.stack([h0,a0,np.cross(h0,a0)],1).T
        rel=Rh@Rf.T;v=rotvec(rel);k=norm(wr-el);tw=k*(v@k);ta=np.linalg.norm(tw);tr=lambda f:axang(tw,ta*f) if ta>1e-6 else np.eye(3);G[q('Forearm')]=tr(.18)@Rf;G[q('ForeT')]=tr(.75)@Rf;G[q('Hand')]=Rh;H.tw=ta/d2
        pal=np.cross(h1,a1)*s;pal=pal if pal[1]<0 else -pal;cr=norm(np.cross(h1,pal))
        for f in(1,2,3,4):
            a=0
            for j,w in enumerate(('','1','2')):
                a+=grip[j]*(.80 if f==1 else 1);G[q(f'Finger{f}{w}')]=axang(cr,a*d2)@Rh
        th=axang(h1,-s*14*d2)@axang(cr,22*d2)@Rh;G[q('Finger0')]=th;G[q('Finger01')]=axang(cr,42*d2)@th;G[q('Finger02')]=axang(cr,70*d2)@th
        hp=X[q('Thigh')];k0,a00=H.head[q('Calf')],H.head[q('Foot')];l1=np.linalg.norm(k0-H.head[q('Thigh')]);l2=np.linalg.norm(a00-k0);at=np.array((s*an[0],an[1],an[2]));kp=ik(hp,at,l1,l2,np.array((s*kn[0],kn[1],kn[2])))
        t0=k0-H.head[q('Thigh')];s0=a00-k0;m0=np.array((1.,0,0));m1=norm(np.cross(kp-hp,at-kp));m1=m1 if m1[0]>0 else -m1;G[q('Thigh')]=fr(kp-hp,m1)@fr(t0,m0).T;G[q('Calf')]=fr(at-kp,m1)@fr(s0,m0).T;G[q('Foot')]=ry(s*10*d2)@rx(-3*d2)
    H.solve(G,root);R,X=H.at(1);print('mano a',np.linalg.norm(X['L Hand']-wr*np.array((-1,1,1))).round(4),'m del sitio');return R,X

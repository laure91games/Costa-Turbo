# Cuerpo humano (MakeHuman, CC0): morfología, esqueleto, postura de pilotaje por IK y pesos
import json,re,math,numpy as np
D='/home/claude/dl/mh/'
def load():
    V=[];T=[];F=[];FT=[];g=None
    for l in open(D+'base.obj'):
        if l[:2]=='v ':V.append([float(x) for x in l.split()[1:4]])
        elif l[:3]=='vt ':T.append([float(x) for x in l.split()[1:3]])
        elif l[:2]=='g ':g=l.split()[1]
        elif l[:2]=='f ' and g=='body':
            q=[p.split('/') for p in l.split()[1:]];F.append([int(p[0])-1 for p in q]);FT.append([int(p[1])-1 for p in q])
    return np.array(V),np.array(T),np.array(F),np.array(FT)
def target(V,n,w):
    for l in open((D+n if '/' not in n else '/home/claude/dl/mh2/makehuman/data/targets/'+n)+'.target'):
        if l[0]=='#' or not l.strip():continue
        a=l.split();V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
def norm(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def axang(ax,a):
    x,y,z=norm(np.array(ax,float));c,s=math.cos(a),math.sin(a);C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def frame(d,b): # dirección y hacia dónde dobla
    d=norm(d);n=norm(np.cross(d,b));return np.stack([d,n,np.cross(d,n)],1)
def rotvec(R):
    a=math.acos(max(-1,min(1,(np.trace(R)-1)/2)))
    if a<1e-7:return np.zeros(3)
    v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]);n=np.linalg.norm(v)
    if n<1e-6:
        w,U=np.linalg.eigh((R+np.eye(3))/2);return U[:,-1]*a
    return v/n*a
def powr(R,t):
    v=rotvec(R);a=np.linalg.norm(v);return np.eye(3) if a<1e-8 else axang(v,a*t)
class Human:
    def __init__(s,sex,height,musc,extra=()):
        V,s.T,s.F,s.FT=load();target(V,f'caucasian-{sex}-young',1.);target(V,f'universal-{sex}-young-maxmuscle-averageweight',musc);[target(V,n,w) for n,w in extra]
        b=V[np.unique(s.F)];h=b[:,1].max()-b[:,1].min();k=height/h;V=V*k;V[:,1]-=b[:,1].min()*k;s.V=V;s.sex=sex
        sk=json.load(open(D+'default.mhskel'));J={n:V[i].mean(0) for n,i in sk['joints'].items()};s.B=sk['bones'];s.J=J
        s.head={n:J[b['head']] for n,b in s.B.items()};s.tail={n:J[b['tail']] for n,b in s.B.items()};s.par={n:b['parent'] for n,b in s.B.items()}
        s.order=[];todo=list(s.B)
        while todo:
            for n in list(todo):
                if s.par[n] is None or s.par[n] in s.order:s.order.append(n);todo.remove(n)
        W=json.load(open(D+'default_weights.mhw'))['weights'];s.nb=s.order;ix={n:i for i,n in enumerate(s.order)};s.ix=ix
        M=np.zeros((len(V),len(s.order)),np.float32)
        for n,L in W.items():
            for v,w in L:M[int(v),ix[n]]+=w
        t=M.sum(1);M[t>0]/=t[t>0,None];s.W=M;s.used=np.unique(s.F)
    # giro global final por hueso; el resto hereda del padre
    def solve(s,G,root):
        s.L={};R={}
        for n in s.order:
            p=s.par[n];P=R[p] if p else np.eye(3);R[n]=G.get(n,P);s.L[n]=P.T@R[n]
        s.root=root;return R
    def at(s,t):
        R={};X={}
        for n in s.order:
            p=s.par[n];l=powr(s.L[n],t)
            if p:R[n]=R[p]@l;X[n]=X[p]+R[p]@(s.head[n]-s.head[p])
            else:R[n]=l;X[n]=s.head[n]+(s.root-s.head[n])*t
        return R,X
    def skin(s,V,W,R,X):
        out=np.zeros_like(V)
        for i,n in enumerate(s.order):
            w=W[:,i];m=w>0
            if m.any():out[m]+=w[m,None]*((V[m]-s.head[n])@R[n].T+X[n])
        return out
def ik(a,c,l1,l2,pole):
    d=c-a;D=np.linalg.norm(d);D=min(D,(l1+l2)*.997);d=norm(d);x=(D*D+l1*l1-l2*l2)/(2*D);h=math.sqrt(max(0,l1*l1-x*x));p=pole-d*(pole@d);return a+d*x+norm(p)*h
GR=lambda s:(np.array((s*.330,1.045,.4075)),norm(np.array((s*.99,0,-.148))))
def ride(H,hip=(0,.905,-.205),lean=(12,14,12,8,3,1),neck=-13,elb=(.62,.10,-.62),an=(.352,.392,-.02),kn=(.55,.55,.75)):
    G={};hj=(H.head['upperleg01.L']+H.head['upperleg01.R'])/2;d2=math.pi/180
    R0=rx(lean[0]*d2);G['root']=R0;ang=lean[0]
    for n,a in zip(('spine05','spine04','spine03','spine02','spine01'),lean[1:]):ang+=a;G[n]=rx(ang*d2)
    for i,n in enumerate(('neck01','neck02','neck03','head')):ang+=neck;G[n]=rx(max(ang,5)*d2)
    root=np.array(hip)-R0@(hj-H.head['root'])
    H.solve(G,root);R,X=H.at(1)
    for sd,s in(('.L',1),('.R',-1)):
        # hombros algo adelantados y elevados
        Rc=R['spine01'];G['clavicle'+sd]=ry(-s*13*d2)@rz(s*4*d2)@Rc;G['shoulder01'+sd]=ry(-s*20*d2)@rz(s*4*d2)@Rc
        H.solve(G,root);R,X=H.at(1)
        g,ax=GR(s);sh=X['upperarm01'+sd];el0,wr0=H.head['lowerarm01'+sd],H.head['wrist'+sd];l1=np.linalg.norm(el0-H.head['upperarm01'+sd]);l2=np.linalg.norm(wr0-el0)
        kn0=np.mean([H.head[f'finger{i}-1'+sd] for i in(2,3,4,5)],0);hl=np.linalg.norm(kn0-wr0)
        up=np.array((0,1.,0));fwd=norm(np.cross(ax*s,up)*-1) if False else norm(np.array((s*.148,0,.99)));hd=norm(fwd*math.cos(.20)-up*math.sin(.20)*-1*.6)
        wr=g+up*.030-hd*(hl-.012)+up*.004
        pole=np.array((s*elb[0],elb[1],elb[2]));el=ik(sh,wr,l1,l2,pole)
        ua0=el0-H.head['upperarm01'+sd];fa0=wr0-el0;b0=np.array((0,.25,1.))
        Ru=frame(el-sh,wr-el)@frame(ua0,b0).T;Rf=frame(wr-el,-(sh-el))@frame(fa0,b0).T if False else frame(wr-el,(wr-el)-(el-sh)*((wr-el)@(el-sh))/((el-sh)@(el-sh)))@frame(fa0,b0).T
        n0=norm(np.cross(ua0,b0));n1=norm(np.cross(el-sh,wr-el));Rf=np.stack([norm(wr-el),n1,np.cross(norm(wr-el),n1)],1)@np.stack([norm(fa0),norm(n0-norm(fa0)*(n0@norm(fa0))),np.cross(norm(fa0),norm(n0-norm(fa0)*(n0@norm(fa0))))],1).T
        for q in('upperarm01','upperarm02'):G[q+sd]=Ru
        # mano: palma abajo, nudillos a lo largo del puño
        h0=norm(kn0-wr0);a0=norm(H.head['finger2-1'+sd]-H.head['finger5-1'+sd]);a0=norm(a0-h0*(a0@h0));h1=norm(hd);a1=-ax;a1=norm(a1-h1*(a1@h1))
        Rh=np.stack([h1,a1,np.cross(h1,a1)],1)@np.stack([h0,a0,np.cross(h0,a0)],1).T
        rel=Rh@Rf.T;v=rotvec(rel);tw=norm(wr-el)*(v@norm(wr-el));ta=np.linalg.norm(tw)
        G['lowerarm01'+sd]=(axang(tw,ta*.25) if ta>1e-6 else np.eye(3))@Rf;G['lowerarm02'+sd]=(axang(tw,ta*.7) if ta>1e-6 else np.eye(3))@Rf;G['wrist'+sd]=Rh
        # dedos cerrados alrededor del puño
        pal=np.cross(h1,a1)*s;pal=pal if pal[1]<0 else -pal
        cr=norm(np.cross(h1,pal))
        for f in(2,3,4,5):
            a=0
            for j,q in enumerate((58,74,50) if f>2 else (44,58,40)):
                a+=q;G[f'finger{f}-{j+1}'+sd]=axang(cr,a*d2)@Rh
        th=axang(h1,-s*18*d2)@axang(cr,28*d2)@Rh;G['finger1-1'+sd]=th;G['finger1-2'+sd]=axang(cr,55*d2)@th;G['finger1-3'+sd]=axang(cr,88*d2)@th
        # pierna
        hp=X['upperleg01'+sd];k0,a00=H.head['lowerleg01'+sd],H.head['foot'+sd];l1=np.linalg.norm(k0-H.head['upperleg01'+sd]);l2=np.linalg.norm(a00-k0);at=np.array((s*an[0],an[1],an[2]));k=ik(hp,at,l1,l2,np.array((s*kn[0],kn[1],kn[2])))
        t0=k0-H.head['upperleg01'+sd];s0=a00-k0;n0=np.array((1.,0,0));n0=norm(n0-norm(t0)*(n0@norm(t0)));n1=norm(np.cross(k-hp,at-k));n1=n1 if n1[0]>0 else -n1
        fr=lambda d,n:np.stack([norm(d),norm(n-norm(d)*(n@norm(d))),np.cross(norm(d),norm(n-norm(d)*(n@norm(d))))],1)
        for q in('upperleg01','upperleg02'):G[q+sd]=fr(k-hp,n1)@fr(t0,n0).T
        for q in('lowerleg01','lowerleg02'):G[q+sd]=fr(at-k,n1)@fr(s0,n0).T
        G['foot'+sd]=ry(s*10*d2)@rx(-3*d2)
    H.solve(G,root);return H.at(1)

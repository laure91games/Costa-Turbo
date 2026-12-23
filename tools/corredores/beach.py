# Corredores de playa: cuerpo entero con piel, bañador, camisa y bikini
from kit import *
import ctypes,cv2
EX={'male':[('macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions',.75),('chin/chin-width-incr',.25),('chin/chin-prominent-incr',.25),('head/head-square',.25),('cheek/l-cheek-bones-incr',.25),('cheek/r-cheek-bones-incr',.25),('nose/nose-base-up',.1),('expression/units/caucasian/mouth-corner-puller',.35),('eyebrows/eyebrows-trans-down',.2)],
 'female':[('macrodetails/proportions/female-young-maxmuscle-averageweight-idealproportions',.75),('breast/female-young-averagemuscle-averageweight-maxcup-maxfirmness',.72),('breast/breast-point-decr',.35),('bodyshapes/bodyshapes-elvs-fem-neat-hourglass',.45),('measure/measure-waist-circ-decr',.22),('measure/measure-hips-circ-incr',.16),('measure/measure-shoulder-dist-decr',.25),('measure/measure-upperarm-circ-decr',.25),('measure/measure-neck-circ-decr',.30),
  ('head/head-oval',.35),('head/head-scale-horiz-decr',.12),('cheek/l-cheek-bones-incr',.50),('cheek/r-cheek-bones-incr',.50),('cheek/l-cheek-volume-decr',.20),('cheek/r-cheek-volume-decr',.20),('chin/chin-triangle',.35),('chin/chin-width-decr',.35),
  ('nose/nose-volume-decr',.40),('nose/nose-scale-horiz-decr',.35),('nose/nose-nostrils-width-decr',.35),('nose/nose-hump-decr',.35),('nose/nose-point-up',.20),
  ('mouth/mouth-lowerlip-volume-incr',.70),('mouth/mouth-upperlip-volume-incr',.85),('mouth/mouth-cupidsbow-incr',.35),('mouth/mouth-scale-horiz-incr',.12),('mouth/mouth-angles-up',.30),('expression/units/caucasian/mouth-corner-puller',.32),
  ('eyes/l-eye-scale-incr',.25),('eyes/r-eye-scale-incr',.25),('eyebrows/eyebrows-angle-up',.30),('neck/neck-scale-vert-incr',.05),('neck/neck-scale-horiz-decr',.15)]}
def human2(sex):
    c=CFG[sex];H=Human(sex,c['h'],c['m'],EX[sex]);return H,dict(hip=c['hip'] if sex=='male' else (0,.893,-.205),lean=(1,7,8,7,4,2) if sex=='male' else (7,6,5,2,-1,-2),neck=-7 if sex=='male' else -4,elb=(.60,-.05,-.62),an=(.352,.384,-.02))
def masks(H):
    arm=grp(H,'upperarm','lowerarm');hand=grp(H,'wrist','finger','metacarpal');leg=grp(H,'upperleg','lowerleg');foot=grp(H,'foot','toe');hd=grp(H,'head','neck','jaw','tongue','eye','oris','levator','orbicularis','risorius','temporalis','special');return arm,hand,leg,foot,hd,1-arm-hand-leg-foot-hd
def main_(H,sel):
    import scipy.sparse.csgraph as cg
    f=np.nonzero(sel)[0];nv=len(H.V);e=np.concatenate([np.stack([H.F[f][:,i],np.arange(len(f))+nv],1) for i in range(4)]);A=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(nv+len(f),)*2);lab=cg.connected_components(A,False)[1][nv:];sel=sel.copy();sel[f[lab!=np.bincount(lab).argmax()]]=False;return sel
def along(H,Q,a,b):A=H.head[a+'.L'];B=H.head[b+'.L'];l=np.linalg.norm(B-A);return (np.stack([np.abs(Q[:,0]),Q[:,1],Q[:,2]],1)-A)@((B-A)/l),l
def gsim(H,fr,sex,name,sel,offs,lo,lx,axis):
    W=H.W;nv=len(H.V);Fg,Tg,T=H.F[sel],H.FT[sel],H.T;S=sp.identity(nv,format='csr');n=nv;LV=[]
    for l in range(2):
        s,Fg,Tg,T=subdiv(Fg,Tg,T,n);S=s@S;n=S.shape[0];u,F=compact(Fg);Su=S[u];V0=Su@H.V;Wg=np.asarray(Su@W);Wg/=np.maximum(Wg.sum(1,keepdims=True),1e-9);LV.append((s,u,F,Tg,T,V0,Wg,Su))
    X=None
    for l,(s,u,F,Tg_,T_,V0,Wg,Su) in enumerate(LV):
        N0=normals(V0,F);N0=norm(smooth(N0,F,6,.5)+1e-9);of,pin,dmn,dmx=offs(V0);R0=smooth(V0+N0*of[:,None],F,10 if l==0 else 24,.5,np.clip(pin,0,1))
        d_=np.sum((R0-V0)*N0,1);R0=R0+N0*np.maximum(of*.8-d_,0)[:,None]
        E1=np.unique(np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1),axis=0);E2=np.concatenate([F[:,[0,2]],F[:,[1,3]]])
        A=sp.csr_matrix((np.ones(2*len(E1)),(np.r_[E1[:,0],E1[:,1]],np.r_[E1[:,1],E1[:,0]])),(len(V0),len(V0)));op=[];vf=[[] for _ in range(len(V0))]
        for q in F:
            for k in range(4):vf[q[k]].append((q[(k+1)%4],q[(k-1)%4]))
        for v,L in enumerate(vf):
            if len(L)!=4:continue
            nb_=A.indices[A.indptr[v]:A.indptr[v+1]];adj={a:set() for a in nb_}
            for a,b in L:adj[a].add(b);adj[b].add(a)
            done=set()
            for a in nb_:
                o=[b for b in nb_ if b!=a and b not in adj[a]]
                if len(o)==1:done.add((min(a,o[0]),max(a,o[0])))
            op+=list(done)
        E3=np.array(op);ln=lambda e:np.linalg.norm(R0[e[:,0]]-R0[e[:,1]],axis=1);ax=axis(V0,Su)
        al=np.abs(np.sum(norm(R0[E1[:,0]]-R0[E1[:,1]]+1e-12)*(ax[E1[:,0]]+ax[E1[:,1]])/2,1))
        E=np.concatenate([E1,E2,E3]).astype(np.int32);L=np.concatenate([ln(E1)*(lo+(lx-lo)*al),ln(E2)*(lo+(lx-lo)*.4),ln(E3)*(lo+(lx-lo)*.3)]).astype(np.float32);K=np.concatenate([np.full(len(E1),.95),np.full(len(E2),.32),np.full(len(E3),(.020 if l else .034))]).astype(np.float32)
        pm=np.random.default_rng(1).permutation(len(E));E,L,K=E[pm].copy(),L[pm].copy(),K[pm].copy()
        BX=np.stack([H.skin(V0,Wg,*f) for f in fr]+[H.skin(V0,Wg,*fr[-1])]*(30 if l==0 else 16)).astype(np.float32)
        if l:BX=BX[-17:]
        BN=np.stack([normals(b,F) for b in BX]).astype(np.float32);x=(R0 if l==0 else up@X).astype(np.float32).copy()
        if l:x=smooth(x,F,1,.3).astype(np.float32)
        C=ctypes.CDLL('./xpbd.so');P=lambda a:a.ctypes.data_as(ctypes.c_void_p);f_=ctypes.c_float;no=A.indptr.astype(np.int32);nbs=A.indices.astype(np.int32);pin=pin.astype(np.float32).copy();dmx=dmx.astype(np.float32).copy();dmn=dmn.astype(np.float32).copy()
        C.sim(len(V0),len(BX),P(BX),P(BN),P(x),len(E),P(E),P(L),P(K),P(no),P(nbs),P(pin),P(dmx),P(dmn),6 if l==0 else 8,18 if l==0 else 26,f_(1/240),f_(7.),f_(16.),f_(.985 if l==0 else .95),f_(.35))
        X=x.astype(float);print(sex,name,'nivel',l+1,len(X),'NaN' if np.isnan(X).any() else '',flush=True)
        if l==0:u2=LV[1][1];up=LV[1][0][u2][:,u]
    s,u,F,Tg_,T_,V0,Wg,Su=LV[1]
    np.savez(f'b_{sex}_{name}.npz',V=X,F=F,FT=Tg_,T=T_,W=Wg.astype(np.float32),V0=V0,B=BX[-1],n1=len(LV[0][1]),n0=int((LV[0][1]<nv).sum()),F1=LV[0][2],FT1=LV[0][3],T1=LV[0][4],F0=np.searchsorted(LV[0][1][LV[0][1]<nv],H.F[sel]),FT0=H.FT[sel],T0=H.T)
def garments(sex):
    H,P=human2(sex);ride(H,**P);NF=36;fr=[H.at(ease(i/NF)) for i in range(NF+1)];arm,hand,leg,foot,hd,tor=masks(H);Fc=H.V[H.F].mean(1);fm=lambda a:a[H.F].mean(1);hj=H.head;wj=hj['spine04'][1];kn=hj['lowerleg01.L'][1];hp=hj['upperleg01.L'][1];nk=hj['neck01'];m=sex=='male'
    top=wj-.002 if m else wj+.006;bot=kn+(.085 if m else .225);print(sex,'cintura',wj,'cadera',hp,'rodilla',kn,'bajo',bot)
    sel=main_(H,(Fc[:,1]<top)&(Fc[:,1]>bot)&(fm(arm)+fm(hand)<.2))
    def offs(V):
        y=V[:,1];t=np.clip((top-y)/(top-bot),0,1);wb=np.clip((y-(top-.030))/.012,0,1)
        if m:of=.0055+.0085*sst(.06,.75,t);dmx=.010+.028*sst(.10,.9,t);dmn=np.full(len(V),.0034)
        else:of=.0045+.0060*sst(.35,.95,t);dmx=.009+.020*sst(.30,.95,t);dmn=np.full(len(V),.0036)
        return of,wb,dmn,dmx
    def axl(V,Su):
        a=np.zeros_like(V)
        for sd,s in(('.L',1),('.R',-1)):a+=(np.asarray(Su@grp(H,'upperleg'))*(V[:,0]*s>0))[:,None]*norm(hj['lowerleg01'+sd]-hj['upperleg01'+sd])
        return a
    gsim(H,fr,sex,'shorts',sel,offs,1.055 if m else 1.02,1.02,axl)
    if m:
        t,l=along(H,Fc,'upperarm01','lowerarm01');dn=np.linalg.norm((Fc-(nk+np.array((0,.012,.0))))*np.array((1,1.15,1)),axis=1);hem=hp-.005
        sel=main_(H,(fm(hand)<.5)&((fm(hd)<.62)|(Fc[:,1]<nk[1]+.02))&(dn>.060)&(((fm(tor)+fm(arm))>.30)|(Fc[:,1]>hem))&(Fc[:,1]>hem)&~((fm(arm)>.3)&(t>l*.80)))
        def offs(V):
            y=V[:,1];t,l=along(H,V,'upperarm01','lowerarm01');a=np.clip((np.abs(V[:,0])-hj['upperarm01.L'][0]+.02)/.05,0,1);d=np.linalg.norm(V-nk,axis=1);lowr=sst(wj+.10,wj-.05,y)
            of=.0085+.010*sst(.08,.28,d)+.010*lowr+.006*a*sst(.3,1,t/l);pin=np.clip((.105-d)/.02,0,1)*.9;dmn=.0045+.0125*sst(wj+.01,wj-.06,y);dmx=.022+.055*sst(.12,.42,d)+.020*a;return of,pin,dmn,dmx
        def axa(V,Su):
            a=np.zeros_like(V)
            for sd,s in(('.L',1),('.R',-1)):a+=(np.asarray(Su@grp(H,'upperarm'))*(V[:,0]*s>0))[:,None]*norm(hj['lowerarm01'+sd]-hj['upperarm01'+sd])
            return a
        gsim(H,fr,sex,'shirt',sel,offs,1.045,1.06,axa)
if __name__=='__main__':
    for s in sys.argv[1:] or('male','female'):garments(s)

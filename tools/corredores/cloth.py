# Ropa: subdivisión del cuerpo, prendas con holgura y simulación de tela desde de pie hasta pilotar
import sys,struct;sys.path.insert(0,'.')
from mh import *
import scipy.sparse as sp
CFG={'male':dict(h=1.80,m=.55,hip=(0,.905,-.235)),'female':dict(h=1.73,m=.34,hip=(0,.893,-.225))}
def human(sex):
    c=CFG[sex];H=Human(sex,c['h'],c['m']);return H,dict(hip=c['hip'],lean=(1,7,8,7,4,2),neck=-7,elb=(.60,-.05,-.62))
def grp(H,*keys):return H.W[:,[i for n,i in H.ix.items() if any(n.startswith(k) for k in keys)]].sum(1)
# subdivisión Catmull-Clark con matriz de pesos (sirve para posición y pesos de huesos)
def subdiv(F,FT,T,n):
    nf=len(F);E=np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1);ue,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();ne=len(ue);ec=np.bincount(inv,minlength=ne)
    fi=np.repeat(np.arange(nf),4);Fm=sp.csr_matrix((np.full(4*nf,.25),(fi,F.ravel())),(nf,n))
    ef=sp.csr_matrix((1/ec[inv],(inv,fi)),(ne,nf))@Fm;em=sp.csr_matrix((np.full(2*ne,.5),(np.repeat(np.arange(ne),2),ue.ravel())),(ne,n));bd=ec<2
    D=sp.diags;Ep=D((~bd)*.5)@(em+ef)+D(bd*1.)@em
    val=np.bincount(ue.ravel(),minlength=n);bv=np.zeros(n,bool);bv[ue[bd].ravel()]=1;fv=np.bincount(F.ravel(),minlength=n);iv=(~bv)&(fv>0)
    vf=sp.csr_matrix((1/fv[F.ravel()],(F.ravel(),fi)),(n,nf))@Fm;ve=sp.csr_matrix((1/val[ue.ravel()],(ue.ravel(),np.repeat(np.arange(ne),2))),(n,ne))@em
    k=np.maximum(val,1).astype(float);Vp=D(iv/k)@vf+D(iv*2/k)@ve+D(iv*(k-3)/k)
    be=ue[bd];bn=sp.csr_matrix((np.full(2*len(be),.125),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(n,n));Vp=Vp+D(bv*.75)+D(bv*1.)@bn+D((fv==0)*1.)
    S=sp.vstack([Vp,Ep,Fm]).tocsr();e=inv.reshape(nf,4);c=n+ne+np.arange(nf)
    G=np.stack([np.stack([F[:,i],n+e[:,i],c,n+e[:,(i+3)%4]],1) for i in range(4)],1).reshape(-1,4)
    t=T[FT];m=(t+np.roll(t,-1,1))/2;ct=t.mean(1);Q=np.stack([np.stack([t[:,i],m[:,i],ct,m[:,(i+3)%4]],1) for i in range(4)],1).reshape(-1,2)
    uq,iq=np.unique(np.round(Q*65536).astype(np.int64),axis=0,return_inverse=True);return S,G,iq.reshape(-1,4),uq/65536.
def normals(V,F):
    a=V[F];n=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]);N=np.zeros_like(V)
    for i in range(4):np.add.at(N,F[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def compact(F):u,i=np.unique(F,return_inverse=True);return u,i.reshape(F.shape)
def smooth(V,F,it,lam=.5,fix=None):
    E=np.unique(np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1),axis=0);n=len(V);A=sp.csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n));A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    k=np.full((n,1),lam) if fix is None else lam*(1-fix[:,None])
    for _ in range(it):V=V+k*(A@V-V)
    return V
def mdd(fn,X):
    with open(fn,'wb') as f:f.write(struct.pack('>2i',len(X),X[0].shape[0]));f.write(np.arange(len(X),dtype='>f4').tobytes());[f.write(np.stack([x[:,0],-x[:,2],x[:,1]],1).astype('>f4').tobytes()) for x in X]
def ease(t):return t*t*(3-2*t)
def simulate(sex,quick=False):
    H,P=human(sex);ride(H,**P);NF=36;ST=22;fr=[H.at(ease(i/NF)) for i in range(NF+1)]
    W=H.W;arm=grp(H,'upperarm','lowerarm');hand=grp(H,'wrist','finger','metacarpal');leg=grp(H,'upperleg','lowerleg');foot=grp(H,'foot','toe');hd=grp(H,'head','neck','jaw','tongue','eye','oris','levator','orbicularis','risorius','temporalis','special');low=grp(H,'pelvis','root','spine05');tor=1-arm-hand-leg-foot-hd
    y=H.V[:,1];wx=H.head['wrist.L'];an=H.head['foot.L'][1];wj=H.head['spine04'][1];nk=H.head['neck01']
    Fc=H.V[H.F].mean(1);fm=lambda a:a[H.F].mean(1)
    dn=np.linalg.norm((Fc-(nk+np.array((0,.012,.0))))*np.array((1,1.15,1)),axis=1)
    ja=(fm(hand)<.5)&(fm(hd)<.62)&(dn>.052)&(((fm(tor)+fm(arm))>.45)&(Fc[:,1]>wj-.03))&(fm(leg)<.5)
    pa=(Fc[:,1]<wj+.045)&(Fc[:,1]>an+.055)&(fm(arm)+fm(hand)<.2)&(fm(foot)<.5)
    def main(sel):
        import scipy.sparse.csgraph as cg
        f=np.nonzero(sel)[0];nv=len(H.V);e=np.concatenate([np.stack([H.F[f][:,i],np.arange(len(f))+nv],1) for i in range(4)]);A=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(nv+len(f),)*2);lab=cg.connected_components(A,False)[1][nv:];sel=sel.copy();sel[f[lab!=np.bincount(lab).argmax()]]=False;return sel
    ja,pa=main(ja),main(pa);out={}
    for name,sel,off,lo,lx in((('pants',pa,.0065,1.035,.085),('jersey',ja,.0090,1.055,.115)) if sex=='male' else (('pants',pa,.0035,1.010,.050),('jersey',ja,.0050,1.022,.085))):
        Fg,Tg,T=H.F[sel],H.FT[sel],H.T;S=sp.identity(len(H.V),format='csr');n=len(H.V);LV=[]
        for l in range(2):
            s,Fg,Tg,T=subdiv(Fg,Tg,T,n);S=s@S;n=S.shape[0];u,F=compact(Fg);Su=S[u];V0=Su@H.V;Wg=np.asarray(Su@W);Wg/=np.maximum(Wg.sum(1,keepdims=True),1e-9);LV.append((s,u,F,Tg,T,V0,Wg,Su))
        X=None
        for l,(s,u,F,Tg_,T_,V0,Wg,Su) in enumerate(LV):
            N0=normals(V0,F);dw=np.minimum(np.linalg.norm(V0-H.head['wrist.L'],axis=1),np.linalg.norm(V0-H.head['wrist.R'],axis=1));yy=V0[:,1];pin=np.zeros(len(V0));d=np.linalg.norm(V0-nk,axis=1)
            if name=='jersey':pin=np.maximum(np.clip((.050-dw)/.02,0,1),np.clip((.088-d)/.03,0,1));of=off*np.clip(dw/.10,.35,1)*np.clip((d-.07)/.08,.4,1)
            else:pin=np.maximum(np.clip((an+.080-yy)/.02,0,1),np.clip((yy-(wj+.015))/.02,0,1));of=off*np.clip((yy-an-.05)/.12,.4,1)
            R0=V0+N0*of[:,None];E1=np.unique(np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1),axis=0);E2=np.concatenate([F[:,[0,2]],F[:,[1,3]]])
            # flexión: vecinos opuestos a través de cada vértice de valencia 4
            nx={};A=sp.csr_matrix((np.ones(2*len(E1)),(np.r_[E1[:,0],E1[:,1]],np.r_[E1[:,1],E1[:,0]])),(len(V0),len(V0)));op=[];vf=[[] for _ in range(len(V0))]
            for q in F:
                for k in range(4):vf[q[k]].append((q[(k+1)%4],q[(k-1)%4]))
            for v,L in enumerate(vf):
                if len(L)!=4:continue
                nb=A.indices[A.indptr[v]:A.indptr[v+1]];adj={a:set() for a in nb}
                for a,b in L:adj[a].add(b);adj[b].add(a)
                done=set()
                for a in nb:
                    o=[b for b in nb if b!=a and b not in adj[a]]
                    if len(o)==1 and (min(a,o[0]),max(a,o[0])) not in done:done.add((min(a,o[0]),max(a,o[0])))
                op+=list(done)
            E3=np.array(op);ln=lambda e:np.linalg.norm(R0[e[:,0]]-R0[e[:,1]],axis=1)
            # más holgura a lo largo del miembro que alrededor: ahí nacen los pliegues
            ax=np.zeros_like(V0)
            for sd in('.L','.R'):
                for a,b in((('upperarm01','lowerarm01'),('lowerarm01','wrist')) if name=='jersey' else (('upperleg01','lowerleg01'),('lowerleg01','foot'))):
                    w=np.asarray(Su@grp(H,a[:8]))*(V0[:,0]*(1 if sd=='.L' else -1)>0);ax+=w[:,None]*norm(H.head[b+sd]-H.head[a+sd]) if isinstance(a,str) else 0
            al=np.abs(np.sum(norm(R0[E1[:,0]]-R0[E1[:,1]]+1e-12)*(ax[E1[:,0]]+ax[E1[:,1]])/2,1))
            E=np.concatenate([E1,E2,E3]).astype(np.int32);L=np.concatenate([ln(E1)*(lo+lx*al),ln(E2)*(lo+lx*.4),ln(E3)*(lo+lx*.3)]).astype(np.float32);K=np.concatenate([np.full(len(E1),.95),np.full(len(E2),.32),np.full(len(E3),(.030 if l else .050))]).astype(np.float32)
            pm=np.random.default_rng(1).permutation(len(E));E,L,K=E[pm].copy(),L[pm].copy(),K[pm].copy()
            BX=np.stack([H.skin(V0,Wg,*f) for f in fr]+[H.skin(V0,Wg,*fr[-1])]*(26 if l==0 else 14)).astype(np.float32)
            if l:BX=BX[-15:]
            BN=np.stack([normals(b,F) for b in BX]).astype(np.float32);x=(R0 if l==0 else up@X).astype(np.float32).copy()
            if l:x=smooth(x,F,1,.3).astype(np.float32)
            dmx=(of*2+(.026 if name=='jersey' else .020)*np.clip((1-pin),0,1)).astype(np.float32);dmn=np.full(len(V0),.0026,np.float32)
            import ctypes;C=ctypes.CDLL('./xpbd.so');P=lambda a:a.ctypes.data_as(ctypes.c_void_p);f_=ctypes.c_float;no=A.indptr.astype(np.int32);nbs=A.indices.astype(np.int32);pin=pin.astype(np.float32)
            C.sim(len(V0),len(BX),P(BX),P(BN),P(x),len(E),P(E),P(L),P(K),P(no),P(nbs),P(pin),P(dmx),P(dmn),6 if l==0 else 8,18 if l==0 else 26,f_(1/240),f_(6.),f_(5.),f_(.985 if l==0 else .95),f_(.35))
            X=x.astype(float);print(sex,name,'nivel',l+1,len(X),'NaN' if np.isnan(X).any() else '',flush=True)
            if l==0: # interpolador del nivel 1 al 2, restringido a la prenda
                u2=LV[1][1];up=LV[1][0][u2][:,u]
        s,u,F,Tg_,T_,V0,Wg,Su=LV[1];out[name]=X
        np.savez(f'{sex}_{name}.npz',V=X,F=F,FT=Tg_,T=T_,W=Wg.astype(np.float32),V0=V0,B=BX[-1],n1=len(LV[0][1]),n0=int((LV[0][1]<len(H.V)).sum()),F1=LV[0][2],FT1=LV[0][3],T1=LV[0][4],F0=np.searchsorted(LV[0][1][LV[0][1]<len(H.V)],H.F[sel]),FT0=H.FT[sel],T0=H.T)
    return H,fr[-1],out
if __name__=='__main__':
    sex=sys.argv[1];H,(Rr,Xr),R=simulate(sex)
    import t1
    t1.scene()
    import bpy
    for n in('body','vest','face','helmet','peak','gog','lens'):bpy.data.objects.remove(bpy.data.objects[n])
    t1.add('hum',H.skin(H.V,H.W,Rr,Xr),H.F)
    for n,c in(('pants',(.05,.05,.06)),('jersey',(.65,.12,.04))):z=np.load(f'{sex}_{n}.npz');t1.add('g'+n,z['V'],z['F'],c)
    S='/home/claude/pc/shots/'
    t1.shot(S+'hA.png',(2.0,1.5,1.7),(0,1.05,.0));t1.shot(S+'hB.png',(-1.2,1.6,-2.0),(0,1.0,0));t1.shot(S+'hC.png',(1.9,1.25,-.1),(.1,1.05,.02),lens=60)

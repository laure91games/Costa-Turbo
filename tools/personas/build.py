# monta las personas nuevas: cuerpo posado, gestos, ropa trasladada y texturas
import sys,json;sys.path.insert(0,'/home/claude/pc/hum')
from pose import *
from scipy.spatial import cKDTree
import scipy.sparse as sp
RBN=['hip','waist','chest','head']+[b+s for s in('L','R') for b in('ua','la','ha','ul','ll','ft')]
CF=dict(f=dict(n='Sports_Female_01',p='f021',hip=(0,.895,-.165),lean=(9,12,8,3),neck=-15,h=1.0),m=dict(n='Sports_Male_01',p='m021',hip=(0,.905,-.225),lean=(4,13,11,6),neck=-15,h=1.0))
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def bonemap(H):
    M=np.zeros((len(H.order),16),np.float32)
    def put(n,b,w=1):M[H.ix[n],RBN.index(b)]+=w
    for n in H.order:
        s=n[0] if n[1:2]==' ' else '';k=n[2:] if s else n
        if k=='Pelvis':put(n,'hip')
        elif k=='Spine':put(n,'hip',.45);put(n,'waist',.55)
        elif k=='Spine1':put(n,'waist',.35);put(n,'chest',.65)
        elif k in('Spine2','Clavicle'):put(n,'chest')
        elif k=='Neck':put(n,'chest',.5);put(n,'head',.5)
        elif k=='UpperArm':put(n,'ua'+s)
        elif k in('Forearm','ForeT'):put(n,'la'+s)
        elif k=='Hand' or k[:6]=='Finger':put(n,'ha'+s)
        elif k=='Thigh':put(n,'ul'+s)
        elif k=='Calf':put(n,'ll'+s)
        elif k in('Foot','Toe0'):put(n,'ft'+s)
        else:put(n,'head')
    return M
def vn(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for i in range(3):np.add.at(N,F[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def weld(V,e=1e-5):
    k=np.round(V/e).astype(np.int64);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);return i,inv.ravel()
def tess(V,F,N,attrs,a=.72): # teselado de Phong: suaviza la silueta sin perder la forma
    E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);u,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();n=len(V);p,q=u[:,0],u[:,1];m=(V[p]+V[q])/2;pr=lambda i:m-N[i]*np.sum((m-V[i])*N[i],1,keepdims=True)
    M=m*(1-a)+a*(pr(p)+pr(q))/2;V2=np.concatenate([V,M]);N2=np.concatenate([N,norm(N[p]+N[q]+1e-12)]);k=len(F);ab,bc,ca=inv[:k]+n,inv[k:2*k]+n,inv[2*k:]+n;F2=np.concatenate([np.stack([F[:,0],ab,ca],1),np.stack([ab,F[:,1],bc],1),np.stack([ca,bc,F[:,2]],1),np.stack([ab,bc,ca],1)])
    return V2,F2,N2,[np.concatenate([x,(x[p]+x[q])/2]) for x in attrs]
def build(sx):
    c=CF[sx];H=RB(c['n']);V=H.V.copy();F=H.F;hd=H.mi==[i for i,m in enumerate(H.mats) if 'head' in m][0];S=H.S
    # expresión de base: relajada, con media sonrisa
    g=lambda k:S.get(k,np.zeros_like(V));base=.22*g('AU_12_LipCornerPuller')+.10*(g('AK_44_MouthSmileLeft')+g('AK_45_MouthSmileRight'))+.10*g('AK_03_BrowInnerUp')+.10*(g('AK_04_BrowOuterUpLeft')+g('AK_05_BrowOuterUpRight'))+.10*g('AK_36_MouthPressLeft')+.10*g('AK_37_MouthPressRight');V=V+base
    MO=[g('AU_45_Blink'),.45*g('AU_12_LipCornerPuller')+.30*(g('AK_44_MouthSmileLeft')+g('AK_45_MouthSmileRight'))+.45*g('AU_06_CheekRaiser')+.10*g('AK_03_BrowInnerUp')+.12*(g('AK_04_BrowOuterUpLeft')+g('AK_05_BrowOuterUpRight')),g('AU_61_EyesTurnLeft'),g('AU_62_EyesTurnRight'),g('AU_63_EyesUp'),g('AU_64_EyesDown')]
    # moño fuera: islas de UV del moño
    FT=H.FT;keep=np.ones(len(F),bool)
    i0,inv=weld(V)
    if sx=='f':
        import scipy.sparse.csgraph as cg
        uvk=np.round(FT.reshape(-1,2)*8192).astype(int);key=np.concatenate([F.reshape(-1,1),uvk],1);_,vi=np.unique(key,axis=0,return_inverse=True);vi=vi.ravel().reshape(-1,3);n=vi.max()+1;e=np.concatenate([vi[:,[0,1]],vi[:,[1,2]]]);lab=cg.connected_components(sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1][vi[:,0]]
        for l in np.unique(lab[hd]):
            k=(lab==l)&hd;cu=FT[k].reshape(-1,2).mean(0);z=V[F[k]].reshape(-1,3);
            if k.sum()>15:print('isla',l,k.sum(),'uv',cu.round(2),'caja',z.min(0).round(3),z.max(0).round(3))
            if cu[0]>.55 and cu[1]<.34:keep&=~k
        # algo más de pecho, forma natural
        tp=V[(np.abs(V[:,0])<.16)&(V[:,1]>1.18)&(V[:,1]<1.40)];b=tp[tp[:,2].argmax()];cx=abs(b[0]);cen=np.array((cx,b[1]-.004,b[2]-.055));print('pecho',b.round(3))
        for s in(1,-1):
            C=cen*np.array((s,1,1));d=V-C;q=np.sum((d/np.array((.075,.078,.085)))**2,1);w=np.exp(-q*.9)*(V[:,2]>cen[2]-.05);V=V+(d*np.array((.13,.10,.30))+np.array((0,-.004,.004)))*w[:,None]
    F,FT,hd=F[keep],FT[keep],hd[keep]
    ride(H,c['hip'],c['lean'],c['neck']);R,X=H.at(1);W=H.W;P=H.skin(V,W,R,X);mop=[H.skin(V+d,W,R,X)-P for d in MO];BM=bonemap(H);w16=np.asarray(W@BM);w16/=w16.sum(1,keepdims=True)
    # normales sobre malla soldada
    i0,inv=weld(H.V);Fw=inv[F];Pw=np.zeros((len(i0),3));Pw=P[i0];Nw=vn(Pw,Fw);N=Nw[inv]
    out={};lv={}
    A0=[W@BM/np.maximum((W@BM).sum(1,keepdims=True),1e-9),V]+mop
    # vértices por esquina con UV de atlas (cabeza a la izquierda, cuerpo a la derecha)
    U=FT.copy();U[...,1]=1-U[...,1];U[...,0]=np.clip(U[...,0],0,1)*.5+np.where(hd,0,.5)[:,None];key=np.concatenate([F.reshape(-1,1),np.round(U.reshape(-1,2)*32768).astype(int)],1);_,ui,vi=np.unique(key,axis=0,return_index=True,return_inverse=True);vi=vi.ravel().reshape(-1,3);v0=F.reshape(-1)[ui];uv0=U.reshape(-1,2)[ui]
    p,n_,at=P[v0],N[v0],[a[v0] for a in A0]+[uv0]
    lv['lo']=(p,vi,n_,at);p2,f2,n2,at2=tess(p,vi,n_,at);lv['hi']=(p2,f2,n2,at2)
    for l,(p,f,n_,at) in lv.items():
        w=at[0];ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww/=ww.sum(1,keepdims=True);out.update({f'{l}_P':p,f'{l}_F':f,f'{l}_N':n_,f'{l}_I':ix,f'{l}_W':ww,f'{l}_V':at[1],f'{l}_U':at[-1],**{f'{l}_M{i}':at[2+i] for i in range(6)}});print(sx,l,len(p),len(f))
    J=dict(hip=(X['L Thigh']+X['R Thigh'])/2+np.array((0,.03,0)),waist=X['Spine1']*.6+X['Spine']*.4,chest=X['Spine2'],head=X['Neck']*.35+X['Head']*.65,sh=X['L UpperArm'],el=X['L Forearm'],wr=X['L Hand'],hp=X['L Thigh'],kn=X['L Calf'],an=X['L Foot'])
    ph=lambda q:(q-H.head['Head'])@R['Head'].T+X['Head'];hv=H.V[np.unique(H.F[H.mi==H.mi[0]])] ;e=H.head['LEye'];J['hc']=ph(np.array((0,e[1]+.012,e[2]-.075)));out['Rh'],out['Xh'],out['Hh']=R['Head'],X['Head'],H.head['Head'];out['eye']=e;print('giro de muñeca',round(H.tw),{k:v.round(3).tolist() for k,v in J.items()})
    json.dump({k:np.round(v,4).tolist() for k,v in J.items()},open(f'p_{sx}.json','w'));np.savez(f'p_{sx}.npz',**out)
if __name__=='__main__':
    for s in sys.argv[1:] or 'fm':build(s)

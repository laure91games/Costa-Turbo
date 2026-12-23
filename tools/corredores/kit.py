# Equipación completa: chaleco, guantes, botas y cuello; máscara de diseño, mapa de normales y mallas por niveles
import sys;sys.path.insert(0,'.')
from cloth import *
import numba as nb,json
from PIL import Image
from scipy.spatial import cKDTree
RB=['hip','waist','chest','head']+[b+s for s in('L','R') for b in('ua','la','ha','ul','ll','ft')]
def bonemap(H):
    M=np.zeros((len(H.order),16),np.float32)
    def put(n,b,w=1):M[H.ix[n],RB.index(b)]+=w
    for n in H.order:
        s=n[-1] if n[-2:] in('.L','.R') else '';k=n.split('.')[0]
        if k in('root','pelvis','spine05'):put(n,'hip')
        elif k=='spine04':put(n,'hip',.4);put(n,'waist',.6)
        elif k=='spine03':put(n,'waist')
        elif k in('spine02','spine01','breast','clavicle','shoulder01','neck01'):put(n,'chest')
        elif k=='neck02':put(n,'chest',.5);put(n,'head',.5)
        elif k[:8]=='upperarm':put(n,'ua'+s)
        elif k[:8]=='lowerarm':put(n,'la'+s)
        elif k[:5]=='wrist' or k[:6]=='finger' or k[:10]=='metacarpal':put(n,'ha'+s)
        elif k[:8]=='upperleg':put(n,'ul'+s)
        elif k[:8]=='lowerleg':put(n,'ll'+s)
        elif k[:4]=='foot' or k[:3]=='toe':put(n,'ft'+s)
        else:put(n,'head')
    return M
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def tri(F):return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
@nb.njit(cache=True)
def raster(uv,at,size,out,cov):
    for t in range(len(uv)):
        a,b,c=uv[t,0]*size,uv[t,1]*size,uv[t,2]*size;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-12:continue
        x0=max(0,int(min(a[0],b[0],c[0])-1));x1=min(size-1,int(max(a[0],b[0],c[0])+1));y0=max(0,int(min(a[1],b[1],c[1])-1));y1=min(size-1,int(max(a[1],b[1],c[1])+1))
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                px,py=x+.5,y+.5;u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/d;v=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/d;w=1-u-v;m=min(u,v,w)
                if m<-.6 and cov[y,x]<1:pass
                e=-.02
                if m>=e:
                    if cov[y,x]<2:cov[y,x]=2
                elif cov[y,x]>=1 or m<-.45:continue
                else:cov[y,x]=1
                for k in range(at.shape[2]):out[y,x,k]=w*at[t,0,k]+u*at[t,1,k]+v*at[t,2,k]
def dilate(img,cov,n=8):
    import cv2
    m=(cov>0).astype(np.uint8);im=img.astype(np.float32)
    for _ in range(n):
        k=np.ones((3,3),np.float32);s=cv2.filter2D(im*m[...,None] if im.ndim==3 else im*m,-1,k);c=cv2.filter2D(m.astype(np.float32),-1,k);nw=(m==0)&(c>0);im[nw]=(s/np.maximum(c,1e-6)[...,None])[nw];m[nw]=1
    return im
def build(sex):
    H,P=human(sex);ride(H,**P);Rf,Xf=H.at(1);W=H.W;BM=bonemap(H);nv=len(H.V)
    arm=grp(H,'upperarm','lowerarm');hand=grp(H,'wrist','finger','metacarpal');leg=grp(H,'upperleg','lowerleg');foot=grp(H,'foot','toe');hd=grp(H,'head','neck','jaw','tongue','eye','oris','levator','orbicularis','risorius','temporalis','special');tor=1-arm-hand-leg-foot-hd
    hj=H.head;wj=hj['spine04'][1];nk=hj['neck01'];an=hj['foot.L'][1];sh=hj['upperarm01.L'];wr=hj['wrist.L'];Fc=H.V[H.F].mean(1);fm=lambda a:a[H.F].mean(1);ax=np.abs(Fc[:,0])
    MD=json.load(open(D+'default_weights.mhw')) if 0 else None
    pieces=[]
    def levels(sel):
        Fg,Tg,T=H.F[sel],H.FT[sel],H.T;S=sp.identity(nv,format='csr');n=nv;u,F=compact(Fg);L=[(F,Tg,T,S[u])]
        for _ in range(2):s,Fg,Tg,T=subdiv(Fg,Tg,T,n);S=s@S;n=S.shape[0];u,F=compact(Fg);L.append((F,Tg,T,S[u]))
        return L
    def fromhi(L,V2,VA,part,cull=None): # posiciones de los tres niveles tomadas de la malla fina
        o=[]
        for F,Tg,T,Su in L:
            n=Su.shape[0];Wb=np.asarray(Su@W)@BM;o.append(dict(F=F,FT=Tg,T=T,V=V2[:n],A=VA[:n],W=Wb))
        pieces.append(dict(part=part,lv=o,cull=cull));return pieces[-1]
    # --- pantalón y camiseta ---
    for name,part in(('pants',0),('jersey',1)):
        z=np.load(f'{sex}_{name}.npz');n1,n0=int(z['n1']),int(z['n0']);Wb=(z['W']/np.maximum(z['W'].sum(1,keepdims=True),1e-9))@BM;V=z['V'];A=z['V0']
        pieces.append(dict(part=part,cull=None,lv=[dict(F=z['F0'],FT=z['FT0'],T=z['T0'],V=V[:n0],A=A[:n0],W=Wb[:n0]),dict(F=z['F1'],FT=z['FT1'],T=z['T1'],V=V[:n1],A=A[:n1],W=Wb[:n1]),dict(F=z['F'],FT=z['FT'],T=z['T'],V=V,A=A,W=Wb)]))
    # --- chaleco de impacto ---
    dn=np.linalg.norm((Fc-(nk+np.array((0,-.004,.012))))*np.array((1.0,.95,1)),axis=1);yb=wj-.085;ya=sh[1]-.045
    lim=np.where(Fc[:,1]>ya,sh[0]-.028,sh[0]+.05);vs=(fm(hand)<.1)&(fm(hd)<.35)&(fm(arm)<.55)&(ax<lim)&(Fc[:,1]>yb)&(dn>.094)&(Fc[:,1]<sh[1]+.14)&(fm(leg)<.75)
    # deja solo la componente conexa principal
    import scipy.sparse.csgraph as cg
    f=np.nonzero(vs)[0];e=np.concatenate([np.stack([H.F[f][:,i],np.arange(len(f))+nv],1) for i in range(4)]);A_=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(nv+len(f),)*2);lab=cg.connected_components(A_,False)[1][nv:];keep=np.bincount(lab).argmax();vs[f[lab!=keep]]=False
    L=levels(vs);F,Tg,T,Su=L[2];V=Su@H.V;Wv=np.asarray(Su@W);Wv/=Wv.sum(1,keepdims=True)
    ec=np.bincount(np.unique(np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1),axis=0,return_inverse=True)[1].ravel());ue=np.unique(np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1),axis=0);bd=np.zeros(len(V),bool);bd[ue[ec==1].ravel()]=1
    bt=cKDTree(V[bd]);db=bt.query(V)[0]
    # borde suavizado y cuerpo sin relieve muscular
    base=V.copy();be=ue[ec==1];nb_=sp.csr_matrix((np.ones(2*len(be)),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(len(V),len(V)));cn=np.maximum(np.asarray(nb_.sum(1)).ravel(),1)
    for _ in range(260):q=(nb_@base)/cn[:,None];base[bd]=base[bd]*.5+q[bd]*.5
    sm=smooth(base,F,150 if sex=='male' else 330,.5,bd*1.);bt=cKDTree(sm[bd]);db=bt.query(sm)[0];N=normals(sm,F);N=norm(smooth(N,F,12,.5));push=np.sum((V-sm)*N,1);push=smooth(np.maximum(push,0)[:,None],F,14 if sex=='male' else 70,.5)[:,0];push=np.maximum(push,np.sum((V-sm)*N,1)*.9)
    s=sm[:,1]-yb;H_=sh[1]-yb;x=sm[:,0];bn=np.linspace(s.min(),s.max(),40);hw=np.array([np.percentile(np.abs(x[np.abs(s-b)<.02]),97) if (np.abs(s-b)<.02).sum()>9 else np.nan for b in bn]);hw=np.where(np.isnan(hw),np.nanmean(hw),hw);hw=np.convolve(np.pad(hw,4,'edge'),np.ones(9)/9,'valid');HWf=(lambda B_,H2:lambda q:np.interp(q,B_,H2))(bn.copy(),np.minimum(hw,.165).copy());xp=np.abs(x)-HWf(s)*.70;ang=np.arctan2(np.abs(x),sm[:,2]-.02);front=sm[:,2]>.0
    gv=lambda d,w:1-np.exp(-(d/w)**2)
    cuts=[H_*c for c in(.235,.47,.70)];foam=np.ones(len(V))
    for c in cuts:foam*=gv(s-c,.0062)
    foam*=np.where(front,gv(np.abs(x)-.0,.0060),1);foam*=gv(xp-.008,.0055);edge=sst(0,.026,db)
    belts=[H_*c for c in(.118,.352,.585)];bw=.0185;bl=np.zeros(len(V))
    for c in belts:bl=np.maximum(bl,sst(bw+.0035,bw,np.abs(s-c)))
    bl*=(sm[:,1]<sh[1]-.02)&(db>.004)
    th=.0125+.020*edge*(.30+.70*foam);th=th*(1-bl)+bl*np.minimum(th.max(),.0125+.0205*edge+.0012)*1.0;th=np.where(bl>.5,.0125+.0175*edge+.0022,th)
    O=sm+N*(push+th)[:,None];O=smooth(O,F,1,.35);Vv=H.skin(O,Wv,Rf,Xf)
    p=fromhi(L,Vv,sm,2);p['x']=dict(hw=HWf,s=s,db=db,bl=bl,x=x,front=front,H=H_,yb=yb);tv=cKDTree(sm);vest=(sm,db)
    p['rim']=.0125*.45
    for q in pieces:
        if q['part']>1:continue
        z=np.load(f"{sex}_{('pants','jersey')[q['part']]}.npz");l=q['lv'][2];d,i=tv.query(z['V0']);dbd=cKDTree(sm[bd]).query(z['V0'])[0];ins=(db[i]>.004)&(d<.06);w=np.where(ins,1,1-sst(.004,.062,dbd))*(d<.09);nB=normals(z['B'],z['F']);V=l['V']*(1-w[:,None])+(z['B']+nB*.0022)*w[:,None];V=smooth(V,z['F'],2,.4,1-np.clip(w*2,0,1));l['V']=V
        for u in(0,1):q['lv'][u]['V']=V[:len(q['lv'][u]['V'])]
    # --- guantes ---
    dw=np.minimum(np.linalg.norm(Fc-hj['wrist.L'],axis=1),np.linalg.norm(Fc-hj['wrist.R'],axis=1));gs=(fm(hand)>.5)|((dw<.075)&(fm(arm)+fm(hand)>.6));L=levels(gs);F,Tg,T,Su=L[2];V=Su@H.V;Wv=np.asarray(Su@W);N=normals(V,F);V=smooth(V,F,2,.5);O=V+N*.0021;fromhi(L,H.skin(O,Wv,Rf,Xf),V,3)
    # --- botas ---
    bs=(fm(foot)>.5)|((Fc[:,1]<an+.125)&(fm(leg)>.5));L=levels(bs);F,Tg,T,Su=L[2];V=Su@H.V;Wv=np.asarray(Su@W);toe=np.asarray(Su@grp(H,'toe'));fl=V[:,1].min();w=1-np.clip(toe*1.3+sst(an-.02,an-.06,V[:,1])*.7,0,1);B=smooth(V,F,120,.5,w);B=smooth(B,F,25,.5);N=normals(B,F);k=toe*.004
    O=B+N*(.0085+k)[:,None];O[:,1]=np.where(O[:,1]<fl+.020,fl-.008+(O[:,1]-fl-.020)*.12+.0*O[:,1],O[:,1]);so=sst(fl+.024,fl+.014,B[:,1]);O=O+N*np.array((1,0,1))*(so*.0035)[:,None];cu=sst(an+.10,an+.118,B[:,1]);O=O+N*(cu*.003)[:,None];p=fromhi(L,H.skin(O,Wv,Rf,Xf),B,4);p['rim']=-.006
    # --- piel visible: cuello y parte baja de la cara ---
    hc=H.V[H.used][W[H.used][:,H.ix['head']]>.9].mean(0);ks=(fm(hd)>.35)&~((Fc[:,1]>hc[1]+.055)|((Fc[:,2]<hc[2]-.01)&(Fc[:,1]>hc[1]-.03)))|((fm(hd)+fm(tor)>.6)&(dn<.13)&(Fc[:,1]>sh[1]-.02));L=levels(ks);F,Tg,T,Su=L[2];V=Su@H.V;fromhi(L,H.skin(V,np.asarray(Su@W),Rf,Xf),V,5)
    head=(hc-hj['head'])@Rf['head'].T+Xf['head']
    J={k:np.round(v,4).tolist() for k,v in dict(hip=(Xf['upperleg01.L']+Xf['upperleg01.R'])/2+np.array((0,.03,0)),waist=Xf['spine03'],chest=Xf['spine02'],head=Xf['neck02'],hc=head,sh=Xf['upperarm01.L'],el=Xf['lowerarm01.L'],wr=Xf['wrist.L'],hp=Xf['upperleg01.L'],kn=Xf['lowerleg01.L'],an=Xf['foot.L']).items()}
    # --- capas de textura ---
    N1,N2=2048,1024;mask=np.zeros((N1,N1,3),np.float32);cm=np.zeros((N1,N1),np.uint8);nrm=np.zeros((N2,N2,3),np.float32);nrm[...,:2]=.5;nrm[...,2]=1;cn_=np.zeros((N2,N2),np.uint8)
    fl_=lambda T:np.stack([T[:,0],1-T[:,1]],1)
    order=[5,0,1,3,4,2]
    for pt in order:
        p=[q for q in pieces if q['part']==pt][0];l2,l1=p['lv'][2],p['lv'][1 if pt<3 else 0];t2=tri(l2['F']);u2=tri(l2['FT']);U=fl_(l2['T'])[u2]
        # diseño en coordenadas de cuerpo de pie
        at=l2['A'][t2].astype(np.float64)
        if pt==2:q=p['x'];at=np.concatenate([at,np.stack([q['s'],q['db'],q['bl']],1)[t2]],2)
        o=np.zeros((N1,N1,at.shape[2]));c=np.zeros((N1,N1),np.uint8);raster(U.astype(np.float64),at,N1,o,c);m=c>0;m3=design(pt,o[m],H,p);mask[m]=m3[:,:3];cm[m]=1;cav=np.ones((N1,N1),np.float32);cav[m]=m3[:,3]
        # normales finas respecto a la malla de juego
        n2=normals(l2['V'],l2['F']);t1=tri(l1['F']);U1=fl_(l1['T'])[tri(l1['FT'])];n1=normals(l1['V'],l1['F']);a=np.zeros((N2,N2,3));c=np.zeros((N2,N2),np.uint8);raster(U.astype(np.float64),n2[t2].astype(np.float64),N2,a,c)
        q=l1['V'][t1];d1=U1[:,1]-U1[:,0];d2=U1[:,2]-U1[:,0];e1=q[:,1]-q[:,0];e2=q[:,2]-q[:,0];dt=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];dt=np.where(np.abs(dt)<1e-12,1e-12,dt);Tn=(e1*d2[:,1:2]-e2*d1[:,1:2])/dt[:,None];Bn=(e2*d1[:,0:1]-e1*d2[:,0:1])/dt[:,None]
        av=lambda X:(lambda Z:(np.add.at(Z,t1.ravel(),np.repeat(norm(X+1e-12),3,0)),Z)[1])(np.zeros((len(l1['V']),3)))
        at=np.concatenate([n1[t1],np.repeat(norm(Tn+1e-12)[:,None],3,1),np.repeat(norm(Bn+1e-12)[:,None],3,1)],2).astype(np.float64);b=np.zeros((N2,N2,9));c1=np.zeros((N2,N2),np.uint8);raster(U1.astype(np.float64),at,N2,b,c1);m=(c>0)&(c1>0);nl=norm(b[m][:,:3]+1e-12);tn=b[m][:,3:6];tn=norm(tn-nl*np.sum(tn*nl,1,keepdims=True)+1e-12);bn=norm(b[m][:,6:9]-nl*np.sum(b[m][:,6:9]*nl,1,keepdims=True)-tn*np.sum(b[m][:,6:9]*tn,1,keepdims=True)+1e-12)
        h=norm(a[m]+1e-12);r=np.stack([np.sum(h*tn,1),np.sum(h*bn,1),np.sum(h*nl,1)],1);r[:,2]=np.maximum(r[:,2],.25);r=norm(r);cv=cav.reshape(N2,2,N2,2).mean((1,3));nrm[m]=np.stack([r[:,0]*.5+.5,-r[:,1]*.5+.5,cv[m]],1);cn_[m]=1
    mask=dilate(mask,cm);nrm=dilate(nrm,cn_)
    G='/home/claude/pc/site/data/';Image.fromarray((np.clip(mask,0,1)*255+.5).astype(np.uint8)).save(G+f'kit_{sex[0]}_m.webp',quality=88,method=6);Image.fromarray((np.clip(nrm,0,1)*255+.5).astype(np.uint8)).save(G+f'kit_{sex[0]}_n.webp',quality=90,method=6)
    # --- malla unida por nivel ---
    out={}
    for lv,nm in((1,'hi'),(0,'lo')):
        PV=[];NN=[];UV=[];PT=[];BI=[];BW=[];TR=[];AA=[];o=0
        for p in pieces:
            l=p['lv'][lv if p['part']<3 else 0];F,FT=l['F'],l['FT'];V=l['V'];N=normals(p['lv'][2]['V'],p['lv'][2]['F'])[:len(V)] if (lv==0 or p['part']>2) else normals(V,F)
            print(p['part'],len(V),end=' ')
            if p['part']<2: # fuera la ropa que tapa el chaleco
                d,i=tv.query(l['A']);inn=(d<.055)&(vest[1][i]>.022);k=~inn[F].all(1);F,FT=F[k],FT[k]
            key=np.stack([F.ravel(),FT.ravel()],1);uq,iv=np.unique(key,axis=0,return_inverse=True);iv=iv.ravel().reshape(F.shape);v=uq[:,0];t=l['T'][uq[:,1]]
            w=l['W'][v];ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww/=np.maximum(ww.sum(1,keepdims=True),1e-9);PV.append(V[v]);NN.append(N[v]);UV.append(t);PT.append(np.full(len(v),p['part']));BI.append(ix);BW.append(ww);TR.append(tri(iv)+o);AA.append(l['A'][v]);o+=len(v)
            if 'rim' in p: # canto: cose el borde hacia dentro
                E=np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2);Eu=np.stack([iv,np.roll(iv,-1,1)],-1).reshape(-1,2);ss=np.sort(E,1);_,iu,ct=np.unique(ss,axis=0,return_inverse=True,return_counts=True);b=ct[iu.ravel()]==1;E,Eu=E[b],Eu[b];bvs,bi=np.unique(E,return_inverse=True);bi=bi.reshape(-1,2);Nb=N[bvs];uvb=np.zeros((len(bvs),2));uvb[bi.ravel()]=t[Eu.ravel()]
                dp=.028 if p['part']==2 else .012;ins=V[bvs]-Nb*dp;c=bvs;wb=l['W'][c];ix=np.argsort(-wb,1)[:,:4];wwb=np.take_along_axis(wb,ix,1);wwb/=wwb.sum(1,keepdims=True)
                # normal del canto: hacia fuera del borde
                cen=np.zeros((len(V),3));cnt=np.zeros(len(V));fc=V[F].mean(1)
                for i in range(4):np.add.at(cen,F[:,i],fc);np.add.at(cnt,F[:,i],1)
                on=norm(V[bvs]-cen[bvs]/cnt[bvs][:,None]+1e-9)
                m=len(bvs);PV+=[V[bvs],ins];NN+=[norm(on+Nb*.5),norm(on-Nb*.2)];UV+=[uvb,uvb];PT+=[np.full(2*m,p['part'])];BI+=[ix,ix];BW+=[wwb,wwb];AA+=[l['A'][c]]*2;TR.append(np.concatenate([np.stack([bi[:,1],bi[:,0],bi[:,0]+m],1),np.stack([bi[:,1],bi[:,0]+m,bi[:,1]+m],1)])+o);o+=2*m
        r=dict(P=np.concatenate(PV),N=np.concatenate(NN),U=np.concatenate(UV),T=np.concatenate(PT),I=np.concatenate(BI),W=np.concatenate(BW),F=np.concatenate(TR));out[nm]=r;print(sex,nm,len(r['P']),'vértices',len(r['F']),'triángulos')
    np.savez(f'kit_{sex}.npz',**{f'{a}_{b}':v for a,r in out.items() for b,v in r.items()});json.dump(J,open(f'kit_{sex}.json','w'));print(J);return H,out,J
# diseño gráfico: devuelve [primario, claro, goma, cavidad] a partir de la posición con el cuerpo de pie
def design(pt,o,H,p):
    P=o[:,:3];x=np.abs(P[:,0]);n=len(P);z=np.zeros((n,4));z[:,3]=1;hj=H.head;aa=lambda d,w=.0009:np.clip(.5-d/(2*w),0,1);Q=np.stack([x,P[:,1],P[:,2]],1)
    def limb(a,b):A=hj[a+'.L'];B=hj[b+'.L'];l=np.linalg.norm(B-A);d=(B-A)/l;t=(Q-A)@d;r=Q-A-t[:,None]*d;return t,l,r
    seam=lambda d,w=.0016:1-.55*np.exp(-(d/w)**2)
    if pt==0:
        t,l,r=limb('upperleg01','lowerleg01');t2,l2,r2=limb('lowerleg01','foot');up=P[:,1]>hj['lowerleg01.L'][1];tt=np.where(up,t,l+t2);rr=np.where(up[:,None],r,r2);side=np.arctan2(rr[:,2],rr[:,0]) # 0 = exterior, + = delante
        wd=.075-.045*sst(0,l+l2*.8,tt);ds=np.abs(rr[:,2]+.012-.02*np.sin(tt*5))-wd*.62;out=rr[:,0]>0;st=np.maximum(ds,np.where(out,-1,1));st=np.maximum(st,.03-tt);st=np.maximum(st,tt-(l+l2*.62)-.05*rr[:,2]/.05*.4)
        z[:,0]=aa(st);z[:,1]=aa(np.abs(st-.0055)-.0024)*(tt<l+l2*.66)*(tt>.02);z[:,3]*=seam(st-.0095)
        kc=hj['lowerleg01.L']+np.array((0,.012,.05));kd=np.sqrt(((Q[:,0]-kc[0])/.062)**2+((Q[:,1]-kc[1])/.098)**2)-1;kn=(kd<0)&(Q[:,2]>kc[2]-.055);z[:,2]=np.maximum(z[:,2],aa(kd*.06)*(Q[:,2]>kc[2]-.055));z[:,:2]*=(1-z[:,2:3]);g=np.abs(((Q[:,1]-kc[1])/.021+.5)%1-.5)*.021;z[:,3]*=np.where(kn,1-.5*np.exp(-(g/.0022)**2),1);z[:,3]*=np.where(np.abs(kd)<.06,.72,1)
        ins=np.abs(rr[:,0]+.03)*(rr[:,0]<0);z[:,3]*=np.where(rr[:,0]<-.01,seam(rr[:,2]-.028),1)
    elif pt==1:
        t,l,r=limb('upperarm01','lowerarm01');t2,l2,r2=limb('lowerarm01','wrist');Aa=hj['upperarm01.L'];on=x>Aa[0]-.03;fa=(Q-hj['lowerarm01.L'])@norm(hj['wrist.L']-hj['lowerarm01.L'])>0;tt=np.where(fa,l+t2,t);rr=np.where(fa[:,None],r2,r);ph=rr[:,2]
        d1=tt-(l*.70)-ph*.55;z[:,0]=aa(d1);z[:,1]=aa(np.abs(d1-.011)-.0048);d2=np.abs(tt-(l+l2*.40)-ph*.55)-.013;z[:,0]=np.maximum(z[:,0],aa(d2)*(1-z[:,1]));d3=np.abs(tt-(l+l2*.40)-ph*.55-.026)-.0035;z[:,1]=np.maximum(z[:,1],aa(d3))
        z[:,3]*=seam(tt-(l+l2-.032))*seam(tt-.012+.35*rr[:,1]);cu=aa((l+l2-.032)-tt);z[:,2]=cu;z[:,:2]*=1-cu[:,None];up=tt<l*.1;z[:,3]*=np.where(fa,seam(np.where(rr[:,1]<0,rr[:,2],1)),1)
    elif pt==2:
        s,db,bl=o[:,3],o[:,4],o[:,5];HH=p['x']['H'];fr=P[:,2]>0
        sp_=x-p['x']['hw'](s)*.70;z[:,0]=aa(sp_)*aa(.010-db);wy=np.maximum(np.abs(sp_-.006)-.0028,0);z[:,1]=aa(np.abs(sp_-.0065)-.0026)*aa(.012-db);z[:,2]=np.maximum(bl,aa(db-.0075));z[:,:2]*=(1-z[:,2:3])
        for c in(.235,.47,.70):z[:,3]*=1-.62*np.exp(-((s-HH*c)/.0042)**2)*(bl<.5)
        z[:,3]*=np.where(fr,1-.7*np.exp(-(x/.0038)**2),1);z[:,3]*=1-.5*np.exp(-((sp_-.008)/.004)**2);z[:,3]*=seam(db-.0085,.0012);e=np.abs((s*220)%1-.5);z[:,3]*=np.where((np.abs(db-.0060)<.0007)&(e<.28),1.0,1)
        st=np.zeros(n)
        for c in(.118,.352,.585):st=np.maximum(st,np.exp(-((np.abs(s-HH*c)-.0145)/.0011)**2))
        z[:,1]=np.maximum(z[:,1],st*bl*.35)
        # hebillas delanteras
        if 1:
            for c in(.118,.352,.585):d=np.maximum(np.abs(x-.0)-.030,np.abs(s-HH*c)-.0205);z[:,3]*=np.where(fr&(np.abs(d)<.0014),.35,1)
    elif pt==3:
        kn=np.mean([hj[f'finger{i}-1.L'] for i in(2,3,4,5)],0);w=hj['wrist.L'];d=norm(kn-w);t=(Q-w)@d;L=np.linalg.norm(kn-w);c=np.linalg.norm(Q-(w+(kn-w)*.62),axis=1);bk=Q[:,1]-(w+t[:,None]*d)[:,1];up=sst(-.002,.006,bk)
        z[:,0]=aa(np.maximum(np.abs(t-L*.50)-.026,.0-bk+.002),.0015);z[:,1]=aa(np.maximum(np.abs(np.abs(t-L*.50)-.030)-.0018,.002-bk),.001);z[:,2]=np.maximum(aa(np.maximum(np.abs(t-L*1.02)-.012,.004-bk),.0015),aa(np.abs(t+.028)-.011,.001));z[:,:2]*=1-z[:,2:3]
        for f in range(2,6):
            for j in(2,3):k=hj[f'finger{f}-{j}.L'];z[:,3]*=1-.35*np.exp(-(np.linalg.norm(Q-k,axis=1)/.006)**2)
    elif pt==4:
        fl=P[:,1].min();y=P[:,1]-fl;a=hj['foot.L'];z[:,1]=aa(y-.0225,.0012);z[:,2]=aa(y-.0045,.001);z[:,3]*=seam(y-.0245,.0022);d=np.abs((P[:,2]-a[2])-.03-(y-.06)*.9)-.016;z[:,0]=aa(np.maximum(d,.034-y))*aa(y-.13);z[:,1]=np.maximum(z[:,1],aa(np.abs(d-.0055)-.002)*(y>.034)*(y<.13));top=a[1]-fl+.098;z[:,2]=np.maximum(z[:,2],aa(top-y));z[:,:2]*=1-z[:,2:3];g=np.abs((P[:,2]*62)%1-.5);z[:,3]*=np.where(y<.018,.75+.25*(g>.12),1)
        toe=P[:,2]-a[2]>.105;z[:,2]=np.maximum(z[:,2],np.where(toe&(y>.0245),aa(.108-(P[:,2]-a[2])),0));z[:,:2]*=np.where((toe&(y>.0245))[:,None],1-z[:,2:3],1)
    else:
        z[:,0]=0;hc=hj['head'];mo=np.exp(-(((x)/.024)**2+((P[:,1]-(H.V[H.used][:,1].max()-.182))/.0075)**2))*(P[:,2]>hc[2]+.06);z[:,0]=mo;z[:,1]=np.exp(-((x-.045)/.03)**2-((P[:,1]-(H.V[H.used][:,1].max()-.145))/.03)**2)*.5
    return z
if __name__=='__main__':
    for s in sys.argv[1:] or ('male','female'):build(s)

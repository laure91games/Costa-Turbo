# gente de playa: cuerpos en bañador con cabezas intercambiables, tres niveles de detalle, atlas y movimientos -> data/gente.json, gente.webp
import sys,json,glob,os,math,base64,numpy as np,cv2
from scipy.spatial import cKDTree
sys.path.insert(0,'/home/claude/pc/hum');from mh import norm,rx,ry,rz,axang,ik
A='/home/claude/microsoft/microsoft-rocketbox/Assets/Avatars/';SRC='/home/claude/pc/playa/src/'
HU=['Pelvis','Spine','Spine1','Spine2','Neck','Head']+[f'{s} {b}' for s in'LR' for b in('Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0')];PA={'Pelvis':None,'Spine':'Pelvis','Spine1':'Spine','Spine2':'Spine1','Neck':'Spine2','Head':'Neck'}
for s in 'LR':PA.update({f'{s} Clavicle':'Spine2',f'{s} UpperArm':f'{s} Clavicle',f'{s} Forearm':f'{s} UpperArm',f'{s} Hand':f'{s} Forearm',f'{s} Thigh':'Pelvis',f'{s} Calf':f'{s} Thigh',f'{s} Foot':f'{s} Calf',f'{s} Toe0':f'{s} Foot'})
def tga(f):
    from PIL import Image
    a=np.array(Image.open(f));return np.dstack([a[...,2],a[...,1],a[...,0]]+([a[...,3]] if a.shape[2]==4 else [])).copy()
class Av:
    def __init__(s,n):
        z=np.load(f'av_{n}.npz');J=json.load(open(f'av_{n}.json'));s.n=n;s.V=z['V'].astype(float);s.F=z['F'];s.FT=z['FT'].astype(float);s.mi=z['mi'];s.mats=J['mats'];B={k[6:]:v for k,v in J['B'].items()};s.h={k:np.array(v['h']) for k,v in B.items()};s.R={k:np.array(v['R']) for k,v in B.items()};par={k:(v['p'][6:] if v['p'] else None) for k,v in B.items()}
        nm=[x[6:] for x in J['names']];W0=z['W'].astype(float)
        # dedos relajados
        V=s.V.copy();
        for sd in 'LR':
            wr=s.h[f'{sd} Hand'];kn=np.mean([s.h[f'{sd} Finger{i}'] for i in(1,2,3,4)],0);h1=norm(kn-wr);ax=norm(s.h[f'{sd} Finger1']-s.h[f'{sd} Finger4']);pal=norm(np.cross(h1,ax));pal=pal if pal[1]<0 else -pal;cr=norm(np.cross(h1,pal));T={}
            for i in(1,2,3,4):
                a=0;M=np.eye(4)
                for j,w in enumerate(('','1','2')):
                    k=f'{sd} Finger{i}{w}'
                    if k not in s.h:continue
                    a=(16,24,16)[j]*(1+.18*(i-1));c=(M@np.r_[s.h[k],1])[:3];R=axang(M[:3,:3]@cr,math.radians(a));N=np.eye(4);N[:3,:3]=R;N[:3,3]=c-R@c;M=N@M;T[k]=M.copy()
            for k,M in T.items():
                if k in nm:w=W0[:,nm.index(k)][:,None];V+=w*((s.V@M[:3,:3].T+M[:3,3])-s.V)
        s.V=V;s.W=np.zeros((len(V),len(HU)))
        for i,k in enumerate(nm):
            q=k
            while q is not None and q not in HU:q=par.get(q)
            s.W[:,HU.index(q or 'Pelvis')]+=W0[:,i]
        s.W/=np.maximum(s.W.sum(1,keepdims=True),1e-9)
        d=glob.glob(A+'*/'+n+'/Textures')
        s.tex={m:tga((glob.glob(f'{SRC}{n}--{m}_color.tga') or glob.glob(f'{d[0]}/{m}_color.tga'))[0]) for m in s.mats}
    def a(s,st): # lleva la malla al esqueleto de referencia en reposo
        V=np.zeros_like(s.V)
        for i,b in enumerate(HU):
            R=st.R[b]@s.R[b].T;V+=s.W[:,i:i+1]*((s.V-s.h[b])@R.T+st.h[b])
        return V
def aros(F): # aristas de borde, en lazos
    e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);return u[c==1]
def suelda(V,e=2e-5):
    _,i,v=np.unique(np.round(V/e).astype(np.int64),axis=0,return_index=True,return_inverse=True);return i,v.ravel()
ST={'f':Av('Sports_Female_01'),'m':Av('Sports_Male_01')}
CAB={'f':['Sports_Female_01','Female_Adult_01','Female_Adult_08','Female_Adult_13','Female_Adult_14','Female_Party_02','Sports_Female_02'],'m':['Sports_Male_01','Male_Adult_01','Male_Adult_03','Male_Adult_05','Male_Adult_12','Male_Adult_13','Sports_Male_03']};VES=['Male_Adult_01','Sports_Male_04','Female_Adult_17','Female_Party_02']
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def mira(I,uv):h,w=I.shape[:2];return I[np.clip(((1-uv[:,1])*h).astype(int),0,h-1),np.clip((uv[:,0]%1*w).astype(int),0,w-1),:3][:,::-1]/255.
def parte(av,V,cual): # caras de un material: vértices por esquina soldados
    k=[i for i,m in enumerate(av.mats) if any(c in m for c in cual)];f=np.isin(av.mi,k);return av.F[f],av.FT[f],av.mi[f]
def cuello(av): # aro de unión entre cabeza y cuerpo
    F,_,_=parte(av,av.V,['body']);i,v=suelda(av.V);e=aros(v[F]);P=av.V[i];p=np.unique(e);return i,v,e,p
P=[];CEL={}
# ---- atlas: dos cuerpos de 512, cabezas y cuerpos vestidos de 256, pelo de 128
AT=np.zeros((2048,1024,4),np.uint8);AT[...,3]=255
def pega(I,x,y,t):
    a=cv2.resize(I,(t,t),interpolation=cv2.INTER_AREA);AT[y:y+t,x:x+t,:3]=a[...,:3];AT[y:y+t,x:x+t,3]=a[...,3] if a.shape[2]==4 else 255;return(x/1024,1-(y+t)/2048,t/1024,t/2048)
for j,s in enumerate('fm'):
    a=ST[s];I=a.tex[[m for m in a.mats if 'body' in m][0]][...,:3].copy();f=I.astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2]
    if s=='f':m=np.clip((B-G*.93-4)/14,0,1)*np.clip((R-G-18)/20,0,1);m=np.maximum(m,np.clip((R-G-70)/25,0,1))
    else:m=np.clip((95-(R+G+B)/3)/30,0,1)*np.clip((26-(R-B))/14,0,1)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((21,21)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)));l=f.mean(-1);tm=np.median(l[m>.8]);t=np.clip(l/tm*128,0,255);M=m[...,None];J=np.where(M>.02,f*(1-M)+np.repeat(np.clip(105+(t[...,None]-128)*.35,0,255),3,-1)*M,f)
    CEL['c'+s]=pega(np.dstack([J,255-m*128]).clip(0,255).astype(np.uint8),j*512,0,512);print('tela',s,(m>.5).mean().round(4))
q=[(x,y) for y in range(512,1792,256) for x in range(0,1024,256)];o=[(x,y) for y in(1792,1920) for x in range(0,1024,128)];AV={}
for n in sorted(set(CAB['f']+CAB['m']+VES)):
    a=AV[n]=ST['f'] if n==ST['f'].n else ST['m'] if n==ST['m'].n else Av(n)
    for m in a.mats:
        if 'head' in m:CEL[n+'h']=pega(a.tex[m],*q.pop(0),256)
        elif 'opacity' in m:CEL[n+'o']=pega(a.tex[m],*o.pop(0),128)
        elif n in VES:CEL[n+'b']=pega(a.tex[m],*q.pop(0),256)
print('libres',len(q),len(o))
# ---- piezas
def pieza(nm,V,W,F,FT,mi,cel,g,car=None):P.append(dict(n=nm,V=V,W=W,F=F,car=np.zeros(len(F),bool) if car is None else car,FT=np.array([[[cel[k][0]+(u[0]%1.0001)*cel[k][2],cel[k][1]+(u[1]%1.0001)*cel[k][3]] for u in t] for t,k in zip(FT,mi)]),g=g))
KB=[HU.index(b) for b in HU if any(x in b for x in('UpperArm','Forearm','Hand','Clavicle'))];ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));TO={}
for s in 'fm':
    a=ST[s];F,FT,mi=parte(a,a.V,['body']);x,y,z=a.V.T;arm=a.W[:,KB].sum(1);h=a.h
    if s=='f':
        cr=h['L Thigh'][1]-.085;top=h['Spine2'][1]+.075;d=np.minimum(top-y,(y-cr)-1.15*np.maximum(np.abs(x)-.035,0)*np.where(z>-.02,1,.55));tir=(np.abs(np.abs(x)-.082)<.020)&(y>top-.03)&(y<h['Neck'][1]+.03);g=np.clip(d/.05+.5,0,1);g=np.where(tir,1,g)*(arm<.65)
    else:
        kn=h['L Calf'][1];wa=h['Pelvis'][1]+.075;g=np.clip(np.minimum(wa-y,y-kn-.10)/.04+.5,0,1)*(arm<.5)
    # la base del cuello del propio cuerpo tapa el escote que dejan las otras cabezas, un pelo por dentro
    Fh,FTh,mih=parte(a,a.V,['head']);yc=h['Neck'][1]+.005;kb=(a.V[Fh][:,:,1].max(1)<yc);n_=np.zeros_like(a.V);fn=np.cross(a.V[a.F[:,1]]-a.V[a.F[:,0]],a.V[a.F[:,2]]-a.V[a.F[:,0]]);[np.add.at(n_,a.F[:,k_],fn) for k_ in range(3)];n_/=np.linalg.norm(n_,axis=1,keepdims=True)+1e-9;ib_,vb_=suelda(a.V);nn_=np.zeros((len(ib_),3));np.add.at(nn_,vb_,n_);nn_/=np.linalg.norm(nn_,axis=1,keepdims=True)+1e-9
    en=np.unique(F);cu_=np.isin(vb_,np.unique(vb_[F]));Vc=np.concatenate([a.V,a.V-nn_[vb_]*np.where(cu_,0,.0035)[:,None]]);off=len(a.V);print('escote',s,kb.sum())
    pieza('c'+s,Vc,np.concatenate([a.W,a.W]),np.concatenate([F,Fh[kb]+off]),np.concatenate([FT,FTh[kb]]),np.concatenate([np.zeros(len(F),int),np.ones(kb.sum(),int)]),{0:CEL['c'+s],1:CEL[a.n+'h']},np.concatenate([g,g]))
    # aro del cuello del cuerpo y tono de su piel
    i,v=suelda(a.V);e=aros(v[F]);PV=a.V[i];pp=np.unique(e);ne=pp[PV[pp][:,1]>h['Neck'][1]-.12];RB=PV[ne];cB=RB.mean(0);uvv={}
    for f,t in zip(F,FT):
        for k,u in zip(f,t):uvv[v[k]]=u
    mt=[m for m in a.mats if 'body' in m][0];reg=lambda I,x0,x1,y0,y1:(lambda q:np.median(lin(q[q.mean(1)>.35*np.percentile(q.mean(1),90)][:,::-1]/255.),0))(I[int(y0*I.shape[0]):int(y1*I.shape[0]),int(x0*I.shape[1]):int(x1*I.shape[1]),:3].reshape(-1,3));sB=reg(a.tex[mt],.38,.62,.10,.36)
    for n in CAB[s]:
        b=AV[n];Vb=b.a(a);Fh,FTh,mih=parte(b,Vb,['head','opacity']);hd=np.isin(mih,[k for k,m in enumerate(b.mats) if 'head' in m]);ib,vb=suelda(b.V);eh=aros(vb[Fh[hd]]);PH=Vb[ib];
        # lazo más bajo de la cabeza
        import scipy.sparse as sp,scipy.sparse.csgraph as cg
        nn=len(ib);lb=cg.connected_components(sp.csr_matrix((np.ones(len(eh)),(eh[:,0],eh[:,1])),(nn,nn)),False)[1];pe=np.unique(eh);best=min((l for l in np.unique(lb[pe]) if (lb[pe]==l).sum()>10),key=lambda l:PH[pe[lb[pe]==l]][:,1].mean());rh=pe[lb[pe]==best];RH=PH[rh];cH=RH.mean(0)
        an=lambda Q,c:np.arctan2(Q[:,2]-c[2],Q[:,0]-c[0]);oB=np.argsort(an(RB,cB));tb=an(RB,cB)[oB];tb=np.r_[tb-2*np.pi,tb,tb+2*np.pi];RR=np.tile(RB[oB],(3,1));obj=np.stack([np.interp(an(RH,cH),tb,RR[:,k]) for k in range(3)],1);c=norm(obj.mean(0)*0+1);obj=obj+(cB-obj)*np.array([.03,0,.03])-np.array([0,.004,0]);D=obj-RH
        dd,ii=cKDTree(RH).query(Vb,k=3);w=1/np.maximum(dd,1e-4)**2;w/=w.sum(1,keepdims=True);mv=(D[ii]*w[...,None]).sum(1);fa=1-ss(0,.10,dd[:,0]);med=D.mean(0);Vb=Vb+med*(1-fa[:,None])*np.array([1,1,1])*1.+mv*fa[:,None]
        if n!=a.n:print(n,'cuello: aro',len(RH),'salto medio',np.abs(D).mean(0).round(3),'desplaza',med.round(3))
        else:Vb=b.V.copy()
        uh={}
        for f,t in zip(Fh[hd],FTh[hd]):
            for k,u in zip(f,t):uh[vb[k]]=u
        sH=reg(b.tex[[m for m in b.mats if 'head' in m][0]],.36,.64,.60,.68);TO[s+n]=(sH/sB).clip(.05,1.5)
        pieza('h'+s+n,Vb,b.W,Fh,FTh,mih,{k:CEL[n+('h' if 'head' in m else 'o')] for k,m in enumerate(b.mats) if 'body' not in m},np.zeros(len(Vb)),~hd)
for n in VES:
    b=AV[n];s='f' if 'Female' in n else 'm';Vb=b.a(ST[s]);pieza('v'+s+n,Vb,b.W,b.F,b.FT,b.mi,{k:CEL[n+('h' if 'head' in m else 'o' if 'opacity' in m else 'b')] for k,m in enumerate(b.mats)},np.zeros(len(Vb)),np.isin(b.mi,[k for k,m in enumerate(b.mats) if 'opacity' in m]))
print({k:v.round(2).tolist() for k,v in TO.items()})
# los huecos entre islas se rellenan con el color vecino para que los niveles pequeños no saquen costuras oscuras
us=np.zeros(AT.shape[:2],np.uint8)
for p in P:
    t=p['FT']*np.array([1024,2048]);t[...,1]=2048-t[...,1]
    if t.size:cv2.fillPoly(us,[np.round(q_*16).astype(np.int32) for q_ in t],255,cv2.LINE_8,4) if 0 else [cv2.fillConvexPoly(us,np.round(q_).astype(np.int32),255) for q_ in t]
us=cv2.dilate(us,np.ones((3,3)));fo=AT[...,3]>120;ok=(us>0)&fo;ok[1792:]=False;_,ix=cv2.distanceTransformWithLabels((~ok).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(ok);lab=np.zeros(ix.max()+1,int);lab[ix[yy,xx]]=np.arange(len(yy));sr=lab[ix];f_=~ok;f_[1792:]=False;AT[f_]=AT[yy[sr[f_]],xx[sr[f_]]]
pe=AT[1792:];w_=(pe[...,3:]/255.).astype(np.float32);bb=cv2.GaussianBlur(pe[...,:3]*w_,(0,0),9)/np.maximum(cv2.GaussianBlur(w_,(0,0),9),1e-3)[...,None];pe[...,:3]=np.where(w_>.3,pe[...,:3],bb.clip(0,255));AT[1792:]=pe
cv2.imwrite('atlas.png',AT);import pickle;pickle.dump(dict(P=P,HU=HU,PA=PA,TO=TO,h={s:ST[s].h for s in'fm'},R={s:ST[s].R for s in'fm'}),open('piezas.pkl','wb'));print(len(P),'piezas',[(p['n'],len(p['F'])) for p in P])

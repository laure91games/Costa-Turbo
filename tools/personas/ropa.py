# traslada camisa y pantalones cortos de los cuerpos antiguos a los nuevos
import sys,json;sys.path.insert(0,'/home/claude/pc/hum')
from build import *
from PIL import Image
HU='/home/claude/pc/hum/'
def rmin(a,b):a,b=norm(a),norm(b);v=np.cross(a,b);c=a@b;return np.eye(3)+np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])@(np.eye(3)+np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])/(1+c))
def tri_lap(F,n):
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);A=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n));A.data[:]=1;return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def go(sx):
    s={'m':'male','f':'female'}[sx];z=np.load(HU+f'beach_{s}.npz');oj={k:np.array(v) for k,v in json.load(open(HU+f'beach_{s}.json')).items()};nj={k:np.array(v) for k,v in json.load(open(f'p_{sx}.json')).items()};b=np.load(f'p_{sx}.npz');gm=np.asarray(Image.open(f'/home/claude/pc/site/data/kit_{sx}_g.webp').convert('RGB')).astype(float)/255
    mir=lambda v,g:v*np.array((g,1,1));T=[]
    seg=[('hip','waist'),('waist','chest'),('chest','head'),('head','hc')]
    for i,(a,c) in enumerate(seg):R=rmin(oj[c]-oj[a],nj[c]-nj[a]) if i<3 else np.eye(3);T.append((R,oj[a],nj[a],1.))
    for g in(1,-1):
        for a,c in(('sh','el'),('el','wr'),('wr',None),('hp','kn'),('kn','an'),('an',None)):
            oa,na=mir(oj[a],g),mir(nj[a],g);R=np.eye(3) if c is None else rmin(mir(oj[c],g)-oa,mir(nj[c],g)-na);T.append((R,oa,na,1. if c is None else np.linalg.norm(nj[c]-nj[a])/np.linalg.norm(oj[c]-oj[a])))
    out={};cov=None
    BP,BF,BN,BW,BI=b['hi_P'],b['hi_F'],b['hi_N'],b['hi_W'],b['hi_I'];W16=np.zeros((len(BP),16));np.put_along_axis(W16,BI,BW,1) if 0 else None
    for k in range(4):np.add.at(W16,(np.arange(len(BP)),BI[:,k]),BW[:,k])
    ok=(W16[:,3]<.55)&(W16[:,6]+W16[:,12]<.3) # sin cabeza ni manos
    tr=cKDTree(BP[ok]);PN=BP[ok],BN[ok],W16[ok]
    for l in('hi','lo'):
        Tt=z[f'{l}_T'];parts=(1,2) if sx=='m' else (1,);sel=np.isin(Tt[z[f'{l}_F'][:,0]],parts);F=z[f'{l}_F'][sel];u,inv=np.unique(F,return_inverse=True);F=inv.ravel().reshape(-1,3);P,U,Q,pt=z[f'{l}_P'][u].astype(float),z[f'{l}_U'][u],z[f'{l}_Q'][u],Tt[u];I,W=z[f'{l}_I'][u],z[f'{l}_W'][u];w=np.zeros((len(P),16))
        for k in range(4):np.add.at(w,(np.arange(len(P)),I[:,k]),W[:,k])
        D=np.zeros_like(P)
        for i,(R,o,n,sc) in enumerate(T):D+=w[:,i,None]*(((P-o)*(1.))@R.T+n)
        i0,iv=weld(P,2e-4);iv=iv.ravel();Fw=iv[F];Fw=Fw[(Fw[:,0]!=Fw[:,1])&(Fw[:,1]!=Fw[:,2])&(Fw[:,0]!=Fw[:,2])];Y=D[i0];pw=pt[i0];Uw=U[i0];L=tri_lap(Fw,len(Y));X0=Y.copy()
        px=lambda U:gm[np.clip((U[:,1]*2048).astype(int),0,2047)*0+np.clip(((1-U[:,1])*2048).astype(int),0,2047),np.clip((U[:,0]*2048).astype(int),0,2047)];
        g=px(Uw);print(sx,l,'campo medio',[round(float(g[pw==q][:,q-1].mean()),2) for q in parts])
        dmn=np.where(pw==1,.0065,.0085);dmx=np.where(pw==1,.040,.060)
        for it in range(40):
            d,j=tr.query(Y,k=6);we=1/(d+.004);we/=we.sum(1,keepdims=True);q=(PN[0][j]*we[...,None]).sum(1);n=norm((PN[1][j]*we[...,None]).sum(1));sd=np.sum((Y-q)*n,1);t=np.clip(sd,dmn,dmx)-sd;M=(Y-X0)+n*(t*.9)[:,None]
            if it<34:
                for _ in range(6):M=M*.4+(L@M)*.6
            Y=X0+M
        d,j=tr.query(Y,k=6);q=PN[0][j].mean(1);n=norm(PN[1][j].mean(1));sd=np.sum((Y-PN[0][j[:,0]])*PN[1][j[:,0]],1);print('   separación mín/mediana/máx',sd.min().round(4),np.median(sd).round(4),sd.max().round(4),'desplazamiento',np.linalg.norm(Y-P[i0],axis=1).mean().round(3))
        we=1/(d+.01);we/=we.sum(1,keepdims=True);nw=(PN[2][j]*we[...,None]).sum(1)
        for _ in range(4):nw=nw*.5+(L@nw)*.5
        nw/=nw.sum(1,keepdims=True);Nn=vn(Y,Fw);ix=np.argsort(-nw,1)[:,:4];ww=np.take_along_axis(nw,ix,1);ww/=ww.sum(1,keepdims=True)
        out.update({f'{l}_P':Y[iv],f'{l}_N':Nn[iv],f'{l}_U':U,f'{l}_Q':Q,f'{l}_T':pt,f'{l}_I':ix[iv],f'{l}_W':ww[iv],f'{l}_F':F})
        if l=='hi':
            C={}
            for m in('hi','lo'):
                V=b[m+'_P'];c=np.zeros((len(V),3))
                for ch,(q,co) in enumerate(((2,1),(2,2),(1,0))): # camisa, tirantes, pantalón
                    if q not in parts:continue
                    a=pw==q;tt=cKDTree(Y[a]);d,j=tt.query(V);fld=(g[a][:,co]-.5)*.1;ins=np.sum((V-Y[a][j])*Nn[a][j],1);c[:,ch]=((fld[j]>.030)&(ins<0)&(d<.075))
                C[m]=c
            for m in C:out['cov_'+m]=C[m];print('   cubierto',m,C[m].mean(0).round(3))
    np.savez(f'c_{sx}.npz',**out)
for s in sys.argv[1:] or 'mf':go(s)

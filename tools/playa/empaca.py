# mallas, huesos y movimientos a un solo archivo: data/gente.json (binario en base64) y gente.webp
import pickle,json,base64,struct,numpy as np,cv2
from PIL import Image
D=pickle.load(open('piezas.pkl','rb'));L=pickle.load(open('lod.pkl','rb'));Z=np.load('anim.npz');MET=json.load(open('anim.json'));HU=D['HU'];B=bytearray();X={}
def mete(k,a):
    while len(B)%4:B.append(0)
    X[k]=[len(B),a.size,{'int16':'i2','uint16':'u2','int8':'i1','uint8':'u1','float32':'f4'}[a.dtype.name]];B.extend(a.tobytes())
MA={}
for n,Ls in L.items():
    MA[n]=[]
    for l,(P,F,uv,W,g) in enumerate(Ls):
        nn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);N=np.zeros_like(P);[np.add.at(N,F[:,i],nn) for i in range(3)];ar=np.zeros(len(P));[np.add.at(ar,F[:,i],np.linalg.norm(nn,axis=1)) for i in range(3)];pl=np.linalg.norm(N,axis=1)/np.maximum(ar,1e-12);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        if n[0]!='c': # el pelo va en láminas de dos caras cuyas normales se anulan: se orienta hacia fuera desde el centro de la cabeza
            c=np.array(D['h'][n[1]]['Head'])+np.array([0,.085,.01]);ra=P-c;ra/=np.linalg.norm(ra,axis=1,keepdims=True)+1e-9;k_=np.clip((.75-pl)/.35,0,1)[:,None];N=N*(1-k_)+ra*k_;N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        key=np.concatenate([F.reshape(-1,1),np.round(uv.reshape(-1,2)*np.array([4096,8192])).astype(int)],1);u,ui,vi=np.unique(key,axis=0,return_index=True,return_inverse=True);vi=vi.ravel();v0=F.reshape(-1)[ui]
        w=W[v0];ix=np.argsort(-w,1)[:,:3];ww=np.take_along_axis(w,ix,1);ww/=ww.sum(1,keepdims=True);wb=np.round(ww*255);wb[:,0]+=255-wb.sum(1)
        # orden de triángulos y vértices tal cual; posiciones a un cuarto de milímetro
        k=f'{n}.{l}';mete(k+'p',np.round(P[v0]*14000).astype(np.int16));mete(k+'n',np.round(N[v0]*127).astype(np.int8));mete(k+'u',np.round(np.clip(uv.reshape(-1,2)[ui],0,1)*65535).astype(np.uint16));mete(k+'b',np.concatenate([ix,np.round(g[v0,None]*255)],1).astype(np.uint8));mete(k+'w',wb.astype(np.uint8));mete(k+'i',vi.astype(np.uint16));MA[n].append([len(v0),len(vi)])
Q=Z['Q']/np.linalg.norm(Z['Q'],axis=-1,keepdims=True);mete('Q',np.round(Q*32767).astype(np.int16));mete('P',Z['P'].astype(np.float32))
J=dict(x=X,m=MA,a=MET,hu=len(HU),pa=[HU.index(D['PA'][b]) if D['PA'][b] else -1 for b in HU],h={s:np.round([D['h'][s][b] for b in HU],4).tolist() for s in 'fm'},to={k:np.round(v,3).tolist() for k,v in D['TO'].items()},b=base64.b64encode(bytes(B)).decode())
json.dump(J,open('/home/claude/costa-turbo/data/gente.json','w'),separators=(',',':'))
i=cv2.imread('atlas.png',-1);Image.fromarray(i[...,[2,1,0,3]]).save('/home/claude/costa-turbo/data/gente.webp',quality=84,method=5,alpha_quality=80)
import os,gzip;s=open('/home/claude/costa-turbo/data/gente.json','rb').read();print(len(B)/1e6,'MB',len(gzip.compress(s))/1e6,'comprimido, imagen',os.path.getsize('/home/claude/costa-turbo/data/gente.webp')/1e6)

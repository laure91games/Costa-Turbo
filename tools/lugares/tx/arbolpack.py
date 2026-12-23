import numpy as np,cv2,json,base64,zlib,math,OpenEXR,fast_simplification as fs
from arbol import lee,NT
OUT='/home/claude/pc/site/data/';S=512
def ch(f,n):
    for p in f.parts:
        for k,c in p.channels.items():
            if n in k and k.endswith(n+('.RGBA' if 0 else '')) or k==n or k.split('.')[-1]==n:return c.pixels
    raise KeyError(n,[list(p.channels) for p in f.parts])
A=np.zeros((2*S,4*S,4),np.uint8);B=np.zeros((2*S,4*S,3),np.uint8);B[:]=(255,128,128)
import re
def capa(f,pat):
    for p in f.parts:
        for k,c in p.channels.items():
            if pat in k or pat in str(p.name()):return c.pixels
    print([ (p.name(),list(p.channels)) for p in f.parts]);raise SystemExit
for t in(0,1):
    for j in range(4):
        f=OpenEXR.File(f'rac_{t}_{j}.exr');co=capa(f,'Combined');al=co[...,3];dc=capa(f,'Diffuse Color')[...,:3];no=np.stack([capa(f,'Normal.'+q) for q in 'XYZ'],-1);ao=capa(f,'Ambient Occlusion')[...,0];a=np.maximum(al,1e-3)
        R=np.load(f'rac_{t}_{j}.npy');dc=np.clip(dc/a[...,None],0,1);nn=(no@R);nn/=np.linalg.norm(nn,axis=-1,keepdims=True)+1e-6;nn[nn[...,2]<0]*=-1;c=dc*(.35+.65*np.clip(ao/a,0,1))[...,None]
        w=(al>.35).astype(np.float32);q=c*w[...,None];C=c.copy();NN=nn.copy()
        for g in(2,6,20,70):
            b=cv2.GaussianBlur(q.astype(np.float32),(0,0),g);d=cv2.GaussianBlur(w,(0,0),g);m=(w<.5)&(d>.02)&(C.sum(-1)<=c.sum(-1)+9);C=np.where(((w<.5)&(d>.03))[...,None]&((C==c)|(al[...,None]<.35)),b/np.maximum(d,1e-3)[...,None],C) if g==70 or g==2 else np.where(((w<.5)&(d>.03)&(cv2.GaussianBlur(w,(0,0),max(g/3,.7))<.03))[...,None],b/np.maximum(d,1e-3)[...,None],C)
        NN[al<.35]=(0,0,1);y,x=t*S,j*S;A[y:y+S,x:x+S,:3]=(np.sqrt(np.clip(C,0,1))*255)[...,::-1];A[y:y+S,x:x+S,3]=np.clip(al,0,1)*255;B[y:y+S,x:x+S]=((NN*.5+.5)*255)[...,::-1];print(t,j,'cobertura',al.mean().round(3),'color',c[al>.5].mean(0).round(3))
cv2.imwrite(OUT+'racimos_d.webp',np.dstack([A[...,:3],np.maximum(A[...,3],1)]),[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(OUT+'racimos_n.webp',B,[cv2.IMWRITE_WEBP_QUALITY,86])
v=A[...,:3]*(A[...,3:]/255.)+np.array([200,170,150])*(1-A[...,3:]/255.);cv2.imwrite('racimos.jpg',v)
G=[];blob=bytearray()
def put(a):
    a=np.ascontiguousarray(a)
    while len(blob)%4:blob.append(0)
    o=len(blob);blob.extend(a.tobytes());return[o,a.size]
rs=np.random.RandomState(4)
for ti,(n,K,_) in enumerate(NT):
    R=lee(n);P,F=R['tronco'];q=np.load(f'rac_{n}.npz');C,r=q['C'],q['r'];hi=R['hojas'][0].max(0);tex=1 if n=='tree_small_02' else 0
    p,f=fs.simplify(P.astype(np.float32),F.astype(np.int32),target_count=1500 if ti<3 else 1300);e=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);vn=np.zeros_like(p)
    for a in range(3):np.add.at(vn,f[:,a],e)
    vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
    ce=np.median(C,0);ext=np.quantile(np.abs(C-ce),.95,axis=0)+.15
    V=[p];Nn=[vn];U=[np.column_stack([np.zeros(len(p)),np.zeros(len(p))])];AO=[np.clip(.45+.5*np.clip(1-(p[:,1])/hi[1],0,1),0,1)];KD=[np.zeros(len(p))];I=[f.astype(np.int64)];nv=len(p)
    for c,rad in zip(C,r):
        d=(c-ce)/ext;L=np.linalg.norm(d);o=d/ext;o[1]=max(o[1],-.15)+.25;o/=np.linalg.norm(o)+1e-6;hs=max(rad*(2.35 if tex==0 else 2.7),.24)
        for m in range(3):
            z=o+rs.normal(0,.55,3);z/=np.linalg.norm(z);up=np.array([0,1.,0])+o*.4+rs.normal(0,.35,3);x=np.cross(up,z);x/=np.linalg.norm(x);y=np.cross(z,x);cc=c+rs.normal(0,rad*.45,3);k=rs.randint(4);fl=rs.rand()<.5;u0,v0=k/4,(1-tex)/2
            for (sx,sy) in((-1,-1),(1,-1),(1,1),(-1,1)):
                w=cc+x*sx*hs+y*sy*hs+z*(-.12*hs*(abs(sx*sy)));V.append(w[None]);cn=(w-ce)/ext**2;cn[1]+=.18;Nn.append((cn/np.linalg.norm(cn))[None]);s=-sx if fl else sx;U.append([[u0+(s*.5+.5)*.25*.996+.0005,v0+(sy*.5+.5)*.5*.996+.001]])
                prof=np.clip(np.linalg.norm((w-ce)/ext),0,1.2);AO.append([np.clip(.30+.62*prof**1.6+.18*np.clip((w[1]-ce[1])/ext[1],-1,1),.22,1)]);KD.append([1.])
            I.append(np.array([[nv,nv+1,nv+2],[nv,nv+2,nv+3]]));nv+=4
    V,Nn,U,AO,KD,I=[np.concatenate(a) for a in(V,Nn,U,AO,KD,I)];ps=np.abs(V).max()/32767;G.append({'ps':float(ps),'H':float(hi[1]),'n':nv,'p':put(np.column_stack([np.round(V/ps),np.round(AO*32767)]).astype(np.int16)),'nor':put(np.column_stack([np.round(Nn*127),KD]).astype(np.int8)),'uv':put(np.round(U*65535).astype(np.uint16)),'i':put(I.astype(np.uint16))});print(n,'vertices',nv,'triangulos',len(I))
z=zlib.compress(bytes(blob),9);json.dump({'g':G,'z':base64.b64encode(z).decode()},open(OUT+'arboles.json','w'),separators=(',',':'));print(len(z)/1e3,'KB')

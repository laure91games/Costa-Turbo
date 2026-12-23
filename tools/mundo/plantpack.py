import OpenEXR,numpy as np,math,cv2,json
from scipy.ndimage import distance_transform_edt as edt
from PIL import Image
import re
L=[l.split() for l in open('plants.log') if l.startswith('##')]
nv=[8]*4+[4]*8;C=512;A=np.zeros((8*C,8*C,4),np.float32);N=np.full((8*C,8*C,3),.5,np.float32);meta=[]
f=OpenEXR.File('tmp/imp_0_0.exr');print([(p.name(),list(p.channels.keys())) for p in f.parts])
def ch(f,n):
    for p in f.parts:
        for k in p.channels:
            if n in k or n in (p.name() or ''): return p.channels[k].pixels.astype(np.float32)
    raise KeyError(n)
for si in range(12):
    n=L[si][2];meta.append(dict(n=n,size=float(L[si][-2]),H=float(L[si][-1])))
    for v in range(nv[si]):
        f=OpenEXR.File(f'tmp/imp_{si}_{v}.exr');co=ch(f,'Combined');al=co[...,3];dc=ch(f,'Diffuse Color')[...,:3];no=ch(f,'Normal')[...,:3];ao=ch(f,'Ambient Occlusion')[...,0]
        w=np.maximum(al,1e-3)[...,None];dc=dc/w;ao=np.clip(ao/w[...,0],0,1);a=v/nv[si]*2*math.pi;x=no[...,0]*math.cos(a)+no[...,1]*math.sin(a);z=no[...,0]*math.sin(a)-no[...,1]*math.cos(a);nn=np.stack([x,no[...,2],z],-1);nn[...,2]=np.abs(nn[...,2]);nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-4)
        # normal de copa: mezcla con volumen esférico
        yy,xx=np.mgrid[0:C,0:C]/C;hh=meta[-1]['H']/meta[-1]['size'];s=np.stack([(xx-.5)*2.1,((1-yy)-hh*.55)/hh*1.7,np.full_like(xx,.55)],-1);s/=np.linalg.norm(s,axis=-1,keepdims=True);nn=nn*.55+s*.6;nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
        m=al<.35;i=edt(m,return_distances=False,return_indices=True) if (~m).any() else np.indices(m.shape);g={7:2.3,8:2.8,9:5.5,11:2.0}.get(si,1.);b=lambda q:cv2.GaussianBlur(q,(0,0),.75);dc=b(dc*w)/np.maximum(b(w),1e-3)[...,None] if w.ndim==2 else b(dc*w)/np.maximum(b(w[...,0]),1e-3)[...,None];rgb=np.clip(dc*g*(.45+.55*ao[...,None]),0,1);rgb=rgb[i[0],i[1]];nn=nn[i[0],i[1]]
        cx,cy=(v,si) if si<4 else ((si%2)*4+v,4+(si-4)//2);A[cy*C:cy*C+C,cx*C:cx*C+C]=np.dstack([np.sqrt(rgb),np.clip(al*1.25,0,1)]);N[cy*C:cy*C+C,cx*C:cx*C+C]=nn*.5+.5
    print(si,n,rgb[~m].mean(0) if (~m).any() else 0,(~m).mean())
Image.fromarray((A*255+.5).astype(np.uint8)).save('site/data/plants_d.webp',quality=86,alpha_quality=88,exact=True,method=5)
Image.fromarray((cv2.resize(N,(4*C,4*C),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8)).save('site/data/plants_n.webp',quality=84,method=5);json.dump(meta,open('site/data/plants.json','w'))
p=A.copy();p[...,:3]=p[...,:3]*p[...,3:]+.25*(1-p[...,3:]);cv2.imwrite('tmp/plants.jpg',(p[::3,::3,2::-1]*255).astype(np.uint8))

import numpy as np,json,zlib,cv2,math,glob,sys
from scipy.ndimage import gaussian_filter as gf
S=1844.
def mat(i):
    n,x,y,z,ya,pi,ro,s,sy=i;c,k=math.cos,math.sin
    Ry=np.array([[c(ya),0,k(ya)],[0,1,0],[-k(ya),0,c(ya)]]);Rx=np.array([[1,0,0],[0,c(pi),-k(pi)],[0,k(pi),c(pi)]]);Rz=np.array([[c(ro),-k(ro),0],[k(ro),c(ro),0],[0,0,1]]);return Ry@Rx@Rz@np.diag([s,s*sy,s]),np.array([x,y,z])
def world():
    q=np.load('tmp/world.npz');T=q['T'];U=q['U'];Z=q['Z'];A={};blob=bytearray()
    def put(n,a):
        c=zlib.compress(a.tobytes(),9)
        while len(blob)%4: blob.append(0)
        A[n]=[len(blob),len(c),str(a.dtype),list(a.shape)];blob.extend(c)
    def h16(H,lo,hi):
        u=np.round((np.clip(H,lo,hi)-lo)/(hi-lo)*65535).astype(np.uint16);d=u.copy();d[:,1:]=u[:,1:]-u[:,:-1]
        b=d.view(np.uint8).reshape(*d.shape,2);return np.stack([b[...,0],b[...,1]],0)     # planos bajo/alto
    put('T',h16(T,-32,500))
    U2=U.reshape(1024,2,1024,2).max((1,3));put('U',h16(U2,-32,500))
    ao=np.ones_like(T)
    for s,k in((2,.10),(6,.05),(18,.022)): ao*=1/(1+np.maximum(0,gf(np.maximum(T,Z),s)-T)*k*2.2)
    ao=ao.reshape(1024,2,1024,2).mean((1,3));put('ao',(np.clip(ao,0,1)*255).astype(np.uint8))
    F=np.load('tmp/terr.npz')['F'];put('F',h16((F+60)/3-32,-32,500))
    # rocas
    I=json.load(open('tmp/inst.json'));names=sorted({i[0] for i in I});R={}
    for n in names:
        d=np.load(f'tmp/{n}.npz');m={'ps':float(np.abs(d['p0']).max()/32767),'r':float(np.linalg.norm(d['p0'],axis=1).max()),'l':[]}
        for l in range(3):
            p=np.round(d[f'p{l}']/m['ps']).astype(np.int16);uv=np.round(np.clip(d[f'uv{l}'],0,1)*65535).astype(np.uint16);ao=np.round(np.clip(d[f'ao{l}'],0,1)*255).astype(np.uint8);ix=d[f'ix{l}'].astype(np.uint16);k=f'{n}{l}'
            put(k+'p',p);put(k+'u',uv);put(k+'a',ao);put(k+'i',ix)
        L=[]
        for i in I:
            if i[0]==n: M,t=mat(i);L+=[round(float(v),4) for v in (*M[:,0],*M[:,1],*M[:,2],*t)]
        m['m']=L;R[n]=m
    open('data/world.bin','wb').write(blob);json.dump({'arr':A,'rocks':R},open('data/world.json','w'),separators=(',',':'));print('world',len(blob)/1e6)
def sky():
    from PIL import Image
    CF={'manana':dict(az=-2.05),'atardecer':dict(az=-2.35),'temporal':dict(az=-1.6)};out={}
    import os
    for n in CF:
        if not os.path.exists(f'tmp/sky_{n}.npy'): continue
        y=np.load(f'tmp/sky_{n}.npy').astype(np.float32);J=json.load(open(f'tmp/sky_{n}.json'));h=cv2.imread(glob.glob(f"/home/claude/dl/ph/{J['src']}_puresky/*_2k.hdr")[0],-1)[...,::-1].astype(np.float64)/J['m']
        H,W=1024,2048;th=(np.arange(H)+.5)/H*np.pi;ph=(np.arange(W)+.5)/W*2*np.pi;st=np.sin(th)[:,None];dw=st*(np.pi/H)*(2*np.pi/W)
        D=np.stack([st*np.cos(ph)[None],np.cos(th)[:,None]*np.ones((1,W)),st*np.sin(ph)[None]],-1);L=h.max(-1)
        lum=cv2.GaussianBlur(L[:512].astype(np.float32),(0,0),3);j,i=np.unravel_index(lum.argmax(),lum.shape);sd=D[j,i]
        cap=60 if n=='manana' else 1e9;mk=(D@sd>math.cos(math.radians(3.2)));ex=np.maximum(h-np.median(h[mk&(L<np.percentile(L[mk],35))],0),0)*mk[...,None];E=(ex*dw[...,None]).sum((0,1))
        hs=h.copy();hs[mk]=np.minimum(hs[mk],np.percentile(h[mk],30,axis=0)*1.6);hs[512:]=hs[511:512]*.35
        # armónicos esféricos de irradiancia
        x,yv,z=D[...,0],D[...,1],D[...,2];B=[.282095+0*x,.488603*yv,.488603*z,.488603*x,1.092548*x*yv,1.092548*yv*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-yv*yv)]
        print(n,'sol el',round(math.degrees(math.asin(sd[1])),1),'az',round(math.degrees(math.atan2(sd[2],sd[0])),1),'E',E.round(2),'cielo',(hs[:512]*dw[:512,:,None]).sum((0,1)).round(2))
        rot=CF[n]['az']-math.atan2(sd[2],sd[0])
        out[n]=dict(el=float(math.asin(sd[1])),az=CF[n]['az'],rot=float(rot),E=E.tolist())
        # imagen: hemisferio superior + 2.8° bajo el horizonte, 8192x2112
        im=np.clip(y,0,.985);
        if n=='manana': pass
        a=(im*255+np.random.RandomState(1).uniform(-.5,.5,im.shape)).round().clip(0,255).astype(np.uint8);Image.fromarray(a).save(f'data/sky_{n}.webp',quality=90,method=4);print(os.path.getsize(f'data/sky_{n}.webp')/1e6)
    json.dump(out,open('data/sky.json','w'))
def plants():
    import OpenEXR
if __name__=='__main__':
    for a in sys.argv[1:]: globals()[a]()

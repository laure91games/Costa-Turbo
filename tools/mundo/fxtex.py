import numpy as np,math,cv2
from numba import njit,prange
from PIL import Image
# ---- cáusticas por trazado de fotones (repetibles) ----
@njit(parallel=False,fastmath=True)
def caus(n,ph,W,dep):
    A=np.zeros((n,n));k=ph/n
    for j in range(ph):
        for i in range(ph):
            x=(i+.5)/ph;y=(j+.5)/ph;sx=0.;sy=0.
            for w in range(W.shape[0]):
                a=2*math.pi*(W[w,0]*x+W[w,1]*y)+W[w,3];c=math.cos(a)*W[w,2];sx+=c*W[w,0];sy+=c*W[w,1]
            u=(x+sx*dep)*n;v=(y+sy*dep)*n;iu=int(math.floor(u-.5));iv=int(math.floor(v-.5));fu=u-.5-iu;fv=v-.5-iv
            A[iv%n,iu%n]+=(1-fu)*(1-fv);A[iv%n,(iu+1)%n]+=fu*(1-fv);A[(iv+1)%n,iu%n]+=(1-fu)*fv;A[(iv+1)%n,(iu+1)%n]+=fu*fv
    return A/(k*k)
r=np.random.RandomState(4);W=[]
for i in range(34):
    m=3*3.2**(i/33);t=r.rand()*2*np.pi;nx,ny=round(m*math.cos(t)),round(m*math.sin(t))
    if nx==0 and ny==0: nx=3
    W.append((nx,ny,1/math.hypot(nx,ny)**1.9,r.rand()*6.28))
W=np.array(W);c=caus(512,2048,W,.0135);c=cv2.GaussianBlur(np.tile(c,(3,3)),(0,0),.7)[512:1024,512:1024];print('caus',c.min(),c.max(),np.percentile(c,[50,90,99]))
Image.fromarray((np.clip(c/6,0,1)**.5*255).astype(np.uint8)).save('data/caus.webp',quality=90,method=5)
# ---- salpicadura: 64 fotogramas de gotas balísticas ----
@njit(fastmath=True)
def sim(P,V,D,R,F,n,sub,out,shp):
    np.random.seed(5)
    for f in range(F):
        A=out[f]
        for k in range(P.shape[0]):
            x,y=P[k,0],P[k,1];r=R[k];w=D[k]
            for s in range(3): # estela de obturación
                t=s/3*.35/F;px=(x+V[k,0]*t)*n;py=(y+V[k,1]*t)*n;rr=r*n;e=int(math.ceil(rr*2.2))+1;ix=int(px);iy=int(py);g=w/3
                if ix<e or iy<e or ix>=n-e or iy>=n-e: continue
                for b in range(-e,e+1):
                    for a in range(-e,e+1):
                        q=((ix+a+.5-px)**2+(iy+b+.5-py)**2)/(rr*rr);A[iy+b,ix+a]+=g*math.exp(-q*1.4)
        for s in range(sub):
            dt=1./F/sub
            for k in range(P.shape[0]):
                x,y=P[k,0]*9,P[k,1]*9;tx=math.sin(y*1.7+k%7*.2+1.1*math.sin(x*1.3))*.5;ty=math.cos(x*1.9+1.2*math.sin(y*1.1))*.4;dr=.9+.0055/R[k]
                V[k,0]+=(tx*.10-V[k,0])*dr*dt;V[k,1]+=(-.02+ty*.08-V[k,1])*dr*dt-.62*dt*min(1.,R[k]*160);P[k,0]+=V[k,0]*dt;P[k,1]+=V[k,1]*dt;R[k]*=1+dt*(.55 if R[k]>.004 else .15);D[k]*=1-dt*1.05
def burst(seed,n=256,F=32):
    r=np.random.RandomState(seed);M=230;K=46;N=M*K;th=r.normal(0,.58,M);sp0=(.45+.75*r.rand(M)**1.6)*(1+.22*np.sin(th*7+seed));i=np.repeat(np.arange(M),K);u=np.tile(np.linspace(.12,1,K),M)+r.normal(0,.012,N)
    a=th[i]+r.normal(0,.020,N)*(1+u)+.10*np.sin(u*5+i);sp=sp0[i]*(.25+.95*u)*(1+r.normal(0,.03,N));base=.05*th[i]
    P=np.column_stack([.5+base+r.normal(0,.007,N),.17+r.normal(0,.007,N)]);V=np.column_stack([np.sin(a)*sp*1.35,np.cos(a)*sp*1.62]);big=r.rand(N)<.05
    R=np.where(big,r.uniform(.009,.020,N),np.where(r.rand(N)<.06,r.uniform(.0035,.0062,N),r.uniform(.0014,.0030,N)));D=np.where(big,.030,.55)*r.uniform(.35,1.25,N)*(1.15-.5*u)
    o=np.zeros((F,n,n));sim(P,V,D,R,F,n,6,o,0);return o
at=np.zeros((2048,2048,3),np.uint8)
for v in range(2):
    B=burst(3+v*8)
    for f in range(32):
        d=B[f][::-1];al=1-np.exp(-d*1.25);sh=np.exp(-np.cumsum(cv2.GaussianBlur(d,(0,0),3),0)*.028);e=np.minimum(1,np.minimum.reduce(np.broadcast_arrays(np.arange(256)[None]/14,np.arange(255,-1,-1)[None]/14,np.arange(256)[:,None]/14,np.arange(255,-1,-1)[:,None]/10)));k=f+32*v;y,x=k//8,k%8
        at[y*256:y*256+256,x*256:x*256+256]=np.stack([al*e*255,sh*255,(1-np.exp(-cv2.GaussianBlur(d,(0,0),7)*.8))*e*255],-1).astype(np.uint8)
Image.fromarray(at).save('data/splash.webp',quality=88,method=5);cv2.imwrite('tmp/splash.jpg',at[...,0][::2,::2])

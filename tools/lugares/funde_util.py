import numpy as np,math
from numba import njit
S=1844.;N=2048;_M={}
def mat(i):
    n,x,y,z,ya,pi,ro,s,sy=i[:9];c,k=math.cos,math.sin;Ry=np.array([[c(ya),0,k(ya)],[0,1,0],[-k(ya),0,c(ya)]]);Rx=np.array([[1,0,0],[0,c(pi),-k(pi)],[0,k(pi),c(pi)]]);Rz=np.array([[c(ro),-k(ro),0],[k(ro),c(ro),0],[0,0,1]]);return Ry@Rx@Rz@np.diag([s,s*sy,s*(i[9] if len(i)>9 else 1)]),np.array([x,y,z])
@njit(cache=True)
def ras(P,ix,Z,N,S):
    for t in range(len(ix)):
        a,b,c=P[ix[t,0]],P[ix[t,1]],P[ix[t,2]];ax,az=(a[0]/S+.5)*N-.5,(a[2]/S+.5)*N-.5;bx,bz=(b[0]/S+.5)*N-.5,(b[2]/S+.5)*N-.5;cx,cz=(c[0]/S+.5)*N-.5,(c[2]/S+.5)*N-.5
        x0=max(0,int(math.floor(min(ax,bx,cx))));x1=min(N-1,int(math.ceil(max(ax,bx,cx))));z0=max(0,int(math.floor(min(az,bz,cz))));z1=min(N-1,int(math.ceil(max(az,bz,cz))));D=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz)
        if abs(D)<1e-9:continue
        for j in range(z0,z1+1):
            for i in range(x0,x1+1):
                u=((bz-cz)*(i-cx)+(cx-bx)*(j-cz))/D;v=((cz-az)*(i-cx)+(ax-cx)*(j-cz))/D;w=1-u-v
                if u>=-.02 and v>=-.02 and w>=-.02:
                    y=u*a[1]+v*b[1]+w*c[1]
                    if y>Z[j,i]:Z[j,i]=y
def raster(L):
    Z=np.full((N,N),-99.)
    for i in L:
        if i[0] not in _M:
            d=np.load(f'/home/claude/geo/tmpn/tmp/{i[0]}.npz');_M[i[0]]=(d['p1'],d['ix1'].astype(np.int64))
        A,t=mat(i);p,ix=_M[i[0]];ras((p@A.T+t).astype(np.float64),ix,Z,N,S)
    return Z

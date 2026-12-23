import numpy as np,json,math,cv2,time
from numba import njit,prange
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf, map_coordinates
S=1844.;N=2048;C=json.load(open('tmp/course.json'))
r=np.random.RandomState(7);PERM=np.concatenate([r.permutation(256)]*2).astype(np.int64);GA=r.rand(256)*2*np.pi;GX,GY=np.cos(GA),np.sin(GA)
def pn(x,y):
    X=np.floor(x).astype(np.int64);Y=np.floor(y).astype(np.int64);a=x-X;b=y-Y;i=X&255;j=Y&255;u=a*a*a*(a*(a*6-15)+10);v=b*b*b*(b*(b*6-15)+10)
    g=lambda ii,jj,p,q:(lambda k:GX[k]*p+GY[k]*q)(PERM[PERM[ii&255]+(jj&255)])
    n0=g(i,j,a,b);n1=g(i+1,j,a-1,b);n2=g(i,j+1,a,b-1);n3=g(i+1,j+1,a-1,b-1);return (n0+(n1-n0)*u+((n2+(n3-n2)*u)-(n0+(n1-n0)*u))*v)*1.45
def fbm(x,y,o=5,g=.5):
    s=0;a=1.
    for k in range(o): s=s+a*pn(x*2**k+k*17.3,y*2**k+k*9.1);a*=g
    return s
def ridge(x,y,o=5):
    s=0;a=1.;w=1.
    for k in range(o):
        n=1-np.abs(pn(x*2.05**k+k*13.1,y*2.05**k+k*7.7))*1.6;n=np.clip(n,0,1)**2*w;s=s+a*n;w=np.clip(n*1.6,0,1);a*=.5
    return s
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
lerp=lambda a,b,t:a+(b-a)*t
ax=((np.arange(N)+.5)/N-.5)*S;x,z=np.meshgrid(ax,ax)
td=cKDTree(np.column_stack([C['x'],C['z']])).query(np.column_stack([x.ravel(),z.ravel()]),workers=2)[0].reshape(N,N)
w1=pn(x/95+3,z/95);w2=pn(x/95,z/95+9);w3=pn(x/31,z/31+4);w4=pn(x/31+7,z/31);w5=pn(x/12,z/12+4)
X=x+w1*26+w3*9;Z=z+w2*26+w4*9
BL=[[40,130,150],[-70,-235,72],[245,-215,105],[500,150,150],[-330,-90,95],[-560,150,120],[-215,150,70],[110,-560,60],[-330,-420,60],[430,-120,55],[190,95,80],[-560,-330,75],[560,-420,90]]
s=np.full((N,N),-70.)
for bx,bz,br in BL: s=np.maximum(s,(br-np.hypot(X-bx,(Z-bz)*1.08))*.62)
s=np.maximum(s,(Z-(392+46*np.sin(x/190)+26*pn(x/130,x*0+5)))*.62)
s=np.minimum(s,(td-(27+13*w1+5*w3+2.5*w5))*.85)
beach=np.exp(-(((x-10)/170)**2+((z-400)/130)**2))+np.exp(-(((x+20)/70)**2+((z-20)/60)**2))*.8+np.exp(-(((x+250)/60)**2+((z+60)/60)**2))*.7
cl=ss(-.30,.10,pn(x/210+11,z/210)+.16-beach*1.1)
HH=17+19*(pn(x/120,z/120+20)*.5+.5)
hb=np.where(s<0,np.maximum(s*.24,-26),.07*s+np.maximum(0,s-13)*.5)
hc=np.where(s<0,s*.8-3*np.minimum(1,-s/2),HH*(1-np.exp(-np.maximum(s,0)/3.4))+.30*s)
h=lerp(hb,hc,cl)
land=np.clip(s/14,0,1);R=ridge(x/210+5,z/210,6)
h+=np.where(s>0,(R-.55)*land*(6+10*cl+np.minimum(s,130)*.42)+fbm(x/55,z/55,4)*land*4,0)
main=ss(430,900,z);h+=np.where(s>0,main*(34+92*ridge(x/420+2,z/420+8,5))*ss(15,130,s),0)
sea=s<=0
h=np.where(sea,h+fbm(x/21,z/21,4)*np.minimum(2.2,-s*.12),np.maximum(h,.05*np.minimum(s,8)+.02))
h=np.maximum(h,-27+pn(x/40,z/40)*2)
@njit(fastmath=True)
def erode(H,mask,n,seed,cap=3.2,dep=.28,ero=.34,evap=.018,inert=.06):
    np.random.seed(seed);N=H.shape[0]
    for _ in range(n):
        px=np.random.rand()*(N-4)+2;py=np.random.rand()*(N-4)+2
        if H[int(py),int(px)]<3.:continue
        dx=0.;dy=0.;v=1.;w=1.;sed=0.
        for it in range(90):
            i=int(px);j=int(py)
            if i<2 or j<2 or i>N-4 or j>N-4:break
            u=px-i;q=py-j;a=H[j,i];b=H[j,i+1];c=H[j+1,i];d=H[j+1,i+1];gx=(b-a)*(1-q)+(d-c)*q;gy=(c-a)*(1-u)+(d-b)*u;h0=a*(1-u)*(1-q)+b*u*(1-q)+c*(1-u)*q+d*u*q
            dx=dx*inert-gx*(1-inert);dy=dy*inert-gy*(1-inert);l=math.sqrt(dx*dx+dy*dy)
            if l<1e-6:break
            dx/=l;dy/=l;nx=px+dx;ny=py+dy;ii=int(nx);jj=int(ny)
            if ii<2 or jj<2 or ii>N-4 or jj>N-4:break
            uu=nx-ii;qq=ny-jj;h1=H[jj,ii]*(1-uu)*(1-qq)+H[jj,ii+1]*uu*(1-qq)+H[jj+1,ii]*(1-uu)*qq+H[jj+1,ii+1]*uu*qq;dh=h1-h0
            if h1<1.2:break
            cc=max(-dh,.012)*v*w*cap
            if sed>cc or dh>0:
                am=min(dh,sed) if dh>0 else (sed-cc)*dep
                sed-=am;H[j,i]+=am*(1-u)*(1-q);H[j,i+1]+=am*u*(1-q);H[j+1,i]+=am*(1-u)*q;H[j+1,i+1]+=am*u*q
            else:
                am=min((cc-sed)*ero,-dh)
                for ry in range(-2,3):
                    for rx in range(-2,3):
                        k=max(0.,2.6-math.sqrt(rx*rx+ry*ry))/21.5;H[j+ry,i+rx]-=am*k*mask[j+ry,i+rx]
                sed+=am
            v=math.sqrt(max(.01,v*v-dh*1.2));v=min(v,5.);w*=1-evap;px=nx;py=ny
t=time.time();H=h.astype(np.float64);mk=np.clip((H-1.5)/6,0,1);erode(H,mk,900000,3);H=np.where(sea,h,np.maximum(H,.02));print('erosion',time.time()-t)
n2=400;fx=(np.arange(n2)/(n2-1)-.5)*18000;fz=836+np.arange(n2)/(n2-1)*9000;FX,FZ=np.meshgrid(fx,fz);v=(FZ-836)/9000
wx=FX+fbm(FX/2600,FZ/2600,3)*700;wz=FZ+fbm(FX/2600+7,FZ/2600+3,3)*700;FH=(ridge(wx/3400+1,wz/3400+4,7)-.35)*(300+780*ss(0,.55,v))+80+240*ss(0,.35,v)+90*np.exp(-((FX/4000)**2));FH-=np.maximum(0,np.abs(FX)-3800)*.12*(1-.4*v)
FH=np.maximum(FH,-20).astype(np.float64);erode(FH,np.clip((FH-4)/20,0,1)*4.,260000,9,cap=9.,ero=.42);FH=gf(FH,.6);e=ss(0,.05,v);FH=FH*e+(1-e)*gf(H[-8:].mean(0),20)[np.clip(((fx/S+.5)*N).astype(int),0,N-1)][None]*.9
@njit(fastmath=True)
def thermal(H,tal,it,lo):
    N=H.shape[0]
    for _ in range(it):
        for j in range(1,N-1):
            for i in range(1,N-1):
                a=H[j,i]
                if a<lo:continue
                m=0.;bj=j;bi=i
                for dj,di,d in((-1,0,1.),(1,0,1.),(0,-1,1.),(0,1,1.),(-1,-1,1.414),(1,1,1.414),(-1,1,1.414),(1,-1,1.414)):
                    q=(a-H[j+dj,i+di])/d-tal[j,i]
                    if q>m:m=q;bj=j+dj;bi=i+di
                if m>0:H[j,i]-=m*.24;H[bj,bi]+=m*.24
c0=S/N;tal=(1.05+.75*np.clip(pn(x/140+3,z/140+1)*.5+.5,0,1))*c0;H2=gf(H,1.6);k=ss(18,40,H)[...];H=H*(1-k*.75)+H2*k*.75;thermal(H,tal,110,16.);kk=ss(16,34,H);sg=np.hypot(*np.gradient(gf(H,2),S/N));kk2=kk*ss(.35,.95,sg);H+=kk2*((ridge(x/62+w1*.4,z/62+w2*.4,5)-.62)*11+(ridge(x/21,z/21,4)-.6)*3.2+fbm(x/9,z/9,3)*.9);tt=H/7.5+w1*1.1+w3*.35;fl=np.floor(tt);H+=kk2*.55*((fl+ss(.15,.8,tt-fl))-tt)*7.5;erode(H,np.clip((H-14)/10,0,1)*1.15,900000,21,cap=3.6,ero=.42);print('termica',H.max())
np.savez('tmp/terr.npz',F=FH.astype(np.float32),h=H.astype(np.float32),td=td.astype(np.float32),cl=cl.astype(np.float32),s=s.astype(np.float32))
gy,gx=np.gradient(H,S/N);n=np.stack([-gx,np.ones_like(gx),-gy],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);L=np.array([-.5,.6,-.6]);L/=np.linalg.norm(L);sh=np.clip(n@L,0,1)
im=np.stack([sh*.8]*3,-1);im[H<0]=np.stack([.5+H[H<0]/60,.35+H[H<0]/70,.1+H[H<0]*0],-1);im[td<3]=(0,0,1);cv2.imwrite('tmp/terr.jpg',(np.clip(im,0,1)*255)[::2,::2]);print(H.max(),H.min())

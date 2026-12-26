# Costa de una pieza: funde el terreno y todas las rocas escaneadas en una sola malla cerrada, sin cantos cortados ni placas al aire,
# con fracturas donde no llega el escaneo, oclusión horneada y el color de los escaneos vértice a vértice
import numpy as np,json,math,cv2,sys,time,os
from numba import njit,prange
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt,label,binary_dilation
from scipy.spatial import cKDTree
from skimage import measure
from PIL import Image
sys.path.insert(0,'/home/claude/geo')
K=sys.argv[1];S=1844.;N=2048;vx=.25;Y0=-3.5
CF={'ner':dict(w='tmpn/tmp/world.npz',t='tmpn/tmp/terr.npz',i='tmpn/tmp/inst.json',nom='nerja')}.get(K) or dict(w=f'out/world_{K}.npz',t=f'out/terr_{K}.npz',i=f'out/inst_{K}.json',nom={'san':'santander','don':'donostia','vig':'vigo'}[K])
w=np.load(CF['w']);q=np.load(CF['t']);T0=q['h'].astype(np.float32);T=w['T'].astype(np.float32);Z=w['Z'].astype(np.float32);td=w['td'];d=q['d'];I=json.load(open(CF['i']))
def mat(i):
    n,x,y,z,ya,pi,ro,s,sy=i[:9];c,k=math.cos,math.sin;Ry=np.array([[c(ya),0,k(ya)],[0,1,0],[-k(ya),0,c(ya)]]);Rx=np.array([[1,0,0],[0,c(pi),-k(pi)],[0,k(pi),c(pi)]]);Rz=np.array([[c(ro),-k(ro),0],[k(ro),c(ro),0],[0,0,1]]);return Ry@Rx@Rz@np.diag([s,s*sy,s*(i[9] if len(i)>9 else 1)]),np.array([x,y,z])
ax=((np.arange(N)+.5)/N-.5)*S;X,Z_=np.meshgrid(ax,ax);dx=S/N
# ---------- dónde se funde ----------
su=cv2.imread(f"out/suelo_{K}.webp")[::-1];casa=cv2.distanceTransform(((su[...,1]>200)&(su[...,2]>200)).astype(np.uint8)^1,cv2.DIST_L2,5)*dx;arena=(su[...,0]>120)&(su[...,1]<120)
prot=np.zeros((N,N),np.uint8)
from comun import px
if K=='ner':
    import ner_det as nd
    from shapely.geometry import Polygon,LineString
    from shapely.ops import unary_union
    P=[LineString(a).buffer(w_*.5+.12) for a,w_ in nd.SENDAS]+[LineString([p[:2] for p in nd.PASEO]).buffer(2.4)]+[p.buffer(-1.6) for p in nd.ARENA.values()]
    for p in P:
        for g in(p.geoms if hasattr(p,'geoms') else [p]):
            if not g.is_empty:cv2.fillPoly(prot,[px(np.array(g.exterior.coords),N)],255,cv2.LINE_8,4)
gz,gx=np.gradient(gf(T,1.2),dx);pend=np.hypot(gx,gz);roc=(Z>T-.6)&(Z>-2.6);emp=(pend>.62)&(T>.6)&(d<130)
if K!='ner':   # en el norte la orilla sin arena es toda de roca: plataforma y pie de los cortados
    pav=(su[...,1]>110)|(su[...,2]>110);lla=(d>-6)&(d<30)&(T<6.5)&(T>-2.6)&(q['dl']>10.5)&(q['pl']<.05)&~pav&(cv2.distanceTransform((q['pl']<.3).astype(np.uint8),cv2.DIST_L2,5)*dx>7)
    if K=='don':lla&=~(((np.abs(X+532)<100)&(np.abs(Z_-190)<78))|((X<-600)&(X>-815)&(Z_<140)&(Z_>-40)))
    if K=='vig':emp&=(d<17)&(pend>.85);lla&=cv2.dilate(q['mu'].astype(np.uint8),np.ones((9,9),np.uint8))==0
    roc|=lla
    emp&=q['dm']>7;emp&=(gf(q['bosq'].astype(np.float32),2.)<.45)|(pend>1.05);roc&=q['dm']>3.2
m=(roc|emp)&(d<150)&(d>-14)&(td<640);m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)))
m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
if K=='ner':
    m[(X>700)]=0;tl=np.zeros((N,N),np.uint8);cv2.fillPoly(tl,[px(np.array(Polygon([(33,249),(30,246),(8,246),(-22,245),(-46,247),(-52,262),(-20,268),(2,266),(24,262),(34,256)]).buffer(1.5).exterior.coords),N)],1,cv2.LINE_8,4);m|=tl
lib=(prot>0)|(casa<1.2)
if K!='ner':lib|=arena
m[lib]=0
B=8;m[:B]=0;m[-B:]=0;m[:,:B]=0;m[:,-B:]=0
di=cv2.distanceTransform(m,cv2.DIST_L2,5)*dx;pe=np.clip((di-.4)/2.6,0,1);pe=(pe*pe*(3-2*pe)).astype(np.float32);print(K,'zona fundida',int(m.sum()*dx*dx),'m2')
# ---------- piezas: puntos de su superficie y color del escaneo ----------
D='/home/claude/costa-turbo/data/';TONO=dict(mountainside=[.188,.144,.102],rock_face_01=[.159,.122,.087],rock_face_02=[.258,.198,.127],namaqualand_cliff_01=[.216,.168,.12],namaqualand_cliff_02=[.287,.223,.159],coastal_cliff_02=[.235,.195,.133],coast_land_rocks_02=[.136,.098,.061],coast_land_rocks_03=[.127,.093,.06],boulder_01=[.238,.165,.109],namaqualand_boulder_02=[.159,.112,.074])
M={}
for n in sorted({i[0] for i in I}):
    e=dict(np.load(f'tmpn/tmp/{n}.npz'));b=n.split('~')[0];im=np.asarray(Image.open(D+b+'_d.webp').convert('RGB').resize((1024,1024),Image.BOX)).astype(np.float32)/255;im=im**2.2;uv=e['uv0'];col=im[np.clip(((1-uv[:,1])*1024).astype(int),0,1023),np.clip((uv[:,0]*1024).astype(int),0,1023)];col2=im[np.clip((uv[:,1]*1024).astype(int),0,1023),np.clip((uv[:,0]*1024).astype(int),0,1023)];tn=np.array(TONO.get(b,[.2,.16,.11]));e['col']=col/tn;e['r']=float(np.linalg.norm(e['p0'],axis=1).max());M[n]=e
    M[n]['colB']=col2/tn
def seno(n):return n.split('~')[0] in('boulder_01','namaqualand_boulder_02')
fund=[];sueltas=[]
for i in I:
    a,b=int((i[1]/S+.5)*N),int((i[3]/S+.5)*N);den=0<=a<N and 0<=b<N;R=M[i[0]]['r']*i[7]
    pq=seno(i[0]) and R<1.75
    if den and m[max(0,b-1):b+2,max(0,a-1):a+2].any() and not pq:fund.append(i)
    elif den and m[b,a] and pq:sueltas.append(i)
    else:sueltas.append(i)
print('piezas fundidas',len(fund),'sueltas',len(sueltas))
G=[]
for i in fund:A,t=mat(i);G.append((M[i[0]]['p0']@A.T+t,M[i[0]]['ix0'].astype(np.int64),i[0]))
CB=np.array([[g[0].min(0),g[0].max(0)] for g in G]) if G else np.zeros((0,2,3))
@njit(cache=True)
def marca(P,ix,V,ox,oy,oz,h):
    nx,ny,nz=V.shape
    for t in range(len(ix)):
        a,b,c=P[ix[t,0]],P[ix[t,1]],P[ix[t,2]];e1=np.sqrt(((b-a)**2).sum());e2=np.sqrt(((c-a)**2).sum());e3=np.sqrt(((c-b)**2).sum());n=int(max(e1,e2,e3)/(h*.6))+1
        if n>400:continue
        for i in range(n+1):
            for j in range(n+1-i):
                u,v=i/n,j/n;x=a[0]+(b[0]-a[0])*u+(c[0]-a[0])*v;y=a[1]+(b[1]-a[1])*u+(c[1]-a[1])*v;z=a[2]+(b[2]-a[2])*u+(c[2]-a[2])*v;k=int(np.floor((x-ox)/h));l=int(np.floor((y-oy)/h));o=int(np.floor((z-oz)/h))
                if 0<=k<nx and 0<=l<ny and 0<=o<nz:V[k,l,o]=1
@njit(cache=True)
def aire(Sh,H,oy,h):
    # aire de verdad: lo que se alcanza desde arriba sin atravesar roca ni terreno
    nx,ny,nz=Sh.shape;A=np.zeros(Sh.shape,np.uint8);st=np.empty((nx*ny*nz//2+16,3),np.int32);n=0
    for i in range(nx):
        for k in range(nz):A[i,ny-1,k]=1;st[n]=(i,ny-1,k);n+=1
    while n>0:
        n-=1;i,j,k=st[n]
        for d_ in range(6):
            a=i+(1 if d_==0 else -1 if d_==1 else 0);b=j+(1 if d_==2 else -1 if d_==3 else 0);c=k+(1 if d_==4 else -1 if d_==5 else 0)
            if a<0 or b<0 or c<0 or a>=nx or b>=ny or c>=nz or A[a,b,c] or Sh[a,b,c] or oy+(b+.5)*h<H[a,c]:continue
            A[a,b,c]=1;st[n]=(a,b,c);n+=1
    return A
@njit(cache=True)
def hsh(i,j,k,s):
    v=(i*374761393+j*668265263+k*1274126177+s*974634777)&0xffffffff;v=((v^(v>>13))*1103515245)&0xffffffff;return ((v^(v>>16))&0xffffff)/16777216.
@njit(parallel=True,cache=True)
def fract(P,f,sd):
    # bloques: cada celda es un plano con su inclinación; grieta entre celdas
    o=np.empty(len(P));gr=np.empty(len(P))
    for n in prange(len(P)):
        x,y,z=P[n,0]*f,P[n,1]*f*1.35,P[n,2]*f;i,j,k=int(np.floor(x)),int(np.floor(y)),int(np.floor(z));b1=9.;b2=9.;v=0.
        for a in range(-1,2):
            for b in range(-1,2):
                for c in range(-1,2):
                    I_,J,K_=i+a,j+b,k+c;qx=I_+hsh(I_,J,K_,sd)-x;qy=J+hsh(I_,J,K_,sd+1)-y;qz=K_+hsh(I_,J,K_,sd+2)-z;d_=qx*qx+qy*qy+qz*qz
                    if d_<b1:b2=b1;b1=d_;v=(hsh(I_,J,K_,sd+3)-.5)+qx*(hsh(I_,J,K_,sd+4)-.5)*1.5+qy*(hsh(I_,J,K_,sd+5)-.2)*1.3+qz*(hsh(I_,J,K_,sd+6)-.5)*1.5
                    elif d_<b2:b2=d_
        o[n]=v;gr[n]=np.sqrt(b2)-np.sqrt(b1)
    return o,gr
@njit(parallel=True,cache=True)
def sombra(P,Nn,H,S,N,V,ox,oy,oz,h,R):
    o=np.empty(len(P),np.float32);nx,ny,nz=V.shape
    for n in prange(len(P)):
        s=0.;tt=0.
        for r in range(len(R)):
            dx_,dy,dz=R[r];c=dx_*Nn[n,0]+dy*Nn[n,1]+dz*Nn[n,2]
            if c<=.05:continue
            tt+=c;t=.35;hit=0.
            while t<16.:
                x,y,z=P[n,0]+Nn[n,0]*.22+dx_*t,P[n,1]+Nn[n,1]*.22+dy*t,P[n,2]+Nn[n,2]*.22+dz*t
                if t<4.:
                    i,j,k=int((x-ox)/h),int((y-oy)/h),int((z-oz)/h)
                    if 0<=i<nx and 0<=j<ny and 0<=k<nz:
                        if V[i,j,k]:hit=1.-t/9.;break
                else:
                    a,b=int((x/S+.5)*N),int((z/S+.5)*N)
                    if 0<=a<N and 0<=b<N and H[b,a]>y+.2:hit=1.-t/22.;break
                if y>34.:break
                t*=1.33;t+=.05
            s+=c*(1.-hit)
        o[n]=s/max(tt,1e-6)
    return o
@njit(cache=True)
def _mu(A,h,c):
    n=0
    for t in range(len(A)):
        a,b,d=A[t,0],A[t,1],A[t,2];ar=.5*np.sqrt(((b[1]-a[1])*(d[2]-a[2])-(b[2]-a[2])*(d[1]-a[1]))**2+((b[2]-a[2])*(d[0]-a[0])-(b[0]-a[0])*(d[2]-a[2]))**2+((b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]))**2);k=max(1,int(ar/(h*h)));k=min(k,4000)
        for i in range(k):
            if c is not None:
                u=(i+.5)/k;v=(i*.6180339887+.31*t)%1.;q=np.sqrt(u);x=1-q;y=q*(1-v);z=q*v
                for w in range(3):c[n,w]=a[w]*x+b[w]*y+d[w]*z
            n+=1
    return n
def muestra(A,h):
    A=A.astype(np.float64);n=_mu(A,h,None);c=np.empty((n,3));_mu(A,h,c);return c
ph=(1+5**.5)/2;RY=np.array([[math.cos(2*math.pi*i/ph)*math.sqrt(1-((2*i+1)/40-1)**2),(2*i+1)/40-1,math.sin(2*math.pi*i/ph)*math.sqrt(1-((2*i+1)/40-1)**2)] for i in range(40)])
bil=lambda A,x,z:cv2.remap(A,((x/S+.5)*N-.5).astype(np.float32),((z/S+.5)*N-.5).astype(np.float32),cv2.INTER_LINEAR)
def bi1(A,x,z):
    u=np.clip((x/S+.5)*N-.5,0,N-1.001);v=np.clip((z/S+.5)*N-.5,0,N-1.001);i=u.astype(int);j=v.astype(int);a=u-i;b=v-j;return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
TL=40.;PAD=3.;out=[];ti=time.time();solo=os.environ.get('SOLO');Zn=np.full((N,N),-99.,np.float32)
LIM=np.full((N,N),.85,np.float32);TOPE=np.full((N,N),99.,np.float32)
if K=='ner':
    q_=np.zeros((N,N),np.uint8)
    for p,_ in nd.LOMAS:cv2.fillPoly(q_,[px(np.array(p.buffer(3).exterior.coords),N)],255,cv2.LINE_8,4)
    LIM[q_>0]=.30;q_[:]=0;cv2.fillPoly(q_,[px(np.array(Polygon(nd.PLAZA).buffer(0).buffer(1.).exterior.coords),N)],255,cv2.LINE_8,4);TOPE[q_>0]=nd.YP-1.0
TB=T.copy();TB=np.where(m>0,np.maximum(T,T0-.15),T)   # el terreno de antes de vaciarlo bajo las rocas
Zt=np.where(m>0,np.maximum(TB,np.where(Z>-20,Z,-99)),T)
nT=int(S/TL)+1
for a in range(nT):
    for b in range(nT):
        x0,z0=-S/2+a*TL,-S/2+b*TL;i0,i1=int((x0/S+.5)*N),int(((x0+TL)/S+.5)*N)+1;j0,j1=int((z0/S+.5)*N),int(((z0+TL)/S+.5)*N)+1
        if not m[max(0,j0):j1,max(0,i0):i1].any():continue
        if solo:
            u=[float(v) for v in solo.split(',')]
            if not(x0+TL>u[0] and x0<u[1] and z0+TL>u[2] and z0<u[3]):continue
        ox,oz=x0-PAD,z0-PAD;n=int(round((TL+2*PAD)/vx));gx_=ox+(np.arange(n)+.5)*vx;gz_=oz+(np.arange(n)+.5)*vx;GX,GZ=np.meshgrid(gx_,gz_,indexing='ij')
        H=bil(TB,GX,GZ);W=bil(pe,GX,GZ);sel=[g for g,cb in zip(G,CB) if cb[1,0]>ox and cb[0,0]<ox+TL+2*PAD and cb[1,2]>oz and cb[0,2]<oz+TL+2*PAD]
        top=max([H.max()]+[g[0][:,1].max() for g in sel])+1.2;top=min(top,36);ny=int((top-Y0)/vx)+2;Sh=np.zeros((n,ny,n),np.uint8)
        for P,ix,_ in sel:marca(P,ix,Sh,ox,Y0,oz,vx)
        A=aire(Sh,H.astype(np.float64),Y0,vx)
        yy=Y0+(np.arange(ny)+.5)*vx;sol=np.ones((n,ny,n),bool);techo=np.maximum.accumulate((Sh>0)[:,::-1],1)[:,::-1]|(yy[None,:,None]<H[:,None,:]);fuera=edt(techo)*vx  # hondura desde fuera del volumen lleno
        lim=bil(LIM,GX,GZ)[:,None,:];cu_=(H+.12+15.*W**1.25)[:,None,:];baja=(yy[None,:,None]<cu_)&(yy[None,:,None]<bil(TOPE,GX,GZ)[:,None,:]);techo&=baja;fuera=np.minimum(fuera,edt(techo)*vx);sol=techo&~((A>0)&(fuera<lim));lb,nl=label(sol)
        if nl>1:
            base=np.unique(lb[:,0]);sol=np.isin(lb,base[base>0])
        # se cierran las rendijas de menos de un metro
        e_=edt(~sol)*vx<=.5;sol=edt(e_)*vx>.5+vx*.5;sol|=techo&~((A>0)&(fuera<lim));sol&=baja;ai,na=label(~sol);sol|=(ai>0)&(ai!=ai[0,-1,0])   # sin huecos encerrados
        F=gf(sol.astype(np.float32),.85)-.5
        if F.max()<0 or F.min()>0:continue
        v,f,nn,_=measure.marching_cubes(F,0.,spacing=(vx,vx,vx),gradient_direction='ascent');v=v+np.array([ox+vx/2,Y0+vx/2,oz+vx/2]);nn=-nn if (nn[:,1].mean()<0) else nn
        # color y cercanía del escaneo
        pc=[];cc=[]
        for P,ix,nm in sel:pc.append(P);cc.append(M[nm]['col'])
        tin=np.ones((len(v),3));lej=np.full(len(v),9.)
        if pc:
            pc=np.vstack(pc);cc=np.vstack(cc);dd,ii=cKDTree(pc).query(v,k=4,workers=2);w_=1/(dd+.05);tin=(cc[ii]*w_[...,None]).sum(1)/w_.sum(1)[:,None];lej=dd[:,0]
            # el detalle fino vuelve de los escaneos: cada vértice se pega a la superficie original más próxima
            mu=np.vstack([muestra(P[ix],.085) for P,ix,_ in sel]);u=(mu[:,0]>ox)&(mu[:,0]<ox+TL+2*PAD)&(mu[:,2]>oz)&(mu[:,2]<oz+TL+2*PAD);mu=mu[u]
            if len(mu)>100:
                de,ij=cKDTree(mu).query(v,k=3,distance_upper_bound=.55,workers=2);k_=np.isfinite(de[:,2]);dv=mu[ij[k_]].mean(1)-v[k_];an=(dv*nn[k_]).sum(1);tg_=dv-an[:,None]*nn[k_];f_=np.clip((.55-de[k_,0])/.25,0,1)*np.clip((bi1(pe,v[k_,0],v[k_,2])-.35)/.4,0,1);v[k_]+=(nn[k_]*an[:,None]+tg_*.35)*f_[:,None]*.92;lej[k_]=np.minimum(lej[k_],de[k_,0])
        fr=np.clip((lej-.35)/.8,0,1);we=bi1(pe,v[:,0],v[:,2]);em=np.clip((1.-nn[:,1]-.12)/.25,0,1)
        # fracturas donde el escaneo no llega, y algo menos donde sí
        nor=K!='ner';o1,g1=fract(v+np.sin(v[:,[2,0,1]]*.7)*(.10 if nor else .35),.30,11);o2,g2=fract(v+np.sin(v[:,[1,2,0]]*1.9)*(.05 if nor else .12),.95,37);amp=(.22+.78*fr)*we*np.clip((v[:,1]+2.5)/2,0,1)*(.62 if nor else 1.);dis=(o1*.95-.34*np.exp(-g1*11))*amp*(.35+.65*em)*(.22+.78*fr)+(o2*.27-.12*np.exp(-g2*10))*amp*(.45+.55*fr)
        v=v+nn*dis[:,None];v[:,1]-=(1-we)*.55;v[:,1]=np.minimum(v[:,1],bi1(TOPE,v[:,0],v[:,2])+.3)
        dentro=lambda q_:(q_[:,0]>=x0-1e-6)&(q_[:,0]<=x0+TL+1e-6)&(q_[:,2]>=z0-1e-6)&(q_[:,2]<=z0+TL+1e-6)
        # fuera de la zona o bien hondo no hace falta malla
        ce=v[f].mean(1);hh=bi1(TB,ce[:,0],ce[:,2]);wc=bi1(pe,ce[:,0],ce[:,2]);ok=(ce[:,0]>=x0)&(ce[:,0]<x0+TL)&(ce[:,2]>=z0)&(ce[:,2]<z0+TL)&(wc>.02)&(ce[:,1]>-3.1);f=f[ok]
        if len(f)<20:continue
        us,inv=np.unique(f,return_inverse=True);v=v[us];nn=nn[us];tin=tin[us];lej=lej[us];f=inv.reshape(f.shape).astype(np.uint32)
        out.append(dict(v=v.astype(np.float32),f=f,tin=tin.astype(np.float32),lej=lej.astype(np.float32),o=(ox,Y0,oz),k=(a,b)));np.save(f'/tmp/fv_{K}_{len(out)-1}.npy',np.packbits(sol));out[-1]['sh']=sol.shape
        # altura de la nueva superficie
        aa=((v[:,0]/S+.5)*N).astype(int);bb=((v[:,2]/S+.5)*N).astype(int);np.maximum.at(Zn,(bb,aa),v[:,1].astype(np.float32))
    if out and a%3==0:print('col',a,'piezas',len(out),'tris',sum(len(o['f']) for o in out)//1000,'k',round(time.time()-ti),'s',flush=True)
Hf=np.maximum(np.where(Zn>-50,Zn,-99),T)
for n_,o in enumerate(out):
    v,f=o['v'].astype(np.float64),o['f'].astype(np.int64);e=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);nn=np.zeros_like(v)
    for c_ in range(3):np.add.at(nn,f[:,c_],e)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    if n_==0 and np.mean(nn[:,1])<0:FL=True
    elif n_==0:FL=False
    if FL:nn=-nn;o['f']=o['f'][:,[0,2,1]]
    V=np.unpackbits(np.load(f'/tmp/fv_{K}_{n_}.npy'),count=int(np.prod(o['sh']))).reshape(o['sh']);o['ao']=sombra(v,nn,Hf.astype(np.float64),S,N,V,*o['o'],vx,RY);o['n']=nn.astype(np.float32);os.remove(f'/tmp/fv_{K}_{n_}.npy')
print('oclusión',round(time.time()-ti),'s')
import pickle;pickle.dump(dict(out=out,Zn=Zn,m=m,pe=pe,sueltas=sueltas,TB=TB),open(f'out/funde_{K}.pkl','wb'));print('tris',sum(len(o['f']) for o in out),'verts',sum(len(o['v']) for o in out))

# Madrid: relieve, muros del río, edificios, suelo, árboles y horizonte (misma salida que bilbao.py)
from ruta_m import *
import time,collections as co
from shapely import affinity as af
from scipy.spatial import cKDTree
from scipy.ndimage import label,binary_dilation,binary_fill_holes
from skimage import measure
k='mad';rs=np.random.RandomState(11);t0=time.time()
nx=lambda v:int(np.clip((v/S+.5)*N,0,N-1));B0=box(-S/2,-S/2,S/2,S/2)
R0=json.load(open('c_mad.json'));Q0=np.vstack([np.column_stack([R0['x'],R0['z']])]+[np.array(a) for a in R0['at']]);td=cKDTree(Q0).query(np.column_stack([X.ravel(),Z.ravel()]),workers=2)[0].reshape(N,N)
def ruido(f,s,o=4):
    r=np.random.RandomState(s);v=0;a=1.
    for i in range(o):
        m=int(np.ceil(S/f*2**i))+3;g=r.rand(m,m).astype(np.float32);v=v+a*(cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)-.5);a*=.5
    return v
n1,n2,n3=ruido(70,3),ruido(22,4),ruido(8,5,3)
zona=lambda P:Polygon(juego(utm(*np.array(P,float).T))).buffer(0)      # contorno en UTM a juego
# ---------- agua e islotes ----------
W=mascara();can=pinta([Polygon(tira(CANAL,CANH+5)).buffer(0)]+EST,N,1)>0;g_=gf(W.astype(np.float32),2.2)>.5;W=np.where(can,W,g_).astype(np.uint8)
is_=np.zeros((N,N),np.float32)                           # forma de los islotes, 1 en el centro
for s,o,l,h in ISL:
    m=np.abs(SX-s)<l;u=(SX-s)/(l/2);v=(LD-o)/(h*(1+.22*np.sin(SX/6.1+s)));f=1-(np.abs(u)**2.4+np.abs(v)**2.2);is_=np.where(m,np.maximum(is_,f),is_)
sgn=np.sign(np.median(LD[(np.abs(LD)<20)&(np.hypot(X-pr(1200,15)[0],Z-pr(1200,15)[1])<4)]));print('signo de la orilla derecha',sgn)
isl=is_>0;W=np.where(isl,0,W).astype(np.uint8)
d=(np.where(W>0,-cv2.distanceTransform(W,cv2.DIST_L2,5),cv2.distanceTransform(1-W,cv2.DIST_L2,5))*S/N).astype(np.float32);np.save('d_mad.npy',d)
# ---------- alturas y foto ----------
niv=lambda s:582.-4.*np.clip(s/2700.,-.6,1.8)
RX,RZ=real(X,Z);H0=msnm(RX,RZ,2.4)-niv(SX);OI,OM=fotoR(RX,RZ,.75)
sw=cv2.imread('mad/o_SW.png').astype(np.float32);e_,n_=E0-RX,N0+RZ;u_,v_=(e_-436300-.5).astype(np.float32),(4473400-n_-.5).astype(np.float32);m_=(u_>0)&(u_<1499)&(v_>0)&(v_<779)&~OM;OI=np.where(m_[...,None],cv2.remap(sw,u_,v_,cv2.INTER_LINEAR),OI);OM=OM|m_
OI=cv2.GaussianBlur(OI,(0,0),.8);Bl,Gr,Rd=[OI[...,i] for i in range(3)];tt=Bl+Gr+Rd+1;ex=(2*Gr-Rd-Bl)/tt;lum=tt/3
bosq=OM&(d>7)&(ex>.030)&(lum<98);bosq|=OM&(d>9)&(lum<58)&(ex>.004)&(Gr>=Bl-2);bosq&=~((Bl>Rd*1.25)&(ex<.03));bosq=cv2.morphologyEx(bosq.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0;verd=OM&(d>7)&(ex>.022)&(lum<170)
# ---------- muros del río, paseo llano y, detrás, el terreno de verdad ----------
hm=3.1;mu=(d>-2)&~binary_dilation(isl,iterations=6)
Hs=np.maximum(H0,hm);tierra=lerp(np.full((N,N),hm),Hs,ss(0,1,(d-16)/34));CEN=Polygon([estadio(a,b) for a,b in((-84,-70),(84,-70),(84,52),(-84,52))]);ce_=gf(pinta([CEN],N,1).astype(np.float32),5);tierra=lerp(tierra,np.full((N,N),5.2),ce_*(d>9))
fondo=-np.minimum(8.2,5.4+.40*-d)+n2*.3;T=np.where(d>0,tierra,np.minimum(fondo,-.05));C=[]
for c in measure.find_contours(np.where(mu,d,np.nan),0.):
    P_=np.column_stack([((c[:,1]+.5)/N-.5)*S,((c[:,0]+.5)/N-.5)*S])
    if len(P_)<8:continue
    ce_c=np.hypot(*(P_[0]-P_[-1]))<1.5;P_=gf(P_,(3.2,0),mode='wrap' if ce_c else 'nearest');P_=np.vstack([P_,P_[:1]]) if ce_c else P_
    l=LineString(P_).simplify(.16)
    if l.length>7:
        q=l.intersection(box(-S/2+3,-S/2+3,S/2-3,S/2-3))
        for g in(q.geoms if hasattr(q,'geoms') else [q]):
            if g.geom_type=='LineString' and g.length>7:C.append(g)
muros=[(l,hm,0) for l in C];print('muros',len(C),round(sum(l.length for l in C)),'m')
T=np.where(mu&(d>0)&(d<9),np.where(d<1.6,-3+d,hm),T);T=np.where((d<=0)&(d>-14)&~binary_dilation(isl,iterations=26),lerp(T,np.minimum(T,-3.2),ss(-14,-8,d)),T)
# islotes: orilla empinada y bien fuera del agua, para que se vean y no haya bajíos escondidos
T=np.where(isl,.12+1.25*(1-np.exp(-np.clip(d,0,None)/1.7))+n3*.14*np.clip(d,0,1),T);di_=cv2.distanceTransform((~isl).astype(np.uint8),cv2.DIST_L2,5)*S/N;T=np.where((~isl)&(di_<13)&(d<0),np.maximum(T,-.10-.42*di_-.02*di_**2),T)
T=np.maximum(T,-9);U=T;print('relieve',T.min().round(1),T.max().round(1),round(time.time()-t0,1))
I_=np.full((N,N),255,np.uint8);cv2.polylines(I_,[px(np.array(l.coords),N) for l in C],False,0,1,cv2.LINE_8,4);dm=cv2.distanceTransform(I_,cv2.DIST_L2,5)*S/N
# ---------- edificios: planta y altura del Ayuntamiento (colores del mapa de alturas) ----------
MANO=[Polygon([estadio(a,b) for a,b in((-92,-74),(92,-74),(92,95),(-92,95))]),zona([(439290,4474225),(439490,4474225),(439490,4474600),(439290,4474600)]),zona([(439255,4474060),(439415,4474060),(439415,4474228),(439255,4474228)]),Point(*juego(utm(439375,4473555))).buffer(40)]
CLA=np.array([(255,255,212),(254,227,145),(254,196,79),(254,153,41),(236,112,20),(204,76,2),(140,45,4)],float);RAN=[(4.,8),(9.5,13.5),(15,20),(21,27),(28,37),(41,70),(106,140)]
def vector(im,ex0,ny1):   # manchas de color a polígonos UTM
    a=im[...,::-1].astype(float);D=np.stack([np.abs(a-c).sum(-1) for c in CLA],-1);cl=np.where(D.min(-1)<40,D.argmin(-1)+1,0);R=[]
    lab=np.zeros(cl.shape,np.int32);n=0;cls=[0]
    for c in range(1,8):
        l,m=label(cl==c);ar=np.bincount(l.ravel());ok=np.where(ar>=14)[0];ok=ok[ok>0];mp=np.zeros(m+1,np.int32);mp[ok]=np.arange(len(ok))+n+1;lab=np.where(l>0,mp[l],lab);n+=len(ok);cls+=[c]*len(ok)
    # las líneas del borde se reparten entre las piezas vecinas
    ed=(np.abs(a-255).sum(-1)>26);from scipy.ndimage import distance_transform_edt as edt
    dd,ix=edt(lab==0,return_indices=True);lab=np.where((lab==0)&ed&(dd<2.6),lab[ix[0],ix[1]],lab)
    from scipy.ndimage import find_objects
    for i,sl in enumerate(find_objects(lab)):
        if sl is None:continue
        m=(lab[sl]==i+1).astype(np.uint8);m=cv2.copyMakeBorder(m,2,2,2,2,cv2.BORDER_CONSTANT);cs,_=cv2.findContours(cv2.resize(m,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        if not cs:continue
        c=max(cs,key=cv2.contourArea)
        if cv2.contourArea(c)/9<16:continue
        c=cv2.approxPolyDP(c,3.9,True)[:,0].astype(float)
        if len(c)<3:continue
        x=ex0+sl[1].start+(c[:,0]+.5)/3-2;y=ny1-(sl[0].start+(c[:,1]+.5)/3-2);R.append((cls[i+1],np.column_stack([x,y])))
    return R
BU=vector(cv2.imread('mad/e.png'),437800,4474960)+[b for b in vector(cv2.imread('mad/e_SW.png'),436300,4473400) if b[1][:,0].max()<437799];print('piezas de edificio',len(BU),co.Counter(b[0] for b in BU),round(time.time()-t0,1))
SUE=[];E=[];PG=[];Bm=lambda x,z:(abs(x)<S/2+380)&(abs(z)<S/2+380)
for cl,a0 in BU:
    a=juego(utm(a0[:,0],a0[:,1]));ce=a.mean(0);x,z=ce
    if not Bm(x,z):continue
    p=Polygon(a);p=p if p.is_valid else p.buffer(0)
    if p.geom_type!='Polygon':p=max(p.geoms,key=lambda g:g.area)
    if p.area<14:continue
    mr=np.array(p.minimum_rotated_rectangle.exterior.coords);w1,w2=sorted((np.hypot(*(mr[1]-mr[0])),np.hypot(*(mr[2]-mr[1]))))
    if w1<6.5 and w2>4.2*w1:continue
    if any(p.centroid.within(m) for m in MANO):continue
    den=abs(x)<S/2-4 and abs(z)<S/2-4;r1=rs.rand();h=RAN[cl-1][0]+(RAN[cl-1][1]-RAN[cl-1][0])*rs.rand();dt=td[nx(z),nx(x)] if den else math.hypot(max(0,abs(x)-S/2),max(0,abs(z)-S/2))+500
    if not den and abs(float(lado(x,z)))<HW+14:continue
    if (cl==1 and p.area<(45 if dt<300 else 160)) or (dt>300 and p.area<42) or (dt>560 and p.area<90) or (dt>760 and p.area<150):
        if dt>300 and den:SUE.append((p,h))
        continue
    if den:
        q=np.array(p.exterior.coords);wd=min(d[nx(b),nx(a_)] for a_,b in q)
        if wd<3.:
            p=p.buffer(-(3.4-wd)) if wd>-6 else None
            if p is None or p.is_empty or p.geom_type!='Polygon' or p.area<40:continue
        PG.append(p)
    p=p.buffer(.32,join_style=2);q=p.simplify(.55 if dt<350 else 1.3)
    if q.geom_type!='Polygon' or len(q.exterior.coords)>200:continue
    a=np.array(q.exterior.coords)[:-1]
    if not q.exterior.is_ccw:a=a[::-1]
    xx,zz=q.centroid.x,q.centroid.y
    if den:y=[T[nx(b),nx(a_)] for a_,b in a]+[T[nx(zz),nx(xx)]];yb=float(np.clip(np.median(y),1.5,None));y0=float(min(y))
    else:rx,rz=real(np.array([xx]),np.array([zz]));yb=y0=float(max(2.,(msnm(rx,rz,2.4)-niv(cerca((xx,zz))[0]))[0]))
    y0=min(max(y0,.5),yb)
    if yb-y0>13:continue
    rx,rz=real(xx,zz);ee,nn=E0-float(rx),N0+float(rz);casco=(ee>439230 and nn>4473300) or (ee>438800 and nn>4473560)      # el Madrid viejo, al este del río
    nav=cl<=2 and p.area>1500;est=7 if nav else 1 if casco and (r1<.86) else (1 if r1<.16 else 0) if cl>=2 else 2;tej=1 if len(a)==4 and h<19 and q.area<900 and est in(1,2,0) and rs.rand()<(.95 if casco else .4) else 0
    if cl>=6 and p.area>500 and rs.rand()<.3:est=4
    E.append((a,y0,yb,float(h),est,rs.randint(0,256),tej))
# las piezas menudas de las manzanas lejanas se juntan y se vuelven a partir en casas
def corta(p,a0,b0):
    m=p.minimum_rotated_rectangle;C_=np.array(m.exterior.coords)[:4];e1,e2=C_[1]-C_[0],C_[2]-C_[1]
    if np.linalg.norm(e1)<np.linalg.norm(e2):e1,e2=e2,e1
    L1,L2=np.linalg.norm(e1),np.linalg.norm(e2);e1/=L1;e2/=L2;o=min(C_,key=lambda q:q@e1+q@e2);nb=max(1,round(L2/b0));na=max(1,round(L1/a0));R=[]
    for j in range(nb):
        for i in range(na):
            u0,u1=i*L1/na,(i+1)*L1/na;q=Polygon([o+e1*u0+e2*(j*L2/nb),o+e1*u1+e2*(j*L2/nb),o+e1*u1+e2*((j+1)*L2/nb),o+e1*u0+e2*((j+1)*L2/nb)]).intersection(p);R+=[g for g in(q.geoms if hasattr(q,'geoms') else [q]) if g.geom_type=='Polygon' and g.area>38]
    return R
U_=unary_union([p.buffer(1.0,join_style=2) for p,_ in SUE]).buffer(-.9,join_style=2);ns=0
for g in(U_.geoms if hasattr(U_,'geoms') else [U_]):
    if g.area<70:continue
    for q in corta(Polygon(g.exterior),15.,16.):
        q=q.simplify(1.2)
        if q.geom_type!='Polygon' or len(q.exterior.coords)>60:continue
        a=np.array(q.exterior.coords)[:-1];a=a if q.exterior.is_ccw else a[::-1];xx,zz=q.centroid.x,q.centroid.y;y=[T[nx(b),nx(a_)] for a_,b in a];yb=float(np.clip(np.median(y),1.5,None));y0=min(max(float(min(y)),.5),yb);h=float(rs.choice([11.5,13.,14.5,16.,17.5]));rx,rz=real(xx,zz);casco=E0-float(rx)>438800;E.append((a,y0,yb,h,1 if casco else 0,rs.randint(0,256),1 if len(a)==4 else 0));PG.append(q);ns+=1
for zz in np.arange(-S/2+20,S/2-20,27.):      # esquina sin mapa: manzanas de relleno
    for xx in np.arange(-S/2+20,S/2-20,24.):
        if OM[nx(zz),nx(xx)] or rs.rand()<.22:continue
        q=af.rotate(box(xx-9,zz-7,xx+9,zz+7),-25+rs.uniform(-4,4));a=np.array(q.exterior.coords)[:-1];a=a if q.exterior.is_ccw else a[::-1];yb=float(max(1.5,T[nx(zz),nx(xx)]));E.append((a,yb-1,yb,float(rs.choice([10.,13.,16.,19.])),0,rs.randint(0,256),0));PG.append(q)
print('menudas',len(SUE),'→',ns,'edificios',len(E),'vértices',sum(len(e[0]) for e in E),co.Counter(e[4] for e in E),'tejados',sum(e[6] for e in E),round(time.time()-t0,1))
# ---------- suelo: por el color de la foto ----------
ed=pinta(PG);nov=OM&~bosq&~verd&(ed==0)&(d>3);sat=(np.maximum.reduce([Bl,Gr,Rd])-np.minimum.reduce([Bl,Gr,Rd]));gris=nov&(Rd-Bl<16)&(np.abs(ex)<.03);asf=np.where(gris&(lum<118),255,0).astype(np.uint8);pav=np.where(gris,255,0).astype(np.uint8);are=np.where(nov&(Rd-Bl>=24)&(lum>112),170,0).astype(np.uint8)
K3=np.ones((3,3),np.uint8);asf=cv2.morphologyEx(cv2.medianBlur(asf,7),cv2.MORPH_CLOSE,K3);pav=cv2.morphologyEx(cv2.medianBlur(pav,5),cv2.MORPH_CLOSE,K3);are=cv2.medianBlur(are,7);zona_=cv2.dilate(ed,np.ones((13,13),np.uint8));pav[(zona_>0)&~verd&(are==0)]=255;pav[(d>0)&(d<11)&mu]=255;asf[d<11]=0;are[d<11]=0;pav[(ce_>.5)]=255;asf[ce_>.5]=0;pav[isl]=0;are[isl]=0
GG=np.dstack([are,pav,asf]);GG=cv2.GaussianBlur(GG,(0,0),.8);GG[ed>0]=(0,255,255);GG[T<-2.5]=(0,0,0);cv2.imwrite(f'out/suelo_{k}.webp',GG[::-1],[cv2.IMWRITE_WEBP_QUALITY,80])
np.savez(f'out/terr_{k}.npz',dm=dm.astype(np.float32),h=T.astype(np.float32),U=U.astype(np.float32),td=td.astype(np.float32),d=d,pl=np.zeros((N,N),np.float32),bosq=bosq)
# ---------- árboles ----------
A=[];noes=pinta(MANO,N,1)>0;libre=(ed==0)&(d>4.6)&(dm>5.5)&~noes&(asf<120)
def siembra(m,sep,tipo,mx,pri=None):
    can=np.argwhere(m);rs.shuffle(can)
    if pri is not None:can=can[np.argsort(pri[can[:,0],can[:,1]],kind='stable')]
    gr=np.zeros((N,N),bool);n=0
    for j,i in can:
        if n>=mx:break
        if gr[j,i]:continue
        r=max(1,int(round(sep/S*N*(.8+.45*rs.rand()))));gr[max(0,j-r):j+r+1,max(0,i-r):i+r+1]=1;A.append((ax[i]+rs.uniform(-.4,.4),ax[j]+rs.uniform(-.4,.4),tipo));n+=1
    return n
pri=np.floor(td/60);na=siembra(bosq&libre&(td<240),4.6,0,2600,pri);nb=siembra(bosq&libre&(td>=240)&(td<1100),7.6,0,3300,pri);nc=siembra(bosq&libre&(td<190),3.4,2,900,pri)
ni=siembra(isl&(d>2.2),10.,1.5,20);nj=siembra(isl&(d>.5),1.35,2,520)
A=np.array(A);keep=[];T2=cKDTree(A[:,:2]);us=np.zeros(len(A),bool)
for i in range(len(A)):
    if us[i]:continue
    keep.append(i)
    for j in T2.query_ball_point(A[i,:2],3.0 if A[i,2]<1 else 1.1):us[j]=True
A=A[keep];A[A[:,2]==1.5,2]=5
for a in A:      # entre el puente del Rey y el de Segovia, la orilla del Campo del Moro lleva pinos jóvenes: que se vea el Palacio
    j,i=nx(a[1]),nx(a[0])
    if a[2]==0 and LD[j,i]<0 and d[j,i]<82 and REY-160<SX[j,i]<SEG+40:a[2]=5
print('árboles',na,nb,nc,'islotes',ni,nj,'quedan',len(A),co.Counter(A[:,2].astype(int).tolist()))
# ---------- horizonte ----------
n=561;w,z0,dd,fk=14000,-7000,14000,2;fx=(np.arange(n)/(n-1)-.5)*w;fz=z0+np.arange(n)/(n-1)*dd;FX,FZ=np.meshgrid(fx,fz);bd=np.maximum(np.abs(FX),np.abs(FZ));rx,rz=real(FX,FZ);sf=SE[cKDTree(EJE).query(np.column_stack([FX.ravel(),FZ.ravel()]))[1]].reshape(n,n);HF=msnm(rx,rz,1.)-niv(sf);HF=np.maximum(HF,3.6)
def cauce(P,a,H):
    P=np.array(P,float);q=np.full(H.shape,1e9)
    for u_,v_ in zip(P[:-1],P[1:]):v=v_-u_;t=np.clip(((FX-u_[0])*v[0]+(FZ-u_[1])*v[1])/(v@v),0,1);q=np.minimum(q,np.hypot(FX-u_[0]-v[0]*t,FZ-u_[1]-v[1]*t))
    return np.where(q<a,-30,np.where(q<a+90,np.minimum(H,np.maximum(3.0,(q-a)*.25)),H))
HF=cauce(EJE[::6][np.abs(EJE[::6]).max(1)>S/2-40][EJE[::6][np.abs(EJE[::6]).max(1)>S/2-40][:,1]>0],56,HF);m=EJE[np.abs(EJE).max(1)>S/2-40];m=m[m[:,1]<0];HF=cauce(np.vstack([m[::6],m[-1:]]),56,HF)
# la sierra de Guadarrama cierra el horizonte por el noroeste, en su sitio y con su altura aparente
az_=np.arctan2(*des(np.stack([FX,FZ],-1)).transpose(2,0,1));brj=np.degrees(-az_)       # rumbo real: 0 norte, positivo al este
r=np.random.RandomState(9);cu=np.interp(brj,np.linspace(-180,180,361),gf(r.rand(361),2.2,mode='wrap')*1.9-.45+.35*(gf(r.rand(361),.8,mode='wrap')-.5));sie=ss(-82,-52,brj)*ss(38,10,brj)*(150+130*np.clip(cu,0,1.4))*ss(5000,6100,np.hypot(FX,FZ))*ss(7000,6500,bd)
HF=np.maximum(HF*ss(7000,5600,bd)+3*(1-ss(7000,5600,bd)),sie)
F=HF;F0=F.copy();F=np.where(bd>6500,lerp(F,-30,ss(6600,6980,bd)),F);F=np.where(bd<S/2+13,-45,F);m=(bd<S/2+60)&(bd>S/2-60);cx,cz=np.clip(FX,-S/2+6,S/2-6),np.clip(FZ,-S/2+6,S/2-6);Tb=mc(T,[(cz/S+.5)*N-.5,(cx/S+.5)*N-.5],order=1,mode='nearest');F=np.where(m,np.where(Tb>.5,np.where(bd<S/2+3,Tb-.9,np.maximum(F0,1.4)),np.where(Tb<-.5,np.where(F0>1.5,F,-30),-.6)),F);print('horizonte',F.max().round())
qz=lambda a:np.round(np.asarray(a)*10).astype(np.int16)
np.savez(f'out/ciu_{k}.npz',Hv=np.zeros((0,2),np.int16),Hn=np.zeros(0,np.uint16),Ev=qz(np.concatenate([e[0] for e in E])),En=np.array([len(e[0]) for e in E],np.uint8),Eh=np.array([[round(e[1]*10),round(e[2]*10),round(e[3]*10),e[4],e[5],e[6]] for e in E],np.int16),Wv=qz(np.concatenate([np.array(l.coords) for l,_,_ in muros])),Wn=np.array([len(l.coords) for l,_,_ in muros],np.uint16),Wh=np.array([[round(h*10),t] for _,h,t in muros],np.int16).reshape(-1,2),Tr=np.column_stack([qz(A[:,0]),qz(A[:,1]),A[:,2].astype(np.int16)]),F=F.astype(np.float32),Fm=np.array([w,z0,dd,fk],float))
gy,gx=np.gradient(T,S/N);L=np.clip((gx*.5-gy*.4+1)/np.sqrt(1+gx**2+gy**2),0,1.4);im=GG.astype(np.float32)[...,[0,1,2]]*.45+np.where(verd|bosq,1,0)[...,None]*np.array([30,90,30])+40;im=(im*L[...,None]).clip(0,255);im[T<0]=(120,80,30);im=im.astype(np.uint8)
for a_ in A:cv2.circle(im,(nx(a_[0]),nx(a_[1])),2 if a_[2]!=2 else 1,(40,190,60),-1)
for e in E:cv2.fillPoly(im,[px(e[0],N)],{0:(90,110,190),1:(140,190,230),2:(200,200,200),4:(255,200,0),7:(200,160,160)}[e[4]],cv2.LINE_AA,4);cv2.polylines(im,[px(e[0],N)],True,(40,40,40),1,cv2.LINE_AA,4)
for l,h,t in muros:cv2.polylines(im,[px(np.array(l.coords),N)],False,(0,0,255),2,cv2.LINE_AA,4)
cv2.imwrite(f'v_{k}.jpg',cv2.resize(im[::-1,::-1],(1500,1500),interpolation=cv2.INTER_AREA),[1,86]);print(round(time.time()-t0,1),'s')

# Santander y San Sebastián: relieve, muros, edificios, suelo, árboles y horizonte (mismo formato de salida que lugar.py)
from ortoN import *
import base,sys,time,collections as co
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
k=sys.argv[1];san=k=='san';c=LUG[k][0];D=carga(k);W=agua(k);EJ=base.EJES;d=sdf(k)[1];np.save(f'd_{k}.npy',d.astype(np.float32));R0=json.load(open(f'c_{k}.json'));rs=np.random.RandomState(5);t0=time.time()
td=cKDTree(np.column_stack([R0['x'],R0['z']])).query(np.column_stack([X.ravel(),Z.ravel()]),workers=2)[0].reshape(N,N)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t
nx=lambda v:int(np.clip((v/S+.5)*N,0,N-1));B0=box(-S/2,-S/2,S/2,S/2)
def ruido(f,s,o=4):
    r=np.random.RandomState(s);v=0;a=1.
    for i in range(o):
        m=int(np.ceil(S/f*2**i))+3;g=r.rand(m,m).astype(np.float32);v=v+a*(cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)-.5);a*=.5
    return v
n1,n2,n3=ruido(70,3),ruido(22,4),ruido(8,5,3);n5,n6=ruido(34,14,2),ruido(12,15,1)   # estos dos, sin detalle fino: en un cortado el ruido menudo abre agujeros
Xs,Zs=X,Z
if san:m=(X<-690)&(X>-945)&(Z>300)&(Z<540);Xs,Zs=np.where(m,X-62.,X),np.where(m,Z+8.,Z)   # el islote de Mouro se acerca 62 m para que entre en el mapa
H0=dem(k+'5',k,Xs,Zs,sg=.9);H0=np.where(np.isfinite(H0),H0,0)
# ---------- lo que dice la foto ----------
OI,OM=foto(k,Xs,Zs,.75);OI=cv2.GaussianBlur(OI,(0,0),.8);Bl,Gr,Rd=[OI[...,i] for i in range(3)];tt=Bl+Gr+Rd+1;ex=(2*Gr-Rd-Bl)/tt;lum=tt/3
bosq=OM&(d>5)&(ex>(.030 if san else .012))&(lum<(100 if san else 104));bosq&=~((Bl>Rd*1.35)&(ex<.02));bosq=cv2.morphologyEx(bosq.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0;verd=OM&(d>3)&(ex>.018)&(lum<170);BV=gf(bosq.astype(np.float32),2.5)
# ---------- arena y roca ----------
playas=[p for e in D['O'] if e[1].get('nat')=='beach' for p in polis(e,c)];pl=pinta([p.buffer(1.2) for p in playas]);pl[d<=0]=0
if san:   # la bajamar de la foto deja más arena; el plano ya marca la pleamar
    pass
pls=gf(pl.astype(np.float32)/255,1.1)
# ---------- cortados: el modelo de 5 m los redondea; donde hay roca a la vista vuelven a ser verticales ----------
k1=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25));hb=np.where(d>0,H0,0).astype(np.float32);lo_=gf(cv2.erode(hb,k1),5);hi_=gf(cv2.dilate(hb,k1),5);des=hi_-lo_;q=np.clip((H0-lo_)/np.maximum(des,.5),0,1);ce_=.46+n5*.30+n6*.22;tq=ss(-.17,.17,q-ce_);capa=(lo_+des*tq+X*.10+Z*.05+n5*1.2)/3.3;ca_=capa-np.floor(capa);rep=np.clip(tq+(ss(.30,.86,ca_)-ca_)*3.3/np.maximum(des,3.3)*.75,0,1)*(tq>.02)
esq=ss(5.0,8.5,des)*ss(75,45,d)*ss(1,4,d)*(1-ss(.45,.8,BV))*(1-pls);H1=lerp(H0,lo_+des*np.clip(rep,0,1),esq*.92);print(k,'cortados',int((esq>.5).sum()*(S/N)**2),'m2')
# plataforma rocosa del norte de la Magdalena: estratos inclinados al ras del agua
plat=ss(22,6,d)*(1-pls)*ss(5.5,2.5,H0)*(d>0);est=np.abs(((X*.62-Z*.78)/5.2+n2*2.2)%1-.5)*2
H1=H1+plat*((est**2)*1.5-.45+n3*.7)*(1. if san else .5)
suave=.03+.052*np.maximum(d,0) if san else .03+.040*np.maximum(d,0)
roca=np.maximum(H1*ss(0,2.2,d)+(n5*1.5+n6*.5)*ss(1,6,d)*ss(4,10,H1)*esq,.45*ss(0,2,d));tierra=lerp(roca,np.minimum(suave,np.maximum(H0,1.4)+.4),pls)
# paseo sobre la playa: escalón limpio en el muro
muros=[];dp=cv2.distanceTransform((pl==0).astype(np.uint8),cv2.DIST_L2,5)*S/N;alto=cv2.dilate(np.where(pl==0,H0,0).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));alto=gf(alto,1.6);cinta=(dp>0)&(dp<9)&(d>9);sube=alto-tierra
PQ=unary_union([p.buffer(1.2) for p in playas]);seg=[]
for g in(PQ.geoms if hasattr(PQ,'geoms') else [PQ]):
    for ri in[g.exterior]:
        l=ri.simplify(.6);n=int(l.length/7)+1;P=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);v=[]
        for i in range(n):
            a,b=P[i],P[i+1];m_=(a+b)/2;t=(b-a)/(np.linalg.norm(b-a)+1e-6);o=np.array([-t[1],t[0]])
            if g.contains(Point(*(m_+o*2))):o=-o
            if max(abs(m_))>S/2-12:v.append(None);continue
            q_=m_+o*4;di=d[nx(m_[1]),nx(m_[0])];ha=alto[nx(q_[1]),nx(q_[0])];ar=tierra[nx(m_[1]-o[1]*3),nx(m_[0]-o[0]*3)]
            v.append((a,b,float(ha),float(ar)) if di>10 and ha-ar>(1.1 if san else 1.5) and ha<13 and dl_ok(m_) else None) if 0 else v.append((a,b,float(ha),float(ar)) if di>10 and ha-ar>(1.1 if san else 1.5) and ha<13 else None)
        # alturas suavizadas a lo largo y tramos de más de 5 piezas
        i=0;v2=v
        while i<len(v2):
            if v2[i] is None:i+=1;continue
            j=i
            while j+1<len(v2) and v2[j+1] is not None:j+=1
            if j-i>=4:
                h=np.array([q[2] for q in v2[i:j+1]]);h=gf(np.pad(h,6,'edge'),3)[6:-6]
                for a_,q in zip(h,v2[i:j+1]):seg.append((q[0],q[1],float(a_)))
            i=j+1
print('muro de paseo',len(seg),'tramos',np.round([min(s[2] for s in seg),max(s[2] for s in seg)],1) if seg else '')
for a,b,h in seg:muros.append((LineString([a,b]),round(h,1),2))
if seg:
    C_=np.array([(s[0]+s[1])/2 for s in seg]);hh=np.array([s[2] for s in seg]);tr_=cKDTree(C_);m=(dp>0)&(dp<13)&(d>4);jj=np.argwhere(m);dd_,ii=tr_.query(np.column_stack([ax[jj[:,1]],ax[jj[:,0]]]));ok=dd_<14;v=lerp(hh[ii],tierra[jj[:,0],jj[:,1]],ss(6.5,13,dp[jj[:,0],jj[:,1]]));tierra[jj[ok,0],jj[ok,1]]=v[ok]
    # detrás del muro, bajo la losa del paseo, el terreno sigue a la altura de la arena: si no, asoma en dientes por delante
    from scipy.ndimage import distance_transform_edt as edt_
    ij=edt_(pl<128,return_distances=False,return_indices=True);ba=tierra[ij[0],ij[1]];m=(dp>0)&(dp<2.7)&(d>4);jj=np.argwhere(m);dd_,ii=tr_.query(np.column_stack([ax[jj[:,1]],ax[jj[:,0]]]));ok=dd_<5.5;tierra[jj[ok,0],jj[ok,1]]=np.minimum(tierra,ba)[jj[ok,0],jj[ok,1]]
    # junto al muro la arena llega horizontal
fondo_p=.05+(.030 if not san else .036)*-d;fondo_r=1.0+.24*-d;cerca=gf(((d>0)&(d<12)&(pls<.3)).astype(float),10);cerca/=cerca.max()+1e-6;cp=gf(((d>0)&(d<14)&(pls>.5)).astype(float),14);cp/=cp.max()+1e-6
mar=-np.minimum(24,lerp(np.where(-d<130,fondo_p,fondo_p),fondo_r,np.clip(ss(.05,.35,cerca)*ss(110,20,-d)*(1-ss(.1,.5,cp)),0,1)))
mar=np.minimum(mar,-np.minimum(22,ss(60,260,-d)*(20 if san else 11)))+n1*1.4*ss(6,40,-d)+n2*.5*ss(3,12,-d)
if san:   # praderas y piedras de la ensenada de la Magdalena (se ven en la foto)
    ens=ss(120,70,np.hypot((X-150)/1.7,Z+150))*(d<0);mar=np.where(d<0,np.maximum(mar,lerp(mar,-1.1+.022*d+n3*.5+n2*.6,ens*.75)),mar)
mar=np.minimum(mar,lerp(-3.4,0,ss(17,40,td)))
T=np.where(d>0,tierra,np.minimum(mar,-.05))
# espigones: escollera con coronación llana
if EJ:
    I=np.full((N,N),255,np.uint8);cv2.polylines(I,[px(np.array(l.coords),N) for l in EJ],False,0,1,cv2.LINE_8,4);dl=cv2.distanceTransform(I,cv2.DIST_L2,5)*S/N;co_=(2.7 if san else 3.4);pe=co_-np.maximum(dl-2.6,0)*.66;m=(dl<15)&(d<9);T=np.where(m,np.where(dl<6.5,np.maximum(pe,.05),np.maximum(T,pe)),T)
else:dl=np.full((N,N),99.)
# muelles del puerto y taludes de los paseos marítimos
if not san:
    for l in [LineString(a) for e in D['O'] if e[1].get('mm')=='quay' for a in lineas(e,c) if len(a)>1]:pass
    pto=box(-625,120,-440,260);G=[]
    for p in(W.geoms if hasattr(W,'geoms') else [W]):
        for r in[p.exterior,*p.interiors]:G.append(LineString(r.coords))
    u=linemerge(unary_union(G).intersection(pto))
    for g in(u.geoms if hasattr(u,'geoms') else [u]):
        if g.length>4:muros.append((g,2.6,0))
    m=(np.abs(X+532)<96)&(np.abs(Z-190)<72);T=np.where(m&(d>0)&(d<16),np.where(d<1.6,-3+d,np.maximum(np.minimum(T,9),2.6)),T);T=np.where(m&(d<=0),np.minimum(T,-4.2),T)
T=np.maximum(T,-26+n1);U=T;print('relieve',T.min().round(1),T.max().round(1),round(time.time()-t0,1))
dm=np.full((N,N),99.)
if seg:
    I_=np.full((N,N),255,np.uint8);cv2.polylines(I_,[px(np.array([a,b]),N) for a,b,_ in seg],False,0,1,cv2.LINE_8,4);dm=cv2.distanceTransform(I_,cv2.DIST_L2,5)*S/N
np.savez(f'out/terr_{k}.npz',dm=dm.astype(np.float32),h=T.astype(np.float32),U=U.astype(np.float32),td=td.astype(np.float32),d=d.astype(np.float32),pl=pls.astype(np.float32),bosq=bosq,esq=esq.astype(np.float32),dl=dl.astype(np.float32),om=OM)
# ---------- edificios ----------
O=[(e[1],p) for e in D['O'] if('b' in e[1] or 'p' in e[1]) for p in polis(e,c)];part=[(u,p) for u,p in O if 'p' in u];bas=[(u,p) for u,p in O if 'p' not in u];tr=STRtree([p for _,p in part]) if part else None;fin=[]
def alt(u):
    h=num(u.get('h'));l=num(u.get('l'));return h if h else max(1,l)*3.15+.9 if l is not None else None
for u,p in bas:
    if tr is not None and sum(part[i][1].intersection(p).area for i in tr.query(p))>.55*p.area:continue
    fin.append((u,p))
fin+=part
QUITA={'san':[(-128,63,40),(1007,309,34),(-289,-156,16),(-782,444,16),(39,-27,34),(82,11,16),(200,-330,34)],'don':[(-811,74,34),(52,-582,46),(-573,-502,52),(828,53,9),(878,175,12),(-595,392,34),(50,102,10),(-755,64,20),(-749,288,30),(-926,349,24)]}[k]
def corta(p,a0,b0):
    m=p.minimum_rotated_rectangle;C=np.array(m.exterior.coords)[:4];e1,e2=C[1]-C[0],C[2]-C[1]
    if np.linalg.norm(e1)<np.linalg.norm(e2):e1,e2=e2,e1
    L1,L2=np.linalg.norm(e1),np.linalg.norm(e2);e1/=L1;e2/=L2;o=min(C,key=lambda q:q@e1+q@e2);nb=max(1,round(L2/b0));R=[]
    for j in range(nb):
        u=0
        while u<L1:
            w=a0*rs.uniform(.75,1.35)
            if L1-u-w<a0*.6:w=L1-u
            q=Polygon([o+e1*u+e2*(j*L2/nb),o+e1*(u+w)+e2*(j*L2/nb),o+e1*(u+w)+e2*((j+1)*L2/nb),o+e1*u+e2*((j+1)*L2/nb)]).intersection(p);u+=w;R+=[g for g in(q.geoms if hasattr(q,'geoms') else [q]) if g.geom_type=='Polygon' and g.area>14]
    return R
E=[]
for u,p in fin:
    if p.area<14 or u.get('b') in('roof','shed','bunker','wayside_shrine') and p.area<70 or str(u.get('l'))=='0':continue
    x,z=p.centroid.x,p.centroid.y
    if any(math.hypot(x-a,z-b)<r for a,b,r in QUITA):continue
    if not san and -60<x<290 and -110<z<210:continue   # Santa Clara: sus casas van a mano
    den=abs(x)<S/2-4 and abs(z)<S/2-4;dw=d[nx(z),nx(x)] if den else 600;h=alt(u);bt=u.get('b')
    if den and dw<2:continue
    viejo=not san and x<-560 and 95<z<400
    if dw>(560 if san else 470) and (h or 9)<26:continue
    if not den and (abs(x)>S/2+330 or abs(z)>S/2+200):continue
    L=[p]
    if h is None and p.area>420 and not san:L=corta(p,12.5 if not viejo else 9.5,17)
    for q in L:
        q=q.simplify(.35)
        if q.geom_type!='Polygon' or q.area<12:continue
        a=np.array(q.exterior.coords)[:-1]
        if not q.exterior.is_ccw:a=a[::-1]
        xx,zz=q.centroid.x,q.centroid.y;r=rs.rand()
        if h is None:hh=([7.2,7.2,10.2][int(r*3)] if q.area<330 else 13.4 if r<.5 else 16.5) if san else (13.2+r*3.5 if viejo else [7.4,10.2,10.2][int(r*3)] if p.area<300 and x>-660 else [16.5,19.7,19.7,22.9][int(r*4)])
        else:hh=h
        if den:y=[T[nx(b),nx(a_)] for a_,b in a]+[T[nx(zz),nx(xx)]];yb=float(np.clip(np.median(y),1.5,None));y0=float(min(y))
        else:yb=y0=float(max(2.,dem(k+'25',k,np.array([xx]),np.array([zz]))[0]))
        y0=min(max(y0,.5),yb)
        if bt in('church','cathedral','castle','fortress','ruins','basilica'):est_=3
        elif san:est_=2 if hh<13.6 and q.area<700 and bt not in('hotel',) else 0 if hh>24 and r<.75 else 1
        else:est_=2 if hh<11 and not viejo else 0 if(hh>24 or(not viejo and r<.13 and x>-560)) else 1
        tej=1 if len(a)<=(6 if san else 5) and hh<17 and est_ in(1,2) and q.area<420 and rs.rand()<(.86 if san else .75 if est_==2 or viejo else .25) else 0
        E.append((a,y0,yb,hh,est_,rs.randint(0,256),tej))
print('edificios',len(E),'vértices',sum(len(e[0]) for e in E),co.Counter(e[4] for e in E),'tejados',sum(e[6] for e in E),round(time.time()-t0,1))
# ---------- suelo: R asfalto, G pavimento, B arena ----------
ed=pinta([p for _,p in fin if p.intersects(B0) and not(not san and -60<p.centroid.x<290 and -110<p.centroid.y<210) and not any(math.hypot(p.centroid.x-a,p.centroid.y-b)<r for a,b,r in QUITA if san or r>20)]);pav=np.zeros((N,N),np.uint8);asf=np.zeros((N,N),np.uint8);are=np.zeros((N,N),np.uint8);AN={'primary':13,'secondary':11,'tertiary':9,'residential':7,'unclassified':7,'living_street':6,'pedestrian':6}
gris=OM&(d>6)&(np.abs(Rd-Bl)<34)&(ex<.02)&(lum>90)&(pls<.3)&(H0>2.6);zona=pinta([p.buffer(22) for _,p in fin if p.intersects(B0)]);pav[gris&(zona>0)&(esq<.3)]=255;pav[(~OM)&(zona>0)&(d>8)]=255
for e in D['O']:
    u=e[1];hw=u.get('hw')
    if hw and e[0]==1 and not u.get('tu') and hw in AN:
        a=dec(e[2][0],c);w=(num(u.get('w')) or AN[hw])*.85;cv2.polylines(pav,[px(a,N)],False,255,max(1,round((w+4.5)/S*N)),cv2.LINE_AA,4)
        if hw not in('pedestrian','living_street'):cv2.polylines(asf,[px(a,N)],False,255,max(1,round(w/S*N)),cv2.LINE_AA,4)
if seg:
    m=(dp>0)&(dp<6.5)&(d>6);jj=np.argwhere(m);ok=tr_.query(np.column_stack([ax[jj[:,1]],ax[jj[:,0]]]))[0]<8;pav[jj[ok,0],jj[ok,1]]=255;asf[jj[ok,0],jj[ok,1]]=0
are[pls>.5]=255;pav[(dl<2.7)]=255;asf[dl<9]=0;esc_=(dl>=2.7)&(dl<10)&(d<9);are[esc_]=0;pav[are>0]=0;asf[are>0]=0;pav[bosq]=0;asf[bosq&(asf<200)]=0
if not san:m=(np.abs(X+532)<96)&(np.abs(Z-190)<72)&(d>0)&(d<14);pav[m]=255
G=np.dstack([are,pav,asf]);G=cv2.GaussianBlur(G,(0,0),.8);G[ed>0]=(0,255,255);G[T<-2.5]=(0,0,0);cv2.imwrite(f'out/suelo_{k}.webp',G[::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
# ---------- árboles ----------
A=[];TR=D['T'];ks=TR[2::3];PAL={'Pho','Was','pal','Tra','Cha','Bra','Syr','But','Liv'};xs=np.array(TR[0::3],float)/10*.85-c[0];zs=np.array(TR[1::3],float)/10*.85-c[1]
for x,z,t in zip(xs,zs,ks):
    if max(abs(x),abs(z))<S/2-3 and d[nx(z),nx(x)]>4:A.append((x,z,1 if t in PAL else 0))
libre=(ed==0)&(are<90)&(asf<120)&(d>4.5)
def siembra(m,sep,tipo,mx,sep2=None):
    can=np.argwhere(m);rs.shuffle(can);gr=np.zeros((N,N),bool);r=int(sep/2/S*N)+0;n=0
    for j,i in can:
        if n>=mx:break
        if gr[j,i]:continue
        r=max(1,int(round(sep/S*N*(.8+.45*rs.rand()))));gr[max(0,j-r):j+r+1,max(0,i-r):i+r+1]=1;A.append((ax[i]+rs.uniform(-.4,.4),ax[j]+rs.uniform(-.4,.4),tipo(j,i) if callable(tipo) else tipo));n+=1
    return n
di=cv2.distanceTransform((bosq&libre).astype(np.uint8),cv2.DIST_L2,5)*S/N;costa=d<34
# en el bosque, árboles grandes; en el borde del acantilado y en manchas pequeñas, arbustos y arbolillos
na=siembra(bosq&libre&(di>1.6)&(d>(16 if san else 9))&(T>4)&(td<(620 if san else 700)),5.4 if san else 6.0,0,2300 if san else 2700);nb=siembra(bosq&libre&(di>.5)&(T>2.4)&(td<430),2.8,lambda j,i:5 if di[j,i]>1.3 and rs.rand()<.5 else 2,3600);nc=siembra(verd&libre&~bosq&(T>4)&(d<60)&(td<300)&(rs.rand(N,N)<.3),5.,2,700)
A=np.array(A);keep=[];T2=cKDTree(A[:,:2]);us=np.zeros(len(A),bool)
for i in range(len(A)):
    if us[i]:continue
    keep.append(i)
    for j in T2.query_ball_point(A[i,:2],3.6 if A[i,2]<2 else 1.7):us[j]=True
A=A[keep]
if san:   # el palacio se ve desde el mar: praderas al sur y al este, y matas bajas en la ladera
    ux,uz=(A[:,0]+126),(A[:,1]-61);e1=np.hypot(ux/62,uz/40);e2=np.hypot(ux/135,uz/110);A=A[(e1>1)|(A[:,2]==2)&(e1>.86)&(uz>30)];ux,uz=(A[:,0]+126),(A[:,1]-61);e2=np.hypot((ux+20)/125,(uz+10)/115);A[(e2<1)&(A[:,2]!=1),2]=2;A=A[(e2>1)|(rs.rand(len(A))<.55)]
else:ux,uz=(A[:,0]-48),(A[:,1]+588);e1=np.hypot(ux/58,uz/30);A=A[e1>1];e2=np.hypot((A[:,0]-48)/70,(A[:,1]+560)/40);A[(e2<1)&(A[:,2]==0),2]=2
print('árboles',na,nb,nc,'quedan',len(A),co.Counter(A[:,2].astype(int).tolist()))
# ---------- horizonte ----------
n=400;w,z0,dd,fk=18000,-9000,18000,4;fx=(np.arange(n)/(n-1)-.5)*w;fz=z0+np.arange(n)/(n-1)*dd;FX,FZ=np.meshgrid(fx,fz);F=dem(k+'25',k,FX,FZ,fill=0.);F0=F.copy();F=np.where(F<=.4,-30,F);bd=np.maximum(np.abs(FX),np.abs(FZ));F=np.where(bd>8350,lerp(F,-30,ss(8350,8950,bd)),F);F=np.where(bd<S/2+16,-45,F)
m=(bd<S/2+75)&(bd>S/2-75);cx,cz=np.clip(FX,-S/2+6,S/2-6),np.clip(FZ,-S/2+6,S/2-6);Tb=mc(T,[(cz/S+.5)*N-.5,(cx/S+.5)*N-.5],order=1,mode='nearest');F=np.where(m,np.where(Tb>.5,np.where(bd<S/2+3,Tb-.9,np.maximum(F0,1.4)),np.where(Tb<-.5,np.where(F0>1.5,F,-30),-.6)),F)
print('horizonte',F.max().round(0))
q=lambda a:np.round(np.asarray(a)*10).astype(np.int16)
np.savez(f'out/ciu_{k}.npz',Hv=np.zeros((0,2),np.int16),Hn=np.zeros(0,np.uint16),Ev=q(np.concatenate([e[0] for e in E])),En=np.array([len(e[0]) for e in E],np.uint8 if max(len(e[0]) for e in E)<256 else np.uint16),Eh=np.array([[round(e[1]*10),round(e[2]*10),round(e[3]*10),e[4],e[5],e[6]] for e in E],np.int16),Wv=q(np.concatenate([np.array(l.coords) for l,_,_ in muros])) if muros else np.zeros((0,2),np.int16),Wn=np.array([len(l.coords) for l,_,_ in muros],np.uint16),Wh=np.array([[round(h*10),t] for _,h,t in muros],np.int16).reshape(-1,2),Tr=np.column_stack([q(A[:,0]),q(A[:,1]),A[:,2].astype(np.int16)]),F=F.astype(np.float32),Fm=np.array([w,z0,dd,fk],float))
gy,gx=np.gradient(T,S/N);L=np.clip((gx*.5-gy*.4+1)/np.sqrt(1+gx**2+gy**2),0,1.4);im=np.where(OM[...,None],OI,G*.7)*.55+90*0;im=(im*1.5*L[...,None]).clip(0,255);im[T<0]=np.stack([np.clip(150+T[T<0]*4,30,255),np.clip(110+T[T<0]*4,20,255),np.full((T<0).sum(),30)],-1);im=im.astype(np.uint8)
for a_ in A:cv2.circle(im,(nx(a_[0]),nx(a_[1])),2 if a_[2]==0 else 1,(40,160,60) if a_[2]==0 else (60,220,160),-1)
for l,h,t in muros:cv2.polylines(im,[px(np.array(l.coords),N)],False,(0,0,255) if t==2 else (255,0,255),2,cv2.LINE_AA,4)
cv2.imwrite(f'v_{k}.jpg',cv2.resize(im[::-1,::-1],(1500,1500),interpolation=cv2.INTER_AREA));print(round(time.time()-t0,1),'s')

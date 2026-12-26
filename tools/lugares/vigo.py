# Ría de Vigo: relieve, muelles, edificios, suelo, árboles y horizonte (misma salida que norte.py)
from vbase import *
import sys,time,collections as co
from shapely.strtree import STRtree
from shapely.affinity import affine_transform
from scipy.spatial import cKDTree
k='vig';D=carga();R0=json.load(open('c_vig.json'));rs=np.random.RandomState(5);t0=time.time()
nx=lambda v:int(np.clip((v/S+.5)*N,0,N-1));B0=box(-S/2,-S/2,S/2,S/2);SO=(-120,300)
td=cKDTree(np.column_stack([R0['x'],R0['z']])).query(np.column_stack([X.ravel(),Z.ravel()]),workers=2)[0].reshape(N,N)
ATJ=LineString([[262,-228],[226,-232],[188,-226],[150,-212],[112,-196.5],[76,-184],[36,-180],[0,-194],[-24,-206]]);_i=np.full((N,N),255,np.uint8);cv2.polylines(_i,[px(np.array(ATJ.coords),N)],False,0,1,cv2.LINE_8,4);tda=cv2.distanceTransform(_i,cv2.DIST_L2,5)*S/N;td=np.minimum(td,tda+3.)   # el atajo también lleva su pasillo
def ruido(f,s,o=4):
    r=np.random.RandomState(s);v=0;a=1.
    for i in range(o):
        m=int(np.ceil(S/f*2**i))+3;g=r.rand(m,m).astype(np.float32);v=v+a*(cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)-.5);a*=.5
    return v
n1,n2,n3=ruido(70,3),ruido(22,4),ruido(8,5,3);n5,n6=ruido(34,14,2),ruido(12,15,1)
LD=lado(X,Z);wR=ss(-55,55,LD)
def pintaP(P,buf=0,n=N):   # polígonos del plano, cada trozo por su lado de la costura
    I=[]
    for p,l in(('G',LD<=0),('R',LD>0)):
        r,g,s=pa(p);T=(s,0,0,s,g[0]-r[0]*s,g[1]-r[1]*s);A=[]
        for q in P:
            q=affine_transform(q,T)
            if buf:q=q.buffer(buf)
            if q.intersects(B0):A.append(q)
        I.append(np.where(l,pinta(A,n),0))
    return np.maximum(*I).astype(np.uint8)
def pintaL(L,w,I=None):   # líneas: (coordenadas reales, ancho en m del juego)
    o=np.zeros((N,N),np.uint8)
    for p,l in(('G',LD<=0),('R',LD>0)):
        J=np.zeros((N,N),np.uint8)
        for a,w_ in L:cv2.polylines(J,[px(juego(p,a),N)],False,255,max(1,round((w_ if w is None else w)/S*N)),cv2.LINE_AA,4)
        o=np.where(l,np.maximum(o,J),o)
    return o
# ---------- agua ----------
def sdfP(p,sem):
    r,g,s=pa(p);Q=box(-2600,-2600,2600,2600);C=[]
    for e in D['O']:
        if e[1].get('nat')=='coastline':
            for a in linR(e):
                b=juego(p,a)
                if len(b)>1:C.append(LineString(b))
    F=list(polygonize(unary_union(C+[Q.exterior])));W=[q for q in F if any(q.contains(Point(z)) for z in sem)];w=unary_union(W);n=int(N*1.5);T=S*1.5   # con margen
    I=np.zeros((n,n),np.uint8)
    for q in(w.geoms if hasattr(w,'geoms') else [w]):cv2.fillPoly(I,[np.round((np.array(c.coords)/T+.5)*n*16-8).astype(np.int32) for c in [q.exterior,*q.interiors]],255,cv2.LINE_8,4)
    a=cv2.distanceTransform((I==0).astype(np.uint8),cv2.DIST_L2,5)*S/N;b=cv2.distanceTransform((I>0).astype(np.uint8),cv2.DIST_L2,5)*S/N;m=(n-N)//2;return np.where(I>0,-b,a)[m:m+N,m:m+N]
dG=sdfP('G',[(800,300)]);dR=sdfP('R',[(-200,400)]);d=lerp(np.clip(dG,-140,140),np.clip(dR,-140,140),wR)
# la costura de la costa (Teis-Chapela): se redondea y se quita lo que quede suelto
zo=ss(150,60,np.abs(LD))*(Z<120);d=d*(1-zo)+gf(d,16)*zo
W=(d<0).astype(np.uint8);BOQ=(94.,-191.);bq=np.hypot(X-BOQ[0],Z-BOQ[1]);W[bq<17]=1   # boquete del espigón, por donde salta el atajo
from scipy.ndimage import label
lb,_=label(W);t_=np.bincount(lb.ravel());t_[0]=0;W=(t_[lb]>9000).astype(np.uint8);lb,_=label(W==0);t_=np.bincount(lb.ravel());t_[0]=0;W=np.where((lb>0)&(t_[lb]<120),1,W).astype(np.uint8)
d=np.where(W>0,-cv2.distanceTransform(W,cv2.DIST_L2,5),cv2.distanceTransform(1-W,cv2.DIST_L2,5))*S/N;d=d.astype(np.float32);np.save('d_vig.npy',d)
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='mapa':
    im=np.zeros((N,N,3),np.uint8);im[d>0]=(90,130,160);m=d<0;im[m]=np.stack([np.clip(80-d[m]*2.4,0,255),np.clip(50-d[m]*1.2,0,160),np.clip(20-d[m]*.2,0,60)],-1).astype(np.uint8);im=im[::-1,::-1].copy()
    for v in range(-900,901,100):
        p=int((.5-v/S)*N);cv2.line(im,(p,0),(p,N),(70,70,70),1);cv2.line(im,(0,p),(N,p),(70,70,70),1);cv2.putText(im,str(v),(p+3,22),0,.7,(255,255,255),2);cv2.putText(im,str(v),(3,p-3),0,.7,(255,255,255),2)
    cv2.imwrite('d_vig.png',cv2.resize(im,(1300,1300),interpolation=cv2.INTER_AREA));sys.exit()
# ---------- alturas y foto ----------
HG,HR=alt(*real('G',X,Z),sg=.9),alt(*real('R',X,Z),sg=.9);H0=lerp(HG,HR,ss(0,1,.5+LD/(2*lerp(90,230,ss(-420,-700,X)))));ct=ss(230,120,np.abs(LD))*ss(170,90,Z)*(X>-520);H0=np.where(d>0,np.maximum(H0,0),H0);H0=lerp(H0,np.minimum(H0,1.8+.50*np.maximum(d,0)),ct);H0=H0*np.clip(.35+d/40,0,1)**.5 if 0 else H0
OI,OM=foto(X,Z,.75);OI=cv2.GaussianBlur(OI,(0,0),.8);Bl,Gr,Rd=[OI[...,i] for i in range(3)];tt=Bl+Gr+Rd+1;ex=(2*Gr-Rd-Bl)/tt;lum=tt/3
bosq=OM&(d>4)&(ex>.022)&(lum<92);bosq|=OM&(d>6)&(lum<62)&(ex>-.02)&(H0>14);bosq&=~((Bl>Rd*1.35)&(ex<.02));bosq=cv2.morphologyEx(bosq.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0;bosq=cv2.morphologyEx(bosq.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))>0;verd=OM&(d>3)&(ex>.018)&(lum<170);BV=gf(bosq.astype(np.float32),2.5)
# ---------- arena ----------
PL=[p for e in D['O'] if e[1].get('nat')=='beach' for p in polR(e)];pl=pintaP(PL,1.);pl[d<=0]=0;pl[(X<-90)&(X>-280)&(Z<-430)&(Z>-540)]=0;pls=gf(pl.astype(np.float32)/255,1.1)
# ---------- muelles: orilla con pared vertical y explanada llana ----------
MU=[(-100,-505,-620,-300),(866,-760,676,-372),(120,690,-300,905),(-800,300,-905,372),(1000,-930,640,-845),(-420,-470,-640,-230)]   # x0,z0,x1,z1
mu=np.zeros((N,N),bool)
for a in MU:mu|=(X<max(a[0],a[2]))&(X>min(a[0],a[2]))&(Z>min(a[1],a[3]))&(Z<max(a[1],a[3]))
mu&=~(cv2.dilate(pl,np.ones((23,23),np.uint8))>0);muf=gf(mu.astype(np.float32),2.)
# ---------- cortados suaves de roca ----------
k1=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25));hb=np.where(d>0,H0,0).astype(np.float32);lo_=gf(cv2.erode(hb,k1),5);hi_=gf(cv2.dilate(hb,k1),5);des=hi_-lo_;q=np.clip((H0-lo_)/np.maximum(des,.5),0,1);ce_=.46+n5*.30+n6*.22;tq=ss(-.17,.17,q-ce_);capa=(lo_+des*tq+X*.10+Z*.05+n5*1.2)/3.3;ca_=capa-np.floor(capa);rep=np.clip(tq+(ss(.30,.86,ca_)-ca_)*3.3/np.maximum(des,3.3)*.75,0,1)*(tq>.02)
esq=ss(8.0,14.,des)*ss(36,15,d)*ss(1,4,d)*(1-ss(.55,.9,BV)*.6)*(1-pls)*(1-muf);H1=lerp(H0,lo_+des*np.clip(rep,0,1),esq*.85);print('cortados',int((esq>.5).sum()*(S/N)**2),'m2')
plat=ss(16,5,d)*(1-pls)*(1-muf)*ss(5.5,2.5,H0)*(d>0);est=np.abs(((X*.62-Z*.78)/5.2+n2*2.2)%1-.5)*2;H1=H1+plat*((est**2)*1.5-.45+n3*.7)*.7
suave=.03+.045*np.maximum(d,0);roca=np.maximum(H1*ss(0,2.2,d)+(n5*1.5+n6*.5)*ss(1,6,d)*ss(4,10,H1)*esq,.45*ss(0,2,d));roca=np.maximum(roca,ss(0,3,d)*1.1+ss(2,16,d)*1.1);tierra=lerp(roca,np.minimum(suave,np.maximum(H0,1.4)+.4),pls)
# explanadas del puerto a 2,7 m
hm=2.7;pla=mu&(d>0)&(H0<8.5)&(d<95);plf=gf(pla.astype(np.float32),2.5);tierra=np.where(mu&(d>0),lerp(tierra,np.where(H0<9.5,hm,tierra),np.clip(plf*1.7-.2,0,1)),tierra)
fondo_p=.05+.036*-d;fondo_r=1.0+.24*-d;cerca=gf(((d>0)&(d<12)&(pls<.3)).astype(float),10);cerca/=cerca.max()+1e-6;cp=gf(((d>0)&(d<14)&(pls>.5)).astype(float),14);cp/=cp.max()+1e-6
mar=-np.minimum(24,lerp(fondo_p,fondo_r,np.clip(ss(.05,.35,cerca)*ss(110,20,-d)*(1-ss(.1,.5,cp)),0,1)));mar=np.minimum(mar,-np.minimum(22,ss(40,220,-d)*18))+n1*1.4*ss(6,40,-d)+n2*.5*ss(3,12,-d)
# la playa sumergida al norte de A Guía: verde turquesa en la foto, dos o tres metros
ens=ss(1.15,.75,np.hypot((X-300)/150,(Z+248)/62))*(d<0);mar=np.where(d<0,np.maximum(mar,lerp(mar,-1.9+.020*d+n3*.35+n2*.5,ens*.85)),mar)
mar=np.minimum(mar,lerp(-3.4,0,ss(17,40,td)));T=np.where(d>0,tierra,np.minimum(mar,-.05))
# pared del muelle
C=[];mm=(d>-1)
from skimage import measure
for c in measure.find_contours(np.where(mu,d,np.nan),0.):
    P=np.column_stack([((c[:,1]+.5)/N-.5)*S,((c[:,0]+.5)/N-.5)*S])
    if len(P)<8:continue
    l=LineString(P).simplify(.55)
    if l.length>7 and max(abs(P[:,0]).max(),abs(P[:,1]).max())<S/2-3:C.append(l)
muros=[(l,hm,0) for l in C];print('muelles',len(C),'tramos',round(sum(l.length for l in C)),'m')
T=np.where(mu&(d>0)&(d<9)&(pla|(H0<9.5)),np.where(d<1.6,-3+d,np.maximum(np.minimum(T,hm),hm)),T);T=np.where((d<=0)&(d>-14),lerp(T,np.minimum(T,-4.2),muf*ss(-14,-9,d)),T)
# el espigón de A Guía: escollera con coronación llana
esp=[(439,-730),(520,-832),(556,-882)];l=juego('G',esp);I=np.full((N,N),255,np.uint8);cv2.polylines(I,[px(l,N)],False,0,1,cv2.LINE_8,4);dl=cv2.distanceTransform(I,cv2.DIST_L2,5)*S/N;pe=2.7-np.maximum(dl-2.6,0)*.66;m=(dl<15)&(d<9);pe=lerp(-2.3,pe,ss(12.5,19,bq));T=np.where((bq<19.5)&(dl<15),np.minimum(T,np.maximum(pe,-2.3)),T);m&=bq>12.5;T=np.where(m,np.where((dl<6.5)&(bq>19),np.maximum(pe,.05),np.maximum(T,pe)),T)
T=np.where(tda<20,np.minimum(T,lerp(-2.7,np.maximum(T,-2.7),ss(11,20,tda))),T);T=np.maximum(T,-26+n1);U=T;print('relieve',T.min().round(1),T.max().round(1),round(time.time()-t0,1))
dm=np.full((N,N),99.)
if C:
    I_=np.full((N,N),255,np.uint8);cv2.polylines(I_,[px(np.array(l.coords),N) for l in C],False,0,1,cv2.LINE_8,4);dm=cv2.distanceTransform(I_,cv2.DIST_L2,5)*S/N
np.savez(f'out/terr_{k}.npz',dm=dm.astype(np.float32),h=T.astype(np.float32),U=U.astype(np.float32),td=td.astype(np.float32),d=d.astype(np.float32),pl=pls.astype(np.float32),bosq=bosq,esq=esq.astype(np.float32),dl=dl.astype(np.float32),om=OM,mu=mu)
# ---------- edificios ----------
BU=[(u,q) for e in D['O'] if('b' in(u:=e[1]) or 'p' in u) for q in polR(e)];part=[a for a in BU if 'p' in a[0]];bas=[a for a in BU if 'p' not in a[0]];tr=STRtree([p for _,p in part]) if part else None;fin=[]
def altu(u):
    h=num(u.get('h'));l=num(u.get('l'));return h if h else max(1,l)*3.05+.9 if l is not None else None
for u,p in bas:
    if tr is not None and sum(part[i][1].intersection(p).area for i in tr.query(p))>.55*p.area:continue
    fin.append((u,p))
fin+=part;QUITA=[(470,-640,26)]   # la ermita va a mano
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
E=[];PG=[];Bm=lambda x,z:(x<S/2+430)&(x>-S/2-330)&(z>-S/2-520)&(z<S/2+260)
for u,p0 in fin:
    ce=np.array([p0.centroid.x,p0.centroid.y])
    for zona in 'GR':
        r,g,s=pa(zona);c=juego(zona,ce)
        if (lado(c[0],c[1])>0)!=(zona=='R'):continue
        x,z=c
        if not Bm(x,z):continue
        s2=s*1.09 if p0.area<260 else s*1.04   # las casas, casi a su tamaño
        p=affine_transform(p0,(s2,0,0,s2,x-ce[0]*s2,z-ce[1]*s2))
        if p.area<14 or u.get('b') in('roof','shed','bunker','wayside_shrine') and p.area<70 or str(u.get('l'))=='0':continue
        if any(math.hypot(x-a,z-b)<r_ for a,b,r_ in QUITA):continue
        den=abs(x)<S/2-4 and abs(z)<S/2-4;dw=d[nx(z),nx(x)] if den else 600;h=altu(u);bt=u.get('b')
        if den and dw<2.5:continue
        if den:PG.append(p)
        dt=td[nx(z),nx(x)] if den else math.hypot(max(0,abs(x)-S/2),max(0,abs(z)-S/2))+500
        if den and dt>560 and p.area<130 and rs.rand()<.30:continue      # lejos, menos casas sueltas
        if not den and (h or 9)<9 and p.area<240 and rs.rand()<.55:continue
        nav=(p.area>620 and (h is None or h<14) and bt not in('apartments','residential','school','church','hospital')) or bt in('industrial','warehouse','hangar')
        L=[p]
        if h is None and p.area>420 and not nav:L=corta(p,12.,17)
        for q in L:
            q=q.simplify(.35)
            if q.geom_type!='Polygon' or q.area<12:continue
            a=np.array(q.exterior.coords)[:-1]
            if not q.exterior.is_ccw:a=a[::-1]
            xx,zz=q.centroid.x,q.centroid.y;r1=rs.rand()
            if nav:hh=h or 8+3.5*r1
            elif h is None:hh=[4.2,6.9,6.9,9.6][int(r1*4)] if q.area<210 else [6.9,9.6,12.6][int(r1*3)] if q.area<330 else [13.4,16.5,19.7,22.9][int(r1*4)]
            else:hh=h
            if den:y=[T[nx(b),nx(a_)] for a_,b in a]+[T[nx(zz),nx(xx)]];yb=float(np.clip(np.median(y),1.5,None));y0=float(min(y))
            else:yb=y0=float(max(2.,alt(*[np.array([v]) for v in real(zona,xx,zz)])[0]))
            y0=min(max(y0,.5),yb)
            if yb-y0>(7 if nav else 9):continue
            est_=3 if bt in('church','cathedral','chapel') else 7 if nav else 2 if hh<11 else 0 if (hh>15 or r1<.6) else 1
            tej=1 if len(a)<=6 and hh<14 and est_ in(1,2) and q.area<420 and rs.rand()<.86 else 0
            E.append((a,y0,yb,hh,est_,rs.randint(0,256),tej))
print('edificios',len(E),'vértices',sum(len(e[0]) for e in E),co.Counter(e[4] for e in E),'tejados',sum(e[6] for e in E),round(time.time()-t0,1))
# ---------- suelo: R asfalto, G pavimento, B arena ----------
ed=pinta(PG);AN={'motorway':21,'trunk':17,'motorway_link':8,'primary':13,'secondary':11,'tertiary':9,'residential':6,'unclassified':6,'living_street':5,'pedestrian':5,'service':4}
VI=[(e[1]['hw'],l,e[1]) for e in D['O'] if e[1].get('hw') in AN and e[0]==1 and not e[1].get('tu') and e[1].get('n')!='x' for l in linR(e)];VI=[v for v in VI if not(v[0] in('motorway','motorway_link','trunk') and (v[2].get('br') or v[2].get('bridge')))]
asf=pintaL([(l,AN[h]*.72) for h,l,_ in VI if h!='pedestrian'],None);pav=pintaL([(l,AN[h]*.72+3.) for h,l,_ in VI],None);are=np.zeros((N,N),np.uint8);zona=pinta([p.buffer(13) for p in PG]);gris=OM&(d>6)&(np.abs(Rd-Bl)<34)&(ex<.012)&(lum>96)&(pls<.3)&(H0>2.6);pav[gris&(zona>0)]=255;asf[(d<9)&~mu]=0
are[pls>.5]=255;pav[mu&(d>0)&(H0<9.5)]=255;cla=mu&(d>14)&(H0<9.5)&(lum<150);asf[cla&(n2>-.05)]=np.maximum(asf[cla&(n2>-.05)],190);pav[(dl<2.7)]=255;asf[dl<9]=0;esc_=(dl>=2.7)&(dl<10)&(d<9);are[esc_]=0;pav[are>0]=0;asf[are>0]=0;pav[bosq&(pav<250)]=0;asf[bosq&(asf<200)]=0
GG=np.dstack([are,pav,asf]);GG=cv2.GaussianBlur(GG,(0,0),.8);GG[ed>0]=(0,255,255);GG[T<-2.5]=(0,0,0);cv2.imwrite(f'out/suelo_{k}.webp',GG[::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
# ---------- árboles ----------
A=[];TR=D['T'];PAL={'Pho','Was','pal','Tra','Cha','Bra','Syr','But','Liv'};t3=np.array([(t[0]/10,t[1]/10) for t in TR],float)
for p in 'GR':
    g=juego(p,t3);l=lado(g[:,0],g[:,1]);q=((l>0)==(p=='R'))&(np.abs(g).max(1)<S/2-3)
    for i in np.where(q)[0]:
        if d[nx(g[i,1]),nx(g[i,0])]>4:A.append((g[i,0],g[i,1],1 if len(TR[i])>2 and TR[i][2] in PAL else 0))
libre=(ed==0)&(are<90)&(asf<120)&(d>4.0)&(dm>7)
def siembra(m,sep,tipo,mx):
    can=np.argwhere(m);rs.shuffle(can);gr=np.zeros((N,N),bool);n=0
    for j,i in can:
        if n>=mx:break
        if gr[j,i]:continue
        r=max(1,int(round(sep/S*N*(.8+.45*rs.rand()))));gr[max(0,j-r):j+r+1,max(0,i-r):i+r+1]=1;A.append((ax[i]+rs.uniform(-.4,.4),ax[j]+rs.uniform(-.4,.4),tipo(j,i) if callable(tipo) else tipo));n+=1
    return n
di=cv2.distanceTransform((bosq&libre).astype(np.uint8),cv2.DIST_L2,5)*S/N
guia=np.hypot((X-470)/215,(Z+560)/330)<1    # el monte, cerrado de pinos y eucaliptos
na=siembra(bosq&libre&(di>1.)&(d>5)&(T>2.5)&guia,4.6,0,2600);na+=siembra(bosq&libre&(di>1.6)&(d>7)&(T>3)&(td<760)&~guia,5.8,0,3300);nb=siembra(bosq&libre&(di>.5)&(T>1.8)&(td<430),2.9,lambda j,i:5 if di[j,i]>1.3 and rs.rand()<.55 else 2,3800);nc=siembra(verd&libre&~bosq&(T>2.4)&(td<420)&(rs.rand(N,N)<.3),6.5,lambda j,i:0 if rs.rand()<.22 else 5 if rs.rand()<.3 else 2,1500)
A=np.array(A);keep=[];T2=cKDTree(A[:,:2]);us=np.zeros(len(A),bool)
for i in range(len(A)):
    if us[i]:continue
    keep.append(i)
    for j in T2.query_ball_point(A[i,:2],3.4 if A[i,2]<2 else 1.7):us[j]=True
A=A[keep];tdA=td[((A[:,1]/S+.5)*N).astype(int).clip(0,N-1),((A[:,0]/S+.5)*N).astype(int).clip(0,N-1)];A=A[~((A[:,1]<-690)&(tdA>560)&(rs.rand(len(A))<.62))];ce=np.hypot(A[:,0]-470,A[:,1]+640);A=A[ce>21];ce=np.hypot(A[:,0]-470,A[:,1]+640);A[(ce<34)&(A[:,2]==0),2]=2     # la ermita asoma entera
print('árboles',na,nb,nc,'quedan',len(A),co.Counter(A[:,2].astype(int).tolist()))
# ---------- horizonte: rumbos verdaderos; hacia poniente las distancias se encogen para que las Cíes queden a cinco kilómetros ----------
n=561;w,z0,dd,fk=14000,-7000,14000,2;fx=(np.arange(n)/(n-1)-.5)*w;fz=z0+np.arange(n)/(n-1)*dd;FX,FZ=np.meshgrid(fx,fz)
cxz=np.array(SO,float);ux,uz=FX-cxz[0],FZ-cxz[1];r=np.hypot(ux,uz)+1e-6;rb=np.degrees(np.arctan2(-ux,uz))%360   # rumbo
def ang(a,b):return np.abs((a-b+180)%360-180)
f=ss(88,20,ang(rb,254));MX=1+1.55*f;m=lerp(1.,MX,ss(1500,4600,r))
def lejos(p):
    q=real(p,cxz[0]+ux*m,cxz[1]+uz*m);return q
LF=lado(FX,FZ);bd_=np.maximum(np.abs(FX),np.abs(FZ));wf=ss(-700-.25*np.maximum(r-1500,0),700+.25*np.maximum(r-1500,0),LF);wf=np.where(bd_<S/2+150,ss(-90,90,LF),lerp(ss(-90,90,LF),wf,ss(S/2+150,S/2+900,bd_)));a_,b_=lejos('G'),lejos('R');HF=lerp(alt(*a_),alt(*b_),wf);lo,la=lonlat(*[lerp(a_[i],b_[i],wf) for i in(0,1)])
HF=np.where(HF<=1.2,-30,HF)
# las islas: rumbo 240-262 a más de cuatro kilómetros, con más altura para que manden en el horizonte
isl=(LF<0)&(lo<-8.868)&(la<42.262);HF=np.where(isl,-30,HF)
AZ=-.365;RI,EI=5150.,.365;gc=np.array([cxz[0]+RI*math.cos(AZ),cxz[1]+RI*math.sin(AZ)]);ci=np.array([(LO+8.9025)*KX,(42.2085-LA)*KZ]);HI_=alt((FX-gc[0])/EI+ci[0],(FZ-gc[1])/EI+ci[1]);lo2,la2=lonlat((FX-gc[0])/EI+ci[0],(FZ-gc[1])/EI+ci[1]);isl=(lo2<-8.868)&(lo2>-8.945)&(la2>42.165)&(la2<42.262);HF=np.where(isl&(HI_>1.5),HI_*1.45+2,HF);v=HF[isl&(HF>0)];ii=np.argwhere(isl&(HF>40));cI=np.array([fx[ii[:,1]].mean(),fz[ii[:,0]].mean()]);print('Cíes',len(v),'puntos, altura',v.max().round(),'centro',cI.round(),'rumbos',np.percentile(rb[isl&(HF>0)],[0,50,100]).round(1),'distancia',np.percentile(r[isl&(HF>0)],[0,50,100]).round())
F=HF;F0=F.copy();bd=np.maximum(np.abs(FX),np.abs(FZ));F=np.where(bd>6500,lerp(F,-30,ss(6500,6950,bd)),F);F=np.where(bd<S/2+13,-45,F)
m=(bd<S/2+60)&(bd>S/2-60);cx,cz=np.clip(FX,-S/2+6,S/2-6),np.clip(FZ,-S/2+6,S/2-6);Tb=mc(T,[(cz/S+.5)*N-.5,(cx/S+.5)*N-.5],order=1,mode='nearest');F=np.where(m,np.where(Tb>.5,np.where(bd<S/2+3,Tb-.9,np.maximum(F0,1.4)),np.where(Tb<-.5,np.where(F0>1.5,F,-30),-.6)),F)
# monte arbolado fuera del cuadro central, hasta donde se distinguen las copas
def Fa(x,z):return mc(F,[(np.asarray(z)-z0)/dd*(n-1),(np.asarray(x)/w+.5)*(n-1)],order=1,mode='nearest')
rq=np.random.RandomState(9);LJ=[];oc=set()
for t in range(160000):
    if len(LJ)>=12000:break
    x,z=(rq.uniform(-1750,1500),rq.uniform(925,1950)) if rq.rand()<.72 else (rq.uniform(-1650,-925),rq.uniform(-650,1150))
    e=max(abs(x),abs(z))-S/2;sp=8.5+e*.013;kk=(int(x/sp),int(z/sp))
    if kk in oc or rq.rand()<e/1500:continue
    y=float(Fa([x],[z])[0])
    if y<5 or min(Fa([x-22,x+22,x,x],[z,z,z-22,z+22]))<1:continue
    LJ.append((x,y,z));oc.add(kk)
LJ=np.array(LJ);wl=lado(LJ[:,0],LJ[:,2])>0;cc=[]
for p in 'GR':
    c_,m_=fotoR(*real(p,LJ[None,:,0],LJ[None,:,2]),3.);cc.append((c_[0],m_[0]))
c_=np.where(wl[:,None],cc[1][0],cc[0][0]);m_=np.where(wl,cc[1][1],cc[0][1]);tt_=c_.sum(1)+1;exl=(2*c_[:,1]-c_[:,2]-c_[:,0])/tt_;ok=~m_|((c_.mean(1)<92)&(exl>-.085));LJ=LJ[ok];LJ=LJ[np.argsort(np.maximum(np.abs(LJ[:,0]),np.abs(LJ[:,2]))+rq.uniform(0,420,len(LJ)))[:4300]];np.save('out/lejos_vig.npy',LJ);print('árboles del horizonte',len(LJ))
print('horizonte',F.max().round(0));np.save('out/far_vig.npy',np.array([*cI]))
qz=lambda a:np.round(np.asarray(a)*10).astype(np.int16)
np.savez(f'out/ciu_{k}.npz',Hv=np.zeros((0,2),np.int16),Hn=np.zeros(0,np.uint16),Ev=qz(np.concatenate([e[0] for e in E])),En=np.array([len(e[0]) for e in E],np.uint8 if max(len(e[0]) for e in E)<256 else np.uint16),Eh=np.array([[round(e[1]*10),round(e[2]*10),round(e[3]*10),e[4],e[5],e[6]] for e in E],np.int16),Wv=qz(np.concatenate([np.array(l.coords) for l,_,_ in muros])),Wn=np.array([len(l.coords) for l,_,_ in muros],np.uint16),Wh=np.array([[round(h*10),t] for _,h,t in muros],np.int16).reshape(-1,2),Tr=np.column_stack([qz(A[:,0]),qz(A[:,1]),A[:,2].astype(np.int16)]),F=F.astype(np.float32),Fm=np.array([w,z0,dd,fk],float))
gy,gx=np.gradient(T,S/N);L=np.clip((gx*.5-gy*.4+1)/np.sqrt(1+gx**2+gy**2),0,1.4);im=np.where(OM[...,None],OI,GG*.7)*.55;im=(im*1.5*L[...,None]).clip(0,255);im[T<0]=np.stack([np.clip(150+T[T<0]*4,30,255),np.clip(110+T[T<0]*4,20,255),np.full((T<0).sum(),30)],-1);im=im.astype(np.uint8)
for a_ in A:cv2.circle(im,(nx(a_[0]),nx(a_[1])),2 if a_[2]==0 else 1,(40,160,60) if a_[2]==0 else (60,220,160),-1)
for l,h,t in muros:cv2.polylines(im,[px(np.array(l.coords),N)],False,(0,0,255),2,cv2.LINE_AA,4)
cv2.imwrite(f'v_{k}.jpg',cv2.resize(im[::-1,::-1],(1500,1500),interpolation=cv2.INTER_AREA));h_=np.clip(F,0,500)/500;hh=(np.dstack([h_]*3)*255);hh[F<=0]=(120,70,20);cv2.imwrite('/tmp/far.jpg',hh[::-1,::-1].astype(np.uint8));print(round(time.time()-t0,1),'s')

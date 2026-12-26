# Burriana (playa del Arenal): relieve, escolleras, suelo, casas, árboles y horizonte a partir de las máscaras del plano
import numpy as np,cv2,json,math,time
from scipy import ndimage as ni
from scipy.ndimage import gaussian_filter as gf
from scipy.spatial import cKDTree
N=2048;S=1844.;m=S/N;rs=np.random.RandomState(11);ax=((np.arange(N)+.5)/N-.5)*S;X,Z=np.meshgrid(ax,ax)
Q=np.load('bur/mas.npz');mar,roca,arena,calle,edi,verde,huerto,gris=[Q[k] for k in('mar','roca','arena','calle','edi','verde','huerto','gris')]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t
DT=lambda M:cv2.distanceTransform(M.astype(np.uint8),cv2.DIST_L2,5)*m   # distancia desde lo que vale 1 hasta lo que vale 0
def ruido(f,s,o=4):
    r=np.random.RandomState(s);v=0;a=1.
    for i in range(o):
        n=int(np.ceil(S/f*2**i))+3;g=r.rand(n,n).astype(np.float32);v=v+a*(cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)-.5);a*=.5
    return v
nx=lambda v:int(np.clip((v/S+.5)*N,0,N-1))
P=lambda a:np.round((np.asarray(a,float)/S+.5)*N*16-8).astype(np.int32)
def linea(pts,g):I=np.zeros((N,N),np.uint8);cv2.polylines(I,[P(pts)],False,255,max(1,round(g/m)),cv2.LINE_AA,4);return I>127
# ---------- los cuatro espigones ----------
F=lambda u,v:(922-1.4185*u,922-1.4185*v)
ESP={'negre':[F(500,962),F(575,968),F(716,997)],'arenal':[F(836,328),F(925,374),F(1003,415)],'norte':[F(1124,6),F(1170,55),F(1215,98)],'levante':[F(482,955),F(494,1178),F(441,1258)]}
ES=np.zeros((N,N),bool)
for k,g in(('negre',7.),('arenal',6.),('norte',6.),('levante',19.)):ES|=linea(ESP[k],g)
ES|=cv2.dilate(roca.astype(np.uint8),np.ones((5,5)))>0;
# paso del atajo: el espigón se estrecha donde lo cruza la rampa
AT=(-430.,370.);eje=np.array(ESP['arenal']);_d=eje[2]-eje[1];_d/=np.hypot(*_d);la=(X-AT[0])*_d[0]+(Z-AT[1])*_d[1];tr=-(X-AT[0])*_d[1]+(Z-AT[1])*_d[0];tr0=(eje[1][0]-AT[0])*-_d[1]+(eje[1][1]-AT[1])*_d[0];corte=(np.abs(la)<13+np.abs(tr-tr0)*.8)&(np.abs(tr-tr0)>3.1)&(np.abs(tr-tr0)<14);ES&=~corte;mar|=corte&~cv2.dilate(arena.astype(np.uint8),np.ones((5,5))).astype(bool);mar&=~ES;tierra=~mar
# el mar cubre todo lo que el plano no trae al este
l,_=ni.label(mar);
d=np.where(tierra,DT(tierra),-DT(mar));np.save('d_bur.npy',d.astype(np.float32))
solar=tierra&~ES                                   # tierra firme sin espigones
playa=arena.copy();playa=cv2.morphologyEx((playa|(tierra&(ni.uniform_filter(playa.astype(np.float32),31)>.5)&~ES)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0
_da=DT(~arena);playa|=solar&(_da<16)&(d<18)&~((X>112)&(Z<-404));playa&=~ES
dp=DT(~playa);dr=DT(~ES);dn=DT(~(solar&~playa&(dp>6)))  # distancias a la arena, a las escolleras y al resto de la tierra
n1,n2,n3=ruido(80,3),ruido(24,4),ruido(6,5,3);n4=ruido(170,9,3)
# ---------- relieve ----------
# fondo de playa: barra de arena suave; la costa abierta gana hondura poco a poco
def perfil(D):return -np.interp(D,[0,8,20,32,60,130,260,500,900],[.04,.50,1.45,2.35,3.8,5.8,8.4,11.5,14.5])
dps=np.where(dp>0,np.clip(gf(dp,5)-1.2,0,None),0);fondo=perfil(dps)*(1+.10*n1)+.16*n2*ss(8,30,dp);puerto=np.where(dp>5,1.,0.)
hw=-np.minimum(1.2+.62*dn,6.2)+n2*.3;wp=ss(120,215,X)*ss(-395,-430,Z);fondo=lerp(np.maximum(fondo,np.where(dn<30,hw,-99)),np.minimum(-3.,hw),wp)
fondo=np.maximum(fondo,np.where(dr<14,-.05-.62*np.maximum(-d,0),-99));fondo=np.where((dr<9)&(-d>5),np.minimum(fondo,-2.6),fondo)
fondo=np.minimum(fondo,-.05);bo=np.maximum(np.abs(X),np.abs(Z));fondo=lerp(fondo,np.minimum(fondo,-26+n1),ss(S/2-170,S/2-8,bo)*ss(0,80,-d))
# arena: berma, llanura muy ancha y rizada de pisadas; detrás, el paseo a tres metros
ds=np.where(d>0,np.clip(gf(d,5),0,None),0);bermas=np.interp(ds,[0,6,16,34,90,200],[.03,.34,.86,1.36,1.98,2.5]);are=bermas+.16*n2*ss(14,40,d)+.05*n3*ss(8,22,d)
cam=2.75+np.clip(DT(solar)-150,0,900)*.006+.25*n4                    # hacia el interior sube seis metros por kilómetro
w=gf((playa|(mar&(dp<40))).astype(np.float32),4);ter=lerp(cam+n2*.10*(verde|huerto),are,ss(.25,.75,w));qy=1.95;prt=(Z<-250)&(X>60)&~playa;ter=np.where(prt,lerp(ter,qy,ss(-250,-330,Z)),ter)
T=np.where(solar,ter,fondo);bd=solar&~playa&(d<5)&(X>100)&(Z<-300);T=np.where(bd,np.where(d>2.4,qy,lerp(-5.5,qy,np.clip((d-.6)/1.8,0,1))),T)
# escolleras: talud 1:1,5 y coronación irregular; el paso del atajo va más bajo
alto=np.where(X>240,3.3,1.9);dc=np.hypot(X-AT[0],Z-AT[1]);alto=alto-ss(30,13,dc)*.85
di=np.where(ES,DT(ES),-dr);esc=np.minimum(.25+.72*di+.0*n3,alto+.12*n3);T=np.where(ES,np.where(solar&(dr<1),np.maximum(T,esc),esc),T);
mi=(dr>0)&(dr<4)&solar;T=np.where(mi,np.maximum(T,1.4),T)
T=np.where(mar,np.minimum(T,-.05),T);U=T.copy()
R0=json.load(open('c_bur.json'));td=cKDTree(np.column_stack([R0['x'],R0['z']])).query(np.column_stack([X.ravel(),Z.ravel()]),workers=2)[0].reshape(N,N)
print('relieve',T.min().round(1),T.max().round(1));np.savez('out/terr_bur.npz',h=T.astype(np.float32),U=U.astype(np.float32),td=td.astype(np.float32),d=d.astype(np.float32))
# ---------- edificios: los del plano y casas del Grao en sus manzanas ----------
B=np.load('bur/B.npy').astype(int);resid=np.abs(B-np.array((224,223,223))).max(-1)<=5;resid=cv2.morphologyEx(resid.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))>0
E=[]
def pon(a,h,est,tj,y=None):
    a=np.asarray(a,float)
    if np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1])>0:pass
    else:a=a[::-1]
    c=a.mean(0);t=[T[nx(q[1]),nx(q[0])] for q in a]+[T[nx(c[1]),nx(c[0])]];yb=float(np.clip(np.median(t),1.6,None));E.append((a,min(min(t),yb),yb,h,est,rs.randint(0,256),tj))
QUITA=[F(209,622),F(137,660)]          # iglesia y mercado: se modelan aparte
cs,_=cv2.findContours(edi.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);ne=0
for c in cs:
    r=cv2.minAreaRect(c);a=(cv2.boxPoints(r)+.5)/N*S-S/2;w_,h_=r[1][0]*m,r[1][1]*m;cen=a.mean(0)
    if w_*h_<60 or min(w_,h_)<5 or any(math.hypot(cen[0]-q[0],cen[1]-q[1])<20 for q in QUITA):continue
    pto=cen[1]<-60 and cen[0]>200;pon(a,(6.5 if w_*h_>400 else 5.) if pto else (5. if d[nx(cen[1]),nx(cen[0])]<200 else 9.),7 if pto and w_*h_>350 else 2,0);ne+=1
man=resid&~edi&tierra&~(verde|huerto|playa);man=cv2.erode(man.astype(np.uint8),np.ones((3,3)));l,k=ni.label(man);ocu=np.zeros((N,N),np.uint8);nc=0
AV=[F(170,600),F(330,488),F(545,325),F(800,140),F(980,0)];avd=DT(~linea(AV,2))
for i in range(1,k+1):
    M=(l==i)
    A=M.sum()*m*m
    if A<350:continue
    cs,_=cv2.findContours(M.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);r=cv2.minAreaRect(max(cs,key=cv2.contourArea));C=(cv2.boxPoints(r)+.5)/N*S-S/2;e1,e2=C[1]-C[0],C[2]-C[1]
    if A>30000:e1=np.array((.83,-.56));e1=np.array(F(545,325))-np.array(F(330,488));e2=np.array((-e1[1],e1[0]));u=C@(e1/np.linalg.norm(e1));v=C@(e2/np.linalg.norm(e2));L1,L2=np.ptp(u),np.ptp(v);e1/=np.linalg.norm(e1);e2/=np.linalg.norm(e2);o=e1*u.min()+e2*v.min()
    else:
        if np.linalg.norm(e1)<np.linalg.norm(e2):e1,e2=e2,e1
        L1,L2=np.linalg.norm(e1),np.linalg.norm(e2);e1,e2=e1/L1,e2/L2;o=min(C,key=lambda q:q@e1+q@e2)
    pb=13.5;nb=max(1,round(L2/pb));pb=L2/nb;fila=0
    for j in range(nb):
        if nb>3 and j%5==4:continue                # patios y calles interiores
        u0=0
        while u0<L1:
            c0=o+e1*(u0+6)+e2*(j+.5)*pb;
            if abs(c0[0])>S/2-8 or abs(c0[1])>S/2-8:u0+=10;continue
            av=avd[nx(c0[1]),nx(c0[0])];gr=av<32 and rs.rand()<.55;w_=rs.uniform(17,26) if gr else rs.uniform(7.5,13);p_=min(pb-.4,13.) if gr else min(pb-.3,rs.uniform(9.5,12.5))
            a=np.array([o+e1*(u0+q[0]*w_)+e2*((j+.5)*pb+q[1]*p_/2) for q in((0,-1),(1,-1),(1,1),(0,1))]);I=np.zeros((N,N),np.uint8) if 0 else None
            pts=[(x_,z_) for x_ in(0,.5,1) for z_ in(-1,0,1)];ok=all(abs((o+e1*(u0+q[0]*w_)+e2*((j+.5)*pb+q[1]*p_/2)))[t]<S/2-6 for q in pts for t in(0,1)) and np.mean([M[nx((o+e1*(u0+q[0]*w_)+e2*((j+.5)*pb+q[1]*p_/2))[1]),nx((o+e1*(u0+q[0]*w_)+e2*((j+.5)*pb+q[1]*p_/2))[0])] for q in pts])>.86
            if ok and rs.rand()<(.90 if av<240 else .72):
                h=rs.choice([13.2,16.4,19.6,22.8]) if gr else rs.choice([4.1,7.2,7.2,7.2,10.2]);pon(a,round(h*rs.uniform(.97,1.03),1),0 if h>12 else 2,1 if(h<11 and rs.rand()<.42) else 0);cv2.fillPoly(ocu,[P(a)],255,cv2.LINE_8,4);nc+=1
            u0+=w_+(rs.uniform(3,9) if (av>150 and rs.rand()<.4) else .05)
print('edificios',ne,'casas',nc)
# ---------- suelo ----------
asf=np.zeros((N,N),np.uint8);pav=np.zeros((N,N),np.uint8);sar=np.zeros((N,N),np.uint8)
cg=cv2.morphologyEx(calle.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7)));asf[(cg>0)]=255;ur=cv2.dilate((resid|(cg>0)).astype(np.uint8),np.ones((5,5)))>0;pav[ur&tierra]=255
prt2=solar&(Z<-60)&(X>150)&~playa&~verde;pav[prt2]=255;pav[(solar&(gris)&~resid&~verde)]=255
pin=lambda I,pts,g,v=255:cv2.polylines(I,[P(pts)],False,v,max(1,round(g/m)),cv2.LINE_AA,4)
PASEO=[F(452,742),F(486,682),F(520,605),F(575,515),F(620,446),F(700,352),F(770,250)]          # Vial vora Passeig Marítim
OF=lambda L,o:[(p[0]+o*nz[0],p[1]+o*nz[1]) for p,nz in zip(L,[(lambda t:(-t[1]/np.hypot(*t),t[0]/np.hypot(*t)))(np.array(L[min(i+1,len(L)-1)])-np.array(L[max(i-1,0)])) for i in range(len(L))])]
pin(pav,PASEO,21);pin(asf,PASEO,7.5)
for a,b in((F(320,470),F(482,672)),(F(425,418),F(540,580)),(F(530,322),F(617,446)),(F(735,190),F(770,245)),(F(170,600),F(330,488)),(F(330,488),F(545,325)),(F(545,325),F(800,140)),(F(800,140),F(985,-5)),(F(0,755),F(170,605))):pin(pav,[a,b],13);pin(asf,[a,b],8)
for u,v,r in((166,606,15),(270,146,14),(619,446,11),(771,245,11),(482,672,11)):
    c=tuple(int(t) for t in P(F(u,v)));cv2.circle(asf,c,int(r/m*16),255,-1,cv2.LINE_AA,4);cv2.circle(asf,c,int(r*.5/m*16),0,-1,cv2.LINE_AA,4);cv2.circle(pav,c,int(r*.5/m*16),0,-1,cv2.LINE_AA,4)
sar[playa&(d>-3)]=255;sar[(dp<4)&solar&~(pav>0)]=255;sar[(d<=0)&(dp<60)]=255
# pasarelas de madera sobre la arena (las del plano)
PAS=[(F(548,585),F(612,632)),(F(522,636),F(583,675)),(F(480,706),F(553,755)),(F(620,473),F(665,505)),(F(918,90),F(940,118)),(F(790,233),F(842,268))]
for a,b in PAS:pin(sar,[a,b],2.6,0);pin(pav,[a,b],2.4)
pav[sar>0]=0;asf[sar>0]=0;sar[ES|((dr<2)&(d<4))]=255;asf[ES|((dr<2)&(d<4))]=255
vl=np.array([F(u,v) for u,v in((478,958),(488,1178),(440,1250))]);pin(sar,vl,5.5,0);pin(asf,vl,5.,255);pin(pav,vl,5.5,255)
pav[verde|huerto]=0;pav[(verde|huerto)&(asf>0)]=255
G=np.dstack([sar,pav,asf]);G=cv2.GaussianBlur(G,(0,0),.8);ed=(ocu>0)|edi;G[ed]=(0,255,255);G[T<-2.5]=(0,0,0);cv2.imwrite('out/suelo_bur.webp',G[::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
# ---------- árboles ----------
A=[]
def fila(l,paso,t,off=0):
    L=np.array(OF(l,off) if off else l,float);s=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]
    for q in np.arange(0,s[-1],paso):
        x,z=np.interp(q,s,L[:,0])+rs.uniform(-.4,.4),np.interp(q,s,L[:,1])+rs.uniform(-.4,.4)
        if abs(x)<S/2-4 and abs(z)<S/2-4 and T[nx(z),nx(x)]>.8 and not ed[nx(z),nx(x)]:A.append((x,z,t))
fila(PASEO,9.5,1,8.4);fila(PASEO,9.5,1,-8.4)
for a,b in((F(170,600),F(330,488)),(F(330,488),F(545,325)),(F(545,325),F(800,140)),(F(800,140),F(985,-5))):fila([a,b],16,1,7.4);fila([a,b],16,0,-7.4)
libre=(ed==0)&(asf<60)&(pav<60)&(sar<60)&(d>30);
# campos del festival: solo arbolado en los bordes, para dejar sitio al camping
bosq=np.zeros((N,N),np.uint8);cv2.fillPoly(bosq,[P([F(u,v) for u,v in((560,318),(735,200),(768,262),(636,430))])],1,cv2.LINE_8,4);bosq=(bosq>0)&verde
db=DT(verde);can=np.vstack([np.argwhere(libre&bosq&(rs.rand(N,N)<.010)),np.argwhere(libre&verde&~bosq&(db<9)&(db>2)&(rs.rand(N,N)<.012))]);rs.shuffle(can)
for j,i in can[:1500]:A.append((ax[i],ax[j],0 if rs.rand()<.8 else 2))
# naranjos en marco de plantación
a_=.71;u_=np.arange(-1400,1400,5.6)
for p in u_:
    for q in u_:
        x,z=p*math.cos(a_)-q*math.sin(a_),p*math.sin(a_)+q*math.cos(a_)
        if abs(x)<S/2-6 and abs(z)<S/2-6 and huerto[nx(z),nx(x)] and libre[nx(z),nx(x)] and rs.rand()<.93:A.append((x+rs.uniform(-.3,.3),z+rs.uniform(-.3,.3),2))
can=np.argwhere((ed==0)&(asf<60)&resid&(d>40)&(rs.rand(N,N)<.0016));rs.shuffle(can)
for j,i in can[:700]:A.append((ax[i],ax[j],0 if rs.rand()<.55 else 1 if rs.rand()<.35 else 2))
A=np.array(A);keep=[];T2=cKDTree(A[:,:2]);us=np.zeros(len(A),bool)
for i in range(len(A)):
    if us[i]:continue
    keep.append(i)
    for j in T2.query_ball_point(A[i,:2],3.2):us[j]=True
A=A[keep];print('árboles',len(A),(A[:,2]==1).sum(),(A[:,2]==2).sum())
# ---------- horizonte: llanura de La Plana y sierras. Las cumbres van a 10-11 km con la altura que da el mismo ángulo que en la realidad ----------
n=400;w0,z0,dd,fk=24000.,-12000.,24000.,4.;FX,FZ=np.meshgrid((np.arange(n)/(n-1)-.5)*w0,z0+np.arange(n)/(n-1)*dd)
# costa: la del plano dentro del cuadro y, fuera, la línea medida en el plano general (rumbo N30E hacia Castelló y S25O hacia Nules)
cz=np.array([-12000,-9000,-6000,-3500,-1800,-922,-500,440,915,1700,3000,5000,8000,12000.]);cx=np.array([5400,3950,2560,1500,930,640,140,-290,-660,-960,-1500,-2300,-3300,-4600.]);co=np.interp(FZ,cz,cx);du=FX-co
def fr(x,y,s):
    r=np.random.RandomState(s);v=0;a=1.
    for i in range(6):
        t=r.uniform(0,6.28,3);k=2**i;v=v+a*np.sin(x*k+t[0]+1.3*np.sin(y*k*.8+t[1]))*np.sin(y*k*.9+t[2]);a*=.52
    return v
az=np.degrees(np.arctan2(FX,FZ))%360;rr=np.hypot(FX,FZ)   # acimut hacia poniente: 0 norte, 90 oeste, 180 sur
# (acimut hacia el oeste, anchura, ángulo de elevación en grados) de las cumbres vistas desde la playa
PK=[(355,10,1.55),(343,5,1.25),(8,8,1.1),(22,8,1.35),(36,7,1.8),(47,6,1.5),(58,8,1.25),(70,7,1.5),(82,6,2.05),(90,5,2.35),(97,5,2.0),(105,6,2.45),(113,5,1.9),(122,6,1.65),(131,6,1.25),(141,8,.9),(153,8,.6)]
el=np.zeros_like(FX)
for a,b,h in PK:
    q=(az-a+180)%360-180;el=np.maximum(el,h*np.exp(-(q/b)**2))
cr=ss(6900,10300,rr)*ss(11900,10700,rr);H=np.tan(np.radians(el))*10500*cr*(1+.20*fr(FX/900,FZ/900,4)+.10*fr(FX/260,FZ/260,8))
# monte cercano de Nules y La Vilavella
H=np.maximum(H,150*np.exp(-((FX-7600)/900)**2-((FZ+3400)/1100)**2)*(1+.35*fr(FX/400,FZ/400,3)));Fh=np.where(du>0,2.6+np.clip(du,0,9000)*.004+np.maximum(H,0),-30)
Fh=np.where((np.abs(FX)<S/2+16)&(np.abs(FZ)<S/2+16),-45,Fh);bo=np.maximum(np.abs(FX),np.abs(FZ));q=(bo<S/2+75)&(bo>S/2-75);Tb=ni.map_coordinates(T,[(np.clip(FZ,-S/2+6,S/2-6)/S+.5)*N-.5,(np.clip(FX,-S/2+6,S/2-6)/S+.5)*N-.5],order=1,mode='nearest')
Fh=np.where(q,np.where(Tb>.5,np.where(bo<S/2+3,Tb-.7,3.),-30),Fh);print('horizonte',Fh.max().round())
q_=lambda a:np.round(np.asarray(a)*10).astype(np.int16)
np.savez('out/ciu_bur.npz',Hv=np.zeros((0,2),np.int16),Hn=np.zeros(0,np.uint16),Ev=q_(np.concatenate([e[0] for e in E])),En=np.array([len(e[0]) for e in E],np.uint8),Eh=np.array([[round(e[1]*10),round(e[2]*10),round(e[3]*10),e[4],e[5],e[6]] for e in E],np.int16),Wv=np.zeros((0,2),np.int16),Wn=np.zeros(0,np.uint16),Wh=np.zeros((0,2),np.int16),Tr=np.column_stack([q_(A[:,0]),q_(A[:,1]),A[:,2].astype(np.int16)]),F=Fh.astype(np.float32),Fm=np.array([w0,z0,dd,fk],float))
# ---------- escollera: bloques por los taludes ----------
I=[];nm=['boulder_01','namaqualand_boulder_02'];cand=(np.abs(di)<7.5)&(T>-1.9)&(T<3.6)&((d<7)|(T>-9))
for nme,L in ESP.items():
    L=np.array(L);s=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))];an={'levante':9.5}.get(nme,3.4);gr=1.25 if nme=='levante' else 1.
    if nme=='levante':s_max=s[-1]
    q0=0
    while q0<s[-1]+an:
        qq=min(q0,s[-1]);p=np.array((np.interp(qq,s,L[:,0]),np.interp(qq,s,L[:,1])));j=min(np.searchsorted(s,qq,side='right'),len(L)-1);t=(L[j]-L[j-1])/np.hypot(*(L[j]-L[j-1]));p=p+t*(q0-qq);n_=np.array((-t[1],t[0]))
        for f in np.arange(-an-3.2,an+3.3,1.45*gr):
            if nme=='levante' and abs(f)<4.6:continue
            x,z=p+n_*(f+rs.uniform(-.5,.5))+t*rs.uniform(-.5,.5)
            if abs(x)>S/2-3 or abs(z)>S/2-3:continue
            h=T[nx(z),nx(x)]
            if h<-1.7 or rs.rand()<.10 or(solar[nx(z),nx(x)] and d[nx(z),nx(x)]>8):continue
            cr_=math.hypot(x-AT[0],z-AT[1])<16;s_=(rs.uniform(.6,.85) if cr_ else rs.uniform(1.0,1.6)*gr);I.append([nm[int(rs.rand()<.5)],round(x,2),round(h-.20*s_,2),round(z,2),round(rs.uniform(0,6.28),2),round(rs.uniform(-.5,.5),2),round(rs.uniform(-.5,.5),2),round(s_,2),round(rs.uniform(.6,.85),2)])
        q0+=1.7*gr
json.dump(I,open('out/inst_bur.json','w'));print('escollera',len(I))
json.dump({'PASEO':PASEO,'PAS':PAS,'ESP':ESP},open('bur/lineas.json','w'))
# ---------- vista ----------
gy,gx=np.gradient(T,m);L_=np.clip((gx*.5+gy*.4+1)/np.sqrt(1+gx**2+gy**2),0,1.4);im=G[...,::-1].astype(float);b=np.zeros((N,N,3));b[...]=(120,150,90);b[G[...,1]>90]=(170,170,170);b[G[...,2]>90]=(70,70,75);b[G[...,0]>90]=(228,208,150);b[(G[...,0]>90)&(G[...,2]>90)]=(120,115,110);b[ed]=(190,90,70);b=b*L_[...,None]
k=ss(0,-9,T)[...,None];b=np.where((T<0)[...,None],(1-k)*np.array((120,200,200))+k*np.array((25,70,110)),b).clip(0,255).astype(np.uint8)
for x,z,t in A:cv2.circle(b,(nx(x),nx(z)),3,((40,110,40),(20,160,60),(70,140,50))[int(t)],-1)
c=np.column_stack([R0['x'],R0['z']]);cv2.polylines(b,[P(c)],True,(255,60,20),4,cv2.LINE_AA,4)
cv2.imwrite('v_bur.jpg',cv2.resize(b[::-1,::-1,::-1],(1400,1400),interpolation=cv2.INTER_AREA))

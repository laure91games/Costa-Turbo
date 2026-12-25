# Construye un lugar real: relieve, muelles, edificios, suelo, arboles y horizonte
from base import *
import sys,time,collections
from shapely.strtree import STRtree
from shapely.geometry import MultiLineString
k=sys.argv[1];c=LUG[k][0];D=carga(k);W=agua(k);d=np.load(f'd_{k}.npy').astype(float);R0=json.load(open(f'c_{k}.json'));rs=np.random.RandomState(5)
from scipy.spatial import cKDTree
td=cKDTree(np.column_stack([R0['x'],R0['z']])).query(np.column_stack([X.ravel(),Z.ravel()]),workers=2)[0].reshape(N,N)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t
def ruido(f,s,o=4):
    r=np.random.RandomState(s);v=0;a=1.
    for i in range(o):
        m=int(np.ceil(S/f*2**i))+3;g=r.rand(m,m).astype(np.float32);v=v+a*(cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)-.5);a*=.5
    return v
H0=dem(k+'5',k,X,Z,sg=1.1);nivel={'mal':0,'ner':0,'sev':1.,'umb':0}[k];H0=H0-nivel
B0=box(-S/2,-S/2,S/2,S/2);muros=[]   # (linea, altura superior, base)
def bordes(P,lado=1):
    G=[]
    for p in(P.geoms if hasattr(P,'geoms') else [P]):
        for r in[p.exterior,*p.interiors]:G.append(LineString(r.coords))
    u=unary_union(G).intersection(B0.buffer(-1.5));u=linemerge(u) if u.geom_type!='LineString' else u;return [g for g in(u.geoms if hasattr(u,'geoms') else [u]) if g.length>3]
sp=lambda z,a:np.where(z<0,a,0)
if k=='mal':
    q=2.1;playa=(X<-255)&(Z>-425)&(X+Z*.55<-150)&(d>-2000)
    tierra=np.maximum(q,lerp(q,np.maximum(q,H0),ss(18,60,d)))
    cerro=ss(6,16,H0);tierra=lerp(tierra,H0+ruido(38,3)*2.2*cerro,cerro)
    T=np.where(d>3.6,tierra,np.where(d>1.2,lerp(-9,q,(d-1.2)/2.4),-9.+ruido(40,4)*.8));U=np.where(d>.2,tierra,-9.+ruido(40,4)*.8)
    # playa de la Malagueta y escollera exterior
    ext=(X<-255)&(Z<420)&~((X>-330)&(Z<-430)&(d>0)&(X+350>(-Z-430)*0.12));de=np.where(d>0,np.minimum(d*.05,2.2),d*.055-.1)
    bp=ss(-250,-262,X)*ss(0,1,((X<-262)&((d<0)|(d<70))).astype(float))*((Z>-440)|(d<0));lej=cv2.distanceTransform((W.contains(Point(0,0)) and (pinta([p for p in(W.geoms if hasattr(W,'geoms') else [W]) if p.contains(Point(60,-100))])==0)).astype(np.uint8),cv2.DIST_L2,5)*S/N
    m=(lej>62)&(d<62);T=np.where(m,np.where(d>0,np.minimum(tierra,.1+d*.055),np.maximum(d*.06,-11)),T);U=np.where(m,T,U)
    puerto=[p for p in(W.geoms if hasattr(W,'geoms') else [W]) if p.contains(Point(60,-100))][0]
    for l in bordes(puerto):muros.append((l,q,0))
elif k=='sev':
    calle=np.maximum(H0,4.9);calle=lerp(4.9,calle,ss(35,150,d))
    # orilla: paseo bajo junto al agua y muro hasta la calle; al sur de San Telmo, talud con vegetacion
    P0,P1=np.array([310,424]),np.array([-207,-172]);v=P1-P0;L=np.linalg.norm(v);v=v/L;s=(X-P0[0])*v[0]+(Z-P0[1])*v[1];lado=(X-P0[0])*-v[1]+(Z-P0[1])*v[0]  # >0 orilla de Sevilla
    este=lado>0
    urb=ss(-60,-40,s)*ss(L+20,L-6,s);an=np.where(este,17.,8.)
    bajo=1.35;esc=np.where(d<an,bajo,calle);tal=np.where(d<4,.9,lerp(.9,calle,ss(3,26,d)))+ruido(14,7)*.5*ss(3,8,d)*ss(40,20,d)
    tierra=lerp(tal,esc,urb>.5);T=np.where(d>3.4,tierra,np.where(d>1.,lerp(-6,np.minimum(tierra,1.35),(d-1.)/2.4),-6+ruido(30,8)*.6));U=np.where(d>.2,np.maximum(tierra,1.),-6+ruido(30,8)*.6)
    # el terreno de la calle queda detras del muro superior
    T=np.where((urb>.5)&(d>an-3.2)&(d<an+6.2),lerp(bajo-.6,calle,ss(an+3.6,an+6.2,d)),T)
    for l in bordes(W):muros.append((l,1.35,0))
    zona=lambda a:[box(-2000,-2000,2000,2000)]
    for nm,lad,w in(('e',1,17.),('o',-1,8.)):
        g=bordes(W.buffer(w,join_style=2,mitre_limit=2))
        for l in g:
            C2=np.array(l.segmentize(6).coords);s2=(C2[:,0]-P0[0])*v[0]+(C2[:,1]-P0[1])*v[1];l2=(C2[:,0]-P0[0])*-v[1]+(C2[:,1]-P0[1])*v[0];ok=(s2>-50)&(s2<L+8)&(l2*lad>0);i=0
            while i<len(ok):
                if ok[i]:
                    j=i
                    while j+1<len(ok) and ok[j+1]:j+=1
                    if j-i>2:muros.append((LineString(C2[i:j+1]),4.95,1))
                    i=j+1
                else:i+=1
elif k=='umb':
    playas=[p for e in D['O'] if e[1].get('nat')=='beach' for p in polis(e,c)];n1,n2,n3=ruido(70,3),ruido(22,4),ruido(7,5,3)
    # espigón completo: arranca en La Canaleta y acaba en la baliza
    DQ=[(-385,-137),(-440,-205),(-500,-280),(-535,-350),(-541,-390),(-528,-440)]+ESPIGON;I=np.full((N,N),255,np.uint8);cv2.polylines(I,[px(np.array(DQ,float),N)],False,0,1,cv2.LINE_8,4);dq=cv2.distanceTransform(I,cv2.DIST_L2,5)*S/N
    I=np.full((N,N),255,np.uint8);cv2.polylines(I,[px(np.array(ESPIGON,float),N)],False,0,1,cv2.LINE_8,4);dl=cv2.distanceTransform(I,cv2.DIST_L2,5)*S/N
    marisma=np.where(X<np.interp(Z,[-900,-100,60,130,400,900],[-560,-560,-590,-560,-380,60]),1.,0.);marisma[(Z<-470)]=0
    # el mar queda a poniente del espigón y de su prolongación; la ría, a levante
    ez=np.array(ESPIGON[::-1]);xl=np.interp(Z,ez[:,1],ez[:,0]);xp=np.interp(X,[-505,-430,-200,100,270,560,930],[-476,-418,-340,-232,-165,-10,195])
    mar=np.where(np.where((Z<-478)|(X<-505),X>xl,Z<xp+40),1.,ss(-330,-588,Z));mar=gf(mar,9)
    hs=.085*-d+n1*1.1*ss(20,80,-d);hs=np.minimum(hs,11+n1*1.5);hr=np.minimum(.16*-d,4.9+n1*1.5*ss(18,50,-d)+n2*.3*ss(10,30,-d));fondo=-np.maximum(lerp(hr,hs,mar),.04);fondo=lerp(fondo,np.minimum(fondo,-26+n1),ss(S/2-190,S/2-8,np.maximum(np.abs(X),np.abs(Z)))*ss(0,60,-d))
    # pie del dique: escollera hasta el fondo
    ped=np.where(dq<30,1.,0.);fondo=np.where((d<=0)&(ped>0),np.minimum(-.04,np.maximum(fondo,.55*d-.05)*1.0),fondo);fondo=np.where((d<=0)&(ped>0)&(-d>5.5),np.minimum(fondo,-3.),fondo)
    suelo=np.maximum(H0,1.6)+n2*.25*ss(20,50,d);duna=ss(30,60,d)*np.where(mar>.5,1,0);suelo+=duna*np.maximum(n2,-.1)*2.2*ss(0,1,np.where((Z<20)&(X<200),1.,0.))
    playa_=.05+.052*np.maximum(d,0);ladera=np.where(marisma>0,.08+.42*np.maximum(d,0)+n3*.2,playa_)
    tierra=np.minimum(ladera,np.where(marisma>0,2.05+n2*.55,suelo))
    pd_=.12+.66*np.maximum(d,0);cor=2.55-1.6*ss(24,9,np.hypot(X+464,Z+543));dk=np.minimum(pd_,cor);w_=ss(17,11,dq);tierra=np.where(dl<11,dk,lerp(tierra,np.minimum(pd_,np.maximum(tierra,2.6)),w_))
    T=np.where(d>0,tierra,fondo);U=T
else:
    import ner_det as nd,orto
    playas=[p for e in D['O'] if e[1].get('nat')=='beach' and e[1].get('n') not in('Playa Calahonda','Playa del Chorrillo','Playa Carabeo','Playa Carabeillo','Playa La Caletilla','Playa Burriana') for p in polis(e,c)]+[nd.BURR]+list(nd.ARENA.values());pl=pinta([p.buffer(1.) for p in playas]).astype(np.float32)/255;pl=gf(pl,1.3)
    OI,OM=orto.malla();ver_=np.where(OM,orto.verdor(OI),0)
    n1,n2,n3=ruido(70,3),ruido(22,4),ruido(8,5,3)
    # el modelo del terreno (malla de 5 m) redondea los cortados: se devuelven a su verticalidad allí donde hay desnivel fuerte en poca distancia
    k1=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25));hb=np.where(d>0,H0,0).astype(np.float32);lo_=gf(cv2.erode(hb,k1),5);hi_=gf(cv2.dilate(hb,k1),5);des=hi_-lo_;tt=np.clip((H0-lo_)/np.maximum(des,.5),0,1);ce_=.46+n3*.42+n2*.16;tq=ss(-.17,.17,tt-ce_);rep=.16*np.floor(tq*3.2+n3*.9)/3.2+.84*tq;esq=ss(6.5,10.5,des)*ss(210,150,d)*ss(1,4,d)
    TAL_=pinta([Polygon([(30,247),(8,246),(-22,245),(-44,247),(-50,262),(-20,268),(2,266),(24,262)]).buffer(3)]).astype(np.float32)/255;esq=esq*(1-gf(TAL_,2));H0=lerp(H0,lo_+des*np.clip(rep,0,1),esq*.92);print('cortados',int((esq>.5).sum()*(S/N)**2),'m2')
    cd=ss(1.5,9,H0)*ss(.5,.0,pl);suave=.02+.055*np.maximum(d,0);roca=np.maximum(H0*ss(0,3,d)+(n2*3.4+n3*1.4)*ss(1,6,d)*ss(3,9,H0)*np.exp(-np.maximum(d-10,0)/30),.4*ss(0,2,d))
    tierra=lerp(np.minimum(suave,np.maximum(H0,1.2)+.8),roca,cd)
    cerca=gf(cd*(d>0)*(d<14).astype(float),9);cerca/=cerca.max()+1e-6
    mar=-np.minimum(26,lerp((.06+.155*-d) if k=='ner' else .05+.085*-d,1.2+.26*-d,ss(.05,.35,cerca)*ss(70,10,-d)))+n1*1.6*ss(4,30,-d)+n2*.5*ss(2,10,-d);T=np.where(d>0,tierra,np.minimum(mar,-.05));T=np.maximum(T,-27+n1)
    # paseos: cinta llana a media ladera
    for a,w in nd.SENDAS:
        g=LineString(a);t=np.arange(0,g.length+.5,1.);Q=np.array([g.interpolate(v).coords[0] for v in t]);h=gf(np.array([H0[int((q[1]/S+.5)*N),int((q[0]/S+.5)*N)] for q in Q]),4);h=np.clip(h,3.4,5.3);dd_,ii=cKDTree(Q).query(np.column_stack([X.ravel(),Z.ravel()]),distance_upper_bound=7,workers=2);dd_=dd_.reshape(N,N);yy=h[np.minimum(ii,len(h)-1)].reshape(N,N);T=lerp(yy,T,ss(w*.5+.2,w*.5+2.6,np.where(np.isfinite(dd_),dd_,99)));nd.ALT=(Q,h);print('senda',h.min().round(1),h.max().round(1))
    # Balcón de Europa: plaza llana, cortado hasta el paseo de abajo y ladera ajardinada a levante
    ql=pinta([Polygon(nd.PLAZA_T).buffer(0)]);dq=cv2.distanceTransform(255-ql,cv2.DIST_L2,5)*S/N;di_=cv2.distanceTransform(ql,cv2.DIST_L2,5)*S/N;g=LineString([p[:2] for p in nd.PASEO]);t=np.arange(0,g.length,.8);Q=np.array([g.interpolate(v).coords[0] for v in t]);cu=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array([p[:2] for p in nd.PASEO]),axis=0).T))];hQ=np.interp(t,cu,[p[2] for p in nd.PASEO]);tr_=cKDTree(Q);dc,ii=tr_.query(np.column_stack([X.ravel(),Z.ravel()]),distance_upper_bound=60,workers=2);dc=np.where(np.isfinite(dc),dc,99).reshape(N,N);hp=hQ[np.minimum(ii,len(hQ)-1)].reshape(N,N)
    PQ=pinta([Polygon(nd.PLAZA_T+[(330,60),(330,-20)]).buffer(0).union(Polygon([p[:2] for p in nd.PASEO]+[(303,-9),(306,2),(310,60)]).buffer(0))]);dentro=(PQ>0)&(ql==0)&(X<303)
    lev=ss(-14,2,Z);tl=np.clip((dc-2.3)/np.maximum(dc-2.3+dq,.6),0,1);talud=hp+(16.8-hp)*tl**.85+n3*.8*np.sin(np.pi*tl);corte=hp+ss(0,5,dc-2.2)*1.3+n3*.35;zb=lerp(corte,np.maximum(corte,talud),lev)
    T=np.where(dentro,zb,T);T=np.where((dc<2.3)&(ql==0),hp,T);fu=(~dentro)&(ql==0)&(dc>=2.3)&(dc<16)&(Z<30);T=np.where(fu,np.minimum(T,hp-.4-(dc-2.3)*.75),T);T=np.where(ql>0,np.where(di_>.9,nd.YP-.25,np.minimum(zb+1.,nd.YP-1.5)),T)
    T=np.where((T>1.)&(T<30)&(np.abs(X-275)<45)&(np.abs(Z-5)<60)&(ql==0)&(dc>2.6),gf(T,.7),T)
    # peñascos: el terreno sube por dentro de la roca escaneada
    rn=ruido(6.5,21,3)
    for p,h in nd.ROCAS+[(p.buffer(-2),h*.8) for p,h in nd.LOMAS]:
        m=pinta([p]);di=cv2.distanceTransform(m,cv2.DIST_L2,5)*S/N;rm=max(di.max(),.9);pr=1-(1-np.clip(di/(rm*.95),0,1))**2.2;T=np.where(m>0,np.maximum(T,h*.80*pr*(1+rn*.22)-.4),T)
    U=T
print(k,'relieve',T.min().round(1),T.max().round(1));t0=time.time()
np.savez(f'out/terr_{k}.npz',**({'ver':ver_.astype(np.float32),'om':OM} if k=='ner' else {}),h=T.astype(np.float32),U=U.astype(np.float32),td=td.astype(np.float32),d=d.astype(np.float32))
# ---------- edificios ----------
O=[(e[1],p) for e in D['O'] if('b' in e[1] or 'p' in e[1]) for p in polis(e,c)]
part=[(u,p) for u,p in O if 'p' in u];base=[(u,p) for u,p in O if 'p' not in u];tr=STRtree([p for _,p in part]) if part else None
def alt(u):
    h=num(u.get('h'))
    if h:return h
    l=num(u.get('l'))
    if l is not None:return max(1,l)*3.15+.9
    return None
nx=lambda v:int(np.clip((v/S+.5)*N,0,N-1))
fin=[]
for u,p in base:
    if tr is not None:
        ii=tr.query(p);cub=sum(part[i][1].intersection(p).area for i in ii)
        if cub>.55*p.area:continue
    fin.append((u,p))
for u,p in part:
    if (num(u.get('ml'),0) or 0)>0 and k=='mal' and False:continue
    fin.append((u,p))
QUITA={'mal':[(-366,329,9),(284,492,6)],'sev':[(-225,-12,9),(-42,382,62),(-558,407,12),(370,358,6),(1013,979,30)],'ner':[(320,3,17),(301,63,7),(-588,747,27),(66,238,4),(43,261,3),(36,267,3),(-30,281,4),(-64,269,4)],'umb':[(335,505,9),(258,495,14),(-108,-278,9),(-190,-287,30),(-273,36,9)]}[k]   # monumentos que se modelan aparte
E=[]  # (anillo, base, alto, estilo, color, semilla)
def alt_def(u,p,x,z,dw):
    r=rs.rand()
    if k=='ner':return [4.,7.,7.,9.9][int(r*4)] if p.area<420 else (7. if r<.5 else 10.)
    if k=='sev':
        lx,lz=x+c[0],z+c[1]
        if lz<-430 and lx<330 and lx>-240:return 26+r*3
        if lx<-150 and lz<-150:return 11+r*6
        return [10.2,13.4,13.4,16.5][int(r*4)] if dw>20 else 10.
    return 7+r*6
if k=='umb':
    # el plano solo trae los edificios grandes: los chalets se reparten por las manzanas reales
    CL_=[LineString(dec(e[2][0],c)) for e in D['O'] if e[1].get('hw') and e[0]==1 and len(e[2][0])>=4]
    vis=box(-S/2,-S/2,S/2,S/2);red=unary_union([l for l in CL_ if l.intersects(vis)]);cost=[l for l in bordes(W)]
    no=unary_union([p.buffer(4) for e in D['O'] if e[1].get('nat') in('beach','wood','scrub') or e[1].get('le') in('park','pitch','garden','marina','swimming_pool','track','sports_centre') or e[1].get('lu') in('grass','village_green','cemetery','recreation_ground') for p in polis(e,c)]+[p.buffer(5) for _,p in fin if p.intersects(vis)]+[Point(335,505).buffer(45),Point(258,495).buffer(26)])
    man=[p for p in polygonize(unary_union([red,vis.exterior,*cost])) if 500<p.area<60000 and vis.contains(p.representative_point()) and d[nx(p.representative_point().y),nx(p.representative_point().x)]>20];nc=0
    for p in man:
        x,z=p.centroid.x,p.centroid.y
        if x<-300 or(z<-75 and x<330):continue
        centro=z>560 or(z>430 and x>560);q=p.buffer(-(4.5 if centro else 6.5)).difference(no)
        if q.area<90:continue
        m=p.minimum_rotated_rectangle;C=np.array(m.exterior.coords)[:4];e1,e2=C[1]-C[0],C[2]-C[1]
        if np.linalg.norm(e1)<np.linalg.norm(e2):e1,e2=e2,e1
        L1,L2=np.linalg.norm(e1),np.linalg.norm(e2);e1,e2=e1/L1,e2/L2;o=min(C,key=lambda v:v@e1+v@e2);pa,pb=(10.4,14.) if centro else (16.5,17.);na,nb=max(1,int(L1/pa)),max(1,int(L2/pb));pa,pb=L1/na,L2/nb
        for i in range(na):
            for j in range(nb):
                if rs.rand()<.10:continue
                w,h_=(pa+.02,rs.uniform(10,12.5)) if centro else (rs.uniform(9.5,13),rs.uniform(8,11));u0,v0=(i+.5)*pa+(0 if centro else rs.uniform(-2,2)),(j+.5)*pb+(0 if centro else rs.uniform(-2,2))
                r=Polygon([o+e1*(u0+a*w/2)+e2*(v0+b*h_/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
                if q.contains(r) or(q.intersection(r).area>.93*r.area):fin.append(({'b':'house','ch':1,'h':str(round(rs.choice([7.2,7.2,10.] if centro else [3.9,6.7,6.7,7.2]),1))},r));nc+=1
    print('manzanas',len(man),'chalets',nc)
    TOR={'Everluz':46,'Altavista':37,'Cormor':31,'Brisamar':18,'Puntamar':34,'Océano':34,'Curacao':34,'Bonaire':34,'Pato Rojo':16,'Pato Amarillo':19}
def corta(p,a0,b0):
    m=p.minimum_rotated_rectangle;C=np.array(m.exterior.coords)[:4];e1,e2=C[1]-C[0],C[2]-C[1]
    if np.linalg.norm(e1)<np.linalg.norm(e2):e1,e2=e2,e1
    L1,L2=np.linalg.norm(e1),np.linalg.norm(e2);e1/=L1;e2/=L2;o=C[np.argmin(C@e1+C@e2)];o=min(C,key=lambda q:q@e1+q@e2);nb=max(1,round(L2/b0));R=[]
    for j in range(nb):
        u=0
        while u<L1:
            w=a0*rs.uniform(.75,1.35)
            if L1-u-w<a0*.6:w=L1-u
            q=Polygon([o+e1*u+e2*(j*L2/nb),o+e1*(u+w)+e2*(j*L2/nb),o+e1*(u+w)+e2*((j+1)*L2/nb),o+e1*u+e2*((j+1)*L2/nb)]).intersection(p);u+=w
            R+=[g for g in(q.geoms if hasattr(q,'geoms') else [q]) if g.geom_type=='Polygon' and g.area>14]
    return R
for u,p in fin:
    if p.area<14:continue
    x,z=p.centroid.x,p.centroid.y
    if any(math.hypot(x-a,z-b)<r for a,b,r in QUITA):continue
    dentro=abs(x)<S/2-4 and abs(z)<S/2-4;dw=d[nx(z),nx(x)] if dentro else 600;h=alt(u)
    if dentro and dw<2 and not(u.get('b') in('ferry_terminal',)):continue
    if k=='umb':
        t=[v for q_,v in TOR.items() if q_ in u.get('n','')]
        if t:h=t[0]
        elif u.get('n','').startswith('Casa Museo'):continue
        elif not dentro and h is None:h=9.5
        elif h is None:h=13.2 if p.area>1300 else 16.4 if(300<z<360 and 400<x<600) else 10.2 if p.area>240 and z>200 else 4.2 if z<-60 else 7.2 if p.area<300 else 13.4
    lim={'mal':620,'sev':520,'ner':900,'umb':1500}[k]
    if dw>lim and (h or 9)<24 and not(k=='mal' and h and h>24):continue
    if (u.get('b')in('roof','ruins') and p.area<60):continue
    if str(u.get('l'))=='0':continue   # aparcamientos subterraneos
    if k=='mal' and -460<x<-280 and 285<z<420 and (h or 0)<8:continue   # el museo esta bajo tierra: solo asoma el cubo
    L=[p]
    if k not in('mal','umb') and h is None and p.area>330 and dw<(430 if k=='sev' else 700):L=corta(p,8. if k=='ner' else 10.5,11. if k=='ner' else 15.)
    elif k not in('mal','umb') and h is not None and h<16 and p.area>900:L=corta(p,11.,14.)
    for q in L:
        q=q.simplify(.35)
        if q.geom_type!='Polygon' or q.area<12:continue
        a=np.array(q.exterior.coords)[:-1]
        if not q.exterior.is_ccw:a=a[::-1]
        xx,zz=q.centroid.x,q.centroid.y
        if h is None or len(L)>1:hh=(alt_def(u,q,xx,zz,dw) if h is None else h*rs.uniform(.86,1.1))
        else:hh=h
        if dentro:y=[T[nx(b),nx(a_)] for a_,b in a]+[T[nx(zz),nx(xx)]];yb=float(np.clip(np.median(y),1.,None));y0=float(min(y))
        else:yb=y0=float(dem(k+'25',k,np.array([xx]),np.array([zz]))[0] if k!='sev' else 6)
        yb=max(yb,{'mal':2.1,'sev':4.7,'ner':1.2,'umb':1.2}[k] if not(k=='sev' and dw<17) else 1.35);y0=min(y0,yb)
        if k=='mal':est=0 if(xx<-255 and hh>13) else 7 if(hh<11 and zz<-160 and dw<260 and q.area>300) else 4 if(hh<9 and dw<70) else (0 if rs.rand()<(.55 if hh>22 else .12) else 1)
        elif k=='ner':est=2 if hh<13 else 0
        elif k=='umb':est=2 if hh<12.5 else 0
        else:est=0 if(hh>22 and rs.rand()<.9) else 1
        if u.get('b') in('church','cathedral','castle','fortress','ruins') or u.get('m') in('limestone','sandstone','stone') or(k=='sev' and u.get('h') and -590<x<-420 and 280<z<460):est=3
        tej=1 if(len(a)<=5 and q.area<260 and hh<15 and est in(1,2) and rs.rand()<{'mal':.45,'ner':.42,'sev':.5,'umb':.78}[k]) else 0
        E.append((a,y0,yb,hh,est,rs.randint(0,256),tej))
print('edificios',len(E),'vertices',sum(len(e[0]) for e in E),collections.Counter(e[4] for e in E) if 'collections' in globals() else '',round(time.time()-t0,1))
# ---------- clases de suelo: R asfalto, G pavimento (y edificios, con R), B arena; 0 = terreno natural ----------
ciu=unary_union([p.buffer(24) for _,p in fin if p.intersects(B0)]).buffer(-10) if k=='ner' else None
pav=np.full((N,N),255,np.uint8) if k not in('ner','umb') else pinta([ciu] if k=='ner' else [p.buffer(2) for p in man if p.centroid.y>560 or(p.centroid.y>430 and p.centroid.x>560)]);asf=np.zeros((N,N),np.uint8);are=np.zeros((N,N),np.uint8)
AN={'primary':15,'secondary':12,'tertiary':10,'residential':7,'unclassified':8,'living_street':6,'pedestrian':7}
calles=[]
for e in D['O']:
    u=e[1];hw=u.get('hw')
    if hw and e[0]==1:
        a=dec(e[2][0],c);w=num(u.get('w')) or AN.get(hw,6);calles.append((hw,w,a))
verde=[p for e in D['O'] if e[1].get('le') in('park','garden') or e[1].get('nat') in('scrub','heath','wood','grassland') for p in polis(e,c)]
pinta(verde,I=pav,v=0)
if k=='mal':pav=np.where(T>14,0,pav)
if k=='sev':pav=np.where(((urb<.5)&(d<30)),0,pav).astype(np.uint8)
for hw,w,a in calles:
    ped=hw in('pedestrian','living_street')
    cv2.polylines(pav,[px(a,N)],False,255,max(1,round((w+5)/S*N)),cv2.LINE_AA,4)
    if not ped and not(k=='ner' and hw in('footway','steps','path','track','service','cycleway')):cv2.polylines(asf,[px(a,N)],False,255,max(1,round(w/S*N)),cv2.LINE_AA,4)
if k=='ner':
    m=pinta([p.buffer(.4) for p in playas]);m[pinta([p.buffer(-.3) for p,_ in nd.ROCAS+nd.LOMAS])>0]=0;are[m>0]=255
    for a,w in nd.SENDAS+[([p[:2] for p in nd.PASEO],3.6)]:cv2.polylines(pav,[px(np.array(a,float),N)],False,255,max(1,round((w+.6)/S*N)),cv2.LINE_AA,4)
if k=='umb':
    m=pinta([p.buffer(5) for p in playas]);are[(m>0)&(marisma==0)]=255;are[(marisma==0)&(d>0)&(d<26)&(dq>13)]=255;are[(Z<-60)&(X<330)&(marisma==0)&(d>0)&(dq>13)&(n2+n3*.35<.10)]=255;are[(d>0)&(dq<13)]=0;pav[(d>0)&(dq<2.6)]=255;esc_=(dq>=2.6)&(dq<np.where(dl<11,20,11))&(d>-7)&(d<7);are[esc_]=255;asf[esc_]=255;zr=Z+n2*34;asf[(zr<-95)&~esc_]=0
    # sendas de arena de la zona de La Canaleta
    pav[(zr<-95)&(dq>3)]=0
if k=='mal':are[(X<-262)&(T<3.2)&(T>-3)&(m>0)&((X>-330)|(Z>-420)|(d<70))]=255
if k=='ner':
    # en la franja de la foto manda la foto: sin pavimento bajo lo verde ni en el talud del acantilado
    st_=np.hypot(*np.gradient(gf(T,1.5),S/N));tal=(st_>.42)&(d<130);pav[OM&((ver_>.4)|tal)]=0;asf[OM&(ver_>.5)]=0
    for a,w in nd.SENDAS+[([p[:2] for p in nd.PASEO],3.6)]:cv2.polylines(pav,[px(np.array(a,float),N)],False,255,max(1,round((w+.6)/S*N)),cv2.LINE_AA,4)
pav[(are>0)]=0;asf[(are>0)&(~esc_ if k=='umb' else True)]=0
G=np.dstack([are,pav,asf]);G=cv2.GaussianBlur(G,(0,0),.8);ed=pinta([p for _,p in fin if p.intersects(B0)])>0;G[ed]=(0,255,255);G[T<-2.5]=(0,0,0) if k!='mal' else (255,0,0)
cv2.imwrite(f'out/suelo_{k}.webp',G[::-1],[cv2.IMWRITE_WEBP_QUALITY,88]);col=G;urbano=np.maximum(pav,are)
# ---------- arboles ----------
A=[];TR=D['T'];ks=TR[2::3];xs=np.array(TR[0::3],float);zs=np.array(TR[1::3],float)
PAL={'Pho','Was','pal','Tra','Cha','Bra','Syr','But','Liv'}
# los arboles van en decimetros absolutos con acumulado por par
xs=xs/10-c[0];zs=zs/10-c[1]
for x,z,t in zip(xs,zs,ks):
    if abs(x)<S/2-3 and abs(z)<S/2-3 and d[nx(z),nx(x)]>4:A.append((x,z,1 if t in PAL else 0))
tp=[t for t in ks];import collections as co;print('arboles',len(A),co.Counter(tp).most_common(12))
for e in D['O']:
    if e[1].get('nat')=='tree_row':
        for l in lineas(e,c):
            g=LineString(l);n=int(g.length/8)
            for i in range(n):
                p=g.interpolate(i*8+rs.uniform(-1,1));
                if abs(p.x)<S/2-3 and abs(p.y)<S/2-3 and d[nx(p.y),nx(p.x)]>4:A.append((p.x,p.y,1 if k=='mal' else 0))
ed_m=pinta([p for _,p in fin if p.intersects(B0)])
if k=='ner':
    # vegetación de la ortofoto: matas en los bordes de cada mancha, árboles bajos dentro
    rk_=pinta([p.buffer(1.) for p,_ in nd.ROCAS+nd.LOMAS]);ok=(ver_>.4)&(T>2.2)&(ed_m==0)&(are<90)&(rk_==0)&(d<260);sd_=pinta([LineString(a).buffer(w*.5+.8) for a,w in nd.SENDAS]);ok&=sd_==0;di=cv2.distanceTransform(ok.astype(np.uint8),cv2.DIST_L2,5)*S/N
    A=[a for a in A if not OM[nx(a[1]),nx(a[0])] or a[2]==1 or d[nx(a[1]),nx(a[0])]>160];can=np.argwhere(ok);rs.shuffle(can);gr=np.zeros((N,N),np.uint8);nv=[0,0]
    for j,i in can:
        if gr[j,i]:continue
        v=di[j,i];g=v>.9 and rs.rand()<.62;r_=2 if not g else(3 if v>1.7 else 2);gr[max(0,j-r_):j+r_+1,max(0,i-r_):i+r_+1]=1;A.append((ax[i]+rs.uniform(-.4,.4),ax[j]+rs.uniform(-.4,.4),5 if g else 2));nv[int(g)]+=1
    print('verde de la foto: matas',nv[0],'arbolillos',nv[1])
    fr_=Polygon([(80,226),(48,240),(40,226),(56,210),(70,206),(78,212)]);A=[(x,z,2 if t==5 and fr_.contains(Point(x,z)) else t) for x,z,t in A]
    for x,z in nd.PALMAS:A.append((x,z,1))
def filas(l,paso,tipo,off=0):
    g=LineString(l);n=int(g.length/paso)
    for i in range(n+1):
        p=g.interpolate(min(i*paso,g.length));q=g.interpolate(min(i*paso+.5,g.length));tx,tz=q.x-p.x,q.y-p.y;L=math.hypot(tx,tz) or 1;x,z=p.x-tz/L*off,p.y+tx/L*off
        if abs(x)<S/2-3 and abs(z)<S/2-3 and d[nx(z),nx(x)]>5 and ed_m[nx(z),nx(x)]==0:A.append((x+rs.uniform(-.4,.4),z+rs.uniform(-.4,.4),tipo))
if k=='umb':
    A=[a for a in A if marisma[nx(a[1]),nx(a[0])]==0]
    # palmeras del paseo de la ría y pinos piñoneros entre los chalets; matas en dunas y marisma
    filas([(-262,40),(-190,112),(-60,262),(60,404),(125,520),(180,600)],13,1,-6)
    for hw,w,a in calles:
        if hw in('tertiary','secondary') and rs.rand()<.55:filas(a,14,1,4.5 if rs.rand()<.5 else -4.5)
    ok=(ed_m==0)&(d>30)&(marisma==0)&(asf<90)&(are<90);dens=np.where(Z<-60,.0,np.where((Z>560),.2,1.))
    bos=pinta([p for e in D['O'] if e[1].get('nat')=='wood' or e[1].get('le')=='park' for p in polis(e,c)])>0
    can=np.argwhere(ok&(rs.rand(N,N)<.0045*dens));can=np.vstack([can,np.argwhere(ok&bos&(rs.rand(N,N)<.02)),np.argwhere(ok&(Z<-60)&(X<330)&(n1>-.05)&(rs.rand(N,N)<.0035))]);rs.shuffle(can)
    for j,i in can[:2600]:A.append((ax[i],ax[j],0 if Z[j,i]>-60 or rs.rand()<.5 else 2))
    can=np.argwhere((marisma>0)&(d>3)&(d<240)&(rs.rand(N,N)<.012*np.clip(.5+n2*2.2,0,1)));rs.shuffle(can)
    for j,i in can[:2600]:A.append((ax[i],ax[j],3))
    can=np.argwhere((marisma==0)&(Z<140)&(X<600)&(d>38)&(ed_m==0)&(asf<90)&(pav<90)&(are<250)&(rs.rand(N,N)<.006));rs.shuffle(can)
    for j,i in can[:1300]:A.append((ax[i],ax[j],2 if rs.rand()<.6 else 4))
if k=='mal':
    filas([(-298,175),(-120,-190)],11,1,-14);filas([(160,160),(-250,295)],10,1,14);filas([(160,160),(-250,295)],10,1,26)
if k=='sev':
    for l,h,t in muros:
        if t==1:
            C2=np.array(l.coords);m=C2.mean(0);e_=((m[0]-P0[0])*-v[1]+(m[1]-P0[1])*v[0])>0
            for off in((8,17) if e_ else (4.5,)):
                for sg in(1,-1):filas(l.coords,10.5,0,off*sg)
            if e_:filas(l.coords,21,1,12.5);filas(l.coords,21,1,-12.5)
    A=[a for a in A if not(d[nx(a[1]),nx(a[0])]<(21. if este[nx(a[1]),nx(a[0])] else 10.5) and urb[nx(a[1]),nx(a[0])]>.5)]
    can=np.argwhere((urb<.5)&(d>5)&(d<34)&(ed_m==0)&(td<600));rs.shuffle(can)
    for j,i in can[:900]:A.append((ax[i],ax[j],0 if rs.rand()<.55 else 2))
A=np.array(A) if A else np.zeros((0,3))
if len(A):
    keep=[];T2=cKDTree(A[:,:2]);us=np.zeros(len(A),bool)
    for i in range(len(A)):
        if us[i]:continue
        keep.append(i)
        for j in T2.query_ball_point(A[i,:2],3.4 if A[i,2]<3 else 1.6):us[j]=True
    A=A[keep]
print('arboles finales',len(A),(A[:,2]==1).sum())
# ---------- horizonte ----------
n=400;w,z0,dd,fk={'mal':(18000,-2500,12300,4),'ner':(18000,-2400,12200,4),'sev':(18000,-9000,18000,4),'umb':(18000,-2500,12300,4)}[k];fx=(np.arange(n)/(n-1)-.5)*w;fz=z0+np.arange(n)/(n-1)*dd;FX,FZ=np.meshgrid(fx,fz)
if k=='sev':F=dem('sev25',k,FX,FZ)-nivel
elif k=='umb':F=dem('umb25',k,FX,FZ,fill=0.);F0=F.copy()
else:
    a=dem(k+'25',k,FX,FZ,fill=np.nan);b=dem(k+'25b',k,FX,FZ,fill=np.nan);F=np.where(np.isnan(a),b,a);F=np.where(np.isnan(F),0,F)
F=np.where(F<=.4,-30,F);F=np.where(np.abs(FX)>6800,lerp(F,-30,ss(6800,8900,np.abs(FX))),F);F=np.where((np.abs(FX)<S/2+16)&(np.abs(FZ)<S/2+16),-45,F);
if k=='umb':
    bo=np.maximum(np.abs(FX),np.abs(FZ));m=(bo<S/2+75)&(bo>S/2-75);cx,cz=np.clip(FX,-S/2+6,S/2-6),np.clip(FZ,-S/2+6,S/2-6);Tb=mc(T,[(cz/S+.5)*N-.5,(cx/S+.5)*N-.5],order=1,mode='nearest')
    F=np.where(m,np.where(Tb>.5,np.where(bo<S/2+3,Tb-.7,np.maximum(np.minimum(F0,3.2),1.4)),np.where(Tb<-.5,-30,-.6)),F)   # la marisma sigue sin escalón al salir del cuadro
print('horizonte',F.max())
q=lambda a:np.round(np.asarray(a)*10).astype(np.int16)
def r16(a):return np.array(a)
H=[np.array(p.simplify(1.2).exterior.coords)[:-1] for e in D['O'] if e[1].get('hi')=='castle' and e[1].get('n') for p in polis(e,c)] if k=='mal' else []
print('murallas',[len(h) for h in H])
np.savez(f'out/ciu_{k}.npz',Hv=q(np.concatenate(H)) if H else np.zeros((0,2),np.int16),Hn=np.array([len(h) for h in H],np.uint16),Ev=q(np.concatenate([e[0] for e in E])),En=np.array([len(e[0]) for e in E],np.uint8 if max(len(e[0]) for e in E)<256 else np.uint16),Eh=np.array([[round(e[1]*10),round(e[2]*10),round(e[3]*10),e[4],e[5],e[6]] for e in E],np.int16),
 Wv=q(np.concatenate([np.array(l.simplify(.15).coords) for l,_,_ in muros])) if muros else np.zeros((0,2),np.int16),Wn=np.array([len(l.simplify(.15).coords) for l,_,_ in muros],np.uint16),Wh=np.array([[round(h*10),t] for _,h,t in muros],np.int16).reshape(-1,2),Tr=np.column_stack([q(A[:,0]),q(A[:,1]),A[:,2].astype(np.int16)]) if len(A) else np.zeros((0,3),np.int16),F=F.astype(np.float32),Fm=np.array([w,z0,dd,fk],float))
sh=np.clip(.55+.0*T,0,1);gy,gx=np.gradient(T,S/N);L=np.clip((gx*.5+gy*.4+1)/np.sqrt(1+gx**2+gy**2),0,1.4);im=(col*.7*L[...,None]).clip(0,255);im[T<0]=(120,80,30);im[(urbano<128)&(T>0)]=im[(urbano<128)&(T>0)]*[.6,1,.7];im=im.astype(np.uint8)
if k=='umb':
    # rocas de escollera por los dos taludes del espigón
    g=LineString(DQ);I=[];nm=['boulder_01','namaqualand_boulder_02'];q0=0
    while q0<g.length:
        p=g.interpolate(q0);q=g.interpolate(min(q0+.5,g.length));t=np.array([q.x-p.x,q.y-p.y]);t/=np.linalg.norm(t)+1e-9;n_=np.array([-t[1],t[0]]);libre=p.y<-484
        for lado in(1,-1):
            for f in np.arange(2.7,17,1.35):
                x,z=p.x+n_[0]*lado*f+rs.uniform(-.6,.6),p.y+n_[1]*lado*f+rs.uniform(-.6,.6);h=T[nx(z),nx(x)]
                if h<-1.7 or h>2.45 or(d[nx(z),nx(x)]>5.5):continue
                if rs.rand()<.12:continue
                cr_=math.hypot(x+464,z+543)<13;s_=rs.uniform(.6,.85) if cr_ else rs.uniform(1.05,1.75)*(1.12 if h<.6 else .95);I.append([nm[int(rs.rand()<.5)],round(x,2),round(h-.22*s_,2),round(z,2),round(rs.uniform(0,6.28),2),round(rs.uniform(-.5,.5),2),round(rs.uniform(-.5,.5),2),round(s_,2),round(rs.uniform(.6,.85),2)])
        q0+=1.9 if p.y<-150 else 2.4
    for f in np.arange(4.4,15,1.7):   # morro del espigón
        for a in np.arange(0,2*math.pi,1.9/f):
            x,z=ESPIGON[-1][0]+math.cos(a)*f,ESPIGON[-1][1]+math.sin(a)*f;h=T[nx(z),nx(x)]
            if h<-1.7 or h>2.4 or dq[nx(z),nx(x)]<3 or rs.rand()<.1:continue
            s_=rs.uniform(1.05,1.75);I.append([nm[int(rs.rand()<.5)],round(x,2),round(h-.22*s_,2),round(z,2),round(rs.uniform(0,6.28),2),round(rs.uniform(-.5,.5),2),round(rs.uniform(-.5,.5),2),round(s_,2),round(rs.uniform(.6,.85),2)])
    json.dump(I,open('out/inst_umb.json','w'));print('escollera',len(I))
cv2.imwrite(f'v_{k}.jpg',cv2.resize(im[::-1,::-1],(1100,1100),interpolation=cv2.INTER_AREA))

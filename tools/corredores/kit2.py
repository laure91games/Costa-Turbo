# Mallas, texturas, pelo, gafas y gorra de los corredores de playa
from beach import *
G_='/home/claude/pc/site/data/'
def noise3(P,seed=0):
    P=np.asarray(P)+seed*17.31;i=np.floor(P).astype(np.int64);f=P-i;f=f*f*(3-2*f);o=0
    def h(a):n=(a[:,0]*73856093^a[:,1]*19349663^a[:,2]*83492791)&0xffffffff;n=(n^(n>>13))*1274126177&0xffffffff;return ((n^(n>>16))&0xffff)/65535.
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+h(i+np.array((a,b,c)))*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return o
def fill(img,cov):
    from scipy.ndimage import distance_transform_edt as E
    i=E(cov==0,return_distances=False,return_indices=True);return img[i[0],i[1]]
# coordenadas del estampado: continuas por delante, espalda, mangas y perneras
def printuv(sex,H,A,part):
    hj=H.head;x,y=A[:,0],A[:,1];s=np.sign(x)+(x==0);ax=np.abs(x);arc=lambda q,r:r*np.arcsin(np.clip(q/r,-.985,.985))+np.sign(q)*np.maximum(np.abs(q)-r*.985,0)*2
    if part==2:
        sh=hj['upperarm01.L'];hw=np.interp(y,[sh[1]-.45,sh[1]-.30,sh[1]-.10,sh[1]+.05],[.19,.17,.19,.20] if sex=='male' else [.165,.135,.150,.16]);u=arc(ax,hw);v=y.copy();t,l=along(H,A,'upperarm01','lowerarm01');d=norm((hj['lowerarm01.L']-sh)[:2]);p=np.array((-d[1],d[0]));q=(ax-sh[0])*p[0]+(y-sh[1])*p[1];qa=arc(q,.075);b=sh[:2]+t[:,None]*d+qa[:,None]*p;w=sst(-.02,.09,t)*(ax>sh[0]-.06);u=u*(1-w)+(b[:,0])*w;v=v*(1-w)+b[:,1]*w;return np.stack([s*u,v],1)
    c=np.interp(y,[hj['lowerleg01.L'][1],hj['upperleg01.L'][1]],[hj['lowerleg01.L'][0],hj['upperleg01.L'][0]]);r=.105 if sex=='male' else .098;leg=c+arc(ax-c,r);pel=arc(ax,.195 if sex=='male' else .185);w=sst(hj['upperleg01.L'][1]-.02,hj['upperleg01.L'][1]-.10,y);return np.stack([s*(pel*(1-w)+leg*w),y],1)
def levels(H,sel):
    nv=len(H.V);Fg,Tg,T=H.F[sel],H.FT[sel],H.T;S=sp.identity(nv,format='csr');n=nv;u,F=compact(Fg);L=[(F,Tg,T,S[u])]
    for _ in range(2):s,Fg,Tg,T=subdiv(Fg,Tg,T,n);S=s@S;n=S.shape[0];u,F=compact(Fg);L.append((F,Tg,T,S[u]))
    return L
class M:pass
def measure(H):
    m=M();hj=H.head;m.e=hj['eye.L'];V=H.V[H.used];wh=H.W[H.used][:,H.ix['head']];m.top=V[:,1].max();hv=V[(V[:,1]>m.e[1]-.02)&(V[:,1]<m.e[1]+.03)&(np.abs(V[:,0])<.13)&(V[:,2]<m.e[2]+.05)]
    m.back=V[(V[:,1]>m.e[1])&(np.abs(V[:,0])<.03)][:,2].min();m.zc=(m.back+m.e[2])/2+.0;m.hc=np.array((0,m.e[1]+.012,m.zc));m.s=(m.top-m.e[1])/.115
    er=V[(np.abs(V[:,0])>.066)&(V[:,1]>m.e[1]-.05)&(V[:,1]<m.e[1]+.05)&(np.abs(V[:,2]-m.zc)<.05)];er=er[er[:,0]>0];i=er[:,0].argmax();m.ear=er[i];m.eart=er[er[:,0]>m.ear[0]-.018][:,1].max()
    return m
HL_={'male':([0,25,45,60,70,80,88,100,115,125,145,180],[.069,.072,.062,.038,.000,-.004,.040,.046,.026,-.012,-.050,-.060]),'female':([0,25,45,60,70,80,88,100,115,125,145,180],[.066,.067,.060,.042,.016,.012,.044,.048,.026,-.016,-.048,-.056])}
def scalp(P,m,sex): # >0 dentro del cuero cabelludo, en metros
    f=np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2]-m.zc));return P[:,1]-m.e[1]-np.interp(f,*HL_[sex])*m.s
def fields(sex,H,P,N): # distancias con signo de cada prenda sobre el cuerpo de pie
    hj=H.head;x=np.abs(P[:,0]);y=P[:,1];z=P[:,2];sh=hj['upperarm01.L'];wj=hj['spine04'][1];hp=hj['upperleg01.L'];kn=hj['lowerleg01.L'][1];mi=np.minimum;mx=np.maximum;ls=lambda a,b,t:a+(b-a)*np.clip(t,0,1)
    if sex=='male':
        top=wj-.002;bot=kn+.085;R=mi(top-.010-y,y-(bot+.012));fr=sst(sh[2]-.02,sh[2]+.02,z);nk=hj['neck01'];t,l=along(H,P,'upperarm01','lowerarm01');arm=x>sh[0]-.02
        dn=np.linalg.norm((P-(nk+np.array((0,.012,0))))*np.array((1,1.15,1)),axis=1);yv=sh[1]-.150;v=np.where(y>yv,x*.88-(y-yv)*.42,np.hypot(x,mx(yv-y,0)));A=mi(dn-.068,np.where(fr>.5,v+.0,1));A=mi(A,np.where(arm,l*.70-t,1));A=mi(A,y-(hp[1]+.014))
        el=lambda cy,ry_:(np.hypot(x/.088,(y-cy)/ry_)-1)*.085;nkl=np.where(fr>.5,el(sh[1]+.055,.165),el(sh[1]+.055,.095));ah=.128+mx(0,sh[1]-.010-y)*.62-x;ah=np.where(y<sh[1]-.135,1,ah);B=mi(mi(nkl,ah),y-(hp[1]+.014));B=np.where(arm&(t>.03),-1,B);R=np.where(x>.27,-1,R);up=y>nk[1]+.05;return R,np.where(up,-1,A),np.where(up,-1,B)
    top=wj+.006;bot=kn+.225;R=mi(top-.010-y,y-(bot+.010));br=hj['breast.L'];tl=H.tail['breast.L'];a=np.array((br[0],tl[1]));zs=sh[2]-.005;fr=sst(zs-.045,zs+.045,z);yb=a[1]-.094
    yn=a[1]+.020+.078*sst(.0,.105,x);xo=.128+mx(0,a[1]+.092-y)*.85;cup=mi(mi(yn-y,y-yb),(xo-x)*.75);xs=ls(.096,.080,(y-a[1]-.08)/.10);stp=mi(.0088-np.abs(x-xs),y-(a[1]+.05));sx_=lambda p,q,k=.034:mx(p,q)+mx(k-np.abs(p-q),0)**2/(4*k);F_=sx_(cup,stp)
    ys=sh[1]+.03;xb=ls(.018,.080,(y-yb-.04)/(ys-yb-.04));Bk=mx(mi(y-yb,yb+.042-y),mi(.0095-np.abs(x-xb)*.86,y-(yb+.02)));A=Bk*(1-fr)+F_*fr
    cr=H.V[H.used];cr=cr[(np.abs(cr[:,0])<.006)&(cr[:,1]<hp[1])&(cr[:,1]>hp[1]-.2)][:,1].min();lf=(y-(cr+.012+x*1.10))*.67;lb=(y-(cr-.012+x*.50))*.89;f2=sst(hp[2]-.05,hp[2]+.03,z);leg=lb*(1-f2)+lf*f2;brief=mi(leg,wj-.035-y);A=mx(A,brief)
    side=sst(.0,1,fr);Fb=sx_(mi(yn-y,(xo-x)*.75),stp);Bb=mx(yb-.078+.05*sst(.05,.13,x)-y,mi(.0095-np.abs(x-xb)*.86,y-(yb-.123)));Bb=mx(Bb,np.where(x<.03,-1,-1));B=mi(leg,Bb*(1-fr)+Fb*fr);R=np.where(x>.27,-1,R);ov=mi(.0088-np.abs(x-.080),y-(sh[1]+.004));A=mx(A,ov);B=mx(B,ov);up=((y>hj['neck01'][1]+.03)&(x<.058))|(y>hj['neck01'][1]+.085)|(x>.30);return R,np.where(up,-1,A),np.where(up,-1,B)
def skinmap(sex,H,P,N,U,cv,m):
    n=len(P);hj=H.head;x=np.abs(P[:,0]);y=P[:,1];z=P[:,2];rng_=np.random.default_rng(3);o=np.ones((n,3));Q=np.stack([x,y,z],1)
    red=np.zeros(n);ball=lambda c,r:np.exp(-np.sum((Q-c)**2,1)/(r*r))
    a=noise3(P*28,1)*.5+noise3(P*70,2)*.3+noise3(P*190,3)*.2;b=noise3(P*17,5)*.6+noise3(P*46,6)*.4;c=noise3(P*420,7)*.6+noise3(P*900,8)*.4
    fe=sex=='female';o*=(1+(a-.5)*(.03 if fe else .20))[:,None]*(1+(c-.5)*(.05 if fe else .10))[:,None];o*=1+(b-.5)[:,None]*np.array((.05,-.16,-.20))*(.10 if fe else 1)
    for j,r,w in(('lowerleg01.L',.055,.55),('lowerarm01.L',.040,.60)):red+=w*ball(hj[j]+np.array((0,0,.045 if 'leg' in j else -.03)),r)
    for f in(2,3,4,5):red+=.55*ball(hj[f'finger{f}-1.L'],.014)+.40*ball(hj[f'finger{f}-2.L'],.011)
    red+=.35*ball(hj['toe2-1.L'] if 'toe2-1.L' in hj else hj['foot.L'],.05)+.55*ball(np.array((.040,m.e[1]-.038,m.e[2]+.0)),.026);nz=P[:,2]>m.e[2]+.022;red+=.6*np.exp(-((x/.018)**2+((y-m.e[1]+.040)/.020)**2))*nz;red+=.7*ball(m.ear,.030)*(x>m.ear[0]-.022);red+=.30*sst(hj['upperarm01.L'][1]-.02,hj['upperarm01.L'][1]+.06,y)*(y<hj['neck02'][1]+.03)*(x<.24)
    red=np.clip(red,0,1)*(.45 if fe else 1);o*=1-red[:,None]*np.array((.0,.17,.20))
    # pliegues y relieve
    o*=(1+np.clip(cv*60,-.32,.10))[:,None]*np.where(cv<0,1,1)[:,None];o*=1-np.clip(-cv*45,0,.3)[:,None]*np.array((0,.18,.22))
    # palmas y plantas más claras
    han=grp(H,'wrist','finger','metacarpal')
    # labios (en UV)
    du=(U[:,0]-.9093)/(.0105 if sex=='male' else .0118);dv=(U[:,1]-.4836)/(.0235 if sex=='male' else .0245);d=np.hypot(du,dv);lip=sst(1.10,.82,d+(c-.5)*.12);lc=np.array((.86,.56,.53)) if sex=='male' else np.array((.84,.17,.33));o=o*(1-lip[:,None])+lip[:,None]*lc*(1+(a-.5)[:,None]*.25)
    # párpados algo oscuros
    for s in(1,-1):q=np.hypot((U[:,0]-.8393)/.020,(U[:,1]-(.4836-s*.0335))/.024);o*=1-(.50 if fe else .22)*np.exp(-q*q*1.2)[:,None]*np.array((.7,1,.95))
    if sex=='male':
        for u in(.3257,.4364):q=np.hypot(U[:,0]-u,U[:,1]-.6979)/.0085;w=sst(1.15,.75,q+(a-.5)*.3);o=o*(1-w[:,None])+w[:,None]*o*np.array((.74,.50,.47))
    # lunares y pecas
    c_=P[rng_.integers(0,n,14 if fe else 130)];tr=cKDTree(P);
    for k,p in enumerate(c_):
        r=rng_.uniform(.0007,.0017);i=tr.query_ball_point(p,r*1.8)
        if i:q=np.linalg.norm(P[i]-p,axis=1)/r;w=sst(1.4,.6,q)*rng_.uniform(.35,.8);o[i]*=1-w[:,None]*np.array((.45,.62,.68))
    fz=noise3(P*330,11);fk=(sst(.72,.84,fz)*(np.exp(-((y-m.e[1]+.028)/.03)**2)*(P[:,2]>m.e[2]-.01)*.8+sst(hj['upperarm01.L'][1]-.06,hj['upperarm01.L'][1]+.03,y)*(y<hj['neck01'][1]+.02)*.6));o*=1-fk[:,None]*np.array((.14,.26,.30))*(.12 if fe else 1)
    # uñas
    for f in range(1,6):
        t0=hj[f'finger{f}-3.L'];t1_=H.tail[f'finger{f}-3.L'];ax=norm(t1_-t0);l=np.linalg.norm(t1_-t0);r=Q-t0;t=r@ax;pr=r-t[:,None]*ax;up=np.array((0,1.,0)) if f>1 else np.array((0,.6,.8));k=pr@up;sd=np.linalg.norm(pr-k[:,None]*up,axis=1);w=(t>l*.42)*(t<l*1.02)*(k>.0025)*sst(.0062,.0045,sd);o=o*(1-w[:,None]*.6)+w[:,None]*.6*np.array((1.12,.92,.90))
    # vello: cejas, barba de dos días y cuero cabelludo
    e=m.e;t=(x-.016)/.040;bx=np.clip(t,0,1);by=e[1]+(.0215 if sex=='male' else .0235)+.0075*np.sin(bx*2.2)-.0035*bx*bx;th=(.0052 if sex=='male' else .0036)*(1-.62*bx);hs=noise3(np.stack([x*1300+y*900,y*350-x*300,z*0],1),21);bw=sst(1.25,.55,np.abs(y-by)/th+(hs-.5)*.9)*sst(-.10,.05,t)*sst(1.12,.92,t)*(P[:,2]>e[2]-.02);h=bw*(.88 if sex=='male' else .75)
    hd_=(np.abs(P[:,0])<.12)&(P[:,1]>e[1]-.16)&(P[:,2]>m.back-.02)
    s=scalp(P,m,sex);h=np.maximum(h,sst(-.005,.010,s+(noise3(P*260,31)-.5)*.014)*.93*hd_*(~((U[:,0]<.157)&(U[:,1]>.5))))
    if sex=='male':
        jaw=sst(e[1]-.050,e[1]-.075,y+.35*np.clip(.055-x,0,.055))*sst(e[1]-.175,e[1]-.128,y);ck=np.maximum(jaw,sst(m.ear[2]+.0,m.ear[2]+.018,z)*sst(m.ear[2]+.040,m.ear[2]+.022,z)*(y<e[1]-.0)*(y>e[1]-.10));mu=np.exp(-((y-(e[1]-.062))/.007)**2)*(x<.034)*(z>e[2]);st=np.clip(ck*(z>m.ear[2]-.002)+mu,0,1)*(1-lip)*(.45+.55*sst(.40,.62,noise3(P*1500,41)));h=np.maximum(h,st*.34)
    return o,h,lip*(1. if fe else 0.)
def build(sex):
    H,P0=human2(sex);ride(H,**P0);Rf,Xf=H.at(1);W=H.W;BM=bonemap(H);hj=H.head;m=measure(H);arm,hand,leg,foot,hd,tor=masks(H);Fc=H.V[H.F].mean(1);fm=lambda a:a[H.F].mean(1);print(sex,'ojo',m.e,'coronilla',m.top,'nuca',m.back,'oreja',m.ear,m.eart,'esc',m.s,'pecho',hj['breast.L'],H.tail['breast.L'],'hombro',hj['upperarm01.L'])
    P_=[]
    def piece(part,L,V2,A2):P_.append(dict(part=part,lv=[dict(F=F,FT=Tg,T=T,V=V2[:Su.shape[0]],A=A2[:Su.shape[0]],W=np.asarray(Su@W)@BM) for F,Tg,T,Su in L]));return P_[-1]
    L=levels(H,np.ones(len(H.F),bool));Su=L[2][3];A2=Su@H.V;piece(0,L,H.skin(A2,np.asarray(Su@W),Rf,Xf),A2)
    for name,part in(('shorts',1),('shirt',2)):
        if name=='shirt' and sex=='female':continue
        z=np.load(f'b_{sex}_{name}.npz');n1,n0=int(z['n1']),int(z['n0']);Wb=(z['W']/np.maximum(z['W'].sum(1,keepdims=True),1e-9))@BM;V=z['V'];A=z['V0'];P_.append(dict(part=part,lv=[dict(F=z['F0'],FT=z['FT0'],T=z['T0'],V=V[:n0],A=A[:n0],W=Wb[:n0]),dict(F=z['F1'],FT=z['FT1'],T=z['T1'],V=V[:n1],A=A[:n1],W=Wb[:n1]),dict(F=z['F'],FT=z['FT'],T=z['T'],V=V,A=A,W=Wb)]))
    if sex=='female':
        R,A,B=fields(sex,H,Fc,None);sel=main_(H,(np.maximum(A,B)>-.035)&(fm(hand)<.1)&(fm(arm)<.75)&(fm(hd)<.80));L=levels(H,sel);F,Tg,T,Su=L[2];V=Su@H.V;Wv=np.asarray(Su@W);E=np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1);ue,ct=np.unique(E,axis=0,return_counts=True);bd=np.zeros(len(V),bool);bd[ue[ct==1].ravel()]=1
        sm=smooth(V,F,90,.5,bd*1.);N=normals(sm,F);N=norm(smooth(N,F,10,.5));d=np.sum((V-sm)*N,1);pu=smooth(np.maximum(d,0)[:,None],F,30,.5)[:,0];O=sm+N*(np.maximum(pu,d)+.0030)[:,None];O=smooth(O,F,3,.4);tp_=np.exp(-(((np.abs(V[:,0])-H.tail['breast.L'][0]+.003)**2+(V[:,1]-H.tail['breast.L'][1]+.006)**2)/.034**2)**2)*(V[:,2]>.10);O=O*(1-tp_[:,None])+smooth(O,F,60,.5)*tp_[:,None]+N*(tp_*.0035)[:,None];O=smooth(O,F,4,.5);d2=np.sum((O-V)*N,1);O=O+N*(np.maximum(.0022-d2,0)*(1-tp_))[:,None];piece(2,L,H.skin(O,Wv,Rf,Xf),V)
    # ojos
    g=None;EF={};VT=[]
    for l in open(D+'base.obj'):
        if l[:2]=='g ':g=l.split()[1]
        elif l[:2]=='f ' and g in('helper-l-eye','helper-r-eye'):EF.setdefault(g,[]).append([int(q.split('/')[0])-1 for q in l.split()[1:]])
    eF=np.array(sum(EF.values(),[]));eu_,eF=compact(eF);eV=H.V[eu_];ew=np.zeros((len(eu_),16));ew[:,3]=1;ec=np.stack([np.where(eV[:,0]>0,m.e[0],-m.e[0]),np.full(len(eV),m.e[1])],1);eT=(eV[:,:2]-ec)/.05+.5;eP=(eV-hj['head'])@Rf['head'].T+Xf['head']
    head=(m.hc-hj['head'])@Rf['head'].T+Xf['head'];pose=lambda p:(p-hj['head'])@Rf['head'].T+Xf['head']
    J={k:np.round(v,4).tolist() for k,v in dict(hip=(Xf['upperleg01.L']+Xf['upperleg01.R'])/2+np.array((0,.03,0)),waist=Xf['spine03'],chest=Xf['spine02'],head=Xf['neck02'],hc=head,sh=Xf['upperarm01.L'],el=Xf['lowerarm01.L'],wr=Xf['wrist.L'],hp=Xf['upperleg01.L'],kn=Xf['lowerleg01.L'],an=Xf['foot.L']).items()}
    # ---- texturas ----
    N1,N2=2048,1024;fl_=lambda T:np.stack([T[:,0],1-T[:,1]],1);col=np.ones((N1,N1,3),np.float32);cc=np.zeros((N1,N1),np.uint8);gm=np.zeros((N1,N1,3),np.float32);nr=np.zeros((3,N2,N2,3),np.float32);nr[...,:2]=.5;nr[...,2]=1
    l2=P_[0]['lv'][2];t2=tri(l2['F']);U=fl_(l2['T'])[tri(l2['FT'])].astype(np.float64);As=l2['A'];Nb=normals(As,l2['F']);cv=np.sum((smooth(As,l2['F'],10,.5)-As)*Nb,1)*-1;cv=smooth(cv[:,None],l2['F'],2,.5)[:,0]
    at=np.concatenate([As,cv[:,None],Nb],1)[t2].astype(np.float64);o=np.zeros((N1,N1,7));raster(U,at,N1,o,cc);k=cc>0;yy,xx=np.nonzero(k);uvp=np.stack([(xx+.5)/N1,1-(yy+.5)/N1],1);Pm=o[k][:,:3];s_,h_,lp_=skinmap(sex,H,Pm,o[k][:,4:],uvp,o[k][:,3],m);col[k]=s_
    R,A,B=fields(sex,H,Pm,None);hdI=(uvp[:,0]>.638)&(uvp[:,1]>.145);f=np.stack([R,A,B],1);f=np.clip(f/.10+.5,0,1);f[hdI]=np.stack([h_[hdI],lp_[hdI],np.zeros(hdI.sum())],1);f[(uvp[:,0]<.157)&(uvp[:,1]>.5)&(uvp[:,1]<.65)&(Pm[:,1]>m.e[1]-.12)]=0;gm[k]=f;ins=(uvp[:,0]>.75)&(uvp[:,0]<.94)&(uvp[:,1]<.145);q=col[k];q[ins]=np.array((.30,.09,.09));col[k]=q
    col=fill(col,cc);gm=fill(gm,cc);rel=np.sqrt(np.clip(col/2,0,1));Image.fromarray((rel*255+.5).astype(np.uint8)).save(G_+f'kit_{sex[0]}_c.webp',quality=90,method=6);Image.fromarray((np.clip(gm,0,1)*255+.5).astype(np.uint8)).save(G_+f'kit_{sex[0]}_g.webp',quality=94,method=6)
    for p in P_:
        if p['part']==2 and sex=='female':continue
        l2,l1=p['lv'][2],p['lv'][1];t2=tri(l2['F']);U=fl_(l2['T'])[tri(l2['FT'])].astype(np.float64);n2=normals(l2['V'],l2['F']);t1=tri(l1['F']);U1=fl_(l1['T'])[tri(l1['FT'])].astype(np.float64);n1=normals(l1['V'],l1['F']);sv=smooth(l2['V'],l2['F'],8,.5);cvp=np.sum((l2['V']-sv)*n2,1)
        a=np.zeros((N2,N2,4));c=np.zeros((N2,N2),np.uint8);raster(U,np.concatenate([n2,cvp[:,None]],1)[t2].astype(np.float64),N2,a,c)
        q=l1['V'][t1];d1=U1[:,1]-U1[:,0];d2=U1[:,2]-U1[:,0];e1=q[:,1]-q[:,0];e2=q[:,2]-q[:,0];dt=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];dt=np.where(np.abs(dt)<1e-12,1e-12,dt);Tn=(e1*d2[:,1:2]-e2*d1[:,1:2])/dt[:,None];Bn=(e2*d1[:,0:1]-e1*d2[:,0:1])/dt[:,None]
        at=np.concatenate([n1[t1],np.repeat(norm(Tn+1e-12)[:,None],3,1),np.repeat(norm(Bn+1e-12)[:,None],3,1)],2).astype(np.float64);b=np.zeros((N2,N2,9));c1=np.zeros((N2,N2),np.uint8);raster(U1,at,N2,b,c1);k=(c>0)&(c1>0);nl=norm(b[k][:,:3]+1e-12);tn=b[k][:,3:6];tn=norm(tn-nl*np.sum(tn*nl,1,keepdims=True)+1e-12);bn=norm(b[k][:,6:9]-nl*np.sum(b[k][:,6:9]*nl,1,keepdims=True)-tn*np.sum(b[k][:,6:9]*tn,1,keepdims=True)+1e-12)
        h=norm(a[k][:,:3]+1e-12);r=np.stack([np.sum(h*tn,1),np.sum(h*bn,1),np.sum(h*nl,1)],1);r[:,2]=np.maximum(r[:,2],.25);r=norm(r);cav=np.clip(.86+a[k][:,3]*(90 if p['part'] else 40),.35,1);T3=nr[p['part']];cm=np.zeros((N2,N2),np.uint8);cm[k]=1;T3[k]=np.stack([r[:,0]*.5+.5,-r[:,1]*.5+.5,cav],1);nr[p['part']]=fill(T3,cm)
    Image.fromarray((np.clip(np.concatenate(list(nr if sex=='male' else nr[:2]),1),0,1)*255+.5).astype(np.uint8)).save(G_+f'kit_{sex[0]}_n.webp',quality=91,method=6)
    # ---- malla unida ----
    out={}
    for lv,nm in((1,'hi'),(0,'lo')):
        PV=[];NN=[];UV=[];PT=[];BI=[];BW=[];TR=[];PU=[];o=0
        for p in P_:
            l=p['lv'][lv];F,FT=l['F'],l['FT'];V=l['V'];N=normals(p['lv'][2]['V'],p['lv'][2]['F'])[:len(V)];R,A,B=fields(sex,H,l['A'],None)
            if p['part']==0: # nunca hay cuerpo debajo del bañador
                yb_=hj['lowerleg01.L'][1]+(.085+.17 if sex=='male' else .225+.08);cov=(R>.022)&(l['A'][:,1]>yb_);cov=cov if sex=='male' else np.minimum(A,B)>.012
                FF=F[~cov[F].all(1)];FT=FT[~cov[F].all(1)];F=FF
            elif p['part']==1:k_=(R[F]>-.004).any(1);F,FT=F[k_],FT[k_]
            else:k_=(np.maximum(A,B)[F]>-.004).any(1);F,FT=F[k_],FT[k_]
            uq,iv=np.unique(np.stack([F.ravel(),FT.ravel()],1),axis=0,return_inverse=True);iv=iv.ravel().reshape(F.shape);v=uq[:,0];w=l['W'][v];ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww/=np.maximum(ww.sum(1,keepdims=True),1e-9)
            PV.append(V[v]);NN.append(N[v]);UV.append(l['T'][uq[:,1]]);PU.append(printuv(sex,H,l['A'],p['part'])[v] if p['part'] else np.zeros((len(v),2)));PT.append(np.full(len(v),p['part']));BI.append(ix);BW.append(ww);TR.append(tri(iv)+o);o+=len(v);print(p['part'],len(v),end=' ')
        eN=normals(eP,eF);PV.append(eP);NN.append(eN);UV.append(eT);PU.append(np.zeros((len(eP),2)));PT.append(np.full(len(eP),3));BI.append(np.tile([3,0,1,2],(len(eP),1)));BW.append(np.tile([1.,0,0,0],(len(eP),1)));TR.append(tri(eF)+o);o+=len(eP)
        r=dict(P=np.concatenate(PV),N=np.concatenate(NN),U=np.concatenate(UV),Q=np.concatenate(PU),T=np.concatenate(PT),I=np.concatenate(BI),W=np.concatenate(BW),F=np.concatenate(TR));assert len(r['P'])<65536;out[nm]=r;print(sex,nm,len(r['P']),'vértices',len(r['F']),'triángulos')
    X={f'{a}_{b}':v for a,r in out.items() for b,v in r.items()}
    X.update(accessories(sex,H,m,pose,l2A=(A2,L)))
    np.savez(f'beach_{sex}.npz',**X);json.dump(J,open(f'beach_{sex}.json','w'));print(J)
# ---------- pelo ----------
def ribbons(C,Ns,w0,w1,rn,tw,layer): # C: n×k×3
    n,k,_=C.shape;Tg=np.gradient(C,axis=1);Tg=norm(Tg+1e-9);S=np.cross(Tg,Ns);S=norm(S+1e-9);B=np.cross(S,Tg);ca,sa=np.cos(tw)[:,None,None],np.sin(tw)[:,None,None];S=S*ca+B*sa;t=np.linspace(0,1,k);w=(w0*(1-t)+w1*t)[None,:,None]*.5
    if np.ndim(layer):pass
    V=np.stack([C-S*w,C+S*w],2).reshape(-1,3);N=np.repeat(norm(Ns*.85+B*.25*np.sign(np.sum(B*Ns,-1,keepdims=True)+1e-9)),2,1).reshape(-1,3);T=np.repeat(Tg,2,1).reshape(-1,3);u=np.tile(np.array((0.,1.)),n*k);v=np.repeat(np.tile(t,n),2);r=np.repeat(rn,2*k);a=np.repeat(layer,2*k) if np.ndim(layer)==1 else np.repeat(layer.reshape(-1),2)
    i=np.arange(n)[:,None]*2*k+np.arange(k-1)[None]*2;F=np.stack([np.stack([i,i+1,i+3],-1),np.stack([i,i+3,i+2],-1)],2).reshape(-1,3);return dict(P=V,N=N,G=T,U=np.stack([u,v],1),R=r,A=a,F=F)
def accessories(sex,H,m,pose,l2A):
    A2,L=l2A;F2=L[2][0] if len(L[2][0])>100000 else None;rg=np.random.default_rng(7);X={}
    LL=levels(H,np.ones(len(H.F),bool));F,Tg,T,Su=LL[2];V=Su@H.V;N=normals(V,F);tu=np.zeros((len(V),2));tu[F.ravel()]=T[Tg.ravel()];ear=(tu[:,0]<.157)&(tu[:,1]>.5)&(tu[:,1]<.66);s=scalp(V,m,sex);ok=(s>0)&(~ear)&(np.abs(V[:,0])<.11)&(V[:,1]>m.e[1]-.07)&(np.linalg.norm(V-m.hc,axis=1)<.17);sf=ok[F].all(1);Fs=F[sf]
    a=np.linalg.norm(np.cross(V[Fs[:,2]]-V[Fs[:,0]],V[Fs[:,3]]-V[Fs[:,1]]),axis=1);hv=(np.linalg.norm(V-m.hc,axis=1)<.18)&(V[:,1]>m.e[1]-.10)&(~ear);tr=cKDTree(V[hv]);Vh,Nh=V[hv],N[hv]
    d0=V[ok]-m.hc;rd=np.linalg.norm(d0,axis=1);td=cKDTree(d0/rd[:,None]);rad=lambda d:(lambda q:(rd[q[1]]*(w:=1/(q[0]+.01))).sum(-1)/w.sum(-1))(td.query(norm(d),k=8))
    def roots(n):q=rg.choice(len(Fs),n,p=a/a.sum());u=rg.random((n,2));A=V[Fs[q]];Nn=N[Fs[q]];f=lambda Z:(Z[:,0]*(1-u[:,:1])+Z[:,1]*u[:,:1])*(1-u[:,1:])+(Z[:,3]*(1-u[:,:1])+Z[:,2]*u[:,:1])*u[:,1:];return f(A),norm(f(Nn))
    def put(name,r,ps=True):
        if ps:r['P']=pose(r['P']);r['N']=r['N']@ROT.T;r['G']=r['G']@ROT.T
        for k,v in r.items():X[f'{name}_{k}']=v
        print(name,len(r['P']),'vértices',len(r['F']),'triángulos')
    ROT=(lambda z:np.stack([pose(z+np.eye(3)[i])-pose(z) for i in range(3)],1))(np.zeros(3))
    def short(n,k,w0):
        p,nn=roots(n);ph=np.arctan2(np.abs(p[:,0]),p[:,2]-m.zc);el=(p[:,1]-m.hc[1])/.11;topw=sst(.15,.75,el);bk=sst(1.7,2.6,ph);ln=(.030+.050*topw-.004*bk)*rg.uniform(.72,1.22,n);cl=noise3(p*26,3);cl2=noise3(p*26,9);
        fl=np.stack([p[:,0]*2.2+(cl-.5)*1.3,(-.75)*(1-topw)+.10*topw,-np.ones(n)*(1-.75*bk)],1);fl=norm(fl)+rg.normal(0,.16,(n,3));C=[p-nn*.001];d=norm(nn*(.75+.5*topw)[:,None]+fl*.55);q=C[0];st=ln/(k-1)
        for i in range(1,k):
            _,j=tr.query(q);ni=Nh[j];ft=fl-ni*np.sum(fl*ni,1,keepdims=True);t=i/(k-1);d=norm(d*(.55)+norm(ft+1e-6)*.62+ni*((.20+.42*topw+.5*(cl2-.4))*(1-t)*.55)[:,None]);q=q+d*st[:,None];_,j=tr.query(q);h=np.sum((q-Vh[j])*Nh[j],1);mn=.0030+.010*topw*t+.004*t;q=q+Nh[j]*np.maximum(mn-h,0)[:,None];C.append(q)
        C=np.stack(C,1);_,j=tr.query(C.reshape(-1,3));Ns=Nh[j].reshape(n,k,3);h=np.sum((C.reshape(-1,3)-Vh[j])*Nh[j],1).reshape(n,k);return ribbons(C,Ns,w0,w0*.35,rg.random(n),rg.normal(0,.35,n),np.clip(.32+h/.020*.68,.3,1))
    if sex=='male':put('hair_hi',short(3000,6,.0062));put('hair_lo',short(750,4,.0130))
    else:
        dT=norm(np.array((0,.50,-.87)));tie=m.hc+dT*(rad(dT[None])[0]+.012)
        def swept(n,k,w0):
            p,nn=roots(n);d=norm(p-m.hc);r0=np.linalg.norm(p-m.hc,axis=1);om=np.arccos(np.clip(d@dT,-1,1));C=[];of=rg.uniform(.35,1,n);lay=[];wv=rg.uniform(0,6.28,n)
            for i in range(k):
                t=i/(k-1);D_=(np.sin((1-t)*om)[:,None]*d+np.sin(t*om)[:,None]*dT)/np.maximum(np.sin(om),1e-4)[:,None];D_=norm(D_);h=(.0015+.0095*of*np.sin(min(1,t*1.15+.05)*np.pi)**.7*np.clip(om/.9,.3,1))+.0012*np.sin(wv+t*9);q=m.hc+D_*(rad(D_)+h)[:,None];e_=sst(.86,1,t);q=q*(1-e_)+(tie+norm(q-tie)*.009)*e_;C.append(q);lay.append(np.clip(.45+.55*of,0,1))
            C=np.stack(C,1);Ns=norm(C-m.hc);return ribbons(C,Ns,w0,w0*.75,rg.random(n),rg.normal(0,.12,n),np.stack(lay,1))
        put('hair_hi',swept(2300,9,.0068));put('hair_lo',swept(560,6,.0140))
        def fly(n):
            p,nn=roots(n*8);s_=scalp(p,m,sex);i=np.argsort(s_)[:n];p,nn=p[i],nn[i];d=norm(nn*.6+np.array((0,-.1,-1.))+rg.normal(0,.35,(n,3)));C=[p];q=p
            for i in range(1,6):d=norm(d+np.array((0,-.12,-.25))+rg.normal(0,.12,(n,3)));q=q+d*(rg.uniform(.010,.022,n))[:,None];C.append(q)
            C=np.stack(C,1);return ribbons(C,norm(C-m.hc),.0035,.0010,rg.random(n),rg.normal(0,.6,n),np.full((n,6),.95))
        # mechones sueltos: flequillo abierto y dos mechas que enmarcan la cara
        def cortina(n,k,w0):
            O=[]
            for sd in(1,-1):
                g=rg.random(n)<.66;xr=np.where(g,rg.uniform(.0015,.040,n),rg.uniform(.044,.064,n));p=[]
                fr=ok&(V[:,2]>m.hc[2]-.01)&(s>.004)&(s<.095)
                T_=cKDTree(V[fr][:,:1]*sd);R0=V[fr];_,j=T_.query(xr[:,None],k=60);p=R0[j[np.arange(n),rg.integers(0,60,n)]]+rg.normal(0,.0015,(n,3));_,j=tr.query(p);nn=Nh[j]
                u=rg.random(n);ex=m.ear[0];ez=m.ear[2];ey=m.e[1];lar=np.where(g,rg.uniform(.055,.105,n),rg.uniform(.10,.185,n))
                P1=p+nn*(.020+.010*u)[:,None]+np.stack([sd*(.012+.014*u),.010+.006*u,.004*u],1)
                P2=np.stack([sd*(ex+.006+.012*u),np.full(n,ey+.022)+.012*u,ez+.052-.016*u],1)
                P3=np.stack([sd*(ex-.004+.016*rg.random(n)+.02*(lar-.05)),ey-lar,ez+.040-.030*u+.02*rg.random(n)],1)
                C=[];ph=rg.uniform(0,6.28,n)
                for i in range(k):
                    t=i/(k-1);q=(1-t)**3*p+3*(1-t)**2*t*P1+3*(1-t)*t*t*P2+t**3*P3;q=q+np.stack([np.sin(t*7+ph*.3)*.009*t,0*t*ph,np.cos(t*8+ph*.35)*.009*t],1);dd,jj=tr.query(q);h_=np.sum((q-Vh[jj])*Nh[jj],1);q=q+Nh[jj]*(np.maximum(.0035+.004*min(1,t*3)-h_,0)*(dd<.05))[:,None] if t>0 else q;C.append(q)
                C=np.stack(C,1);Ns=norm((C-m.hc)*np.array((1,.25,1)));O.append(ribbons(C,Ns,w0,w0*.35,rg.random(n),rg.normal(0,.35,n),np.full((n,k),.80)+.2*rg.random((n,1))))
            o={kk:np.concatenate([a[kk] for a in O]) for kk in 'PNGURA'};o['F']=np.concatenate([O[0]['F'],O[1]['F']+len(O[0]['P'])]);o['U'][:,1]=.42+.58*o['U'][:,1];return o
        for nm_,n_,k_,w_ in(('hi',430,12,.0048),('lo',110,7,.0098)):
            f=cortina(n_,k_,w_);h={k:X[f'hair_{nm_}_{k}'] for k in'PNGURAF'};f['P']=pose(f['P']);f['N']=f['N']@ROT.T;f['G']=f['G']@ROT.T;f['F']=f['F']+len(h['P'])
            for k in h:X[f'hair_{nm_}_{k}']=np.concatenate([h[k],f[k]])
        f=fly(150);h={k:X[f'hair_hi_{k}'] for k in'PNGURAF'};f['P']=pose(f['P']);f['N']=f['N']@ROT.T;f['G']=f['G']@ROT.T;f['F']=f['F']+len(h['P'])
        for k in h:X[f'hair_hi_{k}']=np.concatenate([h[k],f[k]])
        # coleta: cuelga hacia -Y desde el origen; el juego la orienta y la dobla
        def tail(n,k,w0):
            a=rg.uniform(0,2*np.pi,n);r=np.sqrt(rg.random(n));L_=rg.uniform(.34,.54,n)*(1-.13*r);t=np.linspace(0,1,k)[None];wv=rg.uniform(0,6.28,n)[:,None];cw=noise3(np.stack([np.cos(a)*2,np.sin(a)*2,r*2],1),4)[:,None];env=.012+.043*sst(0,.30,t)*(1-.45*sst(.50,1,t));y=-L_[:,None]*t;x=np.cos(a)[:,None]*r[:,None]*env*1.15+.017*np.sin(t*11+cw*5)*t+.004*np.sin(t*19+wv)*t;z=np.sin(a)[:,None]*r[:,None]*env*.85+.018*np.sin(t*10+cw*4+1)*t+.004*np.cos(t*17+wv)*t
            C=np.stack([x,y,z],2);Ns=norm(np.stack([x,np.zeros_like(x)+.0,z],2)+rg.normal(0,.004,(n,1,3)));return ribbons(C,Ns,w0,w0*.40,rg.random(n),rg.normal(0,.5,n),np.repeat(np.clip(.38+.62*r,0,1)[:,None],k,1))
        put('tail_hi',tail(1300,15,.0070),False);put('tail_lo',tail(280,9,.0150),False);X['tie']=pose(tie);X['ear_']=pose(np.array((m.ear[0]-.006,m.e[1]-.036,m.ear[2]+.004)))
    # ---------- gafas de sol ----------
    from skimage import measure as MC
    face=V[(V[:,2]>m.e[2]-.02)&(np.abs(V[:,0])<.09)&(np.abs(V[:,1]-m.e[1])<.035)];br=face[(np.abs(face[:,0])<.004)&(np.abs(face[:,1]-m.e[1]-.004)<.006)][:,2].max();cy=m.e[1]-.001;ct_=.0025 if sex=='male' else -.0050;gr_=.0024 if sex=='male' else .0017;hw,hh=(.0285,.0215) if sex=='male' else (.0278,.0180);cx=.0345;K=2.3;z0=br+.0035
    q=face[(np.abs(np.abs(face[:,0])-cx)<hw)&(np.abs(face[:,1]-cy)<hh)];need=(q[:,2]+K*q[:,0]**2+.0035).max();z0=max(z0,need);print('gafas',br,z0,need)
    pw=3.2 if sex=='male' else 2.5
    def sd2(x,y,s=1.):u=np.abs((x-cx)/hw)**pw+np.abs((y-cy+ct_*(x-cx)/hw)/hh)**pw;return (u**(1/pw)-1)*hh
    res=.00115;xs=np.arange(-.010,.088,res);ys=np.arange(cy-.040,cy+.036,res);zs=np.arange(m.zc-.045,z0+.008,res);Xg,Yg,Zg=np.meshgrid(xs,ys,zs,indexing='ij');ax=np.abs(Xg);zf=z0-K*ax*ax;d2=sd2(ax,Yg);fr=np.maximum(np.abs(d2-.0012)-gr_,np.abs(Zg-zf)-.0021)
    def cap(p,q,r,ky=1.):p,q=np.array(p),np.array(q);b=q-p;h=np.clip(((ax-p[0])*b[0]+(Yg-p[1])*b[1]+(Zg-p[2])*b[2])/(b@b),0,1);return np.sqrt((ax-p[0]-h*b[0])**2+((Yg-p[1]-h*b[1])/ky)**2+(Zg-p[2]-h*b[2])**2)-r
    xe=cx+hw+.0035;ze=z0-K*xe*xe;bx=cx-hw;ex_=m.ear[0]-.010;et=m.eart-.004;fr=np.minimum(fr,cap((0,cy+.0065,z0+.0008),(bx+.002,cy+.0085,z0-K*bx*bx),.0021));fr=np.minimum(fr,cap((xe-.003,cy+.0105,ze+.002),(xe+.002,cy+.0105,ze-.006),.0019,1.9));tx=max(xe+.002,ex_);mid=(m.ear[2]+ze)/2
    side=V[(V[:,0]>.03)&(np.abs(V[:,1]-m.e[1]-.008)<.012)&(V[:,2]>m.ear[2]+.012)];sx_=lambda zz:side[np.abs(side[:,2]-zz)<.012][:,0].max()+.0022 if (np.abs(side[:,2]-zz)<.012).any() else tx
    pts=[(xe+.002,cy+.0105,ze-.006)]+[(max(sx_(zz),xe-.004) if i<2 else sx_(zz),cy+.0105+(et-cy-.0105)*u,zz) for i,(u,zz) in enumerate(((.3,ze+(m.ear[2]+.006-ze)*.33),(.65,ze+(m.ear[2]+.006-ze)*.68),(1.,m.ear[2]+.004)))];pts.append((m.ear[0]-.012,et-.022,m.ear[2]-.020))
    for p,q in zip(pts,pts[1:]):fr=np.minimum(fr,cap(p,q,.0014,1.8))
    vf,ff,_,_=MC.marching_cubes(fr,0,spacing=(res,)*3);vf+=np.array((xs[0],ys[0],zs[0]));X['gf_P0'],X['gf_F0']=vf,ff[:,::-1]
    # se queda con la mitad derecha y se refleja al decimar
    nu,nvv=14,28;LP=[];LF=[]
    for s_ in(1,-1):
        o=len(LP);c0=[cx,cy];LP.append((s_*cx,cy,z0-K*cx*cx))
        for i in range(1,nu+1):
            for j in range(nvv*2):
                an=j/(nvv*2)*2*math.pi;c,s1=math.cos(an),math.sin(an);rr=1/((abs(c)**pw+abs(s1)**pw)**(1/pw));xx=cx+hw*c*rr*i/nu;yy=cy+hh*s1*rr*i/nu-ct_*(xx-cx)/hw;LP.append((s_*xx,yy,z0-K*xx*xx))
        g_=nvv*2
        for j in range(g_):
            t=(o,o+1+j,o+1+(j+1)%g_);LF.append(t if s_>0 else t[::-1])
            for i in range(nu-1):
                a_=o+1+i*g_+j;b_=o+1+i*g_+(j+1)%g_;q=[(a_,a_+g_,b_+g_),(a_,b_+g_,b_)];LF+=q if s_>0 else [w[::-1] for w in q]
    LP=np.array(LP);LN=norm(np.stack([2*K*LP[:,0],np.zeros(len(LP)),np.ones(len(LP))],1));X['gl_P'],X['gl_N'],X['gl_F']=pose(LP),LN@ROT.T,np.array(LF);X['gf_pose']=ROT;X['gf_o']=pose(np.zeros(3))
    if sex=='male': # gorra hacia atrás
        nf,nt=72,18;P=[];Z=[];Fq=[];line=lambda f:m.e[1]+(.060*(math.cos(f)*.5+.5)+.012*(.5-.5*math.cos(f)))*m.s
        for i in range(nt+1):
            for j in range(nf):
                f=j/nf*2*math.pi;y0=line(f);b=math.atan2(y0-m.hc[1],.09);a_=b+(math.pi/2-b)*(i/nt);d=np.array((math.sin(f)*math.cos(a_),math.sin(a_),math.cos(f)*math.cos(a_)));P.append((d,f,a_))
        d=np.array([p[0] for p in P]);r=rad(d);G=r.reshape(nt+1,nf)
        for _ in range(14):G=(np.roll(G,1,1)+np.roll(G,-1,1)+2*G)/4;G[1:-1]=(G[:-2]+G[2:]+2*G[1:-1])/4;G[-1]=G[-1].mean()
        G=np.maximum(G,r.reshape(nt+1,nf)-.002)+.0125+.006*np.sin(np.linspace(0,1,nt+1)*np.pi)[:,None];V_=m.hc+d*G.reshape(-1,1);ins=m.hc+d[:nf]*(G[0]-.007)[:,None];V_=np.concatenate([V_,ins]);zn=np.concatenate([np.zeros((nt+1)*nf),np.ones(nf)*0])
        for i in range(nt):
            for j in range(nf):a_=i*nf+j;b_=i*nf+(j+1)%nf;Fq.append((a_,b_,b_+nf,a_+nf))
        o=(nt+1)*nf
        for j in range(nf):Fq.append((o+j,o+(j+1)%nf,(j+1)%nf,j))
        # visera
        nb_=26;nr_=7;B=[];bo=len(V_)
        for up in(1,0):
            for i in range(nr_+1):
                for j in range(nb_+1):
                    f=math.pi+(j/nb_-.5)*2.05;y0=line(f);dd=np.array((math.sin(f),0,math.cos(f)));jj=int(round(f/(2*math.pi)*nf))%nf;base=m.hc+d[jj]*(G[0][jj]-.002);u=i/nr_;w=(1-(2*j/nb_-1)**2)**.6;p=np.array((base[0],base[1],base[2]))*(1-0)+np.array((dd[0]*.35,0,-1.))*u*.070*w;p[1]+=.004-.030*u*u*w+.012*(1-w)*0-.016*(2*j/nb_-1)**2*u-(0 if up else .0032);B.append(p)
        V_=np.concatenate([V_,np.array(B)]);zn=np.concatenate([zn,np.ones(len(B))]);st=nb_+1;hf=(nr_+1)*st
        for i in range(nr_):
            for j in range(nb_):a_=bo+i*st+j;Fq.append((a_,a_+st,a_+st+1,a_+1));a_+=hf;Fq.append((a_,a_+1,a_+st+1,a_+st))
        for j in range(nb_):a_=bo+nr_*st+j;Fq.append((a_,a_+hf,a_+hf+1,a_+1))
        # botón
        Fq=np.array(Fq);Nc=normals(V_,Fq);X['cap_P'],X['cap_N'],X['cap_F'],X['cap_Z']=pose(V_),Nc@ROT.T,tri(Fq),zn;X['cap_line']=np.array([pose(np.array((0,m.e[1]+.058*m.s,m.zc+.09))),pose(np.array((0,m.e[1]+.014*m.s,m.zc-.10)))])
    return X
if __name__=='__main__':
    for s in sys.argv[1:] or('male','female'):build(s)

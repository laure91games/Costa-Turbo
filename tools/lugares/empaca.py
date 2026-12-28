import numpy as np,json,zlib,base64,math,sys,os
from scipy.ndimage import gaussian_filter as gf
S=1844.;NOM={'vig':'vigo','san':'santander','don':'donostia','bur':'burriana','mal':'malaga','sev':'sevilla','ner':'nerja','umb':'umbria','bil':'bilbao','mad':'madrid'}
def mat(i):
    n,x,y,z,ya,pi,ro,s,sy=i[:9];c,k=math.cos,math.sin
    Ry=np.array([[c(ya),0,k(ya)],[0,1,0],[-k(ya),0,c(ya)]]);Rx=np.array([[1,0,0],[0,c(pi),-k(pi)],[0,k(pi),c(pi)]]);Rz=np.array([[c(ro),-k(ro),0],[k(ro),c(ro),0],[0,0,1]]);return Ry@Rx@Rz@np.diag([s,s*sy,s*(i[9] if len(i)>9 else 1)]),np.array([x,y,z])
for k in sys.argv[1:]:
    q=np.load(f'out/terr_{k}.npz');c=np.load(f'out/ciu_{k}.npz');A={};blob=bytearray()
    def put(n,a):
        a=np.ascontiguousarray(a);z=zlib.compress(a.tobytes(),9)
        while len(blob)%4:blob.append(0)
        A[n]=[len(blob),len(z),str(a.dtype),list(a.shape)];blob.extend(z)
    def h16(H,lo=-32,hi=500,paso=1):
        u=np.round((np.clip(H,lo,hi)-lo)/(hi-lo)*65535/paso)*paso;u=u.astype(np.uint16);d=u.copy();d[:,1:]=u[:,1:]-u[:,:-1];b=d.view(np.uint8).reshape(*d.shape,2);return np.stack([b[...,0],b[...,1]],0)
    ent=os.path.exists(f'out/fin_{k}.npz')   # costa de una pieza
    if ent:w=np.load(f'out/fin_{k}.npz');T,U,Z=w['T'],w['U'],w['H']
    elif k in('ner','san','don','vig'):w=np.load('tmpn/tmp/world.npz' if k=='ner' else f'out/world_{k}.npz');T,U,Z=w['T'],w['U'],w['Z']
    else:T,U,Z=q['h'],q['U'],q['h']
    put('T',h16(np.where(T>-1.2,T,np.round((T+32)*65535/532/4)*4*532/65535-32),paso=1) if k=='bur' else h16(T,paso=4));U2=U.reshape(1024,2,1024,2)
    mx_,mn_=U2.max((1,3)),U2.mean((1,3));U2=np.where((mx_>.35)&(mn_>-.6),mx_,mn_) if k in('ner','san','don','vig') else mn_;put('U',h16(U2,paso=4))
    ao=np.ones_like(T)
    for s,g in((2,.10),(6,.05),(18,.022)):ao=ao/(1+np.maximum(0,gf(np.maximum(T,Z),s)-T)*g*2.2)
    put('ao',(np.clip(ao.reshape(1024,2,1024,2).mean((1,3)),0,1)*60).round().astype(np.uint8)*4)
    F,Fm=c['F'],c['Fm'];put('F',h16((F+60)/Fm[3]-32))
    Tr=c['Tr']
    if ent:   # las plantas se apoyan en la malla fundida; en lo casi vertical no hay árboles
        from scipy.ndimage import map_coordinates as mc
        H=w['H'];gz,gx=np.gradient(gf(H,1.3),S/2048);pe=np.hypot(gx,gz);f=lambda A,o=1:mc(A,[(Tr[:,1]/10/S+.5)*2048-.5,(Tr[:,0]/10/S+.5)*2048-.5],order=o,mode='nearest');y,p,mm=f(H),f(pe),f(w['m'].astype(np.float32));q_=(mm<.4)|(p<np.where(Tr[:,2]==2,1.9,1.15));q_&=~((mm>.4)&(f(H,0)<f(T,0)-.2));Tr=Tr[q_];Ty=(y[q_]-.10*np.minimum(p[q_],1.5)-.05);O_=np.load(f'out/repisa_{k}.npy') if os.path.exists(f'out/repisa_{k}.npy') else np.zeros((0,4));Tr=np.vstack([Tr,np.column_stack([np.round(O_[:,0]*10),np.round(O_[:,2]*10),O_[:,3]]).astype(np.int16)]);Ty=np.r_[Ty,O_[:,1]-.04]
        if os.path.exists(f'out/lejos_{k}.npy'):O_=np.load(f'out/lejos_{k}.npy');Tr=np.vstack([Tr,np.column_stack([np.round(O_[:,0]*10),np.round(O_[:,2]*10),np.zeros(len(O_))]).astype(np.int16)]);Ty=np.r_[Ty,O_[:,1]-.6]
        put('Ty',np.round(Ty*20).astype(np.int16));print('plantas',len(q_),'→',int(q_.sum()))
    put('Tr',Tr)
    for n in('Ev','En','Eh','Wv','Wn','Wh','Hv','Hn','Fa','Lu','Ca'):
        if n in c:put(n,c[n])
    R={}
    if k in('ner','umb','bur','san','don','vig'):
        I=json.load(open(f'out/sueltas_{k}.json' if ent else 'tmpn/tmp/inst.json' if k=='ner' else f'out/inst_{k}.json'));names=sorted({i[0] for i in I})
        for n in names:
            d=np.load(f'../pc/tmp/{n}.npz');m={'ps':float(np.abs(d['p0']).max()/32767),'r':float(np.linalg.norm(d['p0'],axis=1).max())}
            for l in range(3):
                put(f'{n}{l}p',np.round(d[f'p{l}']/m['ps']).astype(np.int16));put(f'{n}{l}u',np.round(np.clip(d[f'uv{l}'],0,1)*65535).astype(np.uint16));put(f'{n}{l}a',np.round(np.clip(d[f'ao{l}'],0,1)*255).astype(np.uint8));put(f'{n}{l}i',d[f'ix{l}'].astype(np.uint16))
            L=[]
            for i in I:
                if i[0]==n:M,t=mat(i);L+=[round(float(v),4) for v in(*M[:,0],*M[:,1],*M[:,2],*t)]
            m['m']=L;R[n]=m
    D='/home/claude/pc/site/data/';json.dump({'arr':A,'rocks':R,'far':[float(v) for v in Fm]},open(D+NOM[k]+'.json','w'),separators=(',',':'));json.dump(base64.b64encode(bytes(blob)).decode(),open(D+NOM[k]+'_t.json','w'))
    import shutil;shutil.copy(f'out/suelo_{k}.webp',D+f'suelo_{NOM[k]}.webp');print(k,len(blob)/1e6,{n:round(v[1]/1e3) for n,v in A.items() if len(n)<3},'rocas',sum(len(r['m'])//12 for r in R.values()))

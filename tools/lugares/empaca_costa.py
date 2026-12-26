# funde_*.pkl → mallas simplificadas en tres detalles que comparten vértices (meshoptimizer, bordes fijos) y empaquetado
import pickle,numpy as np,sys,subprocess,json,os,zlib,base64,shutil
K=sys.argv[1];NOM={'ner':'nerja','san':'santander','don':'donostia','vig':'vigo'}[K];d=pickle.load(open(f'out/funde_{K}.pkl','rb'));o=d['out'];T='/tmp/mo/t';shutil.rmtree(T,ignore_errors=True);os.makedirs(T)
td=np.load({'ner':'tmpn/tmp/world.npz'}.get(K,f'out/world_{K}.npz'))['td'];S=1844.
def cal(t):
    i=((t['v'][::50,0]/S+.5)*2048).astype(int);j=((t['v'][::50,2]/S+.5)*2048).astype(int);m=float(np.percentile(td[j,i],15));c=t['v'].mean(0);car=K=='ner' and -130<c[0]<110 and 130<c[2]<290;return [round(float(np.interp(m,[25,70,140,260],[.17,.11,.060,.030]))*(1.35 if car else 1),3),.032 if car else round(float(np.interp(m,[25,60,140,260],[.045,.065,.11,.18])),3)]
json.dump([cal(t) for t in o],open(f'{T}/q.json','w'))
for i,t in enumerate(o):
    t['v'].astype(np.float32).tofile(f'{T}/{i}.v');t['f'].astype(np.uint32).tofile(f'{T}/{i}.f');at=np.column_stack([t['n']*.5,t['ao'][:,None]*.6,t['tin'].clip(0,2)*.25]).astype(np.float32);at.tofile(f'{T}/{i}.a')
open('/tmp/mo/s.mjs','w').write('''
import {MeshoptSimplifier as M,MeshoptEncoder as E} from 'meshoptimizer';import fs from 'fs';await M.ready;await E.ready;M.useExperimentalFeatures=true;
const n=+process.argv[2],e0=+process.argv[3],T='/tmp/mo/t/';let r=[0,0,0,0];const rd=(f,C)=>{const b=fs.readFileSync(f);return new C(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
for(let i=0;i<n;i++){const v=rd(T+i+'.v',Float32Array),f=rd(T+i+'.f',Uint32Array),a=rd(T+i+'.a',Float32Array),w=[.12,.12,.12,.10,.03,.03,.03],tg=JSON.parse(fs.readFileSync(T+'q.json'))[i],S=M.getScale(v,3);
 const go=(ix,er,q)=>M.simplifyWithAttributes(ix,v,3,a,7,w,null,Math.floor(ix.length*q/3)*3,er/S,['LockBorder'])[0];
 const L0=go(f,tg[1],tg[0]),L1=go(L0,tg[1]*3.2,.22),L2=go(L1,tg[1]*9,.22);
 const all=new Uint32Array(L0.length+L1.length+L2.length);all.set(L0);all.set(L1,L0.length);all.set(L2,L0.length+L1.length);
 // orden: los vértices del detalle bajo primero, para que el teléfono cargue solo una parte
 const map=new Int32Array(v.length/3).fill(-1);let k=0;const cu=[];for(const L of process.argv[4]=='m'?[L2,L1,L0]:[L0,L1,L2]){const[re,u]=E.reorderMesh(new Uint32Array(L),true,true);for(let q=0;q<L.length;q++){const x=L[q];if(map[x]<0)map[x]=k++}cu.push(k)}
 const ord=new Uint32Array(k);map.forEach((m,x)=>{if(m>=0)ord[m]=x});const wr=(nm,L)=>fs.writeFileSync(T+i+nm,Buffer.from(Uint32Array.from(L,x=>map[x]).buffer));wr('.0',L0);wr('.1',L1);wr('.2',L2);fs.writeFileSync(T+i+'.o',Buffer.from(ord.buffer));fs.writeFileSync(T+i+'.c',JSON.stringify(cu));r[0]+=f.length/3;r[1]+=L0.length/3;r[2]+=L1.length/3;r[3]+=L2.length/3}
console.log('triángulos',r)''')
def pack(mob):
    bl=bytearray();R=[]
    def put(a):
        z=zlib.compress(np.ascontiguousarray(a).tobytes(),9)
        while len(bl)%4:bl.append(0)
        q=[len(bl),len(z)];bl.extend(z);return q
    dl=lambda a:np.diff(a.astype(np.int32),axis=0,prepend=0).astype(a.dtype)
    nv=ni=0
    for i,t in enumerate(o):
        cu=json.load(open(f'{T}/{i}.c'));od=np.fromfile(f'{T}/{i}.o',np.uint32);L=[np.fromfile(f'{T}/{i}.{l}',np.uint32) for l in(0,1,2)]
        if mob:od=od[:cu[1]];L=[L[1],L[2]]
        if len(L[0])<3:continue
        v=t['v'][od];c=(v.min(0)+v.max(0))/2;h=float(np.abs(v-c).max())*1.0005+1e-3;e_=max(1,int(.009/h*32767));p=(np.round((v-c)/h*32767/e_)*e_).clip(-32767,32767).astype(np.int16);n=(np.round(t['n'][od]*31)*4).astype(np.int8);cu5=lambda a,b:(np.round(np.clip(a,0,1)*(255//b))*b).astype(np.uint8);ao=cu5(t['ao'][od],8);q=cu5(t['tin'][od]*.5,8);fr=cu5(t['lej'][od]/2,16)
        assert len(od)<65536
        lo=lambda a:np.stack([a.view(np.uint8).reshape(*a.shape,2)[...,k].T for k in(0,1)]);P=dl(p);ix=[dl(x.astype(np.uint16)) for x in L]
        R.append(dict(c=[round(float(x),4) for x in c],h=round(h,5),n=len(od),r=round(float(np.linalg.norm(v-c,axis=1).max()),2),p=put(lo(P)),m=put(dl(n).T),q=put(dl(np.column_stack([q,ao,fr])).T),i=[[len(x),*put(lo(x))] for x in ix]));nv+=len(od);ni+=len(L[0])//3
    return R,bytes(bl),nv,ni
D='/home/claude/costa-turbo/data/'
for mob in(0,1):
    print(subprocess.run(['node','s.mjs',str(len(o)),sys.argv[2] if len(sys.argv)>2 else '.035','m' if mob else 'p'],cwd='/tmp/mo',capture_output=True,text=True).stdout.strip());R,b,nv,ni=pack(mob);p=D+('m/' if mob else '')+f'costa_{NOM}.json';json.dump(dict(t=R,z=base64.b64encode(b).decode()),open(p,'w'),separators=(',',':'));print(p,round(os.path.getsize(p)/1e6,2),'MB',nv,'vértices',ni,'tris')

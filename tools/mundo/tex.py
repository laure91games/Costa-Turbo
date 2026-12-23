import cv2,numpy as np,glob,json,os
from PIL import Image
D='/home/claude/dl/ph/';O='data/'
def sv(n,a,q): Image.fromarray(a[...,::-1] if a.ndim==3 else a).save(O+n+'.webp',quality=q,method=5)
def rd(p,R): i=cv2.imread(p);return cv2.resize(i,(R,R),interpolation=cv2.INTER_AREA) if i.shape[0]!=R else i
def harm(i,tgt,k,ct=1.,mask=None):
    L=cv2.cvtColor((i/255.).astype(np.float32),cv2.COLOR_BGR2LAB);m=L.reshape(-1,3) if mask is None else L[mask];mu=np.median(m,0);d=(np.array(tgt)-mu)*k;sd=m.std(0)[0];L[...,0]=(L[...,0]-mu[0])*ct*min(1.25,max(.85,13/sd))+mu[0]+d[0];L[...,1]=(L[...,1]-mu[1])*.85+mu[1]+d[1];L[...,2]=(L[...,2]-mu[2])*.85+mu[2]+d[2];return np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2BGR)*255,0,255).astype(np.uint8)
# caliza cálida mediterránea
LIM=(70,3.2,14)
RK={'coastal_cliff_01':2048,'coastal_cliff_02':2048,'coastal_cliff_04':2048,'namaqualand_cliff_02':2048,'mountainside':2048,'rock_face_01':2048,'rock_face_02':1024,'namaqualand_cliff_01':1024,'coast_land_rocks_02':1024,'coast_land_rocks_03':1024,'boulder_01':1024,'namaqualand_boulder_02':1024}
use=json.load(open('tmp/inst.json'));U={i[0] for i in use}
for n,R in RK.items():
    if n not in U: continue
    d=rd(glob.glob(f'{D}{n}/2k/textures/*_diff_2k.jpg')[0],R);a=rd(glob.glob(f'{D}{n}/2k/textures/*_arm_2k.jpg')[0],R)[...,2]/255.;nn=cv2.imread(f'tmp/{n}_n.png');mask=(np.abs(nn.astype(int)-[127,255,127]).sum(-1)>12)
    tg={'boulder_01':(58,5,14),'coast_land_rocks_02':(56,4.5,15),'coast_land_rocks_03':(56,4.5,15),'namaqualand_boulder_02':(60,4,13)}.get(n,LIM)
    h=harm(d,tg,.72,1.08,mask);h=(h*(.5+.5*np.clip(a,0,1)[...,None]**1.1)).astype(np.uint8);sv(n+'_d',h,84);sv(n+'_n',nn,90)
T=[('marble_cliff_06',(67,3.5,15),.7),('rock_face_03',(64,4,14),.8),('forrest_ground_01',(44,-6,24),.6),('withered_grass',(56,1,22),.7),('aerial_beach_01',(74,2.5,15),.85),('rocky_trail',(62,3.5,14),.75),('coral_ground_02',(44,-1,14),.55)]
for k,(n,t,w) in enumerate(T):
    g=lambda s:glob.glob(f'{D}{n}/2k/**/*_{s}_2k.jpg',recursive=True)
    d=rd(g('diff')[0],2048);ao=rd((g('ao') or g('AO') or g('arm'))[0],2048)[...,2]/255.;nr=rd(g('nor_gl')[0],2048);hh=rd(g('disp')[0],2048)[...,0].astype(np.float32);lo,hi=np.percentile(hh,[1,99]);hh=np.clip((hh-lo)/(hi-lo+1e-3),0,1)*255
    o=harm(d,t,w,1.05);o=(o*(.4+.6*ao[...,None])).astype(np.uint8);sv(f't{k}_d',o,82);sv(f't{k}_n',np.stack([hh.astype(np.uint8),nr[...,1],nr[...,2]],-1),88)  # R=nx G=ny B=altura
print(sum(os.path.getsize(f) for f in glob.glob('data/*.webp'))/1e6,'MB')

# Copias reducidas de las texturas para teléfono: site/data/*.webp -> site/data/m/*.webp
import os,re,glob,numpy as np,cv2
from PIL import Image
S='/home/claude/pc/site/data/';D=S+'m/';os.makedirs(D,exist_ok=True)
CLIFF='coastal_cliff_02|mountainside|namaqualand_cliff_02|rock_face_01'
def talla(n,w,h):
    if re.fullmatch(r'c\d+_[dn]|t\d+_[dn]',n):return 512
    if re.fullmatch(r'm\d+_[dn]',n):return 256
    if re.fullmatch(f'({CLIFF})_d',n):return 1024
    if n.startswith('sky_'):return 4096
    if n=='gente':return 512
    if n.startswith('foto_'):return 2048
    if n.startswith('gente_') and n.endswith('_c'):return 2048
    if n.startswith('gente_'):return 1024
    if n=='kit_m_n':return 1536
    if n.startswith('kit_'):return 1024
    if n=='plants_d':return 1536
    if n in('plants_n','racimos_d','racimos_n','jirones') or n.startswith('suelo_'):return 1024
    if n.startswith('portada'):return 1280
    if n=='publico':return 1440
    if n=='caus' or n.startswith('fase_'):return 0
    return 512
t=0
for f in sorted(glob.glob(S+'*.webp')):
    n=os.path.basename(f)[:-5];im=Image.open(f);w,h=im.size;W=talla(n,w,h)
    if not W:continue
    a=np.asarray(im);k=w/W;H=round(h/k);nor=n.endswith('_n')
    if a.shape[2]==4 and n[0] in 'pr' and n!='publico' or n=='publico': # recortes con transparencia: el color no se mezcla con el fondo vacío
        al=a[...,3:].astype(np.float32)/255;c=a[...,:3].astype(np.float32);q=cv2.resize(np.concatenate([c*al,al],2),(W,H),interpolation=cv2.INTER_AREA);lo=cv2.resize(c,(W,H),interpolation=cv2.INTER_AREA);A=q[...,3:];b=np.where(A>.02,q[...,:3]/np.maximum(A,.02),lo);b=np.concatenate([b,A*255],2)
    else:
        b=cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    if nor and a.shape[2]==3 and not re.match(r'[cmt]\d|kit',n):
        v=b/127.5-1;l=np.linalg.norm(v,axis=2,keepdims=True);b=(v/np.maximum(l,1e-3)+1)*127.5
    b=np.clip(b+.5,0,255).astype(np.uint8);q=90 if n.startswith('sky') else 84 if nor or n.startswith('gente') else 80
    Image.fromarray(b).save(D+n+'.webp',quality=q,method=6,exact=True,alpha_quality=92);t+=os.path.getsize(D+n+'.webp')
print(len(os.listdir(D)),'archivos',t/1e6,'MB')
import shutil;shutil.copy(S+'caus.webp',D+'caus.webp')
# Paquetes: menos peticiones desde el teléfono. h: {nombre:[inicio,largo]}, d: los archivos seguidos, en base64
import json,base64
def paquete(n):
    if n in('c0_d','c1_d','c0_n'):return 'comun'
    if re.match(r'[cm]\d',n):return 'ciudad'
    if re.match(r'sky_|suelo_|portada|publico|foto_|gente$',n):return None
    if 'boulder' in n:return 'cantos'
    return 'rocas' if re.search('cliff|rock|boulder|mountain',n) else 'comun'
G={}
for f in sorted(glob.glob(D+'*.webp')):
    n=os.path.basename(f)[:-5];k=paquete(n)
    if k:G.setdefault(k,[]).append((n,open(f,'rb').read()));os.remove(f)
for k,L in G.items():
    H={};o=0
    for n,b in L:H[n]=[o,len(b)];o+=len(b)
    open(D+k+'.json','w').write(json.dumps({'h':H,'d':base64.b64encode(b''.join(b for _,b in L)).decode()},separators=(',',':')));print(k,len(L),(o/1e6))

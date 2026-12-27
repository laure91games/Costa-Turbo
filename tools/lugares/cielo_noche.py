# cielo de noche recién llovido: nubes fotográficas (Poly Haven, CC0) reiluminadas desde abajo por la ciudad, con claros azules y alguna estrella
import cv2,numpy as np,json
D='data/';W,H=8192,2112;ex=25.
def lin(n):
    a=cv2.imread(D+f'sky_{n}.webp')[...,::-1].astype(np.float32)/255;a=np.minimum(a,.985);a=a*a;return 1.2*a/(1-a)
T=lin('temporal').mean(-1);C=lin('claros');gb=lambda a,s:cv2.GaussianBlur(cv2.copyMakeBorder(a,0,0,600,600,cv2.BORDER_WRAP),(0,0),s)[:,600:-600]
def gbig(a,s):   # desenfoque ancho, a escala reducida
    k=8;b=cv2.resize(a,(W//k,H//k),interpolation=cv2.INTER_AREA);m=min(200,W//k);b=cv2.copyMakeBorder(b,0,0,m,m,cv2.BORDER_WRAP);b=cv2.GaussianBlur(b,(0,0),s/k)[:,m:-m];return cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC)
t=T/gbig(T,300);t=np.clip(1+(t-1)*2.1,.12,3.2)                      # dibujo de las nubes, con más contraste
az=C[...,2]/(C[...,0]+1e-3);az=np.roll(az,2600,1);cl=np.clip((gb(az,3.)-1.35)/.9,0,1);cl=cl*cl*(3-2*cl)      # donde el otro cielo era azul, claro
v=(np.arange(H)+.5)/H*528/512;el=np.clip(1-v,0,1)*90.;e=el[:,None]
s=np.exp(-e/5.5)*.40+np.exp(-e/26.)*.42                             # resplandor de la ciudad, más fuerte abajo
u=((np.arange(W)+.5)/W*360)[None];mar=np.exp(-(((u-52+180)%360-180)/46)**2)         # hacia el mar no hay ciudad
s=s*(1-.62*mar)
nube=(np.array([.030,.0305,.044])[None,None]+np.array([.150,.088,.056])[None,None]*s[...,None])*t[...,None]
raso=np.array([.0050,.0098,.0250])[None,None]*(1+1.6*np.exp(-e/16.))[...,None]+np.array([.060,.040,.032])[None,None]*(s*.55)[...,None]
rs=np.random.RandomState(4);es=np.zeros((H,W),np.float32)
for _ in range(1500):
    q=rs.rand();y=int((1-np.degrees(np.arcsin(q))/90)/528*512*H)
    if 0<=y<H and q>.12:es[y,rs.randint(W)]=rs.rand()**5*1.1+.03
es=cv2.GaussianBlur(es,(0,0),.6);k=cl[...,None]*.90;I=nube*(1-k)+raso*k+(es*cl*cl)[...,None]*np.array([.9,.95,1.1])
I=I.astype(np.float32);I=np.where(e[...,None]<1.2,cv2.GaussianBlur(I,(0,0),12),I)
L=I*ex;q=np.sqrt(L/(1.2+L));rng=np.random.RandomState(1);o=np.clip(q*255+rng.rand(H,W,1)*.9-.45,0,255).round().astype(np.uint8)
cv2.imwrite(D+'sky_noche.webp',o[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite(D+'m/sky_noche.webp',cv2.resize(o,(4096,1056),interpolation=cv2.INTER_AREA)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,84])
j=json.load(open(D+'sky.json'));j['noche']={'el':.72,'az':-1.05,'rot':0.,'E':[.05,.04,.05]};json.dump(j,open(D+'sky.json','w'));print('media',I.mean((0,1)),'abajo',I[-200:].mean((0,1)))
cv2.imwrite('v_cielo.jpg',np.vstack([cv2.resize((np.clip(I*4.5,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],(1500,387),interpolation=cv2.INTER_AREA),cv2.resize((np.clip(I*4.5,0,1)**(1/2.2)*255).astype(np.uint8)[1100:,3000:4500,::-1],(1500,1012))]))

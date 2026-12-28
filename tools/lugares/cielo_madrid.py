# cielo de Madrid, a lo Velázquez: azul hondo y nubes aborregadas doradas por el sol bajo de poniente (evening_road_01, Poly Haven, CC0)
import cv2,numpy as np,math,json
from scipy.interpolate import PchipInterpolator as PC
R=np.random.RandomState(7);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));D='/home/claude/costa-turbo/data/';W,H=8192,2112
h=np.load('/home/claude/dl/ph6/ev4k.npy').astype(np.float32);h/=np.median(h[:1024]);i0,j0=2490.,918.
el=math.pi/2-(np.arange(H)+.5)/2048*(math.pi/2);u=((np.arange(W)+.5)/W*4096).astype(np.float32);U,E=np.meshgrid(u,el);Eg=np.degrees(np.maximum(E,0)).astype(np.float32);ES=math.radians(17.)
# el sol sube de 9 a 17 grados estirando la parte baja; por debajo de 1,2 grados la foto es relleno y no se usa
f=PC([0,6,17,34,60,90],[1.7,4.3,9.32,23.5,53,90])(Eg).astype(np.float32);V=((90-f)/180*2048-.5).astype(np.float32)
hp=np.concatenate([h[:,-8:],h,h[:,:8]],1);c=cv2.remap(np.minimum(hp,80.),U+7.5,V,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);c=np.maximum(c,.02)
us=(i0+.5)/4096*2*math.pi;du=(U/4096*2*math.pi-us+math.pi)%(2*math.pi)-math.pi;ca=np.cos(E)*np.cos(du)*math.cos(ES)+np.sin(E)*math.sin(ES)
m_=c.max(-1,keepdims=True);k_=np.where(m_>1.5,1.5+3.2*(1-np.exp(-(m_-1.5)/7.)),m_);c=c*k_/m_        # el disco lo pone el juego
l=c.mean(-1,keepdims=True)
def ancho(a,s,k=8):
    b=cv2.resize(a,(W//k,H//k),interpolation=cv2.INTER_AREA);m=min(int(s/k*3),W//k-1);b=cv2.copyMakeBorder(b,0,0,m,m,cv2.BORDER_WRAP);b=cv2.GaussianBlur(b,(0,0),s/k)[:,m:-m];return cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)
sat=1-c.min(-1,keepdims=True)/(c.max(-1,keepdims=True)+1e-3);nube=np.maximum(ss(.42,.12,sat),ss(.95,1.12,c[...,:1]/(c[...,2:]+1e-3)))            # gris o blanco: nube; azul: cielo
bl=ancho(l[...,0],150)[...,None];rel=np.clip(l/bl,.4,2.2)
fr=(.5+.5*np.cos(du))[...,None];lo=np.exp(-Eg/12.)[...,None];cs=np.exp(-(1-ca)/.30)[...,None]
az=np.maximum(l+(c-l)*1.38,.01)*np.array([.80,.89,1.20],np.float32)                              # azul más hondo
luz=np.array([1.50,1.11,.80],np.float32)*fr+np.array([1.30,1.05,.98],np.float32)*(1-fr);som=np.array([.80,.84,1.02],np.float32)        # nube al sol, crema; panza, malva gris
k=ss(.72,1.28,rel);nb=l*(som*(1-k)+luz*k)*(.80+.40*k);c=az*(1-nube)+nb*nube
c=c*(1-lo*fr**2*.45)+l*np.array([1.55,1.05,.62],np.float32)*lo*fr**2*.45
c+=np.array([2.2,1.35,.62],np.float32)*(np.exp(-(1-ca)/.030)*.75)[...,None]+np.array([.95,.55,.24],np.float32)*(np.exp(-(1-ca)/.20)*np.exp(-Eg/26.)*.5)[...,None]
op=ss(.45,.06,fr[...,0])[...,None];c=c*(1-op*lo*.55)+np.array([.86,.70,.76],np.float32)*op*lo*.55      # a levante, bruma rosada sobre los tejados
c*=1-ss(30,85,Eg)[...,None]*np.array([.34,.24,.10],np.float32)
q=cv2.GaussianBlur(cv2.copyMakeBorder(cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA),0,0,400,400,cv2.BORDER_WRAP),(0,0),sigmaX=36,sigmaY=.1)[:,400:-400];q=cv2.resize(q,(W,H));w=ss(3.2,.9,Eg)[...,None];c=c*(1-w)+q*w
c[2048:]=c[2047];c=np.maximum(c*.84,.008);y=np.sqrt(c/1.2/(1+c/1.2)).clip(0,.985);y8=np.clip(y*255+R.uniform(-.6,.6,y.shape),0,255).astype(np.uint8)
cv2.imwrite(D+'sky_dorada.webp',y8[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(D+'m/sky_dorada.webp',cv2.resize(y8,(4096,1056),interpolation=cv2.INTER_AREA)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86])
J=json.load(open(D+'sky.json'));J['dorada']=dict(el=ES,az=-.70,rot=-.70-us,E=[.1,.07,.04]);json.dump(J,open(D+'sky.json','w'))
t=c*.6/(1+c*.6);t=np.roll(t,int(W/2-us/2/math.pi*W),1);cv2.imwrite('/tmp/v.jpg',cv2.resize((np.clip(t,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],(1700,438),interpolation=cv2.INTER_AREA));print(c.mean((0,1)).round(2),np.percentile(c,[5,50,95,99.9]).round(2))

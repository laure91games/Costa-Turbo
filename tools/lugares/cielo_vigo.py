# cielo de la ría de Vigo: puesta de sol con nubes bajas encendidas (kloppenheim_06, Poly Haven, CC0)
import cv2,numpy as np,math,json
R=np.random.RandomState(7);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));D='/home/claude/costa-turbo/data/';W,H=4096,1056
h=cv2.imread('/home/claude/dl/ph/kloppenheim_06_puresky/kloppenheim_06_puresky_2k.hdr',-1)[...,::-1].astype(np.float32);h/=np.median(h[:512])
h=np.minimum(h,60.)
RN=[R.rand(256,256) for _ in range(8)]
def fbm(x,y,o=5):
    v=0;a=.5
    for k in range(o):
        n=256;g=RN[k];X=x*2**k;Y=y*2**k;i=np.floor(X).astype(int);j=np.floor(Y).astype(int);f=X-i;q=Y-j;f=f*f*(3-2*f);q=q*q*(3-2*q);G=lambda p,s:g[p%n,s%n];v=v+a*((G(i,j)*(1-f)+G(i+1,j)*f)*(1-q)+(G(i,j+1)*(1-f)+G(i+1,j+1)*f)*q);a*=.5
    return v-.47
L=cv2.GaussianBlur(h.max(-1)[:512],(0,0),3);j0,i0=np.unravel_index(L.argmax(),L.shape);print('sol original',90-j0/1024*180,i0)
el=math.pi/2-(np.arange(H)+.5)/1024*(math.pi/2);u=(np.arange(W)+.5)/W*2048;U,E=np.meshgrid(u,el);Eg=np.degrees(np.maximum(E,0))
# el cielo bajo se comprime un poco para que el hueco dorado quede justo encima de las islas
from scipy.interpolate import PchipInterpolator as PC
f=PC([0,7.2,16,34,90],[.35,2.7,11.0,32.5,90])(Eg);V=(90-f)/180*1024-.5
# grano fino en las nubes: turbulencia que deshilacha los bordes
X=U/2048*2*math.pi;px=np.cos(X)*3;py=np.sin(X)*3
tu=ss(4.,13.,Eg)*.9+.1;a=U/2.6;b=V/2.6;w1,w2=fbm(a+11,b+5),fbm(a+91,b+47);UU=(U-.5+w1*4.6*tu)%2048;VV=np.clip(V+w2*3.6*tu,0,509.4)
hp=np.concatenate([h,h[:,:8]],1);c=cv2.remap(hp,UU.astype(np.float32),VV.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);c=np.maximum(c,.02)
us=(i0+.5)/2048*2*math.pi;azs=us;du=(U/2048*2*math.pi-us+math.pi)%(2*math.pi)-math.pi;ES=math.radians(5.2);ca=np.cos(E)*np.cos(du)*math.cos(ES)+np.sin(E)*math.sin(ES);r=np.degrees(np.arccos(np.clip(ca,-1,1)))
# el disco lo pone el juego; lo muy claro se comprime sin perder dibujo
m_=c.max(-1,keepdims=True);k_=np.where(m_>1.6,1.6+3.4*(1-np.exp(-(m_-1.6)/7.)),m_);c=c*k_/m_
l=c.mean(-1,keepdims=True);bl=cv2.GaussianBlur(l[...,0],(0,0),46)[...,None];nube=np.clip((l/bl-1.)*1.6+.25,0,1.4)     # lo claro son nubes
fr=(.5+.5*np.cos(du))[...,None];lo=np.exp(-Eg/11.)[...,None];me=np.exp(-((Eg-17)/15.)**2)[...,None]
# azul verdoso arriba, melocotón y rosa en las nubes, oro junto al sol
c=np.maximum(l+(c-l)*1.25,.01)*np.array([.88,.96,1.10])
c=c*(1-lo*fr**2*.75)+l*np.array([1.95,.90,.30])*lo*fr**2*.75
ro=np.array([1.95,.80,.52])*(fr**1.5)+np.array([1.42,.82,.95])*(1-fr**1.5);k=np.clip(nube*(.35+.75*me+.35*lo),0,.92);c=c*(1-k)+l*ro*k*1.10
osc=np.clip(1-l/bl,0,.5)*2*(lo+me*.6);c*=1-osc*np.array([.05,.20,.16])      # panza de las nubes, malva
g=np.exp(-(1-ca)/.035)[...,None]*np.exp(-Eg/9.)[...,None];c+=np.array([2.9,1.25,.36])*g*.9;c+=np.array([1.5,.52,.14])*np.exp(-(1-ca)/.24)[...,None]*np.exp(-Eg/12.)[...,None]*.9;wa=np.exp(-(1-ca)/.42)[...,None]*np.exp(-Eg/26.)[...,None];c*=1+wa*np.array([.38,-.10,-.42])
op=ss(.42,.08,fr[...,0])[...,None];c=c*(1-op*np.exp(-(Eg/7.)**2)[...,None]*.35)+np.array([.42,.40,.60])*op*np.exp(-(Eg/7.)**2)[...,None]*.35;c*=1+op*np.exp(-((Eg-13)/7.)**2)[...,None]*np.array([.22,.02,.07])
al=ss(16,75,Eg)[...,None];c*=1-al*np.array([.42,.30,.14])
q=np.concatenate([c[:,-300:],c,c[:,:300]],1);q=cv2.GaussianBlur(q,(0,0),sigmaX=50,sigmaY=.1)[:,300:-300];w=ss(1.6,.5,Eg)[...,None];c=c*(1-w)+q*w;q=np.concatenate([c[:,-300:],c,c[:,:300]],1);q=cv2.GaussianBlur(q,(0,0),sigmaX=17,sigmaY=.1)[:,300:-300];w=ss(7.5,4.5,Eg)[...,None]*.85;c=c*(1-w)+q*w
c[1024:]=c[1023];c=np.maximum(c*.86,.008);y=np.sqrt(c/1.2/(1+c/1.2)).clip(0,.985).astype(np.float32);y8=cv2.resize(y,(8192,2112),interpolation=cv2.INTER_CUBIC);y8=np.clip(y8*255+R.uniform(-.6,.6,y8.shape),0,255).astype(np.uint8)
cv2.imwrite(D+'sky_poniente.webp',y8[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(D+'m/sky_poniente.webp',cv2.resize(y8,(4096,1056),interpolation=cv2.INTER_AREA)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
J=json.load(open(D+'sky.json'));J['poniente']=dict(el=ES,az=-.297,rot=-.297-azs,E=[.1,.06,.03]);json.dump(J,open(D+'sky.json','w'))
t=c*.6/(1+c*.6);t=np.roll(t,int(W/2-us/2/math.pi*W),1);cv2.imwrite('/tmp/v.jpg',cv2.resize((np.clip(t,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],(1800,464)));z=t[560:1030,1400:2700];cv2.imwrite('/tmp/v2.jpg',(np.clip(z,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1]);print(c.mean((0,1)).round(2),np.percentile(c,[5,50,95,99.9]).round(2))

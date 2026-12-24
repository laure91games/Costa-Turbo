# cielo de anochecer: "The sky is on fire" (Poly Haven, CC0) sin edificios ni farola, recién puesto el sol
import cv2,numpy as np,math,json
R=np.random.RandomState(7);H,W=1056,4096
h=cv2.imread('/home/claude/dl/aframe-enviropacks/package/asset/hdris/the_sky_is_on_fire_2k.hdr',-1)[...,::-1].astype(np.float32)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# farolas: se rellenan con lo que las rodea
l=np.log1p(h*4);q=(l/l.max()*255).astype(np.uint8);m=np.zeros(h.shape[:2],np.uint8)
m[322:520,452:490]=1;m[430:520,1905:1938]=1;m[366:416,500:548]=1
q=cv2.inpaint(q,m*255,9,cv2.INPAINT_TELEA);f=np.expm1(q.astype(np.float32)/255*l.max())/4;f=cv2.GaussianBlur(f,(0,0),2.5);w=cv2.GaussianBlur(m.astype(np.float32),(0,0),3)[...,None].clip(0,1);w=np.maximum(w,m[...,None]);h=h*(1-w)+f*w
h=cv2.GaussianBlur(h,(0,0),.8)
v=(np.arange(H)+.5)/1024*(math.pi/2);u=(np.arange(W)+.5)/W*2048-.5;el=math.pi/2-v
UU,EL=np.meshgrid(u,el);us=1325.   # columna del sol en el original
# fuera del arco limpio (965..1745) lo que queda por debajo de 34 grados se estira hacia el horizonte desde el cielo limpio de encima
du=(UU-us+1024)%2048-1024;suc=np.maximum(ss(-215,-372,du),ss(215,425,du))[...,None];E2=EL+math.radians(18.8)*np.clip(1-EL/math.radians(41),0,1)**2
g=lambda a,e:cv2.remap(h,a.astype(np.float32),((math.pi/2-e)/math.pi*1024-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP).astype(np.float64)
A=g(UU,np.maximum(EL,math.radians(.6)));B=g(UU,E2)
# cerca del horizonte la parte estirada se funde a lo ancho, sin columnas
Q=np.concatenate([B[:,-600:],B,B[:,:600]],1);q1,q2=[cv2.GaussianBlur(Q,(0,0),sigmaX=sx,sigmaY=.1)[:,600:-600] for sx in(38,150)];w1=ss(math.radians(27),math.radians(15),EL)[...,None];w2=ss(math.radians(15),math.radians(5),EL)[...,None];B=B*(1-w1)+q1*w1;B=B*(1-w2)+q2*w2
A2=np.concatenate([A[:,-600:],A,A[:,:600]],1);A2=cv2.GaussianBlur(A2,(0,0),sigmaX=110,sigmaY=.1)[:,600:-600];wa=ss(math.radians(2.6),math.radians(.9),EL)[...,None];A=A*(1-wa)+A2*wa;c=A*(1-suc)+B*suc;az=du/2048*2*math.pi
fr=.5+.5*np.cos(az)
# lado contrario al sol: franja azul de la sombra de la Tierra y cinturón rosado encima
t=(ss(.60,.18,fr)*np.exp(-(EL/math.radians(8))**2))[...,None];c=c*(1-t*.6)+np.array((.26,.33,.50))*t*.6
b=(ss(.7,.2,fr)*np.exp(-((EL-math.radians(14))/math.radians(7))**2))[...,None];c*=1+b*np.array((.30,.03,.06))
# resplandor de poniente y azul de la noche entrando por arriba
ca=np.cos(EL)*np.cos(az);c+=np.array((3.3,1.25,.42))*np.exp(-(1-ca)/.045)[...,None]*np.exp(-np.maximum(EL,0)/math.radians(6))[...,None]
al=ss(math.radians(14),math.radians(70),EL)[...,None]*(1-.45*fr[...,None]);c=c*(1-al*np.array((.70,.55,.28)))
l=c.mean(-1,keepdims=True);br=ss(1.2,4.,l);c=np.maximum(l+(c-l)*(1.42-.35*br),.01);c=c*(1-br*np.array((0,.22,.12)))*np.array((.965,1.0,1.03))
L=c/1.2;y=np.sqrt(L/(1+L)).clip(0,.985);y=cv2.resize(y,(8192,2112),interpolation=cv2.INTER_CUBIC);y=np.clip(y*255+R.uniform(-.7,.7,y.shape),0,255).astype(np.uint8);cv2.imwrite('site/data/sky_anochecer.webp',y[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
J=json.load(open('site/data/sky.json'));sd=(us+.5)/2048*2*math.pi;J['anochecer']=dict(el=math.radians(3.2),az=.42,rot=.42-sd,E=[.09,.05,.03]);json.dump(J,open('site/data/sky.json','w'))
print('media',c.mean((0,1)).round(2));t=c*.7/(1+c*.7);cv2.imwrite('/tmp/noche.jpg',cv2.resize((np.clip(t,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],(2000,516)))

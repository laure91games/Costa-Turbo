# cielos de Santander (table_mountain_2, nubes y claros) y San Sebastián (wasteland_clouds, última hora). Poly Haven, CC0
import cv2,numpy as np,math,json,sys
R=np.random.RandomState(7);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));D='/home/claude/costa-turbo/data/'
CF={'claros':dict(f='table_mountain_2',med=.62,az=-2.35,sat=1.12,cap=9.,sube=14.),'tarde':dict(f='wasteland_clouds',med=.80,az=.30,sat=1.16,cap=14.,sube=12.5)}
for n,c in CF.items():
    h=cv2.imread(f"/home/claude/dl/ph4/{c['f']}_puresky_4k.hdr",-1)[...,::-1].astype(np.float32);H,W=h.shape[:2];L=cv2.GaussianBlur(h.max(-1)[:H//2],(0,0),3);j,i=np.unravel_index(L.argmax(),L.shape);el=math.pi/2-(j+.5)/H*math.pi;azs=(i+.5)/W*2*math.pi
    h=h[:H//2+32]/np.median(h[:H//2]);h[H//2:]=h[H//2-1:H//2]   # el resto lo tapa el mar
    # el sol, algo más alto que en la foto: se estira la franja baja del cielo
    from scipy.interpolate import PchipInterpolator as PC
    h=np.minimum(h,400.)
    e_=90-(np.arange(H//2)+.5)/H*180;f_=PC([0,c['sube'],c['sube']+14,50,90],[0,math.degrees(el),math.degrees(el)+11.5,48,90])(e_);yy=((90-f_)/180*H-.5).astype(np.float32);xx=np.arange(W,dtype=np.float32);h[:H//2]=cv2.remap(h,np.tile(xx,(H//2,1)),np.tile(yy[:,None],(1,W)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);h=np.maximum(h,0);h[H//2:]=h[H//2-1:H//2];el=math.radians(c['sube'])
    th=(np.arange(H//2+32)+.5)/H*math.pi;ph=(np.arange(W)+.5)/W*2*math.pi;E=(math.pi/2-th)[:,None];ca=np.cos(E)*np.cos(ph-azs)[None]*math.cos(el)+np.sin(E)*math.sin(el)
    # el disco lo pone el juego: aquí solo queda su resplandor
    r=np.degrees(np.arccos(np.clip(ca,-1,1)));an=(r>11)&(r<15)&(E<math.radians(26))&(E>math.radians(5));ba=np.median(h[an],0);print(n,'corona',ba.round(2));hal=np.minimum(h,ba*(1.25+c['cap']/(1+(r/2.6)**2)[...,None]*.42));w=ss(15,8,r)[...,None];h=h*(1-w)+hal*w
    # pegado al horizonte, sin columnas
    lo=np.concatenate([h[:,-400:],h,h[:,:400]],1);lo=cv2.GaussianBlur(lo,(0,0),sigmaX=60,sigmaY=.1)[:,400:-400];w=ss(math.radians(4.2),math.radians(1.2),E)[...,None];h=h*(1-w)+lo*w
    h=h*c['med'];l=h.mean(-1,keepdims=True);h=np.maximum(l+(h-l)*c['sat'],.004)
    if n=='claros':h*=np.array([1.0,1.01,1.03])
    else:
        g=np.exp(-(1-ca)/.30)[...,None]*np.exp(-np.maximum(E,0)/math.radians(16))[...,None];h=h*(1-g*np.array([-.10,.06,.34]))   # poniente más dorado
    y=np.sqrt(h/1.2/(1+h/1.2)).clip(0,.985).astype(np.float32);y=cv2.resize(y,(8192,2112),interpolation=cv2.INTER_CUBIC);y=np.clip(y*255+R.uniform(-.6,.6,y.shape),0,255).astype(np.uint8)
    cv2.imwrite(D+f'sky_{n}.webp',y[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(D+f'm/sky_{n}.webp',cv2.resize(y,(4096,1056),interpolation=cv2.INTER_AREA)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
    J=json.load(open(D+'sky.json'));J[n]=dict(el=el,az=c['az'],rot=c['az']-azs,E=[.1,.07,.04]);json.dump(J,open(D+'sky.json','w'));print(n,'el',round(math.degrees(el),1),'media',h.mean((0,1)).round(2))

import cv2,numpy as np,math,json
R=np.random.RandomState(7);H,W=1056,4096
def fbm(x,y,o=6):
    v=0;a=.5
    for k in range(o):
        n=256;g=RN[k];X=x*2**k;Y=y*2**k;i=np.floor(X).astype(int);j=np.floor(Y).astype(int);f=X-i;h=Y-j;f=f*f*(3-2*f);h=h*h*(3-2*h);G=lambda p,q:g[p%n,q%n];v=v+a*((G(i,j)*(1-f)+G(i+1,j)*f)*(1-h)+(G(i,j+1)*(1-f)+G(i+1,j+1)*f)*h);a*=.5
    return v
RN=[R.rand(256,256) for _ in range(8)]
h=cv2.imread('/home/claude/dl/ph/qwantani_dawn_puresky/qwantani_dawn_puresky_2k.hdr',-1)[...,::-1].astype(np.float32)
h=cv2.GaussianBlur(h,(0,0),1.2);sc=1223/2048*W
v=(np.arange(H)+.5)/1024*(math.pi/2);u=(np.arange(W)+.5)/W*2*math.pi;yy,xx=np.meshgrid((v/math.pi*1024-.5).astype(np.float32),((np.arange(W)+.5)/W*2048-.5).astype(np.float32),indexing='ij')
c=cv2.remap(h,xx,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP).astype(np.float64);el=(math.pi/2-v)[:,None];az=(u-1223.5/2048*2*math.pi)[None,:];ca=np.cos(el)*np.cos(az)*math.cos(math.radians(7))+np.sin(el)*math.sin(math.radians(7))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# color: malva arriba, rosa enfrente y melocotón junto al sol
lo=np.exp(-np.maximum(el,0)/math.radians(13));hz=np.exp(-((el-math.radians(9))/math.radians(9))**2);fr=.5+.5*ca
G=np.stack([.93+.50*lo*fr**1.5+.50*hz*(1-.6*fr),.97-.02*lo*fr-.05*hz,1.10-.24*lo*fr**1.5+.10*hz*(1-fr)],-1);l=c.mean(-1,keepdims=True);c=np.maximum(l+(c-l)*1.75,0)*G
c+=np.array((3.6,1.75,.95))*(np.exp(-(1-ca)/.020)[...,None])*.9+np.array((1.25,.52,.42))*(np.exp(-(1-ca)/.16)[...,None])*.35
# nubes altas estiradas por el viento
dy=np.maximum(np.sin(el),.0)+.055;px=np.cos(el)*np.cos(az+.6)/dy;pz=np.cos(el)*np.sin(az+.6)/dy
q=fbm(px*.55+40,pz*1.9+70,7);w=fbm(px*.22+11,pz*.35+90,4);d=ss(.44,.62,q*.72+w*.42)*ss(math.radians(1.5),math.radians(9),el)*(1-.55*ss(math.radians(45),math.radians(85),el))
f2=fbm(px*2.4+5,pz*5.5+31,5);d*=.55+.75*f2
col=np.array((2.25,1.05,1.05))*(.35+1.15*fr[...,None]**2)+np.array((2.7,1.15,.65))*(fr[...,None]**10)*1.3
d=np.clip(d,0,1)[...,None]*.80;c=c*(1-d)+(col*.80+c*.25)*d
c=np.maximum(c,.02);L=c/1.2;y=np.sqrt(L/(1+L));y=np.clip(y,0,.985);y=cv2.resize(y,(8192,2112),interpolation=cv2.INTER_CUBIC);y=np.clip(y*255+R.uniform(-.7,.7,y.shape),0,255).astype(np.uint8);cv2.imwrite('site/data/sky_amanecer.webp',y[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
J=json.load(open('site/data/sky.json'));sd=1223.5/2048*2*math.pi;J['amanecer']=dict(el=math.radians(7.1),az=-.72,rot=-.72-sd,E=[.1,.06,.03]);json.dump(J,open('site/data/sky.json','w'))
print('media',c.mean((0,1)).round(2));t=c*.5/(1+c*.5);cv2.imwrite('/tmp/dawn2.jpg',cv2.resize((np.clip(t,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],(2048,528)))

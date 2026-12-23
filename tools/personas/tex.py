# atlas de color, normales y máscara (R brillo, G tela, B dibujo de la tela)
import numpy as np,cv2
A='/home/claude/microsoft/microsoft-rocketbox/Assets/Avatars/Professions/';O='/home/claude/pc/site/data/'
from PIL import Image
rd=lambda n,p,k:np.asarray(Image.open(f'{A}{n}/Textures/{p}_{k}.tga').convert('RGB'))[...,::-1].copy()
def dil(im,m,n=24): # rellena el negro de alrededor para que no asome en las costuras
    m=m.astype(np.uint8);im=im.astype(np.float32)
    for _ in range(n):
        s=cv2.blur(im*m[...,None],(3,3));c=cv2.blur(m.astype(np.float32),(3,3));w=(m==0)&(c>0);im[w]=(s/np.maximum(c,1e-6)[...,None])[w];m[w]=1
    return im
for sx,n,p in(('f','Sports_Female_01','f021'),('m','Sports_Male_01','m021')):
    h,b=rd(n,p,'head_color'),rd(n,p,'body_color');yy,xx=np.mgrid[0:2048,0:2048];B,G,R=[b[...,i].astype(int) for i in range(3)]
    if sx=='f':
        box=np.zeros((2048,2048),np.uint8);box[1782:1842,1185:1245]=1;g=cv2.GaussianBlur(b,(0,0),1.2);k=((g[...,1]>120)&(box>0)).astype(np.uint8);k=cv2.dilate(k,np.ones((9,9),np.uint8));b=cv2.inpaint(b,k,7,cv2.INPAINT_TELEA);B,G,R=[b[...,i].astype(int) for i in range(3)]
        top=(xx>555)&(xx<1485)&(yy>1560)&(R+G+B>30);bot=(yy>1165)&(yy<1385)&(B-G>4)&(R+G+B>30);cl=(top|bot).astype(np.uint8);cl=cv2.morphologyEx(cl,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));cl[(yy>1165)&(yy<1385)&(G>B+6)&(cl>0)]=0;cl=cv2.morphologyEx(cl,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));dr=np.clip((G-70)/90.,0,1)
    else:
        cl=((yy>=80)&(yy<=290)&((xx<640)|(xx>1410))&(R+G+B>12)).astype(np.uint8);L=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY).astype(np.float32);dr=np.clip(L/70.,0,1)*0
    cl=cv2.GaussianBlur(cl.astype(np.float32),(0,0),1.0)
    mh=(h.sum(2)>14);mb=(b.sum(2)>14);mh=cv2.morphologyEx(mh.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));mb=cv2.morphologyEx(mb.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    a=np.concatenate([dil(h,mh),dil(b,mb)],1);cv2.imwrite(O+f'gente_{sx}_c.webp',np.clip(a,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
    nm=np.concatenate([rd(n,p,'head_normal'),rd(n,p,'body_normal')],1);nm=cv2.resize(nm,(2048,1024),interpolation=cv2.INTER_AREA);cv2.imwrite(O+f'gente_{sx}_n.webp',nm,[cv2.IMWRITE_WEBP_QUALITY,90])
    sp=np.concatenate([rd(n,p,'head_specular').max(2),rd(n,p,'body_specular').max(2)],1).astype(np.float32);z=np.zeros((2048,2048),np.float32)
    # pelo: por color y zona, para poder teñirlo
    H=np.clip(cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.cvtColor(h,cv2.COLOR_BGR2GRAY).astype(np.float32),cv2.CV_32F,ksize=3)),(0,0),9)/9,0,1)
    u,v=xx/2048.,yy/2048.;ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));cara=np.hypot((u-.5)/(.205 if sx=='f' else .195),(v-.375)/(.255 if sx=='f' else .235));H=ss(.98,1.10,cara)*ss(.485,.425,v);H*=1-ss(.050,.036,np.hypot(np.abs(u-.5)-.248,(v-.365)*.75))
    HB=((u>.52)&(v>.64)).astype(np.float32) if sx=='f' else 0;Lc=cv2.cvtColor(h,cv2.COLOR_BGR2YCrCb).astype(np.float32);piel=ss(6,16,cv2.GaussianBlur(Lc[...,1],(0,0),5)-(148 if sx=='f' else 146));H=(H*(1-.0*piel)).astype(np.float32)
    M=np.stack([np.concatenate([H,dr.astype(np.float32)],1)*255,np.concatenate([z,cl],1)*255,sp],2);M=cv2.resize(M,(2048,1024),interpolation=cv2.INTER_AREA);cv2.imwrite(O+f'gente_{sx}_m.webp',np.clip(M,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]);print(sx,'tela',float(cl.mean()))

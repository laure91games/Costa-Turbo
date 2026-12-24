import cv2,numpy as np
CW,CH=80,176;A=np.zeros((CH*6,CW*24,4),np.uint8)
for i in range(9):
    for a in(0,1):
        for f in(0,1):
            for v in range(4):
                n=(i*2+a)*8+f*4+v;im=cv2.imread(f'/home/claude/pc/gente/r/{i}_{a}_{f}_{v}.png',-1).astype(np.float32);al=im[...,3:]/255;p=cv2.resize(np.dstack([im[...,:3]*al,al*255]),(CW,CH),interpolation=cv2.INTER_AREA);w=p[...,3:]/255;c=p[...,:3]/np.maximum(w,1e-3)
                # el color se extiende hacia fuera para que los mipmaps no saquen bordes negros
                s=p[...,:3].copy();q=w.copy();acc=np.where(w>.02,c,0);ok=(w[...,0]>.02)
                for r in(2,4,9,20,44):
                    B=cv2.GaussianBlur(p[...,:3],(0,0),r);W=cv2.GaussianBlur(w,(0,0),r)[...,None];z=(~ok)&(W[...,0]>1e-3);acc[z]=(B/np.maximum(W,1e-6))[z];ok|=z
                col=n%24;row=n//24;A[row*CH:(row+1)*CH,col*CW:(col+1)*CW]=np.dstack([acc.clip(0,255),p[...,3].clip(0,255)]).astype(np.uint8)
cv2.imwrite('/home/claude/pc/site/data/publico.webp',A,[cv2.IMWRITE_WEBP_QUALITY,84]);a=A[...,3:]/255.;cv2.imwrite('/tmp/gente.jpg',(A[...,:3]*a+95*(1-a)).astype(np.uint8))

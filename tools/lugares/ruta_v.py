from vbase import *
from rutas import cr
import sys
P=[[-200,418],[-110,385],[-10,350],[90,315],[180,268],[262,232],[340,262],[420,268],[500,214],[576,160],[634,92],[656,10],[634,-76],[574,-148],[494,-184],[416,-196],[340,-222],[262,-228],[190,-200],[130,-150],[86,-110],[36,-102],[-4,-140],[-24,-206],[-64,-252],[-128,-244],[-184,-206],[-226,-150],[-214,-80],[-206,-16],[-256,36],[-322,88],[-366,160],[-402,240],[-448,318],[-508,372],[-585,398],[-660,378],[-726,342],[-788,392],[-822,462],[-846,540],[-820,616],[-752,656],[-672,644],[-600,610],[-520,582],[-436,556],[-356,520],[-280,468]]
if __name__=='__main__':
    Q,L=cr(P);d=np.load('d_vig.npy');v=mc(d,[(Q[:,1]/S+.5)*N-.5,(Q[:,0]/S+.5)*N-.5],order=1);tt=np.gradient(Q,axis=0);y=np.unwrap(np.arctan2(tt[:,0],tt[:,1]));kr=np.abs(np.gradient(y))/(L/640);print('largo',round(L),'orilla',round(-v.max(),1),'en',int(v.argmax()),'radio mínimo',round(1/kr.max(),1),'en',int(kr.argmax()),'cerca:',[(i,int(-v[i])) for i in range(0,640,8) if v[i]>-32])
    im=cv2.imread('d_vig.png');n=im.shape[0];pp=np.round((.5-Q/S)*n*16).astype(np.int32);cv2.polylines(im,[pp],True,(0,0,255),2,cv2.LINE_AA,4)
    for i in range(0,640,40):cv2.putText(im,str(i),tuple((pp[i]//16+4).tolist()),0,.6,(0,255,255),2,cv2.LINE_AA)
    for p in 'GR':
        for e in carga()['O']:
            if e[1].get('mm')=='mussel_raft':
                for l in linR(e):
                    g=juego(p,l)
                    if (lado(*g.mean(0))>0)==(p=='R'):cv2.polylines(im,[np.round((.5-g/S)*n*16).astype(np.int32)],True,(255,255,255),1,cv2.LINE_AA,4)
    for a,b in(((-538,321),(-597.5,942)),):cv2.line(im,tuple(np.round((.5-np.array(a)/S)*n).astype(int).tolist()),tuple(np.round((.5-np.array(b)/S)*n).astype(int).tolist()),(200,200,200),6)
    for a in((-552,467),(-581.5,774.5)):cv2.circle(im,tuple(np.round((.5-np.array(a)/S)*n).astype(int).tolist()),9,(0,200,255),-1)
    cv2.imwrite('r_vig.png',im);json.dump({'x':Q[:,0].tolist(),'z':Q[:,1].tolist(),'P':P,'len':L},open('c_vig.json','w'))

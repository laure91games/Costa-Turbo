# reparto de gabarras: rampas del recorrido, gabarras fondeadas en medio y las del eslalon; escribe el trozo de PRUEBA y el de bilbao.js
import json,sys,numpy as np
from ruta_b import *
d=carga_d();L_,(PE,h,s,at)=recorrido(d)
i0=int(np.argmin([np.hypot(p[0]+560,p[1]+225) for p in L_[:len(L_)//2]]))+2;L_=L_[i0:]+L_[:i0]
Q,L=cr([list(p) for p in L_]);N_=len(Q);T=np.gradient(Q,axis=0);T/=np.hypot(*T.T)[:,None]
print('largo',L,'salida',Q[30],'desfase',13)
qs=np.arange(60,2090,1.);C=np.array([at(q)[0] for q in qs])
def eq(p):i=int(np.hypot(C[:,0]-p[0],C[:,1]-p[1]).argmin());return qs[i]
AT=np.array(cr([list(p) for p in ATJ],False)[0]) if 0 else np.array(ATJ,float)
def dist(p,l,b,g):   # hueco entre la gabarra (l por b, rumbo g) y la trazada
    c,s_=np.cos(g),np.sin(g);best=1e9
    for X in(Q,np.vstack([np.column_stack([np.linspace(a[0],e[0],12),np.linspace(a[1],e[1],12)]) for a,e in zip(AT[:-1],AT[1:])])):
        u=X-p;f=u[:,0]*s_+u[:,1]*c;w=u[:,0]*c-u[:,1]*s_;best=min(best,np.hypot(np.maximum(np.abs(f)-l/2,0),np.maximum(np.abs(w)-b/2,0)).min())
    return best
OUT=[]
def pon(q,off,l,b,carga):
    p,m,hw=at(q);t=(at(q+4)[0]-at(q-4)[0]);t/=np.hypot(*t);g=np.arctan2(t[0],t[1]);c=p+m*off;k=dist(c,l,b,g);or_=float(hw)-abs(off)-b/2;print(f'q {q} {c.round(1)} off {off} hueco {k:.1f} orilla {or_:.1f}')
    if k>7.5:OUT.append([round(float(c[0]),1),round(float(c[1]),1),round(float(g),2),l,b,carga])
QB={k:eq(p) for k,p in dict(deusto=(-180,-5),arrupe=(-385,-138),salve=(-610,-370),zubi=(-640,-727),colgante=(652,448),eusk=(220,100)).items()};print(QB)
for q,c in((150,1),(330,2),(560,1),(690,2),(930,1),(1120,1),(1290,2)):pon(q,0,24 if c==1 else 26,7.5,c)
# eslalon: la vuelta va en -38+25·sen; la gabarra ocupa el lado que deja libre
for k in range(-2,16):
    q=1375+27.5*(np.pi/2+np.pi*k)
    if not 1450<q<1792:continue
    si=(-1)**k;pon(round(q,1),-24 if q>1700 else -38+si*11,15,6,2 if k%3 else 1)
json.dump({'P':[list(map(float,p)) for p in L_],'len':L,'x':Q[:,0].tolist(),'z':Q[:,1].tolist(),'at':[ATJ]},open('c_bil2.json','w'));print(json.dumps(OUT))
R=[int(a) for a in (sys.argv[1].split(',') if len(sys.argv)>1 else '77,95,137,169,243,359,379,411,453,495,562,588'.split(','))]
print('rampas',json.dumps([[round(float(Q[i][0]),1),round(float(Q[i][1]),1)] for i in R]),[round(eq(Q[i])) for i in R])

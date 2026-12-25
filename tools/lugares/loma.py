# Peñón bajo de cima plana y paredes rectas, deformando el bolo escaneado (misma textura): boulder_01~loma
import numpy as np
P='/home/claude/pc/tmp/'
d=dict(np.load(P+'boulder_01.npz'));ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
o=dict(d);lo,hi=d['p0'].min(0),d['p0'].max(0)
def f(p):
    c=(lo+hi)/2;h=(hi-lo)/2;v=(p[:,1]-lo[1])/(hi[1]-lo[1]);u=(p[:,0]-c[0])/h[0];w=(p[:,2]-c[2])/h[2]
    r=np.hypot(u,w)+1e-6;R=np.sqrt(np.clip(1-np.clip(v-.15,0,1)**2*1.0,.05,1))       # radio típico del bolo a esa altura
    g=1+(np.clip(.93/R,1,1.55)-1)*ss(.30,.85,v)                                          # las paredes suben derechas
    v2=np.where(v<.52,v,.52+(1-np.exp(-(v-.52)*3.4))*.215)                                # la cima se aplana
    v2=v2/ (.52+(1-np.exp(-.48*3.4))*.215)
    v2=v2-(.10*w)*ss(.5,1,v)                                                              # y cae un poco hacia un lado
    return np.column_stack([u*g,v2,w*g]).astype(np.float32)   # caja: x,z en ±1, y en 0..1
for l in range(3):
    p=f(d[f'p{l}']);ix=d[f'ix{l}'].reshape(-1,3);n=np.zeros_like(p);a,b,c=p[ix[:,0]],p[ix[:,1]],p[ix[:,2]];t=np.cross(b-a,c-a)
    for k in range(3):np.add.at(n,ix[:,k],t)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    if (n*d[f'n{l}']).sum()<0:n=-n
    o[f'p{l}']=p;o[f'n{l}']=n.astype(np.float32)
for q in(P,'/home/claude/geo/tmpn/tmp/'):np.savez(q+'boulder_01~loma.npz',**o)
print(o['p0'].min(0),o['p0'].max(0))

# Arboles 3D de cerca: tronco simplificado y copa de racimos de hojas fotografiados del propio modelo escaneado
import json,glob,numpy as np,sys,math,os
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D='/home/claude/dl/ph/';NT=[('island_tree_01',230,1.05),('island_tree_02',210,.86),('island_tree_03',150,.72),('tree_small_02',240,.86)]
def lee(n):
    f=glob.glob(f'{D}{n}/1k/*.gltf')[0];g=json.load(open(f));b=np.fromfile(os.path.join(os.path.dirname(f),g['buffers'][0]['uri']),np.uint8)
    def ac(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];t={5126:np.float32,5125:np.uint32,5123:np.uint16}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(b[o:o+a['count']*k*t().nbytes].tobytes(),t).reshape(-1,k)
    M=[m['name'] for m in g['materials']];R={}
    for p in g['meshes'][0]['primitives']:
        nm=M[p['material']];k='hojas' if 'leaves' in nm else 'ramas' if 'branch' in nm else 'tronco';R[k]=(ac(p['attributes']['POSITION']),ac(p['indices']).reshape(-1,3).astype(np.int64))
    return R
def racimos(P,F,K,seed=1):
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]]]);n,l=connected_components(coo_matrix((np.ones(len(e),np.int8),(e[:,0],e[:,1])),shape=(len(P),len(P))),directed=False)
    c=np.zeros((n,3));k=np.bincount(l,minlength=n)
    for a in range(3):c[:,a]=np.bincount(l,P[:,a],minlength=n)/k
    c=c[k>3];rs=np.random.RandomState(seed);X=c[rs.choice(len(c),min(len(c),30000),False)]
    from scipy.cluster.vq import kmeans2
    C,L=kmeans2(X,K,iter=12,minit='++',seed=seed);m=np.bincount(L,minlength=K);r=np.array([np.sqrt(((X[L==i]-C[i])**2).sum(1).mean()) if m[i]>4 else 0 for i in range(K)]);return C[m>4],r[m>4],m[m>4],len(c)
if __name__=='__main__':
    for n,K,_ in NT:
        R=lee(n);C,r,m,t=racimos(*R['hojas'],K);print(n,'hojas',t,'racimos',len(C),'radio',r.mean().round(3),'copa',R['hojas'][0].min(0).round(2),R['hojas'][0].max(0).round(2));np.savez(f'rac_{n}.npz',C=C,r=r,m=m)

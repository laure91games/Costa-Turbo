import json,numpy as np,sys
c=json.load(open('c_vig.json'));x,z,L=np.array(c['x']),np.array(c['z']),c['len'];N=640
def at(s,l=0):
    i=(30+s/L*N)%N;a=int(i);f=i-a;p=np.array((x[a]*(1-f)+x[(a+1)%N]*f,z[a]*(1-f)+z[(a+1)%N]*f));t=np.array((x[(a+3)%N]-x[(a-2)%N],z[(a+3)%N]-z[(a-2)%N]));t/=np.hypot(*t);return (p+l*np.array((-t[1],t[0]))).round().astype(int).tolist()
if len(sys.argv)<2:
    t=np.gradient(np.column_stack([x,z]),axis=0);y=np.unwrap(np.arctan2(t[:,0],t[:,1]));s=np.arange(0,L,40)
    for q in s:
        i=int(30+q/L*N);k=[(i+j)%N for j in range(-3,14)];dy=np.diff(np.unwrap(y[k]));print(int(q),at(q),'giro 85 m después',round(float(np.degrees(dy.sum()))),end=' | ')
else:print(json.dumps([at(*map(float,a.split(','))) for a in sys.argv[1:]]))

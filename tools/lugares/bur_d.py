# coloca rampas, turbos y puertas por metros desde la salida
import json,numpy as np
c=json.load(open('c_bur.json'));x,z,L=np.array(c['x']),np.array(c['z']),c['len'];N=640
def at(s,l=0):
    i=(30+s/L*N)%N;a=int(i);f=i-a;p=np.array((x[a]*(1-f)+x[(a+1)%N]*f,z[a]*(1-f)+z[(a+1)%N]*f));t=np.array((x[(a+3)%N]-x[(a-2)%N],z[(a+3)%N]-z[(a-2)%N]));t/=np.hypot(*t);return p+l*np.array((-t[1],t[0])),t
print('vuelta',round(L))
for s in range(0,int(L),100):p,t=at(s);print(s,p.round(),t.round(2),end=' | ')
print()
th=np.unwrap(np.arctan2(np.roll(x,-4)-np.roll(x,4),np.roll(z,-4)-np.roll(z,4)));k=np.gradient(th)/(L/N)
print('radio mínimo por tramos',[(int(s),int(1/max(1e-4,abs(k[int(30+s/L*N)%N])))) for s in range(0,int(L),50)])
RA=[(128,0,4.6),(219,0,4.6),(310,0,4.6),(474,-2,3.4),(1112,1,3.1),(1486,1,3.6),(1650,-3,3.1),(1744,3,3.1),(1860,0,3.6),(2078,0,3.4),(2338,0,4.2)]
TU=[(386,0),(572,0),(1392,-2),(1562,2),(1975,0),(2185,0),(2440,0)]
R=[];
for s,l,w in RA:p,t=at(s,l);R.append([round(p[0],1),round(p[1],1),None,None,w])
T=[at(s,l)[0].round(1).tolist() for s,l in TU]
P=json.load(open('bur/P.json'))
AT=[[-200,270],[-280,284],[-352,279],[-396,304],[-421.5,353.7],[-436,382],[-462,420],[-505,456],[-560,482],[-614,492]]
J=lambda o:json.dumps(o,separators=(',',':')).replace('null','')
print("P:"+J(P)+",\n  rampas:"+J([[-421.5,353.7,-.463,.886,4.4]]+R)+",turbo:"+J(T)+",vallas:[],\n  atajos:[{arco:1,v:24,lim:262,k:.44,P:"+J(AT)+"}]}")

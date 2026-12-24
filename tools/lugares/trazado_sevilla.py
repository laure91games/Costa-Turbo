import numpy as np,json,re
CL=np.array([(385,480),(310,424),(210,340),(110,240),(20,140),(-60,45),(-140,-60),(-207,-172),(-265,-290)],float)
seg=np.r_[0,np.cumsum(np.hypot(*np.diff(CL,axis=0).T))];s0=seg[1]
h=np.fromfile('/tmp/h_sevilla.bin',np.float32).reshape(1230,1230);H=lambda x,z:h[int(np.clip((z+922)/1.5,0,1229)),int(np.clip((x+922)/1.5,0,1229))]
def ax(s):
    s=s+s0;p=np.array([np.interp(s,seg,CL[:,0]),np.interp(s,seg,CL[:,1])]);q=np.array([np.interp(s+25,seg,CL[:,0])-np.interp(s-25,seg,CL[:,0]),np.interp(s+25,seg,CL[:,1])-np.interp(s-25,seg,CL[:,1])]);q/=np.hypot(*q);n=np.array([-q[1],q[0]])
    f=lambda k:next(d for d in range(0,90) if H(*(p+n*k*d))>-1.2);a,b=f(1),f(-1);c=p+n*(a-b)/2;return c,n,(a+b)/2
c,n,w=ax(250);print('semiancho',w,'normal',n)
# n debe apuntar al carril de ida (oeste)
P=lambda s,o:tuple(np.round(ax(s)[0]+ax(s)[1]*o*S,1)); S=1 if n[0]>0 else -1
L=770
ida=[(95,27),(168,27),(225,5),(280,27),(335,50),(395,29),(462,27),(520,50),(575,28),(630,5),(690,22),(745,26)]
vta=[(745,-26),(650,-27),(590,-50),(535,-27),(480,-4),(420,-26),(335,-27),(275,-50),(220,-27),(165,-4),(105,-24),(20,-28)]
hs=[(-172,-196),(-196,-246),(-240,-270),(-282,-238)];hn=[(310,476),(352,488),(374,452),(332,392)]
Pt=[hn[-1]]+[P(*q) for q in ida]+hs[1:]+[P(*q) for q in vta]+hn[:-1]
bk=lambda s,o:ax(s)[2]-2.5
def valla(s,a,b,r=None):
    if r is None:return [[*P(s,a),*P(s,b)]]
    k=np.sign(b-a)*3.95;return [[*P(s,a),*P(s,r-k)],[*P(s,r+k),*P(s,b)]]
V=[];R=[]
def pon(s,a,b,r):
    V.extend(valla(s,a,b,r));
    if r is not None:d=(np.array(P(s+20,r))-np.array(P(s-20,r)))*np.sign(r);d/=np.hypot(*d);R.append((*P(s,r),round(d[0],3),round(d[1],3)))
W=lambda s:ax(s)[2]-2
pon(225,W(225),16,27);pon(335,2,38,27);pon(520,2,38,27);pon(630,W(630),16,27)
pon(590,-2,-38,-27);pon(480,-W(480),-16,-27);pon(275,-2,-38,-27);pon(165,-W(165),-16,-27)
AT=[];R2=[]
for a1,b1,r in((225,335,27),(520,630,27),(590,480,-27),(275,165,-27)):
    p,q=np.array(P(a1,r)),np.array(P(b1,r));u=(q-p)/np.hypot(*(q-p));sg=np.sign(b1-a1);AT.append([tuple((p-u*62).round(1)),tuple((p-u*34).round(1)),tuple(p),tuple(((p+q)/2).round(1)),tuple(q),tuple((q+u*30).round(1)),P(b1+sg*62,29 if r>0 else -25)]);R2+=[(*p,*u.round(3)),(*q,*u.round(3))]
R=R2
T=[P(92,27),P(392,30),P(700,-26),P(412,-26)]
J=lambda L:'['+','.join('['+','.join(f'{x:g}' for x in q)+']' for q in L)+']'
V=[q for q in V if np.hypot(q[0]-q[2],q[1]-q[3])>3]
t=f"P:{J(Pt)},\n  rampas:{J(R)},turbo:{J(T)},vallas:{J(V)},\n  atajos:[{','.join('{P:'+J(q)+'}' for q in AT)}]}},"
s=open('site/src/world.js').read();a=s.index(" {id:12,");b=s.index("\n {id:13",a);hd=s[a:s.index("P:[[",a)].replace('laps:3','laps:2');s=s[:a]+hd+t+s[b:]
open('site/src/world.js','w').write(s)

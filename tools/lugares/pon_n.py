import json,numpy as np
SEL={'san':dict(R=[(318,0),(915,2),(1330,-2),(2500,0),(2960,0),(3190,2),(3650,0)],T=[(110,0),(560,2),(1110,-2),(1720,0),(2020,2),(2760,0),(3420,-2),(3960,0)],A=[[-300,470],[-372,425],[-425,362],[-452,290],[-470,215],[-488,150],[-505,110]],ar=[-452,290]),
 'don':dict(R=[(590,0),(905,2),(1080,-2),(1440,0),(1740,2),(2250,0),(3500,0),(3645,-2)],T=[(70,0),(380,2),(730,0),(1190,-2),(1620,0),(1960,0),(2450,2),(3230,0)],A=[[-245,95],[-315,42],[-390,6],[-465,-8],[-545,-16],[-615,-26],[-682,-50]],ar=[-428,-2])}
for k,q in SEL.items():
    c=json.load(open(f'c_{k}.json'));x,z,L=np.array(c['x']),np.array(c['z']),c['len'];N=640
    def at(s,l=0):
        i=(30+s/L*N)%N;a=int(i);f=i-a;p=np.array((x[a]*(1-f)+x[(a+1)%N]*f,z[a]*(1-f)+z[(a+1)%N]*f));t=np.array((x[(a+3)%N]-x[(a-2)%N],z[(a+3)%N]-z[(a-2)%N]));t/=np.hypot(*t);return (p+l*np.array((-t[1],t[0]))).round().astype(int).tolist()
    J=lambda o:json.dumps(o,separators=(',',':'))
    R=[at(*r) for r in q['R']];
    print(f"  P:{J(c['P'])},\n  rampas:{J([q['ar']]+R)},turbo:{J([at(*t) for t in q['T']])},vallas:[],\n  atajos:[{{arco:1,P:{J(q['A'])}}}]}}");d=np.load(f'd_{k}.npy');a=np.array(q['A']);print('fondo atajo',[round(float(-d[int((v[1]/1844+.5)*2048),int((v[0]/1844+.5)*2048)])) for v in a])

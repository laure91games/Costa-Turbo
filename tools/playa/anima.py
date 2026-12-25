# movimientos: captura de Rocketbox recortada en bucles y posturas de playa hechas a mano -> anim.npz
import pickle,numpy as np,math,sys
sys.path.insert(0,'/home/claude/pc/hum');from mh import norm,rx,ry,rz,axang,ik
D=pickle.load(open('piezas.pkl','rb'));HU,PA=D['HU'],D['PA'];FPS=10;d2=math.pi/180
def q_de(R):
    m=R;t=np.trace(m)
    if t>0:s=math.sqrt(t+1)*2;q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,.25*s]
    else:
        i=int(np.argmax(np.diag(m)));j,k=(i+1)%3,(i+2)%3;s=math.sqrt(max(1+m[i,i]-m[j,j]-m[k,k],1e-12))*2;q=[0]*4;q[i]=.25*s;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s;q[3]=(m[k,j]-m[j,k])/s
    return np.array(q)
def slerp(a,b,t):
    d=a@b;b=b if d>=0 else -b;d=abs(d)
    if d>.9995:q=a+(b-a)*t;return q/np.linalg.norm(q)
    o=math.acos(d);return(math.sin((1-t)*o)*a+math.sin(t*o)*b)/math.sin(o)
def clip(s,n,dur,ini=0):
    z=np.load(f'cl_{s}_{n}.npz');nm=[str(x)[6:] for x in z['nm']];R,Ps=z['R'].astype(float),z['P'].astype(float);ix=[nm.index(b) for b in HU];Rr=np.array([D['R'][s][b] for b in HU]);G=np.einsum('tbij,bkj->tbik',R[:,ix],Rr);p=Ps[:,nm.index('Pelvis')];T=len(R);h0=D['h'][s]['Pelvis'];fz=z['fps']
    cic=dur is None or T/30<=dur+1.2
    if cic and T<60:a,b=0,T-1                                  # pasos: el clip ya es un ciclo
    else:                                                       # mejor par de fotogramas para cerrar el bucle
        L=int(min(dur,T/30-1)*30);be=(1e9,0,L)
        for a in range(int(ini*30),max(int(ini*30)+1,T-L-1),4):
            for b in range(a+int(L*.72),min(T-1,a+L+1),4):
                e=np.abs(G[a]-G[b]).sum()+np.abs(p[a]-p[b]).sum()*20
                if e<be[0]:be=(e,a,b)
        _,a,b=be
    n=max(6,round((b-a)/30*FPS));Q=np.zeros((n,len(HU),4));PP=np.zeros((n,3));mz=.0 if T<60 else .22
    for i in range(n):
        t=a+(b-a)*i/n;k=int(t);f=t-k;k2=min(k+1,T-1)
        for j in range(len(HU)):
            q=slerp(q_de(G[k,j]),q_de(G[k2,j]),f)
            w=(i/n-(1-mz))/mz if mz and i/n>1-mz else 0            # el final se funde con lo que hay antes del principio
            if w>0:
                t2=t-(b-a)
                if t2>=0:q=slerp(q,q_de(G[int(t2),j]),w)
                else:q=slerp(q,q_de(G[a,j]),w*w*(3-2*w))
            Q[i,j]=q
        PP[i]=p[k]*(1-f)+p[k2]*f
        if mz and i/n>1-mz:w=(i/n-(1-mz))/mz;w=w*w*(3-2*w);PP[i]=PP[i]*(1-w)+p[a]*w
    esc=h0[1]/(.92 if s=='f' else .90);PP[:,[0,2]]-=PP[:,[0,2]].mean(0);
    v=0
    if 'walk' in n_ or 'run' in n_:v=0
    PP*=esc;PP[:,1]=PP[:,1];return Q,PP,(b-a)/30
class Pos: # postura a mano: giros globales y huesos de tres puntos
    def __init__(s,sx):s.h=D['h'][sx];s.G={b:np.eye(3) for b in HU}
    def cad(s,root):
        X={}
        for b in HU:p=PA[b];X[b]=np.array(root,float) if p is None else X[p]+s.G[p]@(s.h[b]-s.h[p])
        return X
    def miembro(s,X,a,b,c,fin,polo,n0=(1.,0,0)):
        A,B,C=s.h[a],s.h[b],s.h[c];l1,l2=np.linalg.norm(B-A),np.linalg.norm(C-B);o=X[a];v=np.array(fin)-o;m=(l1+l2)*.998;L=np.linalg.norm(v);fin=o+v*min(1,m/L);k=ik(o,fin,l1,l2,np.array(polo,float));fr=lambda d,n:(lambda D_,m:np.stack([D_,m,np.cross(D_,m)],1))(norm(d),norm(n-norm(d)*(n@norm(d))))
        n0=np.array(n0);n1=np.cross(k-o,fin-k);n1=norm(n1) if np.linalg.norm(n1)>1e-5 else n0
        n00=np.cross(B-A,C-B);n00=norm(n00) if np.linalg.norm(n00)>2e-3 else n0
        if 'Thigh' in a:n00=np.array((1.,0,0));n1=n1 if n1[0]>0 else -n1
        s.G[a]=fr(k-o,n1)@fr(B-A,n00).T;s.G[b]=fr(fin-k,n1)@fr(C-B,n00).T;return fin
def mano(sx,tipo,f):
    s=Pos(sx);br=math.sin(f*2*math.pi);b2=math.sin(f*2*math.pi+1.3);h=s.h;hip=h['Pelvis'][1]-h['L Thigh'][1]
    if tipo in('sentA','sentB'):
        le={'sentA':(-26,-20,-14,-10),'sentB':(6,14,22,27)}[tipo];s.G['Pelvis']=rx(le[0]*d2);s.G['Spine']=rx((le[1]+br*.4)*d2);s.G['Spine1']=rx((le[2]+br*.8)*d2);s.G['Spine2']=rx((le[3]+br*1.1)*d2);s.G['Neck']=rx((le[3]*.3+2)*d2);s.G['Head']=ry((14*b2)*d2)@rx(4*d2);R0=(0,.135,0)
    elif tipo=='supino':
        for b in('Pelvis','Spine'):s.G[b]=rx(-89*d2)
        s.G['Spine1']=rx((-88+br*.8)*d2);s.G['Spine2']=rx((-87+br*1.2)*d2);s.G['Neck']=rx(-80*d2);s.G['Head']=ry(0)@rx((-74+b2)*d2)@ry(12*d2);R0=(0,.115,0)
    else:
        for b in('Pelvis','Spine'):s.G[b]=rx(88*d2)
        s.G['Spine1']=rx((84-br*.6)*d2);s.G['Spine2']=rx((78-br*.8)*d2);s.G['Neck']=rx(74*d2);s.G['Head']=rx(72*d2)@ry(48*d2);R0=(0,.115,0)
    X=s.cad(R0)
    for sd,e in(('L',1),('R',-1)):
        q=lambda n:f'{sd} {n}';s.G[q('Clavicle')]=s.G['Spine2']
        if tipo=='sentA':
            X=s.cad(R0);an=(e*.13,.085,.80) if e>0 else(e*.16,.085,.52);s.miembro(X,q('Thigh'),q('Calf'),q('Foot'),an,(e*.25,1,.15));s.G[q('Foot')]=rx((-28 if e>0 else 2)*d2)@ry(e*14*d2)
            X=s.cad(R0);w=s.miembro(X,q('UpperArm'),q('Forearm'),q('Hand'),(e*.30,.07,-.34),(e*.5,.0,-1),(0,0,1.));s.G[q('Hand')]=s.G[q('Forearm')]@rz(-e*62*d2)
        elif tipo=='sentB':
            X=s.cad(R0);s.miembro(X,q('Thigh'),q('Calf'),q('Foot'),(e*.11,.085,.46),(e*.12,1,.35));s.G[q('Foot')]=rx(3*d2)@ry(e*10*d2)
            X=s.cad(R0);k=X[q('Calf')];s.miembro(X,q('UpperArm'),q('Forearm'),q('Hand'),(e*.03,k[1]-.08,k[2]+.09),(e*1,-.35,-.1),(0,0,1.));s.G[q('Hand')]=s.G[q('Forearm')]
        elif tipo=='supino':
            X=s.cad(R0);hp=X[q('Thigh')]
            if e>0:s.miembro(X,q('Thigh'),q('Calf'),q('Foot'),(e*.15,.075,.86),(e*.4,1,0));s.G[q('Foot')]=ry(e*22*d2)@rx(-62*d2)
            else:s.miembro(X,q('Thigh'),q('Calf'),q('Foot'),(e*.13,.085,.50),(e*.25,1,.1));s.G[q('Foot')]=rx(4*d2)
            X=s.cad(R0)
            if sx=='m' and e>0 or sx=='f' and e<0:s.miembro(X,q('UpperArm'),q('Forearm'),q('Hand'),(e*.07,.09,X['Head'][2]-.10),(e*1,.05,-.35),(0,1.,0));s.G[q('Hand')]=s.G[q('Forearm')]
            else:s.miembro(X,q('UpperArm'),q('Forearm'),q('Hand'),(e*.34,.07,X[q('UpperArm')][2]+.46),(e*1,-.2,.2),(0,1.,0));s.G[q('Hand')]=s.G[q('Forearm')]
        else:
            X=s.cad(R0);s.miembro(X,q('Thigh'),q('Calf'),q('Foot'),(e*.14,.09 if e>0 else .30,-.84 if e>0 else -.72),(e*.2,-1,0) if e>0 else(e*.2,-1,-.2));s.G[q('Foot')]=s.G[q('Calf')]@rx(48*d2)
            X=s.cad(R0);s.miembro(X,q('UpperArm'),q('Forearm'),q('Hand'),(e*.05,.07,X[q('UpperArm')][2]+.24),(e*1,-.1,.15),(0,1.,0));s.G[q('Hand')]=s.G[q('Forearm')]
        s.G[q('Toe0')]=s.G[q('Foot')]
    return np.array([q_de(s.G[b]) for b in HU]),np.array(R0)
CL=[('quieto','idle_neutral_01',6,0),('quieto2','idle_neutral_03',7,0),('mira','idle_look_around_01',4.4,0),('charla','gestic_talk_relaxed_01',8,1),('charla2','gestic_talk_neutral_02',8,1),('escucha','gestic_listen_neutral_01',7,1),('rie','gestic_laugh_low',5,1),('saluda','wave_02',5,.4),('anima','cheer_01',5,1),('palmas','claphands_01',4,1),('movil','cell_phone_textmessage',7,3),('foto','take_picture',5,1),('bebe','drink_idle',7,1),('agachado','crouch_idle',6,0),('anda','walk_neutral',None,0),('pasea','walk_stroll_01',None,0),('corre','run_slow_01',None,0)]
O={};fil=0;MET=[];QQ=[];PP=[]
for s in 'fm':
    for k,n_,du,ini in CL:
        Q,P_,seg=clip(s,n_,du,ini);v={'anda':1.35,'pasea':.95,'corre':2.6}.get(k,0);MET.append([s+k,fil,len(Q),round(seg,3),v]);QQ.append(Q);PP.append(P_);fil+=len(Q)+1
    for k in('sentA','sentB','supino','prono'):
        n=26;r=[mano(s,k,i/n) for i in range(n)];MET.append([s+k,fil,n,3.9,0]);QQ.append(np.array([a for a,_ in r]));PP.append(np.array([b for _,b in r]));fil+=n+1
# signo de los cuaterniones seguido dentro de cada movimiento, y primera fila repetida al final
FQ=[];FP=[]
for Q,P_ in zip(QQ,PP):
    Q=np.concatenate([Q,Q[:1]]);P_=np.concatenate([P_,P_[:1]])
    for i in range(1,len(Q)):
        sg=np.sign((Q[i]*Q[i-1]).sum(1));sg[sg==0]=1;Q[i]*=sg[:,None]
    e=np.abs(Q[-1]-Q[0]).max()
    if e>.5:print('bucle con signo cambiado',e)
    FQ.append(Q);FP.append(P_)
np.savez('anim.npz',Q=np.concatenate(FQ),P=np.concatenate(FP));import json;json.dump(MET,open('anim.json','w'));print(fil,'filas',[(m[0],m[2],m[3]) for m in MET])

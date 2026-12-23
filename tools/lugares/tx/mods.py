# Modulos de fachada: 18 huecos (ventanas, puertas, locales) y 16 frentes (recercados, rejas, toldos...)
import cv2,numpy as np,sys
from mats import carga,lin,OUT
P=1024;rs=np.random.RandomState(3);_c={}
def foto(n):
    if n not in _c:c=lin(carga(n)[0])[...,::-1];_c[n]=(c/c.mean((0,1)),cv2.cvtColor(carga(n)[0],cv2.COLOR_BGR2GRAY).astype(np.float32)/255)
    return _c[n]
def ruido(f,s,o=4,ax=1.):
    r=np.random.RandomState(s);v=np.zeros((P,P),np.float32);a=1
    for i in range(o):
        n=max(2,int(f*2**i));v+=a*cv2.resize(r.rand(n+2,max(2,int(n*ax))+2).astype(np.float32),(P,P),interpolation=cv2.INTER_CUBIC);a*=.55
    v-=v.min();return v/v.max()
class M:
    def __init__(s,w,h,col=(.5,.5,.5),cover=1.,ox=None):
        s.w,s.h=w,h;s.ox=0 if ox is None else ox;s.C=np.ones((P,P,3),np.float32)*np.array(col,np.float32);s.H=np.zeros((P,P),np.float32);s.G=np.zeros((P,P),np.float32);s.T=np.zeros((P,P),np.float32);s.A=np.full((P,P),cover,np.float32)
        y,x=np.mgrid[0:P,0:P];s.X=(x+.5)/P*w-s.ox;s.Y=(P-y-.5)/P*h
    def pon(s,m,h=None,col=None,t=None,g=None,a=1.,tx=None,esc=1.,rot=0,k=1.):
        m=np.asarray(m,bool)
        if col is not None:
            c=np.broadcast_to(np.array(col,np.float32),s.C.shape) if np.ndim(col)<3 else col
            if tx:
                f=foto(tx)[0];u,v=(s.X,s.Y) if not rot else (s.Y,s.X);f=cv2.remap(f,((u/esc)%1*(P-1)).astype(np.float32),((v/esc)%1*(P-1)).astype(np.float32),cv2.INTER_LINEAR);c=c*(1+(f-1)*k)
            s.C=np.where(m[...,None],c,s.C)
        if h is not None:s.H=np.where(m,h,s.H)
        if t is not None:s.T[m]=t
        if g is not None:s.G[m]=g
        s.A[m]=a
    def r(s,x0,y0,x1,y1):return(s.X>=x0)&(s.X<=x1)&(s.Y>=y0)&(s.Y<=y1)
    def marco(s,x0,y0,x1,y1,b,h,**k):
        # bastidor con el canto achaflanado
        d=np.minimum(np.minimum(s.X-x0,x1-s.X),np.minimum(s.Y-y0,y1-s.Y));m=(d>=0)&(d<b);e=np.minimum(d,b-d);s.pon(m,h-.012+np.clip(e/.012,0,1)*.012,**k)
    def cristal(s,x0,y0,x1,y1,fondo,h=-.03):
        m=s.r(x0,y0,x1,y1);s.pon(m,h,fondo,g=1,t=0)
    def interior(s,sem,luz=.05):
        n=ruido(3,sem);v=np.clip(s.Y/s.h,0,1);b=(.012+luz*(.25+.75*v)*(.4+.6*n));c=np.stack([b*1.08,b,b*.88],-1);r=np.random.RandomState(sem)
        for i in range(5):   # muebles, cuadros y lamparas
            x=r.uniform(0,s.w);y=r.uniform(.15,.8)*s.h;a=r.uniform(.08,.3)*s.w;q=r.uniform(.06,.22)*s.h;m=(np.abs(s.X+s.ox-x)<a)&(np.abs(s.Y-y)<q);c[m]=c[m]*r.uniform(.3,1.9)*np.array([1,r.uniform(.75,1.),r.uniform(.5,.95)])
        return cv2.GaussianBlur(c.astype(np.float32),(0,0),9)
    def cortina(s,c,x0,x1,y0,y1,col,sem,paso=.085):
        f=ruido(7,sem,2)[P//2][None,:]+.10*ruido(2,sem+1,2);u=(s.X-x0)/paso*6.283+f*7;q=.5+.5*np.sin(u)+.22*np.sin(u*2.3+1);b=(.42+.5*np.clip(q,0,1.2))*(.72+.28*np.clip((s.Y-y0)/(y1-y0),0,1));m=s.r(x0,y0,x1,y1);k=c.copy();k[m]=(np.array(col)[None]*b[m][:,None]);return k
    def persiana(s,x0,y0,x1,y1,col=(.62,.61,.58),h=.0,paso=.048,t=1,g=.010):
        m=s.r(x0,y0,x1,y1);f=((s.Y-y0)/paso)%1;p=np.sin(np.pi*f)**.6;s.pon(m,h+g*p,np.stack([(.78+.22*p)*(1-.75*(f<.07))]*3,-1)*np.array(col,np.float32)*(.93+.1*ruido(30,7,3,.1))[...,None],t=t,g=0)
    def acaba(s,cal=1.,arriba=1.):
        for k in "CHGTA":setattr(s,k,getattr(s,k).astype(np.float32))
        H=s.H;px=P/s.h;ao=np.ones((P,P),np.float32);k=1/1.
        for d,g in((.02,9.),(.06,6.),(.16,3.)):b=cv2.GaussianBlur(H,(0,0),d*px/2);ao/=1+np.maximum(0,b-H)*g*cal
        # sombra suave hacia abajo de lo que sobresale
        so=np.zeros((P,P),np.float32)
        for i in range(1,26):
            d=i*.018;n=int(d*px)
            if n<1 or n>=P:continue
            q=np.zeros_like(H);q[n:]=H[:-n];q[:n]=H[0];so=np.maximum(so,np.clip((q-H-d*.62)/.02,0,1)*(1-i/40))
        so=cv2.GaussianBlur(so,(0,0),.012*px);ao*=1-.52*so*arriba
        gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)/8*px*(s.h/s.w if s.w!=s.h else 1);gy=-cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8*px
        s.ao=ao;s.nx=np.clip(-gx*.8,-2,2);s.ny=np.clip(-gy*.8,-2,2)
        # suciedad general y chorretones
        z=ruido(6,int(s.w*37)%91,5);y=ruido(40,int(s.h*53)%97,3);s.C=s.C*(.86+.22*z)[...,None]*ao[...,None];return s
    def sale(s):
        n=512;A=np.maximum(s.A,1e-3)[...,None];rs_=lambda a:cv2.resize(a,(n,n),interpolation=cv2.INTER_AREA);a=rs_(s.A);C=rs_(s.C*A)/np.maximum(rs_(A),1e-3)[...,None];T=rs_(s.T*A[...,0])/np.maximum(rs_(A[...,0]),1e-3);nx=rs_(s.nx*A[...,0])/np.maximum(a,1e-3);ny=rs_(s.ny*A[...,0])/np.maximum(a,1e-3)
        # extiende el color bajo lo transparente para que los niveles pequenos no se manchen
        if a.min()<.5:
            w=(a>.4).astype(np.float32);c=C*w[...,None];W=w.copy();q=C.copy();q0=np.zeros_like(C);w0=np.zeros_like(w)
            for g in(2,5,12,30,80):
                b=cv2.GaussianBlur(c,(0,0),g);d=cv2.GaussianBlur(W,(0,0),g);m=(w0<.5)&(d>.02);q0[m]=(b/np.maximum(d,1e-4)[...,None])[m];w0[m]=1
            C=np.where((a>.4)[...,None],C,q0)
        l=1/np.sqrt(nx*nx+ny*ny+1);nx,ny=nx*l,ny*l;g=rs_(s.G) if s.G.any() else np.zeros((n,n),np.float32)
        return(np.clip(C,0,1)**(1/2.2)*255).round().astype(np.uint8),(np.stack([nx*.5+.5,ny*.5+.5,np.clip(T,0,1)],-1)*255).round().astype(np.uint8),(np.clip(a,0,1)*255).round().astype(np.uint8),(np.clip(g,0,1)*255).round().astype(np.uint8)
MAD=(.30,.17,.085);BL=(.70,.69,.66);ALU=(.62,.63,.64);HI=(.022,.022,.024);PI=(.56,.52,.45)
# ---------- huecos ----------
def hojas(m,n,x0,y0,x1,y1,fondo,col,t,cu=1,tr=(),b=.055,zoc=0,tx='brown_planks_03',h=.0):
    m.marco(x0,y0,x1,y1,.045,h+.02,col=col,t=t,g=0,tx=tx,esc=.8,k=.25 if tx else 0);w=(x1-x0-.06)/n
    for i in range(n):
        a=x0+.03+i*w;q=a+w;m.cristal(a,y0+.03,q,y1-.03,fondo,h-.02);yb=y0+.03
        if zoc:
            m.pon(m.r(a,yb,q,yb+zoc),h,col,t=t,g=0,tx=tx,esc=.8,k=.25);m.marco(a+.07,yb+.09,q-.07,yb+zoc-.05,.02,h+.014,col=col,t=t,g=0);yb+=zoc-.03
        m.marco(a,yb,q,y1-.03,b,h+.012,col=col,t=t,g=0,tx=tx,esc=.8,k=.25)
        for v in range(1,cu):
            c=a+(q-a)*v/cu;m.pon(m.r(c-.012,yb+b,c+.012,y1-.03-b),h+.004,col,t=t,g=0)
        for f in tr:
            c=yb+(y1-yb)*f;m.pon(m.r(a+b,c-.012,q-b,c+.012),h+.004,col,t=t,g=0)
    if n==2:c=(x0+x1)/2;m.pon(m.r(c-.022,y0+.03,c+.022,y1-.03),h+.022,col,t=t,g=0);m.pon(m.r(c-.012,(y0+y1)/2-.06,c+.012,(y0+y1)/2+.06),h+.04,(.35,.28,.12),t=0,g=0)
def B0():
    m=M(.95,1.2);f=m.interior(11);f=m.cortina(f,0,.36,0,1.2,(.62,.60,.55),4);f=m.cortina(f,.60,.95,0,1.2,(.62,.60,.55),5);hojas(m,2,0,0,.95,1.2,f,BL,1,2,(.34,.67),b=.045);return m
def B1():
    m=M(1.4,1.3);f=m.interior(12);f=m.cortina(f,0,.5,0,1.3,(.55,.53,.49),6,.11);hojas(m,2,0,0,1.4,1.3,f,ALU,1,1,(),b=.05,tx=None);m.persiana(.03,.98,1.37,1.3,h=.03);return m
def B2():
    m=M(1.4,1.3);f=m.interior(13);hojas(m,2,0,0,1.4,1.3,f,ALU,1,1,(),b=.05,tx=None);m.persiana(.03,.38,1.37,1.3,h=.03);return m
def B3():
    m=M(1.4,1.3);m.marco(0,0,1.4,1.3,.04,.03,col=ALU,t=1);m.persiana(.04,.03,1.36,1.3,h=.0);return m
def B4():
    m=M(.95,1.2);f=m.interior(14);b=(m.Y/.045)%1;m0=m.r(0,.35,.95,1.2);f[m0]=(np.array([.5,.48,.44])*(.55+.45*np.sin(np.pi*b))[...,None])[m0];hojas(m,2,0,0,.95,1.2,f,MAD,1,1,(),b=.06);return m
def B5():
    m=M(1.05,2.5);f=m.interior(15);f=m.cortina(f,0,.42,.4,2.5,(.66,.64,.58),7);f=m.cortina(f,.62,1.05,.4,2.5,(.66,.64,.58),8);hojas(m,2,0,0,1.05,2.5,f,MAD,1,1,(.40,.70),b=.065,zoc=.62);return m
def B6():
    m=M(1.05,2.5);f=m.interior(16);x=np.abs(m.X-.525);q=(x>.20)&(m.Y>.5);f[q]=np.array([.24,.19,.13])*(.8+.4*ruido(9,3))[q][:,None];hojas(m,2,0,0,1.05,2.5,f,BL,1,1,(.5,),b=.065,zoc=.55);return m
def mallorq(m,x0,y0,x1,y1,h,col=(.62,.62,.62),t=1,b=.07):
    m.pon(m.r(x0,y0,x1,y1),h,col,t=t,g=0);p=.055;f=((m.Y-y0)/p)%1;q=m.r(x0+b,y0+b,x1-b,y1-b);yc=(y0+y1)/2;q&=np.abs(m.Y-yc)>b*.5
    m.pon(q,h-.03+.026*f,(np.array(col)*(.55+.45*f)[...,None]),t=t,g=0)
def B7():
    m=M(1.05,2.5);m.pon(m.r(0,0,1.05,2.5),0,(.6,.6,.6),t=1);mallorq(m,.03,.02,.515,2.47,.03);mallorq(m,.535,.02,1.02,2.47,.03);return m
def B8():
    m=M(1.05,2.5);f=m.interior(17);f=m.cortina(f,0,.4,.4,2.5,(.6,.58,.52),9);hojas(m,2,0,0,1.05,2.5,f,MAD,1,1,(.45,),b=.065,zoc=.6);yb=.92;q=m.r(.0,yb,1.05,2.5);s=(m.Y/.022)%1;p=np.sin(np.pi*s);n=ruido(60,5,2,.05);c=np.array([.055,.115,.052])*(.45+.6*p)[...,None]*(.7+.6*n)[...,None];c[(np.abs(m.X-.2)<.007)|(np.abs(m.X-.85)<.007)|(np.abs(m.X-.52)<.007)]=(.16,.15,.10);m.pon(q,.06+.006*p,c,t=0,g=0)
    d=np.abs(m.Y-yb);q=d<.075;p=np.sqrt(np.clip(1-(d/.075)**2,0,1));m.pon(q,.06+.09*p,np.array([.065,.13,.06])*(.5+.5*p)[...,None]*(.6+.7*n)[...,None],t=0,g=0);return m
def B9():
    m=M(2.2,2.2);f=m.interior(18,.07);f=m.cortina(f,0,.8,0,2.2,(.60,.58,.54),10,.13);hojas(m,2,0,0,2.2,2.2,f,ALU,1,1,(),b=.06,tx=None);return m
def B10():
    m=B9();m.persiana(.04,1.25,2.16,2.2,h=.04);return m
def B11():
    m=M(.98,2.2);m.pon(m.r(0,0,.98,2.2),0,(.58,.56,.52),t=1,tx='brown_planks_03',esc=1.4,k=.35);m.marco(0,0,.98,2.2,.05,.04,col=(.58,.56,.52),t=1)
    for x0,x1 in((.09,.46),(.52,.89)):
        for y0,y1 in((.12,.62),(.70,1.38),(1.46,2.10)):
            m.marco(x0,y0,x1,y1,.028,.022,col=(.6,.58,.54),t=1);m.marco(x0+.06,y0+.06,x1-.06,y1-.06,.05,.018,col=(.6,.58,.54),t=1);m.pon(m.r(x0+.11,y0+.11,x1-.11,y1-.11),.018,(.6,.58,.54),t=1,tx='brown_planks_03',esc=1.4,k=.35)
    m.pon(m.r(.483,.05,.497,2.15),-.01,(.1,.1,.1),t=0);d=np.hypot(m.X-.56,m.Y-1.08);m.pon(d<.028,.06,(.42,.32,.12),t=0);d=np.hypot(m.X-.49+.13,m.Y-1.5);m.pon((d<.05)&(d>.03),.05,(.36,.27,.10),t=0);return m
def B12():
    m=M(1.5,2.7);f=m.interior(19,.09);m.cristal(0,0,1.5,2.7,f);
    for x0,x1 in((.0,.72),(.78,1.5)):m.marco(x0,0,x1,2.05,.06,.03,col=HI,t=0,g=0);m.pon(m.r(x0,0,x1,.42),.02,HI,t=0,g=0)
    m.marco(0,2.05,1.5,2.7,.06,.03,col=HI,t=0,g=0);m.pon(m.r(.72,0,.78,2.1),.03,HI,t=0,g=0)
    for x in np.arange(.12,1.45,.115):m.pon(m.r(x-.009,.42,x+.009,2.66),.02,HI,t=0,g=0)
    for y in(.9,1.7):m.pon(m.r(0,y-.012,1.5,y+.012),.024,HI,t=0,g=0)
    m.pon(m.r(.80,.95,.83,1.35),.06,(.45,.36,.16),t=0,g=0);return m
def B13():
    m=M(2.4,2.7);f=m.interior(20,.16);r=np.random.RandomState(8)
    for i in range(26):
        x=r.uniform(.05,1.5);y=r.choice([.62,1.1,1.55]);w=r.uniform(.05,.14);h=r.uniform(.12,.34);q=m.r(x,y,x+w,y+h);c=np.array([[.5,.1,.08],[.08,.2,.42],[.6,.5,.16],[.55,.55,.52],[.1,.3,.16],[.4,.22,.3]])[r.randint(6)];f[q]=c*r.uniform(.5,1.1)
    for y in(.60,1.08,1.53):f[m.r(0,y-.025,1.55,y)]=(.35,.31,.26)
    f=cv2.GaussianBlur(f,(0,0),3);m.cristal(0,0,2.4,2.7,f);m.marco(0,.0,1.6,2.7,.05,.03,col=(.5,.5,.5),t=1,g=0);m.pon(m.r(0,0,1.6,.42),.03,(.5,.5,.5),t=1,g=0);m.marco(1.6,0,2.4,2.15,.07,.03,col=(.5,.5,.5),t=1,g=0);m.marco(1.6,2.15,2.4,2.7,.05,.03,col=(.5,.5,.5),t=1,g=0);m.pon(m.r(1.70,.9,1.73,1.4),.07,(.6,.6,.6),t=0,g=0)
    q=m.r(1.85,1.45,2.15,1.65);m.pon(q,-.01,(.75,.74,.7),t=0,g=.3);return m
def B14():
    m=M(2.4,2.7);f=m.interior(21,.13)
    for x in(.3,.9,1.5,2.1):d=np.hypot(m.X-x,(m.Y-2.05)*1.2);f+=np.exp(-(d/.12)**2)[...,None]*np.array([1.,.62,.28])*.9
    f[m.r(.1,.0,2.3,.95)]*=.6;q=m.r(.2,.86,2.2,.95);f[q]=(.26,.16,.08)
    for x in np.arange(.3,2.2,.17):f[m.r(x,1.35,x+.07,1.65)]=np.array([.12,.2,.08])*rs.uniform(.5,1.6)
    f=cv2.GaussianBlur(f,(0,0),4);m.cristal(0,0,2.4,2.7,f)
    for i in range(4):a=i*.6;m.marco(a,0,a+.6,2.2,.05,.03,col=MAD,t=1,g=0);m.pon(m.r(a,0,a+.6,.35),.02,MAD,t=1,g=0,tx='brown_planks_03',esc=1.,k=.3)
    m.marco(0,2.2,2.4,2.7,.05,.03,col=MAD,t=1,g=0);return m
def B15():
    m=M(2.5,2.4);m.persiana(0,0,2.5,2.4,(.55,.55,.55),0,.085,g=.016);m.marco(-.1,-.2,2.6,2.6,.17,.03,col=(.4,.4,.4),t=0);z=ruido(5,33,5);m.C*=(1-.3*(z>.62)*np.clip((z-.62)*8,0,1))[...,None];return m
def B16():
    m=M(3.,3.);f=m.interior(22,.05);f[m.r(0,1.7,1.48,3.)]=np.array([.42,.42,.40])*(.6+.4*np.sin(np.pi*((m.Y/.05)%1)))[m.r(0,1.7,1.48,3.)][:,None];m.cristal(0,0,3.,3.,f);m.pon(m.r(0,0,3,.62),-.03,(.055,.075,.09),g=.8,t=0)
    for x in(0,1.5,3.):m.pon(m.r(x-.035,0,x+.035,3.),.05,(.30,.31,.32),t=1,g=0)
    for y in(0,.62,3.):m.pon(m.r(0,y-.03,3.,y+.03),.03,(.30,.31,.32),t=1,g=0)
    return m
def B17():
    m=M(.95,1.2);f=m.interior(23,.035);m.pon(m.r(0,0,.95,1.2),-.2,f,t=0,g=.25);m.marco(0,0,.95,1.2,.05,.02,col=BL,t=1,g=0);r=np.random.RandomState(4)
    for x in(.18,.45,.74):
        m.pon(m.r(x-.06,.0,x+.06,.13),.05,(.33,.13,.06),t=0,g=0)
        for i in range(90):a,b=x+r.normal(0,.06),.2+abs(r.normal(0,.09));d=np.hypot(m.X-a,m.Y-b);m.pon(d<r.uniform(.01,.022),.05+r.uniform(0,.04),np.array([.06,.13,.035])*r.uniform(.5,1.6) if r.rand()<.72 else np.array([.55,.05,.09])*r.uniform(.6,1.2),t=0,g=0)
    return m
# ---------- frentes (celda de 3,2 x 3,2 m, hueco centrado) ----------
def F(w,y0,y1):
    m=M(3.2,3.2,(.5,.5,.5),0.,1.6);m.q=(w/2,y0,y1);return m
def limpia(m):   # el hueco queda libre
    w,y0,y1=m.q;h=m.r(-w,y0,w,y1);m.A[h]=0;m.H[h]=-.16
def chorro(m,x0,x1,y,l,sem,f=.4):  # escurridos bajo repisas
    n=ruido(34,sem,4,1.);n=cv2.resize(n[:40],(P,P),interpolation=cv2.INTER_LINEAR);q=m.r(x0,y-l,x1,y)&(m.A<.02);d=np.clip((y-m.Y)/l,0,1);a=np.clip((n-.42)*2.4,0,1)*(1-d)**1.3*f;m.C[q]=(.07,.065,.055);m.A[q]=a[q]
def repisa(m,w,y,col=PI,g=.055,h=.06,t=0,sem=3):
    chorro(m,-w-.06,w+.06,y-g,.95,sem);m.pon(m.r(-w-.07,y-g,w+.07,y),h,col,t=t,tx='concrete_layers_02',esc=1.5)
def sombra(m,x0,y0,x1,y1,a,bl=.05):
    q=cv2.GaussianBlur(m.r(x0,y0,x1,y1).astype(np.float32),(0,0),bl*P/3.2)*a;l=m.A<q;m.C[l]=(.03,.032,.036);m.A[l]=q[l]
def F0():
    m=F(.95,.95,2.15);repisa(m,.475,.95,sem=3);limpia(m);return m
def barrote(m,x0,y0,x1,y1,h,g=.008):
    m.pon(m.r(x0-g,y0,x1+g,y1) if x0==x1 else m.r(x0,y0-g,x1,y1+g),h,HI,t=0)
def reja(m,w,y0,y1,h=.10,esp=.115,ador=1):
    n=max(3,int(round(2*w/esp)))
    for i in range(n+1):x=-w+2*w*i/n;barrote(m,x,y0,x,y1,h)
    for y in(y0+.02,y0+(y1-y0)*.33,y0+(y1-y0)*.72,y1-.02):barrote(m,-w,y,w,y,h+.01,.011)
    if ador:
        for i in range(n):
            x=-w+2*w*(i+.5)/n;d=np.abs(np.hypot(m.X-x,m.Y-(y0+(y1-y0)*.785))-.042);m.pon(d<.007,h,HI,t=0)
def F1():
    m=F(.95,.95,2.15);d=np.maximum(np.abs(m.X)-.475,np.maximum(.95-m.Y,m.Y-2.15));q=(d>0)&(d<.09);m.pon(q,.02,(.62,.61,.58),t=0,a=.9);repisa(m,.52,.95,(.60,.58,.53),.07,.13,sem=5);m.pon(m.r(-.62,2.24,.62,2.31),.13,(.6,.59,.56),t=0);limpia(m);reja(m,.50,.97,2.22);return m
def F2():
    m=F(.95,.95,2.15);repisa(m,.475,.95,sem=6);
    for s in(-1,1):a,b=sorted((s*.49,s*.965));mallorq(m,a,.95,b,2.15,.05);sombra(m,a+.02,.90,b+.02,2.12,.4,.03)
    limpia(m);return m
def moldura(m,w,y0,y1,b,col,t,corn=1,h=.05):
    d=np.maximum(np.abs(m.X)-w,np.maximum(y0-m.Y,m.Y-y1));q=(d>0)&(d<b)&(m.Y>y0-.001);p=np.clip(d/b,0,1);m.pon(q,h*(.55+.45*((p<.22)|(p>.72))),col,t=t,tx='white_plaster_02',esc=2.)
    if corn:
        m.pon(m.r(-w-b-.05,y1+b,w+b+.05,y1+b+.05),h+.05,col,t=t);m.pon(m.r(-w-b-.10,y1+b+.05,w+b+.10,y1+b+.10),h+.11,col,t=t)
        if corn>1:m.pon((m.Y>y1+b+.10)&(m.Y<y1+b+.10+(1-np.abs(m.X)/(w+b))*.22),h+.02,col,t=t)
def F3():
    m=F(.95,.95,2.15);moldura(m,.475,.95,2.15,.15,(.62,.6,.56),1,0,.02);repisa(m,.60,.95,(.6,.58,.52),sem=7);limpia(m);return m
def F4():
    m=F(1.05,.14,2.64);moldura(m,.525,.14,2.64,.17,(.62,.6,.55),1,1);limpia(m);return m
def F5():
    m=F(1.05,.95,2.65);moldura(m,.525,.95,2.65,.16,(.62,.6,.55),1,1);repisa(m,.66,.95,(.62,.6,.55),.10,.14,1,sem=8);limpia(m);reja(m,.60,.97,2.72,.16);return m
def F6():
    m=F(1.05,.08,2.3);moldura(m,.525,.08,2.3,.07,(.62,.61,.58),0,0,.015);d=np.hypot((m.X-.86),(m.Y-2.05));m.pon(m.r(.82,1.92,.90,2.14),.14,HI,t=0);m.pon(m.r(.835,1.95,.885,2.10),.15,(.7,.55,.3),t=0);limpia(m);return m
def aire(m,x,y):
    w,h=.42,.29;sombra(m,x-w+.03,y-h-.16,x+w+.06,y+h-.03,.42,.05);chorro(m,x-.1,x+.18,y-h,.7,17,.5);m.pon(m.r(x-w,y-h,x+w,y+h),.22,(.66,.66,.63),t=0);d=np.hypot(m.X-x+.09,m.Y-y);m.pon(d<.235,.20,(.05,.05,.05),t=0)
    for r in np.arange(.03,.235,.035):m.pon(np.abs(d-r)<.006,.225,(.5,.5,.48),t=0)
    a=np.arctan2(m.Y-y,m.X-x+.09);m.pon((d<.2)&(np.abs(((a*3/6.283+d*2.)%1)-.5)<.1),.19,(.12,.12,.12),t=0);m.pon(m.r(x+.18,y-h+.05,x+w-.04,y+h-.05),.221,(.6,.6,.57),t=0)
def F7():
    m=F(1.4,1.,2.3);repisa(m,.70,1.,(.5,.49,.46),.045,.05,sem=9);aire(m,.42,.52);limpia(m);return m
def F8():
    m=F(1.4,1.,2.3);repisa(m,.70,1.,(.5,.49,.46),.045,.05,sem=10);limpia(m);return m
def toldo(m,w,y0,y1,h,fr=.16,paso=.16,on=1):
    f=(m.Y-y0)/(y1-y0);q=m.r(-w,y0,w,y1);st=((m.X+w)/paso%1)<.5;c=np.where(st[...,None],np.array([.62,.62,.62]),np.array([.80,.78,.72]))*(.62+.38*f)[...,None];sombra(m,-w+.06,y0-.55,w+.08,y0+.1,.62,.07);m.pon(q,h*(1-f)+.04,c,t=0);m.T[q&st]=1
    y=y0-fr*(.72+.28*np.abs(np.cos((m.X+w)/paso*np.pi))) if on else y0-fr;q=(np.abs(m.X)<=w)&(m.Y<y0)&(m.Y>y);c=np.where(st[...,None],np.array([.5,.5,.5]),np.array([.62,.60,.55]));m.pon(q,h+.04,c,t=0);m.T[q&st]=1
def F9():
    m=F(1.4,1.,2.3);repisa(m,.70,1.,(.5,.49,.46),.045,.05,sem=12);limpia(m);A=m.A.copy();toldo(m,.84,1.62,2.42,.55);return m
def rotulo(m,t,y,al=.24):
    from PIL import Image,ImageDraw,ImageFont
    import glob
    f=ImageFont.truetype([p for p in glob.glob('/usr/share/fonts/**/*Bold*.ttf',recursive=True) if 'Sans' in p][0],int(al/3.2*P*1.35));i=Image.new('L',(P,P));d=ImageDraw.Draw(i);w=d.textlength(t,font=f);d.text((P/2-w/2,(1-(y)/3.2)*P),t,font=f,fill=255,anchor='lm');m.pon(np.array(i)>128,.115,(.86,.85,.80),t=0)
def F10(rot='CAFÉ BAR'):
    m=F(2.4,.05,2.65);m.pon(m.r(-1.6,.0,1.6,2.75),.03,(.46,.44,.40),t=0,tx='concrete_layers_02',esc=2.);m.pon(m.r(-1.35,2.68,1.35,3.08),.09,(.55,.55,.55),t=1);m.marco(-1.35,2.68,1.35,3.08,.025,.10,col=(.7,.7,.7),t=0);rot and rotulo(m,rot,2.88)
    limpia(m);return m
def F11():
    m=F10('');toldo(m,1.4,2.02,2.72,.9,.22,.2);return m
def F12():
    m=F(1.,.02,2.22);d=np.maximum(np.abs(m.X)-.5,m.Y-2.22);q=(d>0)&(d<.20)&(m.Y>0);j=((m.Y/.36)%1<.03)&(d>0);m.pon(q,.05-.02*j,(.52,.47,.38),t=0,tx='sandstone_blocks_05',esc=2.6);m.pon(m.r(-.78,0,.78,.05),.2,(.4,.38,.35),t=0);m.pon(m.r(.80,1.55,.98,1.68),.02,(.72,.74,.76),t=0);m.pon(m.r(.84,1.58,.87,1.65)|m.r(.90,1.58,.94,1.65),.02,(.05,.1,.35),t=0);limpia(m);return m
def F13():
    m=F(1.5,.02,2.72);yc=2.72-.75;d=np.where(m.Y>yc,np.hypot(m.X,m.Y-yc),np.abs(m.X))-.75;m.pon((d>0)&(np.abs(m.X)<=.76)&(m.Y<2.74),.0,(.62,.61,.58),t=0,tx='white_plaster_02',esc=2.);q=(d>0)&(d<.20)&(m.Y>0);p=d/.2;m.pon(q,.05*(.5+.5*((p<.25)|(p>.7))),(.62,.6,.55),t=1,tx='white_plaster_02',esc=2.);m.A[d<=0]=0;m.H[d<=0]=-.2;m.arco=1;return m
def F14():
    m=F(2.5,.0,2.4);m.pon(m.r(-1.42,2.4,1.42,2.62),.04,(.46,.44,.41),t=0,tx='concrete_layers_02',esc=2.);m.pon(m.r(1.32,1.5,1.55,1.8),.02,(.75,.75,.74),t=0);d=np.hypot(m.X-1.435,m.Y-1.67);m.pon(d<.075,.022,(.45,.02,.02),t=0);m.pon((d<.055),.022,(.03,.08,.4),t=0);limpia(m);return m
def F15():
    m=F(1.05,.08,2.3);moldura(m,.525,.08,2.3,.08,(.62,.61,.58),0,0,.015);limpia(m);m.pon(m.r(-.72,.0,.72,.09),.2,(.55,.53,.48),t=0)
    for x in np.linspace(-.7,.7,14):barrote(m,x,.09,x,1.04,.2,.006)
    for y in(.17,.93,1.04):barrote(m,-.7,y,.7,y,.21,.009)
    return m
BK=[B0,B1,B2,B3,B4,B5,B6,B7,B8,B9,B10,B11,B12,B13,B14,B15,B16,B17];FR=[F0,F1,F2,F3,F4,F5,F6,F7,F8,F9,F10,F11,F12,F13,F14,F15]
if __name__=='__main__':
    pick=[int(a) for a in sys.argv[1:]];V=[]
    for i,fn in enumerate(BK+FR):
        if pick and i not in pick:continue
        m=fn().acaba(1.,1.);c,n,a,g=m.sale();b=i<len(BK);al=g if b else a
        cv2.imwrite(f'{OUT}m{i}_d.webp',np.dstack([c[...,::-1],np.maximum(al,1)]),[cv2.IMWRITE_WEBP_QUALITY,86]);cv2.imwrite(f'{OUT}m{i}_n.webp',n[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,90])
        q=c.astype(np.float32);q=q*(a[...,None]/255.)+np.array([205,200,190])*(1-a[...,None]/255.) if not b else q
        if not b:w,y0,y1=m.q;X=int((1.6-w/2)/3.2*512);Y=[int((1-y/3.2)*512) for y in(y1,y0)];z=np.zeros((512,512),bool);z[Y[0]:Y[1],X:512-X]=1;q=np.where(z[...,None],q*.0+c*(a[...,None]/255.)+30*(1-a[...,None]/255.),q)
        w,h=(m.w,m.h);t=np.zeros((512,512,3),np.uint8);e=512/max(w,h);iw,ih=int(w*e),int(h*e);t[512-ih:,:iw]=cv2.resize(q.astype(np.uint8),(iw,ih),interpolation=cv2.INTER_AREA);V.append(cv2.resize(t,(330,330),interpolation=cv2.INTER_AREA))
    while len(V)%6:V.append(np.zeros_like(V[0]))
    cv2.imwrite('mods.jpg',np.vstack([np.hstack(V[i:i+6]) for i in range(0,len(V),6)])[...,::-1],[1,90])

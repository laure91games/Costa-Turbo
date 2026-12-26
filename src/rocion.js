// Agua que levanta cada moto, la del jugador y las rivales con las mismas cuentas: cortinas que salen del canto del casco, chorro de la turbina,
// pantocazos y caídas. Nada nace como gotas sueltas al azar: nace como láminas que se rompen en hilos y gotas, y donde caen dejan espuma
import {clamp} from './world.js';
const rr=Math.random,rnd=(a=1)=>(rr()*2-1)*a,P2=Math.PI*2;
const az=n=>{const x=Math.sin(n*127.1+11.7)*43758.5453;return x-Math.floor(x)};
// vaivén suave en el tiempo: el agua sale a golpes, no a caudal fijo
export const pulso=(t,s)=>{const i=Math.floor(t),f=t-i,u=f*f*(3-2*f);return az(i+s*57)*(1-u)+az(i+1+s*57)*u};
const E=new Float32Array(24);
export class Rocion{
 constructor(spray){this.sp=spray;this.st=[];this.lej=[];this.cola=[]}
 limpia(){this.st.length=this.lej.length=this.cola.length=0}
 // lámina entre dos bocas: posición, velocidad y caudal; vx/vz, velocidad de la moto (la boca avanza mientras suelta agua)
 hoja(n,x0,y0,z0,a0,b0,c0,x1,y1,z1,a1,b1,c1,vx,vy,vz,tam,vida,op,suelo,jit,sem,fr,hue,dt){E[0]=x0;E[1]=y0;E[2]=z0;E[3]=tam;E[4]=a0;E[5]=b0;E[6]=c0;E[7]=vida;E[8]=x1;E[9]=y1;E[10]=z1;E[11]=op;E[12]=a1;E[13]=b1;E[14]=c1;E[15]=suelo;E[16]=vx;E[17]=vy;E[18]=vz;E[19]=jit;E[20]=sem;E[21]=fr;E[22]=hue;E[23]=dt;this.sp.hoja(E,n)}
 cae(t,x,z,dx,dz,r,f){if(this.cola.length<900)this.cola.push([t,x,z,dx,dz,r,f])}
 // c moto · dt · t reloj · cam cámara · cen centro de la estela fina · paso: toca marcar la superficie en este cuadro
 moto(c,dt,t,cam,cen,paso){const sp=Math.max(0,c.spd),s=Math.sin(c.yaw),k=Math.cos(c.yaw),px=c.p.x,pz=c.p.z,w=c.p.y-.12,cd=c.p.distanceTo(cam),wet=c.wet&&!c.onR,S=this.sp,vx=c.v.x,vy=c.v.y,vz=c.v.z,v=clamp((sp-3.5)/24),I=c.i*7.31+1;
  // cuánto aprieta el casco contra el agua: al caer una ola encima, más; al despegar de la cresta, nada
  const ay=dt>0?(vy-(c.vA??vy))/dt:0;c.vA=vy;c.pr=(c.pr??.6)+(clamp(.62+ay*.045,.10,2.1)-(c.pr??.6))*(1-Math.exp(-dt*16));const pr=c.pr;
  const lod=cd<34?1:cd>380?0:clamp(34/cd,.10,1),ens=Math.min(2.4,1/Math.sqrt(lod||1)),loJ=cd<64?1:cd>380?0:clamp(64/cd,.24,1),enJ=Math.min(1.9,1/Math.sqrt(loJ||1));
  const cer=Math.max(Math.abs(px-cen.x),Math.abs(pz-cen.z))<61,gas=c.eg??c.thr;
  if(paso){const ant=c.hq;c.hq=null;if(wet&&sp>1.2){const h={x:px-s*1.0,z:pz-k*1.0,X:px-s*1.95,Z:pz-k*1.95,B:px-s*7,D:pz-k*7,l:px+k*.64-s*.15,m:pz-s*.64-k*.15,n:px-k*.64-s*.15,o:pz+s*.64-k*.15};c.hq=h;
    if(ant&&Math.hypot(h.x-ant.x,h.z-ant.z)<4){const g=pulso(t*13,I),tb=clamp(sp/16);
     if(cer){this.st.push([ant.x,ant.z,h.x,h.z,.58,Math.min(.036,sp*.0016)*(.6+.5*pr),0,.25*v],[ant.X,ant.Z,h.X,h.Z,.36+.12*v,0,clamp((.30+.85*gas)*sp*.09,0,1),tb]);
      if(sp>9)this.st.push([ant.B,ant.D,h.B,h.D,.46+.22*v+.16*g,0,(.05+.44*g*g)*v*(.4+.6*gas),.75*v]);
      for(const q of[1,-1]){const e=Math.max(0,-c.vy*q)*sp/15,f=(.16+.42*pulso(t*17,I+q))*v*(.45+.55*pr)*(1+1.2*e);if(f>.03)this.st.push(q>0?[ant.l,ant.m,h.l,h.m,.17+.12*Math.min(1,e),-.010*v,Math.min(1,f),.5*v]:[ant.n,ant.o,h.n,h.o,.17+.12*Math.min(1,e),-.010*v,Math.min(1,f),.5*v])}
      // borbotones del chorro: bultos pequeños que rizan la estela
      if(gas>.2)for(let i=0;i<3;i++){const b=2.2+rr()*4,x=px-s*b+k*rnd(.5),z=pz-k*b-s*rnd(.5);this.st.push([x,z,x,z,.16+rr()*.22,rnd(.030)*v,0,.9])}}
     if(sp>5)this.lej.push([ant.X,ant.Z,h.X,h.Z,.55,0,clamp((.30+.7*gas)*sp*.06,0,.95),0])}}}
  if(!lod)return;
  if(wet&&sp>3){
   for(const q of[1,-1]){const ex=clamp(-c.vy*q*sp/15,0,1.35),de=clamp(c.vy*q*sp/15,0,1),pw=v*(.36+.36*pr)*(1+1.8*ex)*(1-.55*de);if(pw<.02)continue;
    const fl=.35+1.3*pulso(t*10.5,I+q*.37),vo=(1.5+sp*.092)*(.75+.40*pr)+sp*.165*ex,vu=(.8+sp*.054)*(.50+.70*pr)+sp*.075*ex,z0=.98-.85*v,z1=-.62-.40*v,X0=px+s*z0+k*.40*q,Z0=pz+k*z0-s*.40*q,X1=px+s*z1+k*.56*q,Z1=pz+k*z1-s*.56*q,f0=sp*.66,f1=sp*.44;
    this.hoja(760*pw*fl*lod*dt,X0,w+.02,Z0,s*f0+k*vo*q,vu,k*f0-s*vo*q,X1,w,Z1,s*f1+k*vo*.72*q,vu*.62,k*f1-s*vo*.72*q,vx,vy*.5,vz,.0046*ens,.72,.9,w,.32+sp*.012,I+q,6.5,.85,dt);
    let n=(c['j'+q]||0)+dt*84*pw*(.30+.85*fl)*S.qj*loJ;while(n>1){n--;const u=rr(),f=f0+(f1-f0)*u,j=.72+rr()*.45,o=vo*(1-.28*u)*j,p=vu*(1-.38*u)*j,b=sp*(.20+.25*rr());
      S.jiron(X0+(X1-X0)*u+k*q*.05,w-.04,Z0+(Z1-Z0)*u-s*q*.05,s*f+k*o*q,p,k*f-s*o*q,k*o*q*1.1-s*b,p*1.15+.3,-s*o*q*1.1-k*b,(.24+.32*Math.min(1.4,pw)+rr()*.34+.28*ex)*enJ,.36+rr()*.36+.12*ex,.62+.34*Math.min(1,pw),Math.min(3,(u*2.2+rr()*1.7)|0),w)}c['j'+q]=n;
    if(paso&&cer&&rr()<34*pw/60*2){const j=.7+rr()*.5,tf=(vu*j*2+.25)/9.6,f=(f0+f1)*.5;this.cae(t+tf,px+(s*f+k*vo*q*j)*tf+k*.5*q+rnd(.4)+s*rnd(.9),pz+(k*f-s*vo*q*j)*tf-s*.5*q+rnd(.4)+k*rnd(.9),s*f*.012+k*q*rr()*.12,k*f*.012-s*q*rr()*.12,.05+.13*rr()*rr()+.05*ex,.14+.34*rr())}}
   // chorro de la turbina: casi quieto respecto al mar mientras la moto se va, así que dibuja un caballete detrás
   if(gas>.12){const a=(c.steerIn||0)*.30,g=gas*(.30+.70*v),fl=.5+pulso(t*12.5,I+3.3),bk=sp*.16-1.6*gas,la=-Math.sin(a)*(3+sp*.12),up=1.2+3.0*g*(.40+.7*fl),X=px-s*1.62,Z=pz-k*1.62;
    this.hoja(560*g*fl*lod*dt,X+k*.15,w+.04,Z-s*.15,s*bk+k*(la+.75),up*.80,k*bk-s*(la+.75),X-k*.15,w+.04,Z+s*.15,s*bk+k*(la-.75),up,k*bk-s*(la-.75),vx,vy*.5,vz,.0050*ens,.85,.9,w,.75,I+5,3.2,.7,dt);
    let n=(c.jj||0)+dt*56*g*(.3+.8*fl)*S.qj*loJ;while(n>1){n--;const j=.6+rr()*.6,l=la+rnd(.9);S.jiron(X-s*rr()*.5,w-.06,Z-k*rr()*.5,s*bk+k*l,up*j,k*bk-s*l,k*l*.5-s*sp*.10,up*j+.6,-s*l*.5-k*sp*.10,(.26+.28*g+rr()*.32)*enJ,.40+rr()*.38,.74,1+(rr()*3|0),w)}c.jj=n;
    if(paso&&cer&&rr()<.22*g){const tf=.35+rr()*.35;this.cae(t+tf,X+(s*bk+k*la)*tf+rnd(.7),Z+(k*bk-s*la)*tf+rnd(.7),rnd(.12),rnd(.12),.07+.17*rr()*rr(),.18+.36*rr())}}
   // bruma: la gota más fina se queda flotando detrás y se la lleva el viento
   {let n=(c.jn||0)+dt*15*v*(.55+.45*pr)*S.qj*loJ;while(n>1){n--;const b=1.6+rr()*2.6;S.add(2,px-s*b+k*rnd(1),w+.25+rr()*.25,pz-k*b-s*rnd(1),s*sp*.16+k*rnd(1.1),.5+rr()*.9,k*sp*.16-s*rnd(1.1),(.45+rr()*.55)*enJ,.8+rr()*.9,.12+.10*v,0)}c.jn=n}
   // casco lento: empuja agua con la proa en vez de cortarla
   if(sp<11&&gas>.2){let n=(c.jl||0)+dt*16*gas*S.qj*loJ;while(n>1){n--;const q=rr()<.5?1:-1;S.jiron(px+s*(.9+rr()*.4)+k*.35*q,w-.06,pz+k*(.9+rr()*.4)-s*.35*q,s*sp*.9+k*1.5*q,.9+rr()*.7,k*sp*.9-s*1.5*q,k*q,1,-s*q,.22+rr()*.16,.35+rr()*.2,.5,rr()*2|0,w)}c.jl=n}}
  // pantocazo: la proa parte la ola y abre dos alas de agua
  if(c.pg>0){const g=c.pg;c.pg=0;for(const q of[1,-1]){const vo=2.2+4.6*g+sp*.05,vu=1.5+3.6*g,X0=px+s*1.25+k*.22*q,Z0=pz+k*1.25-s*.22*q,X1=px+s*.05+k*.52*q,Z1=pz+k*.05-s*.52*q;
    this.hoja((60+190*g)*lod,X0,w+.05,Z0,s*sp*.72+k*vo*.7*q,vu,k*sp*.72-s*vo*.7*q,X1,w,Z1,s*sp*.58+k*vo*q,vu*.6,k*sp*.58-s*vo*q,vx,vy*.3,vz,.0064*ens,.85,.95,w,.6,I+q*3+t,7,.8,.05);
    for(let i=0,n=Math.ceil((3+7*g)*S.qj*loJ);i<n;i++){const u=rr(),j=.65+rr()*.6,f=sp*(.72-.14*u);S.jiron(X0+(X1-X0)*u,w-.05,Z0+(Z1-Z0)*u,s*f+k*vo*j*q,vu*j*(1-.35*u),k*f-s*vo*j*q,k*vo*q*j-s*sp*.18,vu*j+.5,-s*vo*q*j-k*sp*.18,(.38+.42*g+rr()*.3)*enJ,.40+rr()*.3,.85,rr()*2.6|0,w)}
    if(cer)for(let i=0;i<4+7*g;i++){const j=.6+rr()*.7,tf=vu*j*2/9.6;this.cae(t+tf,px+(s*sp*.65+k*vo*q*j)*tf+rnd(.4),pz+(k*sp*.65-s*vo*q*j)*tf+rnd(.4),rnd(.14),rnd(.14),.08+.18*rr()*rr(),.18+.36*rr())}}}
  // caída de un salto: corona de agua alrededor del casco
  if(c.land>.22){const m=Math.min(1.8,c.land);this.corona(px,w,pz,vx*.55,vz*.55,m,lod,ens,loJ,enJ,t,1.25,s,k);if(cer)this.st.push([px-s,pz-k,px+s,pz+k,.75+.55*m,.11*m,.55+.3*m,1])}}
 // salpicadura en redondo: de una caída, un golpe o un piloto al agua
 corona(x,y,z,vx,vz,m,lod,ens,loJ,enJ,t,la=0,s=0,k=0){const S=this.sp,N=8,sem=rr()*50,R=.35+.35*m;const boca=i=>{const a=i/N*P2,e=Math.cos(a),f=Math.sin(a),g=(1.5+2.7*m)*(.7+.6*az(i%N+sem)),X=e*R,Z=f*(R+la);return[x+k*X+s*Z,z-s*X+k*Z,vx+(k*e+s*f)*g,vz+(-s*e+k*f)*g,(1.6+3.5*m)*(.55+.75*az(i%N+sem+31))]};
  for(let i=0;i<N;i++){const a=boca(i),b=boca(i+1);this.hoja((26+70*m)*lod,a[0],y,a[1],a[2],a[4],a[3],b[0],y,b[1],b[2],b[4],b[3],vx,0,vz,.0062*ens,.95,.95,y,.55,sem+i,5,.75,.04);
   for(let j=0,n=Math.ceil((1+2.4*m)*S.qj*loJ);j<n;j++){const u=rr(),f=.6+rr()*.65,ux=a[2]+(b[2]-a[2])*u-vx,uz=a[3]+(b[3]-a[3])*u-vz,up=(a[4]+(b[4]-a[4])*u)*f;S.jiron(a[0]+(b[0]-a[0])*u,y-.06,a[1]+(b[1]-a[1])*u,vx+ux*f,up,vz+uz*f,ux,up+1,uz,(.36+.44*m+rr()*.3)*enJ,.42+.16*m+rr()*.3,.9,rr()*3|0,y)}
   for(let j=0;j<2+3*m;j++){const f=.6+rr()*.7,tf=a[4]*f*2/9.6;this.cae(t+tf,a[0]+a[2]*f*tf+rnd(.4),a[1]+a[3]*f*tf+rnd(.4),rnd(.14),rnd(.14),.08+.20*rr()*rr(),.20+.38*rr())}}
  for(let j=0;j<3*m*S.qj*loJ;j++)S.add(2,x+rnd(1.6),y+.4,z+rnd(1.6),vx+rnd(1.4),1+rr()*1.4,vz+rnd(1.4),(.6+rr()*.7)*enJ,.8+rr()*.8,.16,0)}
 golpe(x,y,z,vx,vz,k,cam,t){const d=Math.hypot(x-cam.x,z-cam.z);if(d>200)return;const lod=d<34?1:clamp(34/d,.15,1),e=1/Math.sqrt(lod);this.corona(x,y,z,vx,vz,.12+k*1.05,lod,e,lod,Math.min(1.6,e),t)}
 // agua que ya ha caído: motas de espuma donde toca
 posa(t,cen){const C=this.cola;for(let i=C.length-1;i>=0;i--){const q=C[i];if(q[0]>t)continue;C[i]=C[C.length-1];C.pop();if(t-q[0]<.3&&Math.max(Math.abs(q[1]-cen.x),Math.abs(q[2]-cen.z))<62)this.st.push([q[1],q[2],q[1]+q[3],q[2]+q[4],q[5],.006,q[6],.25])}}
}

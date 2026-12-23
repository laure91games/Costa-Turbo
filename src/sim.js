// Física de la moto: casco, propulsión, derrape, vuelo, choques con daños, caídas e IA
import * as THREE from 'three';
import {course,nearest,hAt,slopeAt,clamp,lerp,sstep,setCourse} from './world.js';
const G=11.2,PT=[[0,-.10,1.25],[.46,-.05,.35],[-.46,-.05,.35],[.42,-.13,-1.2],[-.42,-.13,-1.2]];
const HL=1.12,HR=.60,INR=1.15;                      // cápsula del casco (media longitud, radio) e inercia de guiñada por unidad de masa
const IDLE={steer:0,thr:0,brk:0,boost:0,top:33.5};
const RP=[[90,262,470],[148,302,578],[174,296,570],[92,206,388],[72,270,508],[84,300,474],[98,240,466],[148,360,502],[82,278,512]];export const ramps=RP[0].map(()=>({L:9,W:3.1,H:2.15,y:0}));
const ponRampas=()=>ramps.forEach((r,j)=>{const i=RP[course.k][j];Object.assign(r,{i,x:course.x[i],z:course.z[i],tx:course.tx[i],tz:course.tz[i]})});ponRampas();
const rampY=t=>.12+2.15*t*t*(1.6-.6*t),rampS=t=>2.15*(3.2*t-1.8*t*t)/9;
const KEEL=[[1.4,-.05],[.8,.26],[0,.34],[-1.35,.31]]; // puntos de apoyo de la quilla: distancia al centro y calado
// boyas de las puertas: flotan, se apartan al golpearlas y vuelven a su sitio
export const buoys=[];
export function setGates(L){buoys.length=0;L.forEach((g,i)=>{for(const s of[1,-1]){const x=g.x-g.tz*g.w*s,z=g.z+g.tx*g.w*s;buoys.push({i,s,x0:x,z0:z,x,z,vx:0,vz:0})}})}
setGates(course.gates);
// cambia de recorrido: trazado, rampas y boyas
export function setRuta(k){setCourse(k);ponRampas();setGates(course.gates)}
// obstáculos fijos: patas del arco y veleros fondeados (los añade el juego)
export const fixed=[];
const v=new THREE.Vector3(),fw=new THREE.Vector3(),e=new THREE.Euler(0,0,0,'YXZ'),qA=new THREE.Quaternion(),qB=new THREE.Quaternion(),qC=new THREE.Quaternion(),SEAT=new THREE.Vector3(0,1.12,-.12);
const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
export class Craft{
 constructor(model,ai){this.m=model;this.ai=ai;this.pl=ai?0:1;this.p=new THREE.Vector3();this.v=new THREE.Vector3();this.q=new THREE.Quaternion();this.pd=PT.map(()=>0);this.ev=[];this.dm=[0,0,0,0];this.repair();this.reset(0,0,0)}
 reset(x,z,yaw){this.p.set(x,0,z);this.v.set(0,0,0);this.yaw=yaw;this.pitch=this.roll=this.vy=this.vp=this.vr=0;this.air=0;this.wet=1;this.spd=0;this.lat=0;this.thr=0;this.tr=null;this.stun=0;this.wy=0;this.land=0;this.pd.fill(0);this.stuck=0;this.eg=0;this.dr=this.slip=this.draft=this.scr=0;this.down=null;this.safe=0;this.fallK=0;this.ev.length=0;[this.idx]=nearest(x,z);this.sx=x;this.sz=z}
 repair(){this.dm.fill(0);this.kill=0;this.mf=0;this.m?.repair?.()}
 get dmg(){const d=this.dm;return clamp(Math.max(...d)*.6+(d[0]+d[1]+d[2]+d[3])*.2)}
 surf(W,x,z){let h=W.hull(x,z,Math.max(0,this.spd));return h}
 // rampa: superficie rígida; la quilla se apoya en proa, centro y popa y la moto toma su pendiente
 ramp_(h){let on=0;const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw);for(const r of ramps){const dx=this.p.x-r.x,dz=this.p.z-r.z;if(dx*dx+dz*dz>64)continue;const co=sy*r.tx+cy*r.tz,a=dx*r.tx+dz*r.tz,b=dx*-r.tz+dz*r.tx;if(co<.35||Math.abs(b)>r.W+.25)continue;
  for(let k=0;k<2;k++)for(const[l,kd]of KEEL){const s=a+l*Math.cos(this.pitch)*co;if(s<-r.L/2-.3||s>r.L/2)continue;const t=clamp((s+r.L/2)/r.L),sf=r.y+rampY(t)+kd,y=this.p.y-l*Math.sin(this.pitch),pen=sf-y;if(pen<-.03||pen>.85)continue;on=1;
   const m=1+l*l/.95,sl=(this.v.x*r.tx+this.v.z*r.tz)*rampS(t);if(pen>0){this.p.y+=pen/m;this.pitch=clamp(this.pitch-pen/m*l/.95,-1.05,.95)}const vn=this.v.y-this.vp*l-sl;if(vn<0){this.v.y-=vn/m;this.vp+=vn/m*l/.95}}
  if(on){const w=this.v.x*sy+this.v.z*cy,d=G*rampS(clamp((a+r.L/2)/r.L))*h*.8;if(w>7){this.v.x-=sy*d;this.v.z-=cy*d}this.roll*=Math.exp(-h*9);this.vr*=Math.exp(-h*12);this.rT=.06;this.v.y=Math.min(this.v.y,6.7);break}}return on}
 // impulso (por unidad de masa) aplicado en un punto r respecto al centro
 kick(rx,rz,jx,jz){this.v.x+=jx;this.v.z+=jz;this.vy+=(rz*jx-rx*jz)/INR;this.vr+=(jx*Math.cos(this.yaw)-jz*Math.sin(this.yaw))*.32}
 // daño por zonas: [proa, popa, babor, estribor]
 hurt(s,rx,ry,rz,nx,nz){const a=Math.pow(Math.max(0,s-2),1.3)/105*(this.ai&&!this.human?.8:1);if(a<=0)return 0;const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw),lz=rx*sy+rz*cy,lx=rx*cy-rz*sy,b=sstep(.5,1.2,lz),t=sstep(.5,1.2,-lz),D=this.dm;
  D[0]=clamp(D[0]+a*b);D[1]=clamp(D[1]+a*t);const k=lx>0?2:3;D[k]=clamp(D[k]+a*(1-Math.max(b,t)*.6));
  if(Math.max(...D)>=1&&!(this.kill>0)){this.kill=2.6;this.ev.push({k:'kill'})}
  if(a>.012)this.m.dent?.(lx,ry,lz,nx*cy-nz*sy,-.10,nx*sy+nz*cy,Math.min(.17,.035+a*.42),.26+Math.min(.34,a*1.1));return a}
 // el piloto sale despedido; vuelve a subir en unos dos segundos
 fall(vx,vy,vz){if(this.down)return;v.copy(SEAT).applyQuaternion(this.q);this.down={t:0,p:this.p.clone().add(v),v:new THREE.Vector3(vx,vy,vz),a:new THREE.Vector3(Math.random()-.5,Math.random()*.6-.3,Math.random()-.5).normalize(),w:5+Math.random()*4,g:0,wet:0,q:this.q.clone()};this.tr=null;this.m.body.rotation.set(0,0,0);this.m.body.position.set(0,0,0);this.ev.push({k:'fall'})}
 swim(W,h){const d=this.down;d.t+=h;if(!d.wet){d.v.y-=G*h;d.g+=d.w*h;d.p.addScaledVector(d.v,h);const y=W.h(d.p.x,d.p.z);if(d.p.y<y){d.wet=1;d.v.x*=.45;d.v.z*=.45;this.ev.push({k:'splash',x:d.p.x,y,z:d.p.z,s:1})}}
  else{const y=W.h(d.p.x,d.p.z)-.30;d.p.y+=(y-d.p.y)*(1-Math.exp(-h*5));const k=Math.exp(-h*1.4);d.v.x*=k;d.v.z*=k;const g=d.t>.8?1-Math.exp(-h*2.6):0;d.p.x+=d.v.x*h+(this.p.x-d.p.x)*g;d.p.z+=d.v.z*h+(this.p.z-d.p.z)*g;d.g*=Math.exp(-h*3)}
  if(d.t>2.15){this.down=null;this.safe=2.5;this.stun=0;this.ev.push({k:'up'})}}
 step(W,h,c){ // c: steer(-1..1 dcha +), thr, brk, boost, lean(-1 morro arriba .. 1 abajo)
  if(this.safe>0)this.safe-=h;if(this.kill>0&&(this.kill-=h)<=0)for(let i=0;i<4;i++)this.dm[i]=Math.min(this.dm[i],.72);
  if(this.down){this.swim(W,h);c=IDLE}
  e.set(this.pitch,this.yaw,this.roll);this.q.setFromEuler(e);const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw),D=this.dm;
  const u=this.v.x*sy+this.v.z*cy,sp=Math.max(0,u);
  // motor: pierde fuerza con la popa dañada y, si está muy tocado, da tirones
  let eng=this.kill>0?0:1-.24*D[1];if(D[1]>.55){this.mf-=h;if(this.mf<-.14)this.mf=.25+Math.random()*1.3*(1.4-D[1]);if(this.mf<0)eng*=.2}
  if(this.rT>0)this.rT-=h;this.onR=this.rT>0;
  const tc=c.thr*eng*(this.stun>0?.4:1);this.eg+=(tc-this.eg)*(1-Math.exp(-h*(tc>this.eg?3.4:4.6))); // el jugador nota cómo sube y baja de vueltas el motor
  const pl=this.pl,thr=pl&&!this.down?Math.max(this.eg,c.boost?tc:0):tc,st=clamp(c.steer+(D[3]-D[2])*.15*clamp(sp/10),-1,1),as=Math.abs(st);
  // flotación en cinco puntos: muelle, amortiguación y planeo
  let fy=0,tp=0,tr=0,nw=0,front=0,back=0,imp=0;const plane=.06*sstep(6,16,sp);
  for(let i=0;i<5;i++){const l=PT[i];v.set(l[0],l[1],l[2]).applyQuaternion(this.q);const wy=this.surf(W,this.p.x+v.x,this.p.z+v.z),d=wy-(this.p.y+v.y)-plane;if(i===0)front=wy;if(i>2)back+=wy*.5;const dd=clamp((d-this.pd[i])/h,-9,14);this.pd[i]=d;
   if(d>0){nw++;const f=Math.max(0,13*Math.min(d,.9)+(dd>0?2.1:3.4)*dd*Math.min(1,d*6));fy+=f;tp-=f*l[2];tr+=f*l[0];if(dd>imp)imp=dd}}
  const inW=nw>0||this.onR?1:0,stern=this.onR||(this.pd[3]>-.07||this.pd[4]>-.07)?1:0,wf=nw/5;this.wy=back;
  // succión del casco: con poco hueco se queda pegado al agua; solo despega de verdad en rampas y olas grandes
  let gap=9;for(let i=0;i<5;i++)gap=Math.min(gap,-this.pd[i]);const suck=gap>0&&gap<.7&&this.air<.35&&!this.onR?13*(1-gap/.7):0;
  this.v.y+=(fy-G-suck)*h;this.vp+=(tp/.95)*h;this.vr+=(tr/.24)*h;
  // derrape: freno + giro suelta la popa
  const wd=inW&&c.brk>.25&&as>.25&&u>9?1:0;this.dr+=(wd-this.dr)*(1-Math.exp(-h*(wd?7:2.6)));if(this.slip>0)this.slip=Math.max(0,this.slip-h/.75);
  if(inW){const hump=Math.exp(-(((sp-6)/4.5)**2)),trim=(.015+.10*hump)*thr+(c.boost?.04:0)-.07*c.brk*clamp(u/12);
   this.vp-=trim*66*h;this.vr+=(st*(.40+.10*this.dr)*clamp(sp/9)*(pl?.45+.55*thr:1)*67-22*this.roll)*h;this.vp*=Math.exp(-h*4);this.vr*=Math.exp(-h*7)}
  else{const tg=clamp(Math.atan2(-this.v.y,Math.max(6,sp))*.6,-.5,.42)+(c.lean||0)*.75;this.vp+=(tg-this.pitch)*3.6*h;this.vr+=(st*.34-this.roll)*10*h;this.vp*=Math.exp(-h*2.6);this.vr*=Math.exp(-h*2.6)}
  // empuje del chorro, freno, resistencia y pendiente de la ola
  const top=(c.top||33.5)*(1-.12*D[0])*(1+.075*this.draft),A0=c.boost?18:12.2,k=u/top;let ax=0;
  if(stern){ax+=thr*A0*(1-.25*clamp(sp/30));ax-=c.brk*(10.5-9.3*this.dr)*clamp(u/4,-.35,1)}
  ax-=inW?A0*.75*(.22*k+.78*k*Math.abs(k))*(wf*.45+.62)+clamp((front-back)/2.4,-.5,.5)*G*.42+this.dr*.6+(pl?as*clamp(sp/22)*1.5:0):.012*u;
  if(this.down)ax-=u*1.6;this.v.x+=sy*ax*h;this.v.z+=cy*ax*h;
  // agarre lateral del canto
  const lat=this.v.x*cy-this.v.z*sy,gr=inW?1-Math.exp(-h*(pl?2.7+1.5*Math.min(1,Math.abs(this.roll)*2)-.8*as:3.9-1.0*as)*(1-.58*this.dr)*(1-.85*this.slip)*(.35+.65*wf)):0;this.v.x-=cy*lat*gr;this.v.z+=sy*lat*gr;this.lat=lat;
  if(inW)this.v.addScaledVector(fw.set(sy,0,cy),lat*lat/Math.max(6,Math.hypot(u,lat))*gr*.92);
  const yr=inW?-st*1.28*clamp(sp/5)*(1-.40*clamp(sp/36))*(pl?(.30+.78*Math.max(thr,this.dr*.9)):(.62+.38*Math.max(c.thr,this.dr*.85)))*(1+.6*this.dr):-st*.3;this.vy+=(yr-this.vy)*(1-Math.exp(-h*(inW?(pl?3.9:6)*(1-.82*this.slip):.9)));
  this.vy=clamp(this.vy,-5,5);this.yaw+=this.vy*h;this.pitch=clamp(this.pitch+this.vp*h,-1.05,.95);this.roll=clamp(this.roll+this.vr*h,-1.15,1.15);this.p.addScaledVector(this.v,h);this.ramp_(h);
  this.v.y=clamp(this.v.y,-15,8.2);this.spd=u;this.thr+=(thr-this.thr)*(1-Math.exp(-h*6));
  // aterrizaje: cuenta si el casco cae paralelo a la ola
  if(inW){if(this.air>.22){const er=this.pitch-Math.atan2(back-front,2.45),s=this.v;this.land=Math.max(this.land,clamp(this.air*1.1+imp*.07,0,2.2));this.lastAir=this.air;let q='ok';
    if(er>.38&&imp>3.5){const j=clamp((er-.38)/.45);s.x*=1-.42*j;s.z*=1-.42*j;this.vp-=1.5+2*j;q='dive'}else if(Math.abs(er)<.11&&this.air>.5)q='clean';else{const j=1-.011*imp;s.x*=j;s.z*=j}this.ev.push({k:'land',q,air:this.air,imp})}this.air=0}else this.air+=h;
  if(this.stun>0)this.stun-=h;
  this.coast(h,sy,cy);this.wet=inW;return inW}
 // rocas y playa: contacto en proa, centro y popa
 coast(h,sy,cy){let on=0;for(const l of[1.5,0,-1.35]){const rx=sy*l,rz=cy*l,X=this.p.x+rx,Z=this.p.z+rz,g=hAt(X,Z),y=this.p.y-.5;if(g<=y)continue;on=1;const[a,b]=slopeAt(X,Z),n=Math.hypot(a,b)||1,nx=-a/n,nz=-b/n,pu=Math.min((g-y)/Math.max(n,.5),h*8);this.p.x+=nx*pu;this.p.z+=nz*pu;
   const vx=this.v.x+this.vy*rz,vz=this.v.z-this.vy*rx,vn=vx*nx+vz*nz;if(vn<0){const rn=rz*nx-rx*nz,J=-1.3*vn/(1+rn*rn/INR),tx=-nz,tz=nx,vt=vx*tx+vz*tz,Jt=clamp(-vt*.6,-.3*J,.3*J);this.kick(rx,rz,nx*J+tx*Jt,nz*J+tz*Jt);
    if(vn<-1.6)this.hitBy('roca',-vn*.85,rx+(-nx)*.35,.25,rz+(-nz)*.35,nx,nz,null,14.5)}}
  if(on){const k=Math.exp(-h*3);this.v.x*=k;this.v.z*=k;const g=hAt(this.p.x,this.p.z);if(g>this.p.y+.1){this.p.y=lerp(this.p.y,g+.1,1-Math.exp(-h*26));this.v.y=Math.max(0,this.v.y)}}}
 // registra un golpe: daño, pérdida de agarre y, si es muy fuerte, caída del piloto
 hitBy(k,s,rx,ry,rz,nx,nz,o,fallAt){const a=this.hurt(s,rx,ry,rz,nx,nz);this.slip=Math.max(this.slip,clamp(s/7));this.ev.push({k:'hit',w:k,s,a,x:this.p.x+rx,y:this.p.y+ry,z:this.p.z+rz,nx,nz,o});
  if(s>fallAt&&!this.down&&!(this.safe>0))this.fall(this.v.x*.8+nx*(2+s*.12),3.2+s*.14,this.v.z*.8+nz*(2+s*.12))}
 track(){const o=this.idx;[this.idx,this.off]=nearest(this.p.x,this.p.z,this.idx,14);if(this.off>60)[this.idx,this.off]=nearest(this.p.x,this.p.z);let d=this.idx-o;if(d>course.N/2)d-=course.N;if(d<-course.N/2)d+=course.N;this.prog=(this.prog||0)+d;const i=this.idx;this.side=(this.p.x-course.x[i])*-course.tz[i]+(this.p.z-course.z[i])*course.tx[i];return d}
 // rebufo detrás de otra moto
 slipstream(L,dt){let b=0;const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw);if(this.spd>12)for(const o of L){if(o===this||o.spd<12)continue;const x=o.p.x-this.p.x,z=o.p.z-this.p.z,a=x*sy+z*cy,s=Math.abs(x*cy-z*sy);if(a>3&&a<24&&s<1.4+a*.05)b=Math.max(b,clamp((24-a)/14)*clamp((2.4+a*.05-s)))}this.draft+=(b-this.draft)*(1-Math.exp(-dt*(b>this.draft?2.2:3.5)))}
 // miradas a los rivales, gestos: lo que hace una persona encima de la moto
 human_(L,dt,race){const m=this.m;this.gl=(this.gl??2+Math.random()*4)-dt;if(this.gl<0){if(m.look){m.look=0;this.gl=2.5+Math.random()*5}else{let b=null,bd=13;for(const o of L){if(o===this)continue;const d=o.p.distanceTo(this.p);if(d<bd){bd=d;b=o}}if(b){const x=b.p.x-this.p.x,z=b.p.z-this.p.z,a=Math.atan2(x*Math.cos(this.yaw)-z*Math.sin(this.yaw),x*Math.sin(this.yaw)+z*Math.cos(this.yaw));if(Math.abs(a)>.45){m.look=clamp(a,-1.15,1.15);this.gl=.55+Math.random()*.6}else this.gl=1}else this.gl=1.5}}
  this.wp=(this.wp??14+Math.random()*25)-dt;if(this.wp<0){if(race&&this.wet&&Math.abs(this.vy)<.15&&this.spd>18)m.gesture('wipe',1.15);this.wp=18+Math.random()*26}}
 // ---------- piloto automático ----------
 drive(t,dt,playerProg,on,L,me){const a=this.ai,N=course.N,seg=course.len/N,sp=Math.max(this.spd,4),ag=a.agr??.4;if(on===0)return{steer:0,thr:0,brk:.2};
  a.t-=dt;if(a.t<=0){a.t=2.5+Math.random()*4;a.lane=(Math.random()*2-1)*6.5}
  // en las rampas o entra centrado o las rodea
  let lane=a.lane;for(const r of ramps){const d=(r.i-this.idx+N)%N;if(d<42||d>N-3)lane=Math.abs(lane)<3.6?lane*.35:Math.sign(lane)*Math.max(6,Math.abs(lane))}
  // esquiva al de delante; los más agresivos aprietan cuando van en paralelo
  let push=0,slow=1;const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw);if(L)for(const o of L){if(o===this)continue;const x=o.p.x-this.p.x,z=o.p.z-this.p.z,f=x*sy+z*cy,s=x*cy-z*sy,cl=this.spd-o.spd;
   if(f>1&&f<7+sp*.55&&Math.abs(s)<2.9&&cl>-1.5){push+=(s>0?1:-1)*(3.1-Math.abs(s))*(1.2-f/(9+sp*.6));if(f<4.5&&Math.abs(s)<1.3&&cl>1.5)slow=.35}
   else if(Math.abs(f)<=2.6&&Math.abs(s)<2.6)push+=(s>0?1:-1)*(2.6-Math.abs(s))*(o===me&&ag>.6&&Math.sin(t*.7+ag*9)>.35?-1.1:.9)}
  a.av=lerp(a.av||0,clamp(push*1.7,-5,5),1-Math.exp(-dt*5));a.l=lerp(a.l||0,lane,1-Math.exp(-dt*.9));const ln=clamp(a.l+a.av,-9.4,9.4);
  const k=(this.idx+Math.round((8+sp*.72)/seg))%N,tx=course.x[k]-course.tz[k]*ln,tz=course.z[k]+course.tx[k]*ln,d=wrap(Math.atan2(tx-this.p.x,tz-this.p.z)-this.yaw);
  const k2=(this.idx+Math.round((20+sp*1.5)/seg))%N,cv=Math.abs(wrap(Math.atan2(course.tx[k2],course.tz[k2])-Math.atan2(course.tx[this.idx],course.tz[this.idx])));
  const gap=playerProg==null?0:(this.prog-playerProg)*seg;
  // turbo en rectas
  a.bt=(a.bt??6+Math.random()*6)-dt;if(a.bt<0){if(cv<.45&&!this.down&&gap<70)a.b=1.1+Math.random()*.8;a.bt=9+Math.random()*9-ag*3}a.b=Math.max(0,(a.b||0)-dt);const bo=a.b>0&&on?1:0;
  // pulso y errores: nadie traza perfecto
  a.n=(a.n||Math.random()*50)+dt;a.er=(a.er??12+Math.random()*16)-dt;if(a.er<-1.1)a.er=13+Math.random()*20;const ns=(Math.sin(a.n*2.3)+Math.sin(a.n*3.7+1)+Math.sin(a.n*.9))*.035+(a.er<0?Math.sin(a.er*2.9)*.5:0);
  const hard=Math.abs(d)>.5&&sp>20;return{steer:clamp(-d*2.4-this.vy*-.10+ns,-1,1),thr:(cv>1.0&&sp>22?.5:1)*slow,brk:hard?.45:0,boost:bo,lean:this.air>.1?clamp((Math.atan2(-this.v.y,sp)*.8-this.pitch)*2.2,-1,1):0,top:a.skill*(bo?1.16:1)*(gap>30?1-.10*clamp((gap-30)/90):1+.09*clamp((-gap-25)/90))}}
 apply(dt,c){const m=this.m;m.g.position.copy(this.p);m.g.position.y-=.09;e.set(this.pitch,this.yaw,this.roll);m.g.quaternion.setFromEuler(e);
  if(this.tr){const t=this.tr;t.t+=dt/t.d;const k=clamp(t.t),s=k*k*(3-2*k)*Math.PI*2;m.body.rotation.set(t.k==='flip'?-s:0,t.k==='spin'?-s*t.s:0,t.k==='roll'?s*t.s:0);const y=.7;m.body.position.set(0,0,0);v.set(0,y,0).applyEuler(m.body.rotation);m.body.position.set(-v.x,y-v.y,-v.z);if(t.t>=1){t.done=1;m.body.rotation.set(0,0,0);m.body.position.set(0,0,0)}}
  // piloto en el agua: transformación propia, y al final vuelve a su asiento
  const d=this.down;this.fallK+=((d&&d.t<1.6?1:0)-this.fallK)*(1-Math.exp(-dt*9));m.fall=this.fallK;if(d){const bk=sstep(1.5,2.1,d.t);qA.setFromAxisAngle(d.a,d.g).multiply(d.q);qB.copy(m.g.quaternion).invert();v.copy(d.p).sub(m.g.position).applyQuaternion(qB);qC.copy(qB).multiply(qA).slerp(qA.identity(),bk);v.lerp(SEAT,bk);v.y+=Math.sin(bk*Math.PI)*.5;m.rg.quaternion.copy(qC);m.rg.position.copy(SEAT).applyQuaternion(qC).negate().add(v)}else if(m.rg.position.lengthSq()>0){m.rg.position.set(0,0,0);m.rg.quaternion.identity()}
  if(dt>0){const ay=(this.v.y-(this.pv||0))/dt;m.ay+=(clamp(ay,-40,60)-m.ay)*(1-Math.exp(-dt*30));this.pv=this.v.y}m.cp=this.pitch;m.cr=this.roll;m.spd=this.spd;const a=this.air>.12?1:0,hd=clamp(this.lat*.02,-.25,.25);m.pose(c.steer,c.steer*clamp(this.spd/12)*1.05+this.roll*.35-hd,a*.9+(this.tr&&!this.tr.done?-.5:0)+clamp(-this.vp*.12,-.2,.35)*(1-a)+Math.min(.18,this.spd*.006),(c.boost?.9:clamp(c.thr*.35-c.brk*.7,-1,1))-(c.lean||0)*-.4*a,dt)}
 trick(st){if(this.down||this.air<.12||(this.tr&&!this.tr.done))return false;this.tr={k:Math.abs(st)>.35?'roll':(this.tc=((this.tc||0)+1))%2?'flip':'spin',s:st<0?-1:1,t:0,d:.82};return true}
}
// ---------- choques ----------
// puntos más cercanos entre dos segmentos en planta: A±a·ha, B±b·hb
const R={d:0,nx:0,nz:0,s:0,t:0};
function seg2(ax,az,ux,uz,ha,bx,bz,wx,wz,hb){const rx=ax-bx,rz=az-bz,b=ux*wx+uz*wz,c=ux*rx+uz*rz,f=wx*rx+wz*rz,den=1-b*b;let s=den>1e-4?clamp((b*f-c)/den,-ha,ha):0,t=clamp(b*s+f,-hb,hb);s=clamp(b*t-c,-ha,ha);
 const dx=bx+wx*t-ax-ux*s,dz=bz+wz*t-az-uz*s;let d=Math.hypot(dx,dz);if(d<1e-4){R.nx=uz;R.nz=-ux;d=1e-4}else{R.nx=dx/d;R.nz=dz/d}R.d=d;R.s=s;R.t=t;return d}
export function collide(L){for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j],X=b.p.x-a.p.x,Z=b.p.z-a.p.z;if(X*X+Z*Z>13)continue;const as=Math.sin(a.yaw),ac=Math.cos(a.yaw),bs=Math.sin(b.yaw),bc=Math.cos(b.yaw);if(seg2(a.p.x,a.p.z,as,ac,HL,b.p.x,b.p.z,bs,bc,HL)>2*HR)continue;
  const dy=b.p.y-a.p.y,{nx,nz}=R;if(Math.abs(dy)>1.2)continue;const cx=a.p.x+as*R.s+nx*HR,cz=a.p.z+ac*R.s+nz*HR,cy=(a.p.y+b.p.y)/2+.28;
  if(Math.abs(dy)>.66){ // una cae encima de la otra: rebota y hunde a la de abajo
   const u=dy>0?b:a,l=dy>0?a:b,rv=l.v.y-u.v.y;if(rv>.5){u.v.y=l.v.y+2.6+rv*.28;l.v.y-=1.3+rv*.12;l.vp+=(Math.random()-.5)*2;u.vr+=(Math.random()-.5)*2.4;const s=2+rv*.95,g=dy>0?1:-1;u.hitBy('moto',s*.8,cx-u.p.x,-.05,cz-u.p.z,nx*g*.3,nz*g*.3,l,99);l.hitBy('moto',s*1.1,cx-l.p.x,.62,cz-l.p.z,-nx*g,-nz*g,u,9.5)}continue}
  const o=(2*HR-R.d)*.5;a.p.x-=nx*o;a.p.z-=nz*o;b.p.x+=nx*o;b.p.z+=nz*o;
  const ax=cx-a.p.x,az=cz-a.p.z,bx=cx-b.p.x,bz=cz-b.p.z,vx=b.v.x+b.vy*bz-a.v.x-a.vy*az,vz=b.v.z-b.vy*bx-a.v.z+a.vy*ax,vn=vx*nx+vz*nz,tx=-nz,tz=nx,vt=vx*tx+vz*tz;if(Math.abs(vt)>3){a.scr=b.scr=.12}
  if(vn<0){const an=az*nx-ax*nz,bn=bz*nx-bx*nz,at=az*tx-ax*tz,bt=bz*tx-bx*tz,J=-1.42*vn/(2+(an*an+bn*bn)/INR),Jt=clamp(-vt/(2+(at*at+bt*bt)/INR),-.22*J,.22*J),jx=nx*J+tx*Jt,jz=nz*J+tz*Jt;a.kick(ax,az,-jx,-jz);b.kick(bx,bz,jx,jz);const s=-vn;
   if(s>1.4){const pop=Math.min(1.5,s*.10);a.v.y+=pop;b.v.y+=pop;a.hitBy('moto',s,ax,cy-a.p.y,az,-nx,-nz,b,12);b.hitBy('moto',s,bx,cy-b.p.y,bz,nx,nz,a,12)}else a.slip=b.slip=Math.max(a.slip,b.slip,.25)}}}
// moto contra obstáculo: capsula (x,z,ux,uz,h,r); im = inverso de la masa del obstáculo
function bump(c,o,im,el,k,kind){const sy=Math.sin(c.yaw),cy=Math.cos(c.yaw),X=o.x-c.p.x,Z=o.z-c.p.z,m=HL+HR+o.h+o.r;if(X*X+Z*Z>m*m)return 0;if(seg2(c.p.x,c.p.z,sy,cy,HL,o.x,o.z,o.ux,o.uz,o.h)>HR+o.r)return 0;const{nx,nz}=R,rx=sy*R.s+nx*HR,rz=cy*R.s+nz*HR,p=HR+o.r-R.d;c.p.x-=nx*p/(1+im);c.p.z-=nz*p/(1+im);if(im){o.x+=nx*p*im/(1+im);o.z+=nz*p*im/(1+im)}
 const vx=(o.vx||0)-c.v.x-c.vy*rz,vz=(o.vz||0)-c.v.z+c.vy*rx,vn=vx*nx+vz*nz;if(vn>=0)return 0;const rn=rz*nx-rx*nz,J=-(1+el)*vn/(1+im+rn*rn/INR),tx=-nz,tz=nx,vt=vx*tx+vz*tz,Jt=clamp(-vt*.4,-.2*J,.2*J);c.kick(rx,rz,-nx*J-tx*Jt,-nz*J-tz*Jt);if(im){o.vx+=(nx*J+tx*Jt)*im;o.vz+=(nz*J+tz*Jt)*im}
 const s=-vn*k;if(s>1)c.hitBy(kind,s,rx,.3,rz,-nx,-nz,null,14);return s}
const tmp={x:0,z:0,ux:0,uz:1,h:0,r:0};
export function obstacles(L,h){for(const b of buoys){const k=Math.exp(-h*1.3);b.vx=(b.vx+(b.x0-b.x)*2.2*h)*k;b.vz=(b.vz+(b.z0-b.z)*2.2*h)*k;b.x+=b.vx*h;b.z+=b.vz*h}
 for(const c of L){for(const b of buoys){const X=b.x-c.p.x,Z=b.z-c.p.z;if(X*X+Z*Z>12||c.p.y>2.2)continue;b.ux=0;b.uz=1;b.h=0;b.r=.78;bump(c,b,3.2,.35,.42,'boya')}
  for(const o of fixed)bump(c,o,0,o.e??.3,o.k??1,o.n);
  for(const r of ramps){const dx=c.p.x-r.x,dz=c.p.z-r.z;if(dx*dx+dz*dz>60)continue;const a=dx*r.tx+dz*r.tz,b=dx*-r.tz+dz*r.tx,y=r.y+rampY(clamp((a+r.L/2)/r.L));
   if(a>-.6&&c.p.y<y-.55&&Math.abs(b)>r.W-.4){const s=Math.sign(b);tmp.x=r.x+r.tx*2.3-r.tz*s*(r.W-.05);tmp.z=r.z+r.tz*2.3+r.tx*s*(r.W-.05);tmp.ux=r.tx;tmp.uz=r.tz;tmp.h=2.2;tmp.r=.42;bump(c,tmp,0,.3,.7,'rampa')}
   if(a>r.L/2-1&&c.p.y<r.y+r.H-.95){tmp.x=r.x+r.tx*(r.L/2-.3);tmp.z=r.z+r.tz*(r.L/2-.3);tmp.ux=-r.tz;tmp.uz=r.tx;tmp.h=r.W;tmp.r=.3;bump(c,tmp,0,.25,.9,'rampa')}}}}

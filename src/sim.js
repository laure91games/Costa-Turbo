// Física de la moto: casco, turbina, canteo, derrape, vuelo, estelas ajenas, choques con daños, caídas e IA
import * as THREE from 'three';
import {course,nearest,hAt,slopeAt,seVe,clamp,lerp,sstep,setCourse} from './world.js';
const G=11.2,PT=[[0,-.10,1.25],[.46,-.05,.35],[-.46,-.05,.35],[.42,-.13,-1.2],[-.42,-.13,-1.2]];
const HL=1.12,HR=.60,INR=1.15;                      // cápsula del casco (media longitud, radio) e inercia de guiñada por unidad de masa
export const TOP=34.5; // velocidad punta del jugador, en m/s: 124 km/h
const IDLE={steer:0,thr:0,brk:0,top:TOP};
// rampas y barreras de flotadores del recorrido; cfg: vueltas y nivel de los rivales
export const ramps=[],vallas=[],cfg={laps:2,nivel:.35,atajos:true};
const ponPista=()=>{ramps.splice(0,99,...course.rampas.map(q=>({L:9,W:q.W||3.1,H:2.15,y:0,i:q.i,l:q.l,at:q.at,x:q.x,z:q.z,tx:q.tx,tz:q.tz})));
 vallas.splice(0,99,...course.vallas.map(({i,l,v:[x,z,X,Z]})=>{const h=Math.hypot(X-x,Z-z)/2;return{n:'valla',i,l,x:(x+X)/2,z:(z+Z)/2,ux:(X-x)/h/2,uz:(Z-z)/h/2,h:h-.35,r:.42,e:.3,k:.45,bajo:1}}))};ponPista();
const rampY=t=>.12+2.15*t*t*(1.6-.6*t),rampS=t=>2.15*(3.2*t-1.8*t*t)/9;
const KEEL=[[1.4,-.05],[.8,.26],[0,.34],[-1.35,.31]]; // puntos de apoyo de la quilla: distancia al centro y calado
// boyas de las puertas: flotan, se apartan al golpearlas y vuelven a su sitio
export const buoys=[];
export function setGates(L){buoys.length=0;L.forEach((g,i)=>{for(const s of[1,-1]){const x=g.x-g.tz*g.w*s,z=g.z+g.tx*g.w*s;buoys.push({i,s,x0:x,z0:z,x,z,vx:0,vz:0})}})}
setGates(course.gates);
// cambia de recorrido: trazado, rampas y boyas
export function setRuta(k){setCourse(k);ponPista();setGates(course.gates)}
// obstáculos fijos: patas del arco y veleros fondeados (los añade el juego)
export const fixed=[];
// paneles de flechas de las curvas: ceden al golpearlos, como las boyas
export const paneles=[];
// motos en el agua: la estela de cada una mueve a las demás
export const flota=[];
const v=new THREE.Vector3(),fw=new THREE.Vector3(),e=new THREE.Euler(0,0,0,'YXZ'),qA=new THREE.Quaternion(),qB=new THREE.Quaternion(),qC=new THREE.Quaternion(),SEAT=new THREE.Vector3(0,1.12,-.12);
const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
export class Craft{
 constructor(model,ai){this.m=model;this.ai=ai;this.pl=ai?0:1;this.p=new THREE.Vector3();this.v=new THREE.Vector3();this.q=new THREE.Quaternion();this.pd=PT.map(()=>0);this.ev=[];this.dm=[0,0,0,0];this.repair();this.reset(0,0,0)}
 reset(x,z,yaw){this.p.set(x,0,z);this.v.set(0,0,0);this.yaw=yaw;this.pitch=this.roll=this.vy=this.vp=this.vr=0;this.air=0;this.wet=1;this.spd=0;this.lat=0;this.thr=0;this.tr=null;this.stun=0;this.wy=0;this.land=0;this.pd.fill(0);this.stuck=0;this.eg=0;this.dr=this.slip=this.draft=this.scr=this.slT=this.qv=0;this.hu=[];this.es=null;this.rm=null;this.down=null;this.safe=0;this.fallK=0;this.ev.length=0;[this.idx]=nearest(x,z);this.sx=x;this.sz=z}
 repair(){this.dm.fill(0);this.kill=0;this.mf=0;this.m?.repair?.()}
 get dmg(){const d=this.dm;return clamp(Math.max(...d)*.6+(d[0]+d[1]+d[2]+d[3])*.2)}
 // superficie que nota el casco: las olas y, encima, los dos caballones que deja al pasar cada moto
 surf(W,x,z){let h=W.hull(x,z,Math.max(0,this.spd));if(this.es)for(const q of this.es){const s=Math.abs((x-q.x)*q.c-(z-q.z)*q.s),a=(s-q.d)/.62,b=s/.85;h+=q.a*(Math.exp(-a*a)-q.f*Math.exp(-b*b))}return h}
 huella(t){const H=this.hu,n=H[H.length-1];if(this.wet&&!this.onR&&this.spd>6){if(!n||(n.x-this.p.x)**2+(n.z-this.p.z)**2>9){H.push({x:this.p.x,z:this.p.z,t,v:this.spd,s:Math.sin(this.yaw),c:Math.cos(this.yaw)});if(H.length>44)H.shift()}}
  let E=null;for(const o of flota){const L=o.hu;if(!L.length)continue;let b=196,m=null;for(const q of L){const e=t-q.t;if(e<(o===this?1.8:.12)||e>5)continue;const x=this.p.x-q.x,z=this.p.z-q.z,d=x*x+z*z;if(d<b){b=d;m=q}}if(m){const e=t-m.t,a=.27*clamp(m.v/24)*Math.exp(-e/2.4);if(a>.02)(E||=[]).push({x:m.x,z:m.z,s:m.s,c:m.c,d:.55+4.6*e,a,f:.8*Math.exp(-e*1.6)})}}this.es=E}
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
 step(W,h,c){ // c: steer(-1..1 dcha +), thr, brk, top, lean(-1 morro arriba .. 1 abajo)
  if(this.safe>0)this.safe-=h;if(this.kill>0&&(this.kill-=h)<=0)for(let i=0;i<4;i++)this.dm[i]=Math.min(this.dm[i],.72);
  if(this.down){this.swim(W,h);c=IDLE}this.huella(W.t);
  e.set(this.pitch,this.yaw,this.roll);this.q.setFromEuler(e);const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw),D=this.dm;
  const u=this.v.x*sy+this.v.z*cy,sp=Math.max(0,u);
  // motor: pierde fuerza con la popa dañada y, si está muy tocado, da tirones
  let eng=this.kill>0?0:1-.24*D[1];if(D[1]>.55){this.mf-=h;if(this.mf<-.14)this.mf=.25+Math.random()*1.3*(1.4-D[1]);if(this.mf<0)eng*=.2}
  if(this.rT>0)this.rT-=h;this.onR=this.rT>0;
  // turbina: tarda un instante en llenarse de agua y otro en vaciarse; de ella salen el empuje y casi todo el giro
  const tc=c.thr*eng*(this.stun>0?.4:1);this.eg+=(tc-this.eg)*(1-Math.exp(-h*(tc>this.eg?4.4:5.2)));
  const thr=this.down?0:this.eg,st=clamp(c.steer+(D[3]-D[2])*.15*clamp(sp/10),-1,1),as=Math.abs(st);
  // flotación en cinco puntos: muelle, amortiguación y planeo
  let fy=0,tp=0,tr=0,nw=0,front=0,back=0,imp=0,lad=0,pro=0;const plane=.06*sstep(6,16,sp);
  for(let i=0;i<5;i++){const l=PT[i];v.set(l[0],l[1],l[2]).applyQuaternion(this.q);const wy=this.surf(W,this.p.x+v.x,this.p.z+v.z),d=wy-(this.p.y+v.y)-plane;if(i===0)front=wy;else lad+=wy*(i&1?1:-1);if(i>2)back+=wy*.5;const dd=clamp((d-this.pd[i])/h,-9,14);this.pd[i]=d;
   if(d>0){nw++;const f=Math.max(0,13*Math.min(d,.9)+(dd>0?2.1:3.4)*dd*Math.min(1,d*6));fy+=f;tp-=f*l[2];tr+=f*l[0];if(dd>imp)imp=dd;if(i<3&&dd>pro)pro=dd}}
  const inW=nw>0||this.onR?1:0,stern=this.onR||(this.pd[3]>-.07||this.pd[4]>-.07)?1:0,wf=nw/5;this.wy=back;
  // succión del casco: con poco hueco sigue pegado al agua; en las crestas, lanzado, despega
  let gap=9;for(let i=0;i<5;i++)gap=Math.min(gap,-this.pd[i]);const suck=gap>0&&gap<.55&&this.air<.25&&!this.onR?13*(1-gap/.55):0;
  this.v.y+=(fy-G-suck)*h;this.vp+=(tp/.95)*h;this.vr+=(tr/.24)*h;
  // pantocazo: la proa se clava en la ola, levanta agua y frena
  if(this.slT>0)this.slT-=h;if(inW&&!this.onR&&pro>3.4&&sp>9&&this.slT<=0&&this.air<.22){const k=clamp((pro-3.4)/7);this.slT=.30;this.v.x-=sy*u*.030*k;this.v.z-=cy*u*.030*k;this.ev.push({k:'pega',s:.25+.75*k})}
  // derrape: freno + giro suelta la popa
  const wd=inW&&c.brk>.25&&as>.25&&u>8?1:0;this.dr+=(wd-this.dr)*(1-Math.exp(-h*(wd?7:4.2)));if(this.slip>0)this.slip=Math.max(0,this.slip-h/.6);
  if(inW){const hump=Math.exp(-(((sp-6)/4.5)**2)),trim=(.018+.12*hump)*thr-.075*c.brk*clamp(u/12);
   this.vp-=trim*66*h;this.vr+=(st*(.40-.05*this.dr)*clamp(sp/9)*(.55+.45*thr)*67-22*this.roll)*h;this.vp*=Math.exp(-h*4);this.vr*=Math.exp(-h*7)}
  else{const tg=clamp(Math.atan2(-this.v.y,Math.max(6,sp))*.6,-.5,.42)+(c.lean||0)*.75;this.vp+=(tg-this.pitch)*3.6*h;this.vr+=(st*.34-this.roll)*10*h;this.vp*=Math.exp(-h*2.6);this.vr*=Math.exp(-h*2.6)}
  // empuje del chorro, freno, resistencia y pendiente de la ola
  const top=(c.top||TOP)*(1-.12*D[0])*(1+.075*this.draft),A0=12.6,k=u/top;let ax=0;
  if(stern){ax+=thr*A0*(1-.25*clamp(sp/30));ax-=c.brk*(9.6-9.2*this.dr)*clamp(u/4,-.35,1)}
  ax-=inW?A0*.75*(.22*k+.78*k*Math.abs(k))*(wf*.45+.62)+clamp((front-back)/2.4,-.5,.5)*G*.46+this.dr*.6+as*as*4.4*clamp(sp/20)*(1-.7*this.dr):.012*u;
  if(this.down)ax-=u*1.6;this.v.x+=sy*ax*h;this.v.z+=cy*ax*h;
  // canto: el casco muerde el agua de lado hasta un límite; pasado ese límite, desliza
  const lat=this.v.x*cy-this.v.z*sy;this.lat=lat;if(inW){const su=(1-.85*this.slip)*(.55+.45*wf),A=(25+9*Math.min(1,Math.abs(this.roll)*2))*(1-.52*this.dr)*su,C=9.5*(1-.55*this.dr)*su,dl=clamp(A*Math.tanh(C*Math.abs(lat)/Math.max(A,.1))*h,0,Math.abs(lat))*Math.sign(lat),q=dl*lat/Math.max(6,Math.hypot(u,lat))*.55,g=-G*.30*clamp(lad/1.76,-.5,.5)*h;
   this.v.x+=-cy*dl+sy*q+cy*g;this.v.z+=sy*dl+cy*q-sy*g}
  // giro: manda la tobera, así que sin gas apenas gira; a más velocidad, curva más abierta. Las olas de lado empujan la proa
  const wy_=Math.min(1.62,21.5/Math.max(1,sp))*clamp(sp/4.5)*(.40+.60*Math.max(thr,this.dr*.9))*(1+.38*this.dr),yr=inW?-st*wy_*(1-.92*this.dr*sstep(.7,1.35,Math.abs(lat)/Math.max(4,u)))-clamp(lad/1.76,-.4,.4)*.16*clamp(sp/15):-st*.32;this.vy+=(yr-this.vy)*(1-Math.exp(-h*(inW?(as>.05?8.5:9)*(1-.82*this.slip):.9)));
  this.vy=clamp(this.vy,-5,5);this.yaw+=this.vy*h;this.pitch=clamp(this.pitch+this.vp*h,-1.05,.95);this.roll=clamp(this.roll+this.vr*h,-1.15,1.15);this.p.addScaledVector(this.v,h);this.ramp_(h);
  this.v.y=clamp(this.v.y,-15,8.2);this.spd=u;this.thr+=(thr-this.thr)*(1-Math.exp(-h*6));
  // aterrizaje: cuenta si el casco cae paralelo a la ola
  if(inW){if(this.air>.22){const er=this.pitch-Math.atan2(back-front,2.45),s=this.v;this.land=Math.max(this.land,clamp(this.air*1.1+imp*.07,0,2.2));this.lastAir=this.air;let q='ok';
    if(er>.38&&imp>3.5&&this.air>.45){const j=clamp((er-.38)/.45);s.x*=1-.42*j;s.z*=1-.42*j;this.vp-=1.5+2*j;q='dive'}else if(Math.abs(er)<.11&&this.air>.5)q='clean';else{const j=1-.009*imp;s.x*=j;s.z*=j}this.ev.push({k:'land',q,air:this.air,imp})}this.air=0}else this.air+=h;
  if(this.stun>0)this.stun-=h;
  this.coast(h,sy,cy);this.wet=inW;return inW}
 // rocas y playa: contacto en proa, centro y popa. Solo choca con lo que asoma; un bajo que no se ve se pasa por encima, y en la arena la moto se vara sin golpe
 coast(h,sy,cy){let on=0;for(const l of[1.5,0,-1.35]){const rx=sy*l,rz=cy*l,X=this.p.x+rx,Z=this.p.z+rz,g=hAt(X,Z),y=Math.max(this.p.y-.38,this.wy-.50);if(g<=y||!seVe(X,Z))continue;const[a,b]=slopeAt(X,Z),n=Math.hypot(a,b)||1,are=n<.30&&g<this.wy+.5;on=Math.max(on,are?1:2);const nx=-a/n,nz=-b/n,pu=Math.min((g-y)/Math.max(n,.5),h*(are?2:8));this.p.x+=nx*pu;this.p.z+=nz*pu;
   const vx=this.v.x+this.vy*rz,vz=this.v.z-this.vy*rx,vn=vx*nx+vz*nz;if(vn<0){const rn=rz*nx-rx*nz,J=-(are?h*7:1.3)*vn/(1+rn*rn/INR),tx=-nz,tz=nx,vt=vx*tx+vz*tz,Jt=clamp(-vt*.6,-.3*J,.3*J);this.kick(rx,rz,nx*J+tx*Jt,nz*J+tz*Jt);
    if(!are&&vn<-1.6)this.hitBy('roca',-vn*.85,rx+(-nx)*.35,.25,rz+(-nz)*.35,nx,nz,null,14.5)}}
  if(on){const k=Math.exp(-h*(on>1?3:1.6));this.v.x*=k;this.v.z*=k;const g=hAt(this.p.x,this.p.z);if(g>this.p.y+.1){this.p.y=lerp(this.p.y,g+.1,1-Math.exp(-h*26));this.v.y=Math.max(0,this.v.y)}}}
 // registra un golpe: daño, pérdida de agarre y, si es muy fuerte, caída del piloto
 hitBy(k,s,rx,ry,rz,nx,nz,o,fallAt){const a=this.hurt(s,rx,ry,rz,nx,nz);this.slip=Math.max(this.slip,clamp(s/7));this.ev.push({k:'hit',w:k,s,a,x:this.p.x+rx,y:this.p.y+ry,z:this.p.z+rz,nx,nz,o});
  if(s>fallAt&&!this.down&&!(this.safe>0))this.fall(this.v.x*.8+nx*(2+s*.12),3.2+s*.14,this.v.z*.8+nz*(2+s*.12))}
 track(){const N=course.N,o=this.idx;[this.idx,this.off]=nearest(this.p.x,this.p.z,this.idx,14);let R=null;
  if(cfg.atajos)for(const q of course.atajos){const f=((o-q.a+24)%N+N)%N;if(f>q.L+48)continue;let b=1e9,j=0;for(let k=0;k<q.x.length;k++){const d=(q.x[k]-this.p.x)**2+(q.z[k]-this.p.z)**2;if(d<b){b=d;j=k}}b=Math.sqrt(b);if(b<this.off&&b<22&&j>0&&j<q.x.length-1&&(this.off>13||this.rm===q)){R=q;this.idx=(q.a+Math.round(j/(q.x.length-1)*q.L))%N;this.off=b;this.side=(this.p.x-q.x[j])*-q.tz[j]+(this.p.z-q.z[j])*q.tx[j]}}
  this.rm=R;if(!R&&this.off>(cfg.libre?60:140))[this.idx,this.off]=nearest(this.p.x,this.p.z);let d=this.idx-o;if(d>N/2)d-=N;if(d<-N/2)d+=N;this.prog=(this.prog||0)+d;const i=this.idx;if(!R)this.side=(this.p.x-course.x[i])*-course.tz[i]+(this.p.z-course.z[i])*course.tx[i];return d}
 // rebufo detrás de otra moto
 slipstream(L,dt){let b=0;const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw);if(this.spd>12)for(const o of L){if(o===this||o.spd<12)continue;const x=o.p.x-this.p.x,z=o.p.z-this.p.z,a=x*sy+z*cy,s=Math.abs(x*cy-z*sy);if(a>3&&a<24&&s<1.4+a*.05)b=Math.max(b,clamp((24-a)/14)*clamp((2.4+a*.05-s)))}this.draft+=(b-this.draft)*(1-Math.exp(-dt*(b>this.draft?2.2:3.5)))}
 // miradas a los rivales, gestos: lo que hace una persona encima de la moto
 human_(L,dt,race){const m=this.m;this.gl=(this.gl??2+Math.random()*4)-dt;if(this.gl<0){if(m.look){m.look=0;this.gl=2.5+Math.random()*5}else{let b=null,bd=13;for(const o of L){if(o===this)continue;const d=o.p.distanceTo(this.p);if(d<bd){bd=d;b=o}}if(b){const x=b.p.x-this.p.x,z=b.p.z-this.p.z,a=Math.atan2(x*Math.cos(this.yaw)-z*Math.sin(this.yaw),x*Math.sin(this.yaw)+z*Math.cos(this.yaw));if(Math.abs(a)>.45){m.look=clamp(a,-1.15,1.15);this.gl=.55+Math.random()*.6}else this.gl=1}else this.gl=1.5}}
  this.wp=(this.wp??14+Math.random()*25)-dt;if(this.wp<0){if(race&&this.wet&&Math.abs(this.vy)<.15&&this.spd>18)m.gesture('wipe',1.15);this.wp=18+Math.random()*26}}
 // ---------- piloto automático ----------
 // agr agresividad · skill velocidad punta · cv valentía en curva · tg metros por delante (o por detrás) del jugador donde intenta estar
 drive(t,dt,playerProg,on,L,me){const a=this.ai,N=course.N,seg=course.len/N,sp=Math.max(this.spd,4),ag=a.agr??.4;if(on===0)return{steer:0,thr:0,brk:.2};
  if(!course.li)trazada();const i=this.idx,M=m=>Math.round(m/seg),ad=j=>((j-i)%N+N)%N,gap=playerProg==null?0:(this.prog-playerProg)*seg,fin=clamp(this.prog/(cfg.laps*N));a.d||={};
  // atajo: cada uno decide al acercarse si se la juega
  let Q=null;if(cfg.atajos&&playerProg!=null)course.atajos.forEach((q,j)=>{const d=ad(q.a),en=d>N-q.L-1;if(!en&&d<M(70))a.d['q'+j]??=Math.random()<(a.at??.12+.5*ag)?1:0;else if(!en)delete a.d['q'+j];if(a.d['q'+j]&&(en||d<M(60)))Q=q});
  const kL=(i+M(8+sp*.72))%N,kC=(i+M(20+sp*1.5))%N,cv=Math.abs(wrap(Math.atan2(course.tx[kC],course.tz[kC])-Math.atan2(course.tx[i],course.tz[i])));
  a.t-=dt;if(a.t<=0){a.t=2.5+Math.random()*4;a.lane=(Math.random()*2-1)*2.2}
  let lane=course.li[kL]+a.lane,fijo=0;const sal=clamp((this.prog*seg+60)/110);if(sal<1)lane=lerp(a.sl??0,lane,sal*sal); // salida: cada uno por su calle hasta que se estira el grupo
 const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw);
  // adelantar y tapar: se pega al rebufo del de delante, sale hacia el hueco y, si le atacan, cierra la puerta
  if(L){let f=null,fd=30,b=null,bd=15;for(const o of L){if(o===this||o.down)continue;const x=o.p.x-this.p.x,z=o.p.z-this.p.z,A=x*sy+z*cy,s=x*cy-z*sy;if(A>1.5&&A<fd&&Math.abs(s)<8){fd=A;f=o}if(A<-2&&-A<bd&&Math.abs(s)<7&&o.spd>this.spd-.5){bd=-A;b=o}}
   if(f&&this.spd>f.spd-1.5){if(fd>10&&cv<.5)lane=lerp(lane,f.side||0,.8);else if(fd<=10){if(a.vf!==f||(a.vt-=dt)<0){a.vf=f;a.vt=1.3;const o=f.side||0,lo=course.lo[kL],hi=course.hi[kL];a.vs=hi-o<3.4?-1:o-lo<3.4?1:Math.sign(course.li[kC]-o)||1}lane=(f.side||0)+a.vs*3.7}}else a.vf=null;
   a.tp=(a.tp??2)-dt;if(b&&!f&&ag>.35&&a.tp<0&&cv<.7){a.tp=5+Math.random()*4-ag*2;a.td=1.1;a.tl=clamp((b.side||0)-(this.side||0),-3.2,3.2)+(this.side||0)}if(a.td>0){a.td-=dt;lane=a.tl}}
  // rampas: la toma o la rodea
  for(let j=0;j<ramps.length;j++){const r=ramps[j],d=ad(r.i),k='r'+j;if(r.at)continue;if(d<M(75)||d>N-M(7)){a.d[k]??=Math.random()<.3+.6*ag||Math.abs(r.l)<2?1:0;if(a.d[k]){lane=r.l;fijo=1}else if(Math.abs(lane-r.l)<r.W+3.2){const s=Math.sign(course.li[r.i]-r.l)||1;lane=r.l+s*(r.W+3.5)}}else delete a.d[k]}
  if(!fijo)lane=clamp(lane,course.lo[kL]+.6,course.hi[kL]-.6);
  // esquiva al de al lado; los más agresivos aprietan cuando van en paralelo
  let push=0,slow=1;if(L)for(const o of L){if(o===this)continue;const x=o.p.x-this.p.x,z=o.p.z-this.p.z,f=x*sy+z*cy,s=x*cy-z*sy,cl=this.spd-o.spd;
   if(f>1&&f<5+sp*.4&&Math.abs(s)<2.8&&cl>-1){push+=(s>0?1:-1)*(3.1-Math.abs(s))*(1.2-f/(7+sp*.45));if(Math.abs(s)<1.7+cl*.05){const m=sp-o.spd-(f-(o===me&&ag>.7?3.4:4.4))*1.15;if(m>0)slow=Math.min(slow,m>1.6?0:.25)}}
   else if(Math.abs(f)<=3&&Math.abs(s)<3.2)push+=(s>0?1:-1)*(3.2-Math.abs(s))*(o===me&&ag>.6&&Math.sin(t*.7+ag*9)>.35?-.7:1.1)}
  a.av=lerp(a.av||0,clamp(push*1.6,-4,4)*(fijo?.4:1),1-Math.exp(-dt*5));a.l=lerp(a.l??lane,lane,1-Math.exp(-dt*(fijo?2.6:1.7)));const ln=a.l+a.av;
  let X,Z,vt;const cq=Q?.v?cercano(Q,this.p):null; // si el atajo se tuerce mucho, manda el punto más cercano del propio atajo
  if(cq&&cq.d<34&&cq.j>0){const n=Q.x.length-1,j=Math.min(n,cq.j+Math.round((7+sp*.5)/(Q.len/n)));if(cq.j<n-3){X=Q.x[j]-Q.tz[j]*a.av*.3;Z=Q.z[j]+Q.tx[j]*a.av*.3;vt=cq.j<n*(Q.k||.26)?Q.v+2*ag:40}}
  else if(Q&&!Q.v){const n=Q.x.length-1,w=j=>{const f=j-Q.a;return((f+N/2)%N+N)%N-N/2},u=clamp((w((i+M(5+sp*.45))%N)-w(Q.a))/Q.L*n,-1,n),m=ad(Q.b)<M(26)&&ad(Q.b)<N/2;if(u>=0&&!(m&&u>=n)){const j=Math.min(n,Math.ceil(u));X=Q.x[j]-Q.tz[j]*a.av*.3;Z=Q.z[j]+Q.tx[j]*a.av*.3;vt=ad(Q.a)>N/2||ad(Q.a)<M(12)?26+3*ag:40}}
  if(X==null){X=course.x[kL]-course.tz[kL]*ln;Z=course.z[kL]+course.tx[kL]*ln;vt=course.vm[(i+M(sp*.3))%N]*(a.cv??1);if(Q?.v&&ad(Q.a)<M(80))vt=Math.min(vt,Q.v+2+ad(Q.a)*seg*.14)}
  const d=wrap(Math.atan2(X-this.p.x,Z-this.p.z)-this.yaw);
  // pulso y errores: nadie traza perfecto, y menos con alguien encima
  a.n=(a.n||Math.random()*50)+dt;a.er=(a.er??12+Math.random()*16)-dt;if(a.er<-1.1)a.er=(13+Math.random()*20)*(.7+cfg.nivel);const ns=(Math.sin(a.n*2.3)+Math.sin(a.n*3.7+1)+Math.sin(a.n*.9))*.03+(a.er<0?Math.sin(a.er*2.9)*.5:0);
  // intensidad: cada rival busca su sitio alrededor del jugador; de cerca y al final, la pelea es limpia
  let k=1;if(playerProg!=null){const tg=a.tg??0,e=tg*(tg>0?1-.7*fin:1)-gap,m=Math.sign(e)*Math.max(0,Math.abs(e)-7);k=1+(m>0?.11*clamp(m/60):(.34-.20*cfg.nivel)*clamp(m/75,-1,0))*(fin>.88&&cfg.nivel>.3?.6:1)}
  const hard=Math.abs(d)>.5&&sp>20;return{steer:clamp(-d*(vt!=null&&X!=null&&Q?3:2.4)+this.vy*(Q?.22:.10)+ns*(Q?.5:1),-1,1),thr:(sp<vt?1:sp<vt+2.5?.55:.12)*slow,brk:hard?.45:sp>vt+4.5||slow===0?.5:0,lean:this.air>.1?clamp((Math.atan2(-this.v.y,sp)*.8-this.pitch)*2.2,-1,1):0,top:a.skill*k}}
 apply(dt,c){const m=this.m;m.g.position.copy(this.p);m.g.position.y-=.09;e.set(this.pitch,this.yaw,this.roll);m.g.quaternion.setFromEuler(e);
  if(this.tr){const t=this.tr;t.t+=dt/t.d;const k=clamp(t.t),s=k*k*(3-2*k)*Math.PI*2;m.body.rotation.set(t.k==='flip'?-s:0,t.k==='spin'?-s*t.s:0,t.k==='roll'?s*t.s:0);const y=.7;m.body.position.set(0,0,0);v.set(0,y,0).applyEuler(m.body.rotation);m.body.position.set(-v.x,y-v.y,-v.z);if(t.t>=1){t.done=1;m.body.rotation.set(0,0,0);m.body.position.set(0,0,0)}}
  // piloto en el agua: transformación propia, y al final vuelve a su asiento
  const d=this.down;this.fallK+=((d&&d.t<1.6?1:0)-this.fallK)*(1-Math.exp(-dt*9));m.fall=this.fallK;if(d){const bk=sstep(1.5,2.1,d.t);qA.setFromAxisAngle(d.a,d.g).multiply(d.q);qB.copy(m.g.quaternion).invert();v.copy(d.p).sub(m.g.position).applyQuaternion(qB);qC.copy(qB).multiply(qA).slerp(qA.identity(),bk);v.lerp(SEAT,bk);v.y+=Math.sin(bk*Math.PI)*.5;m.rg.quaternion.copy(qC);m.rg.position.copy(SEAT).applyQuaternion(qC).negate().add(v)}else if(m.rg.position.lengthSq()>0){m.rg.position.set(0,0,0);m.rg.quaternion.identity()}
  if(dt>0){const ay=(this.v.y-(this.pv||0))/dt;m.ay+=(clamp(ay,-40,60)-m.ay)*(1-Math.exp(-dt*30));this.pv=this.v.y}m.cp=this.pitch;m.cr=this.roll;m.spd=this.spd;const a=this.air>.12?1:0,hd=clamp(this.lat*.02,-.25,.25);m.pose(c.steer,c.steer*clamp(this.spd/12)*1.05+this.roll*.35-hd,a*.9+(this.tr&&!this.tr.done?-.5:0)+clamp(-this.vp*.12,-.2,.35)*(1-a)+Math.min(.18,this.spd*.006),clamp(c.thr*.35-c.brk*.7,-1,1)-(c.lean||0)*-.4*a,dt)}
 trick(st){if(this.down||this.air<.12||(this.tr&&!this.tr.done))return false;this.tr={k:Math.abs(st)>.35?'roll':(this.tc=((this.tc||0)+1))%2?'flip':'spin',s:st<0?-1:1,t:0,d:.82};return true}
}
const cercano=(q,p)=>{let d=1e9,j=0;for(let k=0;k<q.x.length;k++){const e=(q.x[k]-p.x)**2+(q.z[k]-p.z)**2;if(e<d){d=e;j=k}}return{j,d:Math.sqrt(d)}};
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
export function obstacles(L,h){for(const b of buoys){const k=Math.exp(-h*1.3);b.vx=(b.vx+(b.x0-b.x)*2.2*h)*k;b.vz=(b.vz+(b.z0-b.z)*2.2*h)*k;b.x+=b.vx*h;b.z+=b.vz*h}for(const b of paneles){const k=Math.exp(-h*1.3);b.vx=(b.vx+(b.x0-b.x)*2.2*h)*k;b.vz=(b.vz+(b.z0-b.z)*2.2*h)*k;b.x+=b.vx*h;b.z+=b.vz*h}
 for(const c of L){for(const b of paneles){const X=b.x-c.p.x,Z=b.z-c.p.z;if(X*X+Z*Z<16&&c.p.y<1.7)bump(c,b,3.4,.3,.34,'panel')}
  for(const b of buoys){const X=b.x-c.p.x,Z=b.z-c.p.z;if(X*X+Z*Z>12||c.p.y>1.5)continue;b.ux=0;b.uz=1;b.h=0;b.r=.40;bump(c,b,6.5,.3,.30,'boya')}
  for(const o of fixed)if(!o.off)bump(c,o,0,o.e??.3,o.k??1,o.n);if(c.air<.08||c.p.y<c.wy+.75)for(const o of vallas)bump(c,o,0,o.e,o.k,o.n);
  for(const r of ramps){const dx=c.p.x-r.x,dz=c.p.z-r.z;if(dx*dx+dz*dz>60)continue;const a=dx*r.tx+dz*r.tz,b=dx*-r.tz+dz*r.tx,y=r.y+rampY(clamp((a+r.L/2)/r.L));
   if(a>-.6&&c.p.y<y-.55&&Math.abs(b)>r.W-.4){const s=Math.sign(b);tmp.x=r.x+r.tx*2.3-r.tz*s*(r.W-.05);tmp.z=r.z+r.tz*2.3+r.tx*s*(r.W-.05);tmp.ux=r.tx;tmp.uz=r.tz;tmp.h=2.2;tmp.r=.42;bump(c,tmp,0,.3,.7,'rampa')}
   if(a>r.L/2-1&&c.p.y<r.y+r.H-.95){tmp.x=r.x+r.tx*(r.L/2-.3);tmp.z=r.z+r.tz*(r.L/2-.3);tmp.ux=-r.tz;tmp.uz=r.tx;tmp.h=r.W;tmp.r=.3;bump(c,tmp,0,.25,.9,'rampa')}}}}

// ---------- trazada de carrera ----------
// margen útil a cada lado (fondo, muros, pilas y barreras), línea que abre las curvas dentro de él y velocidad que admite cada punto
export function trazada(){const N=course.N,seg=course.len/N,{x,z,tx,tz}=course,F=[...fixed,...vallas],libre=(X,Z)=>hAt(X,Z)<-1.5&&!F.some(f=>{const dx=X-f.x,dz=Z-f.z,t=clamp(dx*f.ux+dz*f.uz,-f.h,f.h);return Math.hypot(dx-f.ux*t,dz-f.uz*t)<f.r+(f.n==='puente'?3:1.6)});
 // las boyas nunca quedan en la orilla ni encima de un obstáculo
 for(const g of course.gates)while(g.w>5.5&&[1,-1].some(s=>!libre(g.x-g.tz*g.w*s,g.z+g.tx*g.w*s)))g.w-=.5;
 const cap=(i,s)=>{let d=0;while(d<15&&libre(x[i]-tz[i]*s*d,z[i]+tx[i]*s*d))d+=.75;return Math.max(0,d-3)};let hi=x.map((_,i)=>cap(i,1)),lo=x.map((_,i)=>-cap(i,-1));
 for(const g of course.gates)for(let k=-4;k<=4;k++){const j=(g.i+k+N)%N;hi[j]=Math.min(hi[j],Math.max(.8,g.w-4.8));lo[j]=Math.max(lo[j],Math.min(-.8,4.8-g.w))}
 // si una barrera tapa el centro, se pasa por el lado con más sitio
 for(const v of vallas)if(Math.abs(v.l)<14){for(let k=-M_(5,seg);k<=M_(5,seg);k++){const j=(v.i+k+N)%N,sd=s=>{let d=0,a=-1;while(d<17){if(libre(x[j]-tz[j]*s*d,z[j]+tx[j]*s*d)){if(a<0)a=d}else if(a>=0)break;d+=.75}return a<0?[0,0]:[a,d]},p=sd(1),q=sd(-1);if(p[0]===0&&q[0]===0&&p[1]>0)continue;if(p[1]-p[0]>q[1]-q[0]){lo[j]=p[0]+2.6;hi[j]=Math.max(lo[j]+.5,p[1]-3)}else{hi[j]=-q[0]-2.6;lo[j]=Math.min(hi[j]-.5,-q[1]+3)}}}
 const suav=(A,m)=>A.map((_,i)=>{let v=A[i];for(let k=-3;k<=3;k++)v=m(v,A[(i+k+N)%N]+(m===Math.min?1:-1)*Math.abs(k)*.9);return v});hi=suav(hi,Math.min);lo=suav(lo,Math.max);for(let i=0;i<N;i++)if(hi[i]<lo[i])hi[i]=lo[i]=(hi[i]+lo[i])/2;
 const o=x.map((_,i)=>clamp(0,lo[i],hi[i])),px=i=>x[i]-tz[i]*o[i],pz=i=>z[i]+tx[i]*o[i];
 for(const[st,n]of[[16,120],[8,120],[4,90],[2,60],[1,40]])for(let it=0;it<n;it++)for(let i=0;i<N;i+=st){const a=(i-st+N)%N,b=(i+st)%N,c=(i-2*st+N)%N,d=(i+2*st)%N,X=.3*(px(a)+px(b))/2+.7*(4*(px(a)+px(b))-px(c)-px(d))/6,Z=.3*(pz(a)+pz(b))/2+.7*(4*(pz(a)+pz(b))-pz(c)-pz(d))/6;o[i]+=(clamp((X-x[i])*-tz[i]+(Z-z[i])*tx[i],lo[i],hi[i])-o[i])*.7;if(st>1&&it===n-1)0;if(st>1)for(let k=1;k<st;k++)o[(i-st+k+N)%N]=lerp(o[a],o[i],k/st)}
 const w=Math.max(2,M_(9,seg)),vm=x.map((_,i)=>{const a=(i-w+N)%N,b=(i+w)%N,X=px(i),Z=pz(i),k=Math.abs(wrap(Math.atan2(px(b)-X,pz(b)-Z)-Math.atan2(X-px(a),Z-pz(a))))/Math.max(1,(Math.hypot(px(b)-X,pz(b)-Z)+Math.hypot(X-px(a),Z-pz(a)))/2);return clamp(1.02/(k+.0113),15,60)});
 for(let i=2*N;i>0;i--){const a=(i-1)%N,b=i%N;vm[a]=Math.min(vm[a],Math.sqrt(vm[b]*vm[b]+2*6.5*seg))}
 Object.assign(course,{li:o,lo,hi,vm})}
const M_=(m,seg)=>Math.round(m/seg);
// los cinco rivales: Vega (constante), Bruno (el agresivo), Nuria (la fina), Iker (se la juega) y Alba (irregular). El nivel, de 0 a 1, lo ajustan los resultados del jugador
export function RIVALES(n){const P=[[.45,.5,1.00,.35],[.95,.8,.97,.5],[.35,1,1.05,.2],[.8,.3,.99,.9],[.2,0,.95,.3]],T=[34,20,8,-8,-26];for(let i=4;i>0;i--){const j=Math.random()*(i+1)|0;[T[i],T[j]]=[T[j],T[i]]}
 return P.map(([agr,s,cv,at],i)=>({agr,at,cv:cv*lerp(.90,1.07,n),skill:lerp(30,36.2,n)+s*.9,tg:T[i]*(.55+.6*n)+lerp(-36,12,n)}))}

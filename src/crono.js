// Contrarreloj: puertas estrechas en eslalon, objetos que suman segundos y cuenta atrás. Solo lógica, sin dibujo
import {course,rng,hAt,clamp,PRUEBA,START} from './world.js';
import {ramps,vallas,carriles} from './sim.js';
export const CR={laps:1,gate:1.5,miss:3,ring:1,clock:5,run:5,runS:3};
const N=course.N,at=(i,l)=>{const k=((Math.round(i)%N)+N)%N;return{i:k,o:l,x:course.x[k]-course.tz[k]*l,z:course.z[k]+course.tx[k]*l,tx:course.tx[k],tz:course.tz[k]}};
const deep=(p,r)=>{for(let a=0;a<8;a++)if(hAt(p.x+Math.cos(a*.785)*r,p.z+Math.sin(a*.785)*r)>-1.3)return false;return true};
const after=(i,j)=>((i-j)%N+N)%N; // índices que hay de j a i en el sentido de la marcha
function layout(){const M=m=>Math.round(m*N/course.len);const rs=ramps.filter(q=>!q.at),P=PRUEBA[course.k],r=rng(P.s),G=[{...at(START,0),w:15}],n=P.g,min=Math.min(20,N/n*.72);let sd=1;
 for(let k=1;k<n;k++){let hz=0,i=START+k*N/n,o=sd*(2.4+r()*3.8);sd=-sd;for(const q of rs){const d=after(i,q.i),b=after(q.i,i);if(b<M(42)){i-=M(42)-b;o=q.l*.6}else if(d<M(82)){i+=M(82)-d;hz=1;const c=at(i,0),D=82;o=clamp(((q.x+q.tx*D-c.x)*-c.tz+(q.z+q.tz*D-c.z)*c.tx)*.85,-9,9)}} // tras la rampa, la puerta espera donde cae la moto
  for(const q of carriles)if(Math.min(after(i,q.i),after(q.i,i))<M(30))o=q.l; // el carril de turbo pasa entre las dos boyas
  if(P.m){const e=k=>Math.atan2(course.tx[((Math.round(k)%N)+N)%N],course.tz[((Math.round(k)%N)+N)%N]),q=e(i+5)-e(i-9);if(Math.abs(Math.atan2(Math.sin(q),Math.cos(q)))>.85)continue;const q2=e(i-9)-e(i-26);if(Math.abs(Math.atan2(Math.sin(q),Math.cos(q)))>.45){o*=.25;hz=1}else if(Math.abs(Math.atan2(Math.sin(q2),Math.cos(q2)))>1.1){o=0;hz=1}} // sin puertas en plena horquilla; cerca de ella van centradas y son más anchas
  const g=at(i,o),p=G[G.length-1];if(after(g.i,p.i)<60*N/course.len)continue;g.w=hz?7.6:4.6;while(Math.abs(g.o)>.5&&!deep(at(g.i,g.o+Math.sign(g.o)*g.w),2)){Object.assign(g,at(g.i,g.o*.7))}G.push(g)}
 if(P.id>15)for(let k=0;k<G.length;k++){const a=G[k],L=after(G[(k+1)%G.length].i,a.i)||N;if(L<M(236))continue; // tramos largos sin puertas (rampas, horquillas): una centrada en el sitio más recto
  let mj=null;for(let t=.36;t<=.68;t+=.02){const i=a.i+L*t;let c=0;for(const q of rs){const d=after(i,q.i),b=after(q.i,i);if(b<M(40))c+=3;if(d<M(78))c+=3*(1-d/M(78))+.6}const e=k=>Math.atan2(course.tx[((Math.round(k)%N)+N)%N],course.tz[((Math.round(k)%N)+N)%N]),q=e(i+7)-e(i-9);c+=Math.abs(Math.atan2(Math.sin(q),Math.cos(q)));{const p=e(i-3)-e(i-3-M(42));c+=1.4*Math.max(0,Math.abs(Math.atan2(Math.sin(p),Math.cos(p)))-.25)}if(!mj||c<mj.c)mj={c,i}}
  if(mj.c<1.6){const g=at(mj.i,0);g.w=7.2;G.splice(k+1,0,g)}}
 const I=[];let c=0;
 for(let k=0;k<G.length;k++){const a=G[k],b=G[(k+1)%G.length],L=after(b.i,a.i)||N,rp=rs.some(q=>after(q.i,a.i)<L);if(rp||L<min)continue;
  if(c++%4===3){for(const s of[Math.sign(a.o+b.o)||1,-(Math.sign(a.o+b.o)||1)]){const p=at(a.i+L*.5,s*13.5);if(deep(p,4)){I.push({...p,k:'reloj',y:1.55,air:0});break}}continue} // reloj fuera de la trazada
  const bow=(r()-.5)*5;const nb=L*course.len/N>125?3:2;for(let j=0;j<nb;j++){const t=nb>2?.28+.22*j:.34+.30*j,e=t*t*(3-2*t),p=at(a.i+L*t,a.o+(b.o-a.o)*e+bow*Math.sin(t*Math.PI));if(deep(p,1.5))I.push({...p,k:'aro',y:0,air:0})}}
 for(const q of rs.slice(0,4)){const d=24;I.push({i:(q.i+6)%N,o:q.l,x:q.x+q.tx*d,z:q.z+q.tz*d,tx:q.tx,tz:q.tz,k:'reloj',y:5.5,air:1})} // reloj en el aire: hay que saltar
 const S0=at(START-6,0);return{gates:G,items:I.filter(q=>Math.hypot(q.x-S0.x,q.z-S0.z)>13)}} // nada encima de la salida
export class Crono{
 constructor(){this.load()}
 load(){this.k=course.k;Object.assign(this,layout());this.reset()}
 reset(){this.left=PRUEBA[this.k].t0;this.el=0;this.next=0;this.rachas=0;this.pass=this.miss=this.run=this.best=this.aros=this.relojes=0;this.chain=0;this.ct=0;this.done=0;this.items.forEach(q=>{q.on=1;q.a=1})}
 get lap(){return clamp(Math.floor((this.next-1)/this.gates.length)+1,1,CR.laps)}
 get gate(){return this.gates[this.next%this.gates.length]}
 add(s){this.left=Math.max(0,this.left+s)}
 // devuelve los sucesos del fotograma: {k,s}
 update(me,dt,E=[]){if(this.done)return E;const was=this.left;this.left-=dt;this.el+=dt;if((this.ct-=dt)<=0)this.chain=0;
  for(const q of this.items){if(!q.on)continue;const x=q.x-me.p.x,z=q.z-me.p.z;if(x*x+z*z>(q.k==='aro'?6.2:7.8))continue;const y=me.p.y+.7-(q.air?q.y:q.y*.5+(q.h||0));if(Math.abs(y)>(q.air?2.6:2.1))continue;q.on=0;this.chain=this.ct>0?this.chain+1:0;this.ct=2.2;if(q.k==='aro'){this.aros++;this.add(CR.ring);E.push({k:'aro',s:CR.ring,q,n:this.chain})}else{this.relojes++;this.add(CR.clock);E.push({k:'reloj',s:CR.clock,q,n:this.chain})}}
  const g=this.gate,n=this.gates.length,L=Math.floor(this.next/n);if(me.prog>=after(g.i,START)+L*N){
   if(this.next%n===0){this.next++;if(L>=CR.laps){this.done=1;E.push({k:'meta'});return E}if(L>0){this.items.forEach(q=>q.on=1);E.push({k:'vuelta',n:L+1})}}
   else{this.next++;if(Math.abs(me.side-g.o)<g.w+.5){this.pass++;this.run++;this.best=Math.max(this.best,this.run);this.add(CR.gate);E.push({k:'puerta',s:CR.gate});if(this.run%CR.run===0){this.rachas++;this.add(CR.runS);E.push({k:'racha',s:CR.runS,n:this.run})}}else{this.miss++;this.run=0;this.add(-CR.miss);E.push({k:'fallo',s:-CR.miss})}}}
  if(this.left<10&&Math.ceil(this.left)<Math.ceil(was)&&this.left>0)E.push({k:'tic'});if(this.left<=0){this.left=0;this.done=2;E.push({k:'fin'})}return E}
 medal(){const p=PRUEBA[this.k];return this.done!==1?'':this.left>=p.oro?'oro':this.left>=p.plata?'plata':'bronce'}
}

import fs from 'node:fs';import * as THREE from 'three';
import {course,W,loadWorld,hAt,Waves,clamp} from './site/src/world.js';
import {Craft,collide,obstacles,ramps,buoys,fixed} from './site/src/sim.js';
import {setLugar} from './site/src/world.js';const LG=process.env.L||'calas';setLugar(LG);const meta=JSON.parse(fs.readFileSync(LG==='calas'?'site/data/world.json':`site/data/${LG}.json`)),b=Buffer.from(JSON.parse(fs.readFileSync(LG==='calas'?'site/data/terrain.json':`site/data/${LG}_t.json`)),'base64');
await loadWorld(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),meta);
const AMP={manana:.62,atardecer:.78,temporal:1.25};
const mdl=()=>({g:{position:new THREE.Vector3(),quaternion:new THREE.Quaternion(),visible:true},body:{rotation:new THREE.Euler(),position:new THREE.Vector3()},rg:{position:new THREE.Vector3(),quaternion:new THREE.Quaternion()},pose(){},gesture(){},look:0,n:0,dent(){this.n++},repair(){this.n=0}});
const SK=[30,30.3,29.6,28.8,29.1,28.2],AG=[.4,.2,.9,.4,.75,.3];
export function race(cond,laps=2,seed=0,verbose=1){const wv=new Waves();wv.set(AMP[cond],.75);const L=SK.map((s,i)=>{const c=new Craft(mdl(),{skill:s,agr:AG[i],t:0,lane:0});c.i=i;return c});
 const N=course.N,START=30;L.forEach((c,i)=>{const slot=i===0?5:i-1,back=5+Math.floor(slot/2)*3+(slot%2)*1.2,lane=(slot%2?1:-1)*3.6,k=(START-Math.round(back)-1+N)%N;c.reset(course.x[k]-course.tz[k]*lane,course.z[k]+course.tx[k]*lane,Math.atan2(course.tx[k],course.tz[k]));c.p.y=wv.h(c.p.x,c.p.z);c.prog=-Math.round(back)-1;c.st={hit:0,big:0,rock:0,fall:0,kill:0,ramp:0,boya:0,land:0,dive:0,clean:0,maxs:0,mv:0,resp:0,air:0,ms:0}});
 let t=0;const dt=1/100,n=2,h=dt/n;const fin=Array(6).fill(0);while(t<420&&fin.some(f=>!f)){t+=dt;for(const c of L)c.slipstream(L,dt);const cs=L.map(c=>c.drive(t,dt,L[0].prog,1,L,L[0]));
  for(let s=0;s<n;s++){wv.update(t+s*h);L.forEach((c,i)=>c.step(wv,h,cs[i]));collide(L);obstacles(L,h)}
  L.forEach((c,i)=>{c.track();c.apply(dt,cs[i]);const q=c.st;for(const e of c.ev){if(e.k==='hit'){q.hit++;q.maxs=Math.max(q.maxs,e.s);if(e.s>5)q.big++;if(e.w==='roca')q.rock++;if(e.w==='rampa')q.ramp++;if(e.w==='boya')q.boya++}else if(e.k==='land'){q.land++;if(e.q==='dive')q.dive++;if(e.q==='clean')q.clean++;q.air=Math.max(q.air,e.air)}else if(q[e.k]!==undefined)q[e.k]++}c.ev.length=0;q.mv=Math.max(q.mv,c.spd);
   if(!isFinite(c.p.x+c.p.y+c.yaw+c.pitch+c.roll))throw new Error('NaN '+i+' t='+t);
   c.stuck=Math.abs(c.spd)<2.5&&!c.down?c.stuck+dt:0;if(c.stuck>2.6||c.off>75){q.resp++;const k=c.idx,p=c.prog;c.reset(course.x[k],course.z[k],Math.atan2(course.tx[k],course.tz[k]));c.idx=k;c.prog=p;c.p.y=wv.h(c.p.x,c.p.z)+.3}
   if(!fin[i]&&c.prog>=laps*N)fin[i]=t})}
 if(verbose){console.log(cond,'tiempos',fin.map(f=>f.toFixed(1)).join(' '));for(const c of L){const q=c.st;console.log(' ',c.i,'golpes',q.hit,'(>5:',q.big+') máx',q.maxs.toFixed(1),'roca',q.rock,'rampa',q.ramp,'boya',q.boya,'caídas',q.fall,'avería',q.kill,'saltos',q.land,'clavadas',q.dive,'limpios',q.clean,'aire',q.air.toFixed(2),'vmax',(q.mv*3.6).toFixed(0),'recol',q.resp,'daño',c.dm.map(x=>(x*100|0)).join('/'))}}return fin}
if(process.argv[2]!=='lib')for(const c of ['manana','atardecer','temporal'])race(c);

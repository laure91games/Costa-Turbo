process.argv[2]='lib';await import('./phys.mjs');
import * as THREE from 'three';import {course,Waves} from './site/src/world.js';import * as N from './site/src/sim.js';import * as O from './old/sim_prev.js';
const mdl=()=>({g:{position:new THREE.Vector3(),quaternion:new THREE.Quaternion()},body:{rotation:new THREE.Euler(),position:new THREE.Vector3()},rg:{position:new THREE.Vector3(),quaternion:new THREE.Quaternion()},pose(){},gesture(){}});
const seq=(name,M,amp,hz,inp,ri,show)=>{const r=M.ramps[ri],wv=new Waves();wv.set(amp,.75);const c=new M.Craft(mdl(),null),yaw=Math.atan2(r.tx,r.tz),B=22;let t=3;wv.update(t);c.reset(r.x-r.tx*B,r.z-r.tz*B,yaw);c.p.y=wv.h(c.p.x,c.p.z);c.v.set(r.tx*31,0,r.tz*31);const L=[c];
 const dt=1/hz,n=Math.max(1,Math.ceil(dt/.0085)),h=dt/n;let land=null,rev=0,pv=0,w=1,tog=0,ev={},mxp=0,out=[],px=0,revp=0,falls=0,lastp=0,vmin=99,yr=0,spin=0;
 for(let i=0;i<hz*12;i++){const a=c.air>.1;const u=typeof inp==='function'?inp(c,t,land):{steer:0,thr:1,brk:0,boost:0,top:33.5,lean:a?.35:0};for(let s=0;s<n;s++){t+=h;wv.update(t);for(const q of M.ramps)q.y=.75*wv.h(q.x,q.z);c.step(wv,h,u);M.obstacles(L,h)}
  c.track();for(const e of c.ev){ev[e.k+(e.w||e.q||'')]=(ev[e.k+(e.w||e.q||'')]||0)+1}c.ev.length=0;if(land===null&&c.wet&&t>4.2&&c.p.y<1.5){land=t}
  if(land&&t>land+.3&&t<land+6){const s=Math.sign(c.v.y);if(s!==pv&&Math.abs(c.v.y)>.15){rev++;pv=s}const q=Math.sign(c.vp);if(q!==px&&Math.abs(c.vp)>.25){revp++;px=q}if(c.wet!==w){tog++;w=c.wet}mxp=Math.max(mxp,Math.abs(c.pitch));vmin=Math.min(vmin,c.spd);spin+=Math.abs(c.vy)*dt}
  if(show&&land&&i%Math.round(hz/20)===0&&t<land+4)out.push([(t-land).toFixed(2),(c.p.y-wv.h(c.p.x,c.p.z)).toFixed(2),c.v.y.toFixed(1),c.pitch.toFixed(2),c.roll.toFixed(2),c.spd.toFixed(0),c.wet,c.off.toFixed(0),c.down?'agua':''].join(' '))}
 console.log(name.padEnd(6),'ola',amp,hz+'Hz','rampa',ri,'| cambios vy',rev,'cabeceo',revp,'despegues',tog>>1,'máx cabeceo',mxp.toFixed(2),'vmin',vmin.toFixed(0),'giro rad',spin.toFixed(1),JSON.stringify(ev));if(show)console.log(out.join('\n'))};
for(const[nm,M]of[['ANTES',O],['AHORA',N]])for(const hz of[60,144,240])for(const ri of[0,1,2])seq(nm,M,.62,hz,null,ri);
seq('ANTES',O,.62,240,null,1,1);

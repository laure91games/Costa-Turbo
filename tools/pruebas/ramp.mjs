process.argv[2]='lib';await import('./phys.mjs');
import * as THREE from 'three';import {course,Waves} from './site/src/world.js';import * as N from './site/src/sim.js';import * as O from './old/sim_prev.js';
const mdl=()=>({g:{position:new THREE.Vector3(),quaternion:new THREE.Quaternion()},body:{rotation:new THREE.Euler(),position:new THREE.Vector3()},rg:{position:new THREE.Vector3(),quaternion:new THREE.Quaternion()},pose(){},gesture(){}});
const K=[[1.4,-.05],[.8,.26],[0,.34],[-1.35,.31]],ry=t=>.12+2.15*t*t*(1.6-.6*t);
for(const[nm,M]of[['ANTES',O],['AHORA',N]])for(const amp of[.62,1.25])for(const v of[14,24,33,42])for(const off of[0,2.2]){const r=M.ramps[0],wv=new Waves();wv.set(amp,.75);const c=new M.Craft(mdl(),null);const yaw=Math.atan2(r.tx,r.tz),B=16;const h=1/200;let t=3;wv.update(t);
 c.reset(r.x-r.tx*B-r.tz*off,r.z-r.tz*B+r.tx*off,yaw);c.p.y=wv.h(c.p.x,c.p.z);c.v.set(r.tx*v,0,r.tz*v);let pen=0,ex=null,on=0,air=0,mxh=-9,land=null,deep=0,bn=0,pmax=0,la=0,ends=0;
 for(let i=0;i<200*5;i++){t+=h;wv.update(t);r.y=.75*(wv.h(r.x-r.tx*4,r.z-r.tz*4)+wv.h(r.x,r.z)+wv.h(r.x+r.tx*4,r.z+r.tz*4))/3;c.step(wv,h,{steer:0,thr:1,brk:0,boost:v>35?1:0,top:v>35?42:33.5,lean:0});M.obstacles([c],h);const dx=c.p.x-r.x,dz=c.p.z-r.z,a=dx*r.tx+dz*r.tz,b=dx*-r.tz+dz*r.tx;
  for(const[l,kd]of K){const s=a+l*Math.cos(c.pitch);if(s<-4.5||s>4.5||Math.abs(b)>3.1)continue;const sf=r.y+ry((s+4.5)/9)+kd,y=c.p.y-l*Math.sin(c.pitch);pen=Math.max(pen,sf-y)}
  if(a>4.5&&!ex)ex=[c.v.y,c.spd,c.pitch];if(a>6){const d=c.p.y-wv.h(c.p.x,c.p.z);mxh=Math.max(mxh,d);if(!c.wet)air+=h;else{if(land===null&&air>.1){land=t;ends=a}if(land)deep=Math.min(deep,d)}if(land&&t>land+.15&&!c.wet&&!la)bn++;la=!c.wet}
  for(const e of c.ev)if(e.k==='hit')on++;c.ev.length=0}
 console.log(nm,'ola',amp,'v',v,'lat',off,'| hundida en rampa',pen.toFixed(2),'| salida vy',ex&&ex[0].toFixed(1),'v',ex&&ex[1].toFixed(1),'cabeceo°',ex&&(-ex[2]*57.3).toFixed(0),'| altura',mxh.toFixed(2),'aire s',air.toFixed(2),'cae a m',ends.toFixed(0),'prof',deep.toFixed(2),'rebotes',bn,'golpes',on)}

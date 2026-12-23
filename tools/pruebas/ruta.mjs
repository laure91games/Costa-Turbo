process.argv[2]='lib';await import('./phys.mjs');import fs from 'fs';
import {course,hAt,setCourse} from './site/src/world.js';
for(const k of[0,1,2,3,4,5]){setCourse(k);const N=course.N;console.log('ruta',k,'largo',course.len.toFixed(0));let bad=[];
 for(let i=0;i<N;i++){let m=-99;for(let l=-17;l<=17;l+=2)m=Math.max(m,hAt(course.x[i]-course.tz[i]*l,course.z[i]+course.tx[i]*l));if(m>-2.2)bad.push(i+':'+m.toFixed(1))}console.log('  poco fondo a 17 m:',bad.join(' ')||'nada');
 // tramos rectos para rampas: 22 puntos antes y ~32 despues
 const wr=a=>Math.atan2(Math.sin(a),Math.cos(a)),y=i=>Math.atan2(course.tx[(i+N)%N],course.tz[(i+N)%N]);const seg=course.len/N;let c=[];for(let i=0;i<N;i+=2){const b=Math.abs(wr(y(i)-y(i-Math.round(35/seg)))),f=Math.abs(wr(y(i+Math.round(75/seg))-y(i)));c.push([i,b+f*1.2])}c.sort((a,b)=>a[1]-b[1]);const P=[];for(const q of c)if(P.every(p=>Math.min(Math.abs(p[0]-q[0]),N-Math.abs(p[0]-q[0]))>70)&&q[0]>75&&q[0]<610)P.push(q);console.log('  rectas',P.slice(0,7).map(p=>p[0]+' '+p[1].toFixed(2)).join(' | '));
 fs.writeFileSync('/tmp/c'+k+'.json',JSON.stringify({x:course.x,z:course.z}))}

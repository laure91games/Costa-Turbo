import asyncio,sys;from test import run
P="const Q=await import('/src/sim.js');const put=(r,v)=>{const q=Q.ramps[r],m=d.me,B=26;m.reset(q.x-q.tx*B,q.z-q.tz*B,Math.atan2(q.tx,q.tz));m.v.set(q.tx*v,0,q.tz*v);m.p.y=0;d.cut()};window.cnt=window.cnt||0;const G=(n)=>{for(let i=0;i<n;i++){d.sim(1/240);if(d.me.land>.2)cnt++;d.camera(1/240)}};"
S=[('fa0',P+"document.getElementById('hud').style.opacity=0;d.start(true);G(10);put(1,31);d.inp.u=1;let i=0;while(i++<900&&d.me.air<.5)G(1);return d.me.air")]
for k in range(1,16):S.append((f'fa{k}',P+"G(40);const m=d.me;return [m.air.toFixed(2),m.p.y.toFixed(2),m.pitch.toFixed(2),'aterrizajes',cnt,d.spray().q.map(q=>q.live).join('/'),document.getElementById('m1').textContent]"))
S.append(('fb0',P+"put(2,31);let i=0;while(i++<900&&d.me.air<.3)G(1);d.me.trick(0);G(330);const a=document.getElementById('m1').textContent;return [a,cnt,d.me.tr?1:0,d.me.down?1:0]"))
asyncio.run(run(S,480,270))

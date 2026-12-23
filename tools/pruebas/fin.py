import asyncio;from test import run
G="window.C||={};const G=n=>{for(let i=0;i<n;i++){const m=d.me;m.ai||={skill:31,t:0,lane:0};if(d.state().mode==='race'){const q=m.drive(0,1/240,null,1,d.crafts);d.inp.gx=q.steer;d.inp.u=q.thr>.5?1:0}d.sim(1/240);d.camera(1/240);for(const c of d.crafts){if(c.land>.2){C[c.i]=(C[c.i]||0)+1;c.nl=(c.nl||0)+1;C.max=Math.max(C.max||0,c.nl)}else c.nl=0}if(i%400===399)d.R.getContext().finish()}};"
S=[('n0',G+"d.start(false);G(2400);return [d.state().raceT,C]"),
('n1',G+"let i=0;while(i++<4000){G(1);if(d.me.land>.6)break}G(26);return [i,d.state().raceT,C]"),
('n2',G+"G(120);const m=d.me,s=Math.sin(m.yaw),k=Math.cos(m.yaw);document.getElementById('hud').style.opacity=0;look(k*4.4-s*3,1.9,-s*4.4-k*3,s*2,.7,k*2,46);return 1"),
('n3',G+"document.getElementById('hud').style.opacity=1;G(6000);return [d.state().raceT,d.state().pos,C,d.me.dmg]")]
asyncio.run(run(S,1280,720))

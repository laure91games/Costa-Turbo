# capturas en plena partida: jb.py fase modo cuadros[,cuadros] ancho alto
import asyncio,sys;from test import run
k,m=int(sys.argv[1]),sys.argv[2];T=[int(v) for v in sys.argv[3].split(',')];w,h=int(sys.argv[4]) if len(sys.argv)>4 else 1600,int(sys.argv[5]) if len(sys.argv)>5 else 900
B="const J=n=>{for(let i=0;i<n;i++){const m=d.me;m.ai||={skill:31,t:0,lane:0,at:0,cv:1};if(d.state().mode==='race'){const q=%s;d.inp.gx=q.steer;d.inp.u=q.thr>.5?1:0;d.inp.d=q.brk>.3?1:0;d.inp.b=0}d.sim(1/60);d.camera(1/60);if(i%%60===59)d.R.getContext().finish()}};"
CP="(()=>{if(!globalThis.__c)return m.drive(0,1/60,null,1);const cr=d.cr,g=cr.gate,p=m.p,sp=Math.max(6,m.spd);const L=globalThis.__c;const n=L.N,seg=L.len/n;let kk=(m.idx+Math.round((8+sp*.55)/seg))%n;const a=cr.gates[(cr.next-1+cr.gates.length)%cr.gates.length],D=((g.i-a.i)%n+n)%n||n,t=Math.min(1,(((kk-a.i)%n+n)%n)/D),e=t*t*(3-2*t),o=a.o+(g.o-a.o)*e;const X=L.x[kk]-L.tz[kk]*o,Z=L.z[kk]+L.tx[kk]*o;let q=Math.atan2(X-p.x,Z-p.z)-m.yaw;q=Math.atan2(Math.sin(q),Math.cos(q));return{steer:Math.max(-1,Math.min(1,-q*2.4)),thr:1,brk:0}})()"
S=[];p=0
for i,t in enumerate(T):
    pre=("__mj.tour=0;globalThis.__c=null;"+("globalThis.__c=(await import('./src/world.js')).course;" if m=='crono' else '')+f"await d.start('{m}',1);document.body.classList.remove('tour');for(let i=0;i<215;i++){{d.sim(1/60);d.camera(1/60)}}" if i==0 else '')
    S.append((f'j{k}{m[:2]}_{t}',B%(CP if m=='crono' else 'm.drive(0,1/60,d.me.prog,1,d.crafts,d.me)')+pre+f"J({t-p});return [d.state().mode,Math.round(d.me.idx),d.me.spd|0,d.state().pos]"));p=t
asyncio.run(run(S,w,h,cond=k))

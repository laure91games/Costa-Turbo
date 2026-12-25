# portada: moto en carrera delante de un fondo · port.py fase [x z] [mx my mz] [dist alto lado fov] salida w h
import asyncio,os,sys,json
sys.path.insert(0,'/home/claude/costa-turbo/tools/pruebas')
import test
from playwright.async_api import async_playwright
C=json.loads(sys.argv[1]);S='/home/claude/costa-turbo/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
        async def rt(r):
            u=r.request.url
            if u.startswith('http://localhost/'):
                f=S+(u[17:].split('?')[0].split('#')[0] or 'index.html')
                await (r.fulfill(path=f,content_type=test.CT.get(f.split('.')[-1],'text/plain')) if os.path.exists(f) else r.fulfill(status=404))
            else: await r.abort()
        c=await b.new_context(viewport={'width':C['w'],'height':C['h']});pg=await c.new_page();pg.on('pageerror',lambda e:print('ERR',str(e)[:500]));await pg.route('**/*',rt)
        await pg.add_init_script("window.__mj={stop:1,gl:1,movil:0};localStorage.setItem('marejada:prueba','%d');localStorage.setItem('marejada:q','\"alta\"')"%C['fase'])
        await pg.goto('http://localhost/',wait_until='commit');await pg.wait_for_function("document.body.classList.contains('ready')",timeout=500000)
        await pg.add_style_tag(content='body>*:not(canvas):not(:has(canvas)){display:none!important}#hud,#home,.hud,#fps,#msg{display:none!important}')
        for k in C['t']:
            r=await pg.evaluate("""(k)=>{const d=__g.dbg;d.start(k.modo||'crono');let n=0,b=1e9;const m=d.me;m.ai||={skill:31,t:0,lane:0,at:0,cv:1};
 for(;n<9000;n++){const s=d.state();if(s.mode==='race'){const q=m.drive(0,1/60,m.prog,1,d.crafts,m);d.inp.gx=q.steer;d.inp.u=q.thr>.5?1:0;d.inp.d=q.brk>.3?1:0}d.sim(1/60);d.camera(1/60);const e=Math.hypot(m.p.x-k.x,m.p.z-k.z);if(e<9||s.mode==='end')break}
 const c=d.cam(),dx=k.m[0]-m.p.x,dz=k.m[2]-m.p.z,l=Math.hypot(dx,dz),ux=dx/l,uz=dz/l,px=-uz,pz=ux;c.fov=k.f;c.position.set(m.p.x-ux*k.d+px*k.l,Math.max(m.p.y+k.a,k.a*.8),m.p.z-uz*k.d+pz*k.l);c.up.set(0,1,0);c.lookAt(...k.m);c.updateProjectionMatrix();c.updateMatrixWorld();for(let i=0;i<2;i++)d.draw(1/60);return[n,m.p.x|0,m.p.z|0,m.spd|0,d.state().mode]}""",k)
            print(r,flush=True);await asyncio.sleep(.5);await pg.screenshot(path=k['o'],timeout=300000)
        await b.close()
asyncio.run(main())

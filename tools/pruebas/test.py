import asyncio,sys,os
from playwright.async_api import async_playwright
QL='{"pr":1,"msaa":2,"refl":0.4,"sh":2048,"csh":2048,"land":48,"rock":70,"na":240,"nr":340,"det":256,"wake":512,"tex":1024,"sky":512,"trees":1500,"bushes":5000,"tufts":6000,"spray":0.8}'
CT={'html':'text/html','js':'text/javascript','webp':'image/webp','json':'application/json','bin':'application/octet-stream','woff2':'font/woff2'}
async def run(shots,w=1280,h=720,q=QL,cond=None):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
        c=await b.new_context(viewport={'width':w,'height':h});pg=await c.new_page();n=[0]
        def lg(m):
            if m.type in('error','warning') and 'GPU stall' not in m.text and n[0]<5: n[0]+=1;print('·',m.text[:1500])
        pg.on('console',lg);pg.on('pageerror',lambda e:print('ERR',str(e)[:1500]))
        async def rt(r):
            u=r.request.url
            if u.startswith('http://localhost/'):
                f='/home/claude/pc/site/'+(u[17:].split('?')[0] or 'index.html')
                if not os.path.exists(f): print('404',f);return await r.fulfill(status=404)
                await r.fulfill(path=f,content_type=CT.get(f.split('.')[-1],'text/plain'))
            else: await r.abort()
        await pg.route('**/*',rt)
        await pg.add_init_script('window.__mj={stop:1,sync:1,keep:1,q:%s};%s'%(q,"localStorage.setItem('marejada:cond','\"%s\"')"%cond if cond else ''))
        await pg.goto('http://localhost/');await pg.wait_for_function("document.body.classList.contains('ready')||/No se pudo|admite|puede/.test(document.getElementById('ld').textContent)",timeout=600000)
        t=await pg.evaluate("document.getElementById('ld').textContent");print('carga:',t)
        for name,js in shots:
            t=await pg.evaluate("async()=>{const d=__g.dbg;const me=()=>d.me;const F=(n,dt=1/60)=>{for(let i=0;i<n;i++){d.sim(dt);d.camera(dt)}};const D=n=>{for(let i=0;i<n;i++){const m=d.me;m.ai||={skill:30,t:0,lane:0};if(d.state().mode!=='end'){const q=m.drive(0,1/60,null,1);d.inp.gx=q.steer;d.inp.u=q.thr>.5?1:0}d.sim(1/60);d.camera(1/60);if(i%%100===99)d.R.getContext().finish()}};const look=(dx,dy,dz,tx,ty,tz,f=45)=>{const c=d.cam(),p=d.me.p;c.up.set(0,1,0);c.position.set(p.x+dx,p.y+dy,p.z+dz);c.fov=f;c.updateProjectionMatrix();c.lookAt(p.x+tx,p.y+ty,p.z+tz)};const t=performance.now();const r=await(async()=>{%s})();d.cut();d.draw(1/60);d.draw(1/60);d.hud();d.R.getContext().finish();return [r,Math.round(performance.now()-t)]}"%js)
            print(name,t,flush=True);await pg.screenshot(path=f'/home/claude/pc/shots/{name}.jpg',type='jpeg',quality=90,timeout=200000)
        await b.close()

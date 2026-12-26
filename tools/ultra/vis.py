# vistas fijas de un lugar: vis.py fase calidad '[[nombre,[x,y,z],[mx,my,mz],fov],...]' [ancho alto] [sufijo]
import asyncio,os,sys,json
sys.path.insert(0,'/home/claude/costa-turbo/tools/pruebas')
import test
S=os.environ.get('SITIO','/home/claude/costa-turbo/')
from playwright.async_api import async_playwright
fase,q,V=int(sys.argv[1]),sys.argv[2],json.loads(sys.argv[3]);w,h=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (1280,720);suf=sys.argv[6] if len(sys.argv)>6 else ''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
        BYT=[0]
        async def rt(r):
            u=r.request.url
            if u.startswith('http://localhost/'):
                f=S+(u[17:].split('?')[0].split('#')[0] or 'index.html')
                BYT[0]+=os.path.getsize(f) if '/data/' in f and os.path.exists(f) and 'portada' not in f and 'fase_' not in f else 0
                await (r.fulfill(path=f,content_type=test.CT.get(f.split('.')[-1],'text/plain')) if os.path.exists(f) else r.fulfill(status=404))
            else: await r.abort()
        c=await b.new_context(viewport={'width':w,'height':h});pg=await c.new_page();pg.on('pageerror',lambda e:print('ERR',str(e)[:700],(e.stack or '')[:500]));pg.on('console',lambda m:print('·',m.text[:600]) if m.type=='error' and 'ERR_FAILED' not in m.text else None);await pg.route('**/*',rt)
        await pg.add_init_script("window.__mj={stop:1,gl:1,movil:%s};localStorage.setItem('marejada:prueba','%d');localStorage.setItem('marejada:q','\"%s\"')"%('1' if q=='movil' else '0',fase,q if q!='movil' else 'media'))
        await pg.goto('http://localhost/',wait_until='commit');await pg.wait_for_function("document.body.classList.contains('ready')",timeout=500000)
        await pg.evaluate("()=>{const d=__g.dbg;d.toMenu();for(let i=0;i<3;i++){d.sim(1/60);d.camera(1/60);d.draw(1/60)};for(const e of document.body.children)if(e.id==='fps'||e.tagName!=='CANVAS'&&e.tagName!=='SCRIPT'&&!e.querySelector('canvas'))e.style.display='none'}")
        if os.environ.get('FIJ'):
            open(os.environ['FIJ'],'w').write(await pg.evaluate("async()=>{const S=await import('./src/sim.js');return JSON.stringify(S.fixed.map(f=>[f.n,f.x,f.z,f.ux,f.uz,f.h,f.r]))}"))
        print('datos',BYT[0]/1e6)
        for n,a,m,f in V:
            await pg.evaluate("([a,m,f])=>{const d=__g.dbg,c=d.cam();for(let i=0;i<4;i++){d.sim(1/60);d.camera(1/60);c.fov=f;c.position.set(...a);c.up.set(0,1,0);c.lookAt(...m);c.updateProjectionMatrix();c.updateMatrixWorld();d.draw(1/60)}}",[a,m,f])
            await asyncio.sleep(.3);await pg.screenshot(path=f'/tmp/n_{n}{suf}.png',timeout=300000);print(n,flush=True)
        pass;await b.close()
asyncio.run(main())

# toques reales simulados sobre los mandos táctiles
import asyncio,test,os,sys,json
from playwright.async_api import async_playwright
W,H=(844,390)
async def go():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
        c=await b.new_context(viewport={'width':W,'height':H},has_touch=True,is_mobile=True,user_agent='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36');pg=await c.new_page()
        pg.on('pageerror',lambda e:print('ERR',str(e)[:900]));pg.on('console',lambda m:print('·',m.text[:400]) if m.type=='error' else None);req=[]
        async def rt(r):
            u=r.request.url
            if u.startswith('http://localhost/'):
                f='/home/claude/pc/site/'+(u[17:].split('?')[0].split('#')[0] or 'index.html');req.append(f[21:])
                if os.path.exists(f): await r.fulfill(path=f,content_type=test.CT.get(f.split('.')[-1],'text/plain'))
                else: print('404',f);await r.fulfill(status=404)
            else: await r.abort()
        await pg.route('**/*',rt);await pg.add_init_script("window.__mj={stop:1,sync:1%s}"%(sys.argv[1] if len(sys.argv)>1 else ''))
        if len(sys.argv)>2:await pg.add_init_script(sys.argv[2])
        await pg.goto('http://localhost/',wait_until='commit');await pg.wait_for_function("document.body.classList.contains('ready')||/No se pudo|admite|puede/.test(document.getElementById('ld').textContent)",timeout=600000)
        print('carga',await pg.evaluate("document.getElementById('ld').textContent+' '+document.body.className"));print('grandes sin reducir:',[x for x in req if x.startswith('data/') and x.endswith('.webp') and '/m/' not in x])
        await pg.evaluate("import('./src/tactil.js').then(m=>{window.D=m.dedo;window.N=(n)=>{for(let i=0;i<n;i++){__g.dbg.sim(1/60);__g.dbg.camera(1/60)}__g.dbg.hud()};window.E=()=>JSON.stringify({x:+D.x.toFixed(2),t:D.t,k:D.k,st:+(__g.dbg.me.steerIn||0).toFixed(2),v:+__g.dbg.me.spd.toFixed(1),b:+__g.dbg.state().boost.toFixed(2),dr:+__g.dbg.me.dr.toFixed(2),m:__g.dbg.state().mode,yaw:+__g.dbg.me.yaw.toFixed(2)})})")
        cd=await c.new_cdp_session(pg);T={}
        async def t(k): await cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in T.items()]})
        async def e(n,l): await pg.evaluate(f'N({n})');print(l,await pg.evaluate('E()'))
        await pg.tap('#race');await e(1,'tras pulsar Carrera');await e(190,'cuenta atrás')
        T[1]=(790,330);await t('touchStart');await e(26,'turbo antes del ya');print('mensaje:',await pg.evaluate("document.getElementById('m1').textContent"));await e(60,'turbo pulsado')
        T[2]=(120,300);await t('touchStart');T[2]=(175,300);await t('touchMove');await e(40,'gira dcha + turbo');T[2]=(90,305);await t('touchMove');await e(40,'gira izda (sin levantar)')
        T[1]=(712,330);await t('touchMove');await e(30,'pulgar al freno: derrape');T[1]=(748,335);await t('touchMove');await e(5,'entre turbo y freno');del T[1];await t('touchEnd');await e(20,'suelta la derecha');T.clear();await t('touchEnd');await e(40,'suelta todo: sigue acelerando')
        print('saltando');print(await pg.evaluate("(()=>{const m=__g.dbg.me;m.p.y+=4;m.v.y=6;N(8);return m.air+' '+document.getElementById('bx').className})()"))
        T[1]=(788,220);await t('touchStart');await pg.evaluate('N(6)');print('truco',await pg.evaluate("JSON.stringify(__g.dbg.me.tr||null)"));T.clear();await t('touchEnd')
        await pg.tap('#bp');print('pausa',await pg.evaluate("!document.getElementById('pause').hidden+' '+getComputedStyle(document.getElementById('tac')).visibility"));await pg.tap('#go');print('sigue',await pg.evaluate("document.getElementById('pause').hidden"));await pg.tap('#bc');await e(5,'cámara');await pg.evaluate("__g.dbg.draw(1/60)");await pg.screenshot(path='/home/claude/pc/shots/dedos.jpg',type='jpeg',quality=88,timeout=200000)
        await pg.tap('#bp');await pg.tap('#qt');await pg.tap('#ajb');print('ajustes',await pg.evaluate("!document.getElementById('aj').hidden"));await pg.tap('#ajx');await pg.tap('#jugar');await e(5,'crono')
        await b.close()
if __name__=='__main__':asyncio.run(go())

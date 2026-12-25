# pruebas del motor Ultra: gu.py fase modo "cuadros,.." ancho alto [js]
import asyncio,sys,os,base64,time
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ+'/../pruebas')
import test
from playwright.async_api import async_playwright
S=os.path.abspath(AQ+'/../..')+'/'
A=['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--use-vulkan=swiftshader','--enable-features=Vulkan,WebGPU','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']
async def main(l,modo,cu,w,h,js='',q='ultra',tag='',ex='}'):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A);c=await b.new_context(viewport={'width':w,'height':h});pg=await c.new_page();N=[0]
        def con(m):
            if m.type in('error','warning') and N[0]<14: N[0]+=1;print('·',m.text[:1700],flush=True)
        pg.on('pageerror',lambda e:print('ERR',str(e)[:900],(e.stack or '')[:700],flush=True));pg.on('console',con)
        async def rt(r):
            u=r.request.url
            if u.startswith('http://localhost/'):
                f=S+(u[17:].split('?')[0].split('#')[0] or 'index.html')
                if os.path.exists(f): await r.fulfill(path=f,content_type=test.CT.get(f.split('.')[-1],'text/plain'))
                else: await r.fulfill(status=404)
            else: await r.abort()
        await pg.route('**/*',rt);await pg.add_init_script("window.__mj={stop:1,sync:1,gpu:1,q:{sh:1024,shB:1024,shC:1024,na:200,nr:300,gotas:16384,mult:5,on:256,es:768,tex:1024,trees:900,bushes:2500,tufts:1500%s};localStorage.setItem('marejada:prueba','%d');localStorage.setItem('marejada:q','\"%s\"')"%(ex,l,q))
        t=time.time();await pg.goto('http://localhost/',wait_until='commit')
        async def lat():
            while 1:
                await asyncio.sleep(20)
                try: print('  ..',round(time.time()-t),await asyncio.wait_for(pg.evaluate("document.getElementById('ls').textContent+' '+document.getElementById('pf').style.width+' '+(window.__fase||'')"),15),flush=True)
                except Exception as e: print('  .. sin respuesta',round(time.time()-t),flush=True)
        la=asyncio.create_task(lat())
        try: await pg.wait_for_function("document.body.classList.contains('ready')||/No se pudo|admite|puede/.test(document.getElementById('ld').textContent)",timeout=300000)
        except Exception as e: print('no termina:',await pg.evaluate("document.getElementById('ls').textContent+' '+document.getElementById('pf').style.width"));await b.close();return
        la.cancel()
        print('listo %.0f s'%(time.time()-t),await pg.evaluate("[!!__g.dbg.R.M,__g.dbg.R.M?.oI,__g.dbg.R.M?.err]"),flush=True)
        await pg.evaluate("m=>{const d=__g.dbg;if(m!=='menu')d.start(m)}",modo)
        n=0
        for k in cu:
            t=time.time()
            r=await pg.evaluate("""async([a,b,js,modo])=>{const d=__g.dbg,R=d.R,NF=+(window.__mj.nf||2),W=+(window.__mj.nw||110);for(let i=a;i<b;i++){const m=d.me;m.ai||={skill:31,t:0,lane:0,at:0,cv:1};if(d.state().mode==='race'){const q=m.drive(0,1/60,d.me.prog,1,d.crafts,d.me);d.inp.gx=q.steer;d.inp.u=q.thr>.5?1:0;d.inp.d=q.brk>.3?1:0;d.inp.b=window.__mj.tb&&b-i<90?1:0}d.sim(1/60);d.camera(1/60);
 if(R.M&&b-i>NF){if(b-i<W){R.avanza(1/60,d.U.time.value);if(i%20===0)await R.M.q.onSubmittedWorkDone()}else R.pasos.length=0}
 if(b-i<=NF){if(i===b-1&&R.M)R.mide=1;d.draw(1/60);await R.M?.q.onSubmittedWorkDone();if(R.mide){const t=await R.tiempos();R.mide=0;console.warn('ms '+Object.entries(t).sort((a,b)=>b[1]-a[1]).slice(0,14).map(q=>q[0]+' '+q[1].toFixed(0)).join(' · ')+' | dib '+R.info.dib+' tri '+(R.info.tri/1e6).toFixed(2)+'M')}}}if(js){const f=await eval('(async()=>{'+js+'})()');if(f!==undefined)console.warn(JSON.stringify(f))}d.hud();return R.foto?await R.foto():R.domElement.toDataURL('image/jpeg',.92)}""",[n,k,js,modo])
            open(f'/tmp/g{l}{modo[:2]}_{k}{tag}.jpg','wb').write(base64.b64decode(r.split(',')[1]));print(k,'%.0f s'%(time.time()-t),flush=True);n=k
        await b.close()
if __name__=='__main__':
    a=sys.argv;asyncio.run(main(int(a[1]),a[2],[int(x) for x in a[3].split(',')],int(a[4]),int(a[5]),*(a[6:10])))

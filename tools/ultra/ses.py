# sesión abierta: ses.py puerto fase ancho alto ; órdenes por HTTP: JS que se ejecuta en la página y nombre de captura
import asyncio,sys,os,base64,time,json
AQ=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[AQ,AQ+'/../pruebas']
import test
from gu import A,S
S=os.environ.get('SITE',S)
from playwright.async_api import async_playwright
PO,l,w,h=[int(x) for x in sys.argv[1:5]];ex=sys.argv[5] if len(sys.argv)>5 else '}'
AY=r"""
globalThis.av=async(n,o={})=>{const d=__g.dbg,R=d.R,NW=o.nw??110,NF=o.nf??3;for(let i=0;i<n;i++){const m=d.me;m.ai||={skill:31,t:0,lane:0,at:0,cv:1};if(d.state().mode==='race'){const q=m.drive(0,1/60,d.me.prog,1,d.crafts,d.me);d.inp.gx=q.steer;d.inp.u=q.thr>.5?1:0;d.inp.d=q.brk>.3?1:0;d.inp.b=o.tb&&n-i<90?1:0}d.sim(1/60);d.camera(1/60);const k=n-i;if(k>NF){if(k<NW){R.avanza?.(1/60,d.U.time.value);if(i%16===0)await R.M?.q.onSubmittedWorkDone()}else if(R.pasos)R.pasos.length=0}else{d.draw(1/60);await R.M?.q.onSubmittedWorkDone()}}d.hud()};
globalThis.mide=async()=>{const d=__g.dbg,R=d.R;R.mide=1;d.draw(1/60);await R.M.q.onSubmittedWorkDone();const t=await R.tiempos();R.mide=0;return Object.entries(t).sort((a,b)=>b[1]-a[1]).slice(0,16).map(q=>q[0]+' '+q[1].toFixed(0)).join(' · ')};
globalThis.dib=async(n=1)=>{const d=__g.dbg,R=d.R;for(let i=0;i<n;i++){d.draw(1/60);await R.M?.q.onSubmittedWorkDone()}};
globalThis.recarga=async()=>{const m=await import('./src/u/wgsl.js?'+Date.now()),R=__g.dbg.R,w=await import('./src/u/wgsl.js');w.T.splice(0,w.T.length,...m.T);for(const k in m.SH)w.SH[k]=m.SH[k];for(const k in m.K)w.K[k]=m.K[k];w.G.F=m.G.F;R.M.pr.clear();R.M.pi.clear();R.M.mo.clear();R.M.Ma=new WeakMap();R.M.sinc=1;for(const k of['aguaU','roU','finU'])R[k]=null};
globalThis.vista=(x,y,z,tx,ty,tz,f=50)=>{const d=__g.dbg,c=d.cam();c.position.set(x,y,z);c.up.set(0,1,0);c.lookAt(tx,ty,tz);c.fov=f;c.updateProjectionMatrix();d.cut()};
"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A);c=await b.new_context(viewport={'width':w,'height':h});pg=await c.new_page();LOG=[]
        pg.on('pageerror',lambda e:LOG.append('ERR '+str(e)[:900]));pg.on('console',lambda m:LOG.append('· '+m.text[:1700]) if m.type in('error','warning') and len(LOG)<16 else None)
        async def rt(r):
            u=r.request.url
            if u.startswith('http://localhost/'):
                f=S+(u[17:].split('?')[0].split('#')[0] or 'index.html')
                if os.path.exists(f): await r.fulfill(path=f,content_type=test.CT.get(f.split('.')[-1],'text/plain'))
                else: await r.fulfill(status=404)
            else: await r.abort()
        await pg.route('**/*',rt);q='alta' if 'gl:1' in ex else 'ultra'
        await pg.add_init_script("window.__mj={stop:1,sync:1,gpu:1,q:{%s%s};localStorage.setItem('marejada:prueba','%d');localStorage.setItem('marejada:q','\"%s\"')"%('' if q=='alta' else 'sh:1024,shB:1024,shC:1536,na:260,nr:420,gotas:24576,mult:5,on:256,es:768,tex:1024,trees:1500,bushes:5000,tufts:3000,land:56,rock:60,refl:.4',ex,l,q)+AY)
        t=time.time();await pg.goto('http://localhost/',wait_until='commit');await pg.wait_for_function("document.body.classList.contains('ready')||/No se pudo|admite|puede/.test(document.getElementById('ld').textContent)",timeout=500000)
        LOG.append('listo %.0f s'%(time.time()-t));print(LOG,flush=True)
        async def cli(rd,wr):
            n=int((await rd.readline()).decode());o=json.loads((await rd.readexactly(n)).decode());t=time.time()
            try:
                r=await asyncio.wait_for(pg.evaluate('async js=>{const f=await eval("(async()=>{"+js+"\\n})()");return f===undefined?null:f}',o['js']),o.get('t',900))
                if o.get('f'):
                    im=await pg.evaluate("async()=>{const R=__g.dbg.R;if(R.foto)return await R.foto();__g.dbg.draw(1/60);return R.domElement.toDataURL('image/jpeg',.92)}");open('/tmp/'+o['f']+'.jpg','wb').write(base64.b64decode(im.split(',')[1]))
            except Exception as e: r='EXC '+str(e)[:600]
            wr.write((json.dumps({'r':r,'log':LOG,'s':round(time.time()-t)},ensure_ascii=False)+'\n').encode());await wr.drain();wr.close();LOG.clear()
        sv=await asyncio.start_server(cli,'127.0.0.1',PO);await sv.serve_forever()
if __name__=='__main__': asyncio.run(main())

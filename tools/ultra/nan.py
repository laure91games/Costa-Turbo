import asyncio,os,sys,json
sys.argv=[sys.argv[0],sys.argv[1]]
sys.path.insert(0,'/home/claude/costa-turbo/tools/pruebas')
import test
from playwright.async_api import async_playwright
S='/home/claude/costa-turbo/';fase=int(sys.argv[1])
JS='''()=>{const O=[];const d=__g.dbg;d.scene().traverse(o=>{const g=o.geometry;if(!g||!g.attributes)return;for(const n in g.attributes){const a=g.attributes[n];if(!a.array)continue;const A=a.array;let nan=0,p=-1;for(let i=0;i<A.length;i++)if(A[i]!==A[i]||Math.abs(A[i])===Infinity){nan++;if(p<0)p=i}
 let ze=0,q=-1;if(/^(normal|n)$/.test(n)&&a.itemSize>=3)for(let i=0;i<A.length;i+=a.itemSize)if(!A[i]&&!A[i+1]&&!A[i+2]){ze++;if(q<0)q=i/a.itemSize}
 if(nan||ze){const P=g.attributes.position||g.attributes.p,L=[];if(P&&ze)for(let i=0,k=0;i<A.length&&k<6;i+=a.itemSize)if(!A[i]&&!A[i+1]&&!A[i+2]){const j=i/a.itemSize;if(k++%1===0)L.push([0,1,2].map(e=>+P.array[j*P.itemSize+e].toFixed(1)))}O.push([o.name||o.type,n,A.constructor.name,A.length,'nan',nan,p,'cero',ze,JSON.stringify(L)])}}});return O}'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
        async def rt(r):
            u=r.request.url
            if u.startswith('http://localhost/'):
                f=S+(u[17:].split('?')[0].split('#')[0] or 'index.html')
                await (r.fulfill(path=f,content_type=test.CT.get(f.split('.')[-1],'text/plain')) if os.path.exists(f) else r.fulfill(status=404))
            else: await r.abort()
        c=await b.new_context(viewport={'width':320,'height':180});pg=await c.new_page();await pg.route('**/*',rt)
        await pg.add_init_script("window.__mj={stop:1,gl:1,movil:0};localStorage.setItem('marejada:prueba','%d');localStorage.setItem('marejada:q','\"alta\"')"%fase)
        await pg.goto('http://localhost/',wait_until='commit');await pg.wait_for_function("document.body.classList.contains('ready')",timeout=500000)
        for l in await pg.evaluate(JS):print(l)
        await b.close()
asyncio.run(main())

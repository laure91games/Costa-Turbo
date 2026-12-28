# saca de la versión actual todos los sombreadores que usa cada fase
import asyncio,sys,os,json
sys.path.insert(0,'/home/claude/costa-turbo/tools/pruebas')
import test
from playwright.async_api import async_playwright
S='/home/claude/pc/site/'
JS=r'''()=>{const O={},h=s=>{let k=2166136261;for(let i=0;i<s.length;i++){k^=s.charCodeAt(i);k=Math.imul(k,16777619)}return(k>>>0).toString(36)};const d=__g.dbg;const ve=(s,nom)=>s.traverse(o=>{if(!o.material)return;for(const m of[].concat(o.material)){const at={};for(const n in o.geometry.attributes){const a=o.geometry.attributes[n];at[n]=[a.itemSize,(a.array||a.data?.array).constructor.name,!!a.normalized,a.isInterleavedBufferAttribute?'inter':a.isInstancedBufferAttribute?'inst':'vert']}
 if(m.isShaderMaterial){const k=h(m.vertexShader+m.fragmentShader);if(!O[k])O[k]={k,n:nom,vs:m.vertexShader,fs:m.fragmentShader,at,side:m.side,a2c:m.alphaToCoverage,tr:m.transparent,bl:m.blending,dw:m.depthWrite,inst:!!o.isInstancedMesh,u:Object.fromEntries(Object.entries(m.uniforms).map(([k,v])=>[k,v.value&&v.value.isTexture?(v.value.wrapS===1000?'R':'C')+(v.value.minFilter===1003?'N':''):v.value===null?'null':Array.isArray(v.value)?'['+v.value.length+']':typeof v.value==='object'?v.value.constructor.name:typeof v.value]))}}
 else{const k=m.type+'|'+(m.userData.key||'')+'|'+h(String(m.onBeforeCompile));const q=O[k]??={k,n:nom,type:m.type,key:m.userData.key,num:0,at:{},maps:{},sk:!!o.isSkinnedMesh};q.num++;for(const a in at)q.at[a]=at[a];q.inst=q.inst||!!o.isInstancedMesh;q.ic=q.ic||!!o.instanceColor;for(const p of['map','normalMap','roughnessMap','metalnessMap','emissiveMap','alphaMap','aoMap'])if(m[p])q.maps[p]=1;if(m.transparent)q.tr=1}}});
 ve(d.scene(),'scene');ve(d.wscene(),'wscene');ve(d.shScene(),'sh');return O}'''
async def main():
    R={}
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
        for l,n in enumerate(['calas','nerja','sevilla','malaga','umbria','burriana','santander','donostia','vigo','bilbao','madrid']):
            if len(sys.argv)>1 and str(l) not in sys.argv[1]:continue
            c=await b.new_context(viewport={'width':480,'height':270});pg=await c.new_page()
            pg.on('pageerror',lambda e:print('ERR',str(e)[:300]));pg.on('console',lambda m:print('·',m.text[:300]) if m.type=='error' else None)
            async def rt(r):
                u=r.request.url
                if u.startswith('http://localhost/'):
                    q=u[17:].split('?')[0].split('#')[0] or 'index.html';f=S+q
                    if q=='src/game.js':
                        t=open(f).read().replace('scene:()=>scene,','scene:()=>scene,shScene:()=>shScene,',1);await r.fulfill(body=t,content_type='text/javascript')
                    elif os.path.exists(f): await r.fulfill(path=f,content_type=test.CT.get(f.split('.')[-1],'text/plain'))
                    else: await r.fulfill(status=404)
                else: await r.abort()
            await pg.route('**/*',rt);await pg.add_init_script("window.__mj={stop:1,sync:1,tour:1};localStorage.setItem('marejada:prueba','%d');localStorage.setItem('marejada:q','\"ultra\"')"%l)
            await pg.goto('http://localhost/',wait_until='commit');await pg.wait_for_function("document.body.classList.contains('ready')||/No se pudo|admite|puede/.test(document.getElementById('ld').textContent)",timeout=400000)
            await pg.evaluate("__g.dbg.start('carrera',1)")
            r=await pg.evaluate(JS);print(n,len(r),flush=True)
            for k,v in r.items(): R.setdefault(k,{**v,'lug':[]})['lug'].append(n)
            await c.close()
        await b.close()
    if len(sys.argv)>1: # solo unas fases: se añade a lo que ya hay
        V=json.load(open('/home/claude/u/sombra.json'))
        for k,v in R.items():V[k]=v
        R=V
    json.dump(R,open('/home/claude/u/sombra.json','w'),ensure_ascii=False)
    for k,v in R.items(): print(k[:60],v['n'],v['lug'],'fs' in v and len(v['fs']) or '',{a:x for a,x in v['at'].items()} if 'fs' in v else (v['num'],v.get('maps'),v.get('ic'),v.get('inst'),v.get('sk'),list(v['at'])))
asyncio.run(main())

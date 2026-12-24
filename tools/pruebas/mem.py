# memoria de gráfica, descarga y trabajo por cuadro, midiendo las llamadas WebGL
import asyncio,sys,os,json,test
from playwright.async_api import async_playwright
HOOK=r'''(()=>{const P=WebGL2RenderingContext.prototype,M=window.__gm={tex:new Map(),buf:new Map(),rb:new Map(),pk:0,sum(){let t=0,b=0,r=0;for(const v of M.tex.values())t+=v.b;for(const v of M.buf.values())b+=v;for(const v of M.rb.values())r+=v;return{tex:t/1e6|0,buf:b/1e6|0,rb:r/1e6|0}}};
const bpp=f=>({[0x8058]:4,[0x8C43]:4,[0x881A]:8,[0x8814]:16,[0x822D]:2,[0x822E]:4,[0x8229]:1,[0x822B]:2,[0x81A6]:4,[0x8CAC]:4,[0x81A5]:2,[0x8C3A]:4,[0x88F0]:4,[0x1908]:4,[0x1907]:3,[0x1902]:4,[0x8CAD]:8,[0x8815]:12,[0x881B]:6}[f]||4);
const cur=(g,t)=>g.getParameter({[g.TEXTURE_2D]:g.TEXTURE_BINDING_2D,[g.TEXTURE_CUBE_MAP]:g.TEXTURE_BINDING_CUBE_MAP,[g.TEXTURE_2D_ARRAY]:g.TEXTURE_BINDING_2D_ARRAY,[g.TEXTURE_3D]:g.TEXTURE_BINDING_3D}[t>=0x8515&&t<=0x851A?g.TEXTURE_CUBE_MAP:t]);
const W=(n,f)=>{const o=P[n];P[n]=function(...a){f.call(this,a);return o.apply(this,a)}};const up=()=>{const s=M.sum(),t=s.tex+s.buf+s.rb;if(t>M.pk)M.pk=t};
W('texStorage2D',function([t,l,f,w,h]){let b=0;for(let i=0;i<l;i++)b+=Math.max(1,w>>i)*Math.max(1,h>>i)*bpp(f);M.tex.set(cur(this,t),{b:b*(t===this.TEXTURE_CUBE_MAP?6:1),w,h,l,f});up()});
W('texStorage3D',function([t,l,f,w,h,d]){let b=0;for(let i=0;i<l;i++)b+=Math.max(1,w>>i)*Math.max(1,h>>i)*bpp(f)*d;M.tex.set(cur(this,t),{b,w,h,d,f});up()});
W('texImage2D',function(a){const t=a[0],lv=a[1],f=a[2];let w,h;if(a.length>=9){w=a[3];h=a[4]}else{const s=a[a.length-1];w=s?.width;h=s?.height}const x=cur(this,t);if(!x)return;const v=M.tex.get(x)||{b:0,w,h,f};if(lv===0&&(v.w!==w||v.h!==h||!v.b))v.b=0,v.w=w,v.h=h,v.b=w*h*bpp(f)*(t>=0x8515&&t<=0x851A?6:1);M.tex.set(x,v);up()});
W('generateMipmap',function([t]){const v=M.tex.get(cur(this,t));if(v&&!v.l&&!v.m){v.b*=1.333;v.m=1}});
W('deleteTexture',([t])=>M.tex.delete(t));W('deleteBuffer',([t])=>M.buf.delete(t));W('deleteRenderbuffer',([t])=>M.rb.delete(t));
W('bufferData',function([t,d]){const b=this.getParameter(t===this.ARRAY_BUFFER?this.ARRAY_BUFFER_BINDING:t===this.ELEMENT_ARRAY_BUFFER?this.ELEMENT_ARRAY_BUFFER_BINDING:this.UNIFORM_BUFFER_BINDING);M.buf.set(b,typeof d==='number'?d:d?.byteLength||0);up()});
W('renderbufferStorage',function([t,f,w,h]){M.rb.set(this.getParameter(this.RENDERBUFFER_BINDING),w*h*bpp(f));up()});W('renderbufferStorageMultisample',function([t,s,f,w,h]){M.rb.set(this.getParameter(this.RENDERBUFFER_BINDING),w*h*bpp(f)*Math.max(1,s));up()})})();'''
async def m(l,q,ex='',w=844,h=390,dpr=3):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--enable-precise-memory-info']);c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr);pg=await c.new_page();D=[0];B={}
        pg.on('pageerror',lambda e:print('ERR',str(e)[:600]));pg.on('console',lambda m:print('·',m.text[:500]) if m.type=='error' else None)
        async def rt(r):
            u=r.request.url
            if u.startswith('http://localhost/'):
                f='/home/claude/pc/site/'+(u[17:].split('?')[0].split('#')[0] or 'index.html')
                if os.path.exists(f):
                    s=os.path.getsize(f);D[0]+=s;k=f.split('/')[-1];B[k]=s;await r.fulfill(path=f,content_type=test.CT.get(f.split('.')[-1],'text/plain'))
                else: print('404',f);await r.fulfill(status=404)
            else: await r.abort()
        await pg.route('**/*',rt);await pg.add_init_script(HOOK+"window.__mj={stop:1,sync:1%s};localStorage.setItem('marejada:prueba','%d');localStorage.setItem('marejada:q','\"%s\"')"%(ex,l,q))
        await pg.goto('http://localhost/',wait_until='commit');await pg.wait_for_function("document.body.classList.contains('ready')||/No se pudo|admite|puede/.test(document.getElementById('ld').textContent)",timeout=600000)
        r=await pg.evaluate("""async()=>{const d=__g.dbg,R=d.R;d.start('carrera');for(let i=0;i<260;i++){d.sim(1/60);d.camera(1/60)}{const o=R.renderBufferDirect.bind(R),A={};const nm=q=>{let c=[],p=q;while(p&&p.parent){c.unshift(p.name||(p.isInstancedMesh?'Inst':p.type)+p.parent.children.indexOf(p));p=p.parent}const a=__g.dbg.crafts.findIndex(k=>{let z=q;while(z){if(z===k.m.g)return true;z=z.parent}});if(a>=0)return a?'rivales':'yo';return c[0]};R.renderBufferDirect=(cam,sc,ge,ma,ob,gr)=>{const n=(gr?gr.count:Math.min(ge.drawRange.count,ge.index?ge.index.count:ge.attributes.position.count))/3*(ob.isInstancedMesh?ob.count:ge.isInstancedBufferGeometry?ge.instanceCount:1),t=R.getRenderTarget(),k=(t?(t===d.post().A?'escena ':t===d.post().B?'agua ':'otra'+t.width+' '):'final ')+nm(ob);(A[k]??=[0,0])[0]+=n;A[k][1]++;return o(cam,sc,ge,ma,ob,gr)};d.draw(1/60);window.__A=Object.entries(A).sort((a,b)=>b[1][0]-a[1][0]).slice(0,34).map(q=>q[0]+' '+(q[1][0]/1000|0)+'k/'+q[1][1]).join(' | ');R.renderBufferDirect=o}R.info.reset();d.draw(1/60);const I={...R.info.render},H=performance.memory.usedJSHeapSize/1e6|0;const T=[...__gm.tex.values()].sort((a,b)=>b.b-a.b).slice(0,14).map(v=>(v.b/1e6).toFixed(0)+'MB '+v.w+'x'+v.h+(v.d?'x'+v.d:''));const g=R.getContext();const pr=R.info.programs.length;return {gpu:__gm.sum(),pico:__gm.pk,js:H,llamadas:I.calls,tri:(I.triangles/1e6).toFixed(2)+' M',programas:pr,T:T.join(' | '),A:window.__A}}""")
        print(['calas','nerja','sevilla','malaga','umbria','burriana'][l],q,'descarga %.1f MB'%(D[0]/1e6),'cargador %.2f'%(sum(v for k,v in B.items() if k.endswith(('.json','.webp','.bin')) and not k.startswith(('portada','fase')))/1e6),json.dumps(r,ensure_ascii=False),flush=True);print('  ',' '.join(f'{k}:{v//1000}k' for k,v in sorted(B.items(),key=lambda x:-x[1])[:14]));await b.close()
if __name__=='__main__':
    for l in sys.argv[2].split(','):asyncio.run(m(int(l),sys.argv[1],*(sys.argv[3:4])))

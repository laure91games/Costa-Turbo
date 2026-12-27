import asyncio,sys,json;sys.path.insert(0,'/tmp')
from usu import *
L=lambda pg,k:pg.evaluate("k=>JSON.parse(localStorage.getItem('marejada:'+k))",k)
V=lambda pg:pg.evaluate("()=>({ab:!document.getElementById('usu').hidden,t:document.getElementById('ust').textContent,m:document.getElementById('usm').textContent,b:[...document.querySelectorAll('#usu button')].filter(e=>e.offsetParent).map(e=>e.textContent),f:document.activeElement?.id,md:document.body.dataset.m,md2:__g.dbg.state().mode})")
sql=lambda q:json.loads(llama('/sql',json.dumps({'q':q}),{})[1])
ok=lambda n,c,v='':print('bien' if c else '*** MAL',n,'' if c else v)
async def main():
    p,b=await nav()
    pg=await equipo(b,1366,768)
    await pg.click('#jugar');await pg.wait_for_timeout(200);v=await V(pg);ok('pide apodo',v['ab'] and v['t']=='Elige tu apodo' and v['b'][0]=='Jugar' and v['f']=='usa' and v['md2']=='menu',v);await pg.screenshot(path='/tmp/x1.png',timeout=300000)
    await pg.click('#usf button');await pg.wait_for_timeout(200);v=await V(pg);ok('vacío no vale',v['ab'] and v['m'].startswith('El apodo debe'),v)
    await pg.click('#usz');await pg.wait_for_timeout(100);v=await V(pg);ok('volver',not v['ab'] and v['md2']=='menu',v)
    await pg.click('#usb');await pg.wait_for_timeout(100);v=await V(pg);ok('panel normal',v['t']=='Tu usuario' and v['b'][0]=='Guardar',v);await pg.click('#usz')
    llama('/rest/v1/rpc/ct_apoda',json.dumps({'p_jugador':'11111111-1111-4111-8111-111111111111','p_apodo':'Ocupado'}),{})
    await pg.click('#race');await pg.fill('#usa','ocupado');await pg.keyboard.press('Enter');await pg.wait_for_timeout(900);v=await V(pg);ok('ocupado',v['ab'] and 'ya lo usa' in v['m'] and v['b'][0]=='Jugar',v)
    await pg.fill('#usa','Lobo');await pg.keyboard.press('Enter');await pg.wait_for_function("__g.dbg.state().mode!=='menu'",timeout=90000);v=await V(pg);ok('juega carrera',not v['ab'] and await L(pg,'apodo')=='Lobo' and len(sql("select 1 from ct_jugadores where apodo='Lobo'"))==1,v)
    # sin red, móvil y otra fase: guarda el apodo y viaja a la fase
    mv=await equipo(b,390,844,1);mv.red=False;await mv.click('#pru button:nth-child(3)');await mv.click('#jugar');await mv.wait_for_timeout(200);await mv.screenshot(path='/tmp/x2.png',timeout=300000);await mv.fill('#usa','Sin Red');await mv.click('#usk');await mv.wait_for_timeout(1500)
    print('   ',await L(mv,'apodo'),await L(mv,'apodoP'),await L(mv,'prueba'),await L(mv,'salida'));mv.red=True;await listo(mv);await mv.wait_for_timeout(1500);ok('se registra después',await L(mv,'apodoP') is None and len(sql("select 1 from ct_jugadores where apodo='Sin Red'"))==1,[await L(mv,'apodoP'),sql('select apodo from ct_jugadores')])
    # mando: propone un nombre
    m=await equipo(b,1280,720);await m.evaluate("document.body.classList.add('mando')");await m.click('#jugar');await m.evaluate("1");v=await V(m);ok('mando',v['ab'],v);print('   ',await m.input_value('#usa'),v['f'])
    # horizontal pequeño
    h=await equipo(b,667,375,1);await h.click('#jugar');await h.wait_for_timeout(200);await h.screenshot(path='/tmp/x3.png',timeout=300000)
    await b.close();await p.stop()
asyncio.run(main())

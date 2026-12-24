# el juego en WebKit (motor de Safari) con WebKitGTK y gráfica por software
import subprocess,time,json,urllib.request,base64,sys,os
def rq(m,p,b=None,t=600):
    r=urllib.request.Request('http://127.0.0.1:4445'+p,method=m,data=json.dumps(b).encode() if b is not None else None,headers={'Content-Type':'application/json'})
    o=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:return json.load(o.open(r,timeout=t))['value']
    except urllib.error.HTTPError as e:return {'ERR':e.read().decode()[:600]}
w,h=int(sys.argv[1]),int(sys.argv[2]);q=sys.argv[3] if len(sys.argv)>3 else '?movil'
env={**os.environ,'LIBGL_ALWAYS_SOFTWARE':'1','WEBKIT_DISABLE_COMPOSITING_MODE':'0','no_proxy':'*','NO_PROXY':'*','http_proxy':'','https_proxy':'','HTTP_PROXY':'','HTTPS_PROXY':'','WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS':'1','WEBKIT_DISABLE_DMABUF_RENDERER':'1'}
P=[subprocess.Popen(['python3','-m','http.server','8099','--bind','127.0.0.1'],cwd='/home/claude/pc/site',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL),subprocess.Popen(['xvfb-run','-a','-s','-screen 0 1400x1000x24','WebKitWebDriver','--port=4445'],env=env,stdout=open('/tmp/wk.log','w'),stderr=subprocess.STDOUT)]
time.sleep(3)
try:
    s=rq('POST','/session',{'capabilities':{'alwaysMatch':{'pageLoadStrategy':'none','webkitgtk:browserOptions':{'binary':'/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser','args':['--automation','--geometry=%dx%d'%(w,h)]}}}});print(str(s)[:400]);S='/session/'+s['sessionId']
    X=lambda j,a=0:rq('POST',S+('/execute/async' if a else '/execute/sync'),{'script':j,'args':[]})
    rq('POST',S+'/timeouts',{'script':600000,'pageLoad':600000})
    print(rq('POST',S+'/window/rect',{'width':w,'height':h}))
    rq('POST',S+'/url',{'url':'http://127.0.0.1:8099/'+q});t=time.time()
    while time.time()-t<420:
        time.sleep(6);r=X("return [document.body&&document.body.className,document.getElementById('ld')&&document.getElementById('ld').textContent,document.getElementById('pf')&&document.getElementById('pf').style.width,innerWidth,innerHeight,window.__er||'']")
        if r and isinstance(r,list) and ('ready' in (r[0] or '') or 'puede' in (r[1] or '') or 'No se pudo' in (r[1] or '') or 'admite' in (r[1] or '')):break
    print(round(time.time()-t),r)
    print(X("const g=document.createElement('canvas').getContext('webgl2');return navigator.userAgent+' '+(g?g.getParameter(g.MAX_TEXTURE_IMAGE_UNITS)+' '+g.getParameter(g.MAX_VARYING_VECTORS)+' '+g.getSupportedExtensions().join(' '):'sin webgl2')"))
    def foto(n):
        r=rq('GET',S+'/screenshot')
        if isinstance(r,str):open('/home/claude/pc/shots/wk_%s.png'%n,'wb').write(base64.b64decode(r))
        else:print(r)
    foto('menu')
    for j,n in json.loads(sys.argv[4]) if len(sys.argv)>4 else [["document.getElementById('race').click();return 1",'vis']]:
        print(n,X(j));time.sleep(25);foto(n)
finally:
    for p in P:p.terminate()
    subprocess.run(['pkill','-f','WebKitWebDriver']);subprocess.run(['pkill','-f','MiniBrowser']);subprocess.run(['pkill','-f','Xvfb'])

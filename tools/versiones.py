# Pone en index.html la versión (huella) de cada módulo, para que el navegador no mezcle archivos viejos y nuevos
import re,json,hashlib,glob
s=open('index.html').read();m=re.search(r'<script type="importmap">(.*?)</script>',s,re.S);M=json.loads(m.group(1))['imports']
M={k:v for k,v in M.items() if not k.startswith('./src/')}
for f in sorted(glob.glob('src/**/*.js',recursive=True)):M['./'+f]='./'+f+'?v='+hashlib.sha256(open(f,'rb').read()).hexdigest()[:10]
h=hashlib.sha256(open('data/portada.webp','rb').read()).hexdigest()[:10]
s=s[:m.start(1)]+json.dumps({'imports':M})+s[m.end(1):]
s=re.sub(r'(?<=")data/portada\.webp(\?v=\w+)?(?=")','data/portada.webp?v='+h,s);open('index.html','w').write(s)

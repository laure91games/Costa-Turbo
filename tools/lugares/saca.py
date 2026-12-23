import json,sys,re,base64,gzip
f,o=sys.argv[1:3];s=open(f).read()
try:
    j=json.loads(s);s=''.join(x.get('text','') for x in j) if isinstance(j,list) else j
except Exception: pass
m=max(re.findall(r'[A-Za-z0-9+/=]{2000,}',s),key=len);d=base64.b64decode(m)
if d[:2]==b'\x1f\x8b':d=gzip.decompress(d)
open(o,'wb').write(d);print(len(m),len(d))

import json,sys,re,base64,gzip,glob,os
n,o=int(sys.argv[1]),sys.argv[2];P={}
for f in sorted(glob.glob('/tmp/claude-tool-results/*/*javascript_tool*.txt'),key=os.path.getmtime,reverse=True):
    try:s=''.join(x.get('text','') for x in json.loads(open(f).read()))
    except Exception:continue
    m=re.search(r'@(\d+)@([A-Za-z0-9+/=]+)@',s)
    if m and int(m[1]) not in P and len(P)<n:P[int(m[1])]=m[2]
d=gzip.decompress(base64.b64decode((lambda t:t+'='*(-len(t)%4))(''.join(P[i] for i in range(n)).rstrip('='))));open(o,'wb').write(d);print(len(d))

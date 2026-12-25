# o.py puerto captura 'js'
import socket,json,sys
js=sys.argv[3] if len(sys.argv)>3 else '';d=json.dumps({'js':js,'f':sys.argv[2] if sys.argv[2]!='-' else ''}).encode();s=socket.create_connection(('127.0.0.1',int(sys.argv[1])),timeout=900);s.sendall(str(len(d)).encode()+b'\n'+d);b=b''
while 1:
    x=s.recv(65536)
    if not x: break
    b+=x
r=json.loads(b);print(r['s'],'s',json.dumps(r['r'],ensure_ascii=False)[:3000])
for x in r['log'][:9]: print(x[:1500])

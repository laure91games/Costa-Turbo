# trazado provisional → c_bur.json (Catmull-Rom centrípeta como en el juego)
import json,sys,subprocess
P=json.load(open('bur/P.json'))
js='''import * as T from "three";import fs from "fs";const P=%s;const cv=new T.CatmullRomCurve3(P.map(p=>new T.Vector3(p[0],0,p[1])),true,"centripetal"),x=[],z=[];for(let i=0;i<640;i++){const p=cv.getPointAt(i/640);x.push(p.x);z.push(p.z)}fs.writeFileSync("/home/claude/geo/c_bur.json",JSON.stringify({x,z,len:cv.getLength()}));console.log("vuelta",cv.getLength())'''%json.dumps(P)
open('/home/claude/pc/_c.mjs','w').write(js);print(subprocess.run(['node','_c.mjs'],cwd='/home/claude/pc',capture_output=True,text=True))

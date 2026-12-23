import asyncio,sys,json;from test import run
k=int(sys.argv[1]);V=json.loads(sys.argv[2]);pre=sys.argv[3] if len(sys.argv)>3 else 'v'
S=[]
for n,p,t,f in V:
    S.append((f'{pre}{k}{n}',f"document.body.classList.add('nohud');document.getElementById('home').style.display='none';document.getElementById('fps').hidden=true;d.me.m.g.visible=false;d.crafts[1].m.g.visible=false;for(let i=0;i<4;i++)d.sim(1/60);const c=d.cam();c.up.set(0,1,0);c.position.set({p[0]},{p[1]},{p[2]});c.fov={f};c.updateProjectionMatrix();c.lookAt({t[0]},{t[1]},{t[2]});c.updateMatrixWorld();return 1"))
asyncio.run(run(S,1600,900,cond=k))

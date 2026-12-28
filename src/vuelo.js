// Vuelo de presentación: vista general del recorrido, los sitios más reconocibles y bajada hasta la moto
import * as THREE from 'three';
import {course,clamp,lerp} from './world.js';
// toma: d y h, de dónde sale y a dónde llega la cámara; m y n, a dónde mira al principio y al final; f, campo de visión; s, segundos; t, rótulo
const TOMAS={
 calas:[{d:[150,410,-560],h:[40,400,-570],m:[92,0,42],f:46,s:2.4},
  {d:[150,15,285],h:[40,13,300],m:[60,22,420],n:[-10,24,430],f:48,s:2.4,t:'El pueblo'},
  {d:[62,26,-128],h:[70,18,-226],m:[185,44,-218],f:50,s:2.4,t:'El faro'}],
 nerja:[{d:[-330,640,-620],h:[-400,620,-560],m:[-95,0,110],f:52,s:2.5},
  {d:[372,17,-150],h:[215,15,-112],m:[285,14,0],n:[262,14,0],f:44,s:2.5,t:'Balcón de Europa'},
  {d:[-52,17,128],h:[18,13,152],m:[8,8,236],n:[64,17,232],f:50,s:3,t:'Playa Carabeo y Carabeo 60'},
  {d:[-330,30,470],h:[-455,20,585],m:[-560,6,720],n:[-590,6,744],f:48,s:2.5,t:'Burriana y el Ayo'}],
 sevilla:[{d:[-395,560,-640],h:[-345,560,-670],m:[-60,0,60],f:54,s:2.4},
  {d:[165,15,265],h:[225,12,325],m:[309,9,429],f:50,s:2.4,t:'Puente de Triana'},
  {d:[150,22,205],h:[60,19,110],m:[-60,16,380],n:[-150,20,380],f:46,s:2.4,t:'La Maestranza y la Giralda'},
  {d:[-70,13,40],h:[-138,15,-46],m:[-225,18,-12],f:46,s:2.4,t:'Torre del Oro'}],
 malaga:[{d:[470,600,-840],h:[510,590,-740],m:[-85,0,-260],f:52,s:2.4},
  {d:[-130,16,110],h:[-215,13,190],m:[-352,12,316],f:46,s:2.4,t:'El Pompidou y el Muelle Uno'},
  {d:[-58,16,-62],h:[-92,14,-150],m:[-201,19,-192],f:44,s:2.4,t:'La Farola'},
  {d:[110,26,-760],h:[10,20,-690],m:[-150,26,-850],n:[-186,26,-856],f:50,s:2.4,t:'El puerto'}],
 umbria:[{d:[-560,640,-1250],h:[-470,620,-1230],m:[-310,0,-300],f:52,s:2.5},
  {d:[-440,15,170],h:[-405,12,60],m:[-250,4,60],n:[-170,4,190],f:50,s:2.5,t:'Playa de la Ría'},
  {d:[-640,24,-620],h:[-540,16,-700],m:[-430,4,-560],n:[-416,7,-588],f:48,s:2.5,t:'El espigón'},
  {d:[60,16,-440],h:[-90,12,-410],m:[-40,5,-280],n:[-190,5,-330],f:50,s:2.5,t:'Playa de Punta Umbría'}],
 burriana:[{d:[-700,560,-1010],h:[-740,540,-940],m:[-165,0,40],f:52,s:2.5},
  {d:[-70,17,-60],h:[10,13,-120],m:[150,9,-200],n:[186,10,-226],f:50,s:2.6,t:'El escenario grande'},
  {d:[-230,20,60],h:[-120,24,170],m:[60,20,250],n:[104,28,330],f:52,s:2.5,t:'La noria y el camping'},
  {d:[-330,18,250],h:[-420,16,300],m:[-430,4,370],n:[-300,5,430],f:50,s:2.5,t:'El espigón'}],
 santander:[{d:[-520,600,-900],h:[-450,580,-880],m:[-90,0,0],f:54,s:2.5},
  {d:[250,22,-238],h:[120,16,-222],m:[60,8,-80],n:[-60,10,-60],f:52,s:2.6,t:'Playas de la Magdalena y Bikini'},
  {d:[-330,34,120],h:[-262,44,180],m:[-128,46,64],f:46,s:2.7,t:'Palacio de la Magdalena'},
  {d:[-430,20,-250],h:[-380,16,-210],m:[-287,18,-158],f:46,s:2.3,t:'Faro de la Cerda'}],
 donostia:[{d:[250,640,980],h:[180,620,960],m:[-180,0,-60],f:54,s:2.5},
  {d:[-330,16,-350],h:[-470,14,-330],m:[-520,6,-520],n:[-700,8,-330],f:54,s:2.7,t:'Playa de la Concha'},
  {d:[-640,24,-30],h:[-690,20,-20],m:[-812,18,68],f:48,s:2.4,t:'El ayuntamiento'},
  {d:[-120,30,230],h:[-150,34,330],m:[-593,120,398],n:[-560,118,390],f:46,s:2.4,t:'Monte Urgull'}],
 vigo:[{d:[-330,800,-1010],h:[-230,780,-1040],m:[10,0,20],f:55,s:2.5},
  {d:[-300,20,560],h:[-390,26,600],m:[-566,52,620],n:[-590,60,700],f:56,s:2.7,t:'Puente de Rande'},
  {d:[250,30,-60],h:[330,42,-90],m:[470,96,-640],f:42,s:2.5,t:'Monte de A Guía'},
  {d:[-10,12,372],h:[70,16,338],m:[600,16,170],n:[1200,40,-40],f:44,s:3,t:'Las bateas y, al fondo, las Cíes'}],
 bilbao:[{d:[660,780,-800],h:[560,760,-850],m:[10,0,-10],f:54,s:2.5},
  {d:[-606,7,-600],h:[-622,6,-655],m:[-630,18,-740],n:[-590,30,-735],f:56,s:2.4,t:'Zubizuri y las torres Isozaki'},
  {d:[-400,13,-128],h:[-505,9,-232],m:[-440,20,-345],n:[-540,22,-385],f:54,s:3,t:'Museo Guggenheim y puente de La Salve'},
  {d:[500,15,196],h:[430,12,142],m:[320,26,60],n:[280,30,49],f:52,s:2.5,t:'La grúa Carola'},
  {d:[560,10,256],h:[604,7,340],m:[652,26,448],f:58,s:2.6,t:'Puente Colgante'}],
 madrid:[{d:[820,760,-640],h:[740,740,-720],m:[-60,0,-60],f:55,s:2.5},
  {d:[478,14,560],h:[440,20,440],m:[100,62,740],n:[50,68,620],f:44,s:2.8,t:'Palacio Real y la Almudena'},
  {d:[330,10,60],h:[352,8,150],m:[378,9,256],f:54,s:2.3,t:'Puente de Segovia'},
  {d:[-62,9,-706],h:[-158,60,-752],m:[-196,17,-642],n:[-240,9,-604],f:56,s:3.4,t:'Vicente Calderón'},
  {d:[-470,12,-690],h:[-540,9,-668],m:[-620,12,-638],f:52,s:2.4,t:'Puente de Toledo'}]};
// lo que se señala en la vista general: [nombre, x, altura, z]
const SITIOS={calas:[['El faro',185,66,-218],['El pueblo',60,30,428],['El paso estrecho',-140,4,160],['El farallón',65,9,-125]],
 nerja:[['Balcón de Europa',258,18,-10],['Playa Carabeo',12,5,222],['Carabeo 60',64,30,232],['El Cototo',-100,9,221],['Carabeillo',-150,5,362],['Playa de Burriana',-420,4,545],['El Ayo',-590,8,744]],
 sevilla:[['Puente de Triana',309,12,429],['La Maestranza',-42,16,382],['Torre del Oro',-225,36,-12],['Puente de San Telmo',-220,12,-188],['La Giralda',-558,98,407]],
 malaga:[['El Pompidou',-366,12,329],['Muelle Uno',-215,8,30],['La Farola',-201,34,-192],['El crucero',-186,44,-856],['La catedral',284,80,492]],
 umbria:[['Playa de la Ría',-262,6,70],['Puerto deportivo',-190,9,330],['Torre Almenara',335,23,505],['El espigón',-472,6,-246],['Playa de Punta Umbría',235,6,-190],['Isla de Saltés',-770,5,-60]],
 burriana:[['Escenario grande',186,26,-228],['Escenario de la playa',118,16,62],['La noria',104,58,330],['El espigón',-330,5,415],['Far Negre',-92,10,-491],['El puerto',560,8,-330]],
 santander:[['Palacio de la Magdalena',-128,62,64],['Playa de la Magdalena',190,6,-52],['Bikini',-70,6,-150],['Isla de la Torre',222,14,-326],['Faro de la Cerda',-287,26,-158],['El Camello',470,6,110],['El Sardinero',960,26,330],['Isla de Mouro',-787,36,432]],
 donostia:[['La Concha',-560,8,-440],['Ondarreta',250,8,-400],['Palacio de Miramar',48,42,-588],['Monte Igueldo',828,205,54],['Isla de Santa Clara',100,54,85],['Monte Urgull',-593,152,398],['El ayuntamiento',-812,42,68],['El puerto',-530,10,190]],
 vigo:[['Puente de Rande',-566,108,620],['Las bateas',280,6,330],['Monte de A Guía',470,150,-640],['Marina Dávila',770,10,-500],['Astilleros de Teis',-330,34,-400],['Playa de Rande',-392,6,34],['Hacia las islas Cíes',900,10,170],['Domaio',30,12,800]],
 bilbao:[['Zubizuri',-640,26,-727],['Museo Guggenheim',-447,52,-338],['Torre Iberdrola',-186,178,-214],['Puente de Deusto',-177,36,-27],['Palacio Euskalduna',135,50,-60],['San Mamés',548,66,-45],['La Carola',280,66,49],['Zorrozaurre',60,16,136],['Puente Colgante',652,64,448]],
 madrid:[['Palacio Real',114,100,804],['La Almudena',29,132,547],['Puente del Rey',487,14,667],['Puente de Segovia',379,16,256],['San Francisco el Grande',-292,126,225],['Vicente Calderón',-238,44,-612],['La M-30 inundada',-185,6,-668],['Puente de Toledo',-620,24,-638]]};
const FIN=3.1,A=new THREE.Vector3(),B=new THREE.Vector3(),Q=new THREE.Quaternion(),suave=t=>t*t*(3-2*t);
export class Vuelo{
 constructor(k,U,esc,quieto){this.T=quieto?TOMAS[k].slice(0,1):TOMAS[k];this.quieto=quieto;this.k=k;this.i=-1;this.t=0;this.ya=0;
  // el trazado, pintado sobre el agua con flechas que avanzan
  const N=course.N,p=[],u=[],nl=[],ix=[];for(let i=0;i<=N;i++){const j=i%N;for(const s of[1,-1])p.push(course.x[j],1.5,course.z[j]),nl.push(-course.tz[j]*s,course.tx[j]*s),u.push(s,i/N*course.len);if(i<N){const a=i*2;ix.push(a,a+2,a+1,a+1,a+2,a+3)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setAttribute('nl',new THREE.Float32BufferAttribute(nl,2));g.setIndex(ix);
  this.u={time:U.time,a:{value:0},ex:{value:1}};this.g=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:this.u,transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:'attribute vec2 nl;varying vec2 vU;varying float vD;void main(){vU=uv;vec4 q=viewMatrix*vec4(position,1.);vD=-q.z;float w=clamp(vD*.0062,2.4,9.);vU.y=uv.y;gl_Position=projectionMatrix*viewMatrix*vec4(position.x+nl.x*w,position.y,position.z+nl.y*w,1.);}',
   fragmentShader:'uniform float time,a,ex;varying vec2 vU;varying float vD;void main(){float w=fwidth(vU.x),b=smoothstep(1.,1.-max(w*1.5,.12),abs(vU.x)),k=vD>330.?60.:20.,f=fract((vU.y+abs(vU.x)*k*.2-time*k*1.7)/k),e=fwidth(vU.y/k),c=smoothstep(0.,e+.04,f)*smoothstep(.62+e,.58,f);c=mix(c,.6,smoothstep(.25,.6,e));float o=a*b*(.30+.62*c)*smoothstep(12.,60.,vD);gl_FragColor=vec4(mix(vec3(1.,.13,.02),vec3(1.,.93,.86),c*.55)*ex,o);}'}));this.g.renderOrder=60;this.g.frustumCulled=false;this.esc=esc;esc.add(this.g)}
 get ultima(){return this.i>=this.T.length}
 // la vista general espera a que se pulse algo
 get espera(){return this.i===0&&!this.ya}
 sigue(){this.ya=1;this.t=99}
 // avanza; devuelve 'corte' al cambiar de toma, 'fin' al acabar
 paso(dt){this.t+=dt;if(this.espera)return'';const L=this.i<0?0:this.ultima?FIN:this.T[this.i].s;if(this.t<L)return'';if(this.ultima)return'fin';this.t=this.i<=0?0:this.t-L;this.i++;return'corte'}
 // coloca la cámara en las tomas de paisaje
 pose(cam){if(!this.i&&cam.aspect<.95){this.alta(cam);return}const q=this.T[this.i],t=this.i?this.t/q.s:this.quieto?.5:.5-.5*Math.cos(this.t*.16);cam.position.fromArray(q.d).lerp(A.fromArray(q.h),t);B.fromArray(q.m);if(q.n)B.lerp(A.fromArray(q.n),t);cam.up.set(0,1,0);cam.fov=q.f*(cam.aspect<1.2?1.35:1)-1.5*t;cam.lookAt(B);cam.updateProjectionMatrix();this.u.a.value=this.i?.85:1.5}
 // móvil en vertical: la vista general se gira para que el circuito quepa a lo alto
 alta(cam){if(this.asp!==cam.aspect){this.asp=cam.aspect;const P=[];let x=0,z=0,a=0,b=0,c=0;for(let i=0;i<course.N;i+=8)P.push([course.x[i],0,course.z[i]]);for(const q of P){x+=q[0]/P.length;z+=q[2]/P.length}for(const[X,,Z]of P){a+=(X-x)**2;b+=(X-x)*(Z-z);c+=(Z-z)**2}let g=.5*Math.atan2(2*b,a-c),ux=Math.cos(g),uz=Math.sin(g);const q=this.T[0];if(ux*(q.m[0]-q.d[0])+uz*(q.m[2]-q.d[2])<0){ux=-ux;uz=-uz}for(const e of SITIOS[this.k])P.push([e[1],e[2],e[3]]);let D=900;const pi=.95,C=Math.cos(pi),S=Math.sin(pi);cam.fov=50;cam.up.set(0,1,0);cam.updateProjectionMatrix();const T=Math.tan(cam.fov*Math.PI/360);
  for(let k=0;k<14;k++){cam.position.set(x-ux*C*D,S*D,z-uz*C*D);cam.lookAt(x,0,z);cam.updateMatrixWorld();cam.matrixWorldInverse.copy(cam.matrixWorld).invert();let l=9,r=-9,d=9,u=-9;for(const p of P){A.fromArray(p).project(cam);l=Math.min(l,A.x);r=Math.max(r,A.x);d=Math.min(d,A.y);u=Math.max(u,A.y)}const cx=(l+r)/2,cy=(d+u)/2+.04,f=cy*T*D/S;x+=-uz*cx*T*cam.aspect*D+ux*f;z+=ux*cx*T*cam.aspect*D+uz*f;D*=Math.max((r-l)/2/.80,(u-d)/2/.66)**.85}this.al=[x,z,ux,uz,D,C,S]}
  const[x,z,ux,uz,D,C,S]=this.al,w=this.quieto?0:.035*Math.sin(this.t*.3),c=Math.cos(w),n=Math.sin(w),X=ux*c-uz*n,Z=uz*c+ux*n;cam.up.set(0,1,0);cam.fov=50;cam.position.set(x-X*C*D,S*D,z-Z*C*D);cam.lookAt(x,0,z);cam.updateProjectionMatrix();this.u.a.value=1.5}
 // última toma: de lo alto de la salida a la cámara del juego, que ya está puesta en cam
 baja(cam,c){const t=suave(clamp(this.t/FIN)),s=Math.sin(c.yaw),k=Math.cos(c.yaw),f=cam.fov;Q.copy(cam.quaternion);B.copy(cam.position);
  const P=cam.position.set(c.p.x-s*95+k*38,58,c.p.z-k*95-s*38);cam.up.set(0,1,0);cam.lookAt(c.p.x+s*45,0,c.p.z+k*45);cam.quaternion.slerp(Q,suave(clamp(t*1.12)));
  const e=t;P.set(lerp(P.x,B.x,e),lerp(P.y,B.y,1-Math.pow(1-e,1.35)),lerp(P.z,B.z,e));cam.fov=lerp(46,f,t);cam.updateProjectionMatrix();cam.fov=f;this.u.a.value=.85*(1-t)}
 // rótulos de la vista general: salida, sitios y elementos del circuito, colocados sobre la imagen sin pisarse
 marca(caja){const N=course.N,g=course.gates[0],P=[];const pon=(c,x,y,z,t='')=>{const e=document.createElement('div');e.className='pi '+c;if(t){const b=document.createElement('b');b.textContent=t;e.append(b)}caja.append(e);P.push({e,p:new THREE.Vector3(x,y,z),t,a:0})};caja.replaceChildren();for(const q of course.rampas)pon('ra',q.x,2,q.z);for(const q of course.atajos)if(q.arco){const j=q.x.length>>1;pon('at',q.x[j],3,q.z[j],'Atajo')}pon('sa',g.x,9,g.z,'Salida');for(const[t,x,y,z]of SITIOS[this.k])pon('si',x,y,z,t);this.P=P}
 rotulos(cam,w,h){if(!this.P)return;if(this.pw!==w+'x'+h){this.pw=w+'x'+h;this.pl=0}const v=A,L=this.P,S=L.map(q=>{v.copy(q.p).project(cam);return[(v.x*.5+.5)*w,(.5-v.y*.5)*h]});if(!this.pl){this.pl=1;const C=L.map((q,i)=>[S[i][0]-13,S[i][1]-13,26,26]);const K=L.map((q,i)=>i).filter(i=>L[i].t).sort((a,b)=>S[a][1]-S[b][1]);for(const i of K){const q=L[i],W=q.e.firstChild.offsetWidth+14,H=q.e.firstChild.offsetHeight+4;const a0=q.e.className.includes('si')?h*.055:h*.035,libre=(x,y)=>!C.some((c,j)=>j!==i&&x<c[0]+c[2]&&x+W>c[0]&&y<c[1]+c[3]&&y+H>c[1]),V=[[0,a0],[0,a0+H*.6],[0,a0+H*1.2],[W*.5+16,-H*.5],[-W*.5-16,-H*.5],[0,-H-14],[0,a0+H*2],[0,a0+H*3]],D=V.map(([d,b])=>[clamp(d,6+W/2-S[i][0],w-6-W/2-S[i][0]),b,d]).filter(([d,b,o])=>!o||d===o),[dx,a]=D.find(([d,b])=>libre(S[i][0]+d-W/2,S[i][1]-b-H))||D[0];C.push([S[i][0]+dx-W/2,S[i][1]-a-H,W,H]);q.e.style.setProperty('--x',dx.toFixed(0)+'px');q.e.classList.toggle('sin',a<0);q.e.style.setProperty('--a',a.toFixed(0)+'px')}}L.forEach((q,i)=>{q.e.style.transform=`translate(${S[i][0].toFixed(1)}px,${S[i][1].toFixed(1)}px)`})}
 quita(){this.esc.remove(this.g);this.g.geometry.dispose();this.g.material.dispose()}
}

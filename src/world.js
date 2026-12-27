// Circuito, relieve (precalculado con erosión), rocas escaneadas y olas
import * as THREE from 'three';
import {MOVIL} from './disp.js';
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,t)=>a+(b-a)*t;
export const sstep=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
export function rng(s){return()=>(s=(s*16807)%2147483647)/2147483647}
// las fases: una por lugar, con su recorrido, su tiempo fijo y sus elementos. id: fila de la clasificación (si cambia el recorrido o el reloj, hace falta una fila nueva)
// P trazado · laps vueltas de la carrera · ng puertas de la carrera · g, t0, oro, plata y s: puertas, segundos al salir, medallas y semilla del contrarreloj
// rampas: [x,z] (y su rumbo, si no es el de la trazada, y su media anchura) · vallas: barreras de flotadores [x1,z1,x2,z2], que se rodean o se saltan por su rampa · atajos: pasos alternativos que se saltan un trozo; con arco si llevan cartel
export const PRUEBA=[
 {id:18,n:'Las calas',m:'calas',c:'amanecer',laps:3,ng:13,g:20,t0:10,oro:17,plata:10,s:77,
  P:[[-30,303],[20,309],[90,312],[180,300],[262,244],[308,170],[322,95],[326,32],[288,-32],[215,-58],[150,-76],[106,-122],[70,-165],[22,-152],[-2,-106],[-50,-66],[-100,-30],[-131,20],[-135,70],[-134,105],[-139,140],[-142,176],[-130,218],[-95,268]],
  rampas:[[62,-91],[313,148],[233,-46]],vallas:[[64,-113,63,-96],[61,-86,60,-52]],
  atajos:[{arco:1,P:[[150,-76],[108,-86],[62,-91],[28,-98],[-2,-106]]}]},
 {id:19,n:'Nerja',m:'nerja',c:'manana',laps:2,ng:18,g:26,t0:28,oro:25,plata:14,s:601,
  P:[[455,-215],[410,-140],[345,-114],[285,-126],[225,-98],[180,-38],[150,2],[95,-6],[42,10],[16,64],[8,122],[-26,170],[-98,182],[-165,200],[-212,244],[-226,300],[-262,356],[-325,372],[-390,405],[-442,468],[-510,514],[-580,544],[-624,520],[-618,470],[-565,436],[-500,395],[-452,332],[-385,300],[-328,248],[-298,182],[-235,150],[-165,112],[-128,45],[-70,8],[-10,-38],[20,-100],[80,-138],[140,-185],[200,-232],[275,-245],[345,-272],[425,-268]],
  rampas:[[84,78],[-399,414],[-238,155],[118,-166]],vallas:[[100,112,90,86],[80,71,72,48]],
  atajos:[{arco:1,P:[[150,2],[116,40],[84,78],[50,118],[14,148],[-26,170]]}]},
 {id:20,n:'Sevilla',m:'sevilla',c:'atardecer',laps:2,ng:14,g:20,t0:22,oro:17,plata:9,s:709,
  P:[[332,392],[261.7,333.8],[207.2,289.9],[148.9,267.6],[125.9,214.3],[103.2,161.4],[45.3,133],[1.9,82.8],[-18.3,24.7],[-67.7,-4.7],[-118.2,-35.5],[-138.1,-92.9],[-163.8,-141.6],[-196,-246],[-240,-270],[-282,-238],[-208.4,-114.9],[-156.6,-32.3],[-138.9,30.6],[-87.6,61.5],[-36.5,91.6],[-13.4,150.8],[45.9,212.9],[73.4,270.4],[130.5,293],[187.4,313.9],[221.2,366.4],[280.6,428.1],[310,476],[352,488],[374,452]],
  rampas:[[164.5,252,-0.722,-0.692],[86.1,176.8,-0.722,-0.692],[-36,39.3,-0.592,-0.806],[-100.7,-48.8,-0.592,-0.806],[-120.6,16.7,0.596,0.803],[-54.1,106.4,0.596,0.803],[90.2,254.6,0.731,0.682],[171.2,330.2,0.731,0.682]],vallas:[[188.5,228,167.3,249.2],[161.7,254.8,156.7,259.8],[67.5,193.5,83.1,179.4],[89,174.2,94.3,169.4],[-55.4,55.1,-39.1,41.8],[-33,36.8,-27.5,32.3],[-78,-66.1,-97.5,-51.2],[-103.8,-46.4,-109.4,-42.1],[-100.7,1.5,-117.4,14.3],[-123.7,19.1,-129.3,23.3],[-74.7,123.8,-57.1,108.9],[-51.1,103.8,-45.7,99.3],[108.4,237.4,93.1,251.9],[87.3,257.3,82.2,262.1],[144.7,356.7,168.4,333],[174,327.4,179,322.4]],
  atajos:[{P:[[209.2,294.9],[189,275.5],[164.5,252],[125.3,214.4],[86.1,176.8],[64.4,156],[43.3,132.2]]},{P:[[0.7,89.3],[-15.9,66.7],[-36,39.3],[-68.4,-4.8],[-100.7,-48.8],[-118.5,-73],[-133.6,-97.9]]},{P:[[-157.5,-33.1],[-140.8,-10.6],[-120.6,16.7],[-87.4,61.6],[-54.1,106.4],[-36.2,130.5],[-10.9,151.4]]},{P:[[44.9,212.3],[65.3,231.4],[90.2,254.6],[130.7,292.4],[171.2,330.2],[193.1,350.7],[221.8,368.9]]}]},
 {id:21,n:'Málaga',m:'malaga',c:'temporal',laps:2,ng:15,g:22,t0:12,oro:27,plata:18,s:811,
  P:[[-20,100],[-95,150],[-168,190],[-226,190],[-240,143],[-203,75],[-158,-15],[-112,-95],[-55,-160],[-28,-228],[-60,-295],[-112,-352],[-110,-420],[-90,-480],[-125,-545],[-140,-620],[-108,-682],[-40,-700],[22,-668],[40,-608],[12,-548],[-22,-492],[-18,-430],[5,-372],[60,-335],[106,-272],[92,-212],[45,-168],[16,-90],[36,-10],[22,55]],
  rampas:[[17,-236],[-182,32],[22,-562]],vallas:[[34,-233.5,20.9,-235.4],[13.1,-236.6,-7,-239.6]],
  atajos:[{arco:1,P:[[-13,-412],[-6,-372],[1,-330],[9,-284],[17,-236],[27,-190],[38,-160],[40,-135]]}]},
 {id:22,n:'Punta Umbría',m:'umbria',c:'manana',laps:2,ng:19,g:26,t0:26,oro:19,plata:10,s:907,
  P:[[-374,84],[-362,16],[-376,-48],[-430,-92],[-490,-146],[-545,-222],[-590,-310],[-607,-400],[-596,-490],[-556,-575],[-500,-636],[-432,-662],[-372,-640],[-333,-576],[-290,-512],[-215,-476],[-140,-428],[-55,-412],[18,-388],[70,-400],[86,-444],[56,-486],[-12,-498],[-78,-540],[-150,-552],[-212,-612],[-262,-698],[-346,-754],[-446,-764],[-534,-724],[-592,-652],[-650,-574],[-684,-470],[-668,-368],[-618,-290],[-588,-214],[-606,-132],[-576,-54],[-540,12],[-528,82],[-484,134],[-420,138]],
  rampas:[[-481.6,-545.05,.985,.172],[-560,-248],[-92,-420],[-243,-668],[-592,-196]],vallas:[],
  atajos:[{arco:1,v:21,P:[[-603,-452],[-598,-490],[-577,-524],[-538,-542],[-481.6,-545.05],[-440,-538],[-392,-525],[-340,-511],[-296,-513],[-262,-500]]}]},
 {id:23,n:'Burriana',m:'burriana',c:'anochecer',laps:2,ng:22,g:26,t0:24,oro:17,plata:11,s:1013,
  P:[[-22,-408],[24,-390],[51,-345],[63,-287],[56,-227],[35,-160],[9,-90],[-17,-19],[-47,56],[-85,136],[-135,211],[-200,270],[-282,303],[-362,308],[-436,282],[-498,266],[-548,292],[-566,346],[-554,402],[-566,460],[-614,492],[-664,466],[-676,402],[-650,326],[-600,256],[-532,200],[-452,154],[-370,120],[-296,78],[-250,20],[-248,-48],[-276,-112],[-282,-178],[-246,-238],[-190,-282],[-150,-338],[-112,-388],[-68,-412]],
  rampas:[[-421.5,353.7,-0.463,0.886,4.4],[47.6,-196.8,null,null,4.6],[16.9,-111.1,null,null,4.6],[-14.4,-25.7,null,null,4.6],[-77.2,125.9,null,null,3.4],[-564.1,365.3,null,null,3.1],[-643.7,316.4,null,null,3.6],[-533.0,197.0,null,null,3.1],[-448.3,155.6,null,null,3.1],[-343.2,107.0,null,null,3.6],[-254.1,-65.8,null,null,3.4],[-190.0,-282.0,null,null,4.2]],vallas:[],
  atajos:[{arco:1,v:24,lim:262,k:.44,P:[[-200,270],[-280,284],[-352,279],[-396,304],[-421.5,353.7],[-436,382],[-462,420],[-505,456],[-560,482],[-614,492]]}]},
 {id:24,n:'Santander',m:'santander',c:'claros',laps:2,ng:20,g:28,t0:36,oro:21,plata:12,s:1117,
  P:[[320,-200],[275,-165],[215,-150],[140,-158],[75,-198],[30,-240],[-25,-240],[-80,-262],[-140,-292],[-215,-290],[-290,-250],[-355,-185],[-385,-105],[-370,-20],[-318,50],[-292,120],[-250,185],[-190,250],[-150,318],[-80,345],[0,330],[75,322],[135,338],[165,385],[130,430],[55,438],[-30,418],[-120,425],[-205,462],[-300,470],[-385,445],[-455,405],[-505,345],[-520,275],[-512,195],[-505,110],[-480,15],[-500,-95],[-478,-190],[-410,-270],[-330,-345],[-235,-395],[-130,-440],[-20,-455],[80,-438],[170,-405],[260,-398],[322,-376],[343,-325],[340,-262]],
  rampas:[[-452,290],[-133,-290],[-293,122],[12,326],[-505,112],[-380,-301],[-183,-418],[262,-398]],vallas:[],
  atajos:[{arco:1,P:[[-300,470],[-372,425],[-425,362],[-452,290],[-470,215],[-488,150],[-505,110]]}]},
 {id:25,n:'San Sebastián',m:'donostia',c:'tarde',laps:2,ng:19,g:27,t0:38,oro:20,plata:11,s:1213,
  P:[[-420,-400],[-335,-440],[-240,-452],[-150,-425],[-80,-370],[0,-350],[80,-365],[160,-345],[250,-290],[340,-225],[400,-150],[425,-65],[410,25],[440,110],[490,185],[515,262],[475,325],[395,330],[325,285],[250,240],[165,232],[85,268],[10,330],[-60,345],[-120,392],[-168,455],[-225,482],[-262,452],[-228,402],[-182,352],[-140,290],[-130,215],[-170,140],[-245,95],[-330,80],[-405,50],[-470,72],[-530,98],[-588,82],[-635,30],[-682,-50],[-712,-135],[-700,-225],[-645,-295],[-570,-335],[-495,-362]],
  rampas:[[-428,-2],[285,-267],[425,-61],[447,122],[355,312],[100,259],[-217,391],[-556,-341],[-424,-400]],vallas:[],
  atajos:[{arco:1,P:[[-245,95],[-315,42],[-390,6],[-465,-8],[-545,-16],[-615,-26],[-682,-50]]}]},
 {id:26,n:'Ría de Vigo',m:'vigo',c:'poniente',laps:2,ng:20,g:28,t0:36,oro:21,plata:12,s:1301,
  P:[[-200,418],[-110,385],[-10,350],[90,315],[180,268],[262,232],[340,262],[420,268],[500,214],[576,160],[634,92],[656,10],[634,-76],[574,-148],[494,-184],[416,-196],[340,-222],[262,-228],[190,-200],[130,-150],[86,-110],[36,-102],[-4,-140],[-24,-206],[-64,-252],[-128,-244],[-184,-206],[-226,-150],[-214,-80],[-206,-16],[-256,36],[-322,88],[-366,160],[-402,240],[-448,318],[-508,372],[-585,398],[-660,378],[-726,342],[-788,392],[-822,462],[-846,540],[-820,616],[-752,656],[-672,644],[-600,610],[-520,582],[-436,556],[-356,520],[-280,468]],
  rampas:[[114,-197],[121,302],[467,238],[476,-188],[-240,25],[-385,197],[-653,381],[-644,632],[-316,491]],vallas:[],
  atajos:[{arco:1,v:21,P:[[262,-228],[226,-232],[188,-226],[150,-212],[112,-196.5],[76,-184],[36,-180],[0,-194],[-24,-206]]}]},
 {id:27,n:'Ría de Bilbao',m:'bilbao',c:'noche',laps:2,ng:21,g:30,t0:62,oro:23,plata:13,s:1409,
  P:[[-476.6,-170.3],[-439.8,-144.6],[-403.1,-119.8],[-367.9,-93.2],[-332.0,-65.2],[-295.3,-38.4],[-257.6,-12.3],[-217.8,12.0],[-176.6,32.5],[-134.7,49.7],[-91.7,62.9],[-47.7,72.1],[-3.5,77.6],[40.1,82.5],[84.2,87.7],[123.6,97.0],[163.8,117.7],[211.1,127.6],[248.4,140.4],[286.7,160.6],[322.9,180.9],[357.4,203.9],[410.8,223.9],[448.6,226.1],[475.2,238.5],[505.8,266.3],[536.9,297.1],[563.0,330.3],[584.4,368.4],[603.6,408.6],[622.0,448.8],[655.9,506.0],[679.2,516.4],[699.0,508.3],[705.0,484.4],[680.8,441.3],[662.2,401.0],[643.3,361.1],[620.4,324.6],[592.5,287.0],[560.1,253.5],[558.6,252.1],[540.8,238.1],[522.3,224.5],[514.8,199.0],[505.1,165.4],[480.2,136.3],[447.6,127.8],[424.7,139.0],[406.1,154.5],[383.6,158.3],[364.6,146.9],[350.2,123.6],[335.8,96.2],[314.2,87.5],[292.0,82.9],[268.4,79.2],[242.2,75.9],[215.8,76.9],[194.7,80.8],[178.6,78.7],[175.9,76.6],[140.3,50.6],[91.6,41.3],[47.7,36.2],[3.6,29.4],[-39.3,20.7],[-81.0,7.9],[-121.6,-8.2],[-161.0,-26.8],[-200.0,-43.0],[-237.5,-60.0],[-273.7,-80.5],[-307.4,-104.4],[-338.4,-131.7],[-375.0,-157.2],[-411.5,-182.4],[-446.1,-209.3],[-479.0,-239.2],[-511.5,-269.3],[-537.5,-301.2],[-558.6,-337.1],[-575.4,-371.4],[-587.0,-408.1],[-596.3,-448.0],[-604.6,-488.9],[-611.2,-529.8],[-617.0,-572.4],[-619.8,-616.5],[-617.2,-660.6],[-613.2,-705.0],[-612.6,-739.1],[-626.8,-759.8],[-647.8,-763.8],[-665.7,-746.6],[-667.5,-700.5],[-669.8,-657.1],[-668.4,-613.2],[-663.7,-569.1],[-658.7,-524.1],[-652.5,-478.9],[-646.0,-434.3],[-638.8,-389.0],[-627.1,-342.1],[-605.9,-297.6],[-579.3,-258.0],[-544.9,-223.2],[-511.1,-196.7]],
  rampas:[[-37.4,73.6],[80.7,87.1],[335.5,189.5],[519.6,279.4],[638.0,351.8],[46.8,36.1],[-81.9,7.6],[-273.7,-80.5],[-492.0,-250.8],[-606.0,-496.9],[-668.9,-621.2],[-648.5,-450.7],[398,78],[322,41]],vallas:[],
  atajos:[{arco:1,P:[[501,160],[470,130],[440,106],[412,88],[380,65],[330,44],[290,29],[258,21],[228,25],[200,40],[172,51],[136,50]]}]}];
// lugares: ol olas respecto al tiempo elegido, az rumbo del sol, agua, color de los recercados y a qué punto del recorrido mira el menú
export const LUGAR={calas:{n:'Las calas',ol:1,menu:34},
 nerja:{n:'Nerja',orl:2,ex:{manana:1.2},sky:{manana:1.75},sat:{manana:.97},con:{amanecer:1.09},fog:{amanecer:.75},hoja:[.86,.94,.92],ol:.9,menu:138,az:{amanecer:-2.62,manana:-1.0,atardecer:-.42,temporal:-1.6},agua:[1.0,1.18,1.12],tri:['#d9c9a4','#b9c9cf']},
 sevilla:{n:'Sevilla',hoja:[.66,.86,.86],ol:.24,menu:74,rio:1,az:{amanecer:-2.75,manana:-1.9,atardecer:-.30,temporal:-1.6},deep:[.0085,.0125,.0060],scat:[.034,.045,.019],tri:['#d9a035','#a8492f']},
 malaga:{n:'Málaga',hoja:[.72,.88,.86],ol:.40,menu:76,ex:{temporal:1.5},con:{temporal:1.12},sat:{temporal:1.12},fog:{temporal:.5},az:{amanecer:-2.7,manana:-1.9,atardecer:-.4,temporal:-1.6},deep:[.0050,.0200,.0250],scat:[.0170,.0640,.0600],tri:['#e4d6b6','#c98a5a']},
 umbria:{sky:{manana:1.4},n:'Punta Umbría',hoja:[.80,.92,.80],ol:1.12,menu:14,ex:{manana:1.24},sat:{manana:1.05},az:{amanecer:-1.5,manana:-2.35,atardecer:-.6,temporal:-1.6},agua:[1.15,.92,.86],tri:['#d9a24a','#b9c9cf']},
 burriana:{n:'Burriana',fog:{anochecer:.55},hoja:[.82,.92,.80],ol:.80,menu:180,az:{amanecer:-2.7,manana:-1.95,atardecer:.36,temporal:-1.6,anochecer:.42},agua:[1.0,1.05,1.0],tri:['#d9b27a','#b9c9cf']},
 santander:{n:'Santander',orl:2,hoja:[.74,.92,.80],ol:1.10,menu:40,az:{claros:-2.35},agua:[.80,1.05,1.0],tri:['#d9c9a4','#b9c9cf']},
 donostia:{n:'San Sebastián',orl:1.6,hoja:[.76,.92,.80],ol:.72,menu:24,az:{tarde:.30},agua:[.85,1.1,1.02],tri:['#e0cfa6','#c9b48c']},
 vigo:{n:'Ría de Vigo',orl:1.4,hoja:[.74,.90,.74],ol:.62,menu:36,az:{poniente:-.335},agua:[.80,1.02,.92],tri:['#d9cdb4','#b9c4c9']},
 bilbao:{n:'Ría de Bilbao',ol:.30,rio:1,menu:36,deep:[.0045,.0070,.0062],scat:[.014,.020,.015],tri:['#c9b792','#8fa3ad']}};
// en Punta Umbría la ría queda resguardada: menos ola y agua más turbia que en el mar abierto (1 mar, .45 ría)
const RB=[[-588,-416],[-478,-508],[-300,-350],[-100,-150],[500,900]];
export function kRia(x,z){if(lugar!=='umbria')return 1;let b=RB[0][1];for(let i=0;i<4;i++)if(z>RB[i][0])b=lerp(RB[i][1],RB[i+1][1],clamp((z-RB[i][0])/(RB[i+1][0]-RB[i][0])));return x>b?1:lerp(.45,1,sstep(-330,-588,z))}
export const riaGL=()=>lugar!=='umbria'?'':`float kRia(vec2 p){float b=-416.;${[0,1,2,3].map(i=>`b=mix(b,${RB[i+1][1]}.,clamp((p.y-(${RB[i][0]}.))/${RB[i+1][0]-RB[i][0]}.,0.,1.));`).join('')}return p.x>b?1.:mix(1.,.45,smoothstep(-588.,-330.,p.y));}`;
export let lugar='calas';export const setLugar=k=>{lugar=k};
export const START=30;
export const course={k:-1,N:640,x:[],z:[],tx:[],tz:[],len:0,gates:[],rampas:[],vallas:[],atajos:[],zonas:[]};
const curva=(P,c,n)=>{const cv=new THREE.CatmullRomCurve3(P.map(p=>new THREE.Vector3(p[0],0,p[1])),c,'centripetal'),o={x:[],z:[],tx:[],tz:[],len:cv.getLength()};cv.arcLengthDivisions=2000;cv.updateArcLengths();n??=Math.max(8,Math.round(o.len/4));for(let i=0;i<n;i++){const u=i/(c?n:n-1),p=cv.getPointAt(u),t=cv.getTangentAt(u);o.x.push(p.x);o.z.push(p.z);o.tx.push(t.x);o.tz.push(t.z)}return o};
const cerca=(o,x,z)=>{let b=1e9,i=0;o.x.forEach((X,k)=>{const d=(X-x)**2+(o.z[k]-z)**2;if(d<b){b=d;i=k}});return{i,l:(x-o.x[i])*-o.tz[i]+(z-o.z[i])*o.tx[i],x,z,tx:o.tx[i],tz:o.tz[i]}};
const REC=PRUEBA.map(p=>{const N=course.N,o=curva(p.P,true,N),seg=o.len/N;
 // los datos tercero y cuarto, si están, son el rumbo; si no, sigue la trazada
 const A=(p.atajos||[]).map(q=>({...curva(q.P,false),arco:q.arco,v:q.v,lim:q.lim,k:q.k})),pon=L=>L.map(([x,z,dx,dz,W])=>{const q=cerca(o,x,z),w=A.map(a=>cerca(a,x,z)).find(w=>Math.hypot(w.x-x,w.z-z,w.l)<4&&w.i>0);if(w&&Math.abs(q.l)>10)Object.assign(q,{at:1,tx:w.tx,tz:w.tz});if(dz!=null){q.tx=dx;q.tz=dz}if(W)q.W=W;return q});o.rampas=pon(p.rampas);
 o.vallas=p.vallas.map(v=>({...cerca(o,(v[0]+v[2])/2,(v[1]+v[3])/2),v}));
 o.atajos=A.map(r=>{r.a=cerca(o,r.x[0],r.z[0]).i;r.b=cerca(o,r.x.at(-1),r.z.at(-1)).i;r.L=((r.b-r.a)%N+N)%N;return r});
 // zonas sin puertas: de la llegada a una rampa o barrera hasta donde se vuelve a pisar agua
 o.zonas=[...o.rampas.filter(r=>!r.at).map(r=>[r.i-Math.round(24/seg),r.i+Math.round(88/seg)]),...o.atajos.map(q=>[q.b-Math.round(16/seg),q.b+Math.round(38/seg)]),...o.atajos.filter(q=>q.v).map(q=>[q.a,q.a+Math.round((q.lim||132)/seg)]),...o.vallas.filter(v=>Math.abs(v.l)<45&&!(p.atajos?.[0].arco)).map(v=>[v.i-Math.round(24/seg),v.i+Math.round(82/seg)])];
 const fuera=i=>{for(let n=0;n<9;n++){const z=o.zonas.find(([a,b])=>((i-a)%N+N)%N<b-a);if(!z)break;i=((z[1])%N+N)%N}return i};
 o.gates=[];let u=-99;for(let g=0;g<p.ng;g++){const i=g?fuera(Math.round(g/p.ng*N+START)%N):START,a=((i-START)%N+N)%N;if(g&&(a-u<58/seg||N-a<45/seg))continue;u=a;o.gates.push({i,x:o.x[i],z:o.z[i],tx:o.tx[i],tz:o.tz[i],w:g===0?15:11.5})}return o});
export function setCourse(k){const r=REC[k];course.k=k;course.len=r.len;course.li=null;for(const a of['x','z','tx','tz','gates','rampas','vallas','atajos','zonas'])course[a].splice(0,course[a].length,...r[a])}
setCourse(0);
export function nearest(x,z,hint=-1,span=40){let b=1e9,bi=0;const N=course.N;
 if(hint<0){for(let i=0;i<N;i++){const d=(course.x[i]-x)**2+(course.z[i]-z)**2;if(d<b){b=d;bi=i}}}
 else for(let k=-span;k<=span;k++){const i=(hint+k+N)%N,d=(course.x[i]-x)**2+(course.z[i]-z)**2;if(d<b){b=d;bi=i}}
 return [bi,Math.sqrt(b)]}
export const trackDist=(x,z)=>nearest(x,z)[1];
export const S=1844;
export const W={N:2048,M:1024};                       // T: terreno 2048², U: terreno+rocas 1024² (física y agua)
async function inflate(u8){return new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())}
function h16(b,n){const o=new Float32Array(n*n),K=532/65535,m=n*n;for(let j=0,k=0;j<n;j++){let a=0;for(let i=0;i<n;i++,k++){a=(a+(b[k]|b[m+k]<<8))&65535;o[k]=a*K-32}}return o}
export async function loadWorld(buf,meta){const A=meta.arr,get=async n=>{const[o,l,t,s]=A[n],r=await inflate(new Uint8Array(buf,o,l)),C={uint8:Uint8Array,uint16:Uint16Array,int16:Int16Array}[t];return C===Uint8Array?r:new C(r.buffer)};
 const[t,u,ao]=await Promise.all(['T','U','ao'].map(get));W.T=h16(t,W.N);{const f=await get('F'),n=A.F[3][1],h=h16(f,n),[w,z0,d,fk]=meta.far||[18000,836,9000,3];for(let i=0;i<h.length;i++)h[i]=(h[i]+32)*fk-60;if(!meta.far)for(let j=0,o=0;j<n;j++)for(let i=0;i<n;i++,o++){const x=(i/(n-1)-.5)*w,z=j/(n-1)*d,c=sstep(880,1500,Math.abs(x)),f=sstep(0,1500,z-260-240*Math.sin(x/610)-130*Math.sin(x/233+1.7));h[o]=lerp(h[o],lerp(-34,h[o],f),c)} // a los lados del mapa la costa lejana baja al mar en vez de acabar en un muro
 // Nerja y Málaga: los datos no llegan tan al sur y la costa lejana salía como un muro recto; se le da una orilla que baja al mar
 if(lugar==='nerja'||lugar==='malaga'){const z1=lugar==='nerja'?120:340;for(let j=0,o=0;j<n;j++)for(let i=0;i<n;i++,o++){const x=(i/(n-1)-.5)*w,z=z0+j/(n-1)*d;if(z>z1+520)break;if(h[o]<-20)continue;const ne=lugar==='nerja'&&x>0,c=(ne?-290-.24*(x-950)-120*sstep(1000,1500,x)*sstep(2600,1900,x):z1-2350*Math.pow(clamp((x-1450)/6400),.85))+130*Math.sin(x/430+1)+70*Math.sin(x/171)+38*Math.sin(x/83+2),f=sstep(c-90,c+430,z),k=Math.max(ne?sstep(925,985,x):sstep(960,1350,Math.abs(x)),sstep(-890,-925,z)),r=.72+.28*Math.sin(x/97+z/143)*Math.sin(z/61-x/210);const ex=sstep(420,40,z),u=x+.55*z,v=z-.35*x,lo=.34+.40*Math.abs(Math.sin(u/690+.6*Math.sin(v/410)))+.26*Math.abs(Math.sin(u/263+v/390+1.1))+.12*Math.sin(u/118-v/90),g=lerp(1,lo*(.25+1.05*sstep(c,c+1500,z)),ex*sstep(1100,2100,Math.abs(x)));h[o]=lerp(h[o],lerp(-34,h[o]*lerp(r,1,f)*g,Math.pow(f,.7)),k)}}
 W.far={n,h,w,z0,d}}
 if(A.Ev){W.d={};for(const n of['Ev','En','Eh','Wv','Wn','Wh','Tr','Ty','Hv','Hn','Fa','Lu','Ca'])if(A[n])W.d[n]=await get(n)}W.U=h16(u,W.M);W.ao=ao;W.rocks={};
 for(const n in meta.rocks){const m=meta.rocks[n],L=[];for(let l=0;l<3;l++){const[p,uv,a,ix]=await Promise.all(['p','u','a','i'].map(k=>get(n+l+k)));const g=new THREE.BufferGeometry(),P=new Float32Array(p.length);for(let i=0;i<p.length;i++)P[i]=p[i]*m.ps;
   g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2,true));g.setAttribute('ao',new THREE.BufferAttribute(a,1,true));g.setIndex(new THREE.BufferAttribute(ix,1));L.push(g)}
  // al simplificar, alguna roca dejó vértices disparados fuera de su tamaño real: esos triángulos se quitan
  L[0].computeBoundingBox();const bb=L[0].boundingBox.clone(),mg=bb.max.distanceTo(bb.min)*.04;bb.expandByScalar(mg);for(const g of L.slice(1)){const p=g.attributes.position,q=new THREE.Vector3(),ma=Array.from({length:p.count},(_,i)=>!bb.containsPoint(q.fromBufferAttribute(p,i)));if(!ma.some(Boolean))continue;const o=g.index.array,I=[];for(let i=0;i<o.length;i+=3)if(!ma[o[i]]&&!ma[o[i+1]]&&!ma[o[i+2]])I.push(o[i],o[i+1],o[i+2]);g.setIndex(I)}
  W.rocks[n]={lod:L,r:m.r,m:m.m}}}
const samp=(H,n)=>(x,z)=>{const u=clamp((x/S+.5)*n-.5,0,n-1.001),v=clamp((z/S+.5)*n-.5,0,n-1.001),i=u|0,j=v|0,a=u-i,b=v-j,o=j*n+i;return (H[o]*(1-a)+H[o+1]*a)*(1-b)+(H[o+n]*(1-a)+H[o+n+1]*a)*b};
export const hAt=(x,z)=>samp(W.U,W.M)(x,z), tAt=(x,z)=>samp(W.T,W.N)(x,z);
// ¿asoma del agua, o lo hace lo que tiene justo al lado? Lo que está hundido del todo no se ve y no debe parar a nadie
let vis=null;function asoma(){const n=W.M,A=new Uint8Array(n*n),B=new Uint8Array(n*n),r=2;for(let j=0;j<n;j++)for(let i=0;i<n;i++)if(W.U[j*n+i]>.28)for(let a=Math.max(0,i-r);a<=Math.min(n-1,i+r);a++)A[j*n+a]=1;for(let j=0;j<n;j++)for(let i=0;i<n;i++)if(A[j*n+i])for(let b=Math.max(0,j-r);b<=Math.min(n-1,j+r);b++)B[b*n+i]=1;vis=B}
export const seVe=(x,z)=>{if(!vis)asoma();const n=W.M,i=clamp((x/S+.5)*n|0,0,n-1),j=clamp((z/S+.5)*n|0,0,n-1);return vis[j*n+i]};
export function slopeAt(x,z,e=2.5,h=hAt){return[(h(x+e,z)-h(x-e,z))/(2*e),(h(x,z+e)-h(x,z-e))/(2*e)]}
const c16=(()=>{const f=new Float32Array(1),i=new Int32Array(f.buffer);return v=>{f[0]=v;const x=i[0],s=x>>16&0x8000,e=(x>>23&255)-112,m=x&0x7fffff;if(e<=0)return s;if(e>30)return s|0x7bff;return s|e<<10|m>>13}})();
export function terrainTexture(){if(MOVIL)return mitad(W.N,4,(o,i,j,n)=>{const H=W.T,q=S/n*2;return[H[o],((i<n-1?H[o+1]:H[o])-(i?H[o-1]:H[o]))/q,((j<n-1?H[o+n]:H[o])-(j?H[o-n]:H[o]))/q,W.ao[(j>>1)*1024+(i>>1)]/255]},THREE.RGBAFormat);const n=W.N,H=W.T,d=new Uint16Array(n*n*4),q=S/n*2;for(let j=0,o=0;j<n;j++)for(let i=0;i<n;i++,o++){const l=H[i?o-1:o],r=H[i<n-1?o+1:o],u=H[j?o-n:o],v=H[j<n-1?o+n:o];d[o*4]=c16(H[o]);d[o*4+1]=c16((r-l)/q);d[o*4+2]=c16((v-u)/q);d[o*4+3]=c16(W.ao[(j>>1)*1024+(i>>1)]/255)}
 const t=new THREE.DataTexture(d,n,n,THREE.RGBAFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t}
export function bedTexture(){if(MOVIL)return mitad(W.M,1,o=>[W.U[o]],THREE.RedFormat);const n=W.M,d=new Uint16Array(n*n);for(let i=0;i<n*n;i++)d[i]=c16(W.U[i]);const t=new THREE.DataTexture(d,n,n,THREE.RedFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t}
// teléfono: la mitad de resolución (media de 2×2), y la copia en memoria se suelta al subirla
function mitad(n,c,f,F){const m=n>>1,d=new Uint16Array(m*m*c),a=[0,0,0,0];for(let j=0,o=0;j<m;j++)for(let i=0;i<m;i++,o++){a.fill(0);for(let k=0;k<4;k++){const x=i*2+(k&1),y=j*2+(k>>1),v=f(y*n+x,x,y,n);for(let q=0;q<c;q++)a[q]+=v[q]*.25}for(let q=0;q<c;q++)d[o*c+q]=c16(a[q])}const t=new THREE.DataTexture(d,m,m,F,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;t.onUpdate=()=>{t.onUpdate=null;t.source.data={width:m,height:m,data:null}};return t}
// ---------- olas grandes (idénticas en CPU y GPU) ----------
export const NW=14;
export class Waves{
 constructor(){this.A=Array.from({length:NW},()=>new THREE.Vector4());this.B=Array.from({length:NW},()=>new THREE.Vector4());this.w=[];this.t=0;this.amp=1}
 set(amp,wind){this.amp=amp;const r=rng(4242);// mar de fondo larga y ordenada, y encima el mar de viento: la energía está en olas de 20 a 45 m, que son las que se cabalgan
  const L=[104,78,61,47,37,29.5,24,19.5,15.8,12.9,10.6,8.8,7.3,6.1],a=[.30,.29,.25,.29,.33,.32,.27,.215,.165,.125,.092,.070,.054,.042];
  this.w=L.map((l,i)=>{const th=wind+(r()+r()-1)*(i<3?.28:i<8?.62:1.05),k=2*Math.PI/l,am=a[i]*amp;return{k,dx:Math.cos(th),dz:Math.sin(th),om:Math.sqrt(9.81*k),ph:r()*6.283,a:am,q:Math.min(.84,.62+.26*amp)}});this.update(this.t)}
 update(t){this.t=t;this.w.forEach((w,i)=>{const ph=(w.ph-w.om*t)%(2*Math.PI);w.p=ph;this.A[i].set(w.dx*w.k,w.dz*w.k,ph,w.a);this.B[i].set(w.dx*w.q*w.a,w.dz*w.q*w.a,w.k,w.q)})}
 expo(x,z){return(.22+.78*sstep(0,11,-hAt(x,z)))*kRia(x,z)}
 // altura que nota un casco lanzado: corta las olas pequeñas en vez de copiarlas
 hull(x,z,sp){const E=this.expo(x,z);let X=x,Z=z,y=0;for(let it=0;it<3;it++){let sx=0,sz=0;y=0;for(const w of this.w){const th=w.k*(w.dx*X+w.dz*Z)+w.p,s=Math.sin(th);sx+=w.dx*w.q*w.a*s;sz+=w.dz*w.q*w.a*s;const q=w.k*sp*.080,f=1/(1+q*q*q*q);y+=w.a*f*Math.cos(th)}X=x+sx*E;Z=z+sz*E}return y*E}
 h(x,z){const E=this.expo(x,z);let X=x,Z=z,y=0;for(let it=0;it<3;it++){let sx=0,sz=0;y=0;for(const w of this.w){const th=w.k*(w.dx*X+w.dz*Z)+w.p,s=Math.sin(th);sx+=w.dx*w.q*w.a*s;sz+=w.dz*w.q*w.a*s;y+=w.a*Math.cos(th)}X=x+sx*E;Z=z+sz*E}return y*E}
}

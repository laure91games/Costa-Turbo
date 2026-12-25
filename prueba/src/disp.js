// Qué aparato es. En teléfonos y tabletas el juego usa texturas reducidas, sombreados más ligeros y mandos táctiles
const n=navigator,u=n.userAgent,a=window.__mj||{},mq=q=>matchMedia(q).matches,dedos=n.maxTouchPoints>1;
export const IOS=/iPhone|iPad|iPod/.test(u)||/Macintosh/.test(u)&&dedos;
export const MOVIL=!!(a.movil??(/[?&]movil\b/.test(location.search)||IOS||/Android/.test(u)||dedos&&mq('(pointer:coarse)')&&!mq('(any-pointer:fine)')));
// instalado en la pantalla de inicio: ya va a pantalla completa
export const INST=mq('(display-mode:standalone)')||mq('(display-mode:fullscreen)')||n.standalone===true;
// Calidades de teléfono. px: puntos de pantalla que se dibujan como mucho; a partir de ahí se ajusta sola
export const QT={
 mejor:{name:'Alta',px:1.7e6,pr:3,msaa:0,refl:.45,sh:1536,shB:2048,csh:1024,land:44,rock:34,na:210,nr:300,det:256,wake:512,tex:512,sky:512,trees:1500,bushes:3600,tufts:2400,spray:.5,arb:55,ray:1,fino:420},
 movil:{name:'Normal',px:.95e6,pr:2,msaa:0,refl:.36,sh:1024,shB:2048,csh:1024,land:32,rock:20,na:150,nr:230,det:256,wake:384,tex:512,sky:512,trees:900,bushes:2200,tufts:1200,spray:.35,arb:40,ray:1,fino:260},
 ligera:{name:'Ligera',px:.48e6,pr:1.5,msaa:0,refl:.28,sh:1024,shB:1024,csh:512,land:24,rock:10,na:110,nr:170,det:128,wake:256,tex:512,sky:256,trees:500,bushes:1200,tufts:500,spray:.2,arb:28,ray:0,fino:150}};
// la de partida: los modelos sencillos empiezan en la ligera
export const inicial=g=>!IOS&&((n.deviceMemory||8)<=4||/Adreno \(TM\) ([1-5]\d\d|6[01]\d)\b|Mali-(4|T|G3|G5[0-2])|PowerVR/i.test(g))?'ligera':'movil';

// Motor Ultra: WebGPU, solo en ordenador y si se ha elegido. Si el navegador o la gráfica no lo admiten, se sigue con la versión WebGL
export const HAYGPU=!MOVIL&&!!n.gpu;
// si el jugador no ha elegido calidad, se estrena en Ultra solo con gráficas dedicadas recientes
const elegida=()=>{try{return JSON.parse(localStorage.getItem('marejada:q'))}catch(e){return null}},fuerte=i=>!!i&&(i.vendor==='nvidia'&&/turing|ampere|lovelace|blackwell/.test(i.architecture)||i.vendor==='amd'&&/rdna-[2-9]/.test(i.architecture));
export const GPU=HAYGPU&&!a.gl?await(async()=>{const q=elegida();if(q&&q!=='ultra')return null;const g=await n.gpu.requestAdapter({powerPreference:'high-performance'});if(!g)return null;if(a.gpu)return g;if(g.isFallbackAdapter||g.info?.isFallbackAdapter||!q&&!fuerte(g.info))return null;return g})().catch(()=>null):null;

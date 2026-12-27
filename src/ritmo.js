// Ritmo en ordenador: dibuja siempre cada el mismo número de refrescos de la pantalla (240 Hz: 120, 80 o 60 cuadros iguales, sin saltos)
// y elige la resolución interna más alta que cabe en ese hueco. Sin esto, un cuadro de 9 ms en 240 Hz sale unas veces a 8 y otras a 17, y eso son tirones.
const PIX=.72,PASOS=[1,.94,.88,.82,.76,.7,.64,.58,.5],prop=(s,b)=>(1-PIX+PIX*s*s)/(1-PIX+PIX*b*b); // PIX: parte del coste que depende de los píxeles
export class Ritmo{
 // pon(s): aplica la escala · ini: lo que funcionó la última vez {T,k,s}
 constructor(pon,ini,min=.76){this.pon=pon;this.min=min;this.techo=2;this.T=0;this.k=1;this.s=1;this.ini=ini;this.D=[];this.ult=0;this.tF=0;this.c=this.j=0;this.subida=this.techoT=-1e9;this.veto=-1e9;this.pena=3000;this.baja=-1e9;this.calma=0;this.mal=0;this.nueva(0)}
 nueva(t){this.n=this.tar=0;this.t0=this.ok0=t}
 // tras cargar, cambiar de pantalla o de resolución hay cuadros lentos que no dicen nada
 espera(ms){this.calma=Math.max(this.calma,this.ult+ms);this.nueva(this.ult);this.mal=0}
 // coste de un cuadro en la gráfica, en ms
 coste(c){if(c>0&&c<200)this.c=this.c?this.c+(c-this.c)*(c>this.c?.12:.05):c}
 // y lo que tarda el procesador en prepararlo
 trabajo(j){this.j+=(Math.min(j,40)-this.j)*(j>this.j?.1:.04)}
 // periodo de la pantalla: el percentil bajo de los avisos, que no se estira aunque el procesador llegue tarde
 mide(d){if(d<2||d>60)return;this.D.push(d);if(this.D.length<72)return;const v=this.D.sort((a,b)=>a-b),m=v[18];this.D=[];if(!this.T||Math.abs(m-this.T)>this.T*.12){const p=this.T;this.T=m;if(!p&&this.ini&&Math.abs(this.ini.T-m)<m*.12){this.k=Math.min(this.max(),Math.max(1,this.ini.k|0));this.fija(this.ini.s)}else this.k=Math.min(this.max(),Math.max(1,p?Math.round(this.k*p/m):Math.ceil(6.2/m-.05)));this.nueva(this.ult)}else this.T+=(m-this.T)*.1}
 max(){return Math.max(1,Math.floor(17.6/this.T))}
 fija(s){s=Math.min(1,Math.max(.5,s||1));if(Math.abs(s-this.s)<.005)return;this.c*=prop(s,this.s);this.s=s;this.pon(s);this.espera(400)}
 // se llama en cada aviso de la pantalla; dice si toca dibujar
 toca(t,listo){const d=t-this.ult;this.ult=t;this.mide(d);const T=this.T||16.7,q=t-this.tF;if(q>400){this.tF=t;if(!this.ini0){this.ini0=1;this.calma=t+2500}this.nueva(t);return true}if(this.T&&q<(this.k-.4)*T||!listo)return false;
  this.tF=t;if(this.T&&t>this.calma){this.n++;if(q>(this.k+.5)*T)this.tar++;if(this.n>=24&&t-this.t0>700)this.juzga(t)}return true}
 juzga(t){const f=this.tar/this.n,P=this.k*this.T,c=this.c;if(f>.14){if(++this.mal>1||f>.45){this.mal=0;this.lento(t,P,c)}}else if(f<.05&&t-this.ok0>2600){this.holgado(t,P,c)}if(f<=.14)this.mal=0;if(f>.05)this.ok0=t;this.n=this.tar=0;this.t0=t}
 cabe(c,P,min){for(const s of PASOS)if(s>=min&&c*prop(s,this.s)<P)return s;return 0}
 lento(t,P,c){this.ok0=t;if(!c)this.sube(t);const alto=this.k<this.max(),min=alto?this.min:.5;
  // si acaba de subir la resolución y no ha cabido, no se vuelve a probar hasta dentro de un rato
  if(t-this.subida<9000){this.techo=this.s;this.techoT=t}
  // si la gráfica va sobrada, el freno es el procesador: bajar la resolución no serviría
  if((c&&c<P*.62||this.j>P*.9)&&alto){do this.k++;while(this.k<this.max()&&this.j>this.k*this.T*.85);this.sube(t);return}
  let s=c?this.cabe(c*1.02,P*.86,min):0;if(!s||s>=this.s)s=PASOS.find(x=>x<this.s-.01&&x>=min)||0;
  if(s&&(!alto||!c||c*prop(s,this.s)<P*.97))this.fija(s);else if(alto){const b=this.s;this.k++;this.sube(t);if(c){const z=this.cabe(c,this.k*this.T*.85,this.min)||this.min;this.fija(z)}else this.fija(Math.min(1,b+.12))}else if(s)this.fija(s)}
 // si falla justo después de haber subido el ritmo, se espera cada vez más antes de volver a probar
 sube(t){this.pena=t-this.baja<12000?Math.min(240000,this.pena*3):3000;this.veto=t}
 holgado(t,P,c){this.ok0=t;if(t-this.veto>this.pena)for(let j=c?1:Math.max(1,this.k-1);j<this.k;j++){const Q=j*this.T;if(this.j>Q*.8)continue;const s=c?this.cabe(c,Q*(Q<6.4?.8:.96),Q<6.4?.94:this.min):this.s>.99?.94:0;if(s){this.k=j;this.fija(s);this.baja=t;return}}
  if(this.s<.99&&(c||t-this.veto>this.pena)){if(t-this.techoT>60000)this.techo=2;const s=c?this.cabe(c,P*.88,this.s+.01):PASOS.filter(x=>x>this.s+.01).at(-1);if(s&&s>this.s&&s<this.techo){this.fija(s);this.subida=t}}}
 estado(){return{T:+this.T.toFixed(2),k:this.k,s:this.s}}
}

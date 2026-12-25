// Música del festival: tema propio, sintetizado al cargar en un bucle de 32 compases, que se apaga y se vela con la distancia
export const BPM=126;
const SR=24000,SP=60/BPM*SR,BAR=SP*4,N=Math.round(BAR*32),mid=n=>440*2**((n-69)/12);
// cuatro acordes por vuelta (la menor, fa, do, sol) y una frase de sintetizador compuesta para el juego
const AC=[[57,60,64,67],[53,57,60,64],[60,64,67,71],[55,59,62,69]],BA=[33,29,36,31],
 FR=[[76,0,0,74,0,72,0,69],[72,0,74,0,76,0,0,79],[79,0,0,76,0,74,0,72],[74,0,71,0,74,0,76,0]];
export function tema(){const o=new Float32Array(N+SR*2);let s=9;const rn=()=>(s=(s*16807)%2147483647)/1073741823-1;
 const nota=(t0,l,f,v,cr,de)=>{const a=Math.round(t0),n=Math.round(l),d=f/SR,D=[1,1.006,.994];let p=[rn(),rn(),rn()],lp=0,l2=0;for(let i=0;i<n&&a+i<o.length;i++){const e=Math.min(1,i/90)*Math.exp(-i/(de*SR))*Math.min(1,(n-i)/400);let x=0;for(let k=0;k<3;k++){p[k]+=d*D[k];p[k]-=Math.floor(p[k]);x+=p[k]*2-1}const c=cr*(.35+.65*Math.exp(-i/(de*SR*.6)));lp+=(x-lp)*c;l2+=(lp-l2)*c;o[a+i]+=l2*e*v}};
 const bajo=(t0,l,f,v)=>{const a=Math.round(t0),n=Math.round(l);let p=0,lp=0;for(let i=0;i<n;i++){p+=f/SR;p-=Math.floor(p);const e=Math.min(1,i/60)*Math.min(1,(n-i)/300);lp+=((p*2-1)+(p<.5?.6:-.6)-lp)*.10;o[a+i]+=(lp*.8+Math.sin(p*6.28318)*.7)*e*v}};
 const bombo=t0=>{const a=Math.round(t0);let p=0;for(let i=0;i<SR*.32;i++){const t=i/SR;p+=(47+150*Math.exp(-t*38))/SR;o[a+i]+=Math.sin(p*6.28318)*Math.exp(-t*9)*.95+(i<60?rn()*.25*(1-i/60):0)}},
  ruido=(t0,l,v,hp,de)=>{const a=Math.round(t0),n=Math.round(l*SR);let y=0;for(let i=0;i<n&&a+i<o.length;i++){const w=rn();y+=(w-y)*hp;o[a+i]+=(w-y)*v*Math.exp(-i/(de*SR))}};
 const palma=(t0,v=.30)=>{for(const d of[0,.011,.023])ruido(t0+d*SR,.03,v*.6,.25,.012);ruido(t0+.03*SR,.22,v,.22,.07)};
 for(let c=0;c<32;c++){const t=c*BAR,k=c%4,pausa=c>=16&&c<20,sube=c>=20&&c<24,fuerte=c>=24||c>=8&&c<16,A=AC[k];
  if(!pausa&&!(sube&&c===23))for(let b=0;b<4;b++)bombo(t+b*SP);
  if(!pausa&&!sube){palma(t+SP);palma(t+3*SP);for(let b=0;b<4;b++){ruido(t+(b+.5)*SP,.09,.17,.6,.03);if(c>=4)for(const q of[.25,.75])ruido(t+(b+q)*SP,.03,.07,.7,.010)}}
  if(sube){const m=c<22?2:c<23?4:8;for(let b=0;b<4*m;b++)palma(t+b*SP/m,.10+.16*((c-20)*4*m+b)/(16*m));ruido(t,BAR/SR,.02+.035*(c-20),.12,9)}
  if(!pausa)for(let b=0;b<8;b++)if(b%2||sube)bajo(t+(b*.5+(sube?0:0))*SP,SP*.40,mid(BA[k]+(b%4===3?12:0)),.34);
  const P=pausa||sube?[0,2]:[0,.75,1.5,2.5,3.25];for(const p of P)for(const n of A)nota(t+p*SP,pausa||sube?SP*1.95:SP*.45,mid(n),pausa?.060:.050,pausa?.12:sube?.10+.06*(c-20):.26,pausa||sube?.9:.16);
  if(fuerte||pausa)FR[k].forEach((n,i)=>{if(n){nota(t+i*.5*SP,SP*.48,mid(n),fuerte?.12:.075,fuerte?.42:.16,.22);if(fuerte)nota(t+(i*.5+.75)*SP,SP*.4,mid(n),.035,.2,.18)}});
  if(c>=4&&!pausa&&c<24||c>=28)for(let b=0;b<16;b++)nota(t+b*SP/4,SP*.22,mid(A[(b*3)%4]+12),.028,.35,.07)}
 // la cola del final vuelve al principio para que el bucle no se note
 for(let i=0;i<SR*2;i++)o[i]+=o[N+i];let m=0;for(let i=0;i<N;i++){const x=Math.tanh(o[i]*1.15);o[i]=x;m=Math.max(m,Math.abs(x))}return o.subarray(0,N)}
export class Musica{
 constructor(snd,D,simple){const c=this.c=snd.c,b=c.createBuffer(1,D.length,SR);b.copyToChannel(D,0);this.b=b;this.lp=c.createBiquadFilter();this.lp.type='lowpass';this.lp.frequency.value=900;this.lp.Q.value=.4;this.g=c.createGain();this.g.gain.value=0;const s=c.createBufferSource();s.buffer=b;s.loop=true;s.connect(this.lp);this.lp.connect(this.g).connect(snd.out);
  // eco de recinto abierto: dos rebotes con realimentación corta
  const d=c.createDelay(1),f=c.createGain(),h=c.createBiquadFilter();d.delayTime.value=.213;f.gain.value=simple?.18:.28;h.type='lowpass';h.frequency.value=1500;this.lp.connect(d);d.connect(h).connect(f).connect(this.g);if(!simple)f.connect(d);
  // murmullo del público
  this.pg=c.createGain();this.pg.gain.value=0;for(const[fr,q,v]of[[760,.8,.5],[1500,1.4,.28],[2600,1.2,.12]]){const n=c.createBufferSource(),y=c.createBiquadFilter(),a=c.createGain();n.buffer=snd.n;n.loop=true;n.playbackRate.value=.9+fr/9000;y.type='bandpass';y.frequency.value=fr;y.Q.value=q;a.gain.value=v;n.connect(y).connect(a).connect(this.pg);n.start(0,fr%7*.2)}this.pg.connect(snd.out);
  this.t0=c.currentTime+.05;s.start(this.t0)}
 beat(){const L=N/SR;return Math.max(0,this.c.currentTime-this.t0)%(L*4)*BPM/60}
 // d: metros hasta el escenario más cercano; p: hasta el público; k: volumen general
 pon(d,p,k){const t=this.c.currentTime,c=Math.max(0,1-d/620);this.g.gain.setTargetAtTime(k*(.06+.44*c*c*c),t,.18);this.lp.frequency.setTargetAtTime(420+9000*Math.exp(-d/115),t,.2);const u=Math.max(0,1-p/210),b=this.beat()/16%1;this.pg.gain.setTargetAtTime(k*u*u*(.10+.16*Math.exp(-b*9)),t,.25)}
}

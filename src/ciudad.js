// Lugares reales: edificios a partir de su planta (OpenStreetMap), muelles, tejados, palmeras y barrios lejanos
import * as THREE from 'three';
import {WORLD,T as TS} from './gl.js';
import {W,S,hAt,tAt,rng,clamp,trackDist,nearest,course} from './world.js';
export const HEX=h=>{const n=parseInt(h.slice(1),16);return[n>>16&255,n>>8&255,n&255]};
// superficies: 0 fachada, 1 azotea, 2 teja, 3 liso, 4 barandilla, 5 luz, 6 muelle, 7 pavimento, 8 sillería, 9 chapa, 10 brezo, 11 hierro, 12 vidrio de color, 13 ladrillo
export const K={FACH:0,AZOT:1,TEJA:2,LISO:3,BARRA:4,LUZ:5,MUELLE:6,PAVI:7,PIEDRA:8,CHAPA:9,BREZO:10,HIERRO:11,VIDRIO:12,LADR:13};
const GL=`varying vec3 vW,vN;varying vec4 vA,vB;varying vec3 vC;`;
const FS=`precision highp float;${WORLD}${GL}uniform float clip,luz;uniform vec3 tri[2];
float h1(float n){return fract(sin(n*12.9898+4.1414)*4375.5453);}float h2(vec2 p){p=fract(p*vec2(.1031,.1130)+.17);p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.3+p.y);}
void fachada(inout vec3 al,inout vec3 N,inout float ro,inout float sp,inout vec3 em,vec3 V,float E,float sd){
 vec3 N0=N,Tg=vec3(N0.z,0.,-N0.x);vec3 vt=vec3(dot(V,Tg),V.y,max(dot(V,N0),.14));float L=vA.z,H=vA.w,u=vA.x,v=vA.y,px=max(fwidth(u),fwidth(v))*.8;
 float fh0=E<.5?2.95:E<1.5?3.7:2.9,par=E>1.5&&E<2.5?.7:1.;float nf=max(1.,floor((H-par)/fh0+.35)),fh=(H-par)/nf,bw0=2.+floor(vB.w+.5)*.01,nb=floor((L-.4)/bw0);
 float n1=texture2D(noi,vec2(u/9.+sd*.37,v/11.)).a,st=texture2D(noi,vec2(u/4.3+sd*.61,v/31.)).a,n3=texture2D(noi,vec2(u,v)/2.3+sd*.13).r;
 vec3 wl=al;al*=(.88+.20*n1)*(1.-(E>1.5?.07:.14)*smoothstep(.50,.80,st)*smoothstep(H+1.,H*.3,v))*(.96+.08*n3);
 bool tr=E>.5&&E<1.5&&fract(sd*.137)<.62;vec3 tc=tri[fract(sd*.271)<.62?0:1];
 if(tr&&v<1.05&&v>-.8)al=tc*(.8+.3*n1);if(E>1.5&&E<2.5&&v<.5&&v>-.5&&fract(sd*.31)<.4)al=mix(vec3(.10,.17,.27),vec3(.33,.31,.27),step(.5,fract(sd*.77)));
 al*=mix(.60,1.,smoothstep(-.2,1.5,v+n1*.6));{float c=H-par-v;if(c>0.)al*=1.-.42*exp(-c*2.6);}
 if(nb<1.||v<0.||v>nf*fh)return;
 float bw=(L-.4)/nb,x=(u-.2)/bw,i=clamp(floor(x),0.,nb-1.),fx=(x-i-.5)*bw,j=min(floor(v/fh),nf-1.),fy=v-j*fh,r1=h2(vec2(i+sd*1.7,j*3.1+sd)),r2=h2(vec2(j+sd*.7,i*2.3+7.)),r3=h2(vec2(i*1.3+sd,sd+3.));
 float ww,y0,y1,om=.0;bool pb=j<.5;
 if(E<.5){ww=r3<.45?.62:min(bw*.5-.3,1.15);y0=r3<.45?1.:.12;y1=2.35;}
 else if(E<1.5){ww=pb?min(bw*.5-.28,.95):.54;y0=pb?.05:.14;y1=min(fh-.6,pb?2.9:2.75);om=pb?.18:.05;if(fract(sd*.53)<.4&&!pb)y0=.95;}
 else if(E<2.5){ww=.42+.22*r3;y0=pb&&r1<.3?.05:.95;y1=2.15;om=.24;}
 else{ww=bw*.5-.05;y0=.08;y1=fh-.3;}
 float on=step(om,r1);vec2 q=vec2(fx,fy)-vt.xy/vt.z*(E>3.?.06:.20);
 float d=min(ww-abs(fx),min(fy-y0,y1-fy)),d2=min(ww-abs(q.x),min(q.y-y0,y1-q.y)),a=smoothstep(-px,px,d),g=smoothstep(-px,px,d2),fa=smoothstep(.28,1.1,px);
 a=mix(a,min(1.,2.*ww*(y1-y0)/(bw*fh)),fa)*on;g=mix(g,.82,fa);
 if(tr){float m=smoothstep(-px,px,d+.17)*on*(1.-fa);al=mix(al,tc*(.85+.2*n1),m*.95);}
 else if(E<2.5){float s=smoothstep(px,-px,abs(fy-y0+.05)-.05)*smoothstep(-px,px,ww+.1-abs(fx))*on*(1.-fa);al=mix(al,vec3(.42,.39,.34),s*.6);}
 if(a<.004)return;
 float cu=step(.45,r2),bl=E<.5?r2*r2*1.15-.1:E<1.5?(r2<.35?.0:-.2):r2*.5-.1,yb=y1-(y1-y0)*bl;
 vec3 gl=mix(vec3(.014,.018,.022),vec3(.115,.108,.095),cu*.55*(.6+.4*sin(q.x*21.+r1*9.)));float rg=.05;
 vec3 fr=E<.5?vec3(.55):fract(sd*.41)<.55?vec3(.62,.60,.55):fract(sd*.41)<.8?vec3(.055,.09,.06):vec3(.10,.055,.03);
 float f=max(1.-smoothstep(.055,.055+px,d2),1.-smoothstep(.022,.022+px,abs(q.x)));if(E>3.)f=1.-smoothstep(.04,.04+px,d2);f*=1.-fa;
 float per=smoothstep(-px,px,q.y-yb);vec3 pc=vec3(.58,.56,.50)*(.86+.14*sin(q.y*110.)*(1.-smoothstep(.004,.02,px)));
 vec3 vd=mix(mix(gl,fr,f),pc,per);rg=mix(mix(rg,.5,f),.7,per);
 float enc=step(1.-luz,r1*.55+r2*.45+(pb&&E>.5&&E<2.5?.14:0.)+(E>3.?.4:0.));em+=vec3(1.,.56,.24)*(.7+.6*r3)*enc*a*g*(1.-per)*(1.-f*.7);
 vec3 ja=wl*(q.y>y1?.30:.55);al=mix(al,mix(ja,vd,g),a);ro=mix(ro,mix(.9,rg,g),a);sp=mix(sp,mix(.4,1.,g*(1.-per)),a);N=normalize(mix(N,N0+Tg*(r1-.5)*.05+vec3(0.,(r2-.5)*.04,0.),a*g));}
void main(){if(vW.y<clip)discard;vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 N=normalize(vN);bool bk=dot(N,V)<0.;if(bk)N=-N;vec3 Ng=N,al=vC*vC,em=vec3(0.);float al4=1.,k=floor(vB.z+.5),E=floor(vB.y+.5),sd=floor(vB.x+.5),ro=.88,sp=.5,ao=1.;
 float n1=texture2D(noi,vW.xz/31.+vW.y/47.).a,n2=texture2D(noi,vec2(vA.x+vA.y*.3,vA.y)/4.7+sd*.11).a,n3=texture2D(noi,vW.xz/1.3+vW.y/1.1).r;float px=max(fwidth(vA.x),fwidth(vA.y));
 if(k<.5){if(bk)al*=.8;else fachada(al,N,ro,sp,em,V,E,sd);}
 else if(k<1.5){al*=(.74+.5*n1)*(.85+.3*n3);}
 else if(k<2.5){float p=vA.x/.23,f=fract(p),r=floor(vA.y/.38),t=h2(vec2(floor(p),r));vec3 c=mix(vec3(.30,.115,.050),vec3(.44,.235,.125),t);c=mix(c,vec3(.17,.12,.08),step(.86,t));al=c*(.62+.62*n1);float w=1.-smoothstep(.06,.28,px);al*=mix(.86,(.42+.58*sin(3.1416*f))*(1.-.35*smoothstep(.82,1.,fract(vA.y/.38))),w);vec3 T=normalize(cross(vec3(0.,1.,0.),N)+1e-4);N=normalize(N+T*cos(3.1416*f)*.75*w);ro=.9;}
 else if(k<3.5){al*=(.86+.22*n2)*(.95+.1*n3);ro=E<.5?.8:E*.01;}
 else if(k<4.5){float s=vA.x/.125,b=smoothstep(.0,px/.125,.17-abs(fract(s)-.5)),h=min(vA.y,vA.w-vA.y);float o=max(b,smoothstep(px,0.,h-.05));o=mix(o,.34,smoothstep(.05,.16,px));if(o<.06)discard;al4=o;ro=.45;sp=.8;}
 else if(k<5.5){em=al*(.35+luz*7.);al*=.6;}
 else if(k<6.5){vec2 c=vec2(vA.x/1.45+floor(vA.y/.62)*.5,vA.y/.62);vec2 f=abs(fract(c)-.5);float j=smoothstep(.5-px*.7-.018,.5-.004,max(f.x,f.y*1.0));float t=h2(floor(c));al*=(.72+.34*t)*(.72+.5*n2);al*=1.-.55*j*(1.-smoothstep(.2,.6,px));float l=vW.y-.18-n2*.5;al=mix(al,vec3(.022,.026,.013),smoothstep(.75,.15,l)*.88);al*=mix(1.,.55,smoothstep(1.3,.5,l));float st=texture2D(noi,vec2(vA.x/1.1,vW.y/13.)).a;al*=1.-.4*smoothstep(.5,.75,st);ro=mix(.88,.3,smoothstep(.8,.1,l));}
 else if(k<7.5){vec2 c=abs(fract(vW.xz/.62)-.5);float j=smoothstep(.5-.03-px,.5,max(c.x,c.y))*(1.-smoothstep(.15,.5,px));al*=(.78+.36*n1)*(.9+.2*h2(floor(vW.xz/.62)))*(1.-.35*j);}
 else if(k<8.5){float r=floor(vA.y/.52);vec2 c=vec2(vA.x/.95+h1(r)*.9,vA.y/.52),f=abs(fract(c)-.5);float w=1.-smoothstep(.05,.20,px),j=smoothstep(.46-px,.5,max(f.x+.015,f.y))*w;al*=(.76+.34*h2(floor(c))*w+.17*(1.-w))*(.72+.52*n2)*(1.-.42*j);al*=1.-.28*smoothstep(.5,.8,texture2D(noi,vec2(vA.x/2.1,vA.y/21.)).a);ro=.93;}
 else if(k<9.5){float s=sin(vA.x*20.9);float w=1.-smoothstep(.04,.14,px);vec3 T=normalize(vec3(N.z,0.,-N.x)+1e-4);N=normalize(N+T*s*.45*w);al*=(.80+.3*n2)*(1.-.22*w*(.5+.5*s));al=mix(al,vec3(.10,.045,.02),smoothstep(.66,.84,n2)*.5);ro=.55;sp=.8;}
 else if(k<10.5){float s=texture2D(noi,vec2(vA.x*1.9,vA.y*.23)+sd).r,t=texture2D(noi,vec2(vA.x*.6,vA.y*.1)).a;al*=(.45+.9*s)*(.75+.5*t);ro=.98;N=normalize(N+vec3(s-.5,0.,t-.5)*.6);}
 else if(k<11.5){al*=(.85+.25*n2);ro=.42;sp=1.;}
 else if(k<12.5){ro=.06;sp=1.;em=al*.10*(1.+luz*2.);al*=.55;}
 else{float r=floor(vA.y/.13);vec2 c=vec2(vA.x/.29+.5*mod(r,2.),vA.y/.13),f=abs(fract(c)-.5);float w=1.-smoothstep(.03,.12,px),j=smoothstep(.40-px*2.,.5,max(f.x+.06,f.y))*w;al*=(.8+.35*h2(floor(c))*w+.16*(1.-w))*(.76+.44*n2);al=mix(al,vec3(.42,.37,.30),j*.5);ro=.92;}
 ao*=smoothstep(-.6,2.2,vW.y-textureLod(ter,vW.xz/${TS}+.5,0.).r+1.4)*.45+.55;
 vec3 c=lit(al,N,Ng,V,vW,ro,ao,sp,ign(gl_FragCoord.xy)*6.28)+em;gl_FragColor=vec4(applyFog(c,-V,D,vW.y),al4);}`;
export function matCiudad(U,tri){return new THREE.ShaderMaterial({side:THREE.DoubleSide,alphaToCoverage:true,uniforms:{...U,clip:{value:-999},luz:{value:0},tri:{value:tri.map(h=>new THREE.Vector3(...HEX(h).map(v=>(v/255)**2.2)))}},vertexShader:`attribute vec4 fa,fb;attribute vec3 fc;${GL}void main(){vW=(modelMatrix*vec4(position,1.)).xyz;vN=mat3(modelMatrix)*normal;vA=fa;vB=fb;vC=fc;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,fragmentShader:FS})}
// ---------- constructor de mallas ----------
const G=(t,n)=>({t,n});
export class Obra{
 constructor(){this.p=[];this.n=[];this.a=[];this.b=[];this.c=[];this.i=[]}
 pon(x,y,z,nx,ny,nz,u,v,L,H,o){this.p.push(x,y,z);this.n.push(nx,ny,nz);this.a.push(u,v,L,H);this.b.push(o.s||0,o.e||0,o.k??3,o.w??100);const c=o.c||[200,196,188];this.c.push(c[0],c[1],c[2])}
 // cara de 4 puntos, contraria a las agujas del reloj vista desde fuera
 cara(a,b,c,d,o,f){const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=d[0]-a[0],vy=d[1]-a[1],vz=d[2]-a[2];let x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;const l=Math.hypot(x,y,z)||1;x/=l;y/=l;z/=l;const L=Math.hypot(ux,uy,uz),H=Math.hypot(vx,vy,vz),[u0,v0,L2,H2]=f||[0,0,L,H],k=this.p.length/3;
  this.pon(...a,x,y,z,u0,v0,L2,H2,o);this.pon(...b,x,y,z,u0+L,v0,L2,H2,o);this.pon(...c,x,y,z,u0+L,v0+H,L2,H2,o);this.pon(...d,x,y,z,u0,v0+H,L2,H2,o);this.i.push(k,k+1,k+2,k,k+2,k+3)}
 // pared de a hacia b (la cara buena queda a la derecha de la marcha en planta x,z)
 pared(ax,az,bx,bz,y0,y1,o,yb=y0,H=y1-yb){const L=Math.hypot(bx-ax,bz-az);this.cara([bx,y0,bz],[ax,y0,az],[ax,y1,az],[bx,y1,bz],o,[0,y0-yb,L,H])}
 // polígono horizontal
 suelo(R,y,o,up=1){const q=R.map(p=>new THREE.Vector2(p[0],p[1])),t=THREE.ShapeUtils.triangulateShape(q,[]),k=this.p.length/3;for(const p of R)this.pon(p[0],y,p[1],0,up,0,p[0],p[1],10,10,o);for(const f of t)up>0?this.i.push(k+f[0],k+f[2],k+f[1]):this.i.push(k+f[0],k+f[1],k+f[2])}
 prisma(R,y0,y1,o,t=o,yb=y0){for(let i=0;i<R.length;i++){const a=R[i],b=R[(i+1)%R.length];this.pared(a[0],a[1],b[0],b[1],y0,y1,o,yb)}if(t)this.suelo(R,y1,t)}
 caja(x,y,z,w,h,d,g,o,t=o,ab=0){const c=Math.cos(g||0),s=Math.sin(g||0),R=[[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]].map(p=>[x+p[0]*c+p[1]*s,z-p[0]*s+p[1]*c]);this.prisma(R,y,y+h,o,t);if(ab)this.suelo(R,y,o,-1)}
 // sólido de revolución: perfil [[radio,altura],...]
 torno(x,z,P,n,o,giro=0,arco=1){for(let j=0;j<P.length-1;j++){const[r0,y0]=P[j],[r1,y1]=P[j+1],dl=Math.hypot(r1-r0,y1-y0);if(dl<1e-4)continue;const ny=(r0-r1)/dl,nr=(y1-y0)/dl,k=this.p.length/3;for(let i=0;i<=n;i++){const a=giro+i/n*6.28318*arco,c=Math.cos(a),s=Math.sin(a),u=-a*Math.max(r0,r1);this.pon(x+c*r0,y0,z+s*r0,c*nr,ny,s*nr,u,y0-P[0][1],6.28*r0,P[P.length-1][1]-P[0][1],o);this.pon(x+c*r1,y1,z+s*r1,c*nr,ny,s*nr,u,y1-P[0][1],6.28*r1,P[P.length-1][1]-P[0][1],o)}for(let i=0;i<n;i++){const a=k+i*2;this.i.push(a,a+1,a+3,a,a+3,a+2)}}}
 poligonal(x,z,r,n,y0,y1,o,t,g=0){const R=[];for(let i=0;i<n;i++){const a=g+i/n*6.28318;R.push([x+Math.cos(a)*r,z+Math.sin(a)*r])}this.prisma(R,y0,y1,o,t)}
 cono(x,z,r,n,y0,y1,o,g=0){for(let i=0;i<n;i++){const a=g+i/n*6.28318,b=g+(i+1)/n*6.28318,k=this.p.length/3,m=(a+b)/2,h=y1-y0,l=Math.hypot(h,r),N=[Math.cos(m)*h/l,r/l,Math.sin(m)*h/l];this.pon(x+Math.cos(a)*r,y0,z+Math.sin(a)*r,...N,0,0,1,h,o);this.pon(x+Math.cos(b)*r,y0,z+Math.sin(b)*r,...N,r*6.28/n,0,1,h,o);this.pon(x,y1,z,...N,r*3.14/n,l,1,h,o);this.i.push(k,k+2,k+1)}}
 tubo(a,b,r,n,o,r2=r){const d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],L=Math.hypot(...d)||1,w=d.map(v=>v/L),q=Math.abs(w[1])>.9?[1,0,0]:[0,1,0];let e=[w[1]*q[2]-w[2]*q[1],w[2]*q[0]-w[0]*q[2],w[0]*q[1]-w[1]*q[0]];const el=Math.hypot(...e);e=e.map(v=>v/el);const f=[w[1]*e[2]-w[2]*e[1],w[2]*e[0]-w[0]*e[2],w[0]*e[1]-w[1]*e[0]],k=this.p.length/3;for(let i=0;i<=n;i++){const t=i/n*6.28318,c=Math.cos(t),s=Math.sin(t),N=[0,1,2].map(j=>e[j]*c+f[j]*s);this.pon(a[0]+N[0]*r,a[1]+N[1]*r,a[2]+N[2]*r,...N,t*r,0,1,L,o);this.pon(b[0]+N[0]*r2,b[1]+N[1]*r2,b[2]+N[2]*r2,...N,t*r,L,1,L,o)}for(let i=0;i<n;i++){const m=k+i*2;this.i.push(m,m+2,m+3,m,m+3,m+1)}}
 // pared con arcos: vano de medio punto con fondo rehundido
 arcos(ax,az,bx,bz,y0,y1,n,ancho,alto,o,fondo,prof=.6,pie=0){const L=Math.hypot(bx-ax,bz-az),tx=(bx-ax)/L,tz=(bz-az)/L,nx=tz,nz=-tx,H=y1-y0,s=new THREE.Shape();s.moveTo(0,0);s.lineTo(L,0);s.lineTo(L,H);s.lineTo(0,H);const r=ancho/2,P=(u,v,d=0)=>[bx-tx*u-nx*d,y0+v,bz-tz*u-nz*d],vs=[];
  for(let i=0;i<n;i++){const c=(i+.5)*L/n,h=[];h.push([c-r,pie]);h.push([c+r,pie]);for(let j=0;j<=10;j++){const a=j/10*Math.PI;h.push([c+Math.cos(a)*r,pie+alto-r+Math.sin(a)*r])}vs.push(h);const q=new THREE.Path();h.forEach((p,j)=>j?q.lineTo(...p):q.moveTo(...p));q.closePath();s.holes.push(q)}
  const g=new THREE.ShapeGeometry(s),gp=g.attributes.position,k=this.p.length/3;for(let i=0;i<gp.count;i++){const u=gp.getX(i),v=gp.getY(i);this.pon(...P(u,v),nx,0,nz,u,v,L,H,o)}for(const f of g.index.array)this.i.push(k+f);
  for(const h of vs){for(let j=0;j<h.length;j++){const a=h[j],b=h[(j+1)%h.length];this.cara(P(...b),P(...a),P(a[0],a[1],prof),P(b[0],b[1],prof),o)}if(fondo){const k2=this.p.length/3;for(const p of h)this.pon(...P(p[0],p[1],prof),nx,0,nz,p[0],p[1],L,H,fondo);for(let j=1;j<h.length-1;j++)this.i.push(k2,k2+j,k2+j+1)}}}
 geo(){const g=new THREE.BufferGeometry(),A=(n,d,s,z)=>g.setAttribute(n,new THREE.BufferAttribute(d,s,!!z));A('position',new Float32Array(this.p),3);A('normal',Int8Array.from(this.n,v=>Math.round(v*127)),3,1);A('fa',new Float32Array(this.a),4);A('fb',Uint8Array.from(this.b,v=>v),4);A('fc',Uint8Array.from(this.c),3,1);g.setIndex(this.p.length/3>65535?new THREE.BufferAttribute(new Uint32Array(this.i),1):new THREE.BufferAttribute(new Uint16Array(this.i),1));g.computeBoundingSphere();return g}
}
// ---------- barrios ----------
const PAL={
 malaga:{0:['#e9e4d8','#dcd3c1','#efece4','#d9c3a0','#cfc8bb','#e6d6bd'],1:['#ecdfc3','#e2c48f','#e9e3d6','#d9a878','#e8cfae','#cfc3ae','#d8b48e','#f0ebe0'],2:['#f1efe9'],3:['#cdbb98'],4:['#e9ebec'],7:['#cfd2d2','#b9c0c4','#d8d3c8']},
 sevilla:{0:['#b9785a','#d8c7a8','#e8e1d2','#a9694c','#cdb491','#d9cdb8'],1:['#f3f0e8','#f3f0e8','#efe9dc','#e6b45a','#d98f52','#c9684a','#f0e3c4','#a9c0c9'],2:['#f3f0e8'],3:['#d2b98d'],4:['#dfe3e4'],7:['#cfd2d2']},
 nerja:{0:['#f2f0ea','#efe9dc','#e9dcc4'],1:['#f4f2ec'],2:['#f6f5f0','#f5f3ed','#f6f5f1','#f4f1e8','#f3e9d2','#efe0c0'],3:['#e9dcc0'],4:['#eceeee'],7:['#dddddd']}};
const ROOF=['#a8583a','#b06a48','#9a9790','#8f8a80','#b87a56','#c9c4b8'];
export function barrios(n,Q){const D=W.d,P=PAL[n],E=D.Eh,V=D.Ev,out=new Map(),fino=new Map();const get=(m,x,z)=>{const k=Math.floor((x+4000)/330)+'_'+Math.floor((z+4000)/330);let o=m.get(k);if(!o)m.set(k,o=new Obra());return o};let q=0;
 for(let b=0;b<D.En.length;b++){const m=D.En[b],R=[];let cx=0,cz=0;for(let i=0;i<m;i++,q++){const x=V[q*2]/10,z=V[q*2+1]/10;R.push([x,z]);cx+=x/m;cz+=z/m}const[y0,yb,h,est,sd,tj]=E.subarray(b*6,b*6+6),Y0=y0/10,YB=yb/10,H=h/10,r=rng(sd*331+b+7);r();
  const pal=P[est]||P[1],c=HEX(pal[(r()*pal.length)|0]).map(v=>clamp(v*(.95+r()*.08),0,255)),o=get(out,cx,cz),top=YB+H,w=est===0?Math.round(95+r()*70):est===1?Math.round(20+r()*75):est===4?20:Math.round(50+r()*110),k=est===3?K.PIEDRA:est===7?K.CHAPA:K.FACH,O={k,e:est===7?0:est,s:sd,w,c};const td=Math.hypot(course.x[nearest(cx,cz)[0]]-cx,course.z[nearest(cx,cz)[0]]-cz),F=nearest(cx,cz)[0],fx=course.x[F]-cx,fz=course.z[F]-cz;
  let area=0;for(let i=0;i<m;i++){const a=R[i],d=R[(i+1)%m];area+=(a[0]*d[1]-d[0]*a[1])/2;if(Math.hypot(a[0]-d[0],a[1]-d[1])>.3)o.pared(a[0],a[1],d[0],d[1],Y0-2.5,top-(tj?.15:0),O,YB,H)}
  const rc=HEX(est===2?(r()<.4?'#b8704c':'#e4e0d6'):ROOF[(r()*6)|0]);
  if(tj&&m>=4){tejado(o,R,top-.15,sd)}else{o.suelo(R,top-(est===2?.5:.9),{k:est===7?K.CHAPA:K.AZOT,c:rc,s:sd});
   if(area>60&&H<70&&est!==3&&est!==7&&r()<.8){const n=area>240?2:1;for(let i=0;i<n;i++){const e=R[(r()*m)|0],t=.45+r()*.35,x=e[0]+(cx-e[0])*t,z=e[1]+(cz-e[1])*t;o.caja(x,top-.9,z,2.4+r()*2.2,2.6+r()*.8,2.4+r()*1.6,Math.atan2(R[1][0]-R[0][0],R[1][1]-R[0][1]),{k:K.LISO,c},{k:K.AZOT,c:rc})}}}
  if(td<330&&est<3&&!tj){const f=get(fino,cx,cz);for(let i=0;i<m;i++){const a=R[i],d=R[(i+1)%m],L=Math.hypot(d[0]-a[0],d[1]-a[1]);if(L<3.4)continue;const tx=(d[0]-a[0])/L,tz=(d[1]-a[1])/L,nx=tz,nz=-tx;if(nx*fx+nz*fz<.12*td)continue;
    const fh0=est===0?2.95:est===1?3.7:2.9,par=est===2?.7:1,nf=Math.max(1,Math.floor((H-par)/fh0+.35)),fh=(H-par)/nf,bw0=2+w*.01,nb=Math.floor((L-.4)/bw0),bw=(L-.4)/nb;
    // losa volada con barandilla: u se mide desde el extremo d, como en la fachada
    const losa=(u0,u1,y,dp,rail)=>{const A=[d[0]-tx*u0,d[1]-tz*u0],B=[d[0]-tx*u1,d[1]-tz*u1],q=[[B[0],B[1]],[A[0],A[1]],[A[0]+nx*dp,A[1]+nz*dp],[B[0]+nx*dp,B[1]+nz*dp]].reverse(),oL={k:K.LISO,c:est===0?c.map(v=>Math.min(255,v*1.03)):[186,178,164]};o.prisma(q,y-.17,y,oL);o.suelo(q,y-.17,oL,-1);const g=rail===2?o:f,oR=rail===2?oL:{k:K.BARRA,c:rail===1?[30,31,32]:[196,200,202]};for(const[p,s]of[[q[0],q[1]],[q[1],q[2]],[q[2],q[3]],[q[3],q[0]]]){const mx=(p[0]+s[0])/2-(a[0]+d[0])/2,mz=(p[1]+s[1])/2-(a[1]+d[1])/2;if(mx*nx+mz*nz<.08)continue;g.pared(p[0],p[1],s[0],s[1],y,y+(rail===2?.92:1.02),oR)}};
    if(est===0&&nf>2&&sd%10<7&&L>5){const ra=sd%3===0?2:1+(sd%2)*2;for(let j=1;j<nf;j++)losa(.6,L-.6,YB+j*fh,1.15,ra===3?0:ra)}
    else if(est===1&&nb>0&&td<230){if(sd%7<5)for(let j=1;j<nf;j++)for(let e=0;e<nb;e++)if((e+j*2+sd)%4!==3)losa(.2+(e+.5)*bw-.95,.2+(e+.5)*bw+.95,YB+j*fh+.1,.52,1);{const A=.3,yc=top-par;const q=[[a[0]-tx*.05,a[1]-tz*.05],[d[0]+tx*.05,d[1]+tz*.05],[d[0]+tx*.05+nx*A,d[1]+tz*.05+nz*A],[a[0]-tx*.05+nx*A,a[1]-tz*.05+nz*A]];const oC={k:K.LISO,c:[214,206,190]};o.prisma([q[3],q[2],q[1],q[0]].reverse(),yc-.1,yc+.16,oC);o.suelo(q,yc-.1,oC,-1)}}
    else if(est===2&&td<230&&nb>0&&sd%3===0&&nf>1)for(let e=0;e<nb;e++)if((e+sd)%3===0)losa(.2+(e+.5)*bw-1.1,.2+(e+.5)*bw+1.1,YB+fh+.02,.8,sd%2?1:2)}}}
 return{out,fino}}
function tejado(o,R,y,sd){ // a cuatro aguas sobre plantas de 4 lados; en las demás, a un punto
 let c=[0,0];for(const p of R){c[0]+=p[0]/R.length;c[1]+=p[1]/R.length}const al=.38,O={k:K.TEJA,s:sd,c:[180,110,80]},X=R.map(p=>{const dx=p[0]-c[0],dz=p[1]-c[1],l=Math.hypot(dx,dz)||1;return[p[0]+dx/l*al,p[1]+dz/l*al]});
 const agua=(a,b,t)=>{const k=o.p.length/3,L=Math.hypot(b[0]-a[0],b[1]-a[1]),tx=(b[0]-a[0])/L,tz=(b[1]-a[1])/L,P=t.map(q=>[q[0],q[2],q[1]]),n=new THREE.Vector3().crossVectors(new THREE.Vector3(P[0][0]-a[0],P[0][1]-y,P[0][2]-a[1]),new THREE.Vector3(b[0]-a[0],0,b[1]-a[1])).normalize();if(n.y<0)n.negate();for(const p of[[a[0],y-.1,a[1]],[b[0],y-.1,b[1]],...P.slice().reverse()]){const u=(p[0]-a[0])*tx+(p[2]-a[1])*tz,w=Math.hypot(p[0]-a[0]-u*tx,p[1]-y,p[2]-a[1]-u*tz);o.pon(p[0],p[1],p[2],n.x,n.y,n.z,u,w,L,1,O)}for(let i=1;i<t.length+1;i++)o.i.push(k,k+i+1>k+t.length+1?k+t.length+1:k+i+1,k+i)};
 if(X.length===4){const e=(i,j)=>Math.hypot(X[i][0]-X[j][0],X[i][1]-X[j][1]),s=e(0,1)+e(2,3)>=e(1,2)+e(3,0)?0:1,A=X[s],B=X[(s+1)%4],C=X[(s+2)%4],D=X[(s+3)%4],m=(p,q)=>[(p[0]+q[0])/2,(p[1]+q[1])/2],M=m(D,A),N=m(B,C),l=Math.hypot(N[0]-M[0],N[1]-M[1]),w=(Math.hypot(D[0]-A[0],D[1]-A[1])+Math.hypot(B[0]-C[0],B[1]-C[1]))/4,f=Math.min(.45,w*.9/l),h=y+w*.46,r1=[M[0]+(N[0]-M[0])*f,M[1]+(N[1]-M[1])*f,h],r2=[N[0]+(M[0]-N[0])*f,N[1]+(M[1]-N[1])*f,h];agua(A,B,[r1,r2]);agua(B,C,[r2]);agua(C,D,[r2,r1]);agua(D,A,[r1])}
 else{let w=1e9;for(const p of R)w=Math.min(w,Math.hypot(p[0]-c[0],p[1]-c[1]));for(let i=0;i<X.length;i++)agua(X[i],X[(i+1)%X.length],[[c[0],c[1],y+w*.42]])}}
// ---------- muelles: pared con bloques, remate y franja pavimentada ----------
export function muelles(n,o,f){const D=W.d,V=D.Wv;let q=0;const col=HEX(n==='sevilla'?'#b59a74':'#a9a398'),cop=HEX(n==='sevilla'?'#c9b48f':'#bdb8ac'),alto=HEX(n==='sevilla'?'#cdb083':'#b8b0a2'),nor=[];
 for(let w=0;w<D.Wn.length;w++){const m=D.Wn[w],h=D.Wh[w*2]/10,t=D.Wh[w*2+1],P=[];for(let i=0;i<m;i++,q++)P.push([V[q*2]/10,V[q*2+1]/10]);let acc=0,u0=0;const an=t?7:n==='sevilla'?4.6:5.4,base=t?.9:-4;
  // lado del agua: donde el fondo baja más
  let v=0;for(let i=0;i<m-1;i++){const a=P[i],b=P[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<1)continue;const nx=(b[1]-a[1])/L,nz=-(b[0]-a[0])/L,x=(a[0]+b[0])/2,z=(a[1]+b[1])/2,e=t?6:3.2;v+=(hAt(x-nx*e,z-nz*e)-hAt(x+nx*e,z+nz*e))*L}const Q=v>0?P:P.reverse();
  const nn=Q.map((p,i)=>{const a=Q[Math.max(0,i-1)],b=Q[Math.min(m-1,i+1)],f=(s,e)=>{const l=Math.hypot(e[0]-s[0],e[1]-s[1])||1;return[(e[1]-s[1])/l,-(e[0]-s[0])/l]},g=i?f(a,p):f(p,b),j=i<m-1?f(p,b):g,s=[g[0]+j[0],g[1]+j[1]],l=Math.hypot(...s)||1,k=1/Math.max(.45,Math.sqrt((1+g[0]*j[0]+g[1]*j[1])/2));return[s[0]/l*k,s[1]/l*k]});
  for(let i=0;i<m-1;i++){const a=Q[i],b=Q[i+1],na=nn[i],nb=nn[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<.05)continue;const A=d=>[a[0]+na[0]*d,a[1]+na[1]*d],B=d=>[b[0]+nb[0]*d,b[1]+nb[1]*d],Z=(p,y)=>[p[0],y,p[1]],oW={k:t?(n==='sevilla'?K.LISO:K.PIEDRA):K.MUELLE,c:t?alto:col,s:w},oC={k:K.LISO,c:cop};
   o.cara(Z(b,base),Z(a,base),Z(a,h-.34),Z(b,h-.34),oW,[u0,0,L,h]);const e=.22;o.cara(Z(B(e),h-.34),Z(A(e),h-.34),Z(A(e),h+.02),Z(B(e),h+.02),oC,[u0,0,L,1]);o.cara(Z(A(e),h-.34),Z(B(e),h-.34),Z(b,h-.34),Z(a,h-.34),oC);o.cara(Z(B(e),h+.02),Z(A(e),h+.02),Z(A(-.7),h+.02),Z(B(-.7),h+.02),oC);
   o.cara(Z(B(-.7),h+.01),Z(A(-.7),h+.01),Z(A(-an),h+.01),Z(B(-an),h+.01),{k:K.PAVI,c:HEX(n==='sevilla'?'#c0ab88':'#aaa59a')});
   if(t){const y=h+.02,oB={k:K.LISO,c:HEX('#e2d3b2')};f.pared(A(0)[0],A(0)[1],B(0)[0],B(0)[1],y,y+.95,{k:K.BARRA,c:[42,44,42]});for(let s=0;s<L;s+=5.2){const x=a[0]+(b[0]-a[0])*s/L,z=a[1]+(b[1]-a[1])*s/L;o.caja(x,y,z,.42,1.12,.42,Math.atan2(b[0]-a[0],b[1]-a[1]),oB)}}
   else{for(let s=8-acc;s<L;s+=n==='sevilla'?26:19){const k=s/L,x=a[0]+(b[0]-a[0])*k-(na[0]+(nb[0]-na[0])*k)*1.1,z=a[1]+(b[1]-a[1])*k-(na[1]+(nb[1]-na[1])*k)*1.1;o.torno(x,z,[[.30,h],[.22,h+.12],[.18,h+.34],[.30,h+.44],[.30,h+.52],[0,h+.56]],10,{k:K.HIERRO,c:[34,35,37]});
     if(n==='malaga'&&(s*7|0)%3===0){const X=x+nn[i][0]*1.75,Z2=z+nn[i][1]*1.75;for(const y of[.75,1.45]){const d=[(b[0]-a[0])/L,(b[1]-a[1])/L];o.tubo([X-d[0]*.55,y,Z2-d[1]*.55],[X+d[0]*.55,y,Z2+d[1]*.55],.36,10,{k:K.LISO,e:90,c:[24,24,25]})}}}acc=(acc+L)%19}u0+=L}}}
// ---------- palmeras ----------
export function palmeras(U,L,Q){const g=new THREE.Group();if(!L.length)return{g,s:null};const mk=(nf,ns)=>{const p=[],a=[],ix=[];const v=(x,y,z,k,u,w,e)=>{p.push(x,y,z);a.push(k,u,w,e);return p.length/3-1};
  for(let j=0;j<=6;j++)for(let i=0;i<=8;i++){const t=i/8*6.28318,r=j===0?.30:.21-.05*j/6+(j===6?.05:0);v(Math.cos(t)*r,j/6,Math.sin(t)*r,0,i/8,j/6,0)}for(let j=0;j<6;j++)for(let i=0;i<8;i++){const b=j*9+i;ix.push(b,b+9,b+1,b+1,b+9,b+10)}
  const r=rng(77);for(let f=0;f<nf;f++){const az=f*2.39996,e=1.25-2.05*Math.pow((f+.5)/nf,.85)+(r()-.5)*.15,ln=2.7+r()*.7,ca=Math.cos(az),sa=Math.sin(az);let x=0,y=0,el=e,b0=p.length/3;for(let s=0;s<=ns;s++){const t=s/ns,w=.50*Math.sin(Math.PI*Math.min(1,.16+t*.86))+.02,dn=.20*w/.5;for(const q of[-1,0,1])v(ca*x-sa*q*w,y-Math.abs(q)*(dn+.10),sa*x+ca*q*w,1,t,q,f/nf);x+=Math.cos(el)*ln/ns;y+=Math.sin(el)*ln/ns;el-=(1.25+.5*Math.max(0,Math.cos(e)))/ns}for(let s=0;s<ns;s++)for(const q of[0,1]){const m=b0+s*3+q;ix.push(m,m+3,m+1,m+1,m+3,m+4)}}
  const G=new THREE.InstancedBufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(p,3));G.setAttribute('q',new THREE.Float32BufferAttribute(a,4));G.setIndex(ix);return G};
 const VS=s=>`attribute vec4 q,ia,ib;varying vec3 vW,vN;varying vec4 vQ;varying float vS;uniform float time;void main(){vec3 p=position;float c=cos(ib.x),s=sin(ib.x);if(q.x<.5){p.xz*=.55+ia.w*.055;p.y*=ia.w;}else{p*=ib.y;p.y+=sin(time*1.7+ia.x*.3+q.y*2.+q.w*20.)*.05*q.y;p.y+=ia.w-.1;}p.x+=ib.z*pow(max(p.y/ia.w,0.),2.)*1.2;p=vec3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);vW=ia.xyz+p;vQ=q;vS=ib.w;vN=q.x<.5?vec3(position.x*c+position.z*s,0.,-position.x*s+position.z*c)*4.:normalize(vec3(p.x,2.2+p.y-ia.w,p.z)*vec3(.6,1.,.6));gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
 AL=`float hoja(vec4 q,float px){float w=abs(q.z),s=q.y*34.-w*3.2;float b=.5-abs(fract(s)-.5);float a=smoothstep(.0,.16+px*22.,b-.13);a=max(a,smoothstep(.10,.04,w));a=mix(a,.62,smoothstep(.01,.05,px));return a;}`;
 const u={...U,clip:{value:-999}},mat=new THREE.ShaderMaterial({uniforms:u,side:THREE.DoubleSide,alphaToCoverage:true,vertexShader:VS(0),fragmentShader:`precision highp float;${WORLD}uniform float clip;varying vec3 vW,vN;varying vec4 vQ;varying float vS;${AL}void main(){if(vW.y<clip)discard;vec3 V=cameraPosition-vW;float D=length(V);V/=D;vec3 N=normalize(vN),al;float ao=1.,al4=1.;if(vQ.x<.5){float r=fract(vQ.z*26.);al=mix(vec3(.14,.10,.065),vec3(.27,.21,.145),texture2D(noi,vec2(vQ.y*3.,vQ.z*4.)+vS).a)*(.6+.5*r);ao=mix(1.,.55,smoothstep(.8,1.,vQ.z));}
  else{float a=hoja(vQ,fwidth(vQ.y));if(a<.35)discard;al4=clamp((a-.35)/max(fwidth(a),.05)+.5,0.,1.);al=mix(vec3(.040,.068,.020),vec3(.10,.125,.040),vQ.y*.6+.4*fract(vS*7.+vQ.w*3.));al=mix(al,vec3(.20,.145,.07),smoothstep(.86,1.,vQ.w)*.8);ao=mix(.45,1.,smoothstep(0.,.5,vQ.y))*(1.-.3*vQ.w);if(dot(N,V)<0.)N=normalize(N+V*.5);}
  vec3 c=lit(al,N,N,V,vW,.72,ao,.5,ign(gl_FragCoord.xy)*6.28);if(vQ.x>.5)c+=al*sunL*.09*max(dot(-V,sun),0.)*sunVis(vW,sun,0.);gl_FragColor=vec4(applyFog(c,-V,D,vW.y),al4);}`}),sm=new THREE.ShaderMaterial({uniforms:u,side:THREE.DoubleSide,vertexShader:VS(1),fragmentShader:`varying vec4 vQ;${AL}void main(){if(vQ.x>.5&&hoja(vQ,.004)<.4)discard;gl_FragColor=vec4(1.);}`}),sh=new THREE.Group();
 const cer=L.filter(p=>p.d<170),lej=L.filter(p=>p.d>=170);for(const[l,geo]of[[cer,mk(38,7)],[lej,mk(16,4)]]){if(!l.length)continue;const A=new Float32Array(l.length*4),B=new Float32Array(l.length*4);l.forEach((p,i)=>{A.set([p.x,p.y-.15,p.z,p.h],i*4);B.set([p.g,p.t,p.i,p.s],i*4)});geo.setAttribute('ia',new THREE.InstancedBufferAttribute(A,4));geo.setAttribute('ib',new THREE.InstancedBufferAttribute(B,4));geo.instanceCount=l.length;const m=new THREE.Mesh(geo,mat);m.frustumCulled=false;g.add(m);const c=new THREE.Mesh(geo,sm);c.frustumCulled=false;sh.add(c)}
 return{g,s:sh,u}}
// barrios que rodean el cuadro central, para que la ciudad no se corte
export function lejania(n,o){const F=W.far;if(!F)return;const h=(x,z)=>{const i=clamp((x/F.w+.5)*(F.n-1),0,F.n-1.01),j=clamp((z-F.z0)/F.d*(F.n-1),0,F.n-1.01);return F.h[(j|0)*F.n+(i|0)]},r=rng(4711),P=PAL[n],R=S/2+20,M=n==='nerja'?1500:2700,st=n==='nerja'?46:44;let c=0;
 for(let X=-M;X<=M;X+=st)for(let Z=-M;Z<=M;Z+=st){if(Math.abs(X)<R&&Math.abs(Z)<R)continue;const x=X+(r()-.5)*16,z=Z+(r()-.5)*16,y=h(x,z),d=Math.hypot(x,z);if(y<1.2||h(x+40,z)<.5||h(x-40,z)<.5||h(x,z+40)<.5||h(x,z-40)<.5)continue;if(n==='malaga'&&(y>70||z>900&&x<-250&&y>26))continue;if(n==='nerja'&&(y>95||r()<.62||Math.max(Math.abs(h(x+45,z)-y),Math.abs(h(x-45,z)-y),Math.abs(h(x,z+45)-y),Math.abs(h(x,z-45)-y))>7))continue;if(n==='sevilla'&&Math.abs(x+z*.62-200)<150&&Math.abs(z)<M)continue;if(r()<.12)continue;
  const e=n==='nerja'?2:r()<.5?0:1,H=n==='nerja'?6+r()*4:n==='malaga'?12+r()*r()*34:11+r()*r()*26,w=n==='nerja'?9+r()*8:15+r()*15,l=n==='nerja'?9+r()*9:14+r()*18,p=P[e],C=HEX(p[(r()*p.length)|0]),g=.35+(r()<.5?0:1.5708)+(r()-.5)*.2;o.caja(x,y-6,z,w,H+6,l,g,{k:K.FACH,e,s:(r()*255)|0,w:120,c:C},{k:K.AZOT,c:HEX(ROOF[(r()*6)|0])});c++}return c}
